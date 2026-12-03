# pipeline/sources

Readers for the source game's files: placements, models and materials, collision triangles, the centre line with its
width and racing line, the start grid, the track's database row. Empty for now.

One sub-folder per source game, `fm5/` first. **To be filled from both sides**: suderek's FM5 world and placement
readers (`fm5_world.py`, `fm5_pvs.py`, for now in [../../world/](../../world/), moving here at stage 2), and
Trinculo54's FM5 scene, collision, AI and database readers. Where both read the same file, keep one.

A reader only reads. It never writes into the source game's folder.
