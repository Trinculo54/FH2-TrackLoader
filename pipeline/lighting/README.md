# pipeline/lighting

How the track is lit. Empty for now. **To be filled from Trinculo54's FM5 import pipeline**: the source game's ground
ambient occlusion carried in FH2's top-down ambient occlusion tiles, the time-of-day set, weather presets, clouds,
and the per-track look.

To be reconciled with suderek's side, which sets a fixed entry time and weather per track and bakes fog into the
track's settings file. Proposed: the manifest carries both, a default time and weather on entry and whether the clock
runs.
