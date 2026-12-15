# Dunsfold 0.7.4 reference

This is a handover of the released Dunsfold pack's settings and recoverable build history. The
`world/build_dunsfold_from_sources.py` command builds from owned game inputs and a small set of preserved release
inputs; it is not a fresh asset-only rebuild. [reference-track.ini](reference-track.ini) records the manifest from
the 0.7.4 platform-2.9.1 release and is used by the command to verify the generated pack.

The released world and visit catalogues hash to the `CatalogSha256` and `VisitCatalogSha256` values in that file.
They list 19 and six files respectively. All listed sizes and SHA-256 values were checked against both the released
archive and its extracted pack. The registration SQL hash is recorded in the manifest too. The SQL is not
included here under the repository's no-game-data policy. **The session builder now has an opt-in 0.7.4 profile** for the released SQL. The default remains the simpler
intermediate registration. Use `--dunsfold-074-profile` only with the owned FH2/FM5 database pair and review the
generated hash against `56d370cd5...bee6aa`.

## What is known about the build

The release's `session.json` records 15 world and five visit files, not the final 19 and six. It is an intermediate
report, not an inventory of the shipped pack. Later additions include `AI.zip`, `SMASHABLETEMPLATE.plib`, two route
files and the native-race visit entity; other earlier files also changed.

The documented session invocation below gives the historical inputs and settings, but is not evidence that this
command alone produced the final release. Run it from `world/` with local inputs and a new output directory:

```powershell
python .\build_visit.py --stateflow <FH2-MOUNT>\media\stateflow.zip `
  --entitymodel <FH2-ENTITYMODEL-ZIP> --media-name TopGearCPS --output <NEW-VISIT>
python .\build_session.py --media <MEDIA-V32> --visit <NEW-VISIT> `
  --database <FH2-MOUNT>\media\Stripped\gamedbRC.slt `
  --source-database <FM5-MOUNT>\media\db\gamedb.slt --output <NEW-SESSION> `
  --arrival-position 283.592712 0.381009579 195.880096 `
  --arrival-facing -0.998773813 -0.0034530554 0.0496612005 `
  --restore-saving-on-return
```

