# Roadmap of the merge

The order things move in, and what has to be reconciled on the way. A proposal: the order matters more than the
dates, and nothing here is agreed until both authors have said so.

The principle: **the container moves first and is proved unchanged, then content joins it one piece at a time, each
piece seen in game before the next.** At every step there is a pack that works.

## Stage 0: agree the base

- Done 30 November 2026: the licence (MIT), the platform question (no modified platform in releases), how we work,
  and suderek joined the repository as a collaborator.
- Still to settle in [LAYOUT-NOTES.md](LAYOUT-NOTES.md) before code moves: the name, history and credit, the layout,
  the compiler.

## Stage 1: the container moves in (suderek's side)

1. The loader's sources to `loader/src`, its native tests to `loader/tests`. CI builds `TrackLoader.dll`.
2. The track writer to `world/`, the shader patcher to `shaderpatch/`, their tests beside them. CI runs the tests
   that need no game files.
3. The build passes folded into one command with Dunsfold's settings in `tracks\dunsfold\`.
4. **Proof:** Dunsfold rebuilt from this repository matches the released pack's catalogue hash, or every difference
   is listed and explained. The DLL built here behaves as 0.7.4 does in game.
5. `docs/track-format.md` confirmed against the code and frozen as Format 1.

First release from this repository: the same loader players have now, built from here.

## Stage 2: the hand-over

6. Design the scene description that passes from `pipeline/` to `world/` (see [architecture.md](architecture.md)).
7. Split the writer's FM5 reading from its FH2 writing, so the writer takes the scene description.

## Stage 3: content joins, smallest piece first

8. **Surfaces and collision.** The pipeline emits triangles with surface names; the writer makes native templates.
   This retires the pipeline's collision hooks.
9. **FH2 materials on Dunsfold.** The pipeline's shader table applied to the track that already loads: road, kerbs,
   barriers and buildings on FH2 shaders, everything else left on the patched shaders. The first time both shader
   routes run in one track. Looked for in game: sun shadows on the road, headlights at night, wet roads.
10. **Lighting.** Ground ambient occlusion tiles; the clock and weather no longer frozen on entry.
11. Format 2 of the manifest, for what stages 10 to 14 add.

## Stage 4: scale

12. **Streaming.** Per-zone requests in place of keeping the whole map in memory, and the texture corruption after
    driving away and back found or fenced in. Dunsfold first, as the small case.
13. **Le Mans in the container.** Its own world root, several chunks, collision requested per zone. This is the test
    of the hand-over at six times Dunsfold's size.

## Stage 5: racing

14. Routes, the start grid, lanes, events and rewards in the pack; races and Drivatars switched on in the loader.
15. Saves with races in them: what the sanitiser has to cover.

## Stage 6: presentation and more tracks

16. One map system (the pause map and the world map), the loading screen, browser artwork for every track.
17. A second and third pipeline track, to prove nothing is tied to one venue.
18. The porting guide written out in full.

## What must be reconciled

Each of these has an entry in [LAYOUT-NOTES.md](LAYOUT-NOTES.md) with the options.

| Topic | Container today | Pipeline today | Proposed |
|---|---|---|---|
| Track ids | New rows from 10000 | Rows below 10000, ten per track, world plus its races | 10000 and up, in blocks of ten |
| World data | Its own world root, zones and chunks | Rides on a stock track's placement slots | The container's writer |
| Collision route | Native physics templates, no hooks | Own format behind two hooks | Native templates |
| Shaders | Source shaders, patched | FH2 shaders by table | FH2 first, patched as the fallback, per material |
| Streaming | Whole map kept in memory | No per-area streaming, a larger file cache | Per-zone requests; needed before Le Mans |
| Per-track settings | `track.ini` with hashes | `track.ini` with spawn, look, files and SQL | One manifest, Format 2 |
| Saves | Sanitised to "mainland, Airport" | Not protected | The sanitiser, extended for races |
| Getting there | Pause-menu browser, own travel states | Title-screen entry, restart to switch | The browser; the title entry kept for testing |
| Time and weather | Fixed on entry | A tuned look per track | Both, in the manifest |
| Loose files | Published with `set_file`; restart after first install | Served at once through listing hooks | To be decided with the platform question |
| The platform | Needs a modified platform for the browser tile | Released platform | No modified platform in releases |
| Compiler | MSVC | llvm-mingw | llvm-mingw on CI |

## Not in the merge

- New source games beyond FM5. The layout leaves room (`pipeline/sources/<game>/`), and that is all for now.
- Online play on custom tracks.
