"""Reconstruct the 0.7.0 Dunsfold visit from a freshly generated visit."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path, PureWindowsPath
import shutil
import tempfile
import xml.etree.ElementTree as ET

from build_dunsfold_073_pack import SOURCE_REPORT, SOURCE_VISIT
from build_prop_test import _link_or_copy, atomic_write, digest
from build_session import verify_files, write_visit_catalog
from build_visit import lifecycle_paths, xml_bytes

INPUT_VISIT = "7217f1aaa4b5ccf32ce4c39132755464084ff15116e0efa814d0726a8bb29eba"
GROUP = "trackloadercps"
RACE_GROUP = "entities_" + GROUP + "_native_race"


def add_native_race(flow_data, route_data):
    flow = ET.fromstring(flow_data)
    if flow.tag != "stategroup" or flow.get("id") != GROUP:
        raise ValueError("Expected the Dunsfold visit stateflow")
    enter = flow.find("state[@id='enter']")
    if enter is None or any(node.get("entity_group_file") == RACE_GROUP for node in enter.findall("node")):
        raise ValueError("Expected an entry flow without a native race group")
    ET.SubElement(enter, "node", {
        "state": "global.load_entity_group", "entity_group_file": RACE_GROUP,
        "wait_for_state_machine_exit": "false", "allow_replace_if_group_exists": "true",
    })

    route = ET.fromstring(route_data)
    autoshow = route.findall("entity[@id='autoshow']")
    if (route.tag != "entity_group" or route.get("id") != "track_route" or len(autoshow) != 1
            or route.find("entity[@id='trackloadercps_native_race_options']") is not None):
        raise ValueError("Expected the fresh Dunsfold static route")
    route.remove(autoshow[0])
    options = ET.SubElement(route, "entity", {"id": "trackloadercps_native_race_options"})
    ET.SubElement(options, "component", {"type": "RaceOptionsComponent", "id": "race_options"})
    career = ET.SubElement(options, "component", {"type": "CareerRaceOptionsComponent",
                                                   "id": "career_race_options"})
    ET.SubElement(career, "property", {"id": "EventRaceId", "value": "900000"})

    race = ET.Element("entity_group", {"id": "track_route"})
    launcher = ET.SubElement(race, "entity", {"id": "trackloadercps_native_race_launcher"})
    machine = ET.SubElement(launcher, "component", {"type": "GameStateMachineComponent",
                                                    "id": "race_activation_flow"})
    ET.SubElement(machine, "property", {
        "id": "TargetFlow", "value": "race_debug_activation.launch_from_cmd_line_without_cars"})
    return xml_bytes(flow), xml_bytes(route), xml_bytes(race).replace(b"\n", b"\r\n")


def build(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if (not source.is_dir() or output.exists() or not output.parent.is_dir()
            or source == output or source in output.parents or output in source.parents):
        raise ValueError("Source must exist and output must be a new separate directory")
    report = json.loads((source / "visit.json").read_text(encoding="utf-8"))
    if report["media_name"] != "TopGearCPS" or report["lifecycle_namespace"] != GROUP:
        raise ValueError("Expected a fresh Dunsfold visit")
    if verify_files(source, report) != lifecycle_paths(GROUP):
        raise ValueError("Expected the five fresh Dunsfold visit files")
    expected = {row["media_path"].casefold() for row in report["files"]}
    override = source / "mediaoverride"
    actual = {str(path.relative_to(override)).replace("/", "\\").casefold()
              for path in override.rglob("*") if path.is_file()}
    if actual != expected:
        raise ValueError("Source override files differ from the visit report")
    catalog = "TLCPS-VISIT-1\tTopGearCPS\n" + "".join(
        f'{row["sha256"]}\t{row["bytes"]}\t{row["media_path"]}\n' for row in report["files"])
    if sha256(catalog.encode("ascii")).hexdigest() != INPUT_VISIT:
        raise ValueError("Source visit does not match the fresh reference")
    if (source / "media.catalog").exists() and digest(source / "media.catalog") != INPUT_VISIT:
        raise ValueError("Source visit catalogue does not match its files")

    flow = "stateflow\\" + GROUP + ".xml"
    route = "EntityModel\\entities_" + GROUP + "_static_route.xml"
    race = "EntityModel\\" + RACE_GROUP + ".xml"
    read = lambda name: (override / Path(PureWindowsPath(name))).read_bytes()
    payloads = dict(zip((flow, route, race), add_native_race(read(flow), read(route))))
    for row in report["files"]:
        if row["media_path"] in payloads:
            data = payloads[row["media_path"]]
            row.update(bytes=len(data), sha256=sha256(data).hexdigest())
    race_data = payloads[race]
    report["files"].append({"media_path": race, "bytes": len(race_data),
                            "sha256": sha256(race_data).hexdigest()})
    report["custom_route_entities"] = 3
    report["native_race_test"] = {
        "event_id": 900000, "race_id": 900000, "track_id": 10000, "career_event_type_id": 1,
        "laps": 1, "ai_drivers": 0, "activation_flow": "race_debug_activation.launch_from_cmd_line_without_cars",
        "route_archive": "tracks\\TopGearCPS\\ribbon_00\\AI.zip", "in_game_verified": False,
    }
    report_bytes = (json.dumps(report, indent=2) + "\n").replace("\n", "\r\n").encode("utf-8")
    if sha256(report_bytes).hexdigest() != SOURCE_REPORT:
        raise ValueError("Reconstructed visit report does not match 0.7.0")

    with tempfile.TemporaryDirectory(prefix="dunsfold-070-visit-", dir=output.parent) as temp:
        assembled = Path(temp) / "visit"
        shutil.copytree(source, assembled, copy_function=_link_or_copy)
        for name, data in payloads.items():
            path = assembled / "mediaoverride" / Path(PureWindowsPath(name))
            atomic_write(path, data)
        atomic_write(assembled / "visit.json", report_bytes)
        (assembled / "media.catalog").unlink(missing_ok=True)
        write_visit_catalog(assembled, report, "TopGearCPS")
        if digest(assembled / "media.catalog") != SOURCE_VISIT:
            raise ValueError("Reconstructed visit catalogue does not match 0.7.0")
        os.replace(assembled, output)
    return SOURCE_VISIT


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print("visit_catalog_sha256 " + build(args.source, args.output))
