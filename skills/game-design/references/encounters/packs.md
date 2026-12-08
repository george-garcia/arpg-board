# Encounters: packs

How a pack is authored, sized, led and given its rarity, as PoE2's pack tables hold it. The game's packs work as PoE2
handles them. Density and monster placement are level design's; this craft supplies the packs, their sizes and their
rarity chances (§4).

The data CSVs and reader scripts named below are in the game repo under `Docs/Studio/research/game-design/`
(`T_poe2_pack_sizes.csv`, `T_poe2_pack_sizes_by_level.csv`) and
`Docs/Studio/research/game-design/encounters/scripts/` (outputs in its `out/`). The game's fuller reading of the pack
tables is `Docs/Reference/PoE2/monsters/08-packs.md`.

## 1. PoE2's pack model (the client's `monsterpacks` and `monsterpackentries`, read at build 0.5.5.8)

**EP1. A pack is authored data, not a draw from the area's pool.** A `monsterpacks` row holds:
- the **areas** that list it (`WorldAreas[]`);
- its **drawn members**: `MinCount`–`MaxCount` of them, each picked by weight from its `monsterpackentries` rows
  (`MonsterVarietiesKey`, `Weight`);
- a **leader**: `BossMonsterSpawnChance` % for `BossCount` of them, drawn from `BossMonsters[]`;
- **additional members**: each variety in `AdditionalMonsters[]` × its `AdditionalCounts`, always present.

Example: `G1-urchinshag` draws MeleeUrchin1 and SlingUrchin1 at 50 each, with a Vile Hag leader at 75%. PoE2's Act 1
has 72 packs; 28 have a leader, 41 additional members. `Tags` and `PackFormation` are empty in Act 1 and the level
range is 0–100, so Act 1 places packs by area, **and three packs by ground**: the Riverbank's crab and Drowned packs
only on `BlankGround_Flood`, the village crows on its walkable and harvested grounds (`Grounds`).

**EP1a. A pack may name the grounds it stands on**: its spec says so, and level design's pack point carries the ground.

**EP2. A pack's size is its members + its leader at its spawn chance + its additional members, a leader also listed
among the additional members counted once.** This counting is a reading of the tables, an inference, and it is the
game's rule. **Counted once means at the leader's chance, not always present**: where an additional variety is also the
leader, its first `BossCount` are the leader's roll and only the rest count as extra. Worked: `G1-graveskeletonmixed`
draws 2–6 members, its leader `CoffinWretch1` comes at 62% and is also listed as an additional member × 1, so the extra
is 0 and the size is 2–6 + 0.62 = **2.62–6.62, mean 4.62**, the leader in 62% of packs (`T_poe2_pack_sizes.csv` row
24). A spec gives this arithmetic in a line, and its tests check the leader's share, never "always one leader" unless
the chance is 100.

**A summon is never a pack member.** The client's text (`keywordpopups` `Pack`): "Monsters summoned or created by
other Monsters do not count as Pack Monsters or Minions". So a size never counts what a member summons.

The plain mean of an area's packs gives Act 1 4.34, its areas 2.50–7.10. Sizes follow the monster, not the level
(wraiths alone or in pairs, cultist war bands 9–10). An area weights its packs (§2), so its own size is the weighted
one.

