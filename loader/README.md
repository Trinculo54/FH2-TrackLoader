# loader: the mod

`fh2-mods\TrackLoader.dll`, a mod for the FH2 Mod Platform. Part of the container. **Filled from suderek's
TrackLoader** (https://github.com/suderek22/FH2_TopGearDLC, the `track_*.h` headers and the entry point).

What it does, as it does today in TrackLoader 0.7.4:

- finds track packs in `fh2-mods\CustomTracks`, checks each pack's manifest and file hashes, and registers its
  database rows;
- mounts a pack's archives through the game's own archive mounts while the game runs;
- travels from the mainland to a track and back to the Airport, through its own travel states;
- keeps saves safe: a save made on a custom track loads on the mainland, with or without the mod;
- shows the Tracks browser in the pause menu, the pause map, the Garage, and the entry time and weather.

What will be added from Trinculo54's side, once the container is in (see [../docs/roadmap.md](../docs/roadmap.md)):

- the runtime half of racing: races on a custom track, Drivatars in free roam, the driving line;
- the runtime half of lighting: the track's own time of day and weather instead of a frozen clock.

| Folder | What lives there |
|---|---|
| `src/` | The DLL's sources, moved from suderek's TrackLoader 0.7.4; not built until ported |
| `tests/` | Native tests that need no game, moved from the same commit |
| `build.bat` | suderek's MSVC build, moved unchanged; it builds from the old flat layout until the port updates it |

Rules that come with the platform (its `docs/writing-a-mod.md` has the full list): every game address is for one
build of the game and is byte-checked before use; a failed check turns that one feature off with a log line and never
crashes; `fh2mod_init` always returns 0.
