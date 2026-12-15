# The track pack format

What a built track is: the files, the ids, and what the content pipeline must produce for it.

Sections 1 to 5 are **Format 1**: the container's format, as TrackLoader 0.7.4 builds and loads it today. They are
checked against the loader (`loader/src/TrackLoader.cpp`, `track_media.h`, `track_artwork.h`, `track_pause_map.h`,
`track_time_weather.h`, `track_lifecycle.h`, `track_pose.h`) and the builders (`world/build_session.py`,
`world/build_media.py`), and the released Dunsfold manifest and catalogues are recorded in
[the Dunsfold reference](../tracks/dunsfold/README.md). Format 1 is frozen: a pack that follows these sections keeps
loading. A change to what a pack must contain is Format 2 (sections 6 and 7); a loader that reads Format 2 still
loads Format 1 packs.

## 1. Where a pack lives

```
<Azimuth folder>\fh2-mods\CustomTracks\<Name>\
  track.ini              the manifest
  registration.sql       additive database rows for this track
  media\                 the world catalogue and mediaoverride files
  visit\                 the travel catalogue and mediaoverride files
  browser\               artwork for the Tracks browser
    poster.swatchbin
    logo.swatchbin
  map\                   optional pause-map tiles
    pausemap.swatchbin
    pausemap-high.bin
```

