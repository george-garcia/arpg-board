# Monster scaling

How a monster's numbers are built: level tables × the monster's own multipliers × rarity. The structure is PoE2's,
read from Path of Building for PoE2 v0.23.1. The game holds PoE2's tables, normalised to level 1 (`MonsterTables.cs`;
`GameRules.Monsters.LifeByLevel`, `DamageByLevel`, `AccuracyByLevel`; `Monsters.cs`). The game's current rows
are in `Docs/CombatMaths.md` §4.

## 1. The structure

```
stat(monster, level, rarity) = table_stat[level] × monster.mult_stat × rarity.mult_stat × (boss / map mults)
tables: life, damage, accuracy, evasion, armour, ailment threshold   (Path of Building's Data/Misc.lua)
```

- PoE2 life is `monsterLifeTable[level] × monsterVarietyLifeMult × mapLevelLifeMult` (`mapLevelLifeMult` is 1 at
  every level in 0.5). Damage, accuracy and the rest follow the same pattern.
- **The game's adaptation** (an inference from PoE2's structure, not a reading): PoE2's tables are stored in
  GameRules as data, normalised so level 1 = 1.0 for life, energy shield, damage and accuracy (a monster's base
  numbers are authored at level 1; accuracy scales by `Growth`, `Monsters.cs` `AreaAccuracy`), and absolute for
  the ailment threshold. Armour and evasion are multipliers of PoE2's tables like the rest (below). Each monster
  keeps its own life / damage / speed multipliers on top. Rarity goes on top of that.
- **Armour and evasion come from PoE2's tables too:** a monster's armour and evasion are PoE2's table at its level
  (`Misc.lua`) × its type's share (`monstertypes` `Armour`, `Evasion` ÷ 100), rounded as Path of Building
  rounds: round(table × share) (`CalcPerform.lua`). In the game `Monsters.ArmourByLevel` and `EvasionByLevel` hold
  the tables and `MonsterRules.Profile` grows a monster's level-1 armour and evasion by them, as for life; the
  Armoured modifier's flat armour comes on top. Today's temporary monsters take them as well: each holds its nearest
  PoE2 variety's share (`Docs/Balance/kw27_manifesto.md`). A type's 0% is read as none, where Path of Building's
  minion export falls back to the whole table (`armour or 1`).
- **Energy shield** is a share of life converted, not added (`monstertypes` `EnergyShieldFromLife`; Path of
  Building's `LifeConvertToEnergyShield`, `CalcPerform.lua`): life × (1 − share), shield life × share.
  **Accuracy** in Path of Building is the table's alone: an enemy's accuracy is `monsterAccuracyTable[level]`
  (`CalcSetup.lua`), so every monster's level-1 accuracy is 32. The installed client also gives a monster type an
  accuracy multiplier, which the game takes (`Docs/CombatMaths.md` §4, the Monster set-up row).
- **Clamp to the table's range** (1–100). A formula given a level outside it clamps and logs once (`combat-progression/precedents.md`
  E4).
- Level tables are authored, not formulas: PoE2 life jumps ×1.25 at 70, 75 and 80 (`Misc.lua`). Never fit a
  curve to them; copy the rows.

## 2. Act I's scaling (area levels 1–15)

| Area level | 1 | 5 | 10 | 15 |
|---|---|---|---|---|
| Life × (PoE2 = the game) | 1 | 2.2 | 4.47 | 8.93 |
| Damage × | 1 | 1.5 | 2.23 | 3.08 |
| Accuracy × | 1 | 1.5 | 2.25 | 3.22 |
| Armour × | 1 | 4.33 | 10 | 18 |
| Evasion × | 1 | 2.04 | 3.5 | 5 |

From Path of Building's `Misc.lua`, each level's value over level 1's. The game holds the same rows
(`MonsterTables.cs`) and divides by level 1 the same way (`Monsters.cs`), so PoE2's column and the game's are one
(`Docs/CombatMaths.md` §4, "Monster scaling by level").

