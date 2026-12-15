# world: the native track writer

The Python tools that write a real FH2 track and assemble it into a pack. Part of the container.

**The original top-level `.py` files and `tests/test_*.py` were moved from suderek22/FH2_TopGearDLC at 91afeb7
(TrackLoader 0.7.4).** Subsequent local changes and recovered Dunsfold builders are noted below. Also moved
unchanged: `build_native_room.py`, `build_studio_scene.py` and
`stage_studio_outpost.py` from his `homespace_track/` folder at the same commit, which the Garage builder needs, and
`cps/` from suderek22/AzimuthModStudio at d784abe (see [cps/README.md](cps/README.md)).

They stay in one flat folder for now (decided 30 November 2026), because they import each other as plain modules and
the FH2 writers import the FM5 readers. They are split into the folders below, and into `../shaderpatch/` and `../pipeline/sources/`, at stage 2 of [../docs/roadmap.md](../docs/roadmap.md), when
the hand-over between the halves is built.

It takes a source track and writes what the game itself would read: the world file, visibility zones, streaming
chunks, collision in FH2's own format, navigation, the environment, and the pack around them. The format it writes is
in [../docs/track-format.md](../docs/track-format.md).

What lives here for now, by the folder it is meant for:

| Meant for | Files |
|---|---|
| `formats/` | `fh2_world.py`, `fh2_pvs.py`, `fh2_physdefs.py`, `fh2_smash.py`, `spatial.py`, `navigation.py`, `openworld_navigation.py`, `collision.py` |
| `build/` | `build_*.py` (geometry, zones, spatial, bindings, root, openworld, environment, media, visit, dlc, session, thumbnails), `repack_media.py` |
| `props/` | `build_smashable_props.py`, `build_object_*.py`, `build_prop_*.py`, `build_grass_cull.py`, `build_performance_test.py`, `prop_material_bundle.py` |
| `props/` (the Garage) | `build_dunsfold_garage.py`, `build_native_room.py`, `build_studio_scene.py`, `stage_studio_outpost.py` |
| `../shaderpatch/` | `shader_patch.py`, `shader_scenes.py` |
| `../pipeline/sources/fm5/` | `fm5_world.py`, `fm5_pvs.py`, `port_topgear.py`, `inspect_formats.py` |
| tools | `scene_minimap.py`, `export_collision_overlay.py` |

Needs Python 3. Some tools need more, but only when they run:

- NumPy for `cps/model.py` and `cps/swatch.py`, and the tools that use them, among them the Garage tools
  (`build_dunsfold_garage.py`, `build_native_room.py`); CI installs it for the Dunsfold tests;
- Pillow for `build_thumbnails.py` and its tests (CI installs it), and Car Pack Studio's `xg.dll` to read textures.

Running the tests, from this folder: `python -m unittest discover -s tests -p "test_*.py"`. CI runs the same.

Known about the move:

- `build_dunsfold.py` is the single-command replay of the recovered 0.7.0-to-0.7.4 chain. It starts with the
  preserved 0.7.0 pack, uses the 0.7.3 report and pause-map files, and checks its output against
  `tracks/dunsfold/reference-track.ini`. It does not claim a fresh asset-only rebuild; see the Dunsfold handover
  for required inputs and remaining lineage limits.

- Session validation accepts both the original three-chunk/unpacked layout and the repacked one-chunk/native-bin
  layout. Surface remapping updates and checks the recorded collision evidence for the arrival pose. The 0.7.4
  registration profile is verified against an in-memory copy of the complete owned database.

- `repack_media.py --diagnostic-ground-shadows` reconstructs the retained t104/t5 diagnostic from the released
  shader evidence. Its counts and replacements match the release, but an exact pre-v27 catalogue comparison still
  needs the original intermediate. See [the Dunsfold reference](../tracks/dunsfold/README.md).

- `build_dunsfold_helipad.py` reproduces the 0.7.4 helipad donor pass from the verified 0.7.3 smashable-props
  output. It is intentionally limited to the reference catalogue and verifies the RC10 output catalogue.

- `build_dunsfold_073_media.py` and `build_dunsfold_073_mirrors.py` reconstruct 0.7.3 world media from the
  preserved 0.7.0 world and 0.7.3 media report. This is not a fresh build from game assets. The commands and
  checks are in [the Dunsfold reference](../tracks/dunsfold/README.md).

- `build_dunsfold_070_media.py` assembles a verified 0.7.0 world from the converted candidate and owned FM5/FH2
  inputs. `build_dunsfold_070_visit.py` reconstructs the visit, and `build_dunsfold_070_pack.py` assembles the
  intermediate pack from those components, a fresh session and separately supplied artwork and maps. The
  historical 0.7.0 manifest enables saving during visits and must not be treated as a recommended installation.

- `build_dunsfold_from_sources.py` automates the earlier candidate conversion and the recovered chain to 0.7.4.
  Mirror model selections are recorded in the Dunsfold settings; the old media report and manifest are not required.
  The reference pause maps remain separate external artwork inputs. Browser artwork can be supplied from 0.7.0 or
  regenerated from owned assets using ForzaTech and SwatchbinConverter. See [the Dunsfold reference](../tracks/dunsfold/README.md)
  for dependencies and commands.

- `build_dunsfold_073_pack.py` assembles the 0.7.3 pack from the 0.7.0 pack, reconstructed world and separately
  supplied 0.7.3 pause-map files. It checks reference hashes; it does not generate those images.

- `verify_dunsfold_registration.py` checks the preserved 0.7.4 SQL hash and tests additive registration,
  repeat execution and an event conflict against an in-memory copy of a read-only FH2 database. The current
  `build_session.py --dunsfold-074-profile` option generates the exact SQL profile.

- `build_dunsfold_release.py` builds the released outdoor Garage directly from that helipad pack and local FH2
  media, without the temporary studio registration. See [the Dunsfold reference](../tracks/dunsfold/README.md)
  for the command, reference comparisons and remaining limitations.

- `stage_studio_outpost.py` copies `TrackLoader.dll` from `bin\` beside `world/`, where suderek's own build put it;
  this repository builds it into `build/`. `build_dunsfold_garage.py` only imports two names from it.

- On a network drive (a `\\server\share` path) some tests fail that pass on a local disk: sqlite refuses the server
  name in a file URI, and a rename over SMB can be refused. Run them on a local disk.
