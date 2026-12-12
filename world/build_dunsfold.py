"""Rebuild the released Dunsfold pack from its preserved 0.7.0 and 0.7.3 inputs."""
import argparse
import configparser
import os
from pathlib import Path
import tempfile

from build_dunsfold_073_media import build as build_073_media
from build_dunsfold_073_mirrors import build as build_073_mirrors
from build_dunsfold_073_pack import build as build_073_pack
from build_dunsfold_helipad import build as build_helipad
from build_dunsfold_release import build as build_release
from build_prop_test import digest
from build_smashable_props import build as build_smashable_props

REFERENCE_TRACK = (Path(__file__).resolve().parents[1] /
                   "tracks" / "dunsfold" / "reference-track.ini")


def read_manifest(path):
    parser = configparser.ConfigParser(interpolation=None)
    with Path(path).open(encoding="utf-8-sig") as source:
        parser.read_file(source)
    return parser


def require_version(pack, version):
    pack = Path(pack).resolve()
    if not pack.is_dir() or not (pack / "track.ini").is_file():
        raise ValueError(f"Track pack is missing its track.ini: {pack}")
    manifest = read_manifest(pack / "track.ini")
    if manifest.get("Track", "Version", fallback="") != version:
        raise ValueError(f"Expected {version} track pack: {pack}")
    return pack


def verify_reference_pack(pack, expected):
    actual = read_manifest(pack / "track.ini")
    for section in expected.sections():
        if not actual.has_section(section):
            raise ValueError(f"Built manifest is missing [{section}]")
        for key, value in expected.items(section):
            if actual.get(section, key, fallback=None) != value:
                raise ValueError(f"Built manifest differs from reference at [{section}] {key}")

    checks = (
        ("Media", "CatalogSha256", pack / "media" / "media.catalog"),
        ("Experimental", "VisitCatalogSha256", pack / "visit" / "media.catalog"),
        ("Experimental", "RegistrationSha256", pack / "registration.sql"),
        ("Browser", "PosterSha256", pack / "browser" / "poster.swatchbin"),
        ("Browser", "LogoSha256", pack / "browser" / "logo.swatchbin"),
    )
    for section, key, path in checks:
        if not path.is_file() or digest(path) != expected.get(section, key):
            raise ValueError(f"Built file does not match reference setting [{section}] {key}")


def check_destination(fh2_media, output, inputs):
    if not fh2_media.is_dir() or not (fh2_media / "tracks" / "Anthem").is_dir():
        raise ValueError("FH2 media must contain tracks\\Anthem")
    if not (fh2_media / "ui").is_dir():
        raise ValueError("FH2 media must contain ui map-profile inputs")
    if output.exists() or not output.parent.is_dir():
        raise ValueError("Output must be a new directory under an existing parent")
    if any(output == path or output in path.parents or path in output.parents
           for path in (*inputs, fh2_media, REFERENCE_TRACK.resolve())):
        raise ValueError("Output must not overlap an input or the repository")


def finish_release(pack_073, fh2_media, work, expected):
    pack_smashables = work / "pack-smashables"
    pack_helipad = work / "pack-helipad"
    assembled = work / "release"
    build_smashable_props(pack_073, fh2_media / "tracks" / "Anthem", pack_smashables)
    build_helipad(pack_smashables, pack_helipad)
    world_hash, visit_hash = build_release(pack_helipad, fh2_media, assembled)
    verify_reference_pack(assembled / "TopGear", expected)
    if (world_hash != expected.get("Media", "CatalogSha256")
            or visit_hash != expected.get("Experimental", "VisitCatalogSha256")):
        raise ValueError("Built catalogues do not match the Dunsfold reference settings")
    return assembled, (world_hash, visit_hash)


def build_from_073(source_073_pack, fh2_media, output):
    source_073_pack = require_version(source_073_pack, "0.7.3")
    fh2_media, output = (Path(path).resolve() for path in (fh2_media, output))
    check_destination(fh2_media, output, (source_073_pack,))
    expected = read_manifest(REFERENCE_TRACK)
    with tempfile.TemporaryDirectory(prefix="dunsfold-release-", dir=output.parent) as temporary:
        assembled, hashes = finish_release(source_073_pack, fh2_media, Path(temporary), expected)
        os.replace(assembled, output)
    return hashes


def build(source_070_pack, reference_073_pack, fh2_media, output):
    source_070_pack = require_version(source_070_pack, "0.7.0-beta.4")
    reference_073_pack = require_version(reference_073_pack, "0.7.3")
    fh2_media, output = (Path(path).resolve() for path in (fh2_media, output))
    check_destination(fh2_media, output, (source_070_pack, reference_073_pack))
    expected = read_manifest(REFERENCE_TRACK)
    with tempfile.TemporaryDirectory(prefix="dunsfold-build-", dir=output.parent) as temporary:
        work = Path(temporary)
        media_073 = work / "media-073"
        mirrored_media_073 = work / "media-073-mirrored"
        pack_073 = work / "pack-073"
        build_073_media(source_070_pack / "media", media_073)
        build_073_mirrors(
            media_073,
            reference_073_pack / "media" / "media.json",
            mirrored_media_073,
        )
        build_073_pack(
            source_070_pack,
            mirrored_media_073,
            reference_073_pack / "map",
            pack_073,
        )
        assembled, hashes = finish_release(pack_073, fh2_media, work, expected)
        os.replace(assembled, output)

    return hashes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-070-pack", type=Path, required=True,
                        help="unpacked 0.7.0-beta.4 TopGear pack")
    parser.add_argument("--reference-073-pack", type=Path, required=True,
                        help="unpacked 0.7.3 TopGear pack, including its report and pause map")
    parser.add_argument("--fh2-media", type=Path, required=True,
                        help="owned FH2 Mount\\media directory")
    parser.add_argument("--output", type=Path, required=True,
                        help="new directory for TopGear and TrackLoaderMapProfiles")
    args = parser.parse_args()
    world, visit = build(args.source_070_pack, args.reference_073_pack, args.fh2_media, args.output)
    print(f"world_catalog_sha256 {world}\nvisit_catalog_sha256 {visit}")
