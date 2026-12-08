# PoE2 0.5's gem system: the baseline

PoE2 0.5's gem system as its files hold it: gem levels and requirements, actor level, spell and attack damage, costs,
cooldowns and speed, supports, granted skills, moving and crossbow ammunition, each with where the game stands. It is
the skills-and-gems baseline, as `combat-progression/poe2-baseline.md` is combat's and
`itemization/poe2-item-baseline.md` is itemization's.

Every Path of Building reading here is of Path of Building for PoE2 **v0.23.1** (PoE2 0.5), file paths inside its
`src/`. RePoE's PoE2 export (0.5.5.5) is a cross-check for skills Path of Building doesn't generate, never the source
of a number. The per-gem rows are in CSVs under `Docs/Studio/research/game-design/skills-gems/`: point to them, never
copy them (`B_poe2_gems.csv`, 967 gems; `F_poe2_sword_skills.csv`, pre-1.0; `A_poe1_supports.csv`, PoE1).

## 1. Gem levels and the requirement table

| Gem level | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PoE2 character level | 0 | 3 | 6 | 10 | 14 | 18 | 22 | 26 | 31 | 36 | 41 | 46 | 52 | 58 | 64 | 66 | 72 | 78 | 84 | 90 |
| The game today | 1 | 3 | 6 | 10 | 14 | 18 | 22 | 26 | 31 | 36 | 41 | 46 | 52 | 58 | 64 | 66 | 72 | 78 | 84 | 90 |

- PoE2's row is one table for every levelled gem: Arc and Fireball in `Data/Skills/act_int.lua`
  (10, 15 and 20 checked); 393 of 394 20-level gems share it. Levels 21–40 stay at 90 (`act_int.lua`).
  The game's row is PoE2's, with gem 1 at 1 because a character starts at 1
  (`Assets/Game/Core/Progression/SkillGems.cs`, `RequiredLevels`); each gem asset carries 40 levels, 21–40 at 90
  (`Content/Gems/Skills/Skill_*.asset`, `Levels[].RequiredLevel`).
- **The tooltips agree across 0.1.x to pre-1.0:** 2→3, 3→6, 4→10, 5→14, 6→18, 7→22, 8→26 in five playthroughs, and
  12→42, 15→64, 20→90 on GGG's screens (ExileCon 2023 and the 0.3 reveal). Two
  differences: the screens read level 12 as 42 against Path of Building's 46, and level 15 as 64, which matches. The 42
  is the July 2023 demo build, not 0.5. This is an inference, not verified.
- **What a level-20 character can use:** gem level 6 on PoE2's table, which the game uses (gem 7 needs 22). Nothing past
  character level 20 is balanced, so gem levels 1–6 carry Acts I–II.
- **The playthroughs sit at that cap.** A main gem ends Act I at level 4–5, which is the cap for characters of level
  13–16, and Act II at 8. Players hold uncut gems until they qualify. Both are observed in the playthroughs.
- **Attribute requirement of a skill gem** = round((5 + (level requirement − 3) × 1.7) × (weight / 100)^0.9) + 4, and 0
  below 8; supports have none (`Modules/CalcTools.lua`). For a single-attribute gem (weight 100): gem
  1–6 need 0, 9, 14, 21, 28, 35 (worked: gem 6, (5 + 15 × 1.7) = 30.5 → 31, + 4 = 35). The game applies the same formula
  (`SkillGems.cs`, `AttributeRequirement`).

## 2. Actor level: what drives damage growth

Each gem level carries an `actorLevel`: 1, 3.452, 6.767, 10.308, 14.075, 18.068, 22.287, 26.732, … 36.3 at level 10,
64.175 at 15, 97.7 at 20, 288.3 at 40 (Fireball, `Data/Skills/act_int.lua`). The same column runs on
the default attacks (`Data/Skills/other.lua`) and Boneshatter (`Data/Skills/act_str.lua`). It tracks the requirement
to level 15 and then runs ahead (97.7 at gem 20 against 90).

## 3. Spell damage: one formula, no "effectiveness of added damage"

**Average base damage = 3.885209 × baseEffectiveness × (1 + incrementalEffectiveness × (actorLevel − 1)) ×
(1 + damageIncrementalEffectiveness)^(actorLevel − 1)** (the formula in `Modules/CalcTools.lua`; the constant in
`Data/Misc.lua`).

Every row is read from `Data/Skills/act_int.lua`.

