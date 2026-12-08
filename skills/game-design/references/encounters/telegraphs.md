# Encounters: telegraphs and skill geometry

How a monster's or boss's attack shows where and when it hits, as data: its shape, size, delay, and the cue that warns
of it. The player's own skills are `skills-and-gems/readability.md`'s.

PoE2's figures here are read from the client's tables at build 0.5.5.8. The reader scripts named below are in the game
repo under `Docs/Studio/research/game-design/encounters/scripts/` (outputs in its `out/`); they read the tables through
`Tools/poe2/poe2_dat.py`. The game's fuller reading of the same tables is `Docs/Reference/PoE2/monsters/` (chapter 4,
animated objects and their events; chapter 6, skills), and `Docs/Reference/PoE2/monsters.md` §6 lists where it differs
from this file. Where they differ, the reference stands; the lines concerned say so below.

## 1. The rules

**ET1. Every damaging attack has a wind-up, an indicated area equal to its hitbox, and a way out; an unavoidable one is
marked and its exemptions listed** (G2 in `references/principles.md`; `skills-and-gems/readability.md` R1). A spec's
attack table has every column, for every attack, **every size in metres**: a size no file read holds is proposed in
metres and flagged, never left open. **PoE2 marks a boss skill that can't be blocked.** The client's text: "Some Skills
used by Bosses cannot be blocked. These are indicated by a red glow and audio cue during the windup of the Skill"
(`keywordpopups` `Block`). So an unblockable hit is one more exemption a spec lists, with its tell during the wind-up
(a placeholder until visual effects makes the permanent one, ET9), and that tell means nothing else in the fight (ET8).

**ET2. A skill's shape is data, copied from its nearest PoE2 skill row** (the client's `geometryattack`; the column
meanings used here are an inference): **shape** circle, cone, rectangle, ring or triangle; **size** (a radius or
length, a width or a ring's outer radius, a cone's angle); **delay** before the hit (ms). The reference calls the ring a
Donut and names the columns (`Docs/Reference/PoE2/monsters/06-skills.md` §4). PoE2's examples: a slam, rectangle
67 × 16 units at 450 ms; an ice nova, circle r 25 at 350 ms; a two-handed cone r 70 at 60°; three expanding rings
22/28, 28/36, 36/44; a death blast, circle r 17 at 132 ms. **10 table units ≈ 1 m** (`Docs/Reference/PoE2Sources.md`;
`Docs/CombatMaths.md` §4, "PoE2's units"); our specs give metres and the PoE2 row they came from. Fields and waves
(`geometrytrigger`: a count, a spread, a radius, an angle) are rows too.

**Where the hit is centred is part of its shape**: a slam centred on its contact point (the `.ao` contact's forward
position, e.g. the mud golem's 158 world units ≈ 1.6 m ahead) reaches its radius beyond that. The game places a
geometry skill by its row's placement reference (`Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md` §2.5); a
placement the game doesn't build is an engine gap the spec names.

**A monster's melee reach grows with its size** (`metadata/monsters/monster.ot`: `scale_melee_range_to_actor_scale` 1,
and `melee_swing_not_scaled_by_area_modifiers` 1, so area mods don't widen a swing). A rare's +10% size
(`monster-modifiers.md` EM1) lengthens its melee reach too.

**ET2a. A skill's kind names the table that holds it** (`grantedeffects.ActiveSkill` → `activeskills.Id`; the skill's
`grantedeffects.SkillID` is the first column of its kind's table; `pba2_act1_skills.py` →
`out/pba2_act1_skills.tsv`). Act 1's 133 variety rows (the Lost Catacombs' 16 among them) have 575 skills:

