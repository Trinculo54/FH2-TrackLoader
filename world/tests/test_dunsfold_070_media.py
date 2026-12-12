import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

import build_dunsfold_070_media as builder
from build_media import media_catalog


def row(name, payload):
    media_path = "tracks\\TopGearCPS\\" + name
    override = "mediaoverride\\" + media_path
    return {
        "path": override, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
        "media_path": media_path, "game_media_path": "game:\\media\\" + media_path,
        "override_relative_path": override,
    }


class Dunsfold070MediaTests(unittest.TestCase):
    def test_reconstruct_and_publish_only_matching_catalogue(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "candidate"
            track = source / "mediaoverride" / "tracks" / "TopGearCPS"
            track.mkdir(parents=True)
            settings = (b'<Settings><SHLighting CockpitHemisphericalScalar="8" />'
                        b'<ToneMapCockpitExposure value="old" /><Cubemap value="old" />'
                        b'<MaxCubemapInShadow value="old" /><CockpitFilmicTone value="old" /></Settings>')
            anthem = settings.replace(b'value="old"', b'value="stock"')
            files = {"TrackSettings.xml": settings, "ribbon_00\\TopGearCPS_00.nav": b"old nav"}
            files.update({f"file{i}.dat": f"data{i}".encode() for i in range(13)})
            for name, payload in files.items():
                path = track.joinpath(*name.split("\\"))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
            rows = sorted((row(name, payload) for name, payload in files.items()),
                          key=lambda value: value["media_path"].casefold())
            catalog = media_catalog(builder.MEDIA_NAME, rows)
            report = {"media_name": builder.MEDIA_NAME, "catalog_name": "media.catalog",
                      "catalog_sha256": hashlib.sha256(catalog).hexdigest(),
                      "override_relative_path": "mediaoverride\\tracks\\TopGearCPS", "files": rows}
            (source / "media.catalog").write_bytes(catalog)
            (source / "media.json").write_text(json.dumps(report), encoding="utf-8")
            ai, collision, stock = root / "AI.zip", root / "collision.col", root / "anthem.xml"
            ai.write_bytes(b"owned ai")
            collision.write_bytes(b"owned collision")
            stock.write_bytes(anthem)
            expected_files = dict(files)
            expected_files.update({
                "TrackSettings.xml": builder.reconstruct_settings(settings, anthem),
                "ribbon_00\\TopGearCPS_00.nav": b"new nav",
                "ribbon_00\\AI.zip": b"owned ai",
                "trackroutes\\bucket_challenges_startend_locations.nt": builder.reconstruct_locators(),
            })
            expected_rows = sorted((row(name, payload) for name, payload in expected_files.items()),
                                   key=lambda value: value["media_path"].casefold())
            expected = hashlib.sha256(media_catalog(builder.MEDIA_NAME, expected_rows)).hexdigest()

            def navigation(_ai, _collision, output, road_type):
                self.assertEqual(road_type, "a")
                output.mkdir()
                (output / "TopGearCPS_00.nav").write_bytes(b"new nav")

            with patch.object(builder, "build_navigation", side_effect=navigation), \
                    patch.object(builder, "SOURCE_CATALOG", expected):
                output = root / "output"
                self.assertEqual(builder.build(source, ai, collision, stock, output), expected)
                self.assertEqual((track / "TrackSettings.xml").read_bytes(), settings)
                self.assertEqual((output / "mediaoverride" / "tracks" / "TopGearCPS" /
                                  "ribbon_00" / "TopGearCPS_00.nav").read_bytes(), b"new nav")
                self.assertEqual(len(json.loads((output / "media.json").read_text())["files"]), 17)
                ai.write_bytes(b"wrong ai")
                rejected = root / "rejected"
                with self.assertRaisesRegex(ValueError, "does not match the 0.7.0 reference"):
                    builder.build(source, ai, collision, stock, rejected)
                self.assertFalse(rejected.exists())
                (track / "unexpected.dat").write_bytes(b"unexpected")
                with self.assertRaisesRegex(ValueError, "override files differ"):
                    builder.build(source, ai, collision, stock, rejected)
                self.assertFalse(rejected.exists())

    def test_settings_require_unambiguous_donors(self):
        with self.assertRaisesRegex(ValueError, "SHLighting"):
            builder.reconstruct_settings(b"<Settings />", b"<Settings />")
        with self.assertRaisesRegex(ValueError, "ToneMapCockpitExposure"):
            builder.reconstruct_settings(
                b'<Settings><SHLighting CockpitHemisphericalScalar="8" /></Settings>', b"<Settings />")

    def test_locator_transforms_are_present(self):
        root = ET.fromstring(builder.reconstruct_locators())
        self.assertEqual(len(root), 4)
        locator = next(node for node in root if node.find("Name").get("value") == "bucket_list_slot_63_start2")
        self.assertEqual(locator.find("SceneTransform").get("value._41"), "281.406267")


if __name__ == "__main__":
    unittest.main()
