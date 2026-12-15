# loader/tests

Native tests for the loader that run without the game.

**Moved from suderek22/FH2_TopGearDLC at 91afeb7 (its `tests/*.cpp` and `tests/native_group_fixture.h`).** That
commit completes the 0.7.4 test baseline: four native tests more than 789b04c, and two updated. The prebuilt `.obj`
files were left behind. The port pointed them at `../src` and `platform/include`, and:

- removed `test_track_visit_api.cpp`, which tested Car Pack Studio's side (`studio_track_visit.h`, not public);
- updated `native_host.cpp` for the browser as a page of rows;
- brought expectations that had fallen behind 0.7.3 and 0.7.4 up to date, after checking each change was meant:
  - `test_track_binding`, `test_native_contracts`: since 0.7.4, `TrackBinding::Runtime::Install` enables the profile
    observer as soon as it is registered, and disables that one hook if the rest can't be registered;
  - `test_native_contracts`: `TrackDiag::Install` registers 27 diagnostic sites, not 8;
  - `test_track_lod_diag`: since 0.7.3, `Activate` takes `greenHell`, and the logs say `track=<name>` and no longer
    `model=`.

## Running them

```
cmake -S . -B build -DTRACKLOADER_TESTS=ON [-DTRACKLOADER_GAME_EXE=<path to forza_durango_release_final.exe>]
cmake --build build
ctest --test-dir build --output-on-failure
```

Each `test_*.cpp` is one program, a list of asserts that exits 0 when they pass. `test_track_binding` runs once per
mode (`test_track_binding_<mode>`). They are Windows programs: CI builds them, and they run on Windows.
`test_collision_*` need a Direct3D 11 or 12 device.

Four need inputs from your own disk. Without them they run the checks that need none, then exit 77, which `ctest`
reports as skipped. Give them with `-DTRACKLOADER_GAME_EXE=...` or `-DTRACKLOADER_TEST_ARGS_<test>="a;b;c"`:

| Test | Inputs |
|---|---|
| `test_native_contracts` | The game's `forza_durango_release_final.exe` (24 Nov 2015 build). Maps it, checks every binding signature and helper against it, and registers the hooks against a stand-in platform; runs no game code |
| `test_track_artwork` | A folder with `poster.swatchbin` and `logo.swatchbin` (from `world/build_thumbnails.py`) |
| `test_track_media` | A built media folder and its catalogue SHA-256 (lowercase hex): a preflight with nothing published. Add a corrupt copy of the folder as a third input for the publication and rollback checks, and `visit` as a fourth for a visit folder; the full run copies about 1.2 GB |
| `test_trackloader` | An Azimuth-style folder with a built pack in `fh2-mods\CustomTracks\TopGear` or `fh2-mods\TrackPacks\TopGear`, then optionally its media file count. With an enabled experimental pack, the stand-in platform verifies media but deliberately lacks the services needed to activate it, so the test checks that activation and travel are refused. |

`native_host.cpp` is a host for the built DLL rather than a test of its own:
`world/tests/test_catalog_runtime.py` runs it when `world/bin/` holds `native_host.exe` and `TrackLoader.dll`, and is
skipped otherwise. Its platform stand-in exercises early SQL registration before full catalogue validation, so a
pack rejected by the later media checks can already have had its registration queued.

To be filled from Trinculo54's side: a harness that loads the built DLL against a stand-in for the platform and maps
the real game executable, so hook addresses and byte checks are tested offline before any in-game run.
