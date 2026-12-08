# Encounters: bosses

What a boss spec holds: its numbers, its moveset, its phases, its base states, what its arena needs, and the rules a
boss fight keeps. PoE2's Act 1 bosses are read for the model and their numbers (the client's `monstervarieties`,
`grantedeffectsperlevel` and `metadata/monsters/bossbase.ot`, read at build 0.5.5.8). **Their names, looks and fights
are GGG's content and are never copied**: our bosses are our own, and they wait for the story. Template:
`templates/boss-spec.md`.

## 1. What a boss is (EB1–EB3)

**EB1. A boss spec starts from what the fight teaches** (G3 and G19 in `references/principles.md`: early bosses teach
one mechanic; encounters teach). Then the decision each skill forces (G1), then numbers.

**EB2. A boss's numbers: its nearest PoE2 boss row × the unique row.** The two parts are PoE2's data; composing them
this way is an inference. PoE2's Act 1 bosses are life 0.98–2.37, damage 1.33–4.0, XP 2.0–3.0 before the unique row;
the unique row is life ×29, damage ×0.65, XP +750%. PoE2's `bosslifescalingperlevel` is 0 at every level, so there is
no extra per-level boss term at 0.5.5.8. `bossbase.ot`'s `set_additional_life_scaling_index = 6` names that table:
index 6 of `additionallifescaling` is `BossLifeScalingPerLevel`. Its index 0, `additionallifescalingperlevel`, isn't
in the pinned schema and stays unread (`Docs/Studio/research/game-design/encounters/G_checked_tables.csv`). The game
keeps PoE2's unique rows for bosses (`Docs/CombatMaths.md` §4), and a new boss takes them the same way.

**EB3. A moveset is a list of skills, each a data row.** PoE2's Act 1 bosses carry 9–35 skills (the first, the
Riverbank's, 19), each with a cooldown (3–40 s) and a geometry row (`telegraphs.md` ET2). A spec lists every skill:

- its shape and size, its delay and its cooldown;
- its damage share and type, **from the borrowed row**: an attack's
  `grantedeffectstatsetsperlevel.BaseMultiplier` read as 1 + value / 10000, as Path of Building's exporter reads it
  (`Export/Scripts/skills.lua`); a spell's base damage stats. Where it can't be read or converted, the spec says so and
  the share is an open design question;
- whether it is avoidable, the decision it forces, and the phase it belongs to.

PoE2's bosses reuse monster skill rows (GGG said at ExileCon 2026: "monsters just reuse the same stuff over and over"),
so a boss may share a skill row with its area's monsters. Each skill's kind names its table, and its sizes, durations
and counts are its stat set's (`telegraphs.md` ET2a, ET2b): a summon's count is `number_of_monsters_to_summon` (the
Devourer's maggots 4, the Dread Servant's skeletons 3) and its monster the stat set's `alternate_minion` row of
`summonedspecificmonsters`.

## 2. Phases (EB4)

**EB4. A phase is a stance, a form or a weapon.** This is observed in PoE2's Act 1 bosses: they change stance (the
Miller's stance 2, `get_angry_01`, runs at 386.4 against 175: an enrage), change form (Count Geonor's wolf; GGG's own
comment in `baronhumanform.ot` reads "starting phase 2 of the fight"), or swap weapon (the Executioner's one to two
hands), and carry enraged copies of skills (the Crowbell). **When a phase starts isn't in any file** (it is in the
server's `.ais`): each boss spec proposes its thresholds as numbers players feel, each an open design question with a
recommendation. Where a phase moves the arena, the second room is level design's.

## 3. What every boss carries (EB5)

**EB5. The boss base's states are a boss spec's checklist** (`bossbase.ot`, its stats and GGG's comments in it):

- a life bar (`BossHealthBar`);
- an intro (the boss waits in one stance and turns on a proximity trigger);
- a door (1: a force field from aggro until death; 2: one that never reopens);
- arena or roaming;
- one or several bosses in the instance;
- a delay on its drops (1.8–7 s at Act 1);
- a checkpoint state `dead`;
- a corpse that can't be destroyed or consumed (`bossbase.ot` `set_corpse_cannot_be_destroyed` 1; the client's text:
  "Corpses of Unique monsters cannot be destroyed or consumed", `keywordpopups` `Corpse`).

The game today shuts the way on until the boss dies (`AreaRules.WayOnOpen`), which is door 1.

## 4. What its arena needs, for level design (EB6)

