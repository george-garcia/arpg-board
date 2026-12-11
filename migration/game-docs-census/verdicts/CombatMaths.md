# Verdict: Docs/CombatMaths.md

- **Page:** `Docs/CombatMaths.md` at game-main 0606671e7 (10 Dec 2026)
- **Size:** 264 lines, 115 KB. Line 40 (the closed version history) is about 20 KB on its own, and §6 (the revision log) is 56 more rows. History makes up roughly 40% of the page.
- **Usage** (`_top_pages_census.json`): touched by 20 board sessions since 7 Dec; named by 174 files; 77 commits, the last on 10 Dec 2026 ("CombatMaths.md and PoE2's sources page carry no task ids"). No D-numbers. This is one of the most-read pages in the repo.
- **Purpose:** the one home for the game's combat, ailment, monster and progression numbers and formulas, with PoE2's value and source beside each one. `Docs/Prose.md` 1.4 names it as a maths page. It is read by every session that changes a combat number, by the specs, and by the reference chapters (`02-stats.md` defers to it for formulas).
- **Method:** I read every line of the page. I checked each claim against `GameRules.asset`, the code under `Assets/Game`, the tests and their golden file, the content assets, and the client readings under `Docs/Reference/PoE2/`. Path of Building's source is not among the evidence, so its file:line citations are UNCHECKED; its values are confirmed through the golden file where it holds them.
- **Counts** (statements claiming a fact): **VERIFIED 90 / WRONG 18 / UNCHECKED 13**. Also marked, and not counted: history 3, old-studio process 1, pending 1.

## Where each formula is computed (against `Docs/Reference/PoE2/player/02-stats.md`)

`02-stats.md` reads only the structure of stats. It says the formulas are Path of Building's to state and re-derives none (l.15, l.368).

- **Totals and outcomes are the server's.** On the client, an object's stats arrive as the server's totals (§9.4). The damage roll and the on-hit functions are the server's (§13, §15).
- **The client does keep calculators for virtual stats** (for example, `maximum_life` at 0x142210e40, §7.4), but they were not read for their formula.

So, row by row:

- **§1 (pools, crit, movement), §2 (hits and defences), §3 (ailments): Path of Building's formulas** for what the server computes. That is right under the rules in force (r-mbzf, r-mwp5, r-ukeh). None of them was checked against the client's code, and `02-stats.md` claims none was. Two exceptions:
  - **Evasion** is computed in the client too. The client predicts it with an entropy counter (`Game::DetermineEvasion`, `monsters/09-behaviour.md` §2). That contradicts the page's "PoE2: not modelled".
  - **Spell evasion:** the client's data has `can_evade_spells` on the spell-defence rows (`02-stats.md:139`).
- **§1's dodge-roll and sprint rows: client code** (executable addresses; `client-checks/huj6-…`, `player/01-character.md:94`).
- **§4's CLIENT rows (set-up, walk speed, action time, skills, reach) and Monster scale: client code and data**, read in the `monsters/` chapters, not in `02-stats.md`.
- **§4's monster-skill damage:** Path of Building's formula (`CalcTools.lua`) on the client's rows.
- **§7's constants: client data** (`gameconstants.datc64`, `Character.ot`, `Monster.ot`) or Path of Building's hand-entered numbers.
- **A side finding, not this page's error:** `02-stats.md:15` points to "`CombatMaths.md` §1 … row 'Increased and more'", but that row is in §2 (l.72).

## Checked statements

