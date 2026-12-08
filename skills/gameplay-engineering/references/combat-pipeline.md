# The combat pipeline: a hit's stages, their one order, snapshot and live, triggers

How one hit goes from a skill's use to a life total: the stages, the one place their order is written, which values a
hit takes when the use starts and which it reads when it lands, how hits that make hits are kept from looping, and where
a new step goes. Read before touching `Combat.Hit`, `DamageCalculator`, `HitResolver`, `AilmentRules`, or the simulator's
`Hit`. The formulas and their numbers are in `Docs/CombatMaths.md` (§2 hits and defences, §3 ailments); this file is
about order and structure. The stat store a hit reads is in `stats-and-modifiers.md`.

In web terms: a hit is a request through a middleware chain whose order is fixed, the attacker's middlewares then the
defender's, each a pure function over a value object. Where it breaks: there is no response, only side effects on two
actors after the chain (life, ailments, stun), and it must make no garbage and replay from its seed.

## 1. The stages, in order, and where each is written

The **formulas** live in Core; the **order** is written in Gameplay's `Combat.Hit`
(`Assets/Game/Gameplay/Combat/Combat.cs:138-252`), "the one place damage lands" for player and monsters alike
(`:57-64`). The fight simulator writes the same order again in its own `Hit`
(`Assets/Game/Core/Balance/FightSimulator.cs:841-903`, "The same steps as the game's Combat.Hit", `:839`), calling the
same Core statics.

| # | Stage | `Combat.Hit` | Core formula | Simulator (`FightSimulator.cs`) |
|---|---|---|---|---|
| 0 | Base damage rolled to whole numbers, before any of the attacker's modifiers | the skill user, before the call (`SkillUser.cs:176` `RollHit`) | `DamageCalculator.BaseRange` (`DamageCalculator.cs:38-60`) | `roll(attacker.Damage)` `:848-850` |
| 1 | Target can be hit | `:140` | | (alive checks around `:888`) |
| 2 | Dodge roll's first part: miss before any dice | `:143-147` | `DodgeRollRules.Avoids` | none |
| 3 | The sheet the hit is made with: the use's, else the actor's | `:149` | | `stats` argument |
| 4 | Context: hit tags, attacker's and target's conditions, now | `:152` | `CombatRules.AttackerConditions` (`CombatRules.cs:112`) | `:844-846` |
| 5 | The attacker's mark on the target | `:155-159` | `MarkRules.OnTheMarked` (`HuntersMark.cs:113`) | none |
| 6 | Outgoing: conversion, gained as extra, increased, more, rounding, the multiplier, the critical strike | `:163-164` | `DamageCalculator.Outgoing` (`DamageCalculator.cs:194-203`; order in its header `:8-26`) | `:854-855` |
| 7 | The target's reduction of a critical bonus | `:165` | `CombatRules.ReduceCriticalBonus` | `:856-857` |
| 8 | Taken multiplier: shock, and wither from its caster | `:168-169` | | `:859` (no wither) |
| 9 | Accuracy distance; a knocked-down hero is defenceless | `:171-175` | `CombatRules.AccuracyDistance` | `distance` argument |
| 10 | Evasion (entropy), block, armour and resistance with penetration, damage taken, energy shield then life | `:176-177` | `HitResolver.Resolve` (`HitResolver.cs:165-204`: `Evades` `:267-277`, `Mitigate` `:234-258`, `TakenMultiplier` `:260-265`, `Split` `:284-329`) | `:860-861` |
| 11 | Not landed: an event, the brain told of a block | `:178-183` | | `:863-867` |
| 12 | A payoff armed, the damage taken | `:189-192` | | `:869` |
| 13 | Leech and life on hit | `:193` (`GiveLeech` `:336-345`) | `Leech.FromHit`, `Leech.LifeOnHit` | none |
| 14 | Death ends the hit | `:194` | | `:888` |
| 15 | Rupture | `:198-205` | | none |
| 16 | Crush | `:207` | `CombatRules.ApplyCrush` | `:889` |
| 17 | Ailments, from the hit before mitigation | `:209-219` -> `StatusEffects.ApplyHit` (`StatusEffects.cs:254`) | `AilmentRules.ApplyHit` (`Ailments.cs:249`) | `:890-892` |
| 18 | Stun, knock-down, knockback | `:221-249` | `AilmentRules.StunDamage`, `StunChance`, `StunDuration`; `HitReactions.Of` | `:894-902` (stun only) |
| DoT | A tick: resistance and damage taken, no armour, no penetration | `Combat.DamageOverTime` `:278-284` | `HitResolver.ResolveDamageOverTime` (`HitResolver.cs:211-226`) | `:604` |

