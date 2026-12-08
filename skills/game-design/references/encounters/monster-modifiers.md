# Encounters: monster modifiers and their loot bonus

What makes a magic or rare monster, what it carries, and what it drops. The data is the PoE2 client's `mods` and
`archnemesismods` tables, read at build 0.5.5.8. Path of Building for PoE2 (v0.23.1) has no monster modifier list and
no monster loot bonus.

The reader scripts named below are in the game repo under `Docs/Studio/research/game-design/encounters/scripts/`
(outputs in its `out/`). The game's fuller reading of the same tables and of the client's buff code is
`Docs/Reference/PoE2/monsters/07-mods-and-buffs.md`; its §5 checks EM6, EM13, EM14 and EM18 against the client's code,
and where it differs from this file it stands.

## 1. Two kinds of monster mod

**EM1. A rarity's fixed mods and its rolled mods are different things.** Each rarity carries fixed mods
(`MonsterMagic1–14`, `MonsterRare1–16`, `MonsterUnique1–14`, no spawn weight): life, ES, XP, poise, the loot bonus, the
debuff reductions. Magic and rare monsters also roll mods from the PREFIX and SUFFIX pool (40 and 34 MONSTER mods with a
spawn weight). The fixed rows are combat and progression's numbers (life and XP) and itemization's (the loot bonus);
the rolled pool is this domain's.

| Fixed row | Magic | Rare | Unique |
|---|--:|--:|--:|
| Life, final | +148% (×2.48) | +700% (×8) | +2800% (×29) |
| XP | +250% | +400% | +750% |
| Damage, final | 0 | 0 | −35% |
| Item quantity | +400% | +1980% | +2400% |
| Item rarity | +25% | +167% | +1500% |
| Higher-level gear | 0 | +1 | +2 |
| Slow, curse and exposure on it | −15% | −30% | −50% |
| Movement, size | — | +10%, +10% | — |

