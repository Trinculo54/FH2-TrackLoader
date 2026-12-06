# loader/tests

Native tests for the loader that run without the game.

**Moved from suderek22/FH2_TopGearDLC at 91afeb7 (its `tests/*.cpp` and `tests/native_group_fixture.h`).** That
commit completes the 0.7.4 test baseline: four native tests more than 789b04c, and two updated. The prebuilt `.obj`
files were left behind. The port pointed them at `../src` and `platform/include`, and:

- removed `test_track_visit_api.cpp`, which tested Car Pack Studio's side (`studio_track_visit.h`, not public);
- updated `native_host.cpp` for the browser as a page of rows;
- passed the newer `greenHell` argument in `test_track_lod_diag.cpp`, which had fallen behind its header.

Build them with `cmake -DTRACKLOADER_TESTS=ON`: each `test_*.cpp` becomes one test program, a list of asserts that
exits 0 when they pass. They are Windows programs: CI builds them, and they run on Windows. `test_collision_*` need a
Direct3D 11 or 12 device. `native_host.cpp` is a host for the built DLL rather than a test of its own:
`world/tests/test_catalog_runtime.py` runs it when `world/bin/` holds `native_host.exe` and `TrackLoader.dll`, and is
skipped otherwise.

To be filled from Trinculo54's side: a harness that loads the built DLL against a stand-in for the platform and maps
the real game executable, so hook addresses and byte checks are tested offline before any in-game run.