- 159 melee;
- 137 geometry attacks and spells (`geometryattack`);
- 63 empty actions (an animation that triggers another skill);
- 36 monster weapon projectiles (`monsterprojectileattack`);
- 30 geometry triggers (`geometrytrigger`);
- 15 monster spell projectiles (`monsterprojectilespell`);
- 15 ground-effect casts;
- 11 summons (`summonedspecificmonsters`, through the stat set's `alternate_minion`);
- 8 placed objects (`spawnobject`);
- 6 geometry projectiles (`geometryprojectiles`);
- 5 table charges (`tablecharge`);
- 4 mortars (`monstermortar`);
- 3 moving daemons (`movedaemon`);
- 4 beams (`triggerbeam`, `singlegroundlaser`);
- and dashes, leaps, effect-driven skills (`effectdrivenskill`) and scripted ones (`executegeal`) besides.

A melee hit has no shape row in these tables: this file took its reach to be the variety's attack distance and its
stat set's. The reference has since read a melee hit as a shaped pattern on the animation, scaled by the monster's
size, and that reading stands (`Docs/Reference/PoE2/monsters.md` §6; chapter 4). Most columns of the kind tables are
unnamed in the schema; a spec names the row and reads the shape from `geometryattack` and the numbers from the stat
set (ET2b). The reference names the columns the client reads (`06-skills.md` §4–§12).

**ET2b. A skill's sizes, durations, counts and distances are its stat set's stats** (`grantedeffectstatsets` constants
and `grantedeffectstatsetsperlevel`; `pba2_act1_numbers.py`):

- `active_skill_base_area_of_effect_radius` (the Devourer's vomit 15);
- `active_skill_area_of_effect_radius_+%_final` (the Fungal Zombie's death blast −40%, the Bearer of Penitence's slams
  +5% to +35%);
- `base_skill_effect_duration` (ET6);
- `number_of_monsters_to_summon`, `base_number_of_projectiles`;
- `melee_range_+` and `attack_maximum_action_distance_+` (reach);
- `leap_slam_minimum_distance` and `skill_maximum_travel_distance` (Draven's dash 46–64 units);
- `shield_charge_extra_distance` (the Miller's charges 0, 25, 50);
- `ground_slam_cone_angle_override` (Lachlann's slam 60° over a 100-unit radius).

Whether a geometry row's size is before or after the stat set's `+%_final` isn't established. The working inference is
before, as a skill's base radius. A spec gives both and says which it took.

**ET3. Telegraph by animation first; a ground mark only where the delay is longer than an animation can show**
(developers' stated practice, quoted in `skills-and-gems/readability.md` §2). Most of PoE2's attack rows have no delay
(most `_3` are 0): the body's wind-up is the warning, so the body must read, which is a requirement on lighting. **A
body-only cue is an exception to ET1's indicated area, stated per attack** (its wind-up and why the animation
suffices). A body-only attack that is learned, not reacted (ET5), is an open design question, or it gets a mark.
Wind-ups come from the variety's `.ao` contact times where read, never "half the attack time" when the file holds
them. The reference adds that many varieties' contacts are in the `.amd` alone, that a patterned hit's window is its
key frames, and that the commit point is not the contact (`Docs/Reference/PoE2/monsters.md` §6; chapters 4 and 5):
read a wind-up from there.

**ET4. An imminent hit reads by value and shape, not by colour alone; a lingering hazard may read by colour.** This is
the game's rule. In lighting's measurements PoE2's warnings sit 14–69 points over the floor. **The player's effects
never hide a monster's telegraph** (`skills-and-gems/readability.md` R5).

**ET5. A telegraph shorter than reaction plus escape can only be learned.** The reaction time of 0.2–0.25 s is recalled
and unverified (`skills-and-gems/readability.md`); the player's roll starts at 0.14–0.15 s (observed, same file). A
spec says which of its attacks are reacted to and which learned, from its wind-up and the roll's timing. PoE2's regular
monsters attack every 0.99–3.75 s and its bosses 1.5–3.54 s (`AttackSpeed`); its delayed hits wait 120–1550 ms.

**A projectile's warning is its flight**: its speed is `projectiles.ProjectileSpeed`. Act 1's monster and boss
projectiles run 375 (the Fungal Artillery's spore) to 1,800 (the Ancient Ezomyte's arrow, the Devourer's vomit),
mortars 750, the bosses' geometry projectiles 2,000–2,500, all with `CollisionRadius` 2. This file's reading of the
unit was an inference (world units a second, about 1 cm each); the reference has since read the unit in the client's
code (`Docs/Reference/PoE2/monsters/06-skills.md`, Reading 2 §2). A ranged attack's reacted-or-learned call reads its
speed against its attack distance.

**ET6. Hazards stay readable: damage area = visual, a few seconds, arenas uncluttered** (G8, a direction GGG has
stated). GGG's 4 s death pool is an example, not our number. Each hazard's duration is an open design question in its
spec, stated **with a recommendation** from its nearest PoE2 row (`base_skill_effect_duration` where it has one),
never left bare. An on-death mechanic or a mod's daemon is a hazard.

**Act 1's own durations** (the casting skills' stat sets; `pba2_act1_numbers.py`): a regular monster's ground hazard
lasts **4 s** (the Fungal Zombie's caustic ground, the Fungal Artillery's fungal ground, the Blood Cretin's,
Collector's and Carrier's living blood, the Venomous Crab Matriarch's caustic ground), the Cultist Witch's swamp 7.5 s;
a boss's lasts 10–30 s (the Devourer's vomit and Asinia's ghostflame 10 s, Lachlann's cold ground and Count Geonor's
sword zone 30 s), which shapes the arena (`bosses.md` EB6). The client's defaults where a skill sets none: Ignited
Ground 4 s and 2 m, Chilled and Shocked Ground 6 s (`keywordpopups`). So a regular monster's hazard recommends 4 s.
The surface is a `groundeffecttypes` row (53: ignited, chilled, shocked, caustic, living blood, fungal, tar, …), named
in the spec. Its art is `groundeffects`' and is never copied.

**ET7. At most one or two voice lines a dangerous skill** (S20 in `references/principles.md`; GGG said at ExileCon
2026: "Telegraphing is balance. Less is more"). Audio is later work; a spec names which skills get a line.

**ET8. A cue means one thing** (`skills-and-gems/readability.md` R6): the same shape and colour never warns of two
kinds of hit in one fight.

## 2. Effects

**ET9. A telegraph a spec needs is a placeholder**: it shows the hit's true shape and size and its timing, in the
plainest look that shows it, under `Docs/Engineering.md` §10 (GPU for visuals; a new particle system is a VFX Graph).
The spec's readability section marks it a placeholder; the permanent effect is visual effects' craft, and replaces it.
A monster's own dim effect is its identity and doesn't light it.

## 3. The game today

A monster on a PoE2 variety plays its skills on their PoE2 kind rows and times its actions by its animations: the
shape, placement, wave and cooldown of a geometry skill, a projectile's speed and a melee hit's pattern are the row's.
The rules as built are in `Docs/CombatMaths.md` §4 ("Monster action time and melee reach", "Monster skills' damage,
size and speed") and `Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md` §2.5–§2.8, which also lists the skill
kinds not built. A monster's telegraphed area reaches the screen through `EnemySpawner`'s events (`AreaTelegraphed`,
`AreaShaped`); the boss stand-ins' wave marks its line from `BossBrain.cs`. A spec that needs a kind, a shape or a
placement the game doesn't build names it as an engine gap, and says how today's monsters move onto what it adds.