**The 0.2.0b cut is already in the table.** GGG's 0.2.0b change (read through the press) cut non-unique monster life
by 25% from level 15 to 46, tapering in from 8 and out to 64: 100% → 75% between levels 8 and 15, 75% from 15 to 46,
back to 100% by 64. PoE2 0.5's life table already contains it: the RePoE exports' `life` column at 0.5.0 is 0.1's
times the cut's shape (×0.749 at 15, ×0.750 to 45), and Path of Building's `Misc.lua` life table equals 0.5.0's. So
the table alone is the cut. Never add a separate per-level multiplier for it: that counts the cut twice (non-unique
life 0.75 of PoE2's from 15 to 46).

## 3. Per-monster multipliers

- **Life:** PoE2's Act 1 varieties run 0.6–2.5 (median 1.2); 26 of 37 exported varieties are exactly 1.0
  (`Docs/Studio/research/game-design/C_act1_monster_multipliers.csv`). GGG has said, through the press, that
  same-type monsters can differ in life by about 10×.
- **Damage:** 0.6–2.7 in PoE2's Act 1 (median 1.2). Bosses 2.5–5.0.
- **XP %** = the life multiplier: true for 386 of 395 PoE2 campaign varieties within 3 points (computed from Path of
  Building's data). Exceptions need a reason in the monster's spec. A test asserts it (`combat-progression/balance-reports.md` §6).
- **Fast means fragile, tough means slow** (principle G4): a monster spec with a high speed and a high life multiplier
  needs a written reason.

## 4. Rarity

The game's value and field for each row are in `Docs/CombatMaths.md` §4 (exposure and slow in §2 and §3); the last
column says only where the game stands apart or what the row is for.

| Rule | PoE2 | Where read | The game |
|---|---|---|---|
| Magic / rare / unique life | ×2.48 / ×8.0 / ×29 (+148 / +700 / +2800% final) | the mod rows `MonsterMagic2`, `MonsterRare2`, `MonsterUnique2` (RePoE's exports at 0.1, 0.5.0 and 0.5.5.5, all equal) | the same: ×2.48 / ×8 / ×29 (`Monsters.UniqueLife`); a boss takes ×29 on PoE2's table × its nearest PoE2 boss variety |
| Magic / rare / unique XP | ×3.5 / ×5.0 / ×8.5 (+250 / +400 / +750%); act bosses +250% more (Act 9 +325, Act 10 +400), how it combines unchecked | `MonsterMagic1`, `MonsterRare1`, `MonsterUnique1`, `MonsterActBossAct1`–`10` (RePoE's exports) | the same: 3.5 / 5 / 8.5; the act-boss bonus is not built |
| Magic / rare / unique damage | ×1 / ×1 / ×0.65 | `MonsterMagic5`, `MonsterRare5`, `MonsterUnique5` (RePoE's exports) | the same (`Monsters.UniqueDamage`, `MonsterRules.DamageMultiplier`): ×0.65 comes with unique life |
| Magic / rare / unique energy shield | +21 / +100 / +400% final | `MonsterMagic2`, `MonsterRare2`, `MonsterUnique2` | the game uses the life multiplier; PoE2's row is recorded only |
| Modifiers | magic 1; campaign rare up to 4 | poe2db's prose (community-grade), GGG's 0.2.0 notes | `encounters/monster-modifiers.md` |
| Curse and exposure effect | magic −15%, rare −30%, unique −50% | GGG's 0.3.0 patch notes; unique in `ConfigOptions.lua` | in the game with exposure |
| Slow (chill) effect | unique −50% | `ConfigOptions.lua`; seen on screen in the 0.4 ailments video (`combat-progression/ailments.md` §4) | in the game |
| Knockback | unique −75%; min move speed 20% | `ConfigOptions.lua` | recorded only |
| Culling strike | 35 / 20 / 10 / 5% | `Misc.lua` | recorded only (for skills) |
| Monster power (flask charges) | base power 0.5–3 × {1, 2, 5}; a unique always 20. A kill gives half its power (normal), its power (magic), twice it (rare, unique): the base 50% plus the rarity rows' 50 / 150 / 150% | the base 50% in `Misc.lua`; `MonsterMagic6`, `MonsterRare6`, `MonsterUnique6` in the client's `mods.datc64` and its text rows `Power` and `Flask` in `keywordpopups.datc64` (read at build 0.5.5.8) | the same, by rarity; every monster's own power is 1 until verified |
| Rare minions | never out-live a magic monster of the same tier | GGG, through the press ("calibrates expectations incorrectly") | principle G5 |
| Rares | no modifier inheritance on kill | GGG's 0.2.0 notes | for encounters |

## 5. Bosses

- PoE2 boss varieties: life ×2.0–3.13, damage ×2.5–5.0, XP 250%. Map-boss life and ailment multipliers are 1 at every
  level (`Misc.lua`'s mapLevelBoss tables).
- Bosses probably use a separate stat curve (`set_use_boss_incremental_stats`, not exported). This is an inference,
  not verified.
- Freeze: unique ×6 poise (the game uses a ×6 freeze-threshold multiplier: `combat-progression/ailments.md` §5). Exposure and curses
  −50%. Slow −50%.
- GGG has said: no damage sponges; a first kill of a top boss should be a real fight; bosses get a specific
  resistance and a weakness, not uniform all-resistance (press statements; the 0.5.5 notes). A boss's moveset and
  phases are specified with `encounters/bosses.md`; this file supplies the numbers.

## 6. Valid ranges

Every table is defined for levels 1–100. Area levels in the game: Act I 1–15. Any formula fed a level outside its
range clamps. Its tests check both ends.

## 7. PoE2 1.0's Act 5 at ExileCon 2026 (evidence, not rules)

From the Act 5 gameplay showing at ExileCon 2026, with Mark Roberts commentating. Every quote was heard by machine
transcription (the Day 1 stream has no captions) and is not checked by ear. Act 5 isn't in the client read at build
0.5.5.8 (`worldareas` has no Oriath, Theopolis or Cisterns row), so this is the only source until 1.0 ships.
Nothing here changes a number in §1–§5: monster numbers move with Path of Building's 1.0 export, monster design with
`encounters/exilecon-2026.md`, which carries these findings line by line.

- **A boss is big; small bosses became named rares** (GGG): "the new minimum grade of a boss is epic". The old smaller
  boss art became named rares, "thematic to the area but kind of abnormal … something that's a bit out there and
  changes the combat flow", carrying "a few mechanics … some narrative … mini quest lines … secrets and specific
  drops", and custom modifiers meant to come back later, "maybe through map mods". Examples on screen: the Fallen
  Sister's cottage and the Cisterns' cockroach rare. **For this game (an inference):** a named rare is a rarity
  tier's monster plus authored mechanics, so its life and XP come from §4's rare row (PoE2 ×8.0 life, ×5.0 XP)
  unless its spec says why not; the rare's mechanics, story and drop are encounter design, and its narrative and
  quest line wait for the story. XC14 (`references/principles.md`): the game has the named rare; every boss is
  epic, and none of today's monsters is a boss.
- **A new monster set every area** (GGG): "a whole new set of monsters, a whole new vibe", with no more than two
  areas of a similar theme; a monster from another act may come back "if we can add variants to the combat … even if
  you're just mixing up different compositions". Roberts wishes Acts 2 and 3 had more monsters per area. XC15: at
  most two areas share a set, with reuse through variants and compositions; an area copies PoE2's number of monster
  types, on the production maps only (the Waterlogged Culverts today).
- **Who lives in an area follows its story** (GGG): the Slums are "mostly women and children" because the men were
  conscripted (banshees, sirens, dogs, "slum-born" creatures); the Cisterns go "away from humans" to bugs and rats.
  XC16: waits for the story.
- **Bosses as shown** (said and seen on screen): Odyg the Watch Sergeant, holy magic accented with fire; each hit on
  him fires a flamethrower from his shields, and charging through fire ignites him and his clones; Cedrus heavy-stuns
  him once in a scripted beat. Ursea, Matron of the Slumborn. The Vermin Lord fights along a corridor rather than in
  a square arena. A boss that answers being hit, and a ground hazard that applies an ailment to the boss, are
  mechanics for boss specs; heavy stun on a monster stays excluded (`references/principles.md`: only the player's
  sprint stun).
- **The demo's damage was low on purpose** (GGG): "too low" for a show floor. Nothing in the showing is a damage,
  life or time-to-kill reading; don't measure one from it.
- **Dressing that is gameplay** (said and seen on screen): statues that are monsters, "looks cosmetic. That is a
  monster", with an "Oozing Monument" boss bar; cockroach nests that can be destroyed; breakables named for the
  zone's own junk (Loose Planks, Bucket, Trash Pile). Whether a zone has them is a game design and level design
  decision; environment art makes them read. **For this game (an inference):** a monster disguised as dressing is a
  readability case: the spec says how it reads before it wakes and what wakes it
  (`skills-and-gems/readability.md`'s hitbox = visual applies to its first hit).