The loader publishes a pack's files into the game's `game:\media\...` namespace through the platform (`set_file`,
which writes to the platform's override folder) and through native archive mounts. `game:\media\...` is a logical
path; nothing is copied over the game's own files.

The loader also reads packs from the legacy `fh2-mods\TrackPacks\<Name>\`, after `CustomTracks`. Folders that are
links (reparse points) are skipped. When two packs share a track id, environment id or media name, the first one
read keeps it and the other is refused.

Not part of a pack: the optional `fh2-mods\TrackLoaderMapProfiles\` holds `MapProfileHud.xml`,
`MapProfilePauseMenu.xml` and `MapProfileTest.xml` (each up to 1 MiB), which the loader publishes as the game's
`UI\` map profiles for every track. The Dunsfold build writes them.

## 2. Identities

| Identity | Rule (Format 1) |
|---|---|
| Track id | 10000 to 2147483647, unique. Stock: the mainland is 542, Storm Island 549 |
| Environment id | 10000 to 2147483647, unique |
| Media name | The track's folder name under `mediaoverride\tracks\`, unique without regard to case; 1-48 ASCII letters, digits or underscores, starting with a letter |
| Lifecycle namespace | `trackloadercps` or `trackloadercps_<suffix>`, lower case, 32 characters at most, unique |

The experimental session builder generates additive `Tracks` and `Environments` registration. The shipped
Dunsfold 0.7.4 SQL additionally registers experimental event, race and bucket-list rows and updates two start
fields on its custom track. In an isolated test against the reference database it preserved existing rows,
accepted a repeat and rejected a conflicting event; other cases require their own checks. The loader queues and
applies enabled-pack registration SQL before full world and visit catalogue validation; later rejection of a pack
does not mean its registration was never queued. Do not assume the loader itself enforces these SQL-specific
conflict or stock-row guarantees.

What the loader does check:

- `registration.sql` is queued only for a pack with `State=experimental`, `Enabled=1`, valid ids and media name,
  `Format=1`, `Delivery=mod-managed` and `Registration=registration.sql`. The file must be under 1 MiB and match
  `RegistrationSha256`.
- Once the platform has built the database, the loader reads it back. For each enabled track it needs exactly one
  `Tracks` row joined to its `Environments` row with: `Id` and `MediaTrack` equal to the track id, `EnvironmentId`
  equal to the environment id, `MediaName` on both rows equal to the media name, `RibbonIndex=0`, `Route=0`,
  `ContentId=0`, `Active=1`, `Renderable=1`, `IsInstalled=1`, `IsPurchased=1`, and `ShowOnMap=0` on the
  environment. If any enabled track fails this, the loader stops and no custom track is available that session.

## 3. The manifest, `track.ini`

```ini
[Track]
Id=10000
Name=Dunsfold Aerodrome
Author=suderek
Version=0.7.4
GitHubRepo=suderek22/FH2_TopGearDLC
State=experimental
Reason=Experimental track; career changes have not been audited.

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
SaveDuringVisit=0
VisitDirectory=visit
VisitCatalogSha256=<hash>
RegistrationSha256=<hash>
ArrivalPosition=283.592712,0.381009579,195.880096
ArrivalFacing=-0.998773813,-0.0034530554,0.0496612005

[Browser]
PosterSha256=<hash>
LogoSha256=<hash>
```

See the [released manifest](../tracks/dunsfold/reference-track.ini) for the actual hashes and complete Dunsfold
values. Keep the file ASCII: Windows reads `track.ini` in the system code page, so UTF-8 letters outside ASCII
come out wrong.

`Name` (up to 127 characters) and `Reason` (up to 511) must be nonempty; `State` must be `experimental` or
`blocked`. A blocked track is listed in the browser with its reason and can't be picked. An enabled experimental
pack also needs the local DLC fields, world and visit catalogues, registration and arrival pose.
`ArrivalPosition` and `ArrivalFacing` are three finite comma-separated numbers; the facing vector's squared length
must be within 0.001 of one. `Author`, `Version` and `GitHubRepo` are shown in the browser (up to 510
characters each). In 0.7.4 the browser checks for updates only when `GitHubRepo` is `suderek22/FH2_TopGearDLC`.

Values are compared exactly, case included: `Format=1`, `Delivery=mod-managed`, `Registration=registration.sql`,
`VisitDirectory=visit`. `[Media] Directory` is 1 to 64 letters, digits, `-` or `_`. Every SHA-256 is 64 lower-case
hex digits. `Enabled=1` loads the track; `Enabled=0` lists it as disabled; any other value refuses the pack.
`RestoreSavingOnReturn` and `SaveDuringVisit` must be `0` or `1`, or the pack is refused.

`LifecycleNamespace` defaults to `trackloadercps` if omitted; `Enabled` falls back to the legacy
`SessionOnly` value; with neither set, an experimental pack is refused. A second enabled track needs its own
namespace. `RestoreSavingOnReturn` and `SaveDuringVisit` default to `0`.
Saving during a visit implies saving after return and uses a separate
save-sanitisation path; neither setting establishes career safety. Independently, the loader's
`[Debug] BypassNativeSaveProtection` setting in `fh2-mods\TrackLoader.ini` defaults to `1` and can enable the
sanitised saving path even when the pack has `SaveDuringVisit=0`.

`[TimeWeather]` is optional and disabled by default. When enabled it requires `TimeHours` in [0, 24), `Freeze` 0 or
1, and integer `Atmosphere`, `Rain` and `Environment` percentages from 0 to 100. An invalid `[TimeWeather]` on an
experimental track lists it with the error as its reason, and it can't be picked. `[TrackVisual]` records baked fog,
light and shadow scales; it is descriptive, not a runtime adjustment.

`[Browser]`: if either hash is given, both files must be there and match. `browser\poster.swatchbin` is the game's
swatchbin texture at 1390x516 (983,123 bytes) and `browser\logo.swatchbin` at 290x179 (131,155 bytes), as
`world/build_thumbnails.py` writes them. Artwork that fails is logged and left out; the track still loads.

`[PauseMap]` is optional and disabled by default, and read only for an enabled experimental track. When enabled it
specifies `Size` (100-12000), `OffsetX` and `OffsetZ` (each within ±20000), `ZoomNearFraction` (0.1-0.95, default
0.4), and the SHA-256 values `Sha256` and `HighSha256` for the two map files: `map\pausemap.swatchbin`, one
3584x2048 BC7 swatchbin, and `map\pausemap-high.bin`, 28 1024x1024 BC7 swatchbins (4 rows of 7) joined row by row.
Invalid or unavailable map data disables the custom pause map; it is not proof of track playability.

Development keys, not part of Format 1: `[Experimental] StudioOutpost`, `StudioStockRoomControl` and `GarageTrace`
(Dunsfold's Garage work; the first two act only on track 10000). The released Dunsfold manifest has none of them.

### Catalogues

`media\media.catalog` starts with `TLCPS-MEDIA-1`, a tab, the media name and LF; `visit\media.catalog` uses
`TLCPS-VISIT-1` instead. Each subsequent LF-terminated row is a lowercase SHA-256, a tab, a decimal byte size,
a tab and a backslash-separated path, and the last row ends with LF too. Paths are relative to that component's
`mediaoverride\` directory. The manifest pins the catalogue hash; the loader also checks each listed file's size and
hash before publication. World paths must stay under `tracks\<MediaName>\`, and each part of a path uses only
letters, digits, `_`, `-`, `.`, `#` and spaces, isn't `.` or `..`, and doesn't end in a dot or a space. Duplicate
paths, including case-only duplicates, are rejected.
The loader accepts 1-4096 entries, with each file between 1 and 2147483647 bytes and each world path at most
240 characters. The catalogue itself may be at most 2 MiB. Media and visit paths must resolve to existing
absolute drive paths without redirected path components; network shares and reparse points are not supported.

The world must include `tracks\<MediaName>\bin.zip` and must not include an unpacked `bin\` folder. Every `.zip`
and `.minizip` in it is mounted natively, so each must pass the loader's archive check: a `.zip` with an end
record, no comment and one disk; a `.minizip` with the game's header, version 100 or 101. Every other file is
published as a file.

## 4. The world, `media\mediaoverride\tracks\<MediaName>\`

The released Dunsfold 0.7.4 catalogue lists 19 files:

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
| `ribbon_00\AI.zip` | AI resources |
| `ribbon_00\InstanceTemplates\objects\SMASHABLETEMPLATE.plib` | Smashable prop templates |
| `trackroutes\bucket_challenges_startend_locations.nt`, `trackroutes\route5001.nt` | Garage route and location data |

Packed resource keys: `(type << 24) | id`, with type 1 a collision template, 4 a model, 5 a streamed texture
(`(descriptor index << 4) | (level - 1)`), 12 a zone.

## 5. The travel files, `visit\`

The catalogue requires one `stateflow\<namespace>.xml` and four entity files:
`EntityModel\entities_<namespace>_enter.xml`, `_return.xml`, `_static_route.xml` and `_mainland.xml`, with the same
`entities_<namespace>` prefix on each. A sixth, optional file, `entities_<namespace>_native_race.xml`, is present in
the released Dunsfold pack. No other visit paths are accepted, and they are matched case and all, so
`stateflow\` and `EntityModel\` are written exactly so. The catalogue has five or six rows. These files are under
`visit\mediaoverride\`, not at the pack root.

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
| General race routes, start grids and AI lanes | Define their semantics and files; Format 1 can already catalogue route files |
| General race events and their database rows | A second SQL file, `races.sql`, with its own hash, and `[Races] Ids=`; Dunsfold's existing experimental rows live in `registration.sql` |
| The sign-up zone, rewards, race cameras | Files, listed in the catalogue |
| Crowds, the start gantry, placed effects | Files, listed in the catalogue |
| A general world map and its icons | Extend the existing Format 1 pause-map support into one map system |
| The loading video | A file, with `[Loading] Video=` |
| Loose files published per track | A `[Files]` list of `game path=pack path` pairs, hash-pinned like the rest |

To be filled from Trinculo54's side: the exact file names and formats of each row, as each piece moves in.
