# Changelog

What changes for players and for people porting tracks, newest first. One entry per release; the version is the one
in `CMakeLists.txt`.

## Unreleased

- The repository's starting layout: folders for the loader, the native track writer, the content pipeline and the
  patched-shader fallback; the documents; the build and CI skeleton.
- suderek's TrackLoader 0.7.4 and his track tools moved in. `TrackLoader.dll` builds against the released FH2 Mod
  Platform 2.9.1, with no modified platform. The Car Pack Studio build (`TrackLoaderCPS.dll`) is gone.
- The Tracks browser is a page under MODS > YOUR MODS > TrackLoader for now: pick a track and press A, then close the
  menus to drive there. Storm Island is no longer listed; the game's own travel goes there as always.

## Before the merge

- suderek's TrackLoader, up to 0.7.4: https://github.com/suderek22/FH2_TopGearDLC/releases
- To be filled from Trinculo54's side: a short history of the FM5 import pipeline.
