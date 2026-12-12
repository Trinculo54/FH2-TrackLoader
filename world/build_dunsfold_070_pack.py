"""Assemble the historical 0.7.0 Dunsfold pack from reconstructed components."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import tempfile

from build_dunsfold import REFERENCE_TRACK
from build_dunsfold_073_media import SOURCE_CATALOG
from build_dunsfold_073_pack import REGISTRATION, SOURCE_MANIFEST, SOURCE_REPORT, SOURCE_VISIT
from build_media import media_catalog
from build_prop_test import _link_or_copy, digest
from build_session import verify_files

SESSION_REPORT = "a2896a6de0d733072c946cd4003606a010b6fd06de4b75fd88e50bfb18ae7699"
ARTWORK = {
    "poster.swatchbin": "6988400c2c2fafd661719b1dcab9b63ebc21205dd3f5ec9ebc8b99f59f2cd68a",
    "logo.swatchbin": "a128d0c5c76493d410123292f59e4634f8e16931cb04cf39451c55948fb6624d",
}
MAPS = {
    "pausemap.swatchbin": "5e1c2119479d783ae38b6b4167fdbdedc38ade52f2b5fe165323a49f0f1e8fd7",
    "pausemap-high.bin": "5ea5b3e0fa42a6da0a77b38409a988c45c5e4ba4f04e0c6616c4e6513385051d",
}


def historical_manifest():
    manifest = REFERENCE_TRACK.read_text(encoding="utf-8-sig")
    changes = {
        "Version = 0.7.4": "Version = 0.7.0-beta.4",
        "CatalogSha256 = 66509f943cd60ff05dcad8188d119330a4029984f1aecbe5ccf57c75ba43bdea":
            "CatalogSha256 = " + SOURCE_CATALOG,
        "SaveDuringVisit = 0": "SaveDuringVisit = 1",
        "VisitCatalogSha256 = fd9e7d874b39094b9cef66e5aa737339148ba53c1a61995f653b4c7092b500ac":
            "VisitCatalogSha256 = " + SOURCE_VISIT,
        "Size = 880\nOffsetX = -840\nOffsetZ = -300\nZoomNearFraction = 0.28":
            "Size = 600\nOffsetX = -700\nOffsetZ = -254",
        "497873ce5ae44299040efcd8e19153bef8975b6de2827db2d06d02a2917bbf93": MAPS["pausemap.swatchbin"],
        "1a09af060c7e37b8357deb80d610fec0963b582cfca0fc3b77ccf582a2be19c6": MAPS["pausemap-high.bin"],
    }
    for old, new in changes.items():
        if manifest.count(old) != 1:
            raise ValueError("Unexpected release manifest setting: " + old)
        manifest = manifest.replace(old, new)
    data = manifest.replace("\n", "\r\n").encode("utf-8")
    if sha256(data).hexdigest() != SOURCE_MANIFEST:
        raise ValueError("Reconstructed manifest does not match 0.7.0")
    return data


def historical_session(data):
    report = json.loads(data)
    if (report["lifecycle_namespace"] != "trackloadercps" or report["save_during_visit"] is not False
            or report["career_changes_audited"] is not False or report["persistent_activation"] is not True):
        raise ValueError("Expected the guarded fresh session report")
    namespace = report.pop("lifecycle_namespace")
    report.pop("save_during_visit")
    report.pop("career_changes_audited")
    persistent = report.pop("persistent_activation")
    report["media_component"], report["visit_component"] = "media", "visit"
    report["lifecycle_namespace"], report["persistent_activation"] = namespace, persistent
    result = (json.dumps(report, indent=2) + "\n").replace("\n", "\r\n").encode("utf-8")
    if sha256(result).hexdigest() != SESSION_REPORT:
        raise ValueError("Reconstructed session report does not match 0.7.0")
    return result


def verify_overrides(component, report):
    expected = {name.casefold() for name in verify_files(component, report)}
    root = component / "mediaoverride"
    actual = {str(path.relative_to(root)).replace("/", "\\").casefold()
              for path in root.rglob("*") if path.is_file()}
    if expected != actual:
        raise ValueError("Component override files differ from its catalogue")


def validate_components(session, media, visit, artwork):
    world_report = json.loads((media / "media.json").read_text(encoding="utf-8"))
    visit_report = json.loads((visit / "visit.json").read_text(encoding="utf-8"))
    if (world_report["media_name"] != "TopGearCPS" or world_report["catalog_name"] != "media.catalog"
            or world_report["catalog_sha256"] != SOURCE_CATALOG
            or digest(media / "media.catalog") != SOURCE_CATALOG
            or media_catalog("TopGearCPS", world_report["files"]) != (media / "media.catalog").read_bytes()
            or digest(visit / "media.catalog") != SOURCE_VISIT
            or digest(visit / "visit.json") != SOURCE_REPORT
            or digest(session / "registration.sql") != REGISTRATION
            or any(digest(artwork / name) != checksum for name, checksum in ARTWORK.items())):
        raise ValueError("Inputs do not match the verified 0.7.0 references")
    verify_overrides(media, world_report)
    verify_overrides(visit, visit_report)
    return historical_manifest(), historical_session((session / "session.json").read_bytes())


def build(session, media, visit, artwork, maps, output):
    session, media, visit, artwork, maps, output = (
        Path(path).resolve() for path in (session, media, visit, artwork, maps, output))
    inputs = (session, media, visit, artwork, maps)
    if (not all(path.is_dir() for path in inputs) or output.exists() or not output.parent.is_dir()
            or any(output == path or output in path.parents or path in output.parents for path in inputs)):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    if any(digest(maps / name) != checksum for name, checksum in MAPS.items()):
        raise ValueError("Inputs do not match the verified 0.7.0 references")
    manifest, session_report = validate_components(session, media, visit, artwork)

    with tempfile.TemporaryDirectory(prefix="dunsfold-070-pack-", dir=output.parent) as temp:
        pack = Path(temp) / "pack"
        pack.mkdir()
        shutil.copytree(media, pack / "media", copy_function=_link_or_copy)
        shutil.copytree(visit, pack / "visit", copy_function=_link_or_copy)
        for directory, names, label in ((artwork, ARTWORK, "browser"), (maps, MAPS, "map")):
            destination = pack / label
            destination.mkdir()
            for name in names:
                _link_or_copy(directory / name, destination / name)
        _link_or_copy(session / "registration.sql", pack / "registration.sql")
        (pack / "track.ini").write_bytes(manifest)
        (pack / "session.json").write_bytes(session_report)
        os.replace(pack, output)
    return SOURCE_CATALOG, SOURCE_VISIT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("session", "media", "visit", "artwork", "maps", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    world, visit_hash = build(args.session, args.media, args.visit, args.artwork, args.maps, args.output)
    print(f"world_catalog_sha256 {world}\nvisit_catalog_sha256 {visit_hash}")