The game holds the life, XP and damage rows (`Docs/CombatMaths.md` §4), the quantity, rarity and item-level rows
(`Docs/ItemMaths.md` §4; `LootRules.cs`), and the rare's +10% movement and size (`RareMovementSpeed`, `RareSize` 1.1;
magic ×1, PoE2 having no magic size row). **Not in the game**: the poise row (poise is heavy stun's, excluded) and the
knockback row.

## 2. The rolled pool

**EM2. The pool is PoE2's PREFIX and SUFFIX monster mods, with their weights, levels, spawn tags and names**
(`archnemesismods` gives the display name: "Hasted", "Armoured", "Extra Fire Damage", "of Hexproof"). At Act 1's levels
(mod level ≤ 15): 22 prefixes, 19 of them rare-only (spawn tag `magic` = 0), and 32 suffixes, so an Act 1 magic monster
rolls almost only suffixes. The 31 NEMESIS mods weigh `rare` 1; whether a base-game rare draws from them is an
inference from their weights, not verified, and open for the spec that needs it.

**EM2a. A mod's id isn't its numbers**: read its stats. `MonsterAttackBlock30Bypass10` holds 20% block and 10% taken,
`…30Bypass15` holds 30% and 15% (`mods`). A ratio stat needs its constant: "Armoured" is
`monster_additional_strength_ratio_%_for_armour` 100 (the client's text: "Monster gains extra Armour based off of their
Strength", `keywordpopups` `MonsterExtraArmour1`), read with `gameconstants` `MonsterArmourStrengthRatioMultiplier` 3;
"Evasive" with `MonsterEvasionDexterityRatioMultiplier` 2 (read at build 0.5.5.8). How the ratio becomes armour isn't
in a file; the game's reading (`Docs/Specs/encounters/SPEC-053-monster-modifiers.md` §3, its row X5) is an inference.

**EM3. Spawn tags gate a mod**: a mod needs its tag on the monster (`allows_additional_projectiles` for "Additional
Projectiles", `allows_inc_aoe` for area; an element's `*_affinity` row weighs 1 like `default`, so it doesn't raise
the weight); ground trails never roll on `ranged` or `immobile` monsters; area and regeneration mods never on bosses
(`boss` = 0). So a monster spec lists its PoE2 tags (`templates/monster-spec.md`), and the pool is filtered by them.

**EM4. The excluded-mechanic filter applies to every mod** (`references/principles.md`). Out: "Breaks Armour" (armour
break), "Stuns" and "Stun Resistant" (PoE2's stun and its meter), anything granting or using charges. Undecided, so
never assumed: "Hinder Aura" (hinder). The game's kept PoE1-style chance to stun is the player's, not a monster mod. A
filtered mod's weight is 0; the pool is not reweighted by hand.

**EM5. Speed mods never on already-fast monsters** (G7 in `references/principles.md`; GGG has said Haste Aura no longer
rolls on fast monsters). PoE2 does it with the spawn tag `fast_movement`: Hasted (`MonsterIncreasedSpeed1`) and Haste
Aura (`MonsterIncreasedSpeedAura1`) both weigh it 0 (`out/mods_spawn.txt`). A variety carries its movement tags, and in
Act 1 they follow `MovementSpeed` (`pba2_act1_numbers.py`):

| Movement tag | `MovementSpeed` in Act 1 |
|---|---|
| `very_slow_movement` | 7–19 |
| `slow_movement` | 22–28 |
| `medium_movement` | 30–37 |
| `fast_movement` | 38–46 |
| `fast_movement` with `very_fast_movement` | 52–65 |

So a spec gives its monster its nearest variety's movement tag (`templates/monster-spec.md`). No file read here says
where the game's speed in metres a second meets PoE2's `MovementSpeed`: where a monster's tags were read off its own
speed, the game took fast from 4 m/s. The game's reading of `MovementSpeed` itself is in `Docs/CombatMaths.md` §4
("Monster walk speed").

**EM6. The count.** A magic monster has one mod (the client's text makes a second a map or atlas chance,
`map_magic_monster_additional_modifier_chance_%`). A rare has up to four (the client's `keywordpopups.datc64` row
`MonsterModifiers`: "up to 4 by default"), its count a chance roll the endgame raises; "at least 3" is an atlas bonus,
so a base rare can have fewer. The limits are `rarity`'s: magic 1 prefix and 1 suffix, rare 3 and 3. The fewest and the
spread are in no file. **The game**: magic 1, rare 2–4 evenly, the game's own choice where no file answers. Past four,
each more rare mod needs twice the Modifier Chance, and Monster Rarity raises a rare's Modifier Chance (the same
`keywordpopups` rows, `MonsterModifiers` and `MonsterRarity`): endgame stats, none in the campaign. The server's
`ArchnemesisModsServer.dat`, which `PathOfExile.exe` loads and the client doesn't ship, is where the count and each
mod's reward would sit. That is an inference (`Docs/Studio/research/game-design/encounters/G_completeness_pass.md` §4).

**EM13. An aura's or a pulse's numbers: its stats are the mod's, its radius its buff template's** (`mods.BuffTemplate`
→ `bufftemplates.AuraRadius`, read at build 0.5.5.8; `pba2_mod_buffs.py`): Haste, Extra Physical Damage, Elemental
Resistance and Energy Shield Auras 50 units (5 m), Temporal Bubble 32 (3.2 m), Hinder 36, Prevents Recovery Above 50%
42. A pulse's timing is in no column, but the client's text gives it (`keywordpopups` rows named for the mods):

- Periodic Invulnerability Aura (level 7) makes allies within 5 m invulnerable for 5 s every 12 s;
- Heals Allies (level 16): 5.5% of life a second for 4 s within 5 m every 8 s, and 60% less recovery for enemies;
- Periodically Enrages (level 16): +30% damage, +25% skill and movement speed and 33% less damage taken for 5 s every
  10 s.

**Where the text and the stats differ, the stats stand and the difference is written down**: Haste Aura's stats are +25%
attack and cast and +25% movement speed (`mods`), its text "20% … and 10% increased Movement speed". A mod spec states
the aura's radius in metres and its pulse timing with the row it came from (`templates/monster-modifier.md`).

## 3. Rules for rares

**EM7. No modifier inheritance on kill** (GGG's 0.2.0 patch notes: killing a rare no longer passes its mods on).

**EM8. A named rare is a rare plus one or two authored mechanics and a specific drop** (XC14 in
`references/principles.md`; GGG described it at ExileCon 2026, `exilecon-2026.md` §1). Its mechanic is authored as a
monster-mod row, so the same row can roll elsewhere later; that is an inference from GGG's "maybe through map mods".
**Its mechanics are new, on top of its variety's own kit**, which it keeps whole as PoE2's (renaming the variety's own
skills isn't authoring one). Its life and XP are the rare row's unless its spec says why not. Its narrative and quest
line wait for the story.

**EM9. Every mod reads** (G5, "rarity must read"; Diablo IV Season 11's affixes "with less overlap and clearer
visuals", `combat-progression/precedents.md` E7): a mod that changes what the player must do (a ground trail, an aura,
an on-death explosion) has a visible tell, written in the mod's spec as a placeholder until visual effects makes the
permanent one. A mod's daemon (PoE2's `MonsterMetadata`) is a hazard under `telegraphs.md`.

**EM10. Debuffs weaken up the rarity ladder** (G10): the fixed rows' −15 / −30 / −50% on slow, curse and exposure; no
boss is locked down for good (`bosses.md` EB9). The client's text says the same ("15% less Slow effect on Magic
monsters …", `keywordpopups` `Slow`, `Curse`, `Exposure`) and adds that no monster is slowed below 25% of its base
speed (`bosses.md` EB9 sets that beside Path of Building's 20%).

**EM14. A rare pack's other members take one modifier from each rare in it.** The client's text (`keywordpopups`
`MonsterMinion`): "Monster Minions are any monsters that are part of a Rare Monster Pack. These monsters receive one
modifier from each Rare Monster in the Pack. Monsters summoned or created by other Monsters do not count as Monster
Minions". And `AdditionalRareMonster`: more rares can come in rare packs with larger pack sizes, each giving the
minions one modifier. So a mod's "minions" (Powerful Minions, Reviving Minions, Damage Taken From Minions First) are the
rare pack's own members, never its summons. Which of a rare's mods a minion takes wasn't in any file read here; the
working inference is one drawn from the rare's, gated by the minion's own spawn tags as every mod is. The reference has
since found that PoE2 names a minion version for some mods (`mods.ArchnemesisMinionMod`), which the game doesn't build:
`Docs/Reference/PoE2/monsters/07-mods-and-buffs.md` §5.

**The game follows the text** (`MonsterRules.MinionMod`, called by `EnemySpawner.SpawnPack` and `SpawnGroup` and the
levelling model's `LevelPacing.Pack`): each minion takes one of its rare's mods, its own draw, evenly from those its
tags allow, none when the rare holds nothing it may take. Which one it takes is provisional. A minion stays normal but
drops with its mod's +100% rarity (EM11). A second rare is endgame pack size (pack-size modifiers): named, not built
(`packs.md` EP6).

**EM15. A rare monster's name is drawn from three word lists by its tags** (`words.datc64` wordlists 3, 4 and 5: 167
first words, 211 stems and 217 titles such as " the Accursed", each weighted by monster tags such as `demon`, `zombie`,
`beast`, `undead`, `skeleton`, `humanoid`). The first-word, stem, title composition is an inference from the lists.
The method may be copied; **the words never**: they are GGG's names (`poe2-encounter-baseline.md` §3), so our lists are
our own, weighted by our tags. The game has its own three lists (`RareMonsterWords.cs`), each word tagged with the
monster types it may name, drawn evenly by the monster's PoE2 type tags (its nearest variety's,
`EnemyDefinition.CreatureTags`) from its own seed on a stream of its own; the plate shows the name alone
(`Docs/Specs/encounters/SPEC-053-monster-modifiers.md` §5.5). A new word or list is checked against PoE2's by
`ps2j_words.py` (none may match), and a new monster takes its variety's type tags. The words, the always-present title
and the plate are open design questions.

## 4. The loot bonus

**EM11. A monster's loot bonus is its rarity's fixed rows**: quantity and rarity by rarity, as the game's loot rules
hold them (`Docs/ItemMaths.md` §4). **And each rolled mod adds at least +100% rarity**: the client's text, "Each Monster
Modifier grants at least 100% increased Rarity of Items Dropped" (`atlas_stat_descriptions.csd`; the same line is in
`keywordpopups.datc64`, `MonsterModifiers`), and `stats`'
`monster_dropped_item_rarity_+%_per_monster_modifier_additive_with_map_stat`, carried by no mod, so it is the server's
rule. No rolled mod carries a drop stat of its own. The game's +100% a mod (`RarityPerMonsterModifier`) is PoE2's
stated floor.

**EM12. Boss loot is the unique row plus the boss's own mods**: Act 1's tier-2 bosses carry `MonsterUniqueT2Boss`
(+1600% rarity) and most an `Act1BonusDropPenalty` (−690% quantity); how they stack with the unique row isn't in the
data (`bosses.md` EB10). Targeted farming comes only from campaign boss pools, each with a drops-per-hour test; a
unique boss gives a first-kill rare instead of pity.

**EM16. A kill's flask charges come from its power, by rarity** (the client's data and its text). Monster Power is
about 1 (strong monsters 2–3, weak 0.5) × 1, 2 or 5 for normal, magic and rare, and always 20 for a unique
(`keywordpopups` `Power`). A normal kill gives half its power in flask charges, a magic one its power, a rare or
unique twice it (`keywordpopups` `Flask`). That is the base 50% (`metadata/monsters/monster.ot`
`monster_base_flask_charges_percent_of_monster_power`) plus the rarity rows' 50 / 150 / 150. Path of Building's 50%
(`Data/Misc.lua`) is `Monster.ot`'s base, the normal monster's case, and the rarity rows add to it. **The game gives
PoE2's charges** (`MonsterRules.FlaskCharges`; `Monsters.MagicFlaskChargesPerPower`, `RareFlaskChargesPerPower`,
`UniqueFlaskChargesPerPower`): 0.5, 2, 10 and 40 for a power-1 normal, magic, rare and unique monster, a unique's power
always 20 (`Docs/CombatMaths.md` §4, "Flask charges per kill"). A variety's own power is in no named column (not
found); a spec states it with its reason.