The order follows Path of Building's offence and defence passes: base, added, conversion once down Physical, Lightning,
Cold, Fire, Chaos, increased and more by the final type, critical; then taken-as, armour and resistance, taken
multipliers, pools; ailments from the pre-mitigation hit. `DamageCalculator`'s header cites its lines.

**Where the two copies already differ**: the simulator has no positions, no dodge, mark, wither, leech, rupture, payoff
or knock-down. The arena (the real game on autopilot) and the bench disagreed on Blight by 8.8 to 9.5% and Cinder Wall
by 5.9 to 8.2% at every cell when read on 4 Dec 2026: a symptom of two sequences and three readers of a skill.

## 2. Rules

**The order of a hit's stages is written once, in `Combat.Hit`; the simulator's `Hit` is its declared copy.** A change
to the order, or a new stage, edits `Combat.Hit` and `FightSimulator.Hit` in the same change, or says in the simulator's
comment why the simulator leaves it out (as it leaves out positions and leech today). A formula is never written in
either: it is a Core static both call (`DamageCalculator.cs:191-192`, "so the two can't drift apart"). Ending the second
copy (one sequence in Core, each side supplying its actors) is a target refactor (`architecture.md` §3).
Check: a diff naming `Combat.cs` without `FightSimulator.cs` (or the reverse) needs the written reason. A machine check
worth adding: a Core test that runs one seeded hit through the simulator and through the Core statics in `Combat.Hit`'s
order and compares outcomes.

**A hit is a value through ordered stages; the stages are pure.** `HitInfo` (`Combat.cs:10-55`) and `DamagePacket` are
structs passed by `in`; every stage that decides a number is a Core static taking its settings as parameters
(`HitResolver.Resolve(rules, ...)`, Engineering §1). Side effects on actors (life, events, ailment state, stun) happen
only in `Combat.Hit` after the numbers are known, and dice come only from the `GameRandom` it was handed (`Combat.cs:68`,
Engineering §4).
Check: `Architecture.Tests` already holds Core free of Unity and static state; purity of a new stage is read by eye.

**One path for every hit, player's and monster's.** Every skill, projectile, monster attack and hazard that deals a hit
calls `Combat.Hit` (`Combat.cs:57-61`); damage over time calls `Combat.DamageOverTime` (`:278`). No system resolves a hit
itself.
Check: `rg -n 'HitResolver\.Resolve\(' Assets/Game` finds only `Combat.cs` and `FightSimulator.cs`.

**Each effect kind declares snapshot or live, in its doc comment, and a test pins it.** "Snapshot" is a value copied
when the use starts (or the effect is applied); "live" is read when the hit lands or the tick falls. Today's choices are
the table in §3. A new effect kind adds its row and a test that changes the value between start and landing (a gear
swap mid-use, a buff ending before a projectile lands). GGG removed snapshotting of persistent effects in 2014 for
balance, clarity and design freedom. Snapshots invite gear-swap exploits; live values invite effects that change after
their owner dies. The choice should never fall out of where a number happened to be cached.
Check: `rg -n -i 'as the use starts|read at once|read as it|from the hit' Assets/Game/Gameplay/Combat` finds the
declarations; a new kind has one.

**Whatever outlives the use is handed the use's own copy, never the skill's sheet.** `ActiveSkill.Stats` is one sheet a
skill, rebuilt at the start of the next use (`ActiveSkill.cs:48`, `:78-85`; `SkillUser.cs:269`); the use's copies are
`_useStats` and `_offStats` (`SkillUser.cs:305-318`). A projectile, a ground burst or a wall keeps the `StatSheet` it was
given (`HitInfo.Stats`, `Combat.cs:22`; `GroundBursts.cs:33`; `GroundBursts.Walls.cs:35`), so handing it
`ActiveSkill.Stats` would let the next use's rebuild change a hit already in flight. Several reads fall back to the
skill's sheet when the use's copy is null (`_useStats ?? skill.Stats`, `SkillUser.cs:443`; `SkillUser.Rift.cs:30`;
`SkillUser.HeldTree.cs:176`, `:230`). The fallback is safe only while the use is running (reasoned from the code, not
tested).
Check: `rg -n '_useStats \?\? _?skill\.Stats' Assets/Game/Gameplay`; each place that hands the sheet to something lasting
is a fault.

