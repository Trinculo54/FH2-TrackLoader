# tracks: per-track settings

One folder per track, holding only what rules cannot decide for that track, plus notes. No game files and no built
packs: a pack is built on your own PC from these settings and your own copy of the source game.

Proposed layout:

```
tracks\<venue>\
  track.toml     the settings: source game and layout, ids, names, arrival pose, quality options, shader overrides,
                 material fixes, the look, entry time and weather
  NOTES.md       what was tried on this track and what was seen in game
```

First two, to be filled when the builders move in:

- `dunsfold\`: Dunsfold Aerodrome (FM5 Top Gear). **To be filled from suderek's side**: the accepted fixes of his
  media revisions as settings, so the pack rebuilds with one command.
- `lemans\`: Le Mans, the full circuit. **To be filled from Trinculo54's side**: the import recipe as settings.

Everything derived by rule (bounds, cell grid, spawn from the pole position, ambient occlusion grid, map frame) stays
out of these files.
