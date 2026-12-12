"""Reconstruct the 0.7.0 Dunsfold world from a converted candidate and owned assets."""
import argparse
import copy
from hashlib import sha256
import json
import os
from pathlib import Path, PureWindowsPath
import shutil
import tempfile
import xml.etree.ElementTree as ET

from build_dunsfold_073_media import SOURCE_CATALOG
from build_media import media_catalog
from build_openworld import build as build_navigation
from build_prop_test import _link_or_copy, atomic_write, digest
from build_session import verify_files

MEDIA_NAME = "TopGearCPS"
LOCATORS = (
    ("exit1", "287.577", "0.384", "195.185"),
    ("exit2", "292.223267", "0.384", "199.106556"),
    ("start1", "276.760", "0.275", "208.001"),
    ("start2", "281.406267", "0.275", "211.922556"),
)
SETTINGS = ("ToneMapCockpitExposure", "Cubemap", "MaxCubemapInShadow", "CockpitFilmicTone")


def reconstruct_settings(candidate, anthem):
    root = ET.fromstring(candidate)
    stock = ET.fromstring(anthem)
    lighting = root.findall("SHLighting")
    if len(lighting) != 1 or "CockpitHemisphericalScalar" not in lighting[0].attrib:
        raise ValueError("Expected one SHLighting element with a cockpit scalar")
    lighting[0].set("CockpitHemisphericalScalar", "32.000000")
    for tag in SETTINGS:
        current, donor = root.findall(tag), stock.findall(tag)
        if len(current) != 1 or len(donor) != 1:
            raise ValueError("Expected exactly one settings element: " + tag)
        index = list(root).index(current[0])
        root.remove(current[0])
        root.insert(index, copy.deepcopy(donor[0]))
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def reconstruct_locators():
    rows = ["<TrackLocators>"]
    for name, x, y, z in LOCATORS:
        rows.extend((
            "\t<Locator Version='2'>",
            f"\t\t<Name value='bucket_list_slot_63_{name}'/>",
            "\t\t<GUID value='0'/>",
            '\t\t<SceneTransform value._11="-0.764189" value._12="0.0" value._13="-0.644993" '
            'value._14="0" value._21="0.0" value._22="1.0" value._23="0.0" value._24="0" '
            'value._31="0.644993" value._32="0.0" value._33="-0.764189" value._34="0" '
            f'value._41="{x}" value._42="{y}" value._43="{z}" value._44="1" />',
            "\t\t<AttachTo/>",
            "\t</Locator>",
        ))
    return ("\r\n".join(rows + ["</TrackLocators>", ""])).encode("ascii")


def build(candidate, source_ai, source_collision, anthem_settings, output):
    candidate, source_ai, source_collision, anthem_settings, output = (
        Path(path).resolve() for path in (candidate, source_ai, source_collision, anthem_settings, output)
    )
    inputs = (candidate, source_ai, source_collision, anthem_settings)
    if (not candidate.is_dir() or not all(path.is_file() for path in inputs[1:])
            or output.exists() or not output.parent.is_dir()
            or any(output == path or output in path.parents or path in output.parents for path in inputs)):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    report = json.loads((candidate / "media.json").read_text(encoding="utf-8"))
    if report["media_name"] != MEDIA_NAME or report["catalog_name"] != "media.catalog":
        raise ValueError("Expected TopGearCPS media and a standard catalogue")
    original_catalog = candidate / report["catalog_name"]
    if (digest(original_catalog) != report["catalog_sha256"]
            or media_catalog(MEDIA_NAME, report["files"]) != original_catalog.read_bytes()):
        raise ValueError("Candidate catalogue does not match its report")
    declared = {name.casefold() for name in verify_files(candidate, report)}
    override_root = candidate / "mediaoverride"
    actual = {str(path.relative_to(override_root)).replace("/", "\\").casefold()
              for path in override_root.rglob("*") if path.is_file()}
    if actual != declared:
        raise ValueError("Candidate override files differ from the catalogue")
    relative = Path("mediaoverride") / "tracks" / MEDIA_NAME
    if Path(PureWindowsPath(report["override_relative_path"])) != relative:
        raise ValueError("Unexpected media override path")

    with tempfile.TemporaryDirectory(prefix="dunsfold-070-", dir=output.parent) as temp:
        work = Path(temp)
        navigation = work / "navigation"
        build_navigation(source_ai, source_collision, navigation, "a")
        payloads = {
            "TrackSettings.xml": reconstruct_settings(
                (candidate / relative / "TrackSettings.xml").read_bytes(), anthem_settings.read_bytes()),
            "ribbon_00\\TopGearCPS_00.nav": (navigation / "TopGearCPS_00.nav").read_bytes(),
            "ribbon_00\\AI.zip": source_ai.read_bytes(),
            "trackroutes\\bucket_challenges_startend_locations.nt": reconstruct_locators(),
        }
        rows = {}
        for row in report["files"]:
            name = row["media_path"]
            override = str(PureWindowsPath("mediaoverride") / name)
            rows[name] = {**row, "path": override, "game_media_path": "game:\\media\\" + name,
                          "override_relative_path": override}
        for suffix, payload in payloads.items():
            name = "tracks\\" + MEDIA_NAME + "\\" + suffix
            override = str(PureWindowsPath("mediaoverride") / name)
            rows[name] = {
                "path": override, "bytes": len(payload), "sha256": sha256(payload).hexdigest(),
                "media_path": name, "game_media_path": "game:\\media\\" + name,
                "override_relative_path": override,
            }
        report["files"] = sorted(rows.values(), key=lambda row: row["media_path"].casefold())
        catalog = media_catalog(MEDIA_NAME, report["files"])
        if len(rows) != 17 or sha256(catalog).hexdigest() != SOURCE_CATALOG:
            raise ValueError("Reconstructed catalogue does not match the 0.7.0 reference")
        report["catalog_sha256"] = SOURCE_CATALOG
        report["dunsfold_070_reconstructed"] = True

        assembled = work / "media"
        shutil.copytree(candidate, assembled, copy_function=_link_or_copy)
        for suffix, payload in payloads.items():
            target = assembled / relative / Path(PureWindowsPath(suffix))
            target.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(target, payload)
        atomic_write(assembled / "media.catalog", catalog)
        atomic_write(assembled / "media.json", (json.dumps(report, indent=2) + "\n").encode())
        verify_files(assembled, report)
        os.replace(assembled, output)
    return SOURCE_CATALOG


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--source-ai", type=Path, required=True)
    parser.add_argument("--source-collision", type=Path, required=True)
    parser.add_argument("--anthem-settings", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print("catalog_sha256 " + build(args.candidate, args.source_ai, args.source_collision,
                                    args.anthem_settings, args.output))
