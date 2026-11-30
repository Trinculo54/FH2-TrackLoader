# Architecture

How the merged project is put together, and why it is split the way it is. This is a proposal until both authors have
agreed it; the open points are in [LAYOUT-NOTES.md](LAYOUT-NOTES.md).

## The two halves

The two projects solved different halves of the same problem.

| | The container (suderek's TrackLoader) | The content pipeline (Trinculo54's FM5 import pipeline) |
|---|---|---|
| The track itself | A real FH2 track: its own world file, zones, chunks, ids and database rows | Rides on an existing FH2 track's world data, with a ceiling on what fits |
| Switching tracks | Archives mounted while the game runs; travel from the pause menu | Needs a restart to switch |
| Collision | FH2's own physics templates, no hooks | Its own format behind two game hooks |
| Saves | A save made on a track loads on the mainland | Not protected |
| Materials | The source game's shaders, patched: no real-time shadows, headlights or night | FH2's own shaders: sun shadows, headlights, night, weather |
| Scale | Dunsfold: 3,567 placements, everything kept in memory | Le Mans: 21,325 placements, 13.6 km |
| Racing | Free roam only; AI and traffic off | Races with 7 Drivatars, free-roam Drivatars, the driving line |
| Also | Smashables, the Garage, the browser, the pause map, grass | Ground ambient occlusion, the look, the world map, the loading video |

So the container comes from suderek's side and the content from Trinculo54's, with suderek's patched shaders kept as
the fallback for materials that will not map onto an FH2 shader.

## The parts

```
the source game's files (your own copy; read only)
        |
        v
+---------------------------- pipeline/ ----------------------------+
|  sources/     read placements, models, materials, collision, AI   |
|  geometry/    choose what to import; tiles, LOD bands, culling    |
|  materials/   map each source shader onto an FH2 shader ----------+----> shaderpatch/
|  lighting/    ground AO, time of day, weather, the look           |      patch the source shader
|  racing/      routes, grid, lanes, events, rewards                |      when there is no FH2 match
+-------------------------------------------------------------------+
        |
        v   the hand-over: a scene description (to be designed)
        |
+----------------------------- world/ ------------------------------+
|  formats/     FH2's native files, byte-exact                      |
|  build/       geometry, zones, root, collision, navigation,       |
|               environment, media, travel files, registration      |
|  props/       smashables, the Garage                              |
+-------------------------------------------------------------------+
        |
        v
   a track pack: fh2-mods\CustomTracks\<Name>\      (track-format.md)
        |
        v
+----------------------------- loader/ -----------------------------+
|  TrackLoader.dll on the FH2 Mod Platform                          |
|  discovery and checks -> registration -> mounts -> travel ->      |
|  driving -> return -> saving; the browser, pause map, Garage      |
+-------------------------------------------------------------------+
        |
        v
   the game
```

## The hand-over

Today neither half talks to the other. suderek's build steps read FM5's files and write the native track in one
chain. Trinculo54's pipeline reads FM5's files and writes a finished scene for a different container.

The one new piece of design in the merge is the hand-over between them: what the pipeline gives the writer. Proposed
shape, to be worked out in the first weeks:

- **models and placements**: model payloads and a draw list (model, position, rotation, LOD bands, draw flags);
- **materials**: for each, either an FH2 shader with its textures and constants, or "use the source shader, patched";
- **textures**: descriptors and their streamed levels;
- **collision**: triangles with FH2 surface names;
- **the centre line**: waypoints with width, for navigation and for racing;
- **lighting**: ambient occlusion tiles, time-of-day and weather settings;
- **racing**: routes, grid, lanes, events;
- **poses**: where the player arrives.

The writer owns everything native from there on: ids, packed resource keys, zones, chunks, archives, hashes.

Until the hand-over exists, each track is built by its own side's chain, and the steps are joined one at a time in the
order of [roadmap.md](roadmap.md).

## Rules that hold everywhere

- **One build of the game.** Every address is for `forza_durango_release_final.exe` of 24 November 2015 (PE timestamp
  `0x565501ED`, image size `0x3A18000`). Hooks and direct calls are byte-checked first.
- **Fail soft.** A failed check turns one feature off with a plain log line. It does not crash, and it does not stop
  the rest of the loader or other mods.
- **Go through the platform.** Files are published with the platform's `set_file`, database rows with `add_sql`, hooks
  with its hook functions, so other mods' changes are kept. If the platform lacks something, ask for it there rather
  than working round it with private hooks.
- **Never write to the game's own files or to saves.** Everything is additive.
- **Evidence in layers.** A byte-exact round trip proves a format, not that the game accepts it; a log line proves a
  state, not what is on screen. A feature is done when it has been seen in game.
- **No game files in the repository.**

## Dependencies

- The FH2 Mod Platform, pinned as the `platform/` submodule. The release zip ships the platform DLLs built from it.
- Python 3 for the tools.
- To be filled from suderek's side: the helpers the browser artwork needs.
- To be filled from Trinculo54's side: the helpers the texture and video steps need.
