import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_dunsfold


def write_manifest(path, version, hashes=None):
    hashes = hashes or {}
    path.write_text(
        "[Track]\nVersion = " + version + "\n"
        "[Media]\nCatalogSha256 = " + hashes.get("world", "world-hash") + "\n"
        "[Experimental]\nVisitCatalogSha256 = " + hashes.get("visit", "visit-hash") + "\n"
        "RegistrationSha256 = " + hashes.get("registration", "registration-hash") + "\n"
        "[Browser]\nPosterSha256 = " + hashes.get("poster", "poster-hash") + "\n"
        "LogoSha256 = " + hashes.get("logo", "logo-hash") + "\n",
        encoding="utf-8",
    )


def sha256(data):
    return hashlib.sha256(data).hexdigest()


class DunsfoldBuildTests(unittest.TestCase):
    def test_build_chains_stages_and_checks_reference_before_publish(self):
        contents = {
            "world": b"world catalogue",
            "visit": b"visit catalogue",
            "registration": b"registration sql",
            "poster": b"poster",
            "logo": b"logo",
        }
        hashes = {name: sha256(value) for name, value in contents.items()}
        stages = []

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_070 = root / "0.7.0" / "TopGear"
            reference_073 = root / "0.7.3" / "TopGear"
            stock = root / "stock-media"
            output = root / "build"
            source_070.mkdir(parents=True)
            reference_073.mkdir(parents=True)
            (stock / "tracks" / "Anthem").mkdir(parents=True)
            (stock / "ui").mkdir()
            write_manifest(source_070 / "track.ini", "0.7.0-beta.4")
            write_manifest(reference_073 / "track.ini", "0.7.3")
            (reference_073 / "media").mkdir()
            (reference_073 / "map").mkdir()

            reference = root / "reference-track.ini"
            write_manifest(reference, "0.7.4", hashes)

            def record(name):
                def run(*args):
                    stages.append(name)
                    return hashes["world"], hashes["visit"]
                return run

            def release(_source, _stock, destination):
                stages.append("release")
                pack = destination / "TopGear"
                for directory in ("media", "visit", "browser"):
                    (pack / directory).mkdir(parents=True, exist_ok=True)
                write_manifest(pack / "track.ini", "0.7.4", hashes)
                (pack / "media" / "media.catalog").write_bytes(contents["world"])
                (pack / "visit" / "media.catalog").write_bytes(contents["visit"])
                (pack / "registration.sql").write_bytes(contents["registration"])
                (pack / "browser" / "poster.swatchbin").write_bytes(contents["poster"])
                (pack / "browser" / "logo.swatchbin").write_bytes(contents["logo"])
                (destination / "TrackLoaderMapProfiles").mkdir()
                return hashes["world"], hashes["visit"]

            with patch.object(build_dunsfold, "REFERENCE_TRACK", reference), \
                    patch.object(build_dunsfold, "build_073_media", record("media")), \
                    patch.object(build_dunsfold, "build_073_mirrors", record("mirrors")), \
                    patch.object(build_dunsfold, "build_073_pack", record("pack")), \
                    patch.object(build_dunsfold, "build_smashable_props", record("smashables")), \
                    patch.object(build_dunsfold, "build_helipad", record("helipad")), \
                    patch.object(build_dunsfold, "build_release", side_effect=release):
                result = build_dunsfold.build(source_070, reference_073, stock, output)

            self.assertEqual(stages, ["media", "mirrors", "pack", "smashables", "helipad", "release"])
            self.assertEqual(result, (hashes["world"], hashes["visit"]))
            self.assertTrue((output / "TopGear" / "track.ini").is_file())
            self.assertTrue((output / "TrackLoaderMapProfiles").is_dir())

    def test_build_rejects_output_inside_source_pack(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_070 = root / "0.7.0" / "TopGear"
            reference_073 = root / "0.7.3" / "TopGear"
            stock = root / "stock-media"
            (source_070 / "tracks").mkdir(parents=True)
            reference_073.mkdir(parents=True)
            (stock / "tracks" / "Anthem").mkdir(parents=True)
            (stock / "ui").mkdir()
            write_manifest(source_070 / "track.ini", "0.7.0-beta.4")
            write_manifest(reference_073 / "track.ini", "0.7.3")

            with self.assertRaisesRegex(ValueError, "must not overlap"):
                build_dunsfold.build(source_070, reference_073, stock, source_070 / "output")


if __name__ == "__main__":
    unittest.main()
