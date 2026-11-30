# world: the native track writer

The Python tools that write a real FH2 track and assemble it into a pack. Part of the container. **Filled from
suderek's TrackLoader** (the `fh2_*.py`, `build_*.py`, `collision.py`, `navigation.py` and `spatial.py` tools).

It takes a described scene (models, placements, materials, textures, collision triangles, a centre line) and writes
what the game itself would read: the world file, visibility zones, streaming chunks, collision in FH2's own format,
navigation, the environment, and the pack around them. The format it writes is in
[../docs/track-format.md](../docs/track-format.md).

| Folder | What lives there | Filled from |
|---|---|---|
| `formats/` | Readers and writers for FH2's native files, each proved by reproducing a stock file byte for byte | suderek |
| `build/` | The build steps, in order, and the one command that runs them | suderek, then both |
| `props/` | Smashable props, object bounds and culling fixes, the Garage | suderek |
| `tests/` | Tests that need no game files | suderek |

The hand-over from the content pipeline is the one new thing to design here: today suderek's steps read FM5's files
directly, and Trinculo54's pipeline writes its own scene. See "The hand-over" in
[../docs/architecture.md](../docs/architecture.md).