**A hit made by another hit carries `Tags.Triggered` and starts no use.** Two of today's secondary hits do
(`ProjectileSystem.cs:740` Flashover's flare, `:1297` a discharge: "It is no cast: it carries Triggered, so nothing that
reads a cast reads it"). A death payoff's hit carries the use's own tags and the payoff itself, no `Triggered`
(`GroundBursts.Payoffs.cs:65-66`), so a kill by it arms the payoff again at `Combat.cs:189-192`. That chain is meant and
bounded: each enemy bursts once (it dies once), so a chain is at most the pack less one, and a test holds it. Damage
that is not a hit says "nothing triggers" (`Combat.cs:289-290` Bloodburst, which also cannot chain from what it kills;
`Combat.Spreads.cs:69`; `SkillUser.Beam.cs:150`). **A secondary effect that could make another of itself names its guard
in a comment and has an abuse-case test** (a monster the burst kills does not burst). PoE2 fixed as a bug that some
skills "were not considered triggered skills (and could therefore generate energy)".
Check: `rg -n 'new HitInfo\(' Assets/Game/Gameplay` lists every hit made (14 on 4 Dec 2026, monsters' included): each made
from another hit or a death carries `Tags.Triggered`, or its comment names its guard.

**Where a new step goes**, in order of work (Core with tests first, then Gameplay, then Presentation):

1. the formula as a Core static in its subject's rules class (`CombatRules`, `HitResolver`, `AilmentRules`), its PoE2 or
   Path of Building source in the comment, its tunable numbers on a settings object of `GameRules` (Engineering §2);
2. the call in `Combat.Hit` at the place Path of Building's pass puts it (§1's order): an attacker's step before stage
   10, a defender's inside `HitResolver`, an after-effect after stage 14's death check unless it is meant to pay on a
   kill (as the payoff, `:187-192`);
3. the same call in `FightSimulator.Hit`, or the reason it is absent;
4. an event raised for views with what they need to draw, never a call into Presentation;
5. a Core test of the formula and a play test of the order (`testing.md`). A new step moves the sweep's content hash, so
   the balance reports that depend on it are regenerated.

Check: the measured sheet's layer row shows Core touched before Gameplay, and its test row shows a Core test added.

**Nothing on the hit path allocates.** `Combat.Hit`, everything it calls and every per-hit loop (area queries, chains,
volleys) make no garbage (Engineering §5): no `new` of a class, list or closure, no LINQ, no strings. Scratch space is a
field grown once and kept (`Combat.cs:319-324`: the burst's colliders, order and caught list, cleared after use, `:315`),
physics queries are `NonAlloc` and sorted before dice are drawn per target (`QueryOrder`, Engineering §4). Measured:
stat reads 0 B; the game's own frame 0 B median in a fight, 15 KB on the frames a skill is used, from
`new StatSheet()` a use (`SkillUser.cs:305`, `:316`) and `ActorBodies.Of` in `HitArc` among others.
Check: `ArchitectureTests.PerFrameCodeDoesNotAllocateOrLookUpComponents` (`ArchitectureTests.cs:446`) scans only methods
named `Update`, `LateUpdate`, `FixedUpdate`, `Tick`, `LateTick` (`:645-652`), not `Combat.Hit`'s call graph. A machine check
worth adding: an EditMode test that runs `DamageCalculator.Outgoing`, `HitResolver.Resolve` and `AilmentRules.ApplyHit`
under `Is.Not.AllocatingGCMemory()` (the precedent is `Assets/Tests/EditorTools.Tests/ZoneLightsTests.cs:451-464`), and
the stress test's `GameAllocations` figure on the frames a skill is used.

## 3. Snapshot or live, effect kind by effect kind (as built)

| Effect kind | Snapshot or live | Where |
|---|---|---|
| A skill's stats (the character's, the skill's, its tree's, its supports') | rebuilt from the character's current sheet when a use starts, then copied for the use: **snapshot at use start** | `SkillUser.cs:269` -> `ActiveSkill.cs:78-85` -> `Supports.cs:168`; the copy `SkillUser.cs:305-308`, the off hand's `:316-318` |
| What the use reads as it starts: cost, use time, cooldown, an aura's slow on the hero | **snapshot at use start** | `SkillUser.cs:279-280`, `:294-296`, `:321` |
| The base damage of a hit | rolled when the hit is made, from the use's range | `SkillUser.cs:176` `RollHit` |
| The attacker's modifiers on a hit | applied when it lands, from the use's sheet, "so they can depend on the target" | `Combat.cs:6-8`, `:149`, `:163` |
| Conditions (target burning, user on low life, the mark) | **live at landing** | `Combat.cs:152`, `:156` |
| Shock and wither on the target | **live at landing** | `Combat.cs:168-169` |
| Projectiles, ground bursts, walls | keep the sheet they were handed: **the use's snapshot** | `Combat.cs:22`; `ProjectileSystem.cs:1011`; `GroundBursts.cs:33`; `GroundBursts.Walls.cs:35` |
| Ignite, bleed, poison damage | sized from the hit as it was dealt, before the defender's defences, when applied: **snapshot of the hit** | `Ailments.cs:262`, `:271`, `:278`, `:286` |
| An ailment's tick against the target | the target's resistance and damage taken **live at each tick** | `Combat.cs:278-284`; `HitResolver.cs:211-226` |
| Onslaught and other states on the character | **live on the character's sheet** (a rebuild when it changes), reaching a skill at its next use | `CharacterStats.cs:47-56`, `:145` |

PoE2 beside it: a damage package carries a shared pointer to a const stat container, so a hit keeps the stats it was
made with (inferred from the function's signature, `player/02-stats.md` §6.3), which is our use snapshot. But a skill's
container is a live child of its owner's, re-based on change (§11.1), where ours is copied once a use. Path of Building
stores the pre-mitigation hit for ailments, as `Ailments.cs:262` does.

## 4. Triggers and loop guards

**As built: no trigger system.** Nothing fires a skill from a hit, a kill or a filled resource; the hits a tree adds are
made by the system that owns the first hit and tagged `Triggered`. Loops are prevented by construction, feature by
feature, each with its own comment and abuse-case test.

**PoE2's machinery** (`player/03-skills.md` §10, build 0.5.5.10): skill types `Triggerable` (424), `Triggered` (124,
added by 24 supports), `InbuiltTrigger`, `Triggers`, `Meta`, `GeneratesEnergy`; energy is stats counted in hundredths
(centienergy); what stops a loop is data (115 supports exclude `Triggered`, 133 `Persistent`;
`skill_cannot_generate_energy`, `ignore_energy_gain_from_self`, `cannot_trigger_guard_skills`,
`ground_effects_cannot_trigger`; a cooldown on meta skills, which is inferred); `triggerstats` (175 rows) counts the
trigger stats a skill has, gated by spell, attack and curse. Whether a trigger fires is the server's and cannot be read.
Path of Building v0.23.1 has its trigger pass commented out, so it is no baseline for trigger rates.

**When a trigger path is built**: one entry every trigger passes, carrying its source, a depth, the triggering skill's
cooldown and a budget a frame, so the guard is a property of the system rather than of each feature (a design
judgement, not yet built or tested). `Triggered` stays the tag a support excludes and a resource refuses, as PoE2's data
has it. Until then, the rule above for secondary hits holds.

## 5. The evasion counter against PoE2's

Ours: a float counter on the defender (`DefenceState.Entropy`, `HitResolver.cs:10`), started at a random point drawn from
the combat dice on the first attack, adding the evade chance each attack and evading when it passes 1
(`HitResolver.cs:267-277`; on by `CombatSettings.EvasionUsesEntropy`, `CombatRules.cs:60`; `Docs/CombatMaths.md` §2's
"Evasion entropy" row has the design side). The simulator draws it from the attacker's `DefenceRoll` stream
(`FightSimulator.cs:861`).

PoE2's (`player/08-time-and-network.md`, read from the client's code at 0x141e7cce0): an integer per cent,
trunc(chance x 100), seeded from the defender's object id x 436 plus the attacker's skill id, stepped by Park-Miller mod
100, so client and server reach the same answer without sharing dice.

What the difference does (reasoned, not measured): our first-attack draw takes a number from the combat stream, so
whether a defender has been attacked yet moves every die drawn after it; PoE2's counter draws from no shared stream.
Ours stays as built. Adopting PoE2's way changes how often players are evaded early in a fight (a number players feel)
and moves the sweep's hash, so it is a behaviour change with its own plan, not a refactor.

## 6. Frame time

Gameplay steps on frame time. One-target damage agrees within 0.4 to 2.2% between 20, 60 and 240 frames a second, but
pack fights clear up to 19% apart, because movement, aiming and when a use starts depend on the frame (measured). The
dice and the damage maths do not. A fixed tick is an open choice; play tests are pinned to a frame rate
(`testing.md`). A new stage never reads `UnityEngine.Time`: it takes the time it is given.

## 7. What stays as built

- **The stat model.** The hit reads the folded sheet through `Get`, `GetIncreased` and `GetMore`; its cost grows with
  the conditional lines (`stats-and-modifiers.md` §6).
- **Timed effects.** Ailments are a fixed set on `AilmentState` (`Ailments.cs:453`), applied at stage 17; exposure and
  Crushed are fields with their own timers on `DefenceState` (`HitResolver.cs:17-22`). A new timed effect follows
  `recipes.md` on today's shape; one container with stacking rules as data (PoE2's buffs,
  `player/05-buffs.md`) is the target.
- **The pipeline's structure.** Folding the two hit sequences into one is a planned refactor, never a feature's side
  job, and it moves the sweep's hash.
