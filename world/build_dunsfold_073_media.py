"""Reproduce the Dunsfold 0.7.3 HUD route and LOD links from the 0.7.0 world."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import shutil
import struct

from build_media import media_catalog
from build_prop_test import _link_or_copy, atomic_write, digest
from build_session import verify_files
from fh2_pvs import read_root60, write_root60
from openworld_navigation import read_navw, validate_closed_road, write_navw
from scene_minimap import minimap_route

SOURCE_CATALOG = "429a1538b39229f410a1d59f9065270f6e2fa6cb32dd3102e9a6d0980afea404"
RELEASE_NAV = "294c083cd42c3aeb7fbbd4f853d17472cc646940ca4b12277f1eb5380f6d6e3e"
LOD_ROOT = "76638dd393bf3571f2cea713e570fc082e4022e1f4d66d87ecf22cb604481c80"


def rebuild_navigation(data):
    source = read_navw(data)
    points = [list(row[3:6]) for row in
              struct.iter_unpack("<2qI3f2I", bytes.fromhex(source["tables"][0]["data"]))]
    validate_closed_road(source, points, "a")
    world = minimap_route(points, source["stamp"], segment_length=12, road_type="b")
    return write_navw(world), world["counts"][1]


def repair_placement_lods(root):
    draws = root["primary_draws"]
    placements = defaultdict(list)
    for index, draw in enumerate(draws):
        placements[(draw["model_id"], tuple(draw["position"]), tuple(draw["rotation_rows"]))].append(index)
    changed_bands, unresolved = 0, 0
    for index, draw in enumerate(draws):
        references = root["groups"][draw["model_id"]]["references"]
        if references == [0xFFFFFFFF] * 4:
            continue
        offsets = []
        for model in references:
            if model == 0xFFFFFFFF:
                offsets.append(127)
                continue
            key = (model, tuple(draw["position"]), tuple(draw["rotation_rows"]))
            matches = [candidate for candidate in placements[key] if -127 <= candidate - index <= 126]
            if len(matches) != 1:
                unresolved += 1
                break
            offsets.append((matches[0] - index) & 255)
        if len(offsets) == 4:
            changed_bands += sum(before != after for before, after in zip(bytes.fromhex(draw["metadata"]), offsets))
            draw["metadata"] = bytes(offsets).hex()
    return changed_bands, unresolved


def build(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if not source.is_dir() or output.exists() or source in output.parents or output in source.parents:
        raise ValueError("Source media must exist and output must be a new separate directory")
    report = json.loads((source / "media.json").read_text(encoding="utf-8"))
    catalog = source / report["catalog_name"]
    if (report["catalog_sha256"] != SOURCE_CATALOG or digest(catalog) != SOURCE_CATALOG
            or media_catalog(report["media_name"], report["files"]) != catalog.read_bytes()):
        raise ValueError("Source is not the verified 0.7.0 world")
    verify_files(source, report)
    relative = Path(PureWindowsPath(report["override_relative_path"]))
    nav_relative = relative / "ribbon_00" / (report["media_name"] + "_00.nav")
    data, segments = rebuild_navigation((source / nav_relative).read_bytes())
    if segments != 205 or sha256(data).hexdigest() != RELEASE_NAV:
        raise ValueError("Rebuilt navigation does not match the 0.7.3 reference")
    root_relative = relative / "ribbon_00" / (report["media_name"] + "_00.pvs")
    root = read_root60((source / root_relative).read_bytes())
    changed_bands, unresolved = repair_placement_lods(root)
    root_data = write_root60(root)
    if changed_bands != 466 or sha256(root_data).hexdigest() != LOD_ROOT:
        raise ValueError("Rebuilt placement LODs do not match the verified intermediate")
    for path, payload, expected in ((nav_relative, data, RELEASE_NAV), (root_relative, root_data, LOD_ROOT)):
        row = next(row for row in report["files"] if Path(PureWindowsPath(row["path"])) == path)
        row.update(bytes=len(payload), sha256=expected)
    updated_catalog = media_catalog(report["media_name"], report["files"])
    report["hud_minimap_segments"] = segments
    report["placement_lod_link_reconstruction"] = {
        "changed_bands": changed_bands, "unresolved_draws": unresolved}
    report["catalog_sha256"] = sha256(updated_catalog).hexdigest()

    shutil.copytree(source, output, copy_function=_link_or_copy)
    atomic_write(output / nav_relative, data)
    atomic_write(output / root_relative, root_data)
    atomic_write(output / report["catalog_name"], updated_catalog)
    atomic_write(output / "media.json", (json.dumps(report, indent=2) + "\n").encode())
    return report["catalog_sha256"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print("catalog_sha256 " + build(args.source, args.output))
