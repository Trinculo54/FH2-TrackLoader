import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_dunsfold_070_pack as builder
import build_dunsfold_073_pack as builder_073


class Dunsfold070PackTests(unittest.TestCase):
    def test_historical_manifest_rejects_changed_reference(self):
        with tempfile.TemporaryDirectory() as temporary:
            reference = Path(temporary) / "reference.ini"
            reference.write_text("[Track]\nVersion = 0.7.4\n", encoding="utf-8")
            with patch.object(builder, "REFERENCE_TRACK", reference):
                with self.assertRaisesRegex(ValueError, "Unexpected release manifest"):
                    builder.historical_manifest()

    def test_historical_session_requires_guarded_input_and_matches_output(self):
        fresh = {
            "component": "persistent-native-test", "lifecycle_namespace": "trackloadercps",
            "save_during_visit": False, "persistent_activation": True, "career_changes_audited": False,
            "media_component": "generated-media", "visit_component": "generated-visit",
        }
        expected = {
            "component": "persistent-native-test", "media_component": "media", "visit_component": "visit",
            "lifecycle_namespace": "trackloadercps", "persistent_activation": True,
        }
        expected_data = (json.dumps(expected, indent=2) + "\n").replace("\n", "\r\n").encode()
        checksum = hashlib.sha256(expected_data).hexdigest()
        with patch.object(builder, "SESSION_REPORT", checksum):
            self.assertEqual(builder.historical_session(json.dumps(fresh).encode()), expected_data)
            fresh["save_during_visit"] = True
            with self.assertRaisesRegex(ValueError, "guarded fresh session"):
                builder.historical_session(json.dumps(fresh).encode())

    def test_pack_output_cannot_overlap_inputs(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            paths = [root / name for name in ("session", "media", "visit", "artwork", "maps")]
            for path in paths:
                path.mkdir()
            for output in (root, paths[0], paths[1] / "output", paths[4] / "output"):
                with self.subTest(output=output), self.assertRaisesRegex(ValueError, "new separate directory"):
                    builder.build(*paths, output)

    def test_pack_rejects_unlisted_override_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            component = Path(temporary)
            override = component / "mediaoverride"
            override.mkdir()
            payload = b"catalogued"
            (override / "listed.xml").write_bytes(payload)
            report = {"files": [{"media_path": "listed.xml", "bytes": len(payload),
                                 "sha256": hashlib.sha256(payload).hexdigest()}]}
            builder.verify_overrides(component, report)
            (override / "extra.xml").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "override files differ"):
                builder.verify_overrides(component, report)

    def test_073_assembly_needs_only_revised_maps_and_does_not_publish_failed_visit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            session, source_media, visit, artwork, media, maps = [
                root / name for name in ("session", "source-media", "visit", "artwork", "media", "maps")
            ]
            for path in (session, source_media, visit, artwork, media, maps):
                path.mkdir()
            (session / "registration.sql").write_bytes(b"registration")
            (visit / "visit.json").write_text('{"files": []}', encoding="utf-8")
            (media / "world").write_bytes(b"world")
            for name in builder.ARTWORK:
                (artwork / name).write_bytes(name.encode())
            (artwork / "extra").write_bytes(b"not pack artwork")
            for name in builder_073.MAPS:
                (maps / name).write_bytes(name.encode())
            output = root / "release"

            with patch.object(builder, "validate_components", return_value=(b"old manifest", b"session")), \
                    patch.object(builder_073, "verify_release_media"), \
                    patch.object(builder_073, "upgrade_manifest", return_value=b"new manifest"), \
                    patch.object(builder_073, "rebuild_visit", side_effect=ValueError("bad visit")):
                with self.assertRaisesRegex(ValueError, "bad visit"):
                    builder_073.build_components(session, source_media, visit, artwork, media, maps, output)
            self.assertFalse(output.exists())

            with patch.object(builder, "validate_components", return_value=(b"old manifest", b"session")), \
                    patch.object(builder_073, "verify_release_media"), \
                    patch.object(builder_073, "upgrade_manifest", return_value=b"new manifest"), \
                    patch.object(builder_073, "rebuild_visit"):
                builder_073.build_components(session, source_media, visit, artwork, media, maps, output)
            self.assertEqual((output / "track.ini").read_bytes(), b"new manifest")
            self.assertEqual((output / "map" / "pausemap.swatchbin").read_bytes(), b"pausemap.swatchbin")
            self.assertFalse((output / "browser" / "extra").exists())


if __name__ == "__main__":
    unittest.main()
