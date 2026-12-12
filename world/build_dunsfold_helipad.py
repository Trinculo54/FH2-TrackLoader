"""Reproduce the Dunsfold 0.7.4 helipad material donor pass."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import struct

from build_media import media_catalog
from build_prop_test import _copy_pack, _update_track_catalog, atomic_write, digest
from build_session import verify_files
from fh2_pvs import read_root60, write_root60
from fh2_world import MiniZip, Resource, write_minizip
from prop_material_bundle import blobs, bundle

SOURCE_CATALOG = "a6b28a17849417f43a218c921444a938c8a14c5b86c3078457ebdb00a3648ae0"
EXPECTED_CATALOG = "0681f0671340be51cb131f2283adfdf7f0d21cc7654e9550731641e898accdfc"
TEXTURES = [842, 963, 991, 1042, 1694]


def replace_material(model, donor):
    target, donor_parts = list(blobs(model)), list(blobs(donor))

    def material(parts, name):
        found = [i for i, part in enumerate(parts)
                 if part[0] == b"ItaM" and
                 (b"emaN", 448, name) in part[3] and
                 (b"  dI", 64, struct.pack("<I", 3)) in part[3]]
        if len(found) != 1:
            raise ValueError("Expected one matching Dunsfold material slot")
        return found[0]

    target_index = material(target, b"Rd_002_10_ROAD_TOPG_PT03_019")
    donor_index = material(donor_parts, b"Rd_002_10_ROAD_TOPG_PT04_003")
    old = target[target_index]
    target[target_index] = (*old[:4], donor_parts[donor_index][4])
    return bundle(target)


def build(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if not source.is_dir() or output.exists() or source in output.parents or output in source.parents:
        raise ValueError("Source pack must exist and output must be a new separate directory")
    media = source / "media"
    report = json.loads((media / "media.json").read_text(encoding="utf-8"))
    if report["catalog_sha256"] != SOURCE_CATALOG or digest(media / report["catalog_name"]) != SOURCE_CATALOG:
        raise ValueError("Source is not the verified 0.7.3 smashable-props build")
    if report.get("helipad_concrete_donor"):
        raise ValueError("Source already has the helipad donor")
    verify_files(media, report)
    relative = Path(PureWindowsPath(report["override_relative_path"]))
    source_root = media / relative
    root_path = Path("ribbon_00") / "TopGearCPS_00.pvs"
    root = read_root60((source_root / root_path).read_bytes())
    target_textures = root["groups"][330]["textures"]
    donor_textures = root["groups"][604]["textures"]
    if not set(TEXTURES).issubset(donor_textures):
        raise ValueError("Helipad donor group is missing expected textures")
    target_textures.extend(texture for texture in TEXTURES if texture not in target_textures)
    updated_root = write_root60(root)

    keys = [row[0] for row in struct.iter_unpack("<I", (source_root / "ChunkMap0.dat").read_bytes())]
    archive = MiniZip(source_root / "GeoChunk0.minizip")
    if len(keys) != len(archive.entries) or len(set(keys)) != len(keys):
        raise ValueError("Invalid source chunk map")
    lookup = {key: i for i, key in enumerate(keys)}
    target_key, donor_key = 0x0400014A, 0x0400025C
    if target_key not in lookup or donor_key not in lookup:
        raise ValueError("Helipad model or donor model is missing")
    updated_model = replace_material(archive.read(lookup[target_key]), archive.read(lookup[donor_key]))

    _copy_pack(source, output, source_root)
    output_media, output_root = output / "media", output / "media" / relative
    resources = [Resource(str(i), key & 0xFFFFFF, key >> 24) for i, key in enumerate(keys)]
    def read_resource(resource):
        index = int(resource.name)
        return updated_model if keys[index] == target_key else archive.read(index)
    chunk_map = write_minizip(output_root / "GeoChunk0.minizip", resources, read_resource,
                              folder_starts=range(len(resources)))
    if chunk_map != (source_root / "ChunkMap0.dat").read_bytes():
        raise ValueError("Helipad pass changed the chunk map")
    atomic_write(output_root / root_path, updated_root)
    changed = {str(relative / root_path), str(relative / "GeoChunk0.minizip")}
    for row in report["files"]:
        if row["path"] in changed:
            path = output_media / Path(PureWindowsPath(row["path"]))
            row["bytes"], row["sha256"] = path.stat().st_size, digest(path)
            changed.remove(row["path"])
    if changed:
        raise ValueError("Media inventory is missing a changed file")
    report["helipad_concrete_donor"] = {"model": 330, "slot": 3, "donor": 604, "textures": TEXTURES}
    catalog = media_catalog(report["media_name"], report["files"])
    atomic_write(output_media / report["catalog_name"], catalog)
    report["catalog_sha256"] = digest(output_media / report["catalog_name"])
    if report["catalog_sha256"] != EXPECTED_CATALOG:
        raise ValueError("Rebuilt helipad catalogue does not match the RC10 reference")
    atomic_write(output_media / "media.json", (json.dumps(report, indent=2) + "\n").encode("utf-8"))
    _update_track_catalog(output / "track.ini", report["catalog_sha256"])
    return report["catalog_sha256"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-track", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print("catalog_sha256 " + build(args.source_track, args.output))
