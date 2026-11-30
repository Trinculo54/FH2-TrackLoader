# Contributing

How we work in this repository, agreed by both authors on 30 November 2026. Change it by pull request like anything
else.

## Branches

- `main` is always in a state that builds and that we would be happy to tag. Nobody commits to it directly (the
  repository's first commits, which made this layout, are the one exception).
- One branch per change, from `main`: `feature/<what>`, `fix/<what>`, `docs/<what>`, `move/<what>` for code moving in
  from either project.
- Keep a branch to one topic. A move of existing code and a change to that code are two pull requests, so the move
  can be checked as "nothing changed".

## Pull requests

- Title: the area, then what changes, such as "Loader: mount archives on the game thread" or
  "Materials: map road_basic onto FH2's road shader".
- Body: what changes, why, what it needs (platform version, a rebuilt pack, a restart), and how it was tested. Say
  plainly what was seen in game and what was only checked offline.
- CI must pass.
- Merge when the reviewer for that area has approved (below). Either of us may merge.

## Who reviews what

| Area | Reviewer |
|---|---|
| `loader/`, `world/`, `shaderpatch/` (the container and the fallback) | suderek |
| `pipeline/` (geometry, materials, lighting, racing) | Trinculo54 |
| `docs/track-format.md`, the manifest, the hand-over between the halves | both |
| Anything that needs a change in the FH2 Mod Platform | Trinculo54, in the platform's own repository |
| `cmake/`, `scripts/`, `.github/` | Trinculo54 |
| `tracks/<venue>/` | whoever ported the track |

A change that crosses areas needs both. For your own area, ask the other for a look when the change is risky (saves,
travel, hooks); otherwise a passing CI and your own in-game check are enough.

## Commits

- A sentence-case subject with the area first: "Travel: ...", "Collision: ...", "Docs: ...". The version in
  parentheses on release commits.
- The body is prose: the cause first (with game addresses where they help), then the fix and what it falls back to.
- Code that moves in from one of the two projects says where from, such as "Moved from suderek22/FH2_TopGearDLC at
  <commit>, unchanged", so its history can be found.
- Commit under your own GitHub identity.

## What never goes in

- **Game files**: models, textures, shaders, audio, video, databases, or anything built from them, including test
  fixtures and built packs. Tests that need them take a path to your own game folder.
- Build output: `.obj`, `.dll`, `.exe`, `__pycache__`.
- Secrets, save files, and paths or names from your own PC.

## Code

- Match the file you are in.
- Every game address is for one build of the game. Byte-check every hook and direct call; on a mismatch turn that one
  feature off with a log line. `fh2mod_init` always returns 0.
- Publish files, database rows and hooks through the platform, so other mods' changes are kept. If the platform lacks
  something, open an issue there rather than adding a private hook that would clash later.
- Never write to the game's own files or to saves.
- Log lines and documents are plain English in full sentences, with British spelling, and say what the player sees.
- Python: tests beside the code as `tests/test_*.py`; no game files in them.

## Testing

1. Offline first: the Python tests, the native tests, and a rebuilt pack compared by hash where a builder changed.
2. Then in game, on a test install with saves backed up. Follow the acceptance run in
   [docs/porting-guide.md](docs/porting-guide.md).
3. Keep the logs of the run with the pull request: `fh2-mods\platform.log` and the loader's own.

A change is done when it has been seen working in game, not when its checks pass.

## Releases

1. Bump `project(... VERSION x.y.z)` in `CMakeLists.txt`; it is the single source of the version.
2. Bump the `platform` submodule to the latest platform release, and update `README.md` and
   `scripts/dist-readme.txt` together.
3. Add the release to `CHANGELOG.md`.
4. Merge, then tag `vX.Y.Z` on `main`. CI refuses a tag that does not equal the version, builds the zip and makes a
   draft release; one of us writes the notes and publishes it.
