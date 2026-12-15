"""Reproduce the 0.7.3 mirror selection using its preserved local media report."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import shutil
import struct

from build_media import media_catalog
from build_prop_test import _link_or_copy, atomic_write, digest
from build_session import verify_files
from fh2_pvs import read_root60, write_root60

SOURCE_CATALOG = "6cae7ce34b7b231508b69cc4042964c8e5ae18c0a7ec5f3699201eed0cb3c8cf"
REFERENCE_REPORT = "6a45d87b77a94445ec9af92c604a8c67b3581c98e49e468dc0334426db595b1d"
RELEASE_CATALOG = "39bd9dc62f41e2e7b0a87da5564542e7c9a152704b190954cf4ed75174e6f081"
RELEASE_ROOT = "17f4cdd7a75f459f86aa2deccb1de2f68fa02bc223e296d61c500082d4a90eed"
INITIAL_FLAGS = {0x0FFF0004, 0x0FFF0204, 0x4FFF0044}
MODEL_SETTINGS = Path(__file__).resolve().parents[1] / "tracks" / "dunsfold" / "mirror-models.json"


def enable_mirror(draws, index, model):
    if not 0 <= index < len(draws) or draws[index]["model_id"] != model:
        raise ValueError("Mirror selection does not match the source draw")
    draw = draws[index]
    record = bytearray.fromhex(draw["source_record"])
    flags = struct.unpack_from("<Q", record, 4)[0]
    if flags & 8:
        raise ValueError("Mirror selection was already enabled")
    struct.pack_into("<Q", record, 4, flags | 8)
    draw["source_record"] = record.hex()


def apply_mirrors(root, report):
    draws = root["primary_draws"]
    initial = [(i, draw["model_id"]) for i, draw in enumerate(draws)
               if struct.unpack_from("<Q", bytes.fromhex(draw["source_record"]), 4)[0] in INITIAL_FLAGS]
    if len(initial) != 783:
        raise ValueError("Unexpected initial mirror selection")
    selected = set()

    def stage(entries, expected):
        new = 0
        for index, model in entries:
            if not 0 <= index < len(draws) or draws[index]["model_id"] != model:
                raise ValueError("Mirror selection does not match the source draw")
            if index not in selected:
                enable_mirror(draws, index, model)
                selected.add(index)
                new += 1
        if new != expected:
            raise ValueError("Unexpected mirror stage selection count")

    stage(initial, 783)
    models = set(report["mirror_opaque_surface_test"]["model_ids"])
    stage([(i, draw["model_id"]) for i, draw in enumerate(draws) if draw["model_id"] in models], 72)
    stage(report["mirror_paved_surface_test"]["draws"], 81)
    for key, fields, count in (("mirror_spawn_surfaces_and_buildings_test", ("paving", "buildings"), 37),
                               ("mirror_scenery_test", ("buildings",), 15)):
        stage([(row["draw"], row["model"]) for field in fields for row in report[key][field]], count)
    return len(selected)


def apply_model_settings(root, model_ids):
    if (len(model_ids) != 205 or any(type(model) is not int or model < 0 for model in model_ids)
            or len(set(model_ids)) != len(model_ids)):
        raise ValueError("Invalid Dunsfold mirror model settings")
    draws = root["primary_draws"]
    initial = [(i, draw["model_id"]) for i, draw in enumerate(draws)
               if struct.unpack_from("<Q", bytes.fromhex(draw["source_record"]), 4)[0] in INITIAL_FLAGS]
    wanted = set(model_ids)
    additional = [(i, draw["model_id"]) for i, draw in enumerate(draws) if draw["model_id"] in wanted]
    if (len(initial) != 783 or len(additional) != len(wanted)
            or {model for _, model in additional} != wanted
            or {index for index, _ in initial} & {index for index, _ in additional}):
        raise ValueError("Mirror model settings do not match the source draws")
    for index, model in initial + additional:
        enable_mirror(draws, index, model)
    return len(initial) + len(additional)


def build_from_settings(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if not source.is_dir() or output.exists() or source in output.parents or output in source.parents:
        raise ValueError("Source must exist and output must be a new separate directory")
    report = json.loads((source / "media.json").read_text(encoding="utf-8"))
    catalog = source / report["catalog_name"]
    if (report["catalog_sha256"] != SOURCE_CATALOG or digest(catalog) != SOURCE_CATALOG
            or media_catalog(report["media_name"], report["files"]) != catalog.read_bytes()):
        raise ValueError("Input is not the verified Dunsfold media")
    verify_files(source, report)
    model_ids = json.loads(MODEL_SETTINGS.read_text(encoding="utf-8"))["additional_model_ids"]
    relative = Path(PureWindowsPath(report["override_relative_path"]))
    root_relative = relative / "ribbon_00" / (report["media_name"] + "_00.pvs")
    root = read_root60((source / root_relative).read_bytes())
    if apply_model_settings(root, model_ids) != 988:
        raise ValueError("Unexpected total mirror selection")
    data = write_root60(root)
    if sha256(data).hexdigest() != RELEASE_ROOT:
        raise ValueError("Rebuilt root does not match 0.7.3")
    matching = [row for row in report["files"] if Path(PureWindowsPath(row["path"])) == root_relative]
    if len(matching) != 1:
        raise ValueError("Media inventory must contain the world root exactly once")
    matching[0].update(bytes=len(data), sha256=RELEASE_ROOT)
    catalog_data = media_catalog(report["media_name"], report["files"])
    if sha256(catalog_data).hexdigest() != RELEASE_CATALOG:
        raise ValueError("Rebuilt catalogue does not match 0.7.3")
    report["catalog_sha256"] = RELEASE_CATALOG
    report["mirror_reconstruction"] = {"initial_flag_draws": 783, "additional_model_draws": 205}
    shutil.copytree(source, output, copy_function=_link_or_copy)
    atomic_write(output / root_relative, data)
    verify_files(output, report)
    atomic_write(output / report["catalog_name"], catalog_data)
    atomic_write(output / "media.json", (json.dumps(report, indent=2) + "\n").encode("utf-8"))
    return RELEASE_CATALOG


def build(source, reference_report, output):
    source, reference_report, output = (Path(path).resolve() for path in (source, reference_report, output))
    if (not source.is_dir() or not reference_report.is_file() or output.exists()
            or source in output.parents or output in source.parents
            or output in reference_report.parents):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    source_report = json.loads((source / "media.json").read_text(encoding="utf-8"))
    source_catalog = source / source_report["catalog_name"]
    if (source_report["catalog_sha256"] != SOURCE_CATALOG or digest(source_catalog) != SOURCE_CATALOG
            or media_catalog(source_report["media_name"], source_report["files"]) != source_catalog.read_bytes()
            or digest(reference_report) != REFERENCE_REPORT):
        raise ValueError("Inputs are not the verified Dunsfold media and reference report")
    verify_files(source, source_report)
    report_bytes = reference_report.read_bytes()
    report = json.loads(report_bytes)
    relative = Path(PureWindowsPath(source_report["override_relative_path"]))
    root_relative = relative / "ribbon_00" / (source_report["media_name"] + "_00.pvs")
    root = read_root60((source / root_relative).read_bytes())
    if apply_mirrors(root, report) != 988:
        raise ValueError("Unexpected total mirror selection")
    data = write_root60(root)
    if sha256(data).hexdigest() != RELEASE_ROOT:
        raise ValueError("Rebuilt root does not match 0.7.3")
    catalog = media_catalog(report["media_name"], report["files"])
    if report["catalog_sha256"] != RELEASE_CATALOG or sha256(catalog).hexdigest() != RELEASE_CATALOG:
        raise ValueError("Reference report does not describe the 0.7.3 catalogue")

    shutil.copytree(source, output, copy_function=_link_or_copy)
    atomic_write(output / root_relative, data)
    verify_files(output, report)
    atomic_write(output / report["catalog_name"], catalog)
    atomic_write(output / "media.json", report_bytes)
    return RELEASE_CATALOG


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--reference-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print("catalog_sha256 " + build(args.source, args.reference_report, args.output))
