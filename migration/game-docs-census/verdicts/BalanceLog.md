# Verdict: Docs/BalanceLog.md

| | |
|---|---|
| Page | `Docs/BalanceLog.md` (game-main at 0606671e7) |
| Lines | 862; a 9-line header, then 61 entries, BL-061 down to BL-001 (27 Oct – 29 Nov 2026), each a 9- or 10-row table |
| Usage | 7 board sessions since 7 Dec; 60 files name it (17 under `Docs/Specs/itemization/reviews`, 11 under `Docs/Balance`, the rest mostly `Docs/Studio/research`; in code only comments: `ContentMigrations.cs`, `ContentCatalog.cs`, `AreaLayout.cs`, `MonsterVarietyContentTests.cs`, `Tools/ci/unity_skip.py`); 96 files cite a `BL-0xx` id, among them `Docs/CombatMaths.md` (35 lines), `Docs/SkillMaths.md` (16), `Docs/ItemMaths.md` (10); 75 commits, last changed 3 Dec 2026 |
| Census | 56 distinct D-numbers cited (the census counts 114 mentions) |

## 1. Purpose

A closed history: every change to a balance number from 27 Oct to 29 Nov 2026, with its reason and measured effect,
newest first. Readers: sessions that follow a `BL-0xx` citation from a maths page, a spec or a review. It is used
lightly (7 sessions), and widely cited (96 files).

### How it relates to `Docs/BalanceLog/`

- The page has been closed since s5vb (commit 02bee0280, 3 Dec 2026). Entries after BL-061 are files under `Docs/BalanceLog/`.
  There are five of them, all hand-written (ga7n, lj9lf, rpg-bka, rpg-dgl, rpg-ned, last on 7 Dec), plus `README.md`.
- The board's balance spec (`docs/reference/specs/balance.md`, In force) and ADR 0027 (Proposed) make each entry a
  board record, and the batch writes the folder. Spec 3.3: the folder is left alone until George runs
  `board balance import`. Nothing in the folder is board-written yet: no generated header, and `README.md` is still
  the old hand-written text.
- The board does **not** import this page: spec 2.2 imports only the folder's entry files. BL-001 to BL-061 live only
  here. The board's generated index still points at the page: `board/balance.py:168`, "Entries BL-001 to BL-061 are the
  closed `Docs/BalanceLog.md`".
- The folder's `README.md` (not this page, but its partner) names `python Tools/studio/balance_log.py`. **That file does
  not exist** in game-main. It also names the `arpg-game-design` skill as owner, which the board's spec has replaced.

## 2. Statements checked

