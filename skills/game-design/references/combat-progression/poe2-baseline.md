# The PoE2 baseline: every constant and table

PoE2 **0.5 Return of the Ancients**'s combat and progression constants, as exported in Path of Building for PoE2
**v0.23.1**, with where each was read. Rows Path of Building doesn't hold name their other source.

This file holds PoE2's side only. The game's current value, status, field name and test for every row are in
`Docs/CombatMaths.md` (§1 pools and stats, §2 hits and defences, §3 ailments, §4 monsters and progression, §7 the
client readings), and the two must agree: a row where the game differs from PoE2 has its reason written there. The
Notes column says where a reading is weak, where PoE2 has no such thing, and where the game stands apart on purpose.

File names are Path of Building's: `Misc.lua` is `Data/Misc.lua`; `CalcSetup.lua`, `CalcPerform.lua`,
`CalcDefence.lua`, `CalcOffence.lua`, `ConfigOptions.lua`, `Data.lua` and `Build.lua` are in `Modules/`.

## 1. Player pools and base stats

| Constant | PoE2 0.5 | Where read | Notes |
|---|---|---|---|
| Level cap | 100 | `CalcSetup` (level clamp) | — |
| Life | 16 + 12 × level + 2 × Str | `CalcSetup.lua`; `Misc.lua`; Str: `CalcPerform.lua` | — |
| Mana | 30 + 4 × level + 2 × Int | `CalcSetup.lua`; `Misc.lua`; `CalcPerform.lua` | — |
| Accuracy | 6 × level − 6 + 6 × Dex | `CalcSetup.lua`; `Misc.lua`; `Data.lua`; `CalcPerform.lua` | — |
| Attributes per level | 0 Str / 0 Dex / 0 Int | `Misc.lua` | Starting spreads: §8 |
| Base evasion | 7 | `Misc.lua` | — |
| Mana regeneration | 240%/min = 4% of max a second | `Misc.lua`; `Data.lua` | — |
| Life regeneration | none at base | `CalcSetup` (no base mod) | — |
| Energy shield recharge | 750%/min = 12.5%/s | `Misc.lua`; `Data.lua` | — |
| ES recharge delay | 4 s | `Misc.lua` (4000 ms); `Data.lua` | — |
| Low life | 35% | `Data.lua` | — |
| Player ailment threshold | 50% of max life | `Misc.lua`; `CalcSetup.lua` | — |
| Unarmed crit chance | 5% (500 permyriad) | `Misc.lua` | — |
| Crit damage bonus (player) | +100% (×2.0) | `Misc.lua`; `CalcSetup.lua` | — |
| Crit chance cap | 100% | `CalcSetup.lua` | — |
| Move speed | `base_speed` 37 (units/s; Path of Building counts 10 units a metre in `CalcOffence.lua`, so 3.7 m/s) | `Misc.lua` | The game differs on purpose: 3.9 m/s, measured in PoE2 play by level design |
| Supports per skill | gem data | — | Not in Path of Building's constants; a skills and gems number |

## 2. Defence

