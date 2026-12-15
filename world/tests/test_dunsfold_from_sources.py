import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import build_dunsfold_from_sources as builder


class DunsfoldFromSourcesTests(unittest.TestCase):
    def test_preserved_070_maps_are_not_required(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, fh2, fm5, artwork, reference = [
                root / name for name in ("source", "fh2", "fm5", "artwork", "reference")
            ]
            for path in (source, fh2, fm5, artwork, reference):
                path.mkdir()
            (reference / "map").mkdir()
            with self.assertRaisesRegex(ValueError, "Missing build inputs"):
                builder.build(source, fh2, fm5, artwork, None, reference, root / "release")

    def test_map_directory_can_be_supplied_without_a_reference_pack(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = [root / name for name in ("source", "fh2", "fm5", "artwork", "pause-map")]
            for path in inputs:
                path.mkdir()
            with self.assertRaisesRegex(ValueError, "Missing build inputs"):
                builder.build(*inputs[:4], None, None, root / "release", pause_map=inputs[4])
            with self.assertRaisesRegex(ValueError, "either the pause map directory"):
                builder.build(*inputs[:4], None, root, root / "release", pause_map=inputs[4])

    def test_artwork_inputs_must_choose_one_complete_mode(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for artwork, forzatech, converter in ((None, root, None), (root, root, root), (None, None, None)):
                with self.subTest(artwork=artwork, forzatech=forzatech, converter=converter):
                    with self.assertRaisesRegex(ValueError, "either artwork or both"):
                        builder.build(root, root, root, artwork, root, root, root / "release", forzatech, converter)

    def test_generated_artwork_is_verified_and_renamed(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            expected = {name: hashlib.sha256(data).hexdigest() for name, data in (
                ("poster.swatchbin", b"poster"), ("logo.swatchbin", b"logo"))}

            def convert(fm5, fh2, cps, forzatech, converter, output, converter_temp):
                self.assertEqual(converter_temp, root / "converter-temp")
                output.mkdir()
                (output / "TopGear_Large.swatchbin").write_bytes(b"poster")
                (output / "TopGear_Small.swatchbin").write_bytes(b"logo")

            with patch.object(builder.build_thumbnails, "build", side_effect=convert), \
                    patch.object(builder.build_dunsfold_070_pack, "ARTWORK", expected):
                browser = builder.prepare_artwork(root / "fh2", root / "fm5", root, root, root)
            self.assertEqual((browser / "poster.swatchbin").read_bytes(), b"poster")
            self.assertEqual((browser / "logo.swatchbin").read_bytes(), b"logo")

    def test_wrong_generated_artwork_is_not_published(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)

            def convert(fm5, fh2, cps, forzatech, converter, output, converter_temp):
                output.mkdir()
                (output / "TopGear_Large.swatchbin").write_bytes(b"wrong")

            with patch.object(builder.build_thumbnails, "build", side_effect=convert):
                with self.assertRaisesRegex(ValueError, "does not match the reference"):
                    builder.prepare_artwork(root / "fh2", root / "fm5", root, root, root)
            self.assertFalse((root / "browser").exists())

    def test_missing_assets_fail_before_build_or_output_creation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = [root / name for name in ("source", "fh2", "fm5", "artwork", "maps", "reference")]
            for path in inputs:
                path.mkdir()
            (inputs[-1] / "map").mkdir()
            output = root / "release"
            with patch.object(builder.build_geometry, "build") as geometry:
                with self.assertRaisesRegex(ValueError, "Missing build inputs"):
                    builder.build(*inputs, output)
            geometry.assert_not_called()
            self.assertFalse(output.exists())

    def test_output_must_not_overlap_any_input(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            inputs = [root / name for name in ("source", "fh2", "fm5", "artwork", "maps", "reference")]
            for path in inputs:
                path.mkdir()
            (inputs[-1] / "map").mkdir()
            for output in (root, inputs[0], inputs[1] / "output", inputs[-1] / "output"):
                with self.subTest(output=output), self.assertRaisesRegex(ValueError, "new separate directory"):
                    builder.build(*inputs, output)

    def test_bad_preserved_input_fails_before_expensive_conversion(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, fh2, fm5, artwork, maps, reference = [
                root / name for name in ("source", "fh2", "fm5", "artwork", "maps", "reference")
            ]
            for path in (source, fh2, fm5, artwork, maps, reference):
                path.mkdir()
            files = [
                source / "bin.zip", source / "ribbon_00" / "TopGear_00.pvs",
                source / "ribbon_00" / "AI.zip", source / "ribbon_00" / "TopGear_track_00.col",
                source / "ribbon_00" / "CollObjs.xml", fh2 / "tracks" / "Anthem" / "TrackSettings.xml",
                fh2 / "tracks" / "Anthem" / "PhysicsDefinitions.bin", fh2 / "physics" / "surfaceTypes.xml",
                fm5 / "physics" / "surfaceTypes.xml", fh2 / "Stripped" / "gamedbRC.slt",
                fm5 / "db" / "gamedb.slt", fh2 / "stateflow.zip", fh2 / "EntityModel.zip",
            ]
            files += [artwork / name for name in builder.build_dunsfold_070_pack.ARTWORK]
            files += [maps / name for name in builder.build_dunsfold_070_pack.MAPS]
            files += [reference / "map" / name for name in builder.MAPS_073]
            for path in files:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"not the reference")
            output = root / "release"
            with patch.object(builder.build_geometry, "build") as geometry:
                with self.assertRaisesRegex(ValueError, "does not match the reference"):
                    builder.build(source, fh2, fm5, artwork, maps, None, output,
                                  pause_map=reference / "map")
            geometry.assert_not_called()
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
