# The track pack format

What a built track is: the files, the ids, and what the content pipeline must produce for it.

The base is the container's format, as TrackLoader 0.7.4 builds and loads it today ("Format 1"). This page is written
from suderek's `TECHNICAL_INFO.MD`; **every detail is to be confirmed by suderek from the builders when they move
in**. The second half lists what the pipeline needs that Format 1 has no place for yet.

## 1. Where a pack lives

```
<Azimuth folder>\fh2-mods\CustomTracks\<Name>\
  track.ini              the manifest
  registration.sql       additive database rows for this track
  media\                 the world (hash-pinned by a catalogue)
  visit\                 the travel files (hash-pinned by a catalogue)
  browser\               artwork for the Tracks browser
    poster.swatchbin
    logo.swatchbin
```

The loader publishes a pack's files into the game's `game:\media\...` namespace through the platform and through
native archive mounts. Nothing is copied over the game's own files.

## 2. Identities

| Identity | Rule (Format 1) |
|---|---|
| Track id | 10000 or higher, unique. Stock: the mainland is 542, Storm Island 549 |
| Environment id | 10000 or higher, unique |
| Media name | The track's folder name under `media\tracks\`, unique without regard to case |
| Lifecycle namespace | `trackloadercps` or `trackloadercps_<suffix>`, lower case, 32 characters at most, unique |

Registration adds new `Tracks` and `Environments` rows. It never replaces a stock row, and a clash or an unexpected
schema stops with an error.

## 3. The manifest, `track.ini`

```ini
[Track]
Id=10000
Name=Dunsfold Aerodrome
Author=suderek
Version=0.7.0-beta.4
GitHubRepo=suderek22/FH2_TopGearDLC     ; where the browser checks for a newer release
State=experimental

[LocalDLC]
Format=1
EnvironmentId=10000
MediaName=TopGearCPS
Delivery=mod-managed
Registration=registration.sql

[Media]
Directory=media
CatalogSha256=<hash of the media catalogue>

[Experimental]
Enabled=1
RestoreSavingOnReturn=1
VisitDirectory=visit
VisitCatalogSha256=<hash>
RegistrationSha256=<hash>
ArrivalPosition=283.592712,0.381009579,195.880096
ArrivalFacing=-0.998773813,-0.0034530554,0.0496612005

[Browser]
PosterSha256=<hash>
LogoSha256=<hash>
```

Also present today: `[TimeWeather]` (the clock and weather set on arrival) and `[TrackVisual]` (a record of the baked
fog and light scales; descriptive only). To be filled from suderek's side: the full key list with defaults.

## 4. The world, `media\tracks\<MediaName>\`

Dunsfold's world is 15 files:

| File | What it is |
|---|---|
| `bin.zip` | Shader scenes and support files, in the game's own zip layout (raw deflate, an extra field holding each member's data offset) |
| `GeoChunk0.minizip` | Models, streamed textures, zones and collision templates, in the game's chunk archive (version 100, 4 KB deflate window) |
| `ChunkMap0.dat` | One packed key per archive entry, in archive order |
| `ChunkAssign.dat` | Which chunk each zone uses |
| `PVSZLookup.dat` | Cell number to zone |
| `TrackSettings.xml` | The environment's settings |
| `PhysicsDefinitions.bin` | Definitions for dynamic objects |
| `smoke.dds`, `staticcarcubemap.xpr` | Environment support files |
| `ribbon_00\<MediaName>_00.pvs` | The world root (version 60): draws, groups, texture descriptors, collision roots |
| `ribbon_00\<MediaName>out_00.hex` | The free-roam cell grid |
| `ribbon_00\<MediaName>_00.nav` | Navigation |
| `ribbon_00\<MediaName>_00.oww` | Waypoint cells |
| `ribbon_00\Locators.xml` | Named positions (car placement and so on) |
| `ribbon_00\CollObjs.xml` | Collidable objects (empty placeholders in FH2) |

Packed resource keys: `(type << 24) | id`, with type 1 a collision template, 4 a model, 5 a streamed texture
(`(descriptor index << 4) | (level - 1)`), 12 a zone.

To be filled from suderek's side: the catalogue's own format, and the files the smashable props add.

## 5. The travel files, `visit\`

One stateflow file and four entity files per track, named after the lifecycle namespace, with their own catalogue.
To be filled from suderek's side.

## 6. What the pipeline must produce for this format

For a pipeline-built track to be a pack, the pipeline has to supply the following. Each line says what happens to it
today on Trinculo54's side, and so what has to change.

| Needed by the pack | Today in the pipeline | What changes |
|---|---|---|
| Models and a full draw list for the world root and zones | Merged tiles placed on a stock track's placement slots | Hand the draw list to the world writer; the slot ceiling goes away |
| Materials in `bin.zip` | Materials on FH2 shader families, written into the stock track's layout | Emit them for the pack's own `bin.zip`; unmapped ones go to `shaderpatch/` |
| Texture descriptors and streamed levels | Re-tiled textures in its own chunk set | Emit descriptors and levels the writer can key and pack |
| Collision as native physics templates | Its own collision file, served through game hooks | Emit triangles with FH2 surface names; the writer makes templates; the hooks go |
| `.nav`, `.oww`, `.hex` | Written by its own tools | Use the container's writers; keep the pipeline's lanes and routes |
| `TrackSettings.xml` | Uses the stock track's | Emit the look into the track's own settings |
| Track and environment ids of 10000 or more | Ids below 10000 in blocks of ten | One id scheme (LAYOUT-NOTES.md, "Track ids") |
| An arrival pose | A spawn from the source game's pole position | Same value, written to the manifest |
| Poster and logo | None | Use the container's artwork step |

## 7. What Format 1 has no place for yet

The pipeline makes these and the format does not carry them. Proposed: a `Format=2` manifest that adds sections for
them, with Format 1 packs still loading unchanged.

| Content | Proposed place |
|---|---|
| Ground ambient occlusion tiles | Files in the world folder, listed in the catalogue |
| The look: time-of-day set, weather presets, clouds | `[Look]` in the manifest plus files; `[TimeWeather]` gains "the clock runs" |
| Race routes, the start grid, AI lanes | Files under the world folder's route folders |
| Race events and their database rows | A second SQL file, `races.sql`, with its own hash, and `[Races] Ids=` |
| The sign-up zone, rewards, race cameras | Files, listed in the catalogue |
| Crowds, the start gantry, placed effects | Files, listed in the catalogue |
| The world map and its icons | With the container's pause map; one map system, not two |
| The loading video | A file, with `[Loading] Video=` |
| Loose files published per track | A `[Files]` list of `game path=pack path` pairs, hash-pinned like the rest |

To be filled from Trinculo54's side: the exact file names and formats of each row, as each piece moves in.
