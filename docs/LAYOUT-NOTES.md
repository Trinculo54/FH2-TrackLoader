# Layout notes: what the two of us still have to decide

Written with the starting layout, 30 November 2026. Each question has the options and what the layout proposes.
Nothing here is settled until suderek and Trinculo54 have both said yes; mark a question "Decided", with the answer
and the date, as it is decided. Questions 1 to 6 block the first code moving in. The rest can wait for their stage of
[roadmap.md](roadmap.md).

## Decided so far

| Question | Answer | When |
|---|---|---|
| The merge itself | Go ahead. suderek joined the repository as a collaborator | 30 November 2026 |
| 1. Licence | MIT | 30 November 2026 |
| 2. Name | FH2 TrackLoader: `TrackLoader.dll`, packs in `fh2-mods\CustomTracks` | 30 November 2026 |
| 3. History and credit | Fresh history; moved code says "moved from ... at <commit>" | 30 November 2026 |
| 4. The folder layout | As laid out; suderek's Python stays flat in `world/` until stage 2 splits it | 30 November 2026 |
| 5. Compiler and CI | llvm-mingw on CI is the reference build; MSVC kept working locally | 30 November 2026 |
| 6. The platform | No modified platform in any release; suderek is withdrawing his platform pull request | 30 November 2026 |
| The browser until then | An ordinary page on the MODS tab | 30 November 2026 |
| The CPS build | Dropped: only the standalone `TrackLoader.dll` is built | 30 November 2026 |
| Cut-off of the move | suderek22/FH2_TopGearDLC at 91afeb7, the 0.7.4 baseline; new work comes here as pull requests | 30 November 2026 |
| How we work | As in [CONTRIBUTING.md](../CONTRIBUTING.md) | 30 November 2026 |

With questions 1 to 6 decided, nothing blocks code moving in.

## Before any code moves

### 1. Licence

suderek's TrackLoader is MIT; so is the FH2 Mod Platform. Trinculo54's other mods are GPL-3.0.

- **A. MIT** for everything here. suderek's files move in unchanged with his notice kept; Trinculo54 licenses the
  pipeline the same way.
- B. GPL-3.0. suderek's MIT code may be included, but he would have to agree to the whole being GPL.

**Decided, 30 November 2026: A, MIT.** The `LICENSE` file is MIT in the name of "the FH2 TrackLoader contributors".

### 2. Name

- **A. FH2 TrackLoader**, repository `FH2-TrackLoader`, `TrackLoader.dll`, packs in `fh2-mods\CustomTracks`. Players
  who have TrackLoader keep everything where it is.
- B. A new neutral name. Everything on suderek's side is renamed, and players get a second folder.

**Decided, 30 November 2026: A.**

### 3. History and credit

- **A. Fresh history.** Code arrives by pull request, each saying where it was moved from. suderek's repository
  stays as the record of his history.
- B. Start from suderek's history. Keeps `git blame`, and brings along its large binaries and flat layout.

**Decided, 30 November 2026: A,** with a "moved from suderek22/FH2_TopGearDLC at <commit>" line on each move.

### 4. The folder layout

`loader/` (the DLL), `world/` (the track writer), `pipeline/` (content), `shaderpatch/` (the fallback), `tracks/`
(per-track settings), `docs/`. suderek's repository is flat today.

- **A. As laid out.**
- B. Keep it flat and add `pipeline/` beside it.

**Decided, 30 November 2026: A.** Moving the files is one mechanical pull request per folder.

### 5. Compiler and CI

suderek builds the loader with MSVC (`build.bat`). The platform and Trinculo54's mods build with llvm-mingw (clang),
on Linux CI, which costs nothing and makes the release zip.

- **A. llvm-mingw on CI is the reference build**; MSVC is kept working locally for as long as that is cheap.
- B. MSVC on a Windows runner.
- C. Both on CI.

**Decided, 30 November 2026: A.** Unknown: how much of the loader needs changes to compile with clang. That is the
first thing to find out when it moves in.

### 6. The platform

The loader's browser needs a modified platform today (a second tile a page can take over, a renamed tab, three page
results). Every FH2 mod and every player depends on the platform, and a release zip that ships a modified one would
overwrite the real one for all of them.

- **A. No modified platform in any release.** What the loader needs goes into the platform properly, in a platform
  release: most likely a list of destinations that several mods can add entries to, and a "close the menus" result
  for pages. Until then the browser opens as an ordinary platform page from the MODS tab. Done in the loader port
  (6 December 2026): a page of rows under MODS > YOUR MODS > TrackLoader. A row can't close the menus, so the player
  closes them after picking a track, and Storm Island, which the modified platform's tile sent to the game's own
  travel, is left out. suderek's XAML browser (`track_browser.h`) is kept, with its tests, for when the platform has
  a place for it.