| Statement (short) | Kind | Status | Evidence |
|---|---|---|---|
| "The single versioned record … (Docs/Studio/STUDIO_PLAN.md §3 …)" (l.3) | file / process | WRONG | `Docs/Studio/STUDIO_PLAN.md` does not exist (removed in "Rework/remove old studio (#1228)"); the page has had no version since D-868 (l.38 says so itself) |
| "Owner: the `arpg-game-design` skill. No other skill or task edits these numbers" (l.4) | old-studio process | PROCESS | Ownership by a skill; not a fact about the game |
| Baseline PoE2 0.5 from Path of Building for PoE2 v0.23.1, "Decided by George, 26 Oct 2026" (l.7-9) | ruling D-108 | VERIFIED | Golden file `pob_golden_v0.23.1.json` is PoB v0.23.1 output. **D-108 is listed as replaced** (by D-592, then D-803: client first for data, PoB for formulas); the line cites the replaced ruling |
| `Tools/poe2/poe2_client.py`, `Tools/poe2/poe2_dat.py` read the client (l.13) | file | VERIFIED | both exist |
| "Its client readings are at build 0.5.5.10" (l.14) | fact | VERIFIED | `Docs/Reference/PoE2/player/02-stats.md:7`; §7 |
| A CLIENT row is "logged in `Docs/BalanceLog.md`" (l.15, again l.240) | file | WRONG | `BalanceLog.md` was closed at BL-061 (D-868); the later CLIENT rows (§4 action time, skills) are logged in `Docs/BalanceLog/BL-ga7n-…`, `BL-lj9lf-…` |
| "The golden test holds each CLIENT row … (`PathOfBuildingGoldenTests.ClientReadings`)" (l.15-16) | class / behaviour | WRONG | `ClientReadings` is an empty dictionary (`Assets/Tests/Core.Tests/PathOfBuildingGoldenTests.cs:158`) while §4 has five CLIENT rows (l.139, 141, 142, 143, 145) |
| The numbers live in `GameRules.asset`, fields `Section.Field` (l.18) | file | VERIFIED | `Assets/Game/Content/Config/GameRules.asset`: Progression, Combat, Ailments, Monsters, Areas sections |
| "Change them through content migrations (Docs/Engineering.md §2), and update this doc in the same commit" (l.19) | file / other home | VERIFIED | `Docs/Engineering.md` §2 "Data and content" exists. How data is changed is Engineering.md's (Prose.md 1.6): restated here |
| "Supersedes `Docs/FormulaAudit.md` … kept as history" (l.21) | file | WRONG | `Docs/FormulaAudit.md` does not exist (removed in #1228) |
| Golden file `Assets/Tests/Core.Tests/Golden/pob_golden_v0.23.1.json`, PoB in Docker (`Tools/pob-oracle/README.md`) (l.22-24) | file | VERIFIED | both exist |
| "35 constants" in the golden file (l.24) | number | WRONG | the golden file has 36 constant rows (`armour-factor` … `server-tick`); §7 (l.246) itself says 36 |
| "the six monster level tables" (l.24) | number | VERIFIED | six rows `monster-life/-damage/-accuracy/-evasion/-armour/-ailment-threshold`; each equals GameRules' 100-entry table exactly (compared all 600 values) |
| Golden file holds both hit-chance formulas, armour, ignite and shock chance, resistance with penetration, crit, conversion (l.24-25) | fact | VERIFIED | rows `player-hit-chance`, `monster-hit-chance`, `armour-reduction`, `ignite-chance`, `shock-chance`, `fire-resistance-penetration`, `spell-critical-strike`, `physical-to-cold-conversion` (71 rows in all) |
| "A row here marked MATCH whose field is in the golden file fails CI if it drifts" (l.25-26) | behaviour | UNCHECKED | golden rows name their GameRules field (`ours`) and `status` match/deviation; the Unity test run in CI was not executed here |
| Full baseline in `.claude/skills/arpg-game-design/references/combat-progression/poe2-baseline.md`; evidence `Docs/Studio/research/game-design/` (l.27-28) | file / old-studio process | VERIFIED | both exist; both are old-studio skill and research folders, not homes for game facts |
| "George accepted all nine proposals P1–P9 on 26 Oct 2026" … "the old backlog's Done, `Docs/Tasks/done/before-task-files.md`" (l.35-36) | ruling D-116 / file / history | WRONG | `Docs/Tasks/done/before-task-files.md` does not exist (removed in #1228); tasks-as-files is old-studio process |
| "Changes since 2 Dec 2026 are one file each in `Docs/BalanceLog/` (`BL-<task id>-<slug>.md`)" (l.38) | file / ruling D-868 | VERIFIED | `Docs/BalanceLog/` holds 5 such files and a README |
| Version history 5.56 … 5 (l.40-45, ~20 KB in one line) | history | HISTORY | closed by D-868; git and the balance log hold it. Not checked line by line (it is history, and its own later entries overrule earlier ones, e.g. 5.54 "no row is CLIENT" vs 5.55) |
| Life = 16 + 12 × level + 2 × Str; 28 at level 1, 50 with 11 Str | formula | VERIFIED | `ProgressionRules.cs:192`, `CharacterStats.cs:151`; `BaseMaxHealth` 28, `HealthPerLevel` 12, `LifePerStrength` 2 |
| Mana = 30 + 4 × level + 2 × Int; `BaseMaxMana` 34 | formula | VERIFIED | `ProgressionRules.cs:194`; GameRules 34 / 4 / 2 |
| Accuracy = 6 × level − 6 + 6 × Dex; `BaseAccuracy` 0 | formula | VERIFIED | `ProgressionRules.cs:196`, `CharacterStats.cs:153`; GameRules 0 / 6 / 6 |
| Attributes 11 / 11 / 7 for every character | number / ruling D-114 | VERIFIED | `StartingStrength` 11, `StartingDexterity` 11, `StartingIntelligence` 7 |
| "par loadouts assume Iron Warden 15/7/7, Flesh Reaver 7/15/7, Hybrid Conduit 7/7/15" | fact / ruling | WRONG | D-801 (23 Nov) made SPEC-029's bare builds the par characters for every report and kept the three old loadouts only in the proving ground (D-525 listed as replaced by D-801) |
| "Revisit with our own classes (Docs/PARKING_LOT.md)" | pending | PENDING | `Docs/PARKING_LOT.md` now says parked items moved to the board (Prose.md 1.7) |
| Requirement allowance floor(1.74 × level): 8 / 17 / 26 at 5 / 10 / 15 | formula / number | VERIFIED | `TreeAllowance.AttributesPerLevel` 1.74; floor(8.7, 17.4, 26.1) = 8, 17, 26 |
| Damage allowance: `DamagePerPoint` 0.10, `FullRatePoints` 11, `DamagePerPointAfter` 0.05, `BonusPointLevels` [10,12,25,28], `BonusPoints` 2; 110 / 145 / 170% at 10 / 15 / 20 | number / ruling D-359 | VERIFIED | GameRules values (BonusPointLevels decoded 10,12,25,28); points 11 / 18 / 23 give 110 / 145 / 170% |
| Mana regeneration 4% a second | number | VERIFIED | `ManaRegenShare` 0.04 |
| Life regeneration none | number | VERIFIED | `LifeRegenShare` 0 |
| Crit chance 5%, capped 100% | number | VERIFIED | `BaseCritChance` 0.05; `CombatRules.CritChance` clamps 0–1 (`CombatRules.cs:165-169`) |
| Crit damage ×2; increased and more scale only the bonus | formula | VERIFIED | `BaseCritMultiplier` 2; `CombatRules.cs:263-268` |
| Low life 35% | number | VERIFIED | `Combat.LowLifeShare` 0.35; golden `low-life` 0.35 |
| Movement: base × (1 − worn penalties, at most 90%) × (1 + increased) | formula | VERIFIED | `CharacterStats.cs:137`; `MaxMovementPenalty` 0.9 |
| Move speed 3.9 m/s (PoE2 3.7 m/s, DELIBERATE) | number | VERIFIED | `BaseMoveSpeed` 3.9 (PoB's 3.7 not checkable here) |
| Dodge roll "Game today": "5 m in 0.22 s … invulnerable … a 0.9 s cooldown (`DodgeRoll.cs:16-18, 46, 82`)" | number / file | WRONG | GameRules `DodgeRollDistance` 4.6, `DodgeRollDuration` 1, `DodgeRollCooldown` 0; `DodgeRoll.cs` is now the PoE2 roll (its header, l.9-19). The game column still shows the retired roll |
| Dodge roll PoE2 column: 4.6 m, 1.0 s, curve 0 … 1 at each tenth, avoid 52.85%, lock 80%, queue 400 ms / 100 ms / 160 units = 16 m | number | VERIFIED | GameRules: all 11 curve values equal, `DodgeRollAvoidShare` 0.5285, `DodgeRollLockShare` 0.8, `ActionQueueTime` 0.4, `DodgeRollQueueTime` 0.1, `ActionQueueRange` 16; client addresses 0x1e4efc5, 0x141ab602a in `Docs/Reference/PoE2/client-checks/huj6-…md:9,25` |
| Sprint "Game today": "none" | fact | WRONG | built: `Progression.Sprint*` in GameRules, `SprintRules`, `DodgeRoll.Sprint.cs`; the row's own status says BUILT |
| Sprint: +50% movement, 100 ms minimum, turn 150, stop 0.75 s, 200 ms linger, 3 s heavy stun, 0.8 s knockdown slide | number | VERIFIED | GameRules `SprintMoveSpeedIncrease` 0.5, `SprintMinimumTime` 0.1, `SprintTurnRate` 150, `SprintStopTime` 0.75, `SprintKnockdownLinger` 0.2, `Combat.PlayerHeavyStunDuration` 3, `SprintKnockdownSlideTime` 0.8; client `player/01-character.md:94` (100, 150, 50) |
| Onslaught 20% attack and cast speed, 10% movement | number | VERIFIED | `Combat.Onslaught*` 0.2 / 0.2 / 0.1; golden row `onslaught` |
| Increased summed once, more multiplied | formula | VERIFIED | `StatSheet.Evaluate` = (base + flat) × (1 + increased) × more (`02-stats.md` §14); tests named exist |
| Conversion once, Phys → Light → Cold → Fire → Chaos, scaled over 100% | formula | VERIFIED | `DamageCalculator.cs:15` |
| Gain as extra from each type after conversion | formula | UNCHECKED | code not read; the two named tests exist |
| Armour A / (A + 10 × hit) | formula | VERIFIED | `CombatRules.cs:225-230`; `ArmourFactor` 10; golden 10 |
| Physical reduction cap 90% player, 75% monster | number | VERIFIED | `MaxPhysicalReduction` 0.9, `MonsterMaxPhysicalReduction` 0.75; golden 90 / 75 |
| Physical reduction floor −100% | number | VERIFIED | `MinPhysicalReduction` −1; golden `physical-reduction-floor` 100 |
| Resistance 75% (hard 90%) / floor −200% | number / formula | VERIFIED | `MaxResist` 0.75, `ResistHardCap` 0.9, `MinResist` −2; `CombatRules.cs:236-262` |
| Penetration after the cap, never below 0, hits only | formula | VERIFIED | `HitResolver.cs:229, 252-253` |
| Exposure 20%, before the cap; magic −15%, rare −30%, unique −50% | number / formula | VERIFIED | `ExposureEffect` 0.2, `Magic/Rare/UniqueExposureReduction` 0.15 / 0.3 / 0.5; `CombatRules.cs:240` subtracts it before the cap |
| Resistance penalty 0, −10% an act, −60% endgame | number | VERIFIED | `ResistPenaltyByActsCompleted` 0 … 0.6; `CombatRules.cs:103-109` |
| Player hit chance 1.25 A / (A + 0.3 E), whole percents, 5–100% | formula / ruling D-118 | VERIFIED | `CombatRules.cs:121-127, 214-220`; `HitChanceScale` 1.25, `EvasionWeight` 0.3, `MinHitChance` 0.05 |
| Monster hit chance 1 − 0.95 E / (E + 4 A) | formula | VERIFIED | `CombatRules.cs:172-179`; `MonsterEvadeScale` 0.95, `MonsterAccuracyWeight` 4 |
| Accuracy at distance: none lost to 2 m, −90% at 9 m | number | VERIFIED | `AccuracyFalloffStart` 2, `End` 9, `Maximum` 0.9; `CombatRules.cs:202-210` |
| "measured centre to centre in 3D from the attacker (`Combat.cs:122`)" … the ground rule "not built" | behaviour / file | WRONG | built: `Combat.cs:176` measures with `CombatRules.AccuracyDistance` (`CombatRules.cs:188-199`: on the ground, to the target's edge, never below 0), D-626's rule |
| Spells: the player's always hit, monsters' can be evaded, ground never | behaviour / ruling D-117 | UNCHECKED | code not read; named tests exist; client `damagecalculationtypes.CanEvadeStat` `can_evade_spells` (`02-stats.md:139`) agrees in kind |
| Evasion entropy: PoE2 "not modelled" | fact | WRONG | PoE2's client predicts evasion with an entropy counter on 266 of 270 call sites (`Docs/Reference/PoE2/monsters/09-behaviour.md` §2, `monsters.md:98`); only PoB lacks it |
| Evasion entropy "DIFF: kept for now, not signed, George's open question of 17 Nov 2026" | ruling | WRONG | D-801 (23 Nov 2026) signed it as the game's own; `monsters-ledger.md` L-059 records the same |
| Block max 50%, every hit, no dual-wield block | number | VERIFIED | `MaxBlockChance` 0.5, `DualWieldBlockChance` 0; `HitResolver.cs:186` |
| Chaos removes double energy shield | formula | VERIFIED | `ChaosEnergyShieldMultiplier` 2; `HitResolver.cs:154, 281` |
| ES recharge 12.5%/s after 4 s | number | VERIFIED | `EnergyShieldRecharge` 0.125, `EnergyShieldDelay` 4; golden |
| Leech 2%/s an instance, ≤10% an instance, ≤20%/s (ES 10%) | number | VERIFIED | `LeechRatePerHit` 0.02, `MaxLeechPerHit` 0.1, `MaxLeechRate` 0.2, `MaxEnergyShieldLeechRate` 0.1 |
| Leech of physical damage (`Leech.cs`; `Combat.cs:181-182`) | formula / file | WRONG | the rule is in `Leech.cs:33-53`, but `Combat.cs:181-182` is the hit resolution; the leech call is `Combat.cs:197, 340-345` |
| Damage over time ticks every 0.5 s; PoE2 server tick 0.033 s | number | VERIFIED | `IgniteTickInterval` 0.5; golden `server-tick` 0.033 (entered by hand in PoB) |
| Damage over time ticks "DIFF: … not signed, George's open question" | ruling | WRONG | signed as the game's own by D-801 |
| Monster ailment threshold: per-level table | number | VERIFIED | `MonsterThresholdByLevel` equals golden `monster-ailment-threshold`, all 100 levels |
| Player threshold 50% of life | number | VERIFIED | `PlayerThresholdShareOfLife` 0.5; golden 0.5 |
| Ignite chance 20 × D / T | formula | VERIFIED | `IgniteChancePerThreshold` 0.2; golden 20 |
| Ignite 20%/s for 4 s | number | VERIFIED | GameRules 0.2 / 4; golden |
| Shock chance 25 × D / T | formula | VERIFIED | `ShockChancePerThreshold` 0.25; golden 25 |
| Bleed and poison chance: flat lines × inc × more, no floor | formula | UNCHECKED | `Ailments.cs:242` `ChanceFromLine` exists; its body was not read |
| Shock 20%, 8 s monsters, 4 s player | number | VERIFIED | GameRules; golden |
| Chill 100 × D / T, 30–50%, 8 s / 2 s; uniques −50% slow | formula / number | VERIFIED | `Ailments.cs:371`; `ChillPerThreshold` 1, `ChillMinimum` 0.3, `ChillMaximum` 0.5, durations 8 / 2, `UniqueSlowReduction` 0.5 |
| Freeze 1.05 × D / T; 4 s / 2 s; ×6 for 14 s; drain after 8 s at 5%/s (player 2 s, 50%/s); uniques ×6 | formula / number | VERIFIED | `Ailments.cs:387`; `FreezeBuildupPerThreshold` 1.05, `FreezeDuration` 4/2, `FreezeThresholdAfterFreeze` 6, `FreezeProtection` 14, `FreezeDecay*` 8 / 0.05 / 2 / 0.5, `UniqueFreezeThreshold` 6; golden marks 2.1 a `deviation` (P7) |
| Freeze stat fix "built so 6 Dec 2026 (`rpg-ned`, BL-rpg-ned …)" | file / task id | VERIFIED | `Docs/BalanceLog/BL-rpg-ned-freeze-chance-counted-once.md` exists; a task id on a hand-written page (Prose.md 2.7) |
| Crits and ailments: the ailment starts from the crit hit | formula | UNCHECKED | code not read; test name exists |
| Bleed 15%/s for 5 s, ×2 moving, never extra on the player | number | VERIFIED | GameRules 0.15 / 5 / 2, `PlayerBleedsMoreWhileMoving` 0 |
| Poison 20%/s for 2 s, one active | number | VERIFIED | GameRules 0.2 / 2, `MaxPoisonStacks` 1 |
| Ignite and bleed: strongest acts, 30 kept waiting | number | VERIFIED | `MaxStoredIgnitesAndBleeds` 30 |
| Ignite and bleed stacking "DIFF: … not signed, George's open question" | ruling | WRONG | signed as the game's own by D-801 |
| Monsters' ailments as strong as the player's | number | VERIFIED | `MonsterIgniteDamage`, `MonsterBleedDamage`, `MonsterPoisonDamage` 1 |
| Crushed: 15, for 4 s, floor −100% | number | VERIFIED | `CrushReduction` 0.15, `CrushDuration` 4, `MinPhysicalReduction` −1 |
| Stun damage: increased Stun Damage multiplies the stun damage (DELIBERATE) | formula | UNCHECKED | code not read; test name exists |
| Chain chance test `T16_EachProjectileRollsOnceToChainOnce` | test name | WRONG | the test is `ItemBaseTests.EachProjectileRollsOnceToChainOnce` (`ItemBaseTests.cs:649`), no `T16_` |
| Stun: PoE1 chance-to-stun, 9 fields (kept) | number / ruling D-111 | VERIFIED | nine `Stun*` fields in `Ailments` (StunDuration … StunAvoidWithEnergyShield) |
| Monster scaling ×8.93 life, ×3.08 damage, ×3.22 accuracy, ×18 armour, ×5 evasion at 15; level-1 life 15, blow 9.16, armour 3, evasion 24, accuracy 32 | number | VERIFIED | 134/15, 28.23/9.16, 103/32, 54/3, 120/24 from GameRules tables, which equal the golden tables |
| 0.2.0b cut held by the life table, the separate multiplier removed | number / ruling D-291 | VERIFIED | `LifeByLevel` equals golden `monster-life`; no separate multiplier field in GameRules |
| Magic / rare life ×2.48 / ×8, unique ×29 | number | VERIFIED | `MagicLife` 2.48, `RareLife` 8, `UniqueLife` 29 |
| Magic / rare / unique XP ×3.5 / ×5 / ×8.5 | number | VERIFIED | `MagicXp`, `RareXp`, `UniqueXp` |
| Unique damage ×0.65 | number / ruling D-755 | VERIFIED | `Monsters.UniqueDamage` 0.65 (D-293 replaced by D-755: correctly cited as "over his earlier ×1") |
| Notice range default 10.5 m; give up beyond the larger range × 1.5 | number / formula / ruling D-732 | VERIFIED | `AggroRules.cs` (`PoE2AggroRange` 10.5, `LeashFactor` 1.5, `GiveUpRange`); `EnemyDefinition.cs:324-326` |
| Pack size bands by area level: 1–3 at 1 … 3–5 at 14 and 15 (15 levels) | number | VERIFIED | all 15 equal `PackSizeContentTests.cs` PoE2 table (test asserts the content; not run here) |
| 105 packs over 19 areas | number | VERIFIED | 105 `Pack_*.asset`; 19 `Area_*` with packs |
| Pack rarity chances "`MagicPackChance` 0.12, `RarePackChance` 0.03" | number | WRONG | 0.12 / 0.03 is only `AreaDefinition`'s default; the areas hold 0.12/0.03 (7), 0.18/0.05 (4), 0.22/0.08 (7) and 0.12/0 (Silt Crossing); `GameRules.Monsters` falls back to 0.22 / 0.08 |
| Monsters per area: 14–16 at 1 … 65–78 at 15; towns none | number | VERIFIED | all 15 bands equal `Area_*.RouteMonstersMin/Max`; Mourning Quay 0–0 |
| Monster mod pool: 74 rows (40 prefix, 34 suffix), 41 roll, 29 not built, 3 excluded, Hinder Aura undecided, 7 past level 20 | number | VERIFIED | `MonsterModPool.cs` rows counted: Rolls 41, NotBuilt 29, Excluded 3, Undecided 1; 7 not-built rows above level 20 |
| Mods: magic 1, rare 2–4; limits 1 and 1, 3 and 3 | number | VERIFIED | `MagicMin/MaxMods` 1/1, `RareMin/MaxMods` 2/4, prefix/suffix limits 1/1/3/3 |
| Monster crit 5%, +30% bonus; Extra Crits +300%; 0 on the Bloated Miller | number | VERIFIED | `Monsters.CritChance` 0.05, `CritBonus` 0.3; `Monsters.cs:279-283`; pool `critical_strike_chance_+%` 300 (`MonsterModPool.cs:459`); `Monsters.cs:277` |
| Ground mods: 10 s, 1 s telegraph, 2 m nova, 6 s ground, 13–20 / 12–18 / 8–25, trails 2 m each 2 m, 3 s / 4 s, 220, 518, 775 a minute, 30% slow and shock | number | VERIFIED | `Monsters.Ground`: every field matches (3.667, 8.633, 12.917 a second = 220, 518, 775 a minute) |
| Auras: ES 30%, resist +35%, phys 40%, haste 25/25, radius 5 m; Prevents Recovery 50% within 4.2 m | number | VERIFIED | pool rows (`MonsterModPool.cs`), buff templates `AuraRadius` 50 and 42 |
| Pulses and debuff auras: Temporal Bubble 3.2 m ×0.75, 0.6, −60%; Siphon 3.6 m, 3 charges every 3 s; Invulnerability 5 m, 5 s every 12 s; Heals 5.5% for 4 s every 8 s, 1 s telegraph, hero at 40%; Enrage 5 s every 10 s, 30 / 25 / 33% | number | VERIFIED | pool rows (Temporal `action_speed_-%` 25, `debuff_time_passed_+%` −40, `base_cooldown_speed_+%` −60; pulse and enrage structs), templates 32 and 36, `MonsterAura.cs:28` |
| Rare ×1.1 size, +10% movement; magic ×1 | number | VERIFIED | `RareSize` 1.1, `RareMovementSpeed` 0.1, `MagicSize` 1 |
| Monster set-up in the client's order; the Bloated Miller's 250% accuracy | formula / number | UNCHECKED | `MonsterSetup` exists; the 250% appears in `MonsterVarietyContentTests.cs:25`; the order against `monsters/01-varieties.md` "The steps" was not re-read |
| 0.1 m a grid unit; rendering takes a world unit as 1 cm | number / ruling (P-01) | VERIFIED | `Monsters.MetresPerGridUnit` 0.1; `PoE2Units.cs:15` `Metre` 0.01, `:65` `GridLength` |
| Walk speed = `MovementSpeed` × 0.1 m × scale where `_84` (`MonsterSetup.WalkSpeed`, `MonsterVariation.WalkMultiplier`) | formula | VERIFIED | `MonsterSetup.cs:102`, `MonsterVariation.cs:55`; client `_84` reading in `monsters-columns.csv:1080` |
| Monster action time m = 1 / max(0.01, …) (`MonsterActionRules`, `ActionClock`) | formula | UNCHECKED | both classes exist (`MonsterActions.cs:332, 367`); the formula body was not read |
| Monster spell damage 3.885209 × …, attack × (1 + BaseMultiplier / 10,000); SpookyGhost 10–29 at 1, skeleton fire 15–22 at 8 | formula / number | VERIFIED | `MonsterSkills.cs:159, 191`; `MonsterSkillRulesTests.cs:18-19` |
| Monster scale limit +200% | number | VERIFIED | `ActorScaleLimitPercent` 200 |
| Melee reach edge to edge; `HeroObjectSize` 0; 0.8 m for the zombie | number | VERIFIED | `HeroObjectSize` 0; `MonsterSetupTests.cs:131-139` (Drowned 0.7–0.8 m) |
| Melee reach 1.9 m for the Iron Spearman | number | UNCHECKED | its variety row was not read |
| Monster XP % = nearest variety's life multiplier; bosses 2.0–3.0 | number | UNCHECKED | 28 `Enemy_*` assets not compared with variety rows |
| XP to next level: PoE's table, 99 steps | number | VERIFIED | `XpToNextLevel` decodes to 99 entries (525, 1,235, … 317,515,914). "the same as poe2db 0.5": not checkable here |
| Base XP 17 at 1, 120 at 10, 308 at 15, 100,000 from 80 | number | VERIFIED | `BaseXpByLevel` decoded: 17, 120, 308; 100,000 from index 79 |
| Level penalty: safe zone 3 + L/16; ((L+5)/(L+5+d^2.5))^1.5 | formula | VERIFIED | `KillExperience.cs:62-71`; `XpSafeZone` 3, `XpSafeZoneLevelsPerStep` 16 |
| XP above area 70; shares from 95 | formula | VERIFIED | `KillExperience.cs:46-53`; `XpPenaltyFreeAreaLevel` 70, `HighLevelXpShare` 0.935 … 0.6 |
| Death penalty: game today "none (revive at the area entrance)"; DECIDED PoE2's campaign rule, "spec SPEC-005 to write" | behaviour / ruling D-131 / pending | UNCHECKED | respawn code not read; "to write" is a pending to-do |
| Flask charges per kill 0.5 / 2 / 10 / 40 at power 1 | formula / number | VERIFIED | `FlaskChargesPerPower` 0.5 + 0.5 / 1.5 / 1.5; `MagicPower` 2, `RarePower` 5, `UniquePower` 20 |
| Life flask 50 over 3 s, 10 of 60 | number | VERIFIED | `Item_Life_Flask_1.asset`: 50, 3, 60, 10 |
| Mana flask 50 over 2 s, 10 of 60 | number | VERIFIED | `Item_Mana_Flask_1.asset`: 50, 2, 60, 10 |
| Levelling model's default area 6–9 | number | VERIFIED | `Areas.PackSizeMin` 6, `PackSizeMax` 9 |
| §5: "step 4 applies PoE2's 0.2.0b cut in its full shape … as its own per-level multiplier" | ruling D-120 | WRONG | **D-120 is listed as replaced by D-291**: the cut is held once in the life table, no separate multiplier (§4's own row says so) |
| §5: P1–P9 table and the pacing-gate history ("since 16 Nov…", "since 5.53 … one cell … held … George's open question") | history / pending | HISTORY | re-baseline proposals all landed in Oct–Nov; their record is D-116 and git |
| §6 Revision log (5.56 back to 1, 56 rows) | history | HISTORY | closed by D-868; duplicates l.40 in a second form |
| §7: 36 constants, 27 PoB fills from the client, 9 by hand | number | VERIFIED | 36 constant rows in the golden file; the table's rows add to 15 + 7 + 3 + 2 + 7 + 2 = 36 |
| §7: PoB column values (0.2, 4, 0.15, 5, 0.2, 2, 0.95; 0.9, 0.9, 0.125; 0.75, 0.75; 10, −1, −2, 2, 9, 0.02, 0.033; 4, 0.35) | number | VERIFIED | golden file and GameRules agree on every one |
| §7: client values at 0.5.5.10 (`gameconstants.datc64` keys, `Character.ot`, `Monster.ot`) | number | UNCHECKED | not in the committed client readings under `Docs/Reference/PoE2/` that I could find; its source is the old-studio script `V_client_constants.py`/`.txt` |
| §7: "`ClientReadings` is empty" | class | VERIFIED | `PathOfBuildingGoldenTests.cs:158` |
| Path of Building file:line citations throughout (`CalcSetup.lua:671`, `Misc.lua:…`, `Data.lua:…`, about 80) | file | UNCHECKED | PoB's source is not among the evidence; the golden file confirms the values, not the line numbers |

Rows checked in long tables:

- All 15 route-monster bands and all 15 pack-size bands.
- All 600 values of the six level tables.
- All 74 monster-mod pool rows, by state.
- All 11 values of the dodge-roll curve.
- All 22 ground-mod fields.
- All 36 golden constants (PoB column).
- Every named test in the Tests columns: 138 names, 137 found.
- 66 named files and paths: 3 are missing (`STUDIO_PLAN.md`, `FormulaAudit.md`, `before-task-files.md`); the rest are client file names outside the repo.

## Problems found

1. **Stale rows that say the opposite of the game.**
   - **Dodge roll** (game column still describes the retired 5 m / 0.22 s roll with a 0.9 s cooldown).
   - **Sprint** (game column says "none"; it is built).
   - **Accuracy at distance** (says centre to centre in 3D at `Combat.cs:122` and "not built"; it is built on the ground, to the edge, at `Combat.cs:176`).
   - **Pack rarity's monster** (gives one pair of chances; the areas hold four different pairs).
2. **Rulings cited after they were replaced or settled.**
   - **Evasion entropy, damage-over-time ticks, ignite and bleed stacking** read "DIFF: … not signed, George's open question of 17 Nov 2026". D-801 (23 Nov) signed all three as the game's own.
   - **Par loadouts** (§1 Attributes) follow D-525; D-801 replaced it.
   - **§5's "the 0.2.0b cut … as its own per-level multiplier"** is D-120; D-291 replaced it, and §4 contradicts it.
   - **The head's baseline line** is D-108; D-592 and D-803 replaced it. The next bullet in the page does name the current source order.
3. **The CLIENT mechanism is described wrongly.**
   - The head says each CLIENT row is held in `PathOfBuildingGoldenTests.ClientReadings` and logged in `Docs/BalanceLog.md`.
   - In fact, `ClientReadings` is empty, while §4 has five CLIENT rows. `BalanceLog.md` is closed; the entries are in `Docs/BalanceLog/`.
4. **A false fact about PoE2:** "Evasion entropy: PoE2 not modelled". The client reading shows PoE2 uses entropy on 266 of 270 hit call sites.
5. **Dead references:**
   - `Docs/Studio/STUDIO_PLAN.md`, `Docs/FormulaAudit.md`, `Docs/Tasks/done/before-task-files.md` (all removed in #1228).
   - `Docs/PARKING_LOT.md` (now a pointer to the board).
   - Wrong citations: `Combat.cs:181-182` for leech, the `T16_` test name, and "35 constants" (it is 36).
6. **Old-studio process and ids all through the page**, against `Docs/Prose.md` 2.7 (no task ids, no retired-tool ids):
   - Process: "Owner: the `arpg-game-design` skill", sessions A/C/D, "the producer's session", "standing orders", tasks as files.
   - Old-studio ids: SPEC question labels (Q1 (a), X1–X32, B3, B10, C4, C20, EP3), ledger ids (L-099 … L-114, P-01, P-14, P-18), research-track letters.
   - Task ids: `rpg-ned`, `BL-ga7n`, `BL-lj9lf`.
   - Skill references: `ailments.md` "in the skill", `poe2-baseline.md`.
7. **History in the home for facts.**
   - Line 40 (a 20 KB version history), §6 (56 revision rows), §5 (proposals accepted in October), and "was …" clauses inside nearly every §4 row (e.g. "Supersedes 5.30's plain mean", "(was 5.19 m …)").
   - D-868 closed the version history; git and `Docs/BalanceLog/` hold it.
8. **George's rulings and their quotes in the cells** ("5, keep", "3, keep 16m", "1 keep. 2 keep", "as recommended"). Under `Docs/Prose.md` 1.8, 1.10 and 2.3, rulings and decisions are records on the board. The page should state the number and its source, and leave out the conversation that settled it.
9. **Pending to-dos left in a facts page:**
   - "spec SPEC-005 to write"
   - "Revisit with our own classes"
   - "the act-boss bonus not built"
   - "the skill sweep arena's rare rows to be re-run as work of their own"
   - "held for George" on the pacing cell
   - "no red flash until the encounters domain"
10. **Statements whose home is elsewhere:**
    - How content migrations are done (Engineering.md).
    - What the reports read and the pacing-gate results (generated `Docs/Balance/` reports).
    - The full PoE2 client addresses for the dodge roll and sprint (`Docs/Reference/PoE2/`).

## Verdict: REWRITE

**Keep its purpose.** The page is the one home `Docs/Prose.md` 1.4 gives to combat numbers and formulas, and it is heavily used (174 pointers, 20 sessions). The core is sound: 90 of the 121 factual claims checked are right. Every GameRules number and the six PoE2 level tables match the golden Path of Building output exactly.

**It is not fit to keep as is.** 18 claims are wrong, among them four rows whose "game today" column describes the game of a month ago, and three rows that report George's open questions as unanswered when D-801 answered them. Much of the rest is history, old-studio process and ids that the repo's own prose rules forbid.

What the rewrite must do:

1. **Fix the 18 WRONG rows** listed in the table:
   - Dodge roll, Sprint and Accuracy at distance: give the game as built.
   - The three D-801 rows: mark them DELIBERATE (the game's own), with the reason.
   - Evasion entropy: say PoE2's client uses entropy too (`monsters/09-behaviour.md` §2), and that ours differs in its seed and its unit (ledger L-059).
   - Pack chances: per area, or name `Area_*.MagicPackChance/RarePackChance`.
   - Par loadouts: SPEC-029's bare builds.
   - 35 → 36.
   - The leech and chain-test citations.
   - §5's cut line.
   - The head's CLIENT mechanism, to match what `ClientReadings` and `Docs/BalanceLog/` actually do.
   - The dead paths.
2. **Drop all history:** line 40, §5, §6, and every "was …" or "since 5.xx" clause in the cells. git and `Docs/BalanceLog/` hold it.
3. **Drop the old-studio process and ids:**
   - The skill owner, sessions, producer and standing orders.
   - Task ids, SPEC question letters, ledger ids, and pointers into `.claude/skills/` and `Docs/Studio/`.
   - In their place, name the spec or reference chapter by path.
4. **Move George's rulings and quotes to board decision or rule records.** Leave the status word (MATCH, DELIBERATE, CLIENT, DECIDED) and one reason in the cell.
5. **Move the pending to-dos to board tasks.**
6. **Give each row one source column that says where PoE2 computes it** (Path of Building formula, client data, client code, or the server's), as `02-stats.md` and the monster chapters establish.
7. **Leave the long client-address evidence in `Docs/Reference/PoE2/`** and link to it.
8. **Keep a single "Game" column read from GameRules and code**, plus the field and test columns. The prose rules (2.2) already make GameRules the number's home, so where a cell restates a GameRules value, point at the field instead.

A **SPLIT** of §4 (monsters) into its own maths page is worth considering once the rewrite has removed the history: §4 alone is about 35 KB of the page. It is not required by any rule in force, so I don't recommend it as part of this verdict.
