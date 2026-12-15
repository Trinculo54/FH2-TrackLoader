"""Assemble the 0.7.3 pack from the 0.7.0 pack and reconstructed world."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PureWindowsPath
import shutil
import tempfile
import xml.etree.ElementTree as ET

from build_dunsfold_073_media import SOURCE_CATALOG
from build_dunsfold_073_mirrors import RELEASE_CATALOG
from build_media import media_catalog
from build_prop_test import _link_or_copy, atomic_write, digest
from build_session import verify_files, write_visit_catalog
from build_visit import add_autoshow_reference, xml_bytes

SOURCE_VISIT = "b62a2ff6064e853b171cd2be164b5ddaedaa00319f8c2e3d94cec2c7389aba8d"
RELEASE_VISIT = "80265ea617455f5efdccb321683339ceea052cb987bdf9efb1fbe97aaf366629"
SOURCE_REPORT = "a50ca3753f21bbca7ed5d931bcdae7c2ed8d105961e12b27ef08fcc19f01d221"
RELEASE_REPORT = "9602c19f41604007cb16270b38a5715a9c3298b839a6d97ed48ada63c05e62be"
SOURCE_MANIFEST = "42a72acda5a4c6cc993aaba5c72c7a4f6ecfe4c614721bb2b27dcece6716a24c"
RELEASE_MANIFEST = "edb2f565cbb5ca9bf5db7515b8916555083d3b084212ff770f16d33449d86219"
REGISTRATION = "56d370cd5a71e78a48a64964bd71cdc20737e0c3caed0d0c9ba39be6f7bee6aa"
MAPS = {
    "pausemap.swatchbin": "497873ce5ae44299040efcd8e19153bef8975b6de2827db2d06d02a2917bbf93",
    "pausemap-high.bin": "1a09af060c7e37b8357deb80d610fec0963b582cfca0fc3b77ccf582a2be19c6",
}


def add_autoshow(data):
    root = ET.fromstring(data)
    if root.tag != "entity_group" or root.find("entity[@id='autoshow']") is not None:
        raise ValueError("Expected an entity group without an autoshow")
    add_autoshow_reference(root)
    return xml_bytes(root)


def rebuild_visit(visit, report):
    group = report["lifecycle_namespace"]
    for suffix in ("static_route", "native_race"):
        relative = f"EntityModel\\entities_{group}_{suffix}.xml"
        row = next(row for row in report["files"] if row["media_path"] == relative)
        path = visit / "mediaoverride" / Path(PureWindowsPath(relative))
        data = add_autoshow(path.read_bytes())
        atomic_write(path, data)
        row.update(bytes=len(data), sha256=sha256(data).hexdigest())
    catalog = visit / "media.catalog"
    catalog.unlink()
    write_visit_catalog(visit, report, report["media_name"])
    if digest(catalog) != RELEASE_VISIT:
        raise ValueError("Rebuilt visit catalogue does not match 0.7.3")
    report["catalog_sha256"] = RELEASE_VISIT
    data = json.dumps(report, indent=2).replace("\n", "\r\n").encode()
    if sha256(data).hexdigest() != RELEASE_REPORT:
        raise ValueError("Rebuilt visit report does not match 0.7.3")
    atomic_write(visit / "visit.json", data)


def verify_release_media(media, maps):
    world_report = json.loads((media / "media.json").read_text(encoding="utf-8"))
    catalog = media / world_report["catalog_name"]
    if (world_report["catalog_sha256"] != RELEASE_CATALOG
            or digest(catalog) != RELEASE_CATALOG
            or media_catalog(world_report["media_name"], world_report["files"]) != catalog.read_bytes()
            or any(digest(maps / name) != checksum for name, checksum in MAPS.items())):
        raise ValueError("Inputs do not match the verified 0.7.0 and 0.7.3 references")
    verify_files(media, world_report)


def upgrade_manifest(ini):
    replacements = {
        "Version = 0.7.0-beta.4": "Version = 0.7.3",
        "CatalogSha256 = " + SOURCE_CATALOG: "CatalogSha256 = " + RELEASE_CATALOG,
        "VisitCatalogSha256 = " + SOURCE_VISIT: "VisitCatalogSha256 = " + RELEASE_VISIT,
        "Size = 600\nOffsetX = -700\nOffsetZ = -254":
            "Size = 880\nOffsetX = -840\nOffsetZ = -300\nZoomNearFraction = 0.28",
        "5e1c2119479d783ae38b6b4167fdbdedc38ade52f2b5fe165323a49f0f1e8fd7": MAPS["pausemap.swatchbin"],
        "5ea5b3e0fa42a6da0a77b38409a988c45c5e4ba4f04e0c6616c4e6513385051d": MAPS["pausemap-high.bin"],
    }
    for old, new in replacements.items():
        if ini.count(old) != 1:
            raise ValueError("Unexpected 0.7.0 manifest setting: " + old)
        ini = ini.replace(old, new)
    manifest = ini.replace("\n", "\r\n").encode()
    if sha256(manifest).hexdigest() != RELEASE_MANIFEST:
        raise ValueError("Rebuilt manifest does not match 0.7.3")
    return manifest


def build(source, media, maps, output):
    source, media, maps, output = (Path(path).resolve() for path in (source, media, maps, output))
    if (not all(path.is_dir() for path in (source, media, maps)) or output.exists()
            or any(output in path.parents or path in output.parents or output == path
                   for path in (source, media, maps))):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    visit = source / "visit"
    visit_report = json.loads((visit / "visit.json").read_text(encoding="utf-8"))
    if (digest(source / "track.ini") != SOURCE_MANIFEST
            or digest(source / "registration.sql") != REGISTRATION
            or digest(visit / "media.catalog") != SOURCE_VISIT
            or digest(visit / "visit.json") != SOURCE_REPORT):
        raise ValueError("Inputs do not match the verified 0.7.0 and 0.7.3 references")
    verify_files(visit, visit_report)
    verify_release_media(media, maps)
    manifest = upgrade_manifest((source / "track.ini").read_text(encoding="utf-8-sig"))

    def ignore(directory, names):
        return ["media", "map"] if Path(directory).resolve() == source else []

    shutil.copytree(source, output, copy_function=_link_or_copy, ignore=ignore)
    shutil.copytree(media, output / "media", copy_function=_link_or_copy)
    (output / "map").mkdir()
    for name in MAPS:
        _link_or_copy(maps / name, output / "map" / name)
    rebuild_visit(output / "visit", visit_report)
    atomic_write(output / "track.ini", manifest)
    return RELEASE_CATALOG, RELEASE_VISIT


def build_components(session, source_media, visit, artwork, media, maps, output):
    from build_dunsfold_070_pack import ARTWORK, validate_components

    session, source_media, visit, artwork, media, maps, output = (
        Path(path).resolve() for path in (session, source_media, visit, artwork, media, maps, output))
    inputs = (session, source_media, visit, artwork, media, maps)
    if (not all(path.is_dir() for path in inputs) or output.exists() or not output.parent.is_dir()
            or any(output == path or output in path.parents or path in output.parents for path in inputs)):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    source_manifest, session_report = validate_components(session, source_media, visit, artwork)
    verify_release_media(media, maps)
    manifest = upgrade_manifest(source_manifest.decode("utf-8-sig").replace("\r\n", "\n"))
    visit_report = json.loads((visit / "visit.json").read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(prefix="dunsfold-073-pack-", dir=output.parent) as temp:
        pack = Path(temp) / "pack"
        pack.mkdir()
        shutil.copytree(media, pack / "media", copy_function=_link_or_copy)
        shutil.copytree(visit, pack / "visit", copy_function=_link_or_copy)
        (pack / "browser").mkdir()
        for name in ARTWORK:
            _link_or_copy(artwork / name, pack / "browser" / name)
        (pack / "map").mkdir()
        for name in MAPS:
            _link_or_copy(maps / name, pack / "map" / name)
        _link_or_copy(session / "registration.sql", pack / "registration.sql")
        (pack / "track.ini").write_bytes(manifest)
        (pack / "session.json").write_bytes(session_report)
        rebuild_visit(pack / "visit", visit_report)
        os.replace(pack, output)
    return RELEASE_CATALOG, RELEASE_VISIT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-track", type=Path, required=True)
    parser.add_argument("--world-media", type=Path, required=True)
    parser.add_argument("--pause-map", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    world, visit = build(args.source_track, args.world_media, args.pause_map, args.output)
    print(f"world_catalog_sha256 {world}\nvisit_catalog_sha256 {visit}")
