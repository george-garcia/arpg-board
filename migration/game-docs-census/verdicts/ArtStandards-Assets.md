# Verdicts: Docs/ArtStandards.md and Docs/Assets.md

Read-only review of the game repo at `game-main` (commit 0606671e7, 10 Dec 2026). Each page was read in full. Evidence
comes from code, data, tests and the client readings under `Docs/Reference/PoE2/` (build 0.5.5.10), plus DECISIONS.md,
`_replaced_decisions.json`, the board's rules in force, and the game repo's `Docs/Prose.md`. Paths are relative to
the game repo unless they say otherwise.

---

## Page 1: `Docs/ArtStandards.md`

- **Lines:** 226. **Last changed:** 5 Dec 2026, in 24 commits.
- **Usage:** 15 board sessions since 7 Dec touched it, and 32 files point at it. It cites 38 decision numbers.
- **Purpose:** George's binding rules for making maps, environment art and lighting: tile grid, walk widths, fight
  spaces, blockers, zone size, environment art (EA1-EA29) and lighting (LT1-LT18). Level design, environment art and
  lighting sessions read it.

### Checked statements

| # | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|
| 1 | "Every zone is laid on PoE2's 2.5 m tile grid" | fact + ruling (D-799) | VERIFIED | `Docs/Reference/PoE2/zone-generation-design.md`:56 (a tile is 250 units = 2.5 m); `Assets/Game/Core/World/Ground/DoodadChunks.cs`:22 `TileSquareMetres = 2.5f`. A 7.5 m tile constant is left over in `Assets/Game/Editor/SurfaceFx/SurfaceFxMeshes.cs`:30 `TileSize = 7.5f` |
| 2 | Outdoor edges are 3 x 3-tile pieces (7.5 m) | fact | VERIFIED | zone-generation-design.md:32 |
| 3 | `RoomOverlap` defaults to 1 (D-788) | fact | VERIFIED | `Assets/Game/Core/World/Terrain/Formats/Lists/MasterFile.cs`:22 `RoomOverlap { get; set; } = 1` |
| 4 | `RoomUnitSize` 7, so rooms step 15 m | fact | UNCHECKED | (7-1) x 2.5 = 15 m is right. But the 7 comes only from rulebook H15's reading of the old 0.5.5.8 extract, which rule r-rkqr says is not a source. `zone-generation.md` has no `RoomUnitSize` value. `MasterFile.RoomUnitSize` has no default |
| 5 | The corridor mode's 7.5 m cell is removed | fact | VERIFIED | zone-generation-design.md:31, :332 ("Retires: the corridor mode whole"). The code remnant from row 1 still exists |
| 6 | Walk core "never under 5 m for longer than 7.5 m" | rule | VERIFIED | `Assets/Game/Core/World/Terrain/Validation/ValidationTargets.cs`:32 `MinCoreM = 5.0` |
| 7 | Main route core "6 m typical (5-8 m)"; branches 4-6 m; chokepoints at most 4 m wide | rule | UNCHECKED | ValidationTargets holds no 6 m, 8 m, 4 m or branch-width target |
| 8 | Chokepoints 3 m wide or more, for at most 7.5 m | rule | VERIFIED | ValidationTargets.cs:38 `ChokepointMinM = 3.0`, :35 `ChokepointMaxM = 7.5` |
| 9 | "Any space that holds a pack is at least 12 m" | rule | VERIFIED | ValidationTargets.cs:41 `FightMinM = 12.0` |
| 10 | Fight spaces 15 m / 22.5 m; boss arenas 20-30 m; "PoE2 fights 20-30 m arenas with its normal camera" | rule + PoE2 claim | UNCHECKED | No target in code. No client reading of arena sizes is cited, and I found none |
| 11 | Tall blockers stop projectiles only where PoE2's do | ruling D-699 (replaces D-073) | VERIFIED (ruling) | DECISIONS.md D-699 matches; _replaced_decisions D-073 -> D-699 |
| 12 | Low blockers "as PoE paints them"; Riverbank log piles 4-8 m across | PoE2 claim | UNCHECKED | No client reading found. The only "log piles" hit is `.claude/skills/arpg-level-design/references/boss-arenas.md`:49 |
| 13 | Terrain routes "**128 m** (Clearfell)" as the band's smallest | fact | **WRONG** | `.claude/skills/arpg-level-design/references/poe2_zone_sizes.json` (rewritten 4 Dec, 95758c000) bands.terrain.route_m.min = **92.4 m, The Grelwood (G1_4)**. Clearfell's own range is 125.5-240.6 m. 127.8 survives only in the 22 Nov page `P_poe2_zone_size.md`:101 and the fixture in `Assets/Tests/Core.Tests/Terrain/Validation/ZoneSizeTests.cs` |
| 14 | Terrain routes up to 329 m (Vastiri Outskirts) | fact | VERIFIED | poe2_zone_sizes.json: 329.0 m, G2_1 |
| 15 | Terrain footprint 120 x 120 m (the Blackwood) | fact | VERIFIED | json P1_3: 120 x 120 |
| 16 | Terrain footprint up to 307.5 x 390 m (the Khari Crossing) | fact | VERIFIED | json P2_1: 307.5 x 390 |
| 17 | Dungeon routes from 75 m (Cemetery of the Eternals) | fact | VERIFIED | json G1_7: 75.0 |
| 18 | Dungeon routes up to 538 m (Mawdun Quarry) | fact | VERIFIED | json G2_10_1: 538.2 |
| 19 | Smallest dungeon footprint 102.5 x 122.5 m (Mud Burrow) | fact | VERIFIED | json G1_3: 102.5 x 122.5; P_poe2_zone_size.md:3 supersede note |
| 20 | Largest dungeon footprint 302.5 x 602.5 m (Kriar Village) | fact | VERIFIED | json P3_2 |
| 21 | "Act 1's areas run 75-369 m" | fact | VERIFIED | json, the 16 act-1 areas: 75.0-368.6 (Manor Ramparts). The page it cites (`P_poe2_zone_size.md`:162) gives other ranges (terrain 128-292 m, crypts 75-259 m) |
| 22 | "The generator's seed test checks both numbers on every seed" | behaviour | VERIFIED | `Assets/Game/Core/World/Terrain/Validation/LayoutValidation.cs`:84 sets a ZoneSize target on every run; the footprint and route checks are in ZoneSizeTests |
| 23 | Run-time check: story run 3-5.5 min, full clear 6-9 min, branches +20-40% | ruling D-075 | UNCHECKED; cites a replaced decision | D-075 was replaced by D-789. D-789 keeps the times only as a check, which matches the page. No play measurement exists to check them against |
| 24 | EA3: floor p50 at least 10% above the edge p50 | rule (numeric) | UNCHECKED | No measuring tool or test found |
| 25 | EA6: ground types laid per corner, at most four materials a cell | PoE2 fact | VERIFIED | `Docs/Reference/PoE2/rendering/14-ground-and-grass.md`:41, :47 (four corner materials per cell) |
| 26 | EA8: runs of 2.5/5/7.5/15 m; 1.25 m only as the half-cell offset and the height step | rule/fact | VERIFIED | `.claude/skills/arpg-environment-art/references/kit.md`:14-15 (storey 1.25 m at `StoreyHeight` 16) |
| 27 | EA13: form numbers (2 degrees, 15%/70%, bevels 2-3 cm, 8 px, 30 degrees) | rule | UNCHECKED | Targets for art review; no tool or data checks them |
| 28 | EA14: budgets, props <0.5 m 150-400, 0.5-1.5 m 400-2,000, 1.5-3 m 1,500-5,000; wall cell 2,500-5,000; 128/256 px/m; 256 px/m props | rule (numbers) | VERIFIED (5 of 5 against the cited table) | `.claude/skills/arpg-environment-art/references/metrics.md` §5 matches. The props' 256 px/m falls inside its 250-300 range. They are proposals, not measured budgets |
| 29 | EA15: "no PoE2 option drops a LOD or thins dressing" (D-798) | PoE2 claim | UNCHECKED | `06-quality-settings.md` has no LOD or density option (grep), but no reading states the negative |
| 30 | EA22: play camera 48.71 degrees (D-596) | fact; cites a replaced decision | VERIFIED value | `Assets/Game/Presentation/Rendering/GameCameraPose.cs`:25 `Pitch = 48.717f`. D-596 was replaced by D-643, which restates the angle, so the citation should be D-643 |
| 31 | EA22: "PoE2 has no foliage reveal: D-784" | PoE2 claim | UNCHECKED | D-784's text is about silhouettes, the roof fade and mist, not foliage. Not found in `16-fades-and-outlines.md` |
| 32 | EA27: light-carrying props carry a `LightSocket_<kind>` empty | format | VERIFIED | `Assets/Scenes/Light/Editor/LightTestScenes.cs`:482-484 |
| 33 | LT1: the Low bundle is PoE2's Steam Deck block, `screenspace_effects` 1; GI is the one addition | fact (D-798 1a/1b/1e) | VERIFIED | `06-quality-settings.md`:36 (Steam Deck block: `screenspace_effects` 1, `shadow_type` Low), :58 (GI on = `screenspace_effects == 2`); `Assets/Game/Core/Settings/DisplayOptions.cs`:45 default 2 |
| 34 | LT6: PoE2 lights have no layer key | PoE2 fact | VERIFIED | `rendering/tables/lights-keys.csv`: 0 matches for "layer" |
| 35 | LT10: gather of 256 tiled and 31 dynamic lights, no cap or priority; a pick of four shadow maps | PoE2 fact | VERIFIED | `08-lights.md`:156-159 (256); `09-shadows.md`:102 (31 dynamic), :104, :113 (four, no budget) |
| 36 | LT10: "Engineering §10": effect lights cast no shadows | cross-ref | VERIFIED | `Docs/Engineering.md` §10 "effect lights cast no shadows" |
| 37 | LT13: no auto exposure | PoE2 fact | VERIFIED | `12-post.md`:276 |
| 38 | Player light radius: "800 units x max(0.5, 1 + stat / 100)" | formula | VERIFIED, but incomplete | `08-lights.md`:77 and `Assets/Game/Core/World/Lighting/PlayerLightMath.cs`:67-71 compute `800 x max(0.5, (1 + L/100) x t)`. The page leaves out the ramp `t` (blindness, light-up) |
| 39 | Player light base value 800; shadow is the screen-space march on channel 0 (D-798 1d) | fact | VERIFIED | PlayerLightMath.cs:14 `BaseRadius = 800f`; `08-lights.md`:56 (channel 0 for the player's light); D-798 "1d" |
| 40 | LT18: torches about the player's light; candle mass about twice; single candle about a quarter; reaches as PoE2's lamps | rulings D-716, D-731, D-738, D-728 | UNCHECKED in game data | The decision texts match the page. No game data or code holds these shares (grep for candle shares found nothing) |
| 41 | Tonemapper None (D-689) | ruling | UNCHECKED | Not found in `Assets/Game/Presentation/Rendering` by grep. Not followed further |
| 42 | Every cited path exists: `.claude/skills/arpg-*/references/*`, `Docs/Studio/research/level-design/`, `P_poe2_zone_size.md`, `Docs/Reference/PoE2/rendering/*.md` and `tables/lights-keys.csv`, technical art's `quality-tiers.md` and `fog.md` | files | VERIFIED (31 of 31) | All found. Many are old-studio skill files (see problems) |

**Counts: VERIFIED 30, WRONG 1, UNCHECKED 11.**

### Problems found

1. **Wrong number.** The terrain band's smallest route is 92.4 m (the Grelwood), not 128 m (Clearfell). The page
   was not updated when level design's table was rewritten on 4 Dec. ZoneSizeTests' fixture still carries 127.8,
   though a fixture may legitimately differ.
2. **Cites replaced decisions:**
   - D-596: replaced by D-643. The value still stands.
   - D-075: replaced by D-789. The page's meaning matches D-789 but cites "`m9rw` item 1, task `s2pf`" instead of D-789.
   - D-703: replaced by D-799. Both are cited.
   - D-280: correctly said to be superseded.
   - D-070 and D-073: correctly said to be removed.
3. **Wrong home under the repo's own prose rules.** `Docs/Prose.md` 1.3 and 2.3 say George's rules are rule
   records on the board, read as `Docs/Rules/<area>.md`, and never appear in a hand-written page. This page is
   entirely hand-written rules. None of §1-§3 exists as a rule record: the rules in force have no Art, Maps or
   Lighting area.
4. **IDs and history in a hand-written page.** `Docs/Prose.md` 2.7 forbids decision numbers and task ids in
   hand-written pages. The page has 38 D-numbers and many task ids (`c8tr`, `m9rw`, `s2pf`, `mj7s`, `cp33`,
   `x4s6`), plus approval dates and "replaces ..." history.
5. **Old-studio process:**
   - The gates G1, G2 and G3 (EA1, EA28, LT17).
   - "A fresh judge scores 8 or more" (EA28, LT17).
   - Role ownership: "technical art", "the lighting artist", "environment art never writes shaders" (EA26, LT16).
   - Look-development steps (EA24).
   - "Approved as a whole from the skill's research", with the evidence kept in the retired studio's skills and
     the producer's sessions.
6. **Pending to-dos:**
   - "Numbers are proposals until the first zone is profiled on the min spec" (§2).
   - "Uncalibrated until George picks a value plan" (§3).
   - Quest mechanics "until the quest design is settled".
   - EA21's human bodies "only once those models exist". This conflicts with rule r-cuga: work never waits for
     art to exist.
7. **Numbers copied out of their homes** (`Docs/Prose.md` 2.2):
   - The zone-size band belongs to `poe2_zone_sizes.json` and the client reading.
   - Walk and fight widths belong to `ValidationTargets.cs`.
   - EA14's budgets belong to `metrics.md` §5.
   - The player-light formula belongs to `08-lights.md` §8.3 and `PlayerLightMath.cs`.

   Each copy can drift, and row 13 already has.
8. **Formula left incomplete.** The player-light formula omits the ramp `t` (row 38).
9. **Code still on the retired 7.5 m tile.** `SurfaceFxMeshes.TileSize = 7.5f` contradicts §1's 2.5 m grid. This
   is a code finding, not a page fix.

### Verdict: SPLIT, then retire the page

- **George's rulings become board rule records.** One rule per record, each naming how it is enforced:
  - §1 walk widths, chokepoints and pack spaces: enforced by `ValidationTargets` and LayoutValidation, already
    in code.
  - Blockers' three classes, no climbing, zone size copies a named PoE2 area, the run-time check, and quests as
    placeholders.
  - Each EA and LT rule George still wants.

  Leave out the dates, D-numbers and task ids. Send the rules that depend on the retired studio's skills (EA1,
  EA24, EA26, EA28, LT16, LT17) back to George, either to re-rule or drop.
