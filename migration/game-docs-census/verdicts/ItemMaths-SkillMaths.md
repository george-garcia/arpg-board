# Census verdicts: Docs/ItemMaths.md and Docs/SkillMaths.md

Read at game-main `0606671e7` (10 Dec 2026), read-only. Evidence used: Assets/ (code, content, GameRules.asset, tests);
Docs/Reference/PoE2/ (client readings, 0.5.5.10); DECISIONS.md with _replaced_decisions.json; _direction_rules_in_force.txt;
Docs/Prose.md. **Not available:** Path of Building for PoE2's source. Every "`*.lua:NN`" citation in both pages is
therefore UNCHECKED, and I checked no PoB line number.

Status words: VERIFIED / WRONG / UNCHECKED are counted. PROCESS (old-studio process), HISTORY, PENDING (to-do or open
question) and RULING-REPLACED mark statements that are not facts about the game, and are not counted.

---

## Page 1: Docs/ItemMaths.md

- **Lines:** 171 (52,331 chars). About 21.7 K chars (41%) are the version paragraph (line 30) and the §10 revision log (33 rows).
- **Usage:** 14 board sessions since 7 Dec; 67 files point at it; 42 commits, last 10 Dec. AGENTS.md row 2.5 names it the
  home of "Items, affixes, drops, crafting". Prose.md 1.4 makes it the one home of item numbers. The test
  `SaveCompatibilityTests.TheItemRulesVersionIsTheOneItemMathsStates` regex-reads its `**Version:**` line against
  `LootRules.ItemRulesVersion`.
- **Purpose:** the item counterpart of CombatMaths. Each item rule (bases, requirements, affixes, loot, flasks, uniques,
  currency, identity, ceiling) appears with its PoE2 baseline, its status, where it lives in code or data, and its tests.
  Its readers are game-design and engineering sessions working on items and loot.

### Checked statements (80 rows; 52 VERIFIED, 9 WRONG, 10 UNCHECKED)

| # | § | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|---|
| 1 | Head | "Docs/Studio/STUDIO_PLAN.md §3: numbers live in one maths doc" | path | **WRONG** | No such file in game-main (Docs/Studio/STUDIO_PLAN.md missing). The rule it stands for is now Prose.md 1.4. |
| 2 | Head | Owner: the `arpg-game-design` skill; "No other skill or task edits these numbers" | process | **PROCESS** | Old-studio roster/skill ownership. Prose.md 1.4 makes the page the home of the facts, not any role's property. |
| 3 | Head | Baseline PoE2 0.5 from Path of Building for PoE2 v0.23.1, re-checked 29 Oct | source | **UNCHECKED** | No Path of Building checkout on this machine. In line with rules r-mbzf / r-y8c3. |
| 4 | Head | "Item drop tables (affix and currency weights, unique and base weights) come from PoE1 (George, 28 Oct)" | ruling D-183 | **WRONG** | D-183 is replaced in part by D-403: currency weights are PoE2's measured mix (Currency_*.asset CurrencyWeight 54/78/17/14/2 = 2 × 27/39/8.5/7/1). The page cites the replaced rule. |
| 5 | Head | `.claude/skills/arpg-game-design/references/itemization/poe2-item-baseline.md`, research folder `Docs/Studio/research/game-design/itemization/` | path | **VERIFIED** | Both exist. Both are old-studio skill and research material, though. |
| 6 | Head | Client read with `Tools/poe2/poe2_client.py`, `Tools/poe2/poe2_dat.py`; readings at build 0.5.5.10 | path/fact | **VERIFIED** | Both tools exist. The client check dg3t names 0.5.5.10. |
| 7 | Head | "A client value that wins ... logged in `Docs/BalanceLog.md`" | path | **WRONG** | Docs/BalanceLog.md says "This file is closed at BL-061 (2 Dec 2026)". Entries now go in `Docs/BalanceLog/` (6 files). |
| 8 | Head | Numbers live in GameRules.asset (`Loot`, `Vendor`), `Content/Items/`, `Core/Items/` | path | **VERIFIED** | GameRules.asset:120-157. Both folders exist. |
| 9 | Head | "Change them through content migrations (Docs/Engineering.md §2)" | path | **VERIFIED** | The file exists. This is a how-to-build statement, and its home is Engineering.md (Prose.md 1.6). |
| 10 | Head | "Nothing here changes item code or content until the producer logs George's sign-off of session A" | process | **PROCESS** | Old-studio gate. Stale: every row has since been built. |
| 11 | Head | **Version:** 1.17 | fact | **VERIFIED** | LootRules.cs `ItemRulesVersion = "1.17"`. The test `SaveCompatibilityTests.TheItemRulesVersionIsTheOneItemMathsStates` reads this line with a regex, so the page is a test input. |
| 12 | Head | Version paragraph 1.0 to 1.17.1 (about 9 KB, one paragraph) | history | **HISTORY** | The same history the §10 log carries. Git holds it. |
| 13 | §1 | Five weapon classes; axe, staff, claw, dagger parked at drop weight 0 (D12) | fact, D-203 | **VERIFIED** | Weapons/: sword 27, mace 27, bow 26, cannon 26 and wand 11 bases weighted; axe 6, staff 6 and claw 6 at DropWeight 0; no dagger base exists. |
| 14 | §1 | "Game today" column (38 weapon assets, armour 60→520, 6 bases a class, ...) | history | **HISTORY** | Labelled "Game today is before it" in every BUILT row, so the column header is false: it shows the game of 28 Oct, not today's (today: 135 weapon assets). |
| 15 | §1 | PoE2's density: 662 line bases, 84 in Act I (SPEC-007) | fact, D-213 | **VERIFIED** | 691 bases that are not flasks, belts or currency, of which 662 have a `Line` and 84 have a `Line` with DropLevel ≤ 15. |
| 16 | §1 | Body line: armour 37.2 + 7.055 L, evasion 23.0 + 6.59 L, ES 26.3 + 1.713 L | fact, D-192 | **VERIFIED** | At L65: Crown Plate armour 496, Crown Leathers evasion 451, Crown Robe ES 138 (the formulas give 495.8, 451.4, 137.6). |
| 17 | §1 | Slot factors helmet 0.655, boots 0.492, gloves 0.327 | fact, D-192 | **VERIFIED** | At L65: Crown Helm 325, Crownplate Greaves 244, Crownplate Gauntlets 162, against 496. |
| 18 | §1 | Hybrids 55% of each | fact, D-192 | **VERIFIED** | Crown Brigandine II 273/248; Crown Hauberk 273/76 (0.55 of 496/451/138). |
| 19 | §1 | Weapon DPS lines (1H sword 11.7 + 1.11 L, 2H sword, mace, bow) | fact (PoB) | **UNCHECKED** | The PoB fit can't be checked without PoB. The game's 1H swords sit near it but not on it (Rebar Longsword L21: 42.4 DPS, against 35.0). |
| 20 | §1 | Wands: no damage stats; their skill is their basic attack | fact, C2 | **VERIFIED** | Item_SparkWand: PhysicalMin/Max 0; `BasicAttack` field set. |
| 21 | §1 | Arm cannon 1.4 shots a second; reload 3.0 s at the reference base | fact | **VERIFIED** | 16 of 26 cannons have AttacksPerSecond 1.4 (the rest 1.356 to 1.487); ReloadTime 3. |
| 22 | §1 | Arm cannon heat gauge "DECIDED ... not built" (SPEC-022) | fact | **WRONG** | Built: cannons have `MaximumHeat: 100`, Core/Items has HeatGauge.cs and the rest of the Heat*.cs files, GameRules has `Heat` (3/3/20), and StatId.cs:191 reads "Unused since the cartridge became the heat gauge". |
| 23 | §1 | Arm cannon row's chain of earlier rulings (2.0 s, then 0.93 s, flat ladders ×2.75, then ×0.79, +2 rounds, revolver cartridge) | history | **HISTORY** | Four superseded states of one rule (D-205..D-209, then BL-009, BL-013, SPEC-022) in one cell. Only the last stands. |
| 24 | §1 | Campaign armour has no implicits | fact, D-214 | **VERIFIED** | 0 of 95 chests at L≤60 have BaseModifiers. |
| 25 | §1 | Movement penalty body 5/4/3%, tower 3%, targe 1.5%; `ItemData.MovementPenalty` | fact, D-215 | **VERIFIED** | Asset values 0.05/0.04/0.03/0.015; GameRules `MaxMovementPenalty` 0.9. |
| 26 | §1 | Sockets and runes on hold; "the crafting system may be redesigned ..., `Docs/PARKING_LOT.md`" | ruling D-405/D-416; path | **WRONG** | The hold matches D-416. The pointer is dead: PARKING_LOT.md says parked lines are now board tasks. |
| 27 | §1 | Runes proposal: 11 Lesser runes, 0.00171 × (1 + quantity), Act I 1.12 / 2.88, Q1 and Q6 open | pending | **PENDING** | On-hold spec content and open questions. Their home is the board (Prose.md 1.7/1.8). |
| 28 | §1 | Worked row: 37.2 + 7.055 × 65 = 495.8 → 496 | fact | **VERIFIED** | Crown Plate (L65) Armour 496. |
| 29 | §2 | Level requirement max(base, floor(0.8 × highest affix level)); base = drop level above 4 | fact, D-197 | **VERIFIED** | ItemRequirements.cs:38; ItemTypes.LevelForDrop (> 4). |
| 30 | §2 | Before the tree, each attribute counts floor(1.74 × level) toward requirements | fact | **VERIFIED** | GameRules `TreeAllowance.AttributesPerLevel: 1.74`. |
| 31 | §2 | Attribute lines weapons 4 + 1.70 L, body ≈ 4 + 1.51 L, ... | fact (PoB) | **UNCHECKED** | Not checked against the base assets' requirements. |
| 32 | §3 | Ladder: PoE2's tiers per line, item levels 1–82; 1,625 rows | fact, D-193 | **UNCHECKED** | Comes from a research CSV and PoB, not re-derived here. |
| 33 | §3 | Test `TiersClimbWithoutOverlapAndUnlockByItemLevel` | test | **WRONG** | No such test under Assets/Tests. |
| 34 | §3 | Growth row: lives in `AffixTiering` | path | **WRONG** | AffixTiering is retired (no file). The page's own 1.8 entry says so. |
| 35 | §3 | Tier weights: PoE1's, 2H % phys top tier 2.3% at il 60, 1.1% at 82 | fact, D-194 | **UNCHECKED** | Not recomputed from the pools. |
| 36 | §3 | Magic room 1 + 1, one or two affixes at 50% | fact, D-198 | **VERIFIED** | LootRules `MagicPrefixes = 1`, `MagicTwoAffixChance 0.5` (GameRules). |
| 37 | §3 | Rare room 3 + 3 | fact, D-198 | **VERIFIED** | LootRules `RarePrefixes = 3`; GameRules `RareMaxPrefixes/Suffixes 3`. |
| 38 | §3 | Placements as PoE2's spawn tags | fact, D-195 | **UNCHECKED** | Would need a spawn-tag audit of 1,405 entries. |
| 39 | §3 | Flat spell damage rolls on no 0.5 item | fact | **UNCHECKED** | Not checked in the pools. |
| 40 | §3 | Local/global: `AffixScope`, `LocalFold`; tests T04–T10 in `ItemDataModelTests` | fact | **VERIFIED** | Both classes and the test class exist. |
| 41 | §3 | Stat ids "`StatId` 0–75, append-only" (Game today, not labelled as before) | fact | **WRONG** | The enum now runs to `Hexproof` (≈128 entries; `Stats.Count = Hexproof + 1`). |
| 42 | §3/log | 928 ported affixes in four pools; 4,785 line rows | fact | **VERIFIED** | LineWeapons 413 + LineArmour 388 + LineJewellery 102 + LineQuivers 25 = 928. 4,851 spawn rows now, which is 4,785 plus the 66 belt rows of 1.9. |
| 43 | §5/log | 87 new flask and belt affixes | fact | **VERIFIED** | LineFlasks 52 + LineBelts 35. |
| 44 | §3 | Damage values whole; `RolledDamageAffixesAreWholeRanges` | test | **VERIFIED** | The test exists. |
| 45 | §3 | Excluded families: 11 excluded, 13 waiting | fact | **UNCHECKED** | Not audited. |
| 46 | §4 | q = 0.09; quantity +400 / +1980 / +2400% | fact, D-201 | **VERIFIED** | GameRules `ItemDropChance 0.09`, `MonsterQuantityBonus 0/4/19.8/24`. |
| 47 | §4 | Rarity by monster +0 / 25 / 167 / 1500% | fact | **VERIFIED** | GameRules `MonsterRarityBonus 0/0.25/1.67/15`. |
| 48 | §4 | +100% rarity a monster modifier, PoE2's stated floor | fact, client | **VERIFIED** | GameRules `RarityPerMonsterModifier 1`. Client check dg3t: keywordpopups row `MonsterModifiers` "at least 100%". |
| 49 | §4 | Base chances unique 0.33%, rare 1.6%, magic 10%; sequential linear; no diminishing returns | fact, D-315 | **VERIFIED** | GameRules 0.0033/0.016/0.1; LootRules.cs:200. |
| 50 | §4 | Test `MoreRarityNeverMakesBetterDropsRarer` (property) | test | **WRONG** | No such test. |
| 51 | §4 | Measured 1.515 uniques, 13.99 rares, 253.47 items on 200 seeds | fact | **UNCHECKED** | I did not find these figures in Docs/Balance/LootReport.md's tables (it is a generated report). Not re-run. |
| 52 | §4 | Rares 4/5/6 at 8:3:1 (0/8/3/1) | fact, D-196 | **VERIFIED** | GameRules `RareAffixWeights` 0,8,3,1. |
| 53 | §4 | Unique boss first-kill rare; `LootSystem.WatchBoss` | fact | **VERIFIED** | Code and the tests named exist. |
| 54 | §4 | Best base ×3 on weapon and flask lines | fact | **VERIFIED** | GameRules `BestBaseWeight 3`. |
| 55 | §4 | Item level +0/0/1/2, clamped to 82 | fact | **VERIFIED** | GameRules `MonsterItemLevelBonus`; LootRules.cs:246. |
| 56 | §4 | Uncut gems 0.005 × (1 + q), 9 : 5; cut gems no longer drop | fact, D-329 | **VERIFIED** | GameRules `UncutGemDropChance 0.005`, `9`/`5`, `GemShareOfDrops 0`. |
| 57 | §4 | "Game today" cells citing GameRules.asset:62, :69-73, LootRules.cs:32-38 ... | history | **HISTORY** | Labelled as before. The cited lines now hold other fields (GameRules.asset:62 is `DodgeRollCurve`). |
| 58 | §5 | Life flasks: 9 bases, 50 over 3 s at 1 → 920 at 60, 60–75 charges, 10 a use | fact, D-200 | **VERIFIED** | Life Vial…Life Carboy assets. |
| 59 | §5 | Mana flasks: 9 bases, 50 over 2 s → 310 | fact | **VERIFIED** | Mana Vial…Mana Carboy assets. |
| 60 | §5 | Recovery and charges formulas | fact | **UNCHECKED** | `LocalFold.Flask` not traced line by line. The tests named exist. |
| 61 | §5 | Flasks only normal or magic | fact | **VERIFIED** | ItemCategory.Flask "never rolled past magic"; the E8/Q1 tests exist. |
| 62 | §5 | 10 belts, Leather Strap at drop weight 0 | fact | **VERIFIED** | 11 belt assets; Leather Strap DropWeight 0. |
| 63 | §6 | Three levelling uniques, band to 15, weight 100; Gorefeast on `item.sword1h_6` | fact, D-202 | **VERIFIED** | Unique_*.asset Purpose 2, BandMax 15, DropWeight 100; Gorefeast base guid = Item_Sword1h_6. |
| 64 | §6 | Unique requirements 8, 10, 12 | fact | **VERIFIED** | RequiredLevel 8/10/12. |
| 65 | log | Gorefeast: 110–130% phys, 25–35% bleed, 25–35% vs bleeding, Onslaught 4 s | fact | **VERIFIED** | Unique_Gorefeast Stats 1.1–1.3, 0.25–0.35, 0.25–0.35, 4. |
| 66 | §7 | Five orbs; stacks 40/30/20/20/20; drop levels 1/1/5/5/12 | fact, D-216/D-404 | **VERIFIED** | Currency_*.asset. |
| 67 | §7 | Weights 54/78/17/14/2; 0.005 × (1 + q); currency stream 0x100E, crafting 0x100F | fact, D-403 | **VERIFIED** | Assets; GameRules; KillScatter.CurrencyStream; PlayerProgression.CraftingStream. |
| 68 | §7 | Over-level penalty −2.5% a level above area + 2, to character 68, switchable | fact, D-219 | **VERIFIED** | GameRules 0.025/2/68, `OverLevelPenalty 1`. |
| 69 | §7 | Gold 1 + 0.25 × (L − 1), ×2/5/20 | fact | **VERIFIED** | GameRules Vendor. The cited lines (:75-80) are stale; the values are at :151-155. |
| 70 | §7 | Disenchant not built ("to build") | fact | **VERIFIED** | No `Disenchant` anywhere in Assets code. |
| 71 | §7 | Disenchant spec's predictions (Regals 1.20 → 1.61–2.70, ...) and tests 1–18 "to build" | pending | **PENDING** | Spec content and a to-do. Their home is the spec and the board. |
| 72 | §7 | Gem price 10 + 13 × (N − 1); no vendor sells gems but the proving ground's | fact | **VERIFIED** | GameRules `GemPrice 10`, `GemPricePerLevel 13`; test `T18_NoOneSellsGemsButTheProvingGroundsTestVendor`. |
| 73 | §8 | 128-bit instance id, provenance, `LootGenerator.Regenerate` | fact, D-199 | **VERIFIED** | GuidItemIds ("random 128-bit ids"); tests T20–T22 exist. |
| 74 | §8 | History line `currency.regal\|seed\|rules version\|rarity before`; `Crafting.Replay` | fact | **VERIFIED** | CraftLine.cs `Separator = '\|'`; the tests named exist. |
| 75 | §9 | Item level clamped 1–82 (LootGenerator.cs:37, :397-398) | fact, D-217 | **VERIFIED** | `MaxItemLevel = 82` at :37; `ClampLevel` at :398. |
| 76 | §9 | Character cap 100 (GameRules.asset:16) | fact | **VERIFIED** | GameRules.asset:16 `MaxLevel: 100`. |
| 77 | §9 | Two flask affixes spawn only at item level 83 | fact | **VERIFIED** | AffixPool_LineFlasks: two entries with MinItemLevel 83. |
| 78 | §9 | Today's highest item level is 17 (area 15 + 2) | fact | **VERIFIED** | The highest area Level is 15 (Area_SealedGate); unique bonus +2. |
| 79 | §9 | `LootReportTests.T05_AtTheItemLevelCap...` | test | **VERIFIED** | Exists. |
| 80 | §10 | Revision log, 33 rows (0.1 to 1.17.1), out of order | history | **HISTORY** | Duplicates the version paragraph. Git keeps it. |

