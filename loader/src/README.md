# loader/src

The DLL's sources. Empty for now. **To be filled from suderek's TrackLoader**: the entry point and the `track_*.h`
headers (media and mounts, ownership, travel, saving, the browser, the pause map, the Garage, time and weather,
diagnostics).

`CMakeLists.txt` builds every `*.cpp` and `*.rc` here into `TrackLoader.dll`, and builds only the platform while
there are none.

Proposed when the code moves: one sub-folder per area (`mount/`, `travel/`, `save/`, `browser/`, `diag/`), with the
always-on diagnostic hooks behind a setting.