- **Facts stay in their existing homes and are not restated:**
  - The size band: `poe2_zone_sizes.json`, which fixes the 128 m error.
  - The tile grid and `RoomOverlap`: `zone-generation.md`.
  - Light counts, the player-light formula and the Low bundle: `rendering/06`, `08`, `09`.
  - Budgets: `metrics.md` §5.
- **Drop the history and process:** the review dates, "approved as a whole", "the earlier art rules were reviewed",
  the gates and judge scores, and the role split.
- **Once the records exist,** repoint the 32 files that name this page at `Docs/Rules/<area>.md`. Git keeps the
  page.

Most of the page's facts check out (30 verified). The verdict rests on the page's kind, not its accuracy: it is a
hand-written rulebook that the repo's own `Prose.md` says may not exist, and it has already drifted from its data
(row 13).

---

## Page 2: `Docs/Assets.md`

- **Lines:** 720. **Last changed:** 29 Nov 2026, in 26 commits.
- **Usage:** 5 board sessions since 7 Dec touched it, and 49 files point at it. It cites 21 decision numbers.
- **Purpose:** three things in one page:
  - The rules for using free online and generated assets (§1, §1a).
  - How an asset comes into the project (§2, §2a).
  - The licence and credit ledger of every third-party asset (§5). `ThirdPartyAssetTests` reads it, and
    `credits.py` writes its rows.

  It also keeps story v1's picks (§4) and a gap list (§6). Readers are asset intake, the credits and notices work
  (`y4ys`), and the test.

