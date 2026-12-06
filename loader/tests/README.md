# loader/tests

Native tests for the loader that run without the game.

**Moved from suderek22/FH2_TopGearDLC at 91afeb7 (its `tests/*.cpp` and `tests/native_group_fixture.h`),
unchanged.** That commit completes the 0.7.4 test baseline: four native tests more than 789b04c, and two updated. The prebuilt `.obj` files were left behind.

As moved they include the loader as `..\track_*.h` and `..\TrackLoaderCPS.cpp` (the old flat layout), the old
platform folder, and one Car Pack Studio header (`studio_track_visit.h`, not public, which goes with the CPS build).
The port points them at
`../src` and `platform/include`.

Build them with `cmake -DTRACKLOADER_TESTS=ON`: each `*.cpp` here becomes one test program. `native_host.cpp` is a
host for the others rather than a test of its own, which the port has to account for.

To be filled from Trinculo54's side: a harness that loads the built DLL against a stand-in for the platform and maps
the real game executable, so hook addresses and byte checks are tested offline before any in-game run.