**EP3. Sizes are PoE2's.** The size is on the pack, as PoE2 keeps it, and an area's band comes from its pack list
(`Docs/CombatMaths.md` §4, "Pack size"). **A pack borrowed from another level or area is compared with its own area's
band**, with the working (`T_poe2_pack_sizes_by_level.csv`: level 6 is 5–8, PoE2's Grim Tangle 4.83–7.83). Any change
made to fit it (a count, a leader's chance) is a departure from PoE2: state it as an open design question with a
recommendation, never as a settled default. Pack size never moves to pass the pacing gate (the checks in
`references/encounters/checks.md`).

**EP4. The leader is the pack's tougher kind** (observed in PoE2; `archetypes.md` EA5) and is itself a rolled chance; a
rare-led pack is a rarity rule (§3), not a leader.

**EP5. Composition is the pack's, then the area's.** PoE2's Act 1 packs mix one to four kinds; late packs mix factions
(`G1-corruptedelitespear-merc`: three mercenary kinds and a spear elite leader). Level design's variety rule ("two
monster types for a regular fight, three for a set piece, a brute for an escalated beat", a craft rule and an
inference, not PoE2's data) is met by the area's pack list, not by one pack: a spec says which of its packs give which
beat.

## 2. What PoE2's tables don't hold (say so)

- **How an area weights its packs**: no *named* column weights them (`monsterpackcounts` is empty; `worldareas`'s
  spawn weights are empty for G1). `monsterpacks` has an unnamed i32 array (column 8, `_8`): one value per area the
  pack lists, or one for all of them; Act 1's run 0–15, and the campaign's four 0s are set pieces placed by hand (the
  Mutewind bridge guards). The game reads it as the pack's weight in each area. This is an inference, not verified
  (script and output: `m9qc_pack_weights.py`, `out/m9qc_pack_weights.txt`). It weights an area's size too (the
  Grelwood 3.93, not the plain 4.31).
- **How often a campaign area rolls magic and rare packs**: in no named G1 column. `worldareas` holds unnamed per-area
  values whose meaning isn't established. Over the 16 G1 areas: `_44` 6,000–33,500; `_51` 500–10,000; `_52`
  500–8,000; `_62` and `_63` arrays of one to four parts summing to 100 or a single 0, such as 0/70/30, 0/0/70/30,
  95/5 and 25/75; `_70` 300–500; `_71` 200–300; some areas leave a column 0
  (`Docs/Studio/research/game-design/encounters/G_checked_tables.csv`). The reference has since read them: no client
  code uses these columns, they must not be read as chances, and the rule is the server's
  (`Docs/Reference/PoE2/monsters/08-packs.md`, "Pack rarity per area"). So the game's area chances (`MagicPackChance`
  0.12–0.22, `RarePackChance` 0.03–0.08) are the game's own, not read from PoE2. A spec states its area's two
  numbers and the asset they come from.
- **The pack's formation**: `packformation` has no Act 1 row; the game's 2.5 m spawn disc stands (`EnemySpawner.cs`).

## 3. Rarity and packs

**EP6. A pack's rarity is rolled for the pack** (`MonsterRules.RollPack`, through `PackRules.RollRarity`).

- **What a rare pack does to its members is in the client's text** (`keywordpopups` `MonsterMinion`,
  `AdditionalRareMonster`): its other members are its "minions" and take one modifier from each rare in the pack, and
  a larger rare pack can hold more than one rare (`monster-modifiers.md` EM14).
- **What a magic pack does is in the client's stat text**: every monster in it is magic
  (`map_all_monster_packs_magic_and_allow_rare_chance_%`: "all Monsters to be at least Magic";
  `map_number_of_magic_packs_+%`: "increased number of Magic Monsters").
- **Which member of a rare pack is the rare, and whether a magic pack shares one modifier set, is in no file and not in
  the client**: its code only shows the pack-rarity stats and labels a minion's name, so the server rolls it. That the
  server rolls it is an inference.
- **Captured PoE2 footage shows which member**: in every pack of more than one kind read, 8 of 22 campaign rares, the
  rare is the pack's leader, and the leader is its toughest kind by `ExperienceMultiplier`; never a member drawn at
  random. So the game's rule: a rare pack's rare is its toughest monster, the leader first on a tie.

The game makes every monster of a magic pack magic, sharing one modifier roll, and gives a rare pack one rare with
normal members who are its minions, each taking one of the rare's modifiers (`MonsterRules.MinionMod`, EM14; which one
it takes is provisional). A second rare is endgame pack size: named, not built. The composition is the pack's own
whatever its rarity, and the spec says which member takes the rarity. The rule as built is in `Docs/CombatMaths.md` §4
("Pack rarity's monster"). PoE2 shows the named rare (XC14 in `references/principles.md`) as a rare with one or two
authored mechanics: a monster-modifier row (`monster-modifiers.md` EM8).