Kinds: FACT (a claim about today's game), PROC (process or ownership), HIST (what happened at a past commit), RULING
(George's decision). Most entries describe a change "old → new" at a past date. I checked each "new" value against
today's code and data. Where a later entry replaced it, the row says so.

### 2a. Header

| Statement | Kind | Status | Evidence |
|---|---|---|---|
| "This file is closed at BL-061 (2 Dec 2026, s5vb)" | PROC | VERIFIED | `git log -- Docs/BalanceLog.md`: last commit 02bee0280 "Take the balance log … off shared lines (s5vb)", 2026-12-03 (committed a day after the date given) |
| "Every later entry is a file of its own in `Docs/BalanceLog/`, named `BL-<task id>-<slug>.md`" | PROC | VERIFIED | 5 files so named, e.g. `BL-rpg-ned-freeze-chance-counted-once.md` |
| "No pull request adds an entry to this file" | PROC | VERIFIED | no commit after 3 Dec |
| "newest first" | FORMAT | VERIFIED | headings run BL-061 (line 11) down to BL-001 (line 850) |
| "Owner: the `arpg-game-design` skill (`templates/change-log-entry.md`; `references/tuning-workflow.md`)" | PROC | WRONG | the files exist under `.claude/skills/arpg-game-design/`, but ownership has moved to the board (balance spec §1–3, `board/balance.py`, ADR 0027). This is also old-studio process (skill as owner) |

### 2b. Entries: today's code and data (one row per entry or claim)

| Entry: statement | Kind | Status | Evidence |
|---|---|---|---|
| BL-061: `Monsters.MetresPerGridUnit` 0.1, `HeroObjectSize` 0, `ActorScaleLimitPercent` 200 | FACT | VERIFIED | `GameRules.asset:964-966` |
| BL-061: `MonsterSetup`, `MonsterReach`, `MonsterVariation`, `EnemyBrain.SetBodyAndReach`, `MonsterVarietyMigration` | FACT | VERIFIED | `Core/Combat/MonsterSetup.cs:14`, `MonsterReach.cs:13`, `MonsterVariation.cs:16`, `Gameplay/AI/EnemyBrain.cs:564`, `Editor/Content/MonsterVarietyMigration.cs:32` |
| BL-061: `Docs/Reference/PoE2/monsters-import.json`, `Tools/poe2/monsters_import.py`, `Docs/Reference/PoE2/monsters/01-varieties.md` | FACT | VERIFIED | all three exist |
| BL-061: per-monster resistances, walk speeds, reaches (zombie 0.75 → 0.7 m/s, Devourer 4.9 m …) | FACT | UNCHECKED | worked at runtime from variety rows × scale; not recomputed |
| BL-060: `DpsBenchTools.Lasting`, `LastingUses.Wall` / `Debuff`, `FightLasting.IgniteShare` default 1 | FACT | VERIFIED | `DpsBenchTools.cs:423`, `LastingUses.cs:19`, `:59`, `FightLasting.cs:24` (`= 1f`) |
| BL-059: `StruckExecution` in `SkillUser.Tree.cs`, called at the effect point in `SkillUser.Execute`; `ExecutionCount.LastUse` | FACT | VERIFIED | `SkillUser.Tree.cs:160`, `SkillUser.cs:431`/`:436`; `LastUse` in `Spec026027Bug01_…cs:77`; test `RS_T05b_ThePauseRunsFromTheStrike` in `SkillTreeBehaviourPlayTests.cs` |
| BL-057: test `HeldUseBenchTests.SPEC031_T11_SPEC032_T10_TheSweepsSteadyRowIsTheShare` | FACT | VERIFIED | `Assets/Tests/EditorTools.Tests/HeldUseBenchTests.cs` |
| BL-056: struck and chain lists grow past 12 | FACT | VERIFIED | `ProjectileSystem.cs:1114` `Array.Resize(ref group.Struck …)`; `SkillUser.cs:862-864` resizes `_chainHit` |
| BL-056: "`ProjectileSystem.cs:158-161`, `:1439`" and "`SkillUser.cs:893-906`" | FACT | WRONG | those lines now hold presentation fields and hide code (`ProjectileSystem.cs`), and the chain's hit loop rather than its list (`SkillUser.cs`); the code has moved |
| BL-055: Long Draw `PerfectSplashShare` 0.10, Pile Driver's 0.25 kept; migration 87 `SetLongDrawsBurst` | FACT | VERIFIED | `Skill_LongDraw.asset:572`, `Skill_PileDriver.asset:571`, `ContentMigrations.cs:409` |
| BL-054: Pile Driver Strength 100, Long Draw Dexterity 100; migration 86; `TheProvingGroundsBuildMeetsIt` | FACT | VERIFIED | `Skill_PileDriver.asset:503`, `Skill_LongDraw.asset:504`, `ContentMigrations.cs:404`, `HeldGemWeightsContentTests.cs` |
| BL-054: requirement 0/9/14/21/28/35 at gems 1–6 | FACT | UNCHECKED | formula not re-run |
| BL-053: fastest use one tick, 0.033 s (`MinimumUseTime = Tick`); `HeldUseTiming.cs:56-72` floors | FACT | VERIFIED | `Supports.cs:210`, `:216`; `HeldUseTiming.cs:56`, `:59`; test `Spec033Bug03_TickFloor.cs` |
| BL-053: "`Supports.cs:207`" | FACT | WRONG | the constant is now at `:210`/`:216` (moved) |
| BL-052: Flurry's arc 85°; `SkillTreeMigration.FlurryArc.cs`, migration 82 | FACT | VERIFIED | `Tree_RendingStrike.asset:176` Value 85; file exists; `ContentMigrations.cs:382` |
| BL-051: Static Discharge share 0.08, radius 2 | FACT | VERIFIED | `Tree_StormSlash.asset:105-107` |
| BL-050: Eruption share 0.2, radius 1.5 | FACT | VERIFIED | `Tree_SlagBlast.asset:149-151` |
| BL-049: "the game counts the centre (`SkillUser.cs:676-684`, `minDot` at `:627`)" | FACT | WRONG (lines) | `minDot` is now at `SkillUser.cs:761`; lines 624–685 are `FireProjectiles` |
| BL-048: no area has a boss; migration 78 `BossMarkMigration` | FACT | VERIFIED | every `Area_*.asset` `Boss: {fileID: 0}`; `BossMarkMigration.cs:33`, `ContentMigrations.cs:363`; `PackPoint.cs` "no area has a boss today (D-759)" |
| BL-046: `MonsterRules.MinionMod` and callers; test `ARarePacksMinionsCountOneModEachOnActOnesWalk` | FACT | VERIFIED | `Monsters.cs:445`, `LevelPacing.cs:232`, `EnemySpawner.cs:198`; `MonsterPackContentTests.cs` |
| BL-045: `SprintKnockdownSlideTime` 0.8, its 17-point curve, area 0.4595 → 2.69 m / 2.37 m | FACT | VERIFIED | `GameRules.asset:83-101`; recomputed: 0.4595, 2.69, 2.37 |
| BL-044: `SprintRules.HeldRollShare` / `HeldRollSpeed`; `HandOverSpeed` gone | FACT | VERIFIED | `SprintRules.cs:27`, `:36`; no `HandOverSpeed` in Assets |
| BL-043: `PackRules.Choose(list, rng)` with no point; `PointFor` and the `PackPoint` enum gone | FACT | VERIFIED | `PackRulesTests.cs:113`; no `PointFor`. Note: a different `struct PackPoint` and `enum PackPointKind` now exist (`Core/World/PackPoint.cs`, zone grammar) |
| BL-043: test `MonsterPackContentTests.TheGeneratedCulvertsDrawTheWholeListAtEveryPoint` | FACT | WRONG | no test of that name anywhere in Assets |
| BL-041: `ActionQueueTime` 0.4, `DodgeRollQueueTime` 0.1, `ActionQueueRange` 16 | FACT | VERIFIED | `GameRules.asset:73-75`; `DodgeRollRules.cs:167` |
| BL-040: `Monsters.CritChance` 0.05, `CritBonus` 0.3 | FACT | VERIFIED | `GameRules.asset:940-941` |
| BL-038: flask charges 0.5 / +0.5 / +1.5 / +1.5, `UniquePower` 20; test `AKillFillsFlasksByItsPowerAndItsRarity` | FACT | VERIFIED | `GameRules.asset:420-426`; `FlaskAndMonsterTests.cs` |
| BL-038: "the fight simulator never drinks (`FightSimulator.cs:241`)" | FACT | WRONG (line) | `:241` is a graph walk; the statement is now a comment at `:430` |
| BL-037: `SprintStopTime` 0.75, `SprintTurnRate` 150, loot ends the sprint (`EndSprintNow`) | FACT | VERIFIED | `GameRules.asset:80-81`; `DodgeRoll.Sprint.cs:71` |
| BL-036: 105 packs in `Content/Monsters/Packs/`; `AreaDefinition.PackSizeMin/Max` gone | FACT | VERIFIED | 105 assets in 19 area folders; no `PackSizeMin` in `AreaDefinition.cs` |
| BL-036: per-area band changes (Silt Crossing 2–3 → 1–3 …) | FACT | UNCHECKED | bands are worked from pack lists at runtime |
| BL-035: `RareMaxMods` 4, `MagicMinMods`/`MagicMaxMods` 1, `MagicSize` 1, `RareSize` 1.1, `RareMovementSpeed` 0.1 | FACT | VERIFIED | `GameRules.asset:417-430` |
| BL-035/040/042/047: "74 PoE2 rows", rows rolled 24 → 31 → 36 → 41 | FACT | UNCHECKED | `MonsterModPool.cs` row status not counted reliably |
| BL-034: `UniqueLife` 29, `UniqueDamage` 0.65 | FACT | VERIFIED | `GameRules.asset:411-412` |
| BL-034: "Today's bosses on PoE2's unique rows" (the six bosses' lives at areas 1/8/12/15) | FACT | WRONG today | replaced by BL-048: no area ends in a boss |
| BL-033: tables' level-1 armour 3, evasion 24 | FACT | VERIFIED | `GameRules.asset:738-740`, `:839-840` |
| BL-032: monster accuracy 32 at level 1 | FACT | VERIFIED | `AccuracyByLevel` first value 32, `GameRules.asset:637-638` |
| BL-031: Zombie 4.0 / 10.5; Bloodsap Swarm 10.5 / 12.5 | FACT | VERIFIED | `Enemy_Zombie.asset:219-220`; Bloodsap Swarm asset `:154-155` |
| BL-030: route monsters 14–16 at level 1, 65–78 at 15 | FACT | VERIFIED | `Area_SiltCrossing.asset:39-40`, `Area_SealedGate.asset:47-48` |
| BL-029: roll 1.0 s; curve .2324 … .9818; run-out .2321 … 1.2777 | FACT | VERIFIED | `GameRules.asset:45-69` (its run-out cap, as the entry itself says, went with BL-039) |
| BL-028 / BL-001: each `Area_*.asset` `PackSizeMin` / `PackSizeMax` (5–7, PoE2's sizes by level) | FACT | WRONG today | those fields were removed by BL-036 (migration 70) |
| BL-001: `GameRules.Areas.PackSizeMin/Max` 6–9 | FACT | VERIFIED | `GameRules.asset:978-979` |
| BL-027: default notice range 10.5 m, give-up 1.5 × | FACT | VERIFIED | `AggroRules.cs:15`, `:19`; `EnemyDefinition.cs:324` |
| BL-026: `Skill_CinderWall.asset`, `Skill_Blight.asset` | FACT | VERIFIED | both exist |
| BL-025: PCG32 with 64-bit seeds | FACT | VERIFIED | `GameRandom.cs:1-21` |
| BL-023: `UniqueChance` 0.0033, item rules 1.17 | FACT | VERIFIED | `GameRules.asset:135`, `LootRules.cs:104`, `:32` |
| BL-023: "`LootRules.cs:101`" | FACT | WRONG (line) | the field is at `:104` |
| BL-020: heat window 3 s, cooling 20/s after 3 s; `MaximumHeat` 100; vent 3.0 s | FACT | VERIFIED | `GameRules.asset:251-254`; `Item_Cannon_1.asset:35-36` |
| BL-019: Cleave 80/106/122% · 8/11/15 at gems 1/4/6 | FACT | VERIFIED | `Skill_Cleave.asset` `DamageMultiplier` / `Cost` rows 1, 4, 6 |
| BL-019 / BL-018 / BL-017: "proposed, not built" / "not built" | FACT | WRONG | all built: Cleave's and Fireball's 40-row assets; `TreeAllowance` in GameRules and read by `CharacterStats.cs` / `ProgressionRules.cs` |
| BL-018: allowance 10% × 11 points then 5%, +2 at 10/12/25/28 | FACT | VERIFIED | `GameRules.asset:31-35` (`BonusPointLevels` hex 0a,0c,19,1c) |
| BL-017: Fireball gem 1 8–12, cost 10, 1.2 s, 7% | FACT | VERIFIED | `Skill_Fireball.asset:22-24`, `:502-503` |
| BL-016: Onslaught 20% attack/cast, 10% move, 4 s on kill | FACT | VERIFIED | `GameRules.asset:242-244`; `OnslaughtMigration.cs:63` |
| BL-012: Gorefeast requires 8, band 8–15, weight 100 | FACT | VERIFIED | `Unique_Gorefeast.asset:88-93` |
| BL-010: Hydraulic Legs armour 22 | FACT | VERIFIED | `Item_HydraulicLegs.asset:30` |
| BL-009: `item.cannon_1` 16–27 at 1.075 /s | FACT | WRONG today | `Item_Cannon_1.asset:22-26`: 8–14 at 1.4 /s (later BL-013 and the heat kit) |
| BL-008: Cannon Shot `EffectPoint` 0.80 | FACT | VERIFIED | `Skill_CannonShot.asset:513` |
| BL-007: `CrushReduction` 0.15, within 4 s | FACT | VERIFIED | `GameRules.asset:228-229` |
| BL-004: `DualWieldShare` gone; `BothWeapons`, −30% damage on Cleave | FACT | VERIFIED | only a comment names it (`ContentMigrations.cs:110`); `Skill_Cleave.asset:509-511` |
| BL-003 / BL-002: `CombatRules.CritChance`, `HitChance`, `MonsterHitChance` | FACT | VERIFIED | `CombatRules.cs:122`, `:167`, `:174` |
| Named reports and tests still present (`BalanceReports.md`, `LootReport.md`, `SkillSweep.md`, `DpsBench.md`, `SPEC-026/trees.py`, `y3kh/retunes.md`, `kw27_manifesto.md`, `SPEC-030_manifesto.md`, `z349/…`, `mtq2/…`, `Step4_loot_before.md`, `SPEC-047/fall.py`; `TheCommittedBalanceReportIsCurrent`, `ActOnesMainPathLevelsAtPathOfExilesPace`, `T19_ABaseHasTheDefencesItRolls`) | FACT | VERIFIED | all present (15 paths and 3 tests) |
| BL-005 / BL-006: 692 bases, 662 PoE2 lines; 928 affixes, 130 families | FACT | UNCHECKED | asset counts by kind not taken |
| Every "Measured effect" figure (report cells, kill counts, seeds, hashes) in all 61 entries | HIST | UNCHECKED | readings of reports at past commits; re-measuring needs Unity runs at those commits. Today's reports have moved since |
| Every "Hypothesis" calculation, apart from BL-045's | HIST | UNCHECKED | not re-derived |
| PoE2 baselines cited as `[P1]` Path of Building v0.23.1 file:line (dozens of entries) | FACT | UNCHECKED | PoB is not in the evidence set |
| Client readings (`PathOfExile.exe` addresses 0x141…, `OneRig.amd` clips, `keywordpopups` rows, `[P10]` 0.5.5.8 tables) | FACT | UNCHECKED | not matched against `Docs/Reference/PoE2/` |
| George's captures (`fall.mp4`, `run.mp4`) and quoted words | RULING | UNCHECKED | captures not available. Quotes spot-checked only through the D-rows below |

### 2c. Rulings

The page cites 56 D-numbers: D-120, 137, 138, 283, 284, 291, 293, 310, 315, 317–319, 355, 357, 359, 360, 402, 471,
515, 532, 588, 592, 659, 662, 680, 720–723, 732–736, 747, 748, 754–757, 759, 761–764, 769, 771, 774, 804, 810–814,
818, 832. I spot-read D-138, D-680, D-804 and D-810 in DECISIONS.md, and the page's use of each matches its text.

Of these, `_replaced_decisions.json` lists eight as replaced or amended:

| Cited | Where | Replaced or amended by |
|---|---|---|
| D-120 | BL-015 | D-291 (the page applies D-291 in the same entry) |
| D-138 (pacing gate ±2) | BL-028 | D-801 (the gate moved onto a stand-in route; par characters changed) |
| D-293 (bosses ×1) | BL-034 | D-755. The entry itself says so |
| D-532 (copy from the extract) | BL-045 | D-592, 593, 595, 597, 599, 614, 619, 690 |
| D-592 (source ranking) | BL-038 | D-614, 619, 803, 805 |
| D-680 (standing orders) | BL-053, BL-059, BL-061 | D-791, 803, 842, 845, 862, 893 |
| D-757 | BL-035 | D-803 |
| D-832 | BL-060 | D-690, D-817 |

### 2d. Old-studio process, history and to-dos (not facts about the game)

- Owner skill, templates and tuning workflow (header). "Standing orders", "pass", "manifesto", feature-review ids
  (FR-x-yy, BUG-nn), session letters, and four-letter task codes as process in nearly every entry.
- "George's verdict from play: pending" in about 40 entries. These are open to-dos written into a closed file, and so
  will never be updated here.
- Open questions named as task codes (`cx5d`, `hd2b`, `v4fj`, `n3wc`, `sna6`, `t5as`, `qba5`, `nwr5`, `n8w8`,
  `km9w`, `vq99`, `vg6x`, `dj89`, `da2q`, `p6sv`, `ukg7`, `qu5y`, `bc2q`). Their home is the board.
- Numbers repeated from GameRules and the maths pages (Prose.md 2.2: a number appears once). Why things were decided
  is repeated from D-records, whose home is decision records (Prose.md 1.10).
- Many entries are already replaced by later ones on the same page (BL-001 → BL-028 → BL-036; BL-009 → BL-013; BL-029 →
  BL-039/041; BL-034 → BL-048), so a reader landing on an old entry gets a superseded value.

## 3. Problems found

1. Today's state, wrong: 14 checked claims about the game are false now (15 with the header's owner, item 2). They are stale statuses ("not built" ×3), values replaced by
   later entries (cannon_1, area pack-size fields ×2, the bosses), line citations that have drifted (6), and one test
   that no longer exists.
2. The header names an owner (the skill) that the board's balance spec has replaced. The folder's README, its partner,
   names a script that does not exist (`Tools/studio/balance_log.py`).
3. The board will not import this page (balance spec 2.2 covers only the folder), but its generated index sends
   readers here (`board/balance.py:168`).
4. Eight cited decisions have since been replaced or amended (2c).
5. Most of the page cannot be checked from the evidence allowed. It is measured effects at past commits, PoB lines and
   client addresses.

## 4. Verdict: RETIRE (git keeps it, at 02bee0280)

Reasons:
- **It is the home of nothing in force.**
  - Numbers live in GameRules, the assets and the maths pages. Every "new" value I could check either matches those
    (51 rows) or has been replaced since.
  - Reasons live in the D-records.
  - George's open questions and play checks are board tasks.
- **It is closed, so it can only go further out of date.** Its pending verdicts and "not built" statuses cannot be
  corrected in place, and 15 of the claims I could check are already wrong today (in 11 of the 62 rows that got a
  VERIFIED or WRONG).
- **Its successor is the board's balance records.** BL-001..061 were never brought in, and bringing in unchecked
  history as records would go against "nothing is true because it is written down". Its value is audit history, and
  git holds that.

Before deleting it (it is cited widely):
- Change the index line in `board/balance.py:168` to name the commit (`git show 02bee0280:Docs/BalanceLog.md`), not
  the file.
- `Docs/CombatMaths.md` (35 lines), `Docs/SkillMaths.md` (16) and `Docs/ItemMaths.md` (10) cite `BL-0xx` ids. When
  those pages are rewritten, each citation becomes a D-number, or is dropped where the number now speaks for itself.
  Code comments and the old reviews and research pages under `Docs/Specs/*/reviews` and `Docs/Studio/` can keep
  dangling ids; they are history too.
- The folder's `README.md` is replaced by the board's generated index once George runs `board balance import`
  (spec 2.2, 3.3). Until then it is wrong about `Tools/studio/balance_log.py`.

Counts, by table row: VERIFIED 51, WRONG 11 (15 false claims), UNCHECKED 10 (each UNCHECKED row covers a class of statements: report readings, PoB
and client citations, and hypothesis workings; between them they are most of the page by volume).
