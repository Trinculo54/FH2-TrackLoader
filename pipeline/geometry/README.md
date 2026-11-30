# pipeline/geometry

What gets imported and how it is cut up for drawing. Empty for now. **To be filled from Trinculo54's FM5 import
pipeline**: choosing road, terrain, barriers, props and vegetation; merging into tiles; level-of-detail bands and
cull distances; the checks that run on a finished scene.

To be reconciled with suderek's side, which keeps the source game's models, instancing and levels of detail as they
are. Proposed: keep source models where they draw correctly and cheaply, and merge into tiles only where that is
needed, decided per kind of content.