**EP7. A rare's minions never out-live a magic monster of their tier** (G5 in `references/principles.md`; GGG, as
reported in the press, cut rare minions' "incredibly high" life by ~60%).

**EP9. A spawner is a set piece, and a strongbox a source of packs** (`tablemonsterspawners` 298 rows,
`monsterspawnergroups` 16 with `monsterspawnergroupsperlevel`, `strongboxpacks` 72). A spawner object releases its
monsters when triggered (Act 1's `SpawnerWerewolfProwlerBasic` releases a Werewolf Prowler; Act 2's ambushes and
Betrayal's encounters count theirs by level); a strongbox releases `strongbox-*` packs of `monsterpacks` when opened.
A spawner's monsters are a pack list like any other (EP1) and its counts the spawner's row; where it stands and what
triggers it are level design's (EP8). Strongboxes are an encounter type the game hasn't got and may adopt in the future
(`poe2-encounter-baseline.md` §1a).

## 4. Where packs stand: level design's

**EP8. Density, placement and spacing are level design's**: how many packs an area holds and where, 21 m apart, no
packs on chokepoints, and where in a room a point stands (a `ranged_pack` point at a big room's far side). Game design
gives the packs, their sizes and rarity chances.

**Every pack point draws from the area's whole list by weight**, whatever its kind or where it stands, as PoE2's points
do: PoE2's points carry no ranged kind. So a point's kind never picks a pack, and how many ranged packs an area meets
is its list's weights, which are game design's. There is no rule keeping ranged packs out of corridors: that was an
inference, not PoE2's. A pack's size on a layout marker is the pack's, not the marker's.

**EP8a. A point's id says what stands there, in PoE2's grammar.** The forms are PoE2's data; their reading is an
inference, because the client has no reader of them, so they are the server's. A room's group-0 points are the pack
spots:

- empty draws the area's whole list;
- `magic` or `rare` forces the rarity;
- a pack id (PoE2's or ours) stands that pack at any weight, 0 included;
- `force:` places it where the spawn ring finds no room;
- a monster path is one monster;
- `mapboss#` is the boss's spot and `killzone=N` no spawn.

Groups 1 and 2 are chest spots (`PackPoints`, `Core/World/PackPoints.cs`). The forms were counted over the installed
client's 15,582 rooms (client 0.5.5.10): `out/f2pf_point_ids.txt`. The full table of forms and what each stands is
`Docs/Specs/encounters/SPEC-052-monster-packs.md` §4.3. The population runs after the generator's last pass on its own
stream, and places each member by zone generation's spawn ring on the walk grid, never by a nearest-spot move. Which
pack stands there is game design's; where a body may stand is zone generation's.

## 5. The game today

A pack is content (`MonsterPackDefinition`, `Content/Monsters/Packs/<Area>/`, ids `pack.<area>_<name>`) and its rules
are pure C# (`Core/World/PackRules.cs`, with `PackData` and its types beside it: size, class, band, the point's draw,
the roll, the rarity's holder). Every area lists its packs with PoE2's weights (`AreaDefinition.Packs`), and the
area's band is the list's. `EnemySpawner.SpawnPack` spawns a drawn pack from its pack point's own stream
(`PackRules.Stream`: the area's seed and the point's number); every point draws from the whole list
(`PackRules.Choose`); the levelling model rolls the same packs (`LevelPacing.Pack`). The spec is
`Docs/Specs/encounters/SPEC-052-monster-packs.md`: the pack definition, the area's weighted list and its band, rarity
on the toughest monster, every pack point drawing the whole list, and today's monsters cast into PoE2's packs at their
area's level (its §4.5; the Culverts' four from the Grelwood). The numbers as built are in `Docs/CombatMaths.md` §4
("Pack size", "Pack rarity's monster").

Today's 27 monsters are temporary but follow every rule: they are cast into PoE2's packs at their area's level by
`kru3_stand_ins.py`, and take leaders from their nearest PoE2 varieties' packs where a pack needs one. A new pack is
made with that script's casting or by hand (Assets > Create > ARPG > Monster Pack) and listed on its area;
`MonsterPackContentTests` and `PackSizeContentTests` check it.