**EB6. The boss spec gives level design the arena's inputs.** A boss arena's room is level design's: it starts from the
boss definition (its attacks' reach and radii, its move speed, its summons) and builds the room, and it never sizes
the room from the boss's look. This craft supplies the inputs:

- the fight's kind: walled, open, shrinking or corridor;
- the **largest telegraph radius** and the **charge length**. Level design sizes the room from them: width ≥ 2 ×
  (largest radius + 5 m dodge); floor ≥ charge + 5 m. A charge's or leap's length is its stat set's
  `shield_charge_extra_distance`, `leap_slam_minimum_distance` and `skill_maximum_travel_distance` (`telegraphs.md`
  ET2b);
- its move speed;
- how long its hazards last (Act 1's bosses 10–30 s, `telegraphs.md` ET6);
- its summons and where they come from;
- whether a phase moves arenas;
- which rim props the fight uses (a design call: state it as an open design question with a recommendation).

Sizes are in metres, from PoE2's table units (10 ≈ 1 m): the Crowbell's bell slam is 103 × 35 units, about 10 × 3.5 m.

## 5. Rules the fight keeps (EB7–EB12)

**EB7. About two deaths a boss on a first attempt is intent, never a pass/fail check** (G3). **Only the boss resets**:
die to a boss and you respawn at its arena's entrance (`Docs/CombatMaths.md` §4, "Death penalty"). **No one-shots in
the campaign** unless the design says so or the character is far behind. **The one-shot check takes the maximum roll
and a crit**: the hit at its top spread × the monster crit's +30% (×1.3, `metadata/monsters/monster.ot`), against the
level's par life. A 5% crit is still a hit that lands.

**EB8. No damage sponges** (G6): length comes from phases and mechanics. No GGG source gives a fight-length or
time-to-kill band for bosses, so a boss spec's fight length is a number players feel: state it as an open design
question with a recommendation, beside the report-only estimate from the committed reports
(`Docs/Balance/BalanceReports.md`'s par TTK rows). Say which par loadouts the estimate ran on; never write "not run".

**EB9. No boss is locked down for good** (G10). The unique row gives −50% slow, curse and exposure, −75% knockback and
a 20% minimum move speed (Path of Building's `ConfigOptions.lua`; the client's unique row says the same,
`MonsterUnique9` `monster_minimum_movement_velocity_+%_excluding_stance` −80, read at build 0.5.5.8). The client's
text gives every monster a 25% floor: "monsters cannot be slowed below 25% of their base speed" (`keywordpopups`
`Slow`). A unique's freeze threshold is ×6 (`Docs/CombatMaths.md` §3). GGG's 0.2.0 patch notes say PoE2 grants
immunity past life thresholds against "semi permanently crowd controlled" bosses.

**EB10. Loot: the unique row, the boss's own mods, a first-kill guarantee.** Act 1's tier-2 bosses carry +1600% rarity
(`MonsterUniqueT2Boss`) and most a −690% quantity penalty; how they stack isn't in the data, so a boss spec states its
reading and the loot report checks it. The game's first-kill rare (`LootSystem.cs`) stays; a targeted boss pool gets
its drops-per-hour test.

**EB11. A specific resistance and a weakness, not all-resistance** (G9; GGG's 0.5.5 took all-resistance off four
bosses).

**EB12. Excluded** (`references/principles.md`): no heavy stun on a boss, no stun bar, no scripted stun beat (the
heavy-stun beat GGG showed on Odyg isn't ours, `exilecon-2026.md` §4). Aggravate is undecided: never assumed.

## 6. Every boss epic, and evidence

**EB13. Every boss is epic, as PoE2's; none of today's monsters is a boss.** GGG has said of PoE2 1.0 that "the new
minimum grade of a boss is epic" (ExileCon 2026; the quote is machine-heard). A boss carries an epic fight's moveset,
animation and effects, as PoE2's Act 1 bosses do (9–35 skills each; 13 area bosses in its areas' rows, with
Freythorn's King in the Mists besides, over 16 areas). A smaller fight is a named rare (XC14 in
`references/principles.md`; `monster-modifiers.md` EM8). The story is being rewritten and only the Waterlogged
Culverts has production story, so none of today's monsters is marked as a boss, and no boss spec is written before the
story is back. An area with no boss ends at its way on, as PoE2's Act 1 areas with none do (Ogham Farmlands and the
Manor Ramparts: `worldareas.Bosses_MonsterVarietiesKeys` empty). What the six former bosses become is an open design
question.

**EB14. Evidence for boss specs** (shown by GGG at ExileCon 2026; `exilecon-2026.md` §4): a boss that answers being
hit (Odyg's flamethrowers), a hazard that ailments the boss (charging through fire ignites him), a corridor fight that
pushes the player back (the Vermin Lord; the corridor is one of level design's fight kinds). These are ideas a spec may
use, never a rule. A boss's fantasy is an open design question: state it as a question with a recommendation, never as
a settled default.

**EB15. GGG's boss character sheet and its telegraph rules are not folded into this file.** They come from ExileCon
2026's boss design talk, studied in `Docs/Studio/research/game-design/P_exilecon_2026.md` §6 (full findings in
`Docs/Studio/research/game-design/exilecon-2026/X7.md`). `templates/boss-spec.md` is built from PoE2's data and the
rules above; read that study beside it when writing a boss spec.

## 7. The game today

No area has a boss. The six `Boss_*.asset` are out of play, kept on PoE2's unique rows as stand-ins for the boss
rules' tests (`BossFirstKillPlayTests`, `BossWavePlayTests`), and the proving ground calls up none
(`NoBossTodayContentTests`). They are on one template (`Gameplay/AI/BossBrain.cs`: a wave, a summon, curse pools;
fixed openers; one enrage at `EnrageAt` × life), spawned Unique with no modifiers (`EnemySpawner.cs`) in a generated
exit-room arena (`AreaGenerator.cs`). They have no phase list, no reaction to hits and no arena need. The generated
zones spawn no boss (`AreaGenerator.Zones.cs`). What becomes of this template is in
`Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md` §4. A boss spec that builds a rule here has no boss of
today's to move; it says how the stand-ins its tests use move onto the rule (the checks in
`references/encounters/checks.md`).
