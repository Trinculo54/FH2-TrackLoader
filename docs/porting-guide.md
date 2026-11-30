# Porting a track

An outline. Each section is to be written when the tools it describes have moved in; until then it says which side
it will be filled from. The aim is one command per track, driven by `tracks\<venue>\track.toml`.

## 1. Before you start

- What you need: your own copy of the source game, FH2 on Azimuth, Python 3, disk space. *To be filled from both
  sides.*
- What can be ported today and what cannot (layouts without their own world file, heights below zero, very large
  venues). *To be filled from Trinculo54's side: the survey of FM5's venues.*
- Back up your saves first. Use a test install, not the one you play on.

## 2. Look at the source track

- Inventory: placements, models, textures, collision, AI data, the database row. *To be filled from suderek's side
  (the source audit) and Trinculo54's side (the venue survey).*
- The shader preflight: which of the track's shaders already map onto FH2 shaders, and which are new. *To be filled
  from Trinculo54's side.*

## 3. Settings for the track

- Starting `tracks\<venue>\track.toml`: ids, names, layout, what is derived and what you set by hand. *To be filled
  from Trinculo54's side.*

## 4. Geometry

- Choosing what to import, tiles, LOD bands, cull distances. *To be filled from Trinculo54's side.*
- Grass: culling at the source game's own fade distance. *To be filled from suderek's side.*
- Small props that vanish at about 100 m: the small-object cull. *To be filled from suderek's side.*

## 5. Materials

- Mapping a new source shader onto an FH2 shader: one table row, then a look in game. *To be filled from Trinculo54's
  side.*
- When a material will not map: the patched-shader fallback and what it costs (no real-time shadows, headlights or
  night). *To be filled from suderek's side.*
- Road paint, skid marks, kerbs, tints. *To be filled from both sides.*

## 6. Collision and surfaces

- Triangles to native physics templates; surfaces mapped by name between the two games' surface tables. *To be filled
  from suderek's side.*
- Smashable props and solid props. *To be filled from suderek's side.*

## 7. Navigation, zones and streaming

- The cell grid, zones, chunks; what stays in memory and what streams. *To be filled from suderek's side.*
- Large tracks. *To be filled from both sides once Le Mans runs in the container.*

## 8. Lighting and the look

- Ground ambient occlusion, time of day, weather, clouds, fog. *To be filled from Trinculo54's side.*
- Entry time and weather. *To be filled from suderek's side.*

## 9. Racing

- Routes, the start grid, lanes, events, the sign-up zone, rewards, cameras. *To be filled from Trinculo54's side.*

## 10. Getting there and back

- The arrival pose, travel files, the browser entry and its artwork, the pause map, the loading screen. *To be filled
  from suderek's side; the world map and loading video from Trinculo54's side.*

## 11. Build, check, install

- The one build command and its checks; what each check proves and what it does not. *To be filled from both sides.*
- Installing a pack into a test install; the first-launch restart. *To be filled from suderek's side.*

## 12. Testing in game

- The acceptance run: travel in, drive a lap, look for flicker while moving, night and rain, a race, travel back,
  save and reload, repeat. *To be filled from both sides.*
- Which logs to keep after a run (`fh2-mods\platform.log` and the loader's own). *To be filled from suderek's side.*

## 13. When something looks wrong

- Symptom, cause, fix. *To be filled from suderek's issue-resolution table and Trinculo54's debugging notes.*

## 14. Sharing a track

- What a release holds, and who may share what. See [LAYOUT-NOTES.md](LAYOUT-NOTES.md), "Releases of track packs".
