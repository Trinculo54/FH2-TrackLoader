"""Reproduce the 0.7.4 outdoor Garage from the verified 0.7.3-derived pack."""
import argparse
import configparser
import json
import math
from pathlib import Path, PureWindowsPath
import shutil
import xml.etree.ElementTree as ET

from build_dunsfold_garage import OUTDOOR_ROOM, ROUTE, add_locators, build_map_profiles, update_visit
from build_dunsfold_helipad import EXPECTED_CATALOG as SOURCE_WORLD
from build_media import media_catalog
from build_prop_test import _link_or_copy, atomic_write, digest
from build_session import verify_files
from build_visit import xml_bytes
from stage_studio_outpost import ENTITY, add_outpost, ground

SOURCE_VISIT = "80265ea617455f5efdccb321683339ceea052cb987bdf9efb1fbe97aaf366629"
REGISTRATION = "56d370cd5a71e78a48a64964bd71cdc20737e0c3caed0d0c9ba39be6f7bee6aa"
RELEASE_WORLD = "66509f943cd60ff05dcad8188d119330a4029984f1aecbe5ccf57c75ba43bdea"
RELEASE_VISIT = "fd9e7d874b39094b9cef66e5aa737339148ba53c1a61995f653b4c7092b500ac"


def prepare_entrance(root, group, height, stock_entities):
    if root.find(f"entity[@id='{ENTITY}']") is not None or root.find(
            f"entity[@id='{ENTITY}_minimap']") is not None:
        raise ValueError("Source already contains a studio outpost")
    add_outpost(root, group, height, stock_entities)
    entrance = root.find(f"entity[@id='{ENTITY}']")
    entrance.set("template", "activation_location_festival")
    for component in list(entrance.findall("component")):
        entrance.remove(component)
    entrance.find("property[@component='prompt'][@id='SpawnTriggerZone']").set("value", "true")
    index = list(entrance).index(entrance.find("property[@component='map_element'][@id='FilterType']"))
    for offset, (name, value) in enumerate((
            ("CollectionName", "Route0"), ("LocatorName", "topgear_studio_preview"),
            ("FallbackPosition", ",".join(map(str, OUTDOOR_ROOM))))):
        entrance.insert(index + offset, ET.Element("property", component="car_place", id=name, value=value))
    index = list(entrance).index(
        entrance.find("property[@component='fast_travel_locator'][@id='FallbackPosition']"))
    entrance.insert(index, ET.Element("property", component="feature_toggle",
                                      id="FeatureId", value="festival_location_garage"))


def build(source, stock_media, output):
    source, stock_media, output = (Path(path).resolve() for path in (source, stock_media, output))
    if (not source.is_dir() or not stock_media.is_dir() or output.exists()
            or source in output.parents or output in source.parents
            or stock_media in output.parents or output in stock_media.parents):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    media, visit = source / "media", source / "visit"
    world_report = json.loads((media / "media.json").read_text(encoding="utf-8"))
    visit_report = json.loads((visit / "visit.json").read_text(encoding="utf-8"))
    manifest = configparser.ConfigParser(interpolation=None)
    manifest.read(source / "track.ini", encoding="utf-8-sig")
    if (world_report["catalog_sha256"] != SOURCE_WORLD or digest(media / "media.catalog") != SOURCE_WORLD
            or digest(visit / "media.catalog") != SOURCE_VISIT
            or digest(source / "registration.sql") != REGISTRATION
            or manifest["Track"]["Version"] != "0.7.3"
            or manifest["Media"]["CatalogSha256"] != SOURCE_WORLD
            or manifest["Experimental"]["VisitCatalogSha256"] != SOURCE_VISIT
            or manifest["Experimental"]["RegistrationSha256"] != REGISTRATION
            or manifest["Experimental"]["SaveDuringVisit"] != "1"):
        raise ValueError("Source is not the verified 0.7.3-derived pack")
    verify_files(media, world_report)
    verify_files(visit, visit_report)
    source_root = media / Path(PureWindowsPath(world_report["override_relative_path"]))
    height = ground(source_root)["height"]
    if not math.isfinite(height):
        raise ValueError("Invalid ground height")

    pack = output / "TopGear"
    shutil.copytree(source, pack, copy_function=_link_or_copy)
    group = visit_report["lifecycle_namespace"]
    entity_path = pack / "visit" / "mediaoverride" / "EntityModel" / f"entities_{group}_native_race.xml"
    entities = ET.parse(entity_path).getroot()
    prepare_entrance(entities, group, height, stock_media / "EntityModel.zip")
    payload = xml_bytes(entities)
    atomic_write(entity_path, payload)
    entity_row = next(row for row in visit_report["files"] if row["media_path"] ==
                      f"EntityModel\\entities_{group}_native_race.xml")
    entity_row.update(bytes=len(payload), sha256=digest(entity_path))
    atomic_write(pack / "visit" / "visit.json", (json.dumps(visit_report, indent=2) + "\n").encode())
    visit_hash = update_visit(pack, OUTDOOR_ROOM, outdoor=True)

    target_root = pack / "media" / Path(PureWindowsPath(world_report["override_relative_path"]))
    add_locators(source_root, target_root, OUTDOOR_ROOM, preview_height=0)
    new_path = rf"mediaoverride\tracks\TopGearCPS\trackroutes\route{ROUTE}.nt"
    virtual = new_path.removeprefix("mediaoverride\\")
    world_report["files"].append({"path": new_path, "media_path": virtual,
                                  "game_media_path": "game:\\media\\" + virtual,
                                  "override_relative_path": new_path})
    for row in world_report["files"]:
        path = pack / "media" / Path(PureWindowsPath(row["path"]))
        row.update(bytes=path.stat().st_size, sha256=digest(path))
    catalog = media_catalog("TopGearCPS", world_report["files"])
    atomic_write(pack / "media" / "media.catalog", catalog)
    world_hash = digest(pack / "media" / "media.catalog")
    if world_hash != RELEASE_WORLD or visit_hash != RELEASE_VISIT:
        raise ValueError("Rebuilt catalogues do not match the 0.7.4 reference")
    world_report["catalog_sha256"] = world_hash
    world_report["garage"] = {"route": ROUTE, "preview": OUTDOOR_ROOM,
                              "visibility_zones": [], "live_verified": False}
    atomic_write(pack / "media" / "media.json", (json.dumps(world_report, indent=2) + "\n").encode())

    ini = (pack / "track.ini").read_text(encoding="utf-8-sig")
    replacements = {"Version": "0.7.4", "CatalogSha256": world_hash,
                    "VisitCatalogSha256": visit_hash, "SaveDuringVisit": "0"}
    lines = []
    for line in ini.splitlines():
        name = line.partition("=")[0].strip()
        lines.append(f"{name} = {replacements[name]}" if name in replacements else line)
    atomic_write(pack / "track.ini", ("\n".join(lines) + "\n").encode())
    build_map_profiles(stock_media / "ui", output / "TrackLoaderMapProfiles")
    return world_hash, visit_hash


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-track", type=Path, required=True)
    parser.add_argument("--stock-media", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    world, visit = build(args.source_track, args.stock_media, args.output)
    print(f"world_catalog_sha256 {world}\nvisit_catalog_sha256 {visit}")
