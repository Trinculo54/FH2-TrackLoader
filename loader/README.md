# loader: the mod

`fh2-mods\TrackLoader.dll`, a mod for the FH2 Mod Platform. Part of the container. **Filled from suderek's
TrackLoader** (https://github.com/suderek22/FH2_TopGearDLC, the `track_*.h` headers and the entry point).

What it does, as it does today in TrackLoader 0.7.4:

- finds track packs in `fh2-mods\CustomTracks`, checks each pack's manifest and file hashes, and registers its
  database rows;
- mounts a pack's archives through the game's own archive mounts while the game runs;
- travels from the mainland to a track and back to the Airport, through its own travel states;
- protects native saves during experimental visits and, when its sanitizer is active, rewrites track and pose data
  so a save resumes on the mainland; compatibility of career/profile changes has not been audited;
- shows the Tracks browser (for now a page under MODS > YOUR MODS > TrackLoader), the pause map, the Garage, and the
  entry time and weather.

What will be added from Trinculo54's side, once the container is in (see [../docs/roadmap.md](../docs/roadmap.md)):

- the runtime half of racing: races on a custom track, Drivatars in free roam, the driving line;
- the runtime half of lighting: the track's own time of day and weather instead of a frozen clock.

| Folder | What lives there |
|---|---|
| `src/` | The DLL's sources, from suderek's TrackLoader 0.7.4, ported to the released platform |
| `tests/` | Native tests that need no game, from the same commit |
| `third_party/sqlite/` | SQLite 3.53.4, compiled in, to read the game database and GitHub's release list |
| `build.bat` | suderek's MSVC build of the same DLL into `bin\`; CI and releases use CMake and llvm-mingw |

Rules that come with the platform (its `docs/writing-a-mod.md` has the full list): every game address is for one
build of the game and is byte-checked before use; a failed check turns that one feature off with a log line and never
crashes; `fh2mod_init` always returns 0.