### Checked statements

| # | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|
| 1 | §5: every asset under `Assets/ThirdParty` has a row, with a LICENSE.txt | format/data | VERIFIED (34 of 34) | The 34 rows not marked retired, which carry a `Source/Name` key, all exist with `LICENSE.txt`. No folder under `Assets/ThirdParty` lacks a row |
| 2 | `ThirdPartyAssetTests` (Content.Tests) fails when an asset has no licence file or no §5 row | test | VERIFIED | `Assets/Tests/Content.Tests/ThirdPartyAssetTests.cs`:29-34 (LICENSE.txt, source, licence, asset.json), :41-48 (§5 row) |
| 3 | 284 rows "moved to `Retired/story-v1/Assets/ThirdParty/` ... kept for the licence record" | fact | **WRONG** | No `Retired/` exists. It was deleted in e3c5edbfd "Rework/remove old studio (#1228)", 6 Dec 2026. None of the 284 retired keys exists anywhere in the tree |
| 4 | §4: "the old maps, which moved to `Retired/story-v1/`"; pointer to `Docs/Studio/production/retire-story-v1.md` | fact/file | **WRONG** | Both were removed in e3c5edbfd. `Docs/Studio/production/` does not exist |
| 5 | §5 table rows | format | **WRONG** | Lines 528-655 (128 rows) begin with "- " instead of "\|", so they render as bullets outside the table. The test still matches them by their backticked key |
| 6 | §2 step 5: `SceneBuilder.Kits`, `SceneBuilder.PreviewKitPieces`, prefabs `Piece_*`, `M_Asset_*` | class/file | **WRONG** | No `Kits` list or `PreviewKitPieces` in code. `PreviewKitPieces` last appears in e3c5edbfd. Only the `fit`/`tip` and box-collider part survives (row 17) |
| 7 | §2 step 7: menu "ARPG > Assets > Kit Preview" | tool | **WRONG** | No "Kit Preview" in any .cs file |
| 8 | §6: "Built so far in the scene builder (`SceneBuilder.RegionOne`): the floodgate ..." | class/behaviour | **WRONG** | `RegionOne` is gone, retired with story v1 in b8abbcf18 (t4ve). The pieces listed do not exist |
| 9 | §2a: a workbench row is "`workbench.py ledger --export`'s" | tool | **WRONG** | There is no `workbench.py` in the repo. `Tools/studio/workbench_render.py` was removed in e3c5edbfd |
| 10 | "Monster bodies: the pre-studio Act I monsters (story v1; history, D-663)" | label/citation | **WRONG** | The 23 bodies are live in `Assets/ThirdParty/{Mixamo,Sketchfab}` and built by `SceneBuilder.ActOneBodies` (`Assets/Game/Editor/Build/SceneBuilder.Build.cs`:146). D-663 is about retiring Story.md and Act1.md, not these assets |
| 11 | Live texture rows' "Used in: Marsh kit / Causeway, Quay, Levee kit ..." | data | **WRONG** (4 of 5 sampled) | The kits are retired. BrownMud02, Ground054 and LeafyGrass are now read by `Assets/Game/Editor/Ground/GroundExampleScene.cs`, and CastleWallSlates by `Editor/Kit/KitExampleScene.cs`. MarbleCliff05 has no user found |
| 12 | Tools: fetch.py, sketchfab_files.py, mixamo_files.py, unitypackage.py, prepare.py, credits.py, megascans.py | files | VERIFIED (7 of 7) | `Tools/assets/` |
| 13 | sketchfab_files.py refuses anything not CC BY or CC0 | behaviour | VERIFIED | `Tools/assets/sketchfab_files.py`:42 |
| 14 | Mixamo clips are copied to `Art/Animations/<Set>/<Set>@<Clip>.fbx` | format | VERIFIED | `Assets/Game/Art/Animations/Raider/Raider@Attack.fbx`; mixamo_files.py:36 |
| 15 | prepare.py: decimates; textures 2K/1K/512; masks at half size; writes LICENSE.txt and asset.json; creature to about 2 m; Mixamo eye bones dropped | behaviour | VERIFIED | `Tools/assets/prepare.py`:2, 9-11, 47-50, 60 (2048), 109 (1024), 285 (`fit = 2.0`), 330 |
| 16 | ThirdPartyImport: mipmaps, normal and data maps by name, no animation, cameras, lights or colliders, Unity mesh LODs; characters get a humanoid avatar or generic clips | behaviour | VERIFIED | `Assets/Game/Editor/Import/ThirdPartyImport.cs`:27-31, 84-122 |
| 17 | Kit pieces: `fit` by longest side, `tip`, a simple box collider | behaviour | VERIFIED | `Assets/Game/Editor/Assets/SceneBuilder.ThirdParty.cs`:157-201 |
| 18 | The cache and previews are git-ignored; meshes and textures go through Git LFS | config | VERIFIED | `.gitignore`:90-91; `.gitattributes` (png, fbx, blend, glb, ogg, ttf; `Redist~/*.dll`) |
| 19 | `assets.json` entries say `"retired": "story-v1"`, and fetch.py and prepare.py pass over them | data/behaviour | VERIFIED | 284 of 318 entries are retired; fetch.py:74, prepare.py:550. Their comment "in Retired/<version>/" is stale |
| 20 | Docs/Engineering.md §5 is the performance section | cross-ref | VERIFIED | `Docs/Engineering.md` "## 5. Performance" |
| 21 | Crypt textures by `Tools/textures/polyhaven.py` and `make_crypt.py` into `Art/Textures/Crypt/`; Ground Flagstone, Mud and Rubble exist; `Tools/materials/fetch_cc0.py` is gone | files | VERIFIED | All present as stated; fetch_cc0.py absent |
| 22 | NIS SDK v1.0.3: `NIS_Scaler.h` and `licence.txt` in `Art/Shaders/Post/NIS/`; ported to `Core/Rendering/NisConfig.cs`; MIT | files/licence | VERIFIED | Files present; licence.txt is MIT; NIS README.md:4 gives tag v1.0.3 |
| 23 | FSR 3.1.0 in embedded `Packages/fidelityfx.fsr`, `LICENSE.md`, FSR 2 files left out, changes marked `ARPG patch (vv94)` | files | VERIFIED | Package present; 0 FSR2 shader files; 12 files carry the marker (the Lanczos change in Fsr3UpscalerPass.cs:81 plus 11 one-permutation wrappers) |
| 24 | `com.unity.modules.nvidia` 1.0.0; Unity 6000.6.5f1 | config | VERIFIED | `Packages/manifest.json`:31; `ProjectSettings/ProjectVersion.txt` |
| 25 | `libxess.dll` 2.0.1: 77,771,112 bytes, SHA-256 `23b3eb...5fd3`, in `Redist~` through LFS, with `XeSS-LICENSE.txt` and `XeSS-third-party-programs.txt` | file | VERIFIED | Size from ls; the hash matches `git lfs ls-files -l`; both text files present |
| 26 | `ArpgVendor.dll` in `Upscalers/Plugins/x86_64/`; source, build script and `NVAPI-License.txt` in `Native~` | files | VERIFIED | All present (ArpgVendor.cpp, build.py, README.md, NVAPI-License.txt) |
| 27 | Notices in `Assets/Game/UI/ThirdPartyNotices.txt` (NVAPI, NIS, XeSS, AMD, Nico de Poel, Marcellus) | file | VERIFIED | Lines 3, 28, 53, 591, 613, 635 |
| 28 | Splash first in the build list; Reflex named "NVIDIA Reflex Low Latency", Off / On / On + Boost, with NVIDIA's description; classes `VendorCredits`, `DlssUpscale`, `XessUpscale`, `ReflexLoop`, `VendorRedistBuild` | behaviour/class | VERIFIED | `ProjectSettings/EditorBuildSettings.asset`:9; `Assets/Game/Presentation/UI/VendorCredits.cs`:21-30 (held by ThirdPartyNoticesTests.cs:70-71); all classes found |
| 29 | Marcellus SC font and its OFL file; used by `GroundLoot` and `InventoryPanel` | files/use | VERIFIED | `Assets/Game/UI/Fonts/`; SceneBuilder.Build.cs:503-504 |
| 30 | 12 Waterlogged Culverts surface rows (`T_wc_*` sets incl. `brick_floor_b`, `wall_top`, `T_wc_grit_GroundHeight.png`; `make_surfaces.py`, `make_ground_variants.py`) | files | VERIFIED (12 of 12) | `Assets/Game/Art/Zones/WaterloggedCulverts/Surfaces/` (15 sets); `Docs/Act 1 scenes/waterlogged culverts/20_env_test/kit/` |
| 31 | Kenney footsteps `footstep_metal_junk_*`, `footstep_wooden_plank_*`, `step_*`; `Tools/audio/make_sounds.py` | files | VERIFIED | `Assets/Game/Audio/`; `Tools/audio/` |
| 32 | Method-test rows: `rubble_scans.blend`, `{wheel,roots}_{hy,meshy}.blend`; `wc_valve_wheel.fbx` ships; `conform_r2`, `conform_r3` | files | VERIFIED | All present |
| 33 | Mixamo sets Raider, Brute, Shield, Rifle, GreatSword, Zombie, Heroine | files | VERIFIED | `Assets/Game/Art/Animations/` |
| 34 | Megascans kept outside the repo (`C:\Megascans`) | behaviour | VERIFIED | `Tools/assets/megascans.py`:8 |
| 35 | `credits.py` prints the §5 rows | behaviour | VERIFIED | `Tools/assets/credits.py`:1, 24 |
| 36 | Every source URL, author and licence in §4 (about 95 picks) and §5 (319 keyed rows plus 30 others) | data | UNCHECKED | Each needs the asset's own web page; this review had no web access. For the 34 live assets the LICENSE.txt files agree with the rows by the test's checks only (a source URL and a licence present) |
| 37 | Licence terms: Asset Store EULA (two seats, no AI training), Mixamo, Fab Standard License, Meshy free = CC BY 4.0, Hunyuan territory exclusion | external fact | UNCHECKED | Needs the licence pages; no web |
| 38 | DLSS obligations: marks, attribution, NVIDIA notice before release, artwork approval two weeks before use | external fact + to-do | UNCHECKED | Needs the licence text, which rule r-4r6x bars a session from reading as a licence file. Also pending: George's `u48x` and `m2qs` |
| 39 | PoE2 0.5.5.10 ships the same AMD SDK v1.1.0 shaders, DLSS 310.7.0 and libxess 2.0.2.53 (`rendering_differences.md` 3-D42..44) | PoE2 claim | UNCHECKED | The cited file exists at `Docs/Studio/tech/rendering_differences.md`; its readings were not re-read against the client |
| 40 | Per-area budget: props up to ~5k triangles, set pieces ~50k, a few hundred thousand on screen | rule (numbers) | UNCHECKED | Says "starting point, to be measured"; nothing measured. It also conflicts with ArtStandards EA14 and `metrics.md` §5 (props up to 5,000; hero up to 20,000) |
| 41 | The crypt floor photoscans: "CC0 by its name ... source pages unknown" | data/to-do | UNCHECKED | Open since before Oct 2026 ("George to confirm") |
| 42 | Download steps through George's browser (Brave and Chrome settings, signed-in Sketchfab and Mixamo) | process | UNCHECKED | Machine setup that cannot be checked from the repo |