- B. Keep shipping a modified platform until the platform catches up.

**Decided, 30 November 2026: A.** suderek is withdrawing his platform pull request
(Trinculo54/fh2-mod-platform#29). Trinculo54 owns the platform side of this; still open: suderek lists what the
browser needs from the platform, so it can go into a platform release. The submodule is pinned at v2.10.0, the latest
release.

Also here: suderek's loader has a second build, `TrackLoaderCPS.dll`, that works with Car Pack Studio. **Decided,
30 November 2026:** dropped; the standalone `TrackLoader.dll` is the one this repository builds and releases (the
loader port removed the CPS code and renamed `TrackLoaderCPS.cpp` to `TrackLoader.cpp`). Two of
his Python tools (`build_prop_fix.py`, `build_thumbnails.py`) use Car Pack Studio's Python package: the four files
they need are public in suderek22/AzimuthModStudio and are copied into `world/cps/` (1 December 2026, his suggestion).
The thumbnail tools stay optional.

## As the halves join

### 7. Track ids

The container gives each track new rows from 10000. The pipeline uses ids below 10000 in blocks of ten: the world,
then its races (a race's route id, track id and event id are the same number).

- **A. 10000 and up, in blocks of ten**: `10000 + 10k` for track k's world, `+1` to `+9` for its races. Dunsfold
  keeps 10000.
- B. Two ranges, one per kind of track.

Proposed: A. To check first: that the game's race tables and route files accept ids of 10000 and more. Also a small
registry in `tracks/README.md`, so two people porting at once do not pick the same block.

### 8. The world data

- **A. The container's writer for every track.** The pipeline hands over a scene description; the placement-slot
  ceiling goes.
- B. Keep both routes.

Proposed: A. The work is the hand-over ([architecture.md](architecture.md)).

### 9. Collision

- **A. Native physics templates** (the container). No hooks, nothing to clash with other mods.
- B. The pipeline's own format behind hooks.

Proposed: A. Open: Dunsfold asks for every collision root from every zone, which will not do at Le Mans' size, so
per-zone requests are needed first.

### 10. Shaders

- **A. FH2 shaders first, patched source shaders as the fallback, chosen per material.**
- B. One route per track.

Proposed: A. Unknown: nobody has yet run both kinds of material in one track. Stage 3, step 9 of the roadmap is that
test, on Dunsfold.

### 11. Streaming and memory

Dunsfold keeps the whole map in memory (about 1.3 GB of textures) to hide a texture fault after driving away and
back. Le Mans has about 3.5 GB of textures.

- A. Find and fix the fault, then stream per zone.
- B. Keep everything in memory and cut texture sizes for big tracks.
- **C. Per-zone requests for models and collision now; textures stay resident until the fault is understood.**

Proposed: C, then A. This is the largest technical risk in the merge.

### 12. One manifest

Both sides have a `track.ini`. Proposed: the container's, as Format 1, and a Format 2 that adds the pipeline's
sections ([track-format.md](track-format.md), section 7). Format 1 packs keep loading.

### 13. Saves

The container's sanitiser makes a save taken on a custom track say "mainland, Airport". With racing, a save will also
hold results for events that only exist with the pack installed.

- **A. The sanitiser on by default, and find out what a save with custom race results does when the pack is gone,
  before racing is released.**
- B. No saving of race progress on custom tracks at first.

Proposed: A, falling back to B if the answer is bad.

### 14. Getting to a track

Proposed: the container's browser and travel for players. The pipeline's title-screen entry (boot straight onto a
track) stays as a setting for testing, off by default.

### 15. Time, weather and the look

Proposed: the manifest carries an entry time and weather (the container's) and a look (the pipeline's), and says
whether the clock runs. The loader applies them on arrival and restores the mainland's on return, as it does now.

## Housekeeping

### 16. Releases of track packs

The repository holds no game files. A built pack is made from a commercial game's content.

- **A. This repository releases the loader only.** Each author decides where and whether to share packs they built;
  the browser's update check keeps reading the `GitHubRepo` in each pack's manifest.
- B. Packs are attached to releases here.

Proposed: A.

### 17. Version

Proposed: the first release from here is 0.8.0, continuing TrackLoader's numbering, since players' update checks
compare against it. `CMakeLists.txt` says 0.0.0 until then.

### 18. What happens to the two old homes

Proposed: suderek's repository stays up as the home of the Dunsfold pack and its history, with a line pointing here
for the loader once the first release from here is out. Trinculo54's pipeline has no public home; it moves here piece
by piece.

### 19. Private or public

The repository is private for now. Proposed: make it public when stage 1 is done (the loader builds from here and
Dunsfold rebuilds by hash), so the first thing people see works.

### 20. Testing in game

Proposed: each of us runs the acceptance test for our own area on our own install, and a change to travel, saves or
the manifest is run by both before a release.
