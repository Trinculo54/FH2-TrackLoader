# Changelog

What changes for players and for people porting tracks, newest first. One entry per release; the version is the one
in `CMakeLists.txt`.

## Unreleased

- The repository's starting layout: folders for the loader, the native track writer, the content pipeline and the
  patched-shader fallback; the documents; the build and CI skeleton.
- suderek's TrackLoader 0.7.4 and his track tools moved in. `TrackLoader.dll` builds against the released FH2 Mod
  Platform 2.9.2, with no modified platform. The Car Pack Studio build (`TrackLoaderCPS.dll`) is gone.
- The Tracks browser is a page under MODS > YOUR MODS > TrackLoader for now: pick a track and press A, then close the
  menus to drive there. Storm Island is no longer listed; the game's own travel goes there as always.
- Fixed the loader's platform API size check so the advertised platform 2.9.0 minimum can initialise it.
- Added single-command Dunsfold builds from preserved packs or owned game assets, checked against the released
  pack and map profiles. The source build still needs preserved map and mirror-selection inputs and is not an
  asset-only rebuild.
- Completed the Dunsfold settings handover and the offline checks for the released registration SQL. In-game travel
  to Dunsfold and return to the mainland were confirmed with released platform 2.9.2. A car-change and restart test
  was also reported successful; general save/restart safety remains open.
- The pack format is written down in full and frozen as Format 1 (`docs/track-format.md`): every manifest key and
  limit, the catalogues, the artwork and pause-map files, and the database row the loader checks for.
- Fixed custom tracks being turned off on Azimuth 1.0 or later without Extra Options: the loader looked for the game
  database only in `mediaoverride`, while the platform builds it in the Azimuth folder's own layer there.

## Before the merge

- suderek's TrackLoader, up to 0.7.4: https://github.com/suderek22/FH2_TopGearDLC/releases
- To be filled from Trinculo54's side: a short history of the FM5 import pipeline.
