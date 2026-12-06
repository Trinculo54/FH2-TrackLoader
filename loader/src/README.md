# loader/src

The DLL's sources: the entry point (`TrackLoader.cpp`), the `track_*.h` headers (media and mounts, ownership,
travel, saving, the browser, the pause map, the Garage, time and weather, diagnostics), three more `.cpp` files and
the version resource. `TrackLoader.cpp`, `track_info_overlay.cpp` and the resource make the DLL;
`track_collision_*.cpp` are only built into their tests.

**Moved from suderek22/FH2_TopGearDLC at 91afeb7 (TrackLoader 0.7.4), then ported** to the released platform and
clang (6 December 2026):

- the includes name `platform/include` (`fh2mod.h`, `fh2mod_l10n.h`) and the folder itself, not folders beside the
  old repository;
- only the standalone `TrackLoader.dll` is built (decided 30 November 2026): the Car Pack Studio build
  (`TrackLoaderCPS.dll`, the code outside `#ifdef TRACKLOADER_STANDALONE`) and its include of Car Pack Studio's
  `track_visit_api.h` are gone, and `TrackLoaderCPS.cpp` is now `TrackLoader.cpp`;
- SQLite is compiled in from `../third_party/sqlite` instead of Windows' `winsqlite3`, which llvm-mingw doesn't ship
  and Wine and Proton don't have;
- the Tracks browser is a page of rows under MODS > YOUR MODS > TrackLoader (decided 30 November 2026), not the
  modified platform's `IslandFeatured` tile and `DLC` tab. A row can't close the menus, so after A the player closes
  them to drive there; the result shows in the page's hint line (platform 2.9.0 and later). Storm Island is left out:
  the tile sent it to the game's own travel, which no released platform offers. `track_browser.h`, the XAML browser,
  is kept with its tests for when the platform has a place for it.

Hook names and log lines still say `TrackLoaderCPS` in places (`track_binding.h`, `track_diag.h`); they are names
only.

Proposed when the code is split: one sub-folder per area (`mount/`, `travel/`, `save/`, `browser/`, `diag/`), with
the always-on diagnostic hooks behind a setting.