## 5. The game today

The game holds PoE2's pool: all 74 rows in `MonsterModPool` (`Assets/Game/Core/Combat/MonsterModPool.cs`, generated
from `out/rh5d_pool.txt`), rolled by `MonsterRules.RollMods` on each monster's `EnemyDefinition.SpawnTags`, named on the
plate. 41 rows roll; 3 are excluded (EM4), Hinder Aura is undecided, and 29 are not built (7 of them past level 20),
each with its reason. A rare reaches its fourth mod from level 1. The spec is
`Docs/Specs/encounters/SPEC-053-monster-modifiers.md` (the pool in its §5), and the numbers as built are in
`Docs/CombatMaths.md` §4 (the "Monster mods" rows and "Monster critical strike"). Rows not built include of Chaining
and of Far Shot, the pack links, and the remaining daemons (the beacons, Volatile Plants, the storms). The three rules
below are how the built rows were read; the same readings answer the rows left.

**EM17. A ground mod's numbers are its daemon's skills** (read at build 0.5.5.8; `xd4b_ground.py`): the mod names a
daemon (`mods`' monster metadata); its `monstervarieties` row's granted effects hold the cooldown
(`grantedeffectsperlevel`), the cast time (`grantedeffects`), the duration and magnitude overrides (the stat set's
constant stats) and the damage at level 1 (`grantedeffectstatsetsperlevel`' resolved values). Heated and kin: a 10 s
cooldown, 1 s cast, 6 s of ground; the trails 3–4 s. **No file read holds a ground's radius, a trail's spacing or
chilled ground's default slow**: the game takes 2 m, 2 m and 30%, provisional. The six ground mods and Extra Crits
roll.

**Monsters crit**: `monstervarieties.AttackCrit` (5% on 2,678 varieties) and Path of Building's `critChance` 5, with
`Monster.ot`'s +30% bonus, on every monster (`Monsters.CritChance`, `CritBonus`).

**EM18. An aura reaches by its buff template's targets, once a kind** (the targets are data, read at build 0.5.5.8,
`xd4b_auras.py`; the reading of them is an inference and an open design question). A stat aura's mod row carries the
stats, and its buff template (`bufftemplates`, `Buff_StatValues` 0: the source's own) passes them on with targets
`[1, 2]`, read as the bearer and its allies; a debuff aura's is `[3]` (enemies, `BuffCategory` 2). So the bearer has
its own aura through its mods, every other monster within the radius takes the same stats once a kind (one buff a
definition, `MergeMode` 3), and a debuff reaches the hero only. The game checks four times a second
(`MonsterAuras.Interval`), centre to centre on the ground. Recovery limits
(`cannot_recover_life_or_energy_shield_above_%`) cap every recovery of the two pools (`Actor.RecoveryLimit`). The four
stat auras (Energy Shield, Elemental Resistance, Extra Physical Damage, Haste) and Prevents Recovery Above 50% roll.
The pulses (Periodic Invulnerability, Heals Allies, Periodically Enrages) reach the same way, on their own clocks
(EM13's text).

**EM19. A pulse's numbers are the client's text; a debuff aura's are its mod's stats** (read at build 0.5.5.8,
`xd4b_pulses.py`; the readings are inferences and open design questions). A debuff aura reads as EM13 and EM18
(Temporal Bubble's `action_speed_-%`, `debuff_time_passed_+%` and `base_cooldown_speed_+%` at 3.2 m; the siphon's
`flask_charges_recovered_per_3_seconds` and `cannot_gain_flask_charges` at 3.6 m), on the hero only. A pulse's mod
names a daemon whose effects carry a cooldown (`grantedeffectsperlevel`; 8 s for both, not recovering while active)
and no stat; the numbers and the interval are `keywordpopups`' text (5 s every 12 s, 4 s every 8 s), which stands over
the columns. A pulse reaches every living monster within its radius on its own clock, as the ground nova (EM17):
Periodic Invulnerability the bearer's allies only (its stat `monster_allies_cannot_take_damage_pulse_owner`), while the
bearer lives; Heals Allies the bearer too, with its debuff on the hero. An enrage (Periodically Enrages, family
`MonsterModFrenzied`, beside any aura) has no stat at all: the text gives it. Temporal Bubble, Periodic Invulnerability
Aura, Siphons Flask Charges, Heals Allies and Periodically Enrages roll.
