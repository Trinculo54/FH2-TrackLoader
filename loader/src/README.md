# loader/src

The DLL's sources: the entry point (`TrackLoaderCPS.cpp`), the `track_*.h` headers (media and mounts, ownership,
travel, saving, the browser, the pause map, the Garage, time and weather, diagnostics), three more `.cpp` files and
the version resource.

**Moved from suderek22/FH2_TopGearDLC at 789b04c (TrackLoader 0.7.4), unchanged.** They are not built yet
(`TRACKLOADER_BUILD_LOADER` is off), because as moved they still:

- include headers from folders beside the old repository (`..\FH2-Mod-Platform-TrackLoader-2.9.0`,
  `..\FH2-Mod-Platform`, `..\CarPackStudio`) instead of `platform/include`;
- use the browser fields of the modified platform (`tab_title`, `tile_title`, `on_tile`, the `IslandFeatured` tile,
  and the page results `FH2_PAGE_ISLAND`, `FH2_PAGE_MAINLAND` and `FH2_PAGE_RESUME`), which no released platform has;
- include `winsqlite\winsqlite3.h`, which llvm-mingw does not ship (it is used to read GitHub's release list).

The port to the released platform and clang fixes those and turns the build on.

Checked offline on 30 November 2026: with the include folders pointed at platform v2.9.1 and a stand-in sqlite
header, clang finds only the seven uses of the modified platform's browser fields in the standalone build. The CPS
build also needs Car Pack Studio's `track_visit_api.h`, which is not public.

Proposed when the code is ported: one sub-folder per area (`mount/`, `travel/`, `save/`, `browser/`, `diag/`), with
the always-on diagnostic hooks behind a setting.