**Counts: VERIFIED 26, WRONG 9, UNCHECKED 7.**

(Rows that bundle several items count once. Item-level coverage: 34 of 34 live §5 keys, 12 of 12 culvert surface
rows, 7 of 7 tools, 5 of 5 sampled live-texture users, and all 128 malformed rows located.)

### Problems found

1. **284 of 319 keyed ledger rows are records of files no longer in the repo.** `Retired/story-v1` was deleted on
   6 Dec, so the page's own reason to keep them, "kept for the licence record", now points at nothing. Git history
   holds both the rows and the files. `assets.json` still lists all 284, and fetch.py and prepare.py still
   comment "in Retired/<version>/".
2. **Dead tooling described as current:**
   - `SceneBuilder.Kits`, `PreviewKitPieces` and the Kit Preview menu (§2 steps 5, 7).
   - `SceneBuilder.RegionOne` and its built pieces (§6).
   - `workbench.py` (§2a).

   A session following §2 would look for tools that are gone.
3. **Broken table:** 128 rows (lines 528-655) start with "- ".
4. **Stale "Used in" values:** the live textures are now used by the ground and kit example scenes, not the retired
   kits. The monster bodies are labelled history but ship.
5. **Rulings in a hand-written page** (`Docs/Prose.md` 1.3, 2.3, 2.7). §1 and §1a hold George's asset rulings
   with D-numbers (D-650, D-651, D-652, D-669). The board already holds most of them as rule records: r-nsdq, r-qjyg,
   r-rk4p, r-ca8z, r-9sxn, r-8yk2, r-2gvx. **The page and the records disagree.** r-nsdq allows only "CC0, CC-BY
   with credit, the Unity Asset Store's free assets". The page also allows Mixamo and Fab Standard License assets,
   every Megascans asset (D-651), and Hunyuan3D despite its territory clause (D-652). None of these has a rule
   record, so George must say which stands.
