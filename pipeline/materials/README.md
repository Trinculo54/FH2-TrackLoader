# pipeline/materials

The mapping from the source game's materials onto FH2's own shaders, so imported surfaces take FH2's sun shadows,
headlights, night and weather. Empty for now. **To be filled from Trinculo54's FM5 import pipeline**: the shader
table (one row per source shader), texture conversion, tint bakes, and the preflight that lists every unmapped
shader of a track before anything is built.

The rule: an unmapped shader never stops an import. It is listed, and its materials use the patched source shaders in
[../../shaderpatch/](../../shaderpatch/) until someone adds a row for it.
