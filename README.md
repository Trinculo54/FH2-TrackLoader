# FH2 TrackLoader

Custom tracks for Forza Horizon 2 on PC (Azimuth): a loader that adds new tracks beside the mainland and Storm Island,
and the tools that turn a track from another Forza game into one the loader can open.

This repository is the merge of two track projects that grew up separately:

- **suderek's TrackLoader** (https://github.com/suderek22/FH2_TopGearDLC), which brought the Top Gear test track,
  Dunsfold Aerodrome, into FH2 as a real, native FH2 track;
- **Trinculo54's FM5 import pipeline**, which brought the full Le Mans circuit (13.6 km) into FH2 on the game's own
  shaders, with races against Drivatars.

Made by **suderek** and **Trinculo54**. It builds on the [FH2 Mod Platform](https://github.com/Trinculo54/fh2-mod-platform).

## Where it stands

The TrackLoader 0.7.4 code and track tools have moved into this repository and the loader builds against the
released FH2 Mod Platform. The recovered Dunsfold build command reproduces the 0.7.4 pack from owned game assets
and preserved map and mirror-selection inputs; its pack files and map profiles match the reference. The rebuilt
loader and pack have been tested in an isolated game install with released platform 2.9.2, including reported
save/restart checks. Sanitised-save details and career/profile compatibility remain open. The first merged release
has not been published. The pack format is frozen as Format 1 in [docs/track-format.md](docs/track-format.md). The remaining work is in [docs/roadmap.md](docs/roadmap.md), and the decisions
still to settle are in [docs/LAYOUT-NOTES.md](docs/LAYOUT-NOTES.md).

If you want to drive a custom track today, the working release is suderek's:
https://github.com/suderek22/FH2_TopGearDLC/releases

## How the two halves fit

Each project is ahead where the other is behind, so each becomes one half of this one.

**The container** (from suderek's side) is everything that makes a track a real FH2 track and gets the player there:

- the loader DLL: finds track packs, checks them, and mounts their archives while the game runs, so no restart to
  switch tracks;
- the native track writer: the world file, visibility zones, streaming chunks, collision in FH2's own format (no
  hooks), navigation;
- travel from the mainland and back, with experimental save protection;
- the in-game track browser, the pause map, the Garage, smashable props.

**The content pipeline** (from Trinculo54's side) is everything that makes the track look and play like FH2:

- importing a track's geometry at scale;
- materials mapped onto FH2's own shaders, so the track takes sun shadows, headlights, night and weather;
- lighting: ground ambient occlusion, time of day, the look;
- racing: routes, the start grid, AI lanes, Drivatars in races and in free roam, the driving line.

**The fallback** (from suderek's side) is the source game's own shaders, patched until they run in FH2. A material that
will not map onto an FH2 shader uses these, so a new track is never held up by one odd material.

```
the source game's files (your own copy)
        |
   pipeline/      geometry, materials on FH2 shaders, lighting, racing
        |   \
        |    shaderpatch/   patched source shaders, for materials with no FH2 match
        v
   world/         the native track writer: world file, zones, chunks, collision, navigation, the pack
        |
        v
   a track pack   fh2-mods\CustomTracks\<Name>\   (docs/track-format.md)
        |
   loader/        TrackLoader.dll: discovery, checks, mounts, travel, saving, the browser
        |
        v
   the game
```

More in [docs/architecture.md](docs/architecture.md).

## What is where

| Folder | What lives there | Filled from |
|---|---|---|
| [loader/](loader/) | The mod, `fh2-mods\TrackLoader.dll` (C++) | suderek |
| [world/](world/) | The native track writer and pack builder (Python) | suderek |
| [pipeline/](pipeline/) | The content pipeline (Python) | Trinculo54 |
| [shaderpatch/](shaderpatch/) | The patched-shader fallback (Python) | suderek |
| [tracks/](tracks/) | Per-track settings and notes. No game files | both |
| [docs/](docs/) | Architecture, the track format, the porting guide, the roadmap | both |
| `platform/` | The FH2 Mod Platform, as a git submodule | - |
| `cmake/`, `scripts/`, `.github/` | The build, the release zip and CI | - |

## No game files

This repository holds code and documents only. It has no models, textures, shaders, audio or databases from any Forza
game, and none may be added. A track pack is built on your own PC from your own copy of the source game.

## Building

The build follows the other FH2 mods: CMake with llvm-mingw, the platform as the `platform/` submodule,
`scripts/build.sh` staging `dist/`, and CI that makes a zip and a draft release on a version tag. It builds
`TrackLoader.dll` from `loader/src`; `-DTRACKLOADER_TESTS=ON` adds the loader's native tests. `loader/build.bat` is the
same DLL with MSVC. See [CONTRIBUTING.md](CONTRIBUTING.md).

The release archive includes FH2 Mod Platform 2.10.0; the loader requires 2.9.0 or newer. If you also use Extra
Options' own car mods, update Extra Options to 0.6.1 or newer.

## Licence

MIT, the licence suderek's TrackLoader and the FH2 Mod Platform already use, agreed by both authors. See
[LICENSE](LICENSE).
