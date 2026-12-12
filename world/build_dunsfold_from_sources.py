"""Rebuild Dunsfold 0.7.4 from owned game assets and separately supplied pause maps."""
import argparse
import os
from pathlib import Path
import shutil
import tempfile

import build_bindings
import build_dunsfold
import build_dunsfold_070_media
import build_dunsfold_070_pack
import build_dunsfold_070_visit
import build_dunsfold_073_mirrors
import build_dunsfold_073_pack
import build_environment
import build_geometry
import build_grass_cull
import build_media
import build_openworld
import build_prop_nocull
import build_prop_test
import build_root
import build_session
import build_spatial
import build_thumbnails
import build_visit
import collision
from build_dunsfold_073_pack import MAPS as MAPS_073
from build_prop_test import digest
import repack_media

V32_CANDIDATE = "a1c3025630d3814581ca309fb8373871e3bb802d7bb0c0cba4ea75edd5eb8865"
LATE_CANDIDATE = "a6a5aeff5ca5b69278c433ba34658d626b88791accd054deadd471c3a2c37817"


def prepare_artwork(fh2, fm5, forzatech, converter, work):
    scratch, converted = work / "converter-temp", work / "generated-artwork"
    scratch.mkdir()
    build_thumbnails.build(fm5.parent, fh2.parent, Path(__file__).resolve().parent,
                           forzatech, converter, converted, converter_temp=scratch)
    names = {"TopGear_Large.swatchbin": "poster.swatchbin", "TopGear_Small.swatchbin": "logo.swatchbin"}
    for source, target in names.items():
        if digest(converted / source) != build_dunsfold_070_pack.ARTWORK[target]:
            raise ValueError("Generated browser artwork does not match the reference: " + source)
    browser = work / "browser"
    browser.mkdir()
    for source, target in names.items():
        shutil.copy2(converted / source, browser / target)
    return browser