| Constant | PoE2 0.5 | Where read | Notes |
|---|---|---|---|
| Armour | DR = A / (A + 10 × hit) | `CalcDefence.lua`; `Data.lua` (`ArmourRatio = 10`) | — |
| Physical DR cap | 90% player, 75% monster | `Misc.lua`; `Data.lua` | — |
| Max resistance | 75% (hard cap 90) | `Misc.lua` | — |
| Resistance floor | −200% | `Data.lua` | — |
| Resistance penalty | 0 in Act 1; −10% per act; −60% endgame; chaos none | `ConfigOptions.lua`; `CalcSetup.lua` (fire, cold, lightning only) | `combat-progression/progression-and-xp.md` §2 |
| Player hit chance (attacks) | 1.25 × A / (A + 0.3 × E), 5–100%, rounded | `CalcDefence.lua` | — |
| Monster hit chance | 1 − 0.95 × E / (E + 4 × A), 5–100% | `CalcDefence.lua` | — |
| Evade cap | 95% | `Misc.lua` | — |
| Spells | always hit | `CalcOffence` (non-attacks 100%); GGG's 0.3.0 patch notes: evasion applies to all hits, spells included | The player's spells always hit; since 0.3 monsters' spells can be evaded unless red-flash. The game copies PoE2 |
| Accuracy distance falloff | none to 2 m, linear to −90% at 9 m | `Data.lua`; `CalcOffence.lua`; GGG's 0.3.0 patch notes | — |
| Entropy evasion | not modelled | — | Not in Path of Building; whether PoE2 uses entropy is unverified. The game uses it (its reason: not streaky); kept for now, an open design question |
| Block | base maximum 50%, hard cap 90%; frontal arc 210° player / 180° monster | `Misc.lua`; `CalcSetup.lua`; `Data.lua` | The game has no block arc |
| Dual-wield block | none | absent from Character.ot (`Misc.lua`'s characterConstants) | PoE2 has no such thing |
| Chaos vs energy shield | chaos removes **double** ES; no type bypasses ES | `CalcDefence.lua` | A community ailments video (PoE2 0.4) says poison and bleed bypass ES; Path of Building doesn't model it: open |
| Leech | Path of Building hard-codes PoE1's 2%/s per instance; 0.5: one instance per resource, hit counts ≤ 40,000 | `Data.lua`; `Misc.lua` `EffectiveMaxDamageForLeech`; GGG's 0.5.0 patch notes | PoE2's own rates are not in Path of Building. The game keeps 2%/s, 10% per instance, 20%/s total, ES 10% until there is evidence |

## 3. Offence

| Constant | PoE2 0.5 | Where read | Notes |
|---|---|---|---|
| Increased / more | increased summed per final type; each more multiplies | `CalcOffence.lua` `calcDamage` | — |
| Conversion | skill then global; Phys → Lightning → Cold → Fire → Chaos; over 100% scaled down; **only the final type's modifiers apply** | `CalcOffence.lua` `calcDamage` (`typeFlags` 0 on summed base) | — |
| Gain as extra | from each type's post-conversion amount | `CalcOffence.lua` gain block | — |
| Penetration | stops at 0; no effect on negative resistance; hits only | `CalcOffence.lua` (`minPen = 0`) | — |
| Exposure | −20% to one element; strongest per element; applied before the clamp, so can go below 0 | `ConfigOptions.lua` (−20% tooltip); `CalcPerform.lua` | By rarity: magic −15%, rare −30%, unique −50% effect (GGG's 0.3.0 patch notes; `ConfigOptions.lua` for uniques) |
| Monster crit chance | 5% (`critChance` 5 on 579 of 619 varieties) | `Data/Spectres.lua`; `ConfigOptions.lua`'s enemy default; the client's `monstervarieties.AttackCrit` (read at build 0.5.5.8) | — |
| Monster crit bonus | +30% (×1.3) | `Misc.lua` | — |

## 4. Ailments (the buildup system; full maths in `combat-progression/ailments.md`)

| Constant | PoE2 0.5 | Where read | Notes |
|---|---|---|---|
| Monster ailment threshold | per-level table | `Misc.lua`; `CalcOffence.lua` | — |
| Ignite chance | 20 × fire hit / T (+ flat), × inc × more, ≤ 100% | `Misc.lua` (exponent 1); `CalcOffence.lua` | — |
| Shock chance | 25 × lightning hit / T | `Misc.lua`; `CalcOffence.lua` | The 0.4 ailments video's narrator agrees: "1% for every 4% of threshold" |
| Bleed and poison chance | flat lines × inc × more, ≤ 100%, no hit-size term, no floor on the multiplier | `CalcOffence.lua` | — |
| Ignite damage | 1200%/min = 20% of the fire hit a second, 4 s | `Misc.lua`; `Data.lua` | — |
| Bleed damage | 900%/min = 15%/s, 5 s; ×2 vs moving or aggravated monsters; players never take the moving bonus | `Misc.lua`; `Data.lua`; `CalcSetup.lua` | — |
| Poison damage | 1200%/min = 20%/s of phys + chaos, 2 s; 1 active | `Misc.lua`; `Data.lua`; `CalcSetup.lua` | — |
| Ignite / bleed stacking | 1 active (strongest) | `CalcSetup.lua` | The game also keeps 30 waiting; that queue is the game's own, kept for now, an open design question |
| Shock | flat 20% increased damage taken; 8 s on monsters, 4 s on players; one shock | `Misc.lua`; `CalcSetup.lua` | — |
| Chill | 100 × cold / T, max 50%; 8 s monsters, 2 s players; **minimum 30%** | `Misc.lua`; `CalcOffence.lua`; minimum: GGG's 0.3.0 patch notes and the 0.4 ailments video | Path of Building's T/100 check (`CalcOffence.lua`) is stale; see `combat-progression/ailments.md` §4 |
| Freeze buildup | 2.1 × cold / poise; frozen at 100% | `Misc.lua` (the constant and the poise table); `CalcOffence.lua` | The game differs on purpose (P7): 1.05 × cold / T, `combat-progression/ailments.md` §5 |
| Freeze duration | 4 s monsters, 2 s players | `Misc.lua` | — |
| After a freeze | freeze threshold +500% for 14 s | `Misc.lua` (Path of Building doesn't use them) | Confirmed by timing it in play on PoE2 0.4.0 (`combat-progression/ailments.md` §5); the 0.4 video's narrator guessed ~8 s |
| Buildup decay (monsters) | starts after 8 s without buildup, 5% a second | `Misc.lua` (`poise_decay_*`) | Provisional. On the 0.4 video's screen: no decay while hit continuously for 34 s; the narrator: "slowly" after stopping |
| Crits and ailments | ailments use the full crit hit; no extra +50% | `CalcOffence.lua` (`AilmentsAreNeverFromCrit` switches it off; it stores the pre-mitigation hits) | — |
| Monster ailment penalties | none in Monster.ot | `Misc.lua` monsterConstants (absent) | PoE2 has no such thing; the evidence is not conclusive |
| Flammability (non-hit fire) | ignites at 50%; non-hit fire ×0.8; 8 s / 4 s | `Misc.lua` | Provisional. The 0.4 video: ground fire ignites at ≥ 50% flammability; 23% on screen did not ignite. Not built in the game |
| Damage-over-time tick | server tick 0.033 s | `Data.lua` | The game ticks every 0.5 s (its reason: same total, fewer events); kept for now, an open design question |
| Stun | — | — | PoE2's stun is excluded; the game keeps its PoE1-style chance-to-stun, 9 fields (`combat-progression/ailments.md` §8) |

## 5. Monster stats by level (excerpt)

The full tables are `Docs/Studio/research/game-design/C_monster_stats_by_level.csv`. In Path of Building they are
the tables of `Data/Misc.lua`: evasion, accuracy, life, damage, armour, ailment threshold and poise.

| Level | 1 | 5 | 10 | 15 | 20 | 30 | 50 | 70 | 80 |
|---|---|---|---|---|---|---|---|---|---|
| Life | 15 | 33 | 67 | 134 | 249 | 593 | 2,556 | 11,148 | 31,065 |
| Damage | 9.16 | 13.78 | 20.44 | 28.23 | 37.29 | 59.94 | 129.56 | 247.86 | 333.78 |
| Accuracy | 32 | 48 | 72 | 103 | 140 | 242 | 606 | 1,351 | 1,964 |
| Evasion | 24 | 49 | 84 | 120 | 160 | 247 | 462 | 738 | 905 |
| Armour | 3 | 13 | 30 | 54 | 89 | 204 | 808 | 2,712 | 4,803 |
| Ailment threshold | 15 | 34 | 70 | 144 | 275 | 695 | 3,426 | 18,272 | 65,527 |
| Poise (freeze only) | 30 | 67 | 142 | 290 | 542 | 1,273 | 4,387 | 53,405 | 213,635 |

The game holds these tables (`Monsters.LifeByLevel`, `DamageByLevel`, `AccuracyByLevel`, `ArmourByLevel`,
`EvasionByLevel`) and applies each as its value over its level-1 value. The life table already contains the 0.2.0b
cut, so no separate multiplier is applied. How the game uses them, and the armour and evasion shares (3 × and 24 × a
monster type's share at level 1, rounded as Path of Building rounds), are in `combat-progression/monster-scaling.md` §1 and §2.

## 6. Monsters, rarity, flasks

| Constant | PoE2 0.5 | Where read | Notes |
|---|---|---|---|
| Magic / rare / unique life | ×2.48 / ×8.0 / ×29 (+148 / +700 / +2800% final) | not in Path of Building; the mod rows `MonsterMagic2`, `MonsterRare2`, `MonsterUnique2` in RePoE's exports, equal at 0.1, 0.5.0 and 0.5.5.5 | — |
| Magic / rare / unique XP | ×3.5 / ×5.0 / ×8.5 (+250 / +400 / +750%) | `MonsterMagic1`, `MonsterRare1`, `MonsterUnique1` (RePoE's exports) | Not in Path of Building |
| Magic / rare / unique damage | ×1 / ×1 / ×0.65 | `MonsterMagic5`, `MonsterRare5`, `MonsterUnique5` (RePoE's exports) | Not in Path of Building; ×0.65 comes with unique life |
| Per-monster XP % | equals the monster's life multiplier for 98% of campaign varieties | computed from Path of Building's `Data/Spectres.lua` and `Export/Scripts/minions.lua` | The game's rule: set it to the monster's life multiplier (`combat-progression/monster-scaling.md` §3) |
| Unique monster debuff resistance | curse −50%, exposure −50%, slow −50%, knockback −75%, min move 20%, poise +500% | `ConfigOptions.lua` | The game has the exposure and slow (through chill) parts |
| Culling strike | 35 / 20 / 10 / 5% (normal / magic / rare / unique) | `Misc.lua` | Not in the game; recorded for skills |
| Flask charges per kill | half the monster's power (normal), its power (magic), twice it (rare, unique): the base 50% plus the rarity rows' 50 / 150 / 150%; power own × 1 / 2 / 5, a unique's always 20 | the base in `Misc.lua` (`Monster.ot`); the rest not in Path of Building: the client's `mods.datc64` rows `MonsterMagic6`, `MonsterRare6`, `MonsterUnique6` and its text rows `Flask` and `Power` in `keywordpopups.datc64` (read at build 0.5.5.8) | Monsters' own powers are unverified (every one is 1 in the game) |
| Life flask (Lesser) | 50 over 3 s, 10 per use, 60 max | `Data/Bases/flask.lua` | Flasks as items: `Docs/ItemMaths.md` §5 |
| Mana flask (Lesser) | 50 over 2 s, 10 per use, 60 max | `flask.lua` | — |
| Notice range (aggro) | two per monster: `MinAgroRange` / `MaxAgroRange` 105 / 105 (10.5 m) for 1,501 of 2,376 named monsters; the first 105 for 1,636, the second for 1,759; hidden starters shorter first (Drowned 40, Skulking Ghoul 35, risen skeletons 70), bosses longer second (105 / 250) | not in Path of Building; the client's `data/balance/monstervarieties.datc64` (read at build 0.5.5.8), 10 units a metre | Which situation each range is for isn't in the data: the reading (the first to notice from idle, the second once aware) and the give-up at 1.5 × are the game's own |
| Pack size | each pack its own: `MinCount`–`MaxCount` members by `Weight`, a leader at `BossMonsterSpawnChance`% × `BossCount`, `AdditionalMonsters` × `AdditionalCounts`; an area weights its packs by `monsterpacks` column 8 (the Grelwood 15 / 10 / 5 / 5; 0 for a pack placed by hand); weighted, Act 1's areas average 2.05 (G1_1, the Riverbank) to 6.86 (G1_6) | not in Path of Building; the client's `data/balance/monsterpacks.datc64`, `monsterpackentries.datc64`, `worldareas.datc64` (read at build 0.5.5.8) | Reading column 8 as the weight, and an area's band as its packs' weighted fewest–most, is the game's reading. `encounters/packs.md` |
| Pack rarity's monster | not in any file read | — | The game's own rule: magic every monster, rare the toughest by XP (`Docs/CombatMaths.md` §4, "Pack rarity's monster") |
| Monsters per area | one density value per area, `WorldAreas` column 44 (Act 1: the Riverbank 6,000 to the Farmlands 33,500), its unit in no file; captures of PoE2 play put it at 0.006–0.012 monsters a route metre for each 1,000, mean 0.0083, on a 250–350 m main route (level design's calibration) | not in Path of Building; the client's `data/balance/worldareas.datc64` (read at build 0.5.5.8) | In the game's levelling model: density ÷ 1,000 × 0.0083 × 300 m by area level; the Waterlogged Culverts their own sweep, 84–101. A real zone's density is level design's number |
| Monster sizes, drop rolls, mods, pack chances, Areas | not modelled | — | Not in Path of Building; see the encounters and itemization references |

## 7. Progression

| Constant | PoE2 0.5 | Where read | Notes |
|---|---|---|---|
| XP to next level | 525 (1→2) … 317,515,914 (99→100) | poe2db's Experience page (0.5) | The game's table is the same at all 99 steps |
| Base XP per monster level | 17 (L1), 120 (L10), 308 (L15), 623 (L20) … | RePoE's PoE2 export, the XP column of its default monster stats; the full column is `Docs/Studio/research/game-design/C_base_xp_by_monster_level.csv` | One source; a lead to read again in the client |
| XP safe zone and penalty | 3 + floor(L/16); ((L+5)/(L+5+d^2.5))^1.5 | `Build.lua` | Path of Building for PoE2's code is PoE1's copy: a PoE1 rule, assumed in PoE2 |
| XP above area 70 | effective level = area − T(area − 70) × 0.06 | `Data.lua` | A PoE1 rule, assumed in PoE2 |
| XP from level 95 | × 1/(1 + 0.1(L − 94)) × {0.935, 0.885, 0.813, 0.7175, 0.6} | `Build.lua` | A PoE1 rule, assumed in PoE2 |
| Death penalty | endgame XP loss (about 10%, unverified); none known in the campaign | patch notes and press statements, not data | `combat-progression/progression-and-xp.md` §4 |

## 8. Class starting attributes (0.5 tree)

Path of Building's `TreeData/0_5/tree.lua` (`base_str` / `base_dex` / `base_int`): Ranger and Huntress 7/15/7;
Warrior 15/7/7; Mercenary 11/11/7; Druid 11/7/11; Witch and Sorceress 7/7/15; Monk 7/11/11. Every class totals 29.

The game has no classes yet (how many it will have is an open design question). What it does until then is in
`combat-progression/progression-and-xp.md` §5; revisit these spreads when the game's own classes are designed.

## 9. Excluded (never proposed)

Spirit, charms, light stun, heavy stun, the stun meter / buildup, armour break, electrocute, pin, deflection,
endurance / frenzy / power charges (`references/principles.md`). One exception: the player's heavy stun from a hit
while sprinting, 3 s, no meter, never on monsters (`Docs/Specs/combat/SPEC-047-sprint.md`). Their Path of Building
constants exist (e.g. `max_*_charges` in `Misc.lua`'s characterConstants, the poise table's stun use); ignore
them. Daze, maim, hinder and blind (seen in the 0.4 ailments video) are status effects not yet decided: list them as
open, never assume them.

## 11. Default attacks and dual wielding

The full table is `Docs/Specs/combat/SPEC-012-basic-attacks.md` §2. In short: free; level by character level, 100% to
312% at level 90 (Path of Building's `Data/Skills/other.lua`), Crossbow Shot to 362%; attack time the weapon's; melee
reach the weapon's range. Sword Slash exists, with Mace Strike's numbers (seen in RePoE's export, a cross-check; not
in Path of Building's skills). Dual wielding is two martial weapons of one class (the PoE2 wiki, a community source),
30% less attack speed, two hits (`other.lua`). No PoE2 skill combines two weapons into one hit.
