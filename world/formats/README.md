# world/formats

Readers and writers for the files a native FH2 track is made of. Empty for now. **To be filled from suderek's
TrackLoader**: the world file (`.pvs`, version 60), zones (`PVSZ`), the cell grid (`.hex`), chunk maps and the chunk
archive (`.minizip`), the native `bin.zip`, navigation (`.nav`, `.oww`), physics templates and physics definitions.

The rule for anything here: a writer is trusted once it reproduces the game's own file byte for byte.

To be reconciled with Trinculo54's side, which has its own readers and writers for some of the same files (the cell
grid, navigation, the chunk archive, the top-down ambient occlusion tiles): keep one of each, the one with the
stronger checks, and add what only one side has.
