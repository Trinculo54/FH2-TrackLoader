# world: the native track writer

The Python tools that write a real FH2 track and assemble it into a pack. Part of the container.

**Moved from suderek22/FH2_TopGearDLC at 91afeb7 (TrackLoader 0.7.4), unchanged: every top-level `.py` file here,
and his `tests/test_*.py` in `tests/`.** Also unchanged: `build_native_room.py`, `build_studio_scene.py` and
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
  (`build_dunsfold_garage.py`, `build_native_room.py`);
- Pillow for `build_thumbnails.py` and its tests (CI installs it), and Car Pack Studio's `xg.dll` to read textures.

Running the tests, from this folder: `python -m unittest discover -s tests -p "test_*.py"`. CI runs the same.

Known about the move:

- `stage_studio_outpost.py` copies `TrackLoader.dll` from `bin\` beside `world/`, where suderek's own build put it;
  this repository builds it into `build/`. `build_dunsfold_garage.py` only imports two names from it.

- On a network drive (a `\\server\share` path) some tests fail that pass on a local disk: sqlite refuses the server
  name in a file URI, and a rename over SMB can be refused. Run them on a local disk.