Rows checked in the long tables: I checked every row of §1–§9 (39 rule rows) on at least its game-side value.
I could not check the PoB-side "Baseline" cells (PoB not available), except where the game copies them (body lines,
slot factors, hybrids, flasks). Version-log numbers I checked: Gorefeast's lines, unique chance, affix and pool counts,
base counts.

### Problems found (ItemMaths)

1. **Heat is marked not built, but it is built:** the heat gauge (SPEC-022) and the "+ rounds" affixes as maximum heat are DECIDED and "not
   built" in §1, but cannons carry `MaximumHeat: 100`, Core/Items has HeatGauge.cs and the rest of the heat code, and GameRules has `Heat`.
2. **Dead pointers:** `Docs/Studio/STUDIO_PLAN.md` (missing), `Docs/BalanceLog.md` (closed at BL-061),
   `Docs/PARKING_LOT.md` (parked lines moved to the board), `AffixTiering` (retired class).
3. **Two named tests don't exist:** `TiersClimbWithoutOverlapAndUnlockByItemLevel` and
   `MoreRarityNeverMakesBetterDropsRarer`.
4. **It cites a replaced ruling:** the head's "currency weights ... come from PoE1" is D-183, replaced in part by D-403.
   The game uses PoE2's measured mix.
5. **The "Game today" column is false as a header.** In every BUILT row it holds the game of 28 Oct ("'Game today' is
   before it"), with line citations that now point at other fields (GameRules.asset:62 is `DodgeRollCurve`).
   `StatId 0–75` is not even labelled. The real "today" is the Status column's last clause.
6. **Statuses carry process, not state:** DECIDED / SPECIFIED / BUILT plus "session B", "`[engineering]`", "the producer logs George's sign-off". Several rows stack every past ruling in one cell. The arm-cannon row holds four
   superseded states of one rule.
7. **It belongs in other homes:** George's quoted words and dates (75 "George" mentions) belong in decision records
   (Prose.md 1.10). Open questions and spec predictions (runes Q1/Q6; disenchant forecasts and "tests 1–18 to build")
   belong on the board or in the spec (1.7, 1.8). The content-migration how-to belongs in Engineering.md (1.6).
8. **History is 41% of the page:** the version paragraph and the revision log say the same things twice. Git has both.

### Verdict: **REWRITE**

The purpose stands and is needed. Prose.md 1.4 names this page as the home of item numbers, 67 files and AGENTS.md
point at it, a test reads its version, and rule r-26p6 says client values are written "beside Path of Building's in the
maths page that owns it". The numbers it holds are mostly right: 52 of 61 checked facts
hold in data. The page's shape, though, is the old studio's, and its errors all come from appending instead of replacing.
Rewrite it to:
- one row per rule: rule, value as built, PoE2 baseline (with a CLIENT value beside PoB's where they differ), file or
  field it lives in, tests;
- drop the "Game today" column, the version paragraph and the revision log (git keeps them);
- keep a bare `**Version:** <n>` line, or move the check so the test reads the version from code;
- fix the heat row to built, and fix the four dead pointers and the two phantom tests;
- move rulings and quotes to decision or rule records, and open questions and spec predictions to the board;
- recheck the 10 UNCHECKED rows against PoB v0.23.1 when it is available.

---

## Page 2: Docs/SkillMaths.md

- **Lines:** 182 (81,219 chars). About 33.4 K chars (41%) are the version paragraph (lines 37–40) and the §8 revision log (51 rows, out of order).
- **Usage:** 14 board sessions since 7 Dec; 37 files point at it; 47 commits, last 10 Dec ("The maths pages ... carry no
  task, question or bet ids", yet "bet 4b" still appears 16 times and "Q<n>" 166 times). AGENTS.md row 2.6 names it the
  home of "Skills, gems, supports, costs, cooldowns". GemTests.cs:165 cites its §4.
- **Purpose:** the skill and gem counterpart of ItemMaths: gem levels and requirements, damage, costs, cooldowns and
  speed, supports, basic attacks, tags, and the trees and Act I gems. Each row gives PoE2's baseline and the game's
  value. Its readers are game-design (skills) and engineering sessions.

### Checked statements (85 rows; 39 VERIFIED, 31 WRONG, 10 UNCHECKED)

| # | § | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|---|
| 1 | Head | Owner: `arpg-game-design` skill; "No other skill or task edits these numbers" | process | **PROCESS** | Old-studio ownership. |
| 2 | Head | Baseline PoB v0.23.1 with RePoE 0.5.5.5 `[P8]` for skills PoB doesn't generate | ruling D-316 | **UNCHECKED** | D-316 is replaced by D-803 (sources order; RePoE a cross-check only). The page half-updates this: it adds the order line but keeps D-316's baseline sentence. PoB not available. |
| 3 | Head | Reference paths `poe2-gem-baseline.md`, `skills-today.md`, research folders | path | **VERIFIED** | All exist, under the old skill `.claude/skills/arpg-game-design/`. |
| 4 | Head | "logged in `Docs/BalanceLog.md`" | path | **WRONG** | That file is closed at BL-061. The page's own line 35 says entries go in `Docs/BalanceLog/`, so the page contradicts itself. |
| 5 | Head | Numbers in `Content/Gems/` (`Skills/`, `Supports/`, `BasicAttacks/`), `SkillGems.cs`, `Supports.cs`, `Core/Combat/AbilityRules.cs` | path | **VERIFIED** | All exist. `Gems/Trees/` (12 trees) is not named. |
| 6 | Head | "DECIDED rows are built in session B ... after the producer logs the decisions; nothing in this doc changed code" | process | **PROCESS** | Old-studio sessions and producer. False today: most DECIDED rows are built. |
| 7 | Head | Changes since 2 Dec are files in `Docs/BalanceLog/` | path | **VERIFIED** | 6 files. |
| 8 | Head/§8 | Version paragraph (closed at 1.25.1, ~16 KB) and revision log (51 rows, out of order) | history | **HISTORY** | About 33 KB of the page's 81 KB. "bet 4b" appears 16 times, "session A–E" 40 times, `Q<n>` 166 times. |
| 9 | §1 | Requirement table PoE2's: 1(0), 3, 6, 10 … 90; 21–40 at 90 | fact, C10 | **VERIFIED** | SkillGems.cs:64 `RequiredLevels`; every skill asset. |
| 10 | §1 | Game today "PoE1's 1, 2, 4, 7 … 70 (`SkillGems.cs:37`)"; status DECIDED/specified | fact | **WRONG** | Built: PoE2's table at SkillGems.cs:64. |
| 11 | §1 | Tests `GemsLevelWithExperienceButWaitForTheCharacter`, `KillsLevelTheSocketedGems`, `MaxLevelGemsStop`, `PellSellsTheGemsACharacterOfTheirLevelCanUse`, `GemsAreAboutOneInFiveHundredDropsHalfOfThemSupports` | test | **WRONG** | None of the five exists. |
| 12 | §1 | Highest gem a level-20 character uses: 6 | fact | **VERIFIED** | Gem 6 needs 18 and gem 7 needs 22. |
| 13 | §1 | Game today 7; "Fireball's best at 20: gem 6, 50–77, against gem 7's 60–94" | fact | **WRONG** | Data: gem 6 30–44, gem 7 36–53. |
| 14 | §1 | Levels in data: game today "20 (skills, supports)" | fact | **WRONG** | All 21 skill gems carry 40 levels. |
| 15 | §1 | Attribute formula round((5 + (req − 3) × 1.7) × (w/100)^0.9) + 4, 0 below 8; gems 1–6: 0, 9, 14, 21, 28, 35 | fact | **VERIFIED** | SkillGems.AttributeRequirement / AttributesNeeded (:140). The arithmetic reproduces the six values. |
| 16 | §1 | Weights: spells Int 100; Slam, Slag Blast, Pile Driver Str 100; Power Shot, Arrow Rain, Long Draw Dex 100; swords and cannon 50/50 | fact | **VERIFIED** | All 21 `Skill_*.asset` Strength/Dexterity/IntelligenceWeight. |
| 17 | §1 | Client `SkillGems` Str/Dex 100% on Perfect Strike and Snipe at 0.5.5.10 | client | **UNCHECKED** | player/03-skills.md:62 names the columns, not these rows. |
| 18 | §1 | How gems level: game today "experience from kills" (ProgressionSystem.cs:86, :98-112) | fact | **WRONG** | No gem experience: CharacterSave drops `GemXp` on load; test `T19_AnOldSavesGemExperienceIsDropped...`. |
| 19 | §1 | How gems are gained: game today "bought from Pell's vendor; drops ≈ 0.2%" | fact | **WRONG** | Uncut drops are built (GameRules `GemShareOfDrops 0`, `UncutGemDropChance 0.005`); test T18 says no one sells gems but the test vendor. |
| 20 | §1 | Copies: game today "not limited", status "to build" | fact | **WRONG** | Built: ProgressionSystem.cs:41 `GemRefusal.DuplicateSkill`, CharacterSave.cs:854. |
| 21 | §1 | End-of-Act-I main gem 4–5 | target | **UNCHECKED** | A target. Not measured here. |
| 22 | §2 | Fireball 8–12 / 59–88 / 224–336, Arc 1–13 / 5–96 / 20–386 | fact, D2 | **VERIFIED** | Gem levels 1/10/20 in the assets. |
| 23 | §2 | Game today: damage = level 1 × growth(req) (`SkillGems.cs:87-108`) | fact | **WRONG** | Tables are per-level data rows. `SkillGems.Spell` is a helper at :162. |
| 24 | §2 | At character 20: Firebolt 30–44 g6 1.2 s; Arc 3–48 1.1 s; Ice Nova 17–26 1.0 s | fact | **VERIFIED** | Skill_Fireball/Arc/FrostNova g6 and `UseTime`. |
| 25 | §2 | Effectiveness: game today "PoE1's, spells 0.8–4.8" | fact | **WRONG** | Spells carry Effectiveness 0 (GemLevel doc; assets). |
| 26 | §2 | Attack multiplier: game today straight line, Cleave 1.79 → 5.11, Rending Strike 2.20 → 6.20 | fact | **WRONG** | Cleave 0.80 → 2.50 (g1 → g20); Rending Strike 1.05 → 3.27. |
| 27 | §2 | Gem 4: Cleave 106%, Rending Strike 138%, Hydraulic Slam 136%, Power Shot 94% | fact | **VERIFIED** | Assets g4 1.06/1.38/1.36/0.94. |
| 28 | §2 | Basic attacks 100 → 312%, Cannon Shot to 362%, 40 levels | fact | **VERIFIED** | g20 3.12 (3.62 for Cannon Shot); 40 rows each; 16 basic-attack assets. |
| 29 | §2 | Two weapons: game today "basic attacks ... 30% less attack speed" | fact | **WRONG** | Every dual asset: `DualWieldDamageMore -0.3`, `DualWieldSpeedMore 0` (George's rule, built). |
| 30 | §2 | Attack speed: Cleave ×0.8, Rending Strike ×1.15, Hydraulic Slam ×0.75 + 0.25 s, Power Shot ×0.9 | fact, D3 | **VERIFIED** | Assets `AttackSpeedMultiplier`, `FixedTime 0.25`. |
| 31 | §2 | Chaos Bolt 5–9 → 200–371 | fact | **VERIFIED** | Skill_ChaosBolt g1/g20. |
| 32 | §2/§6 | Game today: wand's basic attack levels by item level (`SkillGems.cs:69-72`, `PlayerSkillBar.cs:97`); "session B changes PlayerSkillBar.cs:97" | fact | **WRONG** | SkillGems.LevelAt: with the character, Chaos Bolt included (D-351 in its comment). |
| 33 | §3 | Game today: cost a straight line (`SkillGems.cs:99`, `:124`) | fact | **WRONG** | Costs are per-level data rows. |
| 34 | §3 | Fireball cost 10 / 21 / 104 at 1 / 6 / 20 | fact | **VERIFIED** | Asset. |
| 35 | §3 | Gem 4 costs Cleave 11, Rending Strike 8, Hydraulic Slam 14, Power Shot 10 marked "proposed ... (CALL, SPEC-020 Q6)" | fact | **WRONG** | The values are VERIFIED in data (g4 11/8/14/10), so the status is stale. |
| 36 | §3 | Costs at character 20: Firebolt 21, Arc 17, Ice Nova 15 | fact | **VERIFIED** | g6 costs 21/17/15. |
| 37 | §3 | Cost order: base, × (1 + increased), × more, each whole, up on reductions; then flat; ≥ 0 | fact, D5 | **VERIFIED** | Supports.cs:275-296 `SkillTiming.Cost`, `WholeCost`. |
| 38 | §3 | Energized "costs more mana" written as +30% increased | fact | **VERIFIED** | Support_Energized: Stat 72 (`SkillCost`), Op 1 (`Increased`), 0.3. |
| 39 | §3 | Support cost-multiplier step "still to build" | pending | **PENDING** | A to-do. Its home is the board. |
| 40 | §3 | Minimum cost: game today "rounds to nearest, so it reaches 0 before 100%" | fact | **WRONG** | `SkillTiming.WholeCost` (Supports.cs) rounds up on a reduction. |
| 41 | §3 | Basic attacks' base cost 0 | fact, D-337 | **VERIFIED** | All 16 basic attacks cost 0. |
| 42 | §3 | Mana sustain report built; 4% regeneration | fact | **VERIFIED** | Docs/Balance/SkillSweep.md exists; GameRules `ManaRegenShare 0.04`. |
| 43 | §4 | Cooldown = base ÷ recovery rounded up to 0.033 s ticks; 0.5 → 0.528, 0.495 stays; recovery ≤ 1% reads ×100; no shipped skill has one; Skill_TreeTest 0.5 s | fact, D5 | **VERIFIED** | Supports.cs:336-346; every shipped skill `Cooldown: 0`; Testing/Skill_TreeTest `Cooldown: 0.5`. |
| 44 | §4 | PoB reads 4.125 s for 5.115 s at 25% recovery | fact (PoB) | **UNCHECKED** | No PoB. |
| 45 | §4 | When a cooldown starts: game today "at the use's end (`SkillUser.cs:282`; DpsBenchTools.cs:268-269; BalanceReportTools.cs:124-125)" | fact | **WRONG** | Built from the start: `SkillTiming.ReadyAfterEffect`; SkillUser.cs:93, :321-322. |
| 46 | §4 | Fastest use one tick, 0.033 s, on every use and the held use's charge, release and ticks | fact | **VERIFIED** | `SkillTiming.Tick`, `MinimumUseTime`; HeldUseTiming.cs:56-72. |
| 47 | §4 | "the client 0.5.5.10 doesn't hold it (... strings searched: nothing; the server's)" | client | **WRONG** | Docs/Reference/PoE2/player/08-time-and-network.md:24, :39: the GameWorld base constructor sets the 33 ms server frame (CODE). This also breaks rule r-cvvn. |
| 48 | §4 | Heat Ray reaches the tick only past +333% speed on a 1.4 cannon | fact | **VERIFIED** | `TickSpeed 5`: 1 ÷ (7 × 0.033) = 4.33. |
| 49 | §4 | Cast times Firebolt 1.2, Arc 1.1, Frost Nova 1.0; Corrosive Spray 0.8; spell crits 7–14% | fact | **VERIFIED** | `UseTime`; `CritChance` 0.07–0.13. |
| 50 | §4 | Held skills: game today "none ... `SkillDefinition` has no hold field" | fact | **WRONG** | `SkillDefinition.HeldUse` exists; Pile Driver/Long Draw `HeldUse 1`, Heat Ray 2. |
| 51 | §4 | Window 0.30 s; normal hit at the gem's ratio (Pile Driver 0.23, Long Draw 0.20) | ruling D-449 | **VERIFIED** | Data: `PerfectWindow 0.3`, `NormalShare 0.23/0.2`; HeldUseRules.HitShare. FLAG: D-449 is replaced by D-628 (a hit that grows with the hold). Neither the page nor the code follows D-628. |
| 52 | §5 | Supports: 20 levels, values rise to `ValuesAtLevel20`; Energized 25% → 44% | fact | **VERIFIED** | SupportDefinition; Support_Energized 0.25 → 0.44. |
| 53 | §5 | Test `SupportsGrowWithTheirLevelAndNeedTheCharactersLevel` | test | **WRONG** | Absent. |
| 54 | §5 | 8 supports | fact | **VERIFIED** | 8 Support_*.asset. |
| 55 | §5 | Fit: "a support never makes another fit (`Supports.cs:169`)" | fact | **UNCHECKED** | Line 169 is now the tree-tags build. Not traced. |
| 56 | §5 | One per family: `ExclusiveGroup` refused | fact | **VERIFIED** | Supports.cs:102, :124. |
| 57 | §5 | Attribute cost not built | fact | **UNCHECKED** | Absence not searched exhaustively. |
| 58 | §5 | 3 supports a skill (`ProgressionRules.cs:9`); basic-attack row 2/3/4/5 at its level 1/10/15/20 | fact | **VERIFIED** | ProgressionRules `SupportsPerSkill = 3`; GameRules 3; SkillGems `BasicAttackSocketLevels`. |
| 59 | §6 | What a weapon gives: game today `ItemDefinition.GrantedSkill`, `PlayerSkillBar.GrantedBy` | fact | **WRONG** | Renamed `BasicAttack` (ItemDefinition.cs:55 `FormerlySerializedAs("GrantedSkill")`); no `GrantedBy`. |
| 60 | §6 | Basic attack levels with the character, Chaos Bolt included | fact, D-350/D-351 | **VERIFIED** | SkillGems.LevelAt. |
| 61 | §6 | Supports on the basic attack: game today "none" | fact | **WRONG** | Built: `SkillGems.BasicAttackSockets`. |
| 62 | §6 | `ArmCannon` bit 27, in `AnyWeapon`; `Ranged`; `Projectile` | fact, D7 | **VERIFIED** | Tags.cs:24, :38, :57, :91. |
| 63 | §6 | Game today "`Ranged` is the arm cannon's (`Tags.cs:32-34`)" | fact | **WRONG** | Tags.cs:36: the cannon's old bit is now `ArmCannon`. |
| 64 | §6 | Usable while moving per gem: the six spells and Power Shot move; melee and Glacial Bloom stand; 70% less | fact, D11 | **VERIFIED** | Assets `UsableWhileMoving`; AbilityRules.cs:25 / GameRules `MovingUseSpeedLess 0.7`. |
| 65 | §6 | Game today "basic attacks only ... every gem stands" | fact | **WRONG** | Per-gem flags are built (Arc, Fireball, Power Shot, Arrow Rain, Heat Ray ... = 1). |
| 66 | §6 | Emergency Dash removed, id kept for saves | fact, D-373 (amended D-816) | **VERIFIED** | No asset; GemDataModelMigration.cs:20 skips `skill.emergency_dash`. |
| 67 | §6 | Movement row lives in `Skill_EmergencyDash.asset`; game today "Emergency Dash (2.5 s cooldown)" | path | **WRONG** | The asset no longer exists. |
| 68 | §6 | Melee step: 1 m on every melee basic attack and Pile Driver; 0 on Cleave, Rending Strike, Storm Slash, Hydraulic Slam, Rift Cut | fact | **VERIFIED** | `MeleeStep` on all 37 skill assets. |
| 69 | §6 | PoE2 `melee_conditional_step_distance`: default strikes 10, Spear Stab 15, Earthquake 10, others 5–26 | client | **UNCHECKED** | The client readings name the stat (player/04-skill-classes.md:190) but not these values. |
| 70 | §6 | Arm cannon: game today "a cartridge of 6 rounds ... (`Cartridge.cs`)"; status "specified" | fact | **WRONG** | No Cartridge.cs; heat is built (HeatGauge.cs, cannons `MaximumHeat 100`). |
| 71 | §6 | SPEC-022: 3 s Overheated window, cooling 20 a second after 3 s; Scatter Blast 2 a fragment, 20 a use | fact | **VERIFIED** | GameRules `Heat: Window 3, CoolDelay 3, CoolRate 20`; Skill_ScatterBlast `HeatPerHit 2`, `HeatCapPerUse 20`. |
| 72 | §6 | Scatter Blast 10 fragments at 10%; Overcharge from 25 heat, 3.60 ×, 90° cone, 7 m, ×0.6 | fact | **VERIFIED** | Assets (ProjectileCount 10, m 0.1; m 3.6, ArcAngle 90, ArcRadius 7, AttackSpeedMultiplier 0.6, "Needs 25 Heat"). |
| 73 | §6 | Cannon gems: game today "none" | fact | **WRONG** | Scatter Blast, Overcharge and Heat Ray exist. |
| 74 | §6 | Persistent skills: none, no spirit | fact | **UNCHECKED** | Not searched. |
| 75 | §7 | Trees: game today "none" | fact | **WRONG** | 12 `Tree_*.asset` in Gems/Trees. |
| 76 | §7 | Node counts: Spark Bolt 15; Rending Strike, held, area, sword and wand trees 11 each | fact | **VERIFIED** | Tree assets. |
| 77 | §7 | Power Shot tree "12 nodes" | fact | **WRONG** | Tree_PowerShot.asset has 11. |
| 78 | §7 | Flurry 85°; Static Discharge 8%; Eruption 20% | fact, D-812/D-811/D-813 | **VERIFIED** | Tree assets (Value 85; share 0.08; share 0.2). |
| 79 | §7 | Tree shape: "about 3 tiers ... plus a few magnitude nodes"; "four magnitude nodes" | ruling D-341/D-344 | **RULING-REPLACED** | FLAG: both are replaced by D-819 (magnitude nodes retired). D-826 put the trees into the melee and non-melee rework. |
| 80 | §7 | Hand-model prices (× 1.130–1.482, × 1.403, ...) | fact | **UNCHECKED** | Python hand models not re-run. |
| 81 | §7 | Tree allowance +10% a point to 11, +5% after; points level − 1, +2 at 10, 12, 25, 28 | fact | **VERIFIED** | GameRules `TreeAllowance` 0.1/11/0.05, BonusPointLevels 10,12,25,28, BonusPoints 2. |
| 82 | §7 | maxroll power-share measurements (26–53%, ×1.85–2.95, ...) | fact | **UNCHECKED** | External research note. |
| 83 | §7 | Ten gems' numbers (Pile Driver, Long Draw, Heat Ray, Slag Blast, Arrow Rain, Storm Slash, Rift Cut, Cinder Wall, Blight): 71 cells | fact, D-517 and spec answers | **VERIFIED** | Every cell checked against the assets: multipliers and costs at g1/4/6, areas, durations, DotPerMinute/60, added fire, ticks, heat, normal and splash shares, speeds. |
| 84 | §7 | Long Draw burst ×0.10 "provisional, George's question" | fact | **WRONG** | Settled by D-827 (28 Nov): "Long Draw's burst stays at 10%". The value is right; the status is stale. |
| 85 | §7 | Cinder Wall and Blight "Specified (questions for George) ... Their trees next"; game today "the other nine none" | fact | **WRONG** | All ten gems and both wand trees are in data. |

Rows checked in the long tables: all 42 rule rows of §1–§7, on their game-side cells. In §7's ten-gems row I checked
all 71 numeric cells against the assets (counted above as one VERIFIED row). I could not check PoB-side cells. The
version history I read in full but did not check row by row; its claims are re-stated in the rows above.

### Problems found (SkillMaths)

1. **The "Game today" column is wrong in 24 checked rows and is not labelled as old.** Unlike ItemMaths, these cells claim to be
   today's game, and they describe 5–7 Nov: PoE1's requirement table, gem XP, Pell's gem vendor, unlimited copies,
   spell effectiveness 0.8–4.8, straight-line multipliers and costs, dual-wield speed penalty, Chaos Bolt by item level,
   round-to-nearest cost, cooldown from the use's end, no held skills, `GrantedSkill`/`GrantedBy`, `Ranged` as the
   cannon's tag, "every gem stands", Emergency Dash, `Cartridge.cs`, no cannon gems, no trees. Most rows' status then
   says DECIDED/"specified"/"proposed" for what is built.
2. **It cites replaced decisions:**
   - the held use's normal hit is D-449, replaced by D-628 (a hit that grows with the hold); the code also still
     implements D-449;
   - the tree shape ("a few magnitude nodes", "four magnitude nodes") is D-341/D-344, replaced by D-819, and the trees
     are now in rework (D-826);
   - the baseline sentence is D-316, replaced by D-803, and is only half updated.
3. **A wrong client claim:** "the client 0.5.5.10 doesn't hold [the server tick]". The committed reading
   player/08-time-and-network.md shows the GameWorld constructor sets the 33 ms frame. This also breaks rule r-cvvn.
4. **Stale statuses:** Long Draw's 10% burst is "provisional, George's question", though D-827 settled it on 28 Nov.
   Cinder Wall and Blight are "specified, questions for George" but are built with their trees. The gem-4 attack costs
   are "proposed (CALL)" but are in data.
5. **Wrong facts and phantom tests:** Power Shot's tree has 11 nodes, not 12. Seven named tests don't exist: five in §1, `SupportsGrowWithTheirLevelAndNeedTheCharactersLevel` in §5, and §2's `SpellsUseTheGemsDamageNotTheWeapons` (not tabled separately). The movement
   row lives in a deleted asset. The head says entries go to `Docs/BalanceLog.md` while line 35 says `Docs/BalanceLog/`.
6. **Process and history:** owner skill, sessions A–E, bet 4b, producer, "`[engineering]` lines", SPEC question ids,
   164 "George" mentions with quotes, 33 KB of version history. A to-do ("the support step is still to build") and
   proposals to George are written as page content.

### Verdict: **REWRITE**

The purpose stands. Prose.md 1.4 and AGENTS.md 2.6 make it the one home of skill and gem facts, and nothing else holds
the formulas it states (cost order, cooldown ticks, attribute formula, fastest use, two-weapon rule, melee step). Where it
names a number in the game's own value, that number is nearly always right: the 71 ten-gems cells, all 21 gems' weights,
the cooldown and tick rules, every Fireball/Arc/Frost Nova figure. But 31 of 70 checked facts are WRONG, and nearly all
are left over from appending. Rewrite it from the data, not from the page:
- one row per rule: rule, PoE2 baseline (CLIENT beside PoB where they differ), the game's value or formula, file or
  field, tests;
- delete the "Game today" column, the version paragraph, the revision log, and every session, bet and Q id;
- restate the held-use and tree rows on D-628 and D-819. Because the trees are being reworked (D-826), §7 should hold only
  the tree system's rules and point at the tree assets for node values, not narrate each tree's pricing;
- correct the client tick claim, Power Shot's node count, the Long Draw and wand-gem statuses, the dead asset and the
  log pointer;
- move quotes and rulings to records, and to-dos and questions to the board.

Do not RETIRE it. The page is the named home, and the formulas it states are not readable from the assets alone.

---

## Evidence on the in-place question (replace a ruling, or append a new line?)

Both pages were kept append-only: a new version line, a new revision row, the old ruling left in the cell with "then",
"since", "reverses". Every WRONG above that is not a typo comes from that practice:
- the arm-cannon cell in ItemMaths holds four states of one rule;
- SkillMaths cites D-449, D-341/D-344 and D-316 after they were replaced, and keeps "provisional" after D-827;
- 24 "Game today" cells in SkillMaths were never rewritten after the build;
- the head points at a closed log while line 35 points at the new one.

D-863 (2 Dec) already rules the same way for decisions: "a new row never sits beside an old one that still states the
old rule". Git keeps the history these pages tried to hold.

One caution, also from the evidence: other files cite these pages by section ("ItemMaths §5" in PathOfBuildingGoldenTests,
"SkillMaths §4" in GemTests.cs:165, `Docs/ItemMaths.md:62` cited by line in SkillMaths §2), and a test regex-reads
ItemMaths' version line. Changing in place is safe when citations name a stable id (a section or a rule id), never a
line number.