See [the original build instructions](../../docs/dunsfold/TECHNICAL_INFO.MD) and
[accepted media chain](../../docs/dunsfold/PORT_GRAPH.md#2-accepted-media-chain-and-rejected-branches) for the
base-world stages, pass order, arguments and rejected branches. In brief, v7-v13 feed v15-v26, then the retained
shadow-input diagnostic, then v27-v32. The 0.7.3 world, restored signs and runway lights, helipad concrete donor,
and 0.7.4 Garage/route/locator changes follow. v14 and the other diagnostic branches marked rejected are not in the
accepted lineage. The release report records helipad donor model 604 for model 330 slot 3, and Garage route 5001
with preview position `1040,-1.85,80`.

### Recovered 0.7.0 to 0.7.3 world stages

The preserved 0.7.0-beta.4 and 0.7.1 releases share world catalogue SHA-256
`429a1538b39229f410a1d59f9065270f6e2fa6cb32dd3102e9a6d0980afea404`. Only the NAVW navigation and world root
catalogue entries differ from the 0.7.3 world. The following commands reconstruct the 0.7.3 **world media**
using the preserved 0.7.0 media and the local 0.7.3 `media.json` report:

```powershell
python .\build_dunsfold_073_media.py --source <0.7.0-MEDIA-COPY> --output <NEW-INTERMEDIATE-MEDIA>
python .\build_dunsfold_073_mirrors.py --source <NEW-INTERMEDIATE-MEDIA> `
  --reference-report <0.7.3-MEDIA>\media.json --output <NEW-0.7.3-MEDIA>
```

The first command reconstructs the HUD route using 12-metre segments and road type `b` (205 segments); its NAVW
file matches 0.7.3 exactly. It also repairs LOD links using unique matching model placements and their real draw
spacing: 466 link bytes change and 314 ambiguous or missing draws are left unchanged. All resulting LOD metadata
matches 0.7.3. The intermediate catalogue hash is
`6cae7ce34b7b231508b69cc4042964c8e5ae18c0a7ec5f3699201eed0cb3c8cf`.

The second command uses the recorded mirror-selection lists from the **preserved 0.7.3 report**, verifies that
report's hash and every selected draw, and checks the resulting root and catalogue hashes. The 783 initial
direct-flag selections and subsequent 72, 81, 37 and 15 additions account for all 988 flag changes. All 19
files in the rebuilt media directory, including its catalogue and the copied reference report, match the 0.7.3
release by SHA-256. These commands do not independently infer the mirror selection from game assets. The report
is a local, game-derived input; do not commit it. Both commands may hardlink unchanged files: work from an
independent media copy and never edit shared hardlinks in place.

### Recovered 0.7.3 pack assembly

The 0.7.0 pack already contains the same registration SQL, browser artwork and session report as 0.7.3. The
0.7.3 visit adds an Autoshow entity to two route groups; `build_dunsfold_073_pack.py` reconstructs these using the
existing visit helper and updates the manifest. The revised 0.7.3 pause-map files are still required as separate
local inputs and are checked by hash:

```powershell
python .\build_dunsfold_073_pack.py --source-track <0.7.0-PACK-COPY> `
  --world-media <NEW-0.7.3-MEDIA> --pause-map <0.7.3-MAP-DIRECTORY> --output <NEW-0.7.3-PACK>
```

All 34 files in the assembled pack matched the preserved 0.7.3 release by SHA-256. Running the smashable-props,
helipad and direct Garage commands below from that assembled pack then produced all 36 pack files and all three
map profiles matching 0.7.4. This verifies the connected stages from 0.7.0, **not** a fresh asset-only rebuild:
the 0.7.0 pack, 0.7.3 mirror report and pause-map images are still required. The output may hardlink unchanged
inputs; use independent copies and atomic replacements, and never edit the originals.

### Released registration validation

The shipped 0.7.4 SQL is also present unchanged in 0.7.0 and 0.7.3. It registers track and environment `10000`,
experimental event and race `900000`, bucket list `7` and challenge `77`. It also sets the custom track's start-grid
and flying-start IDs to `220` and `1`. The default `build_session.py` / `build_dlc.py` registration covers only the
track and environment; its intermediate SQL hashes to
`02d77ec65ba75dc4718217cf0d8d6212f32b74b1c934f3962a5f75451b7880e5`. The Dunsfold 0.7.4 profile generates the
released registration instead, with hash `56d370cd5a71e78a48a64964bd71cdc20737e0c3caed0d0c9ba39be6f7bee6aa`.

Validate the preserved SQL against an unmodified local FH2 database from `world/`:

```powershell
python .\verify_dunsfold_registration.py --database <FH2-MOUNT>\media\Stripped\gamedbRC.slt `
  --registration <0.7.4-PACK>\registration.sql
```

The verifier checks the released SQL hash, opens the database read-only and runs the SQL only on an in-memory
copy. On the local reference database, each of the six affected tables gained one row and no existing rows were
removed or changed. Reapplying the SQL made no further changes, and a conflicting event was rejected with
rollback. This validates those specific offline cases, not the actual platform transaction, in-game race or
save safety. It refuses a source database already containing any of these custom IDs.

### Recovered 0.7.3 to RC10 world stages

The preserved 0.7.3 pack has catalogue SHA-256
`39bd9dc62f41e2e7b0a87da5564542e7c9a152704b190954cf4ed75174e6f081`, exactly the source recorded by
the release's smashable-props report. Using an independent copy of the pack and a local FH2 Anthem track:

```powershell
python .\build_smashable_props.py --source-track <0.7.3-PACK-COPY> `
  --anthem <FH2-MOUNT>\media\tracks\Anthem --output <NEW-SMASH-PACK>
python .\build_dunsfold_helipad.py --source-track <NEW-SMASH-PACK> --output <NEW-HELIPAD-PACK>
```

The smashable pass produces catalogue
`a6b28a17849417f43a218c921444a938c8a14c5b86c3078457ebdb00a3648ae0`. Its recorded prop report matches RC10;
only the helipad model and world-root texture bindings then differ from RC10. The recovered helipad builder copies
the donor material payload while preserving the target slot metadata and adds missing texture bindings. Its
resulting world catalogue and `media.json` are byte-identical to RC10, catalogue
`0681f0671340be51cb131f2283adfdf7f0d21cc7654e9550731641e898accdfc`. The recovered builder explicitly checks
both catalogue hashes; it is specific to these reference inputs, not a generic material conversion.

This recreates the RC10 **world**, not its full pack: its visit files, registration SQL and manifest still differ
because RC10 includes the intermediate studio outpost. The direct final build below does not require that
intermediate outpost or its temporary SQL.

### Direct 0.7.3-derived pack to 0.7.4 release

The final outdoor Garage visit can be generated directly from the helipad pack above. The stock entity templates,
map profiles and measured track collision are used locally:

```powershell
python .\build_dunsfold_release.py --source-track <NEW-HELIPAD-PACK> `
  --stock-media <FH2-MOUNT>\media --output <NEW-RELEASE-OUTPUT>
```

The output contains `TopGear` and `TrackLoaderMapProfiles`. The builder checks the input world and visit
catalogues, registration SQL, and source manifest, verifies listed media files, and requires the released world and
visit catalogue hashes. The preserved registration SQL is already the final SQL; no temporary studio registration
is added. All 36 output pack files and all three map profiles matched the original 0.7.4 release by SHA-256 using
the preserved 0.7.3 pack and the local FH2 inputs. This reproduces the final result, not the historical studio
outpost's intermediate files or a build from original game assets alone.

The builder may hardlink unchanged files to its input; use an independent input pack copy and do not edit linked
files in place. It does not configure or install the loader. Do not modify the original pack or game files.

### Single-command recovered build

The recovered stages above can be run together from `world/`. Supply the unpacked TopGear pack directories for
0.7.0-beta.4 and 0.7.3, plus the owned FH2 `Mount\media` directory:

```powershell
python .\build_dunsfold.py --source-070-pack <0.7.0-PACK>\fh2-mods\CustomTracks\TopGear `
  --reference-073-pack <0.7.3-PACK>\fh2-mods\CustomTracks\TopGear `
  --fh2-media <FH2-MOUNT>\media --output <NEW-OUTPUT>
```

The command reconstructs 0.7.3 media and pack, applies the smashable and helipad passes, then builds the 0.7.4
release and map profiles. It checks the source pack versions and validates the final manifest, catalogue hashes,
registration SQL and browser artwork against [reference-track.ini](reference-track.ini). The output must be a new
directory; intermediate files are temporary and removed when the command exits. This is a reproducible replay from
preserved 0.7.0/0.7.3 data, not a build from original FM5/FH2 source assets. The 0.7.3 mirror-selection report,
pause-map images and 0.7.0 pack remain required local inputs.

### Source conversion and release in one command

The earlier conversion and reconstruction can also be run together from `world/`. Supply the extracted FM5
TopGear source, owned FH2 and FM5 `Mount\media` directories and the two separately supplied pause-map files.
The [0.7.3 release](https://github.com/suderek22/FH2_TopGearDLC/releases/tag/0.7.3-beta) contains the reference
map files. If using that archive, extract it outside this repository; do not install its platform or loader.

```powershell
python .\build_dunsfold_from_sources.py --source <FM5-TOPGEAR> `
  --fh2 <FH2-MOUNT>\media --fm5 <FM5-MOUNT>\media `
  --pause-map <PAUSE-MAP-DIRECTORY> `
  --forzatech <FORZATECH-DIRECTORY> --converter <SWATCHBINCONVERTER>\build.ps1 `
  --output <NEW-OUTPUT>
```

The command regenerates the two browser images from game assets. This requires NumPy, Pillow, ForzaTech's `xg.dll`,
its runtime configuration and libraries, Windows PowerShell, a matching .NET runtime and a C# compiler. Alternatively,
replace `--forzatech` and `--converter` with `--artwork <0.7.0-PACK>\browser` to use the preserved images.
Generated images are checked against the released hashes before use. The converter's temporary files are isolated
inside the build workspace.

The mirror stage uses the recorded Dunsfold model selection in [mirror-models.json](mirror-models.json), plus the
original draw flags, and checks that its reconstructed root and catalogue match 0.7.3. It does not need the old
manifest or media report. The pause-map directory must contain the two reference map files, which are validated
by hash. `--reference-073 <0.7.3-PACK>` remains available as an alternative to `--pause-map`, taking its `map`
directory only. The source command constructs the 0.7.3 pack directly from verified 0.7.0 components, so it does
not need the replaced 0.7.0 pause maps. The former
`--maps` option remains accepted: if supplied, those files are checked but not used. The builder refuses an existing
or overlapping output and verifies intermediate and final catalogue hashes before publishing; temporary stages are
removed on exit. The earlier report-based reconstruction matched all 34 files in the preserved 0.7.3 pack and
all 39 files in the 0.7.4 release and map profiles. The settings-based source command was also run with regenerated
artwork and separately supplied maps: 38 of the 39 installed pack/profile files matched byte-for-byte, including
both catalogues. Only `media\media.json`, a build report, differed because it records the reconstructed lineage
rather than copying the historical report.

The pause maps are external artwork, not game assets; each port needs its own separately supplied map artwork.
The historical maps used a user-supplied Google satellite image. The author states that its non-profit use is
permitted; verify the applicable rights and attribution before reuse or redistribution. Do not commit the maps or
other game-derived inputs and outputs.

### Recovered final Garage stage

The preserved 0.7.4-rc10 test baseline already includes the accepted world, restored props, helipad donor and an
earlier studio outpost. With an **independent copy** of that baseline, the final outdoor Garage stage was run from
`world/` as follows:

```powershell
python .\build_dunsfold_garage.py <RC10-COPY> <FH2-MOUNT>\media\tracks\HomeSpace02 <NEW-OUTPUT> --outdoor
```

The baseline needs `fh2-mods\TrackLoader.ini` and `fh2-mods\CustomTracks\TopGear\`; the builder also reads the
stock `media\ui` map profiles. It generates a `0.7.4-rc15` pack. The generated world catalogue, visit catalogue,
registration SQL, both reports and all three Garage map profiles matched the 0.7.4 release byte-for-byte.

Two final differences remained: `track.ini` had `Version = 0.7.4-rc15` and `GarageTrace = 1`, and the output
contained an uncatalogued `media\mediaoverride\tracks\TopGearCPS\triggerzones\tz_race_activations\studio_outpost.tz`.
On a disposable copy, changing the version to `0.7.4`, removing that manifest line and removing that one
uncatalogued file produced a pack in which **all 36 files** matched the release by SHA-256. The builder may hardlink
unchanged files: use an independent baseline copy and atomic replacement for edits, rather than editing linked files
in place. Never modify the original baseline or game files.

### Recovered shadow-input diagnostic

The original FM5 shader archive identifies 198 programs with t104 cascade samples. Neutralising t104 to zero and
t5 to one **only in those programs** gives the recorded 660 cascade and 462 projected replacements; six other
programs' 18 t5 samples remain untouched. Every one of the 1,122 resulting replacement instructions is present in
the corresponding released shader. `world/repack_media.py --diagnostic-ground-shadows` now implements this
opt-in diagnostic using the existing shader rewriter. It preserves the input and writes a new media directory:

```powershell
python .\repack_media.py --source <PRE-DIAGNOSTIC-MEDIA> --output <NEW-MEDIA> --diagnostic-ground-shadows
```

This is a retained compatibility compromise, not a dynamic-shadow translation. The original pre-v27 media
intermediate is unavailable, so matching instruction replacements and counts do **not** yet prove that this pass
reconstructs that intermediate byte-for-byte; compare the resulting catalogue when the missing inputs are recovered.

The preserved-pack replay starts from a 0.7.0 pack. The source conversion command above automates the earlier
lineage using recorded model settings and separately supplied pause-map artwork. The final
`media.json` is not a drop-in session-builder input: it reports `static_test_companions_present=false`, while
`build_session.py` requires it to be true. The current session builder also writes an earlier version string.

On 12 December, a fresh base conversion from local FM5 and FH2 inputs completed and the documented repack
operations were tried through v32. The `--repair-draw-lods` step stopped with `No draw needs LOD offset repair`;
the experiment continued without it because the current world writer already fills those offsets. The resulting
candidate catalogue was `a1c3025630d3814581ca309fb8373871e3bb802d7bb0c0cba4ea75edd5eb8865`, not the historical
v32 reference `4e26743fefd2541f7cb286d3fc2675ad75379f56102572e7e38cde8be2fb85f5`. This is not an exact rebuild
or evidence that skipping the pass is equivalent.

The candidate was then assembled into a session and passed through the documented cone, grass and remaining
shader stages. It reproduces 13 of the 17 world files in the preserved 0.7.0 catalogue, including the complete
geometry archive, world root and `bin.zip`. Its navigation and track settings still differ, and it lacks the AI
archive and bucket-list locators. Each remaining file was reproduced or identified independently:

- The FM5 source `ribbon_00\AI.zip` matches the missing archive.
- `build_openworld.py --road-type a` produces the reference navigation.
- Starting with the candidate settings, copy `ToneMapCockpitExposure`, `Cubemap`, `MaxCubemapInShadow`, and
  `CockpitFilmicTone` from the owned FH2 Anthem settings, set `SHLighting`'s `CockpitHemisphericalScalar` to
  `32.000000`, and serialize with an XML declaration. This matched the reference settings bytes.
- The four slot-63 locators can be regenerated from their authored transform and positions; a local CRLF-serialized
  reconstruction matched the reference locator bytes.

  | Locator suffix | X | Y | Z |
  | --- | ---: | ---: | ---: |
  | `exit1` | 287.577 | 0.384 | 195.185 |
  | `exit2` | 292.223267 | 0.384 | 199.106556 |
  | `start1` | 276.760 | 0.275 | 208.001 |
  | `start2` | 281.406267 | 0.275 | 211.922556 |

  Each is named `bucket_list_slot_63_<suffix>`, with GUID `0`, locator version `2` and a shared rotation whose
  `_11`, `_13`, `_31`, `_33` values are `-0.764189`, `-0.644993`, `0.644993`, `-0.764189`; the remaining
  rotation/affine values are the identity.

`build_dunsfold_070_media.py` now assembles those inputs into a new media directory and checks all 17 files
against the reference catalogue SHA-256
`429a1538b39229f410a1d59f9065270f6e2fa6cb32dd3102e9a6d0980afea404`:

```powershell
python .\build_dunsfold_070_media.py --candidate <CONVERTED-CANDIDATE-MEDIA> `
  --source-ai <FM5-TOPGEAR>\ribbon_00\AI.zip `
  --source-collision <FM5-TOPGEAR>\ribbon_00\TopGear_track_00.col `
  --anthem-settings <FH2-MOUNT>\media\tracks\Anthem\TrackSettings.xml --output <NEW-0.7.0-MEDIA>
```

The generated media was passed through both 0.7.3 world stages, followed by the remaining release steps. With the
preserved 0.7.0 pack's non-world data, 0.7.3 report and map inputs, all 39 output pack and profile files matched
the previously verified 0.7.4 replay. The candidate itself is the output of the earlier manual conversion and
repack stages: the individual command does not automate that lineage or create the complete 0.7.0 pack. The source
conversion command above does both. The intermediate output may hardlink unchanged candidate files; do not edit
those files in place.

The fresh session's registration SQL matches 0.7.0. The five-resource fresh visit can be converted into the
six-resource 0.7.0 visit, including the native-race launcher; its six resources, catalogue and report all match:

```powershell
python .\build_dunsfold_070_visit.py --source <FRESH-VISIT> --output <NEW-0.7.0-VISIT>
```

The 0.7.0 intermediate pack can then be assembled without a preserved pack directory, provided the separately
verified 0.7.0 browser artwork and pause-map files are available:

```powershell
python .\build_dunsfold_070_pack.py --session <FRESH-SESSION> --media <NEW-0.7.0-MEDIA> `
  --visit <NEW-0.7.0-VISIT> --artwork <0.7.0-BROWSER> --maps <0.7.0-MAP> --output <NEW-0.7.0-PACK>
python .\build_dunsfold.py --source-070-pack <NEW-0.7.0-PACK> `
  --reference-073-pack <0.7.3-PACK> --fh2-media <FH2-MOUNT>\media --output <NEW-0.7.4-OUTPUT>
```

The pack builder checks the registration, reference manifest and session-report hashes and the supplied browser
and map assets. The reconstructed world's `media.json` describes the recovered candidate, not the original
historical report; its catalogue and files match. The end-to-end replay from this reconstructed pack matched all
39 reference release and profile files, but still uses the preserved 0.7.3 report and maps.

**The historical 0.7.0 manifest enables saving during a visit.** This is an exact intermediate for reconstruction,
not a recommended install or evidence of save safety; do not install it for testing. The reconstructed pack may
hardlink input files, so do not edit linked files in place.

The historical shadow realignment pass found nothing to change on this candidate, and its route coordinates had
already been converted; neither skipped operation is proof of historical equivalence.

`track.png` is not an input to `build_thumbnails.py`; the artwork builder uses the FM5 and FH2 mounts, CPS helpers
and a converter. Neither that image nor generated artwork is needed in this settings handover.

## Validation still needed

The single-command replay completed locally. Its output matched the preserved 0.7.4 release byte-for-byte:
36/36 TopGear pack files and 3/3 map profiles. On that rebuilt output, the native `test_track_media` preflight
verified and pinned 19 files without publishing overrides; `test_trackloader` verified the experimental pack and
correctly refused activation because its stand-in platform does not provide native travel services. These native
checks are not a substitute for in-game validation.

The user reports that the in-game tests were positive. The 9 December 2026 test2 `platform.log` corroborates
TrackLoader discovering the Dunsfold pack, queuing native entry to track `10000`, reaching the gameplay-ready
state, enabling the custom map and time/weather preset, queuing the Tracks-page return, and verifying arrival at
the mainland Airport. The log also shows the game closing normally. This confirms a successful runtime entry and
return on that test install; it does not by itself establish what was visually inspected or prove the Garage,
save/restart behaviour, or career safety.

This run was in test mode: the log says `native save blocking bypassed`. It records one `LastTrackVisited` rewrite
and zero recognised pose-getter reads. Its `native saves passed=0` counter does **not** show whether a save occurred:
the bypass returns before that counter is incremented. The counter otherwise counts gate callbacks, not completed
saves. These logs do not establish that native save blocking works, that a game save was safely completed, or that
save/restart works. Career changes remain unaudited. The log also reports that the pause-map framing hook was
refused and unloaded presentation-table guard registration failed. These are recorded as known diagnostics for
future investigation; given the positive in-game
results, they do not block acceptance of the entry-and-return test. The later `pause map background active` message
does not establish that pause-map framing itself worked.

The offline pack/build checks do not validate the live platform transaction or establish a fresh asset-only rebuild.
The runs described above used a custom platform build.

The manifest has `SaveDuringVisit=0`, but the loader's separate
`fh2-mods\TrackLoader.ini` `[Debug] BypassNativeSaveProtection` setting defaults to `1` and can enable the
sanitised saving path anyway. In a separate 12 December test with the bypass set to `0`, the user reported a
successful guarded visit, save after return and reload. The visit log confirms early native protection, gameplay
on track `10000`, and verified mainland Airport arrival with saving enabled. At the point of return it records zero
sanitizer rewrites, recognised pose reads and pass-through gate callbacks; this does not demonstrate a blocked save
attempt or a completed native save after return. A second log confirms a restart, but not a specific save being loaded.

On that restart the guarded path again logged that saving was disabled until a verified mainland return. Players
using this test setting should not assume ordinary mainland saves are enabled immediately after a restart.

In a later 12 December test with the bypass set to `1`, the user changed cars, exited and restarted, and reported
that the selected car persisted and the game reloaded at a Festival site; an autosave was not observed. The user
confirmed that Festival spawning is expected with their Extra Options settings and is not a requested change. The visit log
confirms the sanitizer was installed, native saving was enabled and track `10000` reached gameplay-ready state,
followed by exiting without a logged mainland return. A separate log confirms the restart. The logs do not establish
when the car change was saved or the sanitised pose used for the reload, and the reported result does not by itself
establish general career safety.

With the released FH2 Mod Platform 2.9.2 and the repository-built loader, the user reported that the entry, return,
car-change and restart tests passed. The log confirms that the Tracks page opened, track `10000` reached gameplay
twice, a return to the mainland Airport was verified between visits, and the game exited and restarted after the
second visit. The installed pack and map profiles matched the reconstructed output byte-for-byte (36/36 pack files
and 3/3 profiles). Native save blocking was bypassed; the first return recorded one track rewrite and zero recognised
pose reads. The logs do not establish when the car change was saved or which pose was loaded. The same pause-map
framing and presentation-table guard hooks were refused and remain deferred as agreed.

Keep saves backed up. `TrackLoader.dat` is not a native-save backup: with the game closed, back up the
test install's entire `data\titles\1A96545B\saves` directory. To restore, replace the whole saves folder rather
than mixing revisions; see the platform's [save snapshot guidance](../../platform/docs/api.md#save-snapshots-api-9).

This restart behaviour follows the current code: [early protection](../../loader/src/track_session.h) enables a new
[session-only save gate](../../loader/src/track_save.h) before pack validation, while the guarded
`RestoreSavingOnReturn` path releases that gate after a verified return. A restart starts a new gate; it does not
persist the previous return. Changing this would require a separately verified startup-safe release condition and
in-game save testing, not just clearing the gate on launch.

## Remaining Stage 1 work

1. The source conversion requires separately supplied pause-map artwork. The historical maps are external to the
   game, so future tracks also need their own artwork and appropriate usage rights.
2. The user reports positive entry, return, guarded save/restart and bypass-mode car-change/restart tests, including
   an entry/return/restart run with released platform 2.9.2. The logs corroborate entry, return and restarts, but do
   not identify a blocked or completed save, its contents or its loaded revision or the underlying sanitised pose.
   The user accepted deferring guarded mode's startup-gate limitation. Career safety remains unaudited.
   The refused hooks are recorded for future work and do not block the positive entry-and-return result.
3. Format 1 still needs review and agreement by both authors before it can be frozen.
4. The first merged release still needs the agreed version, complete `scripts/dist-readme.txt`, changelog and
   release process. Do not tag or publish before the PR is reviewed and merged.