def build(source, fh2, fm5, artwork, maps, reference_073, output, forzatech=None, converter=None,
          pause_map=None):
    source, fh2, fm5, output = (Path(path).resolve() for path in (source, fh2, fm5, output))
    if (reference_073 is None) == (pause_map is None):
        raise ValueError("Supply either the pause map directory or a 0.7.3 pack")
    reference_073 = Path(reference_073).resolve() if reference_073 is not None else None
    pause_map = Path(pause_map).resolve() if pause_map is not None else reference_073 / "map"
    artwork = Path(artwork).resolve() if artwork is not None else None
    maps = Path(maps).resolve() if maps is not None else None
    forzatech = Path(forzatech).resolve() if forzatech is not None else None
    converter = Path(converter).resolve() if converter is not None else None
    if (artwork is None) != (forzatech is not None and converter is not None) or (
            artwork is not None and (forzatech is not None or converter is not None)):
        raise ValueError("Supply either artwork or both ForzaTech and converter inputs")
    directories = (source, fh2, fm5, pause_map) + ((reference_073,) if reference_073 else ())
    directories += (maps,) if maps else ()
    directories += (artwork,) if artwork else (forzatech,)
    inputs = directories + ((converter,) if converter else ())
    if (not all(path.is_dir() for path in directories) or output.exists() or not output.parent.is_dir()
            or any(output == path or output in path.parents or path in output.parents for path in inputs)):
        raise ValueError("Inputs must exist and output must be a new separate directory")
    if artwork is None and (fh2.name.casefold() != "media" or fm5.name.casefold() != "media"):
        raise ValueError("Artwork conversion requires FH2 and FM5 Mount\\media directories")
    ribbon = source / "ribbon_00"
    archive, pvs = source / "bin.zip", ribbon / "TopGear_00.pvs"
    ai, collision_file, objects = ribbon / "AI.zip", ribbon / "TopGear_track_00.col", ribbon / "CollObjs.xml"
    settings = fh2 / "tracks" / "Anthem" / "TrackSettings.xml"
    definitions = fh2 / "tracks" / "Anthem" / "PhysicsDefinitions.bin"
    fh2_surfaces, fm5_surfaces = fh2 / "physics" / "surfaceTypes.xml", fm5 / "physics" / "surfaceTypes.xml"
    database, source_database = fh2 / "Stripped" / "gamedbRC.slt", fm5 / "db" / "gamedb.slt"
    stateflow, entitymodel = fh2 / "stateflow.zip", fh2 / "EntityModel.zip"
    required = (archive, pvs, ai, collision_file, objects, settings, definitions, fh2_surfaces, fm5_surfaces,
                database, source_database, stateflow, entitymodel)
    if artwork is not None:
        required += tuple(artwork / name for name in build_dunsfold_070_pack.ARTWORK)
    else:
        required += (
            converter, converter.parent / "build_swatchbins.cs", forzatech / "xg.dll",
            forzatech / "ForzaTech Studio.runtimeconfig.json",
            forzatech / "libs" / "BCnEncoder.dll",
            forzatech / "libs" / "Microsoft.Toolkit.HighPerformance.dll",
            fh2 / "ui" / "textures" / "data_bound" / "Destinations.zip",
            fm5 / "ui" / "textures" / "data_bound" / "Track_Posters.zip",
            fm5 / "ui" / "textures" / "data_bound" / "Track_Logos.zip",
        )
    if maps is not None:
        required += tuple(maps / name for name in build_dunsfold_070_pack.MAPS)
    required += tuple(pause_map / name for name in MAPS_073)
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise ValueError("Missing build inputs: " + ", ".join(missing))
    checks = []
    if artwork is not None:
        checks += [(artwork / name, checksum) for name, checksum in build_dunsfold_070_pack.ARTWORK.items()]
    if maps is not None:
        checks += [(maps / name, checksum) for name, checksum in build_dunsfold_070_pack.MAPS.items()]
    checks += [(pause_map / name, checksum) for name, checksum in MAPS_073.items()]
    for path, checksum in checks:
        if digest(path) != checksum:
            raise ValueError("Build input does not match the reference: " + str(path))

    def stage(label, function, *args, **kwargs):
        print("Dunsfold: " + label, flush=True)
        return function(*args, **kwargs)

    with tempfile.TemporaryDirectory(prefix="dunsfold-sources-", dir=output.parent) as temp:
        work = Path(temp)
        if artwork is None:
            artwork = stage("browser artwork", prepare_artwork, fh2, fm5, forzatech, converter, work)
        geometry, physics, spatial = work / "geometry", work / "physics", work / "spatial"
        bindings, root, navigation, environment = (work / name for name in
                                                   ("bindings", "root", "navigation", "environment"))
        base = work / "base-media"
        stage("geometry", build_geometry.build, archive, geometry, pvs)
        stage("physics", collision.build_physics, collision_file, physics)
        stage("spatial", build_spatial.build, pvs, archive, ai, collision_file, spatial)
        stage("bindings", build_bindings.build, spatial, physics, bindings)
        stage("root", build_root.build, pvs, archive, geometry, bindings, spatial, root)
        stage("navigation", build_openworld.build, ai, collision_file, navigation)
        stage("environment", build_environment.build, source, settings, physics, environment,
              static_test=True, ambient_scale=1, direct_scale=1, fog_density_scale=2, fog_distance_scale=0.85)
        stage("base media", build_media.build, root, base, navigation, environment,
              mediaoverride=True, native_bin_zip=True)
        passes = (
            ("single-chunk", repack_media.repack, (True,)),
            ("stream-probes", repack_media.stream_probe_diffuse, ()),
            ("zone-collision", repack_media.zone_collision, ()),
            ("patch-shaders", repack_media.patch_shaders, (0.15,)),
            ("surface-remap", repack_media.remap_surfaces, (fm5_surfaces, fh2_surfaces)),
            ("draw-distance", repack_media.extend_draw_distances, (500,)),
            ("grass-fade", repack_media.bake_grass_fade, (75, 100)),
            ("macro-tint", repack_media.neutralize_macro_tint, ()),
            ("grass-depth", repack_media.separate_grass_depth, ()),
            ("instancing-poses", repack_media.patch_instancing_poses, ()),
            ("draw-bands", repack_media.bake_default_draw_distances, ((100, 200, 350, 500),)),
            ("legacy-ao", repack_media.neutralize_legacy_ao, ()),
            ("map-closure", repack_media.map_wide_visibility, (5000,)),
            ("ground-shadows", repack_media.diagnostic_ground_shadows, ()),
            ("pavement-skid", repack_media.neutralize_pavement_skid, ()),
            ("pavement-ao", repack_media.neutralize_blended_pavement_ao, ()),
            ("markings", repack_media.repair_topgear_markings, ()),
            ("terrain-macro", repack_media.neutralize_terrain_macro_tint, ()),
            ("runway-markings", repack_media.repair_topgear_markings, (True,)),
            ("marking-normals", repack_media.guard_marking_normals, ()),
        )
        current = base
        for index, (label, function, arguments) in enumerate(passes, 1):
            target = work / f"repack-{index:02}"
            stage(label, function, current, target, *arguments)
            current = target
        if digest(current / "media.catalog") != V32_CANDIDATE:
            raise ValueError("Source conversion does not match the verified v32 candidate")

        visit, session = work / "fresh-visit", work / "fresh-session"
        stage("fresh visit", build_visit.build, stateflow, entitymodel, visit)
        stage("fresh session", build_session.build, current, visit, database, source_database, session,
              arrival_position=(283.592712, 0.381009579, 195.880096),
              arrival_facing=(-0.998773813, -0.0034530554, 0.0496612005),
              restore_saving_on_return=True, dunsfold_profile=True)
        props, grass, nocull = work / "props", work / "grass", work / "nocull"
        stage("cone-free props", build_prop_test.build, session, objects, pvs, definitions, props)
        stage("grass cull", build_grass_cull.build, props, grass)
        stage("prop cull", build_prop_nocull.build, grass, nocull)
        current = nocull / "media"
        later = (
            ("track-normals", repack_media.guard_track_normals, ()),
            ("material-textures", repack_media.repair_missing_material_textures, ()),
            ("material-bindings", repack_media.bind_material_textures, ()),
            ("road-ao", repack_media.neutralize_road_ao, ()),
            ("edge-ao", repack_media.neutralize_edge_decal_pack_ao, ()),
            ("hud-road", repack_media.set_hud_road_type, ("a",)),
            ("neutral-sun", repack_media.neutral_sun, ()),
            ("cubemap-ao", repack_media.neutralize_cubemap_ao, ()),
        )
        for index, (label, function, arguments) in enumerate(later, 1):
            target = work / f"later-{index:02}"
            stage(label, function, current, target, *arguments)
            current = target
        if digest(current / "media.catalog") != LATE_CANDIDATE:
            raise ValueError("Source conversion does not match the verified late candidate")
        media_070, visit_070 = work / "media-070", work / "visit-070"
        stage("0.7.0 world", build_dunsfold_070_media.build, current, ai, collision_file, settings, media_070)
        stage("0.7.0 visit", build_dunsfold_070_visit.build, visit, visit_070)
        media_073, mirrored_073, pack_073 = (work / name for name in
                                              ("media-073", "mirrored-073", "pack-073"))
        stage("0.7.3 world", build_dunsfold.build_073_media, media_070, media_073)
        stage("0.7.3 mirrors", build_dunsfold_073_mirrors.build_from_settings, media_073, mirrored_073)
        stage("0.7.3 pack", build_dunsfold_073_pack.build_components, session, media_070, visit_070,
              artwork, mirrored_073, pause_map, pack_073)
        assembled = work / "release"
        hashes = stage("0.7.4 release", build_dunsfold.build_from_073, pack_073, fh2, assembled)
        os.replace(assembled, output)
    return hashes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "fh2", "fm5", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    pause_input = parser.add_mutually_exclusive_group(required=True)
    pause_input.add_argument("--pause-map", type=Path, help="directory containing the two 0.7.3 pause maps")
    pause_input.add_argument("--reference-073", type=Path, help="legacy 0.7.3 pack containing a map directory")
    parser.add_argument("--maps", type=Path, help="optional 0.7.0 maps to validate (not used by the build)")
    parser.add_argument("--artwork", type=Path, help="preserved 0.7.0 browser directory")
    parser.add_argument("--forzatech", type=Path, help="ForzaTech directory for regenerating artwork")
    parser.add_argument("--converter", type=Path, help="SwatchbinConverter build.ps1")
    args = parser.parse_args()
    world, visit_hash = build(args.source, args.fh2, args.fm5, args.artwork, args.maps, args.reference_073,
                              args.output, args.forzatech, args.converter, args.pause_map)
    print(f"world_catalog_sha256 {world}\nvisit_catalog_sha256 {visit_hash}")
