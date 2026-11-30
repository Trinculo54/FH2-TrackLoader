# pipeline: the content pipeline

The Python tools that turn a track from another game into FH2 content: its geometry, its materials on FH2's own
shaders, its lighting, and its racing. **Filled from Trinculo54's FM5 import pipeline**, whose reference track is
the full Le Mans circuit.

The pipeline does not write the track's container. It describes a scene and hands it to [../world/](../world/), which
writes the native files. Until that hand-over exists, the pipeline's tools arrive here as they are and the two halves
are joined step by step (see [../docs/roadmap.md](../docs/roadmap.md)).

| Folder | What lives there | Filled from |
|---|---|---|
| `sources/` | Readers for the source game's files, one sub-folder per game (`fm5/` first) | both |
| `geometry/` | Choosing what to import, tiles, level-of-detail bands, culling | Trinculo54 |
| `materials/` | The table that maps source materials onto FH2 shaders, textures, tints | Trinculo54 |
| `lighting/` | Ground ambient occlusion, time of day, weather, clouds, the look | Trinculo54 |
| `racing/` | Routes, the start grid, AI lanes, race events, rewards, the driving line | Trinculo54 |
| `tests/` | Checks that need no game files | Trinculo54 |

A material with no FH2 match goes to [../shaderpatch/](../shaderpatch/) instead of stopping the import.