6. **Cites decisions listed as replaced:** D-650 (amended by D-652) and D-652 (amended by D-669). The page cites the
   later ones beside them, so the meaning is right, but the ids are forbidden there anyway (Prose.md 2.7).
7. **History and old-studio process:**
   - §4's story-v1 kit picks (about 95 rows of shopping list for retired zones, including D-147, D-161, D-065 and
     "the studio picks its own kits").
   - §6's gap list for retired zones.
   - "Method test `u9pp`", "environment art's review (`review.md` A10)", "`kit.md` K18", task ids.
8. **Pending to-dos:**
   - The crypt photoscans' sources (§3).
   - NVIDIA artwork and the pre-release notice (`u48x`, `m2qs`).
   - The budget "to be measured".
9. **Budget conflict:** §2's per-area budget numbers conflict with ArtStandards EA14 and `metrics.md` §5.

### Verdict: SPLIT

- **Keep §5 as the licence and credit ledger.** The game needs it: `ThirdPartyAssetTests` reads it, credits come
  from it, and the third-party notices for the shipped NIS, FSR, DLSS, NVAPI, XeSS and Marcellus code are recorded
  there accurately (rows 22-29 all verified). Rewrite it to:
  - Drop the 284 retired rows. Git keeps them, and the files are gone.
  - Fix the 128 "- " rows.
  - Correct "Used in" for the live textures and the monster bodies.
  - Remove task ids and D-numbers.

  Better still, generate it from `assets.json` and LICENSE.txt with `credits.py` so it cannot drift.
- **Keep §2 and §2a as the intake runbook** (how-to, `Docs/Prose.md` 1.1 and 1.6), with corrections:
  - Remove steps 5 and 7's dead tools (`SceneBuilder.Kits`, `PreviewKitPieces`, Kit Preview), `workbench.py`,
    and the `Retired/` lines.
  - Point at the tools that exist (`SceneBuilder.ThirdParty`'s `fit`/`tip`, the example scenes).
  - Drop the budget numbers in favour of `metrics.md` §5 and technical art's sheet.
- **Move §1 and §1a's rulings to board rule records** (the Assets area). Reconcile them with r-nsdq:
  - Mixamo
  - Fab Standard License
  - Megascans
  - Hunyuan3D's territory
  - AI-generated meshes refused before 15 Nov

  Ask George for the rows the records do not hold. Remove them from the page.
- **Retire §3's to-do, §4 and §6.** They are story-v1 history and open to-dos. The crypt photoscan question and
  NVIDIA's `u48x`/`m2qs` belong on the board as tasks or questions. Git keeps the text.
