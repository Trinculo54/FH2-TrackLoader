# loader/tests

Native tests for the loader that run without the game. Empty for now. **To be filled from suderek's
`tests/test_track_*.cpp`** and their fixtures, as sources only (no prebuilt `.obj` files).

Build them with `cmake -DTRACKLOADER_TESTS=ON`: each `*.cpp` here becomes one test program.

To be filled from Trinculo54's side: a harness that loads the built DLL against a stand-in for the platform and maps
the real game executable, so hook addresses and byte checks are tested offline before any in-game run.