| Spell | base / incremental / damage-incremental | Cast time | Gem 1 | Gem 6 | Gem 10 | Gem 20 |
|---|---|---|---|---|---|---|
| Fireball | 2.6 / 0.13 / 0.0074 | 1.2 s, 7% crit | 8–12 | 30–44 | 59–88 | 224–336 |
| Arc | 1.75 / 0.13 / 0.0082 | 1.1 s, 9% | 1–13 | 3–48 | 5–96 | 20–386 |
| Spark | — | 0.7 s, 9% | 1–10 | 2–32 | — | — |
| Ice Nova | — | 1.0 s, 12% | 6–8 | 17–26 | — | — |
| Chaos Bolt (wand) | 2.46 / 0.13 / 0.0082 | 0.75 s, 7% | 5–9 | 22–41 | 48–91 | — |

- **Worked check, Fireball:** gem 1, 3.885209 × 2.6 × 1 × 1 = 10.10 (stored 8–12, mean 10); gem 10, 10.10 ×
  (1 + 0.13 × 35.3) × 1.0074^35.3 = 10.10 × 5.589 × 1.297 = 73.2 (stored mean 73.5); gem 20, 10.10 × 13.571 × 2.040 =
  279.7 (stored 280). Arc, Frostbolt, Spark and Ice Nova check the same way.
- **Two levers per spell:** `baseEffectiveness` sets size (0.40–8.8, median 2.1) and `damageIncrementalEffectiveness`
  sets growth (0.006–0.0105); `incrementalEffectiveness` is 0.13 on 66 of 72 hit spells.
- **No added-damage effectiveness:** PoE2's skill files never use `damageEffectiveness`; flat added damage scales as
  weapon damage does, × `baseMultiplier`. Flat spell damage rolls on no 0.5 item (`Docs/ItemMaths.md` §3).
  The game follows it: a spell's `Effectiveness` is 0 and an attack's equals its damage multiplier
  (`SkillGems.cs`).
- **0.3 raised spell growth** about 5% at level 20 and 20% at 30; GGG has said it was to "scale better in the late
  game".

## 4. Attack damage: the weapon × a shared curve

- An attack deals (weapon + flat added) × `baseMultiplier` per level.
- **The default attacks:** Mace Strike and Bow Shot 1.00 / 1.42 / 1.53 / 1.91 / 3.12 at gems 1 / 5 / 6 / 10 / 20
  (`Data/Skills/other.lua`); the crossbow's 1.00 / 1.43 / 1.54 / 1.98 / 3.62
  (`other.lua`). All cost 0 Mana. The game's basic attacks already use these rows
  (`Content/Gems/BasicAttacks/`, 40 levels).
- **Gem attacks share a few curves:** L10 ≈ 1.9× and L20 ≈ 3.1× L1 (67 gems, the most common); ≈ 2.0× / 3.6× (41);
  ≈ 2.0–2.1× / 4.1× (31); ≈ 1.8× / 2.6× (14) (counted over `B_poe2_gems.csv`). Boneshatter is the common curve with −40%
  attack speed and costs 9 → 60 (`Data/Skills/act_str.lua`).
