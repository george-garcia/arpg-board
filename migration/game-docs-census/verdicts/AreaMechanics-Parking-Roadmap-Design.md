# Verdicts: AreaMechanics.md, PARKING_LOT.md, ROADMAP.md, Design.md

Checked read-only against `game-main` at 0606671e7 (10 Dec 2026). Evidence: the code under `Assets/`, `Tools/ci/`, the
client readings under `Docs/Reference/PoE2/` (build 0.5.5.10), DECISIONS.md, `_replaced_decisions.json`, the rules in
force, and `Docs/Prose.md`. Status: **V** = VERIFIED, **W** = WRONG, **U** = UNCHECKED, **—** = not a fact claim (ruling,
process, history or intent; its kind says which). Paths without a root are under `Assets/Game/` unless they start
`Assets/`, `Docs/` or `Tools/`.

---

## 1. Docs/AreaMechanics.md

| | |
|---|---|
| Lines | 230 (21,527 bytes), 7 commits, last 30 Nov 2026 |
| Usage | 4 board sessions since 7 Dec; **37 files point at it** (mostly code comments in `Core/Mechanics/*`, `Data/Definitions/Mechanic*`, `ContentCatalog.cs`, tests, `Docs/Engineering.md` §4/§8, the zone-generation design) |
| Purpose | The design that area and league mechanics (shrines, strongboxes, our league mechanics) plug into: a registry, a roll, a socket, a site system and a record. Read by engineering sessions that touch `Core/Mechanics` or the zone generator's feature rows |

### Checked statements

| # | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|
| 1 | Header: owner engineering, task `ren9`, Engineering.md section "proposed to George (`xn5b`), not made" | process / fact | V | `Docs/Engineering.md` has §1–§10, none on mechanics (mentions only in §4 line 106 and §8 lines 316, 325) |
| 2 | Research R at `Docs/Studio/research/engineering/league-mechanics/A_poe2_area_mechanics.md` | file | V | exists; its §2.1–§4 headings match the citations |
| 3 | George's D-768 quote; shrines later, strongboxes perhaps, essences and rogue exiles never | ruling D-768 | V | DECISIONS.md:786; not in the replaced list |
| 4 | Seam 1: one content kind `MechanicDefinition` for every mechanic | class | V | `Data/Definitions/MechanicDefinition.cs:15` |
| 5 | Seam 2: the roll decides **before the layout** which mechanics a copy gets | behaviour | W | `MechanicRoll.Roll` exists but nothing in `Assets/Game` calls it (only `MechanicDefinition.cs:39` names `MechanicRoll`, for `MaxCap`); no area copy rolls anything today |
| 6 | Seam 3: a feature is a one-cell fill room stamped into a tagged fill slot | behaviour | W | that was the old ldgen-port generator, moved out in af7d582a7 (3 Dec, "Move the old zone generator out (f55g, D5b)"); today a feature is a PoE2 `ExtraTerrainFeatures` row naming an `.arm` room (`Core/Mechanics/MechanicFeatureRows.cs:27-31`), socket tag not carried (D-809) |
| 7 | Seam 4: gameplay system `AreaMechanics` hands each site to its controller | class | W | no type `AreaMechanics`, `IAreaMechanic`, `MechanicSite` anywhere in `Assets/`; no `Gameplay/Mechanics/` folder |
| 8 | Seam 5: a site's state is a record in the area's copy, saved by the one save path | behaviour | W | `Core/World/AreaInstance.cs` has no `Sites` and no `MechanicSiteState`; `CharacterSave` (v22) holds none |
| 9 | §2: `MechanicDefinition`, id `mechanic.<name>`, baked to `MechanicData` | class | V | `MechanicDefinition.cs:52-66` `Bake()`; `Core/Mechanics/MechanicData.cs` |
| 10 | §2: `MechanicOdds` = base chance, increased %, additional chance, forced count, count override, disabled, cap | class | V | `Core/Mechanics/MechanicOdds.cs` fields `BaseChance`, `Increased`, `AdditionalChance`, `ForcedCount`, `CountOverride`, `Disabled`, `Cap` |
| 11 | §2: `AreaDefinition.MechanicChances` → `MechanicChancesDefinition` (id `chances.<name>`), shareable | class | V | `AreaDefinition.cs:92`; `GameDataAsset.cs:72` gives prefix `chances`; `MechanicChancesDefinition.cs:8-11` |
| 12 | §2: `AreaModifiers`: nothing fills it yet | fact | V | `Core/Mechanics/AreaModifiers.cs`; no `new AreaModifiers` in `Assets/Game` |
| 13 | §2: `MechanicDefinition.Variants`, weighted | class | V | `MechanicDefinition.cs:20-29`, `:37` |
| 14 | §2: PoE2's `extraterrainfeatures` row ↔ our `LayoutFillRoom` with a feature tag in each zone's tileset | class | W | `LayoutFillRoom` exists nowhere in `Assets/`; the tileset format retired with the old generator (af7d582a7) |
| 15 | §2: PoE2's feature room is a 3 × 3-tile patch on a `missiontile` slot of a `mission` room | PoE2 fact | V | `Docs/Reference/PoE2/zone-generation/09-graph-steps-and-features.md` §8.4 lines 603-661 (0.5.5.10) |
| 16 | §2: ours a fill room of one 7.5 m cell with a `site` point; socket = fill slot with a socket tag; `forcedblank` = untagged slot `f` | format | W | the room/fill format and its reader went in af7d582a7 (`ldgen.py`, `World/Layout/*` deleted) |
| 17 | §2: `chests.cht` scatter ↔ mechanic on open fill slots | PoE2 fact | U | `chests.cht` not looked up in the client readings |
| 18 | §2: object components ↔ `MechanicSite` + shared interaction `AreaTravel` | class | W | `AreaTravel` exists (`Gameplay/World/AreaTravel.cs:15`), `MechanicSite` does not |
| 19 | §2: packs are `MonsterPackDefinition` (SPEC-052) spawned by `EnemySpawner.SpawnPack` | class | V | `Data/Definitions/MonsterPackDefinition.cs:14`; `Gameplay/AI/EnemySpawner.cs:204`; `Docs/Specs/encounters/SPEC-052-monster-packs.md` |
| 20 | §2 / §4 step 5: rewards through `LootSystem` on a reward stream, **0x1016** of the session's seed | number / API | W | no `0x1016` anywhere in `Assets/`; loot's streams are `0x100D`, `0x100E`, `0x1010`, `0x1011` (`Core/Items/KillScatter.cs:15-18`); `LootSystem.cs` has no reward-table entry; Engineering.md:106 lists the session's streams and has no reward stream |
| 21 | §2 / §4 step 7: `MechanicSiteState` held in `AreaInstance.Sites` | class | W | class exists (`Core/Mechanics/MechanicSiteState.cs`); `AreaInstance` has no `Sites` |
| 22 | §2 / §4 step 6: Presentation subscribes to `AreaMechanics`' events; `SiteChanged(site)` | API | W | no such type or event |
| 23 | §3: `Game.Core/Mechanics/` holds `MechanicData`, `MechanicOdds`, `AreaModifiers`, `MechanicRoll`, `FeatureRequest`, `MechanicSiteState` | files | V | `Assets/Game/Core/Mechanics/` lists all six (plus `MechanicChance(s)`, `MechanicFeatureRows`, `MechanicModifier`, `MechanicRules`, `MechanicVariant`) |
| 24 | §3: `Game.Core/World/Layout/`: the socket and `LayoutSite` | files | W | folder moved out in af7d582a7; `LayoutSite` exists nowhere |
| 25 | §3: `Game.Data/Definitions/MechanicDefinition.cs`, `MechanicChancesDefinition.cs`; `ContentCatalog.Mechanics` | files | V | both files exist; `ContentCatalog.cs:137` |
| 26 | §3: content in `Assets/Game/Content/Mechanics/` | path | U | the folder does not exist; consistent with "none yet" (`ContentCatalog.cs:84`), so nothing to check |
| 27 | §3 / §5 step 4: `Game.Gameplay/Mechanics/AreaMechanics.cs`, `IAreaMechanic`, `MechanicSite`; Bootstrap `MechanicRegistry` | files | W | none exist; no `Gameplay/Mechanics/` folder; no `MechanicRegistry` |
| 28 | §3: shared types in their layer's namespace (Engineering.md §6) | rule / fact | V | `MechanicRoll.cs:4` `namespace Game.Core`; Engineering.md:155 "Namespace = assembly" |
| 29 | §4.1: `AreaRules.InstanceFor` makes or keeps the copy and its seed | API | V | `Core/World/AreaRules.cs:152` |
| 30 | §4.2: stream = `RandomStreams.For(copySeed, MechanicRoll.FirstStream \| AreaRules.StableSeed(id))` | formula | V | `MechanicRoll.cs:27-28` |
| 31 | §4.2: `FirstStream` = 0x4D52_0000_0000_0000 | number | V | `MechanicRoll.cs:19`; Engineering.md:106 |
| 32 | §4.2: `StableSeed` because `string.GetHashCode` differs between Unity and .NET (Engineering.md §8) | fact | V | `AreaRules.cs:219-230` (FNV-1a, never 0); Engineering.md:318 in §8 |
| 33 | §4.2: a generated zone with no copy rolls from its zone seed | behaviour | U | nothing calls the roll, so there is no zone path to check |
| 34 | §4.2: requests in mechanic-id order (ordinal), then occurrence | behaviour | V | `MechanicRoll.cs:44` (`CompareOrdinal`), `:57-66` |
| 35 | §4.2: disabled → none; forced + 1 on the chance + 1 per further additional hit, up to the cap; override replaces the base count | formula | V | `MechanicRoll.Count`, `MechanicRoll.cs:78-100` |
| 36 | §4.2: chance = base × (1 + increased), increased a fraction | formula | V | `MechanicOdds.Chance` (`(double)BaseChance * (1.0 + Increased)`, clamped 0–1) |
| 37 | §4.2: additional chance rolls whether or not the first hit, stops at first miss | formula | V | `MechanicRoll.cs:93-94` |
| 38 | §4.2: cap holds forced sites; cap held to `MaxCap` (32) | number | V | `MechanicRoll.cs:25`, `:80-82` |
| 39 | §4.2: modifiers add up; highest override wins; any one disables | formula | V | `MechanicOdds.For` |
| 40 | §4.2: a mechanic whose variants all weigh 0 is never rolled | behaviour | V | `MechanicRoll.cs:52` (`total == 0` → skip) |
| 41 | §4.2: a mechanic missing from the area's row draws nothing | behaviour | V | `MechanicRoll.cs:51` |
| 42 | §4.2 / §10: "How PoE2's server combines the knobs isn't in any file (R §2.5), so this formula was taken under standing orders" | PoE2 fact | W | the client's own generator combines them: `09-graph-steps-and-features.md` §8.2 (read 23 Nov 2026, build 0.5.5.10, `Params` 0x141e30a10, `Build` 0x141e30790, `Roll` 0x141e311a0, all DATA), already ported as `TerrainGenerator.Roll` in `Core/World/Terrain/Generation/TerrainGenerator.Features.cs:105-130` |
| 43 | (implied) our roll is PoE2's roll | formula | W | per 09 §8.2 the client differs from `MechanicRoll.Count` in four ways: (a) the cap (`max`) bounds only the repeat loop, so forced sites and the extra roll are **not** capped (ours caps forced, `pxa9` detail 2); (b) `map_additional_shrine_chance_%` is **one** extra roll (+1 once, `P.extra`), not a repeating chance (ours repeats it, `MechanicModifier.cs` maps that very stat); (c) the repeat chance is a **second column of the area's chance row** (`col2`), not a modifier; (d) a first chance over 100 gives whole sites (`first / 100`), plus a flat added chance stat. Rule r-8kvn ("nothing PoE2's sources could answer is invented") applies |
| 44 | George kept the formula and its three details (`bx86` "1 keep", `pxa9` "keep all 3", 21 Nov) | ruling | U | no D-number: neither phrase is in DECISIONS.md (bx86 appears only as the session logging D-772 and the row at line 791). The keep predates the 23 Nov client reading in row 42 |
| 45 | §4.3: `MechanicFeatureRows.AddTo(input, requests)` puts one row a request on `GenerationInput.Features`, in order | API | V | `MechanicFeatureRows.cs:40-45`; `Core/World/Terrain/Area/GenerationInput.cs:20`; `Assets/Tests/Core.Tests/Terrain/Generation/MechanicFeatureRowsTests.cs` |
| 46 | §4.3: other columns as all 21 PoE2 rows: not the telepad injector, no second feature, sub-area type 42 | PoE2 fact | V | `07-tables.md` §3: `_7` false in all 21, `_5` null in all 21, `_8` 42 in all 21; `ExtraTerrainFeatureRow.cs:37` default 42 |
| 47 | §4.3: "the value all 21 of PoE2's rows share": **no tiles, no room keys, any orientation, no area behind it** | PoE2 fact | W | `07-tables.md` §3: TdtFiles empty in only 5 of 21; RoomKeys empty in only 7 (14 have `link`); `_4` = 8 in 17, 0 in 4; WorldAreasKey null in only 7. The code comment `MechanicFeatureRows.cs:10` repeats the error; the test itself says "as 17 of PoE2's 21 rows" |
| 48 | §4.3: pass 3 adds them first, before the client's own four rolls | behaviour | V | `TerrainGenerator.Features.cs:22` |
| 49 | §4.3: the four rolls draw nothing in the campaign (part 09 §8.2) | PoE2 fact | V | 09 §8.2: campaign `WorldAreaLeagueChances` rows hold 0 in every column the four rolls read (that campaign instances carry no `map_` stats is marked INFERRED there) |
| 50 | §4.3: a 3 × 3 feature room goes on a `missiontile` slot, others as rooms of their own, shared by `ExtraFeatureWeight` | behaviour | V | 09 §8.3–8.4; `TerrainGenerator.Records.cs:264-297` |
| 51 | §4.3: a feature that finds no place stays pending, never fatal | behaviour | U | not traced through the placing code |
| 52 | §4.3: `MechanicFeatureRows.RequestOf` maps a placed row back to its request | API | V | `MechanicFeatureRows.cs:53-59` (returns the request's index, by reference) |
| 53 | §4.3: the socket tag isn't carried | behaviour | V | `MechanicFeatureRows.From` never reads `SocketTag`; `MechanicRules.cs:91` |
| 54 | §4.3: a request with no room is dropped with "ExtraTerrainFeature <id> has no rooms specified!" | string | V | `TerrainGenerator.Features.cs:87`; 07 §3; test `ARequestWithNoFeatureRoomIsDroppedWithTheClientsLine` |
| 55 | §4.3: kept by George, D-809 (`cw8z` item 4) | ruling D-809 | V | DECISIONS.md:827; not replaced |
| 56 | §4.3 "Today's generator, until D5": `ZoneGenerator.Generate(zone, seed, requests)`, `Try`, `PickFills`, `ZoneLayout.Sites`, `ZoneLayout.Warnings`, `Fingerprint` | API | W | none exist; the old generator was moved out on 3 Dec (af7d582a7); `ZoneLayout` survives only in a comment (`TerrainGroundLayout.cs:10`, "the old ZoneLayout") |
| 57 | §4.3: `LayoutFeatures.Claim` ports `ldgen.py`'s `socket_cells`/`claim_features`, checked on `Tools/ldgen-oracle/ldgen_sockets.json` | files | W | `LayoutFeatures.cs`, `ldgen.py`, the oracle all deleted in af7d582a7; `Tools/ldgen-oracle` absent |
| 58 | §4.3: G25: `LayoutDensity.SiteClearance` (21 m default), `LayoutSite.AtMetres`, `LayoutMetrics`, the checkpoint shift | number / API | W | all deleted with the old generator (`LayoutDensity.cs` in af7d582a7's stat) |
| 59 | §4.3: placement draws from the layout's one MT19937 stream (D-749) | ruling D-749 | V | DECISIONS.md:767, not replaced; but it ruled on the retired layout generator |
| 60 | §4.3: `FeatureRequest.Feature` names the room; the roll leaves it empty; the area generator sets it from the definition | API | W | the field exists (`FeatureRequest.cs`), the roll leaves it empty (V), but no code sets it: nothing in `Gameplay/World/AreaGenerator*.cs` touches mechanics |
| 61 | §4.4: `AreaMechanics.Place(layout.Sites, visit)`, `IAreaMechanic.Place(site, state)` | API | W | absent |
| 62 | §4.4: interaction through `AreaTravel`, with `PointsChanged` for the map | API | V | `AreaTravel.cs:64` |
| 63 | §4.4: site stream `MechanicSite.FirstStream \| (StableSeed(id) << 8) \| occurrence`, `FirstStream` 0x4D53_0000_0000_0000 | formula / number | W | no such constant or type |
| 64 | §4.4: ticks through `TickScheduler` (Engineering.md §1); pools (Engineering.md §5) | rule / class | V | `Gameplay/AI/TickScheduler.cs:13`; Engineering.md:40 (§1), :126 (§5) |
| 65 | §4.5: "SPEC-011 Q5.4's rule" | spec | U | Q5.4 exists and was approved (`SPEC-011-loot-rules.md:343`); its text was not read against the claim |
| 66 | §4.7: state = mechanic id, occurrence, a state name, whole-number counters | class | V | `MechanicSiteState.cs` (`Mechanic`, `Occurrence`, `State`, `Counters`) |
| 67 | §5 as built (`u6ks`): `MechanicDefinition` has `Kind`, `SocketTag`, `FeatureRooms`, weighted `Variants`, `Cap`, `Packs`, `Rewards` | class | V | `MechanicDefinition.cs:31-45` |
| 68 | §5: bakes to `MechanicData` (`Features`, `Packs` as `PackData`, `Rewards`, `FormerKeys`) | class | V | `MechanicDefinition.cs:62-66`; `MechanicData.cs` |
| 69 | §5: chance rows in `Content/Mechanics/Chances/`, baked to `AreaData.MechanicChances` | class | V | `MechanicChancesDefinition.Bake`; `Core/World/AreaData.cs:79`; `AreaDefinition.cs:130` |
| 70 | §5: `ContentCatalog.Mechanics` → `GameCatalog.Mechanics`, content migration 75 | number / API | V | `ContentCatalog.cs:83-84`, `:137`; `Core/Progression/GameCatalog.cs:20`; `Editor/Content/ContentMigrations.cs:343-348` |
| 71 | §5: the cap is the only knob a mechanic carries | fact | V | `MechanicDefinition` has no chance fields |
| 72 | §5: `MechanicRules.ContentProblems`; `PlacementProblems` via ARPG > Content > Validate (`ContentTools.MechanicProblems`) | API | V | `MechanicRules.cs:22`, `:92`; `Editor/Content/ContentTools.cs:130`, `:138`, `:243` |
| 73 | §5: `PlacementProblems` checks each feature room "against every zone's tileset under `Content/Zones/`" | behaviour | W | it now reads each zone's **terrain room files** (`MechanicRules.cs:86-92`, ledger L-277, changed in af7d582a7) and no longer checks the socket tag |
| 74 | §5: no reward tables until `c53a` | fact | V | `MechanicRules.cs` "(the game has no reward tables yet)" |
| 75 | §6: the four rules are "checked by machine, `Architecture.Tests`" | test | W | `Assets/Tests/Architecture.Tests/ArchitectureTests.cs` has no mention of mechanics |
| 76 | §7: `DeterminismTests` pins a hash of rolls over fixed seeds and chance rows | test | V | `Assets/Tests/Core.Tests/DeterminismTests.cs:574-602` (`MechanicRolls`) |
| 77 | §7: CsCheck properties: never over the cap, disabled never comes, forced always comes, independent of others | test | V | `Tools/ci/PropertyTests/MechanicRollProperties.cs:56`, `:66`, `:77`, `:89`; run by `.github/workflows/tests.yml:58` |
| 78 | §7: placement fingerprint pinned on a test zone with sockets; every zone's fingerprints unchanged with no requests | test | W | those tests went with the old generator (af7d582a7). Today's equivalent is `MechanicFeatureRowsTests.TheRowsReachPassThreeInRequestOrderAndDrawNothing` (pass 3 draws unchanged) |
| 79 | §7: a feature's placement draws from the layout's one stream, so later steps lay out differently | behaviour | U | not traced in the new generator |
| 80 | §8: FlipLock objects (D-702, D-705) | ruling / class | V | DECISIONS.md:720, :723; `TerrainObjectType.cs:115` |
| 81 | §9: the pre-studio areas (`AreaLayout`, story v1) retire "(CLAUDE.md, Direction)" | pointer | W | `CLAUDE.md` is only `@AGENTS.md`, which has no Direction section; Direction is `Docs/Direction.md`. `AreaLayout` is still in the code (`Core/World/AreaLayout.cs:45`) |
| 82 | §10: G25's calls stay provisional until `ysb7` (D-772) | ruling D-772 | U | D-772 is DECISIONS.md:790, not replaced; but the G25 calls (row 58) belonged to the retired generator, and `ysb7`'s state was not checked |

Rulings flagged: **D-680** (§10, "standing orders") is listed as replaced/amended by D-791, D-803, D-842, D-845, D-862,
D-893. D-768, D-749, D-809, D-702, D-705, D-772 are not replaced. The `bx86`/`pxa9` keeps have no D-number.

Old-studio process, history and to-dos on the page: the header's owner/task/status line; task ids throughout (`ren9`,
`k3fe`, `xn5b`, `k2hs`, `b8zb`, `u6ks`, `c53a`, `f2pf`, `ta8k`, `ub42`, `ysb7`, `bx86`, `pxa9`, `cw8z`);
§8 "Who does what" (studio roles: engineering, level design, technical art, game design, `arpg-ui`) is studio process;
§10 is a log of provisional calls and their history; "as built (`k2hs`)" annotations are history. §9 is a to-do list.

### Problems found

1. **A third of the page describes a generator that no longer exists.** §4 step 3's "Today's generator, until D5"
   block, §2 rows 14/16, §3's `World/Layout` and §7's placement fingerprints all describe the ldgen port moved out on
   3 Dec (af7d582a7). Every type, file and number that block names is gone.
2. **Seams 4 and 5 are unbuilt but written in the present tense.** `AreaMechanics`, `IAreaMechanic`, `MechanicSite`,
   `MechanicRegistry`, `AreaInstance.Sites`, `SiteChanged`, the site stream 0x4D53…, the reward stream 0x1016 and the
   `Architecture.Tests` rules all do not exist. Nothing calls `MechanicRoll.Roll`, so no area copy rolls a mechanic
   today. Only the registry (seam 1), the roll as a pure function (seam 2) and the feature rows (seam 3's new form) are
   built.
3. **The roll's premise is contradicted by the client reading.** The page says PoE2's way of combining the knobs "isn't
   in any file". Two days after George's keep, the client reading (09 §8.2, 0.5.5.10) found the client's own
   `Params/Build/Roll`, and the game already ports it as `TerrainGenerator.Roll`. The game now has **two roll formulas**
   that disagree: the client's (cap only on the repeat, the additional-chance stat as one roll, the repeat chance from
   the area row's second column), and `MechanicRoll.Count`. Under r-8kvn, r-tb79 and r-4sdn this goes back to George.
   His keep was given on a premise the evidence has since disproved.
4. **A wrong PoE2 fact is also copied into code.** "All 21 rows share" no tiles, no room keys, any orientation and no
   area. 07-tables §3 shows these are shared by only 5, 7, 17 and 7 rows. The same claim is in the doc comment of
   `MechanicFeatureRows.cs:10`.
5. Stale pointers: `CLAUDE.md, Direction`; `PlacementProblems` "every zone's tileset under Content/Zones/".
6. Studio process, task ids and decision history fill much of the page (§8, §10, header). Prose.md gives those no
   home in a game page.

### Verdict: **REWRITE**

Keep the purpose. The page is the one design reference for mechanics, and 37 files (mostly code doc comments) cite its
sections. The built half checks out exactly: registry, roll arithmetic, streams, feature rows, migration 75, tests and
properties (49 claims verified). It must change in these ways:
- Delete the "Today's generator, until D5" block, the `LayoutFillRoom`/fill-slot/`forcedblank` rows of §2, the
  `World/Layout` row of §3, §7's fingerprint bullet, and the G25 parts of §10 (git keeps them).
- Split each seam into **built** (cite the type) and **planned** (not yet a type). Seams 4–5, the site stream, the reward
  entry and the machine checks of §6 must read as planned, not as fact. Or drop §6's "checked by machine" until a test
  exists.
- Fix §4.3's "all 21 rows share" sentence to the 07 §3 counts, and fix the same comment in `MechanicFeatureRows.cs:10`.
- Replace "isn't in any file (R §2.5)" with the 09 §8.2 reading. Put the four differences between `MechanicRoll.Count`
  and the client's `Roll` to George as one question: his `bx86`/`pxa9` keep has no D-number and rested on the
  disproved premise.
- Fix the reward stream (0x1016 is no stream), the `PlacementProblems` description and the `CLAUDE.md, Direction`
  pointer.
- Remove the owner/task header, §8 "Who does what", task ids and the "As built (`xxxx`)" history notes. Cite D-numbers
  only. Drop the D-680 standing-orders citation, which is replaced.

---

## 2. Docs/PARKING_LOT.md

| | |
|---|---|
| Lines | 7 (488 bytes), 37 commits, last 9 Dec 2026 |
| Usage | 14 board sessions since 7 Dec; **35 files point at it** (ROADMAP ×5, Design.md, research, skills, specs) |
| Purpose | Now only a forwarding note: what was parked has moved to deferred tasks on the board's page **Parked**. Sessions reach it by following old pointers |

### Checked statements

| # | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|
| 1 | "Each line this page held is now a task on the board's page **Parked**, in George's words, deferred … or dropped by him" | fact (board) | U | the board's store is outside the evidence given. Git says so (ebba01b2b "moves to the board's page Parked as deferred tasks"; 58fc6311f "checked against the board, entry by entry") |
| 2 | "New ideas that come up mid-task are filed on the board, not written here" | process | — | a board working rule. Its home is the board's rules or roster, not a game page |
| 3 | "`Docs/Prose.md` 1.7 names that page as the home of what is parked" | pointer | V | `Docs/Prose.md:18`, row 1.7 |
| 4 | "What is on hold is in `Docs/Direction.md`" | pointer | V | `Docs/Direction.md`, "Current focus, and what is on hold" |

### Problems found

- The page holds no content of its own. It exists only because 35 files still point here for parked work: ROADMAP's
  phases 4/5/6/7 and status column, Design.md's status note, and others. Each session that follows one of those
  pointers spends a hop here (14 sessions in 4 days).
- Prose.md 1.7 still names it, as "(`Docs/PARKING_LOT.md` says it moved there)", so the file is part of the rule's
  wording.
- Its line 2 is a board process rule written in a game page.

### Verdict: **RETIRE**

Git keeps it. Repoint first: make Prose.md 1.7 name the board's page Parked alone, and change the 35 pointers to "the
board's page Parked", or drop them. ROADMAP and Design.md are themselves being rewritten or retired below. The "file
new ideas on the board" line belongs in the board's own rules. A redirect stub costs every session a hop, and the
facts it forwards to are already stated in Prose.md 1.7 and Direction.md.

---

## 3. Docs/ROADMAP.md

| | |
|---|---|
| Lines | 141 (8,522 bytes), 18 commits, last 5 Dec 2026 |
| Usage | 7 board sessions since 7 Dec; 13 files point at it |
| Purpose | The phases of the game, each with a checkable "done when" exit test, and their status. `Docs/Prose.md` 1.7 names it the home of "what is planned" |

### Checked statements

| # | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|
| 1 | "Gameplay before graphics … very low-poly placeholder art" | ruling | V | `Docs/Direction.md:7` (this is a copy of it) |
| 2 | "Engineered as a AAA codebase from day one (Docs/Engineering.md)" | ruling | V | rule r-9dfb (a copy) |
| 3 | "The prototype is proven by three validation builds (Flesh Reaver, Iron Warden, Hybrid Conduit)" | ruling (old) | W | contradicted by **D-897** (5 Dec) and rule **r-k6ga**: "There are no set builds"; D-801 keeps the three old loadouts "only in the proving ground" |
| 4 | "Work items are beads in the `arpg` rig (`gc bd`); `Docs/Tasks/` is the closed archive" | process / path | W | beads and Gas City are retired (the board replaced them); `Docs/Tasks/` does not exist |
| 5 | "Systems not started and open questions in Docs/PARKING_LOT.md" (also phases 5, 6, 7 and the status table) | pointer | W | PARKING_LOT holds nothing now; parked work is on the board |
| 6 | "What is on hold in CLAUDE.md §6" | pointer | W | `CLAUDE.md` is the one line `@AGENTS.md`; AGENTS.md has no §6; on hold is in `Docs/Direction.md` |
| 7 | Status table: phases 3, 6, 7 Not started; 4, 5 wait for the new story; phase 3's tests rewritten after build 4 | ruling D-262 | V | DECISIONS.md:280; not replaced. Phase 3 itself is now voided by D-897 (row 3) |
| 8 | "today's numbers are Docs/CombatMaths.md and Docs/ItemMaths.md" | path | V | both exist |
| 9 | P0: Core compiles and tests without Unity: `dotnet test Tools/ci/CoreTests.csproj` | command | V | `Tools/ci/CoreTests.csproj` exists; `.github/workflows/tests.yml:55` |
| 10 | P0: `Content.Tests` fails on a missing, repeated or misplaced id | test | U | the id tests found are in `Core.Tests/ContentIdTests.cs`; `Content.Tests` was not searched for each case |
| 11 | P0: an old save (v7) loads after ids and catalog order change | test | V | `Assets/Tests/Core.Tests/ContentIdTests.cs:23` (`SaveData { Version = 7 }`); current save is v22 (`CharacterSave.cs:66`) |
| 12 | P0: CI runs the .NET and Unity EditMode suites on every PR into main | CI | V | `tests.yml:17-18`, `:55`; `unity.yml:24-25`, `:35` |
| 13 | P1: Rust Scavenger, Dune Spitter, Scuttler, Piston Brute; boss Scrap Tyrant | content | V | `Content/Monsters/Enemies/Enemy_RustScavenger`, `_DuneSpitter`, `_Scuttler`, `_PistonBrute`; `Bosses/Boss_ScrapTyrant.asset`. "In the wasteland" is stale: the page's own phase 3 says that scene retired |
| 14 | P1: monsters can't leave the walkable floor (knockback into walls) | behaviour | U | `Performance.Tests/KnockbackPlayTests.cs` exists, not read |
| 15 | P1: damage, defence, ailment, projectile rules covered by Core tests | test | U | too broad to check line by line |
| 16 | P2: "Bases have five stronger tiers (item levels 12–60)" | number | W | weapon and armour `DropLevel` today runs 1–80 over about 50 distinct values (counted over `Content/Items/Weapons` and `/Armour`); no five-tier 12–60 structure |
| 17 | P2: gems level 1–20; Skills window on G | number | V | `Core/Progression/SkillGems.cs:58` `MaxLevel = 20`; `Presentation/UI/CharacterPanel.cs:267` "Skills", "G" |
| 18 | P2: loot debug tool rolls 10,000 items per item level | tool | V | `Editor/Content/ContentTools.cs:19`, `:162` ("Loot Sweep (10,000 Per Item Level)"); "zero invalid" not re-run (U part) |
| 19 | P2: "Gems drop at Path of Exile's rate (about 0.2% of item drops)" | number | W | `GemShareOfDrops: 0` (`GameRules.asset:127`; `Core/Items/LootRules.cs:53`): gems now drop as uncut gems at `UncutGemDropChance` 0.005 per kill (`GameRules.asset:129`, `LootRules.cs:61`) |
| 20 | P2: XP follows PoE (table, monster XP, rarity, level penalty), checked by the pacing test | behaviour | U | `ExperienceTests.cs` exists (penalty case at :80-83); the XP table was not compared with PoE's |
| 21 | P2 / P5: 3 skill gems and 2 supports by level 10 from quest rewards and the gem vendor | behaviour | U | gem vendor prices exist (`GemPrice` in GameRules); quest rewards not traced |
| 22 | P3: proving-ground matrix runs all three loadouts against the boss automatically (kills in 42–58 s) | test / number | U | the loadouts exist (`Content/Testing/Loadout_FleshReaver`, `_IronWarden`, `_HybridConduit`). No matrix runner or 42–58 s bound was found by grep ("matrix", "42", "58", "BossMatrix") in `Assets/` or `Tools/`; DpsBench and SkillSweep look like its successors |
| 23 | P4: death and respawn work (`PlayerRespawn`) | class | V | `Gameplay/Actors/PlayerRespawn.cs:8` |
| 24 | P5: 15 main areas, the town Mourning Quay, four optional areas | count | V | 20 area assets in `Content/Areas/` = 15 + 1 + 4; `Area_MourningQuay` is the one `IsTown: 1`. The main/optional split was not checked |
| 25 | P5: "Story v1's plan, retired: `Retired/story-v1/Docs/Act1.md`" | path | W | no `Retired/` folder and no `Act1.md` anywhere in the checkout |
| 26 | P5: "each area's brief: its zone folder's `00_brief.md`" | path | W | one `00_brief.md` exists, `Docs/Act 1 scenes/waterlogged culverts/00_brief.md`; no area has one in its zone folder |
| 27 | P5: Docs/Assets.md | path | V | exists |
| 28 | P5: names restated when the new story lands (D-663) | ruling D-663 | V | DECISIONS.md:681 |
| 29 | P5 [x]: XP pacing check, at most two levels behind and two ahead (D-138) | test / ruling | V | `Assets/Tests/Content.Tests/ContentValidationTests.cs:54-57`. **D-138 is listed as amended by D-801** (the gate stands but moves to a stand-in Act I route on PoE2's data) |
| 30 | P5: Act I bosses Reclaimer, Father Aldous, Escaped Specimen, Rootbound Elder, Chainwright, Gate Commander | content | W | five have `Enemy_*.asset` (and three `Boss_*`); **Chainwright** has only `Animation/AnimSet_Chainwright.asset`, no monster asset (a to-do line, but it names content as if it existed) |
| 31 | P5: today's maps retire (D-147) | ruling D-147 | V | DECISIONS.md:165 |
| 32 | Studio milestones reviewed at the producer's Saturday sitting, `Docs/Studio/production/sittings.md` | process / path | W | the file does not exist; the producer is retired |
| 33 | M1: `arpg-lighting` built 15 Nov (D-630; ahead of builds 5–7 by D-489; D-490) | ruling | V | DECISIONS.md:648, :507, :508; `.claude/skills/arpg-lighting` exists |

Old-studio process, history and to-dos: the beads/`gc bd` line and the whole "Studio milestones" section (producer
v2, sittings, G0–G3 gates, judges, M1/M2) are old-studio process. Phases 0, 1 and 2 are ticked history ("record what
was true when they were ticked"). Rows 16 and 19 show how far that history now differs from the game. Every unticked
box is a to-do. "Waits for the new story" restates Direction.md.

### Problems found

1. **Phase 3 and the opening contradict a ruling in force.** "Proven by three validation builds" and the whole of
   phase 3 against D-897/r-k6ga (no set builds) and D-801 (the three loadouts stay only in the proving ground).
2. Five broken pointers: `Docs/Tasks/`, `gc bd` beads, `CLAUDE.md §6`, `Retired/story-v1/Docs/Act1.md`, zone folders'
   `00_brief.md`. PARKING_LOT is pointed at five times for content it no longer holds.
3. Ticked phases state numbers that are false today (tiers 12–60, gems 0.2% of drops). The page itself says they are
   history, but sessions read them as facts.
4. The "Studio milestones" section is entirely retired-studio process (producer, sittings, gates, judges).
5. Its direction lines copy Direction.md and r-9dfb: two homes for one ruling.

### Verdict: **REWRITE**

Keep the purpose: Prose.md 1.7 makes it the home of what is planned, and phases with checkable exits are useful. Change
it as follows:
- Drop the ticked phases 0–2 (git keeps them), the Studio milestones section and the beads/`Docs/Tasks` line.
- Drop phase 3 as written (D-897). If George wants a build-agnostic validation phase, it is his to restate.
- Drop the copied direction lines and point at `Docs/Direction.md` for order and holds.
- Fix or remove the pointers (`CLAUDE.md §6`, `Retired/story-v1`, `00_brief.md`, PARKING_LOT → the board's page
  Parked).
- Restate phases 4/5 against Direction.md's holds (story, level 20, item level 20). The Act I boss list carries story
  v1 names, which D-663 already marks for restating.
- Cite D-801 with D-138 for the pacing gate.

What remains is short: the open phases and their exit tests.

---

## 4. Docs/Design.md

| | |
|---|---|
| Lines | 54 (3,372 bytes), 2 commits, last 15 Oct 2026 |
| Usage | **0 board sessions** since 7 Dec; 11 files point at it (ROADMAP's "Design §17, §25, §11.5"; a research brief; `ContentTools.cs:159` "design doc 11.5") |
| Purpose | Sections 17, 25, 10 and 11.5 of George's original design document, pasted in October 2026, with a status note on the removed item-passive system |

### Checked statements

| # | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|
| 1 | Sections pasted by George, Oct 2026 | history | U | provenance only; 2 commits, last 15 Oct |
| 2 | The item-passive system (passives, DNA, affinity, item mastery) was removed in Oct 2026 | fact | V | `Editor/Content/ContentMigrations.cs:29` (migration 16); `Core/Saving/CharacterSave.cs:23` (save v9); `ContentCatalog.cs:27` |
| 3 | "A passive skill tree will replace it later (Docs/PARKING_LOT.md)" | pointer / fact | W | PARKING_LOT holds nothing now (the item is on the board's Parked page). No passive tree exists: the `SkillTree*` types are per-gem skill trees (`Data/Definitions/SkillTreeDefinition.cs`), so "not yet" itself holds |
| 4 | Gameplay before graphics; placeholder low-poly | ruling | V | `Docs/Direction.md:7` (a copy) |
| 5 | §17: three archetypes (melee scavenger, ranged wasteland creature, biomechanical brute) and one boss | content | V | `Enemy_RustScavenger`, `Enemy_DuneSpitter`/`Enemy_Scuttler`, `Enemy_PistonBrute`, `Boss_ScrapTyrant`. Direction.md: "Today's monsters are temporary" |
| 6 | §17: enemy behaviour must support aggro, pathing, windups, telegraphs, death, loot, status effects; "elite modifiers later" | design | V | `Gameplay/AI/EnemyBrain*.cs`, `BossBrain.cs`; "later" is stale: magic and rare monster mods are built (`Editor/Content/MonsterModMigration.cs`, SPEC-053) |
| 7 | §25: "Three builds the prototype must support" (Flesh Reaver, Iron Warden, Hybrid Conduit) | ruling (old) | W | contradicted by **D-897** and rule **r-k6ga** ("There are no set builds"). The loadouts survive only as proving-ground test content (D-801) |
| 8 | §25: builds rest on Flesh/Iron affinity, DNA pathing, equipment passive shortcuts, grafts | design | W | affinity, DNA and item passives were removed (row 2; the page's own status note says these are "superseded") |
| 9 | §10.2: weapons define min/max damage, damage types, attack speed, crit, range, tags, requirements, item level, rarity, affixes | design / fact | V | `ItemDefinition` fields in `Content/Items/Weapons/Item_ArcRod.asset`: `PhysicalMin/Max`, `ChaosMin/Max`, `AttacksPerSecond`, `CritChance`, `WeaponRange`, `SpawnTags`, `Str/Dex/IntRequirement`, `DropLevel`, `AffixPools` |
| 10 | §10.3: one-handed, main/off hand, dual wielding, weapon + shield, two-handed | design / fact | V | `TwoHanded` field; `Core/Items/ItemType.cs:156` (Shield → OffHand); `Core/Combat/SkillRules.cs:106` (`Tags.DualWielding`) |
| 11 | §10.3: attack skills recognise equipped weapon types | behaviour | V | `SkillRules.cs:18` (`AllowedWeapons`) |
| 12 | §11.5: reusable loot generator with item level, base, rarity, affixes, tiers, weights, deterministic seeds | design / fact | V | `Core/Items/LootGenerator.cs:30-35`, `:125-129` (a seed per item, SPEC-006 §6.6) |
| 13 | §11.5: debug interface generating thousands of items and finding invalid combinations | tool | V | `ContentTools.cs:159-163` (Loot Sweep, 10,000 per level, fixed seed 115) |

### Problems found

1. Its one rule-like section (§25) contradicts the ruling in force (D-897, r-k6ga). Half of §25's content (affinity, DNA,
   grafts) was removed from the game in October, which the page's own status note admits.
2. What still holds (§10, §11.5, §17) is generic, and the code, `Docs/ItemMaths.md`, `Docs/CombatMaths.md` and the
   specs (SPEC-006, SPEC-011, SPEC-052/053) now say it in detail and with numbers. Nothing in Design.md is a rule a
   session needs that isn't held better elsewhere.
3. The pointer to PARKING_LOT is dead; "elite modifiers later" is stale.
4. No board session has read it since 7 Dec. Its only live pointers are ROADMAP's citations, which go with ROADMAP's
   rewrite, and one code comment.

### Verdict: **RETIRE**

Git keeps it as the record of George's October brief. Before removal, have George confirm whether §17's archetypes or
§10/§11.5's requirements state anything he still wants as a rule. If so, it goes into a rule record or the owning spec,
not here. Repoint `ContentTools.cs:159` ("design doc 11.5") and ROADMAP's citations.

---

## Counts

| Page | VERIFIED | WRONG | UNCHECKED | Verdict |
|---|---|---|---|---|
| AreaMechanics.md | 49 | 25 | 8 | REWRITE |
| PARKING_LOT.md | 2 | 0 | 1 | RETIRE |
| ROADMAP.md | 17 | 10 | 6 | REWRITE |
| Design.md | 9 | 3 | 1 | RETIRE |