- **Slow skills get more damage so damage per second holds,** and melee gems carry flat damage that grows with gem
  level, to lean less on the weapon (GGG has said this of PoE1 3.7's melee rework). In 0.2 each skill's growth was set
  by its other scaling (Spark less, crossbow skills more); GGG has said so.
- **Swords (pre-1.0):** Sword Slash runs the same curve as every 0.5 default attack; four sword gems grow ×1.41 from
  gem 13 to 20 and cost ×1.8 (poe2db's pre-1.0 data and GGG's Duelist deep dive). Provisional until Path of Building's
  1.0 export.

## 5. Costs

- **Cost lives on each level** (`cost = { Mana = n }`): Fireball 10 / 21 / 35 / 104 at gems 1 / 6 / 10 / 20; Arc
  8 / 17 / 28 / 81; Spark 5 / 11; Ice Nova 7 / 15 (all `Data/Skills/act_int.lua`).
- **Growth gem 1 → 20:** attacks about ×7, spells about ×10–11. Spell damage grows ×28 over the same range, so
  mana per damage falls with level.
- **Support cost multipliers are "more":** each support's `manaMultiplier` (`Modules/CalcActiveSkill.lua`);
  their product floored to four decimals, the base cost × it floored, then increased cost applied: a reduction rounds
  **up**, an increase down, never below 0 (all `Modules/CalcOffence.lua`). Of 567 supports, 370
  cost nothing extra and 115 are 120%.
- **PoE2 has no explicit minimum cost, but rounding makes one:** a reduction rounds up, so a skill costing 1 or more
  stays at 1 or more until reduction reaches 100% (ceil(0.5 × 1) = 1) (`Modules/CalcOffence.lua`). The game rounds the
  same way, step by step, and has no minimum cost of its own (`Supports.cs`, `SkillTiming.Cost`).
- **Granted skills cost 0:** the default attacks and Chaos Bolt (`act_int.lua`). Since 0.5 they cost "0 Mana"
  rather than nothing: "Many Skills which had no cost now cost 0 Mana, meaning that they can now gain additional costs.
  This includes default weapon Attacks, item-inherent Skills" (the 0.5.0 patch notes, Skill Changes).
- **GGG's reason for spirit:** GGG has said PoE1 players reserved mana "to the line", so costs couldn't be balanced
  (ExileCon 2023). The game has no spirit (`references/principles.md`); `skills-and-gems/costs-and-cooldowns.md` has
  the options.

## 6. Cooldowns and speed

- Cooldown = base ÷ cooldown recovery, **rounded up to the 33 ms server tick** (`Modules/CalcOffence.lua`;
  `ServerTickTime = 0.033`, `Modules/Data.lua`). A 0.1 s floor applies only with Temporalis.
  So PoE2's only cooldown floor is the tick. The game's rounds up to the same tick, with no other floor
  (`Supports.cs`, `SkillTiming.Cooldown`).
- **"We really try to avoid using cooldowns"** (Jonathan Rogers, ExileCon 2023).
- **Skill speed cap:** uses a second capped at the server tick rate × repeats, about 30 a second, channelling excepted;
  a channel's hits capped at the same rate instead
  (`output.HitSpeed = m_min(1 / output.HitTime, data.misc.ServerTickRate)`; both `Modules/CalcOffence.lua`). The
  client 0.5.5.10 holds no tick constant (`Tools/poe2/poe2_exe.py --strings` for `tick_rate`, `server_tick`,
  `ServerTick`, `tick`): the constant is the server's, so the 0.033 s Path of Building enters by hand stands. The
  game copies both: one tick, 0.033 s, a use, and a channel's ticks, charge and release floored at it
  (`Supports.cs`, `SkillTiming.MinimumUseTime`; `HeldUseTiming.cs`).

## 7. Supports

- **No levels:** one level, no requirement of their own. Tiers (I, II, III) are separate gems; tier = the lowest
  level it can be cut at (the `Tier` field in `Data/Gems.lua`).
- **Fit is by skill types,** with AND / OR / NOT expressions (`Modules/CalcTools.lua`); a support's added types can
  make another fit, looped until none is added (`Modules/CalcActiveSkill.lua`). The game judges fit on the
  skill's own tags only (`Supports.cs`, `SupportRules.Check`; `skills-and-gems/tags-and-keywords.md` §1 rule 4).
- **One per family** on a skill; a same gem keeps the higher level or quality (`Modules/CalcSetup.lua`). The
  game's `ExclusiveGroup` is the same idea (`Supports.cs`).
- **Each support adds 5 to its colour's attribute requirement** (`Modules/CalcSetup.lua`), shown on screen in 0.2,
  0.3 and 0.5 (GGG's reveal videos). Players lose a support when the attribute falls short (observed in the
  playthroughs).
- **Five supports a skill at most** (Path of Building warns above 5, `Modules/CalcSetup.lua`); **9 skill slots**, one
  lineage support (`Modules/CalcSetup.lua`).
- **Sockets:** "every gem gets two supports as a starting point", and three tiers of Jeweller's Orb take it to five
  (Jonathan Rogers, ExileCon 2023). Which tier sets 3, 4 or 5 is recalled, not verified.
  Every playthrough shows two sockets on every skill through Act I.
- **Copies:** 0.3 dropped the one-copy-per-build support rule and added one copy per skill gem; lineage supports stay
  one each (GGG has said so).
- **GGG's slide rule:** no support should sit on every skill of a build; if it would, it belongs in a passive or a
  reservation (ExileCon 2023).

## 8. Granted skills (wands, staves, default attacks, uniques)

- **A wand grants one spell:** "Grants Skill: Level (1-20) Chaos Bolt" (`Data/Bases/wand.lua`); 14 wand bases
  with a grant (`wand.lua`). GGG has said wand and staff skills are balanced "three levels higher".
- **Level from the item:** level 19 from item level 84 and 20 from 90 (GGG's 0.5 reveal). Default attacks level
  with the character (observed in a playthrough: Sword Slash 5 at character 14, 6 at 19). In 2019 GGG levelled granted
  skills with the character, because a fixed level loses value (ExileCon 2019).
- **Sockets on granted skills:** 2 / 3 / 4 / 5 at skill levels 1 / 10 / 15 / 20 (poe2db). A
  level-20 copy of a popular unique was worth far more than a level-19 one because of the socket, not the damage
  (a streamer's point, taken up by a GGG developer).
- **Jeweller's Orbs on item-granted skills:** the 0.5.0 patch notes' **"Updates for 26/5/26"** section
  adds "Lesser, Greater and Perfect Jeweller's Orbs can now be used on items with skills on them to increase the number
  of sockets on the item's granted skills. Using a Jeweller's Orb on Items with multiple skills will affect all skills on
  that item." So a GGG developer's "for now you can't
  currently" on about 23 May was true that day, and the feature went in on 26 May, before the
  29 May launch: Jeweller's Orbs work on item-granted skills in 0.5.0 as launched.
  Path of Building doesn't model Jeweller's Orbs at all (no match in `src/` for the orb's name in calcs), so the notes
  are the only source.
- **2023's "Default Attack" row took no supports** (ExileCon 2023). 0.2's
  panel gave the buckler's Parry and the spear's skills their own rows with two sockets each (seen in the 0.2 reveal).

## 9. Moving, crossbow ammunition

- **Moving while using:** `movement_speed_+%_final_while_performing_action` −70 with `can_perform_skill_while_moving`
  (Arc, `Data/Skills/act_int.lua`); 162 skill gems allow it; 0.5 eased Command skills to −50%. The
  game: `Docs/SkillMaths.md` §6, Usable while moving.
- **Crossbow ammunition** (the model the arm cannon is read against): an ammo gem is a Load skill
  that pays the cost and a hidden shot that carries the multiplier (`Data/Skills/act_str.lua`); reload = the base's
  `ReloadTimeBase` (0.75–0.85 s, `Data/Bases/crossbow.lua`) ÷ reload speed; bolts and reload per use are worked in
  `Modules/CalcOffence.lua`. Detail and clip sizes:
  `Docs/Studio/research/game-design/skills-gems/B_ggg_poe2_gems.md` §2.9 (its line numbers are from an older Path of
  Building commit: §10). The cannon's rules: `skills-and-gems/weapons-and-skills.md` §6.

## 10. Line map: what the research notes cite, and where it is at v0.23.1

The research notes under `Docs/Studio/research/game-design/skills-gems/` cite line numbers of an older Path of
Building development commit (`bb52d6b`). To re-check one of their readings at the tag, use this map.

| What | Research cites | At v0.23.1 |
|---|---|---|
| Spell formula | `CalcTools.lua:186-193` | `:165-171` |
| Effectiveness constant | `Misc.lua:34` | `Misc.lua:33` |
| Gem attribute requirement | `CalcTools.lua:152-158` | `:129-135` |
| Support fit loop | `CalcActiveSkill.lua:180-212` | `:185`, `:193-208` |
| Support family | `CalcSetup.lua:586-627` | `:505-530` |
| +5 attribute per support | `CalcSetup.lua:2545-2579` | `:2138-2140` |
| 5-support warning | `CalcSetup.lua:2562-2568` | `:2125` |
| Skill slots, lineage | `CalcSetup.lua:1018-1019` | `:728-729` |
| Mana multiplier as more | `CalcActiveSkill.lua:749-750` | `:731-732` |
| Cost floors | `CalcOffence.lua:2217`, `:2245` | `:2062`, `:2088`, `:2139-2143` |
| Speed cap | `CalcOffence.lua:3017-3018` | `:2876-2877` |
| Crossbow reload | `CalcOffence.lua:368-376` | `:283-290` |
| Skill rows (Arc, Fireball, Boneshatter, default attacks, Chaos Bolt) | same | same (unchanged) |

## 11. The 1.0 re-check list (PoE2 1.0, 11 Dec 2026, and Path of Building's 1.0 export)

Re-read, and mark every changed number in `Docs/SkillMaths.md`: the requirement table; the actor-level column; the
spell formula and its constant; the default attack curves (Sword Slash joins Path of Building); every sword number;
the support rules (count, +5, family, copies); granted-skill levels and sockets; ammunition and reload;
GGG's 1.0 skill balance, which 0.5.5 deferred.

**What ExileCon 2026 showed of 1.0** (shown before release, so unverified until the client ships):
also re-check a **Support Gem Capacity per attribute** shared by every skill (its formula unexplained), the "+5 Attr (N)"
line, support **Categories**, tiers that change behaviour (Brutality I and II), attack and spell versions of triggering
supports with the level copied from the supported skill, the penalties GGG removed (Chain's first hit; one Elemental
Penetration), bleed's duration, necrotic poison, decay, melee attack times without fixed time, crit chance gone from the
tree, gem level against character level (13 at 52), and the Shadow's and Duelist's gems.
