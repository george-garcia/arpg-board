# Stats and modifiers: the store, its side channels, and how to express an effect

What a number is in this game's code, how it combines, and which way an effect is written so it lands the same way every
time. Read before adding a stat, a modifier, a tag, a support line, a tree node or anything that changes a number in a
fight. The formulas themselves are in `Docs/CombatMaths.md`; this file is about where they live and what shape they
take. The recipe for adding a stat end to end is in `recipes.md`; the combat order is in `combat-pipeline.md`.

The stat model is an open choice: the folded sheet, the five-field modifier and the 64-bit all-of mask stay as built.
Nothing here widens the store; §7 lists the options with their costs.

In web terms: `StatSheet` is a reducer that folds every modifier into running totals as it arrives, and a read is a
selector over those totals. Where it breaks: the reducer keeps no log of which action gave what, so one source cannot be
undone alone; the whole state is rebuilt instead.

## 1. The store as built

| Piece | Where | What it is |
|---|---|---|
| `StatId` | `Assets/Game/Core/Stats/StatId.cs:8` | one closed enum, used as an array index; content stores it by number, so a stat is appended after the last member and never renumbered (`:4-5`); `Stats.Count` names the last member by hand (`:254`); a dead member stays (`AdditionalRounds`, `:190-194`) |
| `Modifier` | `Assets/Game/Core/Stats/Modifier.cs:20-49` | a readonly struct: `Stat`, `Op` (`Flat`, `Increased`, `More`, `:3-11`), `Value`, `Max` (the high end of a flat range), `Condition` (a `Tags` mask). No source, no flag or override op, no "per X" |
| `StatSheet` | `Assets/Game/Core/Stats/StatSheet.cs:13` | five float arrays (`:15-20`) that unconditional modifiers fold into on `Add` (`:74-94`); conditional ones kept in a list with their scale (`:21-22`, `:76-81`). Final value = (base + flat) x (1 + increased) x more (`:162-165`). A read with a context walks the conditional list once for each op (`:105-135`, `:167-178`); `GetNamed` reads only damage-over-time lines (`:142-153`) |
| `Tags` | `Assets/Game/Core/Stats/Tags.cs:17-94` | one `[Flags] long`: what a skill is, the weapon, the ailment, the damage type, the target's state, the user's state; 46 of 64 bits named. A condition is met only when **every** tag is present (`TagSet.Meets`, `:99-102`) |
| `CharacterStats` | `Assets/Game/Core/Progression/CharacterStats.cs:14` | the character's sheet, rebuilt whole when dirty (`:38-41`, `:58-65`, `Rebuild` `:93-155`); item lines split by scope (Local into the item, Hand kept with the weapon, Global on the character, `:9-12`, `:184-199`); life, mana and accuracy set last, from the attributes (`:150-153`) |
| A hand's lines | `CharacterStats.cs:277`, `:284-288` | `WeaponHand.HandModifiers`, added to one attack's own copy by `ApplyTo`, never to the character |
| A skill's sheet | `Assets/Game/Core/Progression/Supports.cs:165-195` | `SkillBuild.Build`: a copy of the user's sheet (`:168`), then the skill's lines (`:169`), its tree's active nodes (`:171`), its working supports (`:190`), in that order; "nothing shared is ever changed" (`:148-149`) |
| Supports | `Supports.cs:9-67`, fit `:90-107` | pure data: `RequiresAny`, `RequiresAll`, `Excludes`, `ExclusiveGroup`, `AddedTags`, modifiers that grow with the gem level (`AtLevel`, `:44-67`); fit judged once against the skill's tags after its tree, so "a support never makes another fit" (`:185-186`) |
| Content's modifier | `Assets/Game/Data/Definitions/ModifierEntry.cs:6` | the Inspector form, converted to the Core struct at load |

## 2. Beside Path of Building and PoE2

Path of Building for PoE2 v0.23.1 is the baseline for how modifiers are named, scoped and combined. PoE2's client
(build 0.5.5.10) is the baseline for the run-time shape (`Docs/Reference/PoE2/player/02-stats.md`, cited as ch.02).
Each difference has a line in `player-ledger.md`.

| Aspect | Ours | Path of Building | PoE2's client (ch.02) | Ledger |
|---|---|---|---|---|
| A stat's identity | ~122-member C# enum, floats | a string name | 27,299 int stats, op and condition spelt in the stat's name (§2) | L-016, L-017 |
| Ops | Flat, Increased, More | BASE, INC, MORE, OVERRIDE, FLAG, LIST (and MAX in Combine) | one int a stat; combination lives in each virtual stat's calculator (§7.4) | L-016 |
| Condition | one all-of mask | `flags` all-of, `keywordFlags` any-of by default, tag list (Condition, PerStat, SkillType...) | context flags gate which calculators a container runs (§8) | L-019 |
| Source | none | on every modifier; `Tabulate` explains a number | every contribution keyed {kind, id}; `RemoveSource` (§6.1) | L-013 |
| Change | rebuild the whole sheet when dirty | rebuild the whole environment on any change, caches bolted on | incremental: changed stats queue their dependents, recomputed in a fixed topological order; an unchanged result stops (§6.2) | L-012, L-014 |
| Stats from stats | set by hand in order inside `Rebuild` (`CharacterStats.cs:150-153`) | PerStat reads earlier outputs | a registry of 4,492 calculators, sorted at start-up, with a cycle check that throws (§7.1, §7.3) | L-019 |
| A skill's stats | a copy of the user's at each use (`Supports.cs:168`) | a child store whose parent is the actor's (prototype chain) | a child container linked to the owner's; reads fall through; re-based when the owner changes (§11.1) | L-015 |
| Local and hand lines | scope per affix line (`CharacterStats.cs:9-12`) | weapon-specific cfgs per hand | `IsLocal`, `IsWeaponLocal` on the stat row; per-hand alias stats (§10) | L-018, L-022 |
| Scaling a modifier | `Add(modifier, scale)` scales every op (`StatSheet.cs:74-94`) | n/a | only scalable, non-flag stats scale by (100 + effect) / 100 | L-023 (a comparison not yet made) |
| Who computes | everything, locally | everything (a calculator) | the server sends an object's totals; the client computes skills, actions, trees and a what-if copy (§9.4, §13) | L-020, L-021 |

What follows from the table: ours is Path of Building's modifier narrowed (an enum name, three ops, one all-of mask, no
source), stored the cheap way (folded totals). The narrowing is why the side channels of §4 grew.

## 3. Rules

**One modifier type and one combining rule.** Anything that changes a number an actor or a skill reads (gear, passives,
supports, tree nodes, buffs, monster mods) is a `Modifier` added to a `StatSheet`, and its value is read through `Get`,
`Evaluate`, `GetFlat`, `GetIncreased` or `GetMore`. No other code invents its own (base + flat)(1 + inc)(more). A formula
that combines a stat's parts by hand with something passed in (as `SkillTiming.Cooldown` adds a passed increased to the
sheet's, `Supports.cs:333-336`) names its Path of Building line beside it.
Check: `rg -n 'GetIncreased\(|GetMore\(' Assets/Game --glob '!Assets/Game/Core/Stats/**'` lists every hand combination;
each new hit in a diff carries its Path of Building or spec source on its line.

**Express an effect in this order of preference, and stop at the first that holds it:**

1. a modifier on an existing stat (with a condition if it applies only sometimes);
2. a new stat, if no stat means it (a new `StatId`), including a switch stat;
3. a tag: a skill tag a support or modifier reads, or a condition tag the hit sequence sets;
4. a parameter change on a skill definition field (`ParameterChange`,
   `Assets/Game/Core/Progression/SkillTrees/ParameterChange.cs:7`);
5. a named behaviour (`NodeBehaviour`, `SkillTrees/NodeBehaviour.cs:8`; 57 keys in `SkillTreeBehaviours.cs`), translated
   to a plain struct where it is read.

Each step down costs more: a modifier needs no code, a parameter four hand-written edits, a behaviour a branch in
`SkillUser` that every later skill must be read against. Path of Building's own rule is the same: "numbers, tags, shapes,
timings and stat lists are data; a new verb is code". Check: the measured sheet's hub-file row shows a behaviour that
grew `SkillUser*.cs` instead of using a stat.

**A boolean that joins a hit struct, or a multiplier that joins a signature, carries a written reason.** Its doc comment
says why no stat, condition or tag can hold it (usually: it belongs to one hit and not to every hit of the use, or it is
the other actor's state at the moment of the hit). Today's: `HitInfo`'s `Rupture`, `NoBleed`, `Ignites`, `NoIgnite`,
`Bleeds`, `Payoff` (`Assets/Game/Gameplay/Combat/Combat.cs:27-40`), `AilmentHit`'s four
(`Assets/Game/Core/Combat/Ailments.cs:139-145`), `takenMultiplier` (`HitResolver.cs:166`), `recoveryLimit` and
`recoveryRate` (`HitResolver.cs:91`), `recoveryIncreased` (`Supports.cs:333`). Each appears to have been added for one
tree node or one monster mod (read from the code's history, not verified line by line).
Check: `rg -n 'public (bool|float) ' Assets/Game/Gameplay/Combat/Combat.cs` and the same on `Ailments.cs`'s `AilmentHit`.
A machine check worth adding: an architecture test listing the fields of `HitInfo` and `AilmentHit` against an allow-list
with reasons, as `AllowedHotPathWork` does.

**Undo by rebuilding, never by subtracting.** With no source on a modifier (`Modifier.cs:20-26`), a change of gear,
passives or a buff marks the sheet dirty and `CharacterStats` rebuilds it (`CharacterStats.cs:93-155`). No code adds a
modifier's inverse to take it back out: a More cannot be undone exactly in floats. Every new input to `CharacterStats`
sets `_dirty` when it changes, as `HasOnslaught` does (`:47-56`). The bug to expect is a stale total.
Check: `rg -n 'Add(Range)?\([^)]*-1f' Assets/Game/Core Assets/Game/Gameplay` finds none; a test per new input that the
sheet changes after it changes.

**A yes-or-no that content grants is a switch stat, not a field.** "Above 0 means on" stats travel on the sheet with
every other line and need no new code path: `CrushOnHit` (`StatId.cs:178-179`), `AllDamageCanIgnite`, `...Shock`,
`...Chill` (`StatId.cs:242-247`, read at `Ailments.cs:266`). PoE2 does the same with int stats
(`all_damage_can_ignite_freeze_shock`, ch.02 §6.1). Its summary starts "Above 0," so a reader knows it is a switch. A
stat whose sources combine by another rule than summing (Onslaught on kill takes the longest line,
`CharacterStats.cs:201-212`; the bar's maximum heat picked out of tree nodes, `:157-180`) is special-cased only with the
spec that says so named beside it.
Check: `rg -n 'Above 0' Assets/Game/Core/Stats/StatId.cs` lists the switch stats;
`rg -n 'modifier.Stat == StatId\.' Assets/Game/Core/Progression/CharacterStats.cs` lists the special cases.

**Never write into a shared sheet.** A skill's, a hand's or a use's lines go on a copy (`SkillBuild.Build`,
`Supports.cs:168`; `WeaponHand.ApplyTo`, `CharacterStats.cs:284-288`; the use's own copy, `SkillUser.cs:305-308`), never
on the character's or another skill's. In Gameplay, `Stats.Add` on an actor appears only where a monster is set up from
its definition (`Assets/Game/Gameplay/AI/EnemyBrain.cs:508-509`) and on the use's own copies (`SkillUser.Held.cs:150`,
`:154`).
Check: `rg -n '(Sheet|Stats)\.(Add|AddRange|SetBase)\(' Assets/Game/Gameplay Assets/Game/Presentation` lists those four; a
new hit is an exception that needs a reason.

**Context is built once per hit, in the one sequence.** A hit's context is its tags (the skill's plus its weapon's) OR
the attacker's and the target's conditions at the moment it lands (`Combat.cs:152`; the simulator's copy
`Assets/Game/Core/Balance/FightSimulator.cs:844-846`). The skill's own tags are settled once a use, at the rebuild
(`ActiveSkill.cs:85`, from `SkillBuild.Build`). No other code ORs condition tags together.
Check: `rg -n 'ConditionsOf\(|AttackerConditions\(' Assets/Game` finds only `Combat.cs`, `FightSimulator.cs` and
`CombatRules.cs:112`'s definition.

**A stat that depends on stats is set after its inputs, in one stated order, with no cycle.** Today that order is the
code order of `CharacterStats.Rebuild`: gear, the tree allowance and Onslaught first, then life, mana and accuracy from
the attributes (`CharacterStats.cs:150-153`). A new derived stat goes in `Rebuild` after every input it reads, with a
comment naming them. PoE2 sorts its calculators once at start-up and refuses a cycle ("Circular virtual stats dependency
detected", ch.02 §7.3); ours has no registry, so the order is a fact a reader must check.
Check: read the diff of `CharacterStats.Rebuild`. A test worth adding: rebuilding with the equipped items in another
order gives the same totals.

**Keep the lists a number was built from when something must explain it.** A modifier has no source field, so code that
needs "where does this number come from" (a tooltip breakdown, the strongest of a kind) keeps the lists it built from,
as `CharacterStats` keeps `_lines` and `_handLines` (`:22-23`), and never reconstructs sources from the folded arrays.

**A stat is appended, never renumbered.** `StatId` takes implicit values and content stores the number (an affix pool
asset holds `Stat: 46`), so a new stat goes **after the enum's last member**, never at the end of an earlier group, where
it would renumber every member after it and silently turn existing modifiers into other stats. `Stats.Count` moves with
it (`:254`), and a stat no longer used stays as `AdditionalRounds` does (`:190-194`). A new tag takes an unused bit
(`Tags.cs:14`).
Check: `git diff -U0 origin/main -- Assets/Game/Core/Stats/StatId.cs Assets/Game/Core/Stats/Tags.cs` shows only added
lines (and the `Count` line), and every added `StatId` line comes after the last member `origin/main` has. An added line
in the middle passes the first test and still renumbers: read the hunk's position.

**A scaled modifier goes through the scale argument.** Support growth makes new values (`SupportData.AtLevel`,
`Supports.cs:44-67`); anything that scales a source's effect ("x% increased effect") uses `StatSheet.Add(modifier, scale)`
(`StatSheet.cs:74`) and says in its comment which ops and stats it scales. PoE2 scales only scalable, non-flag stats; ours
scales every op, and the comparison has not been made.
Check: `rg -n 'Add\([^)]*,\s*[a-z][A-Za-z]*\)' Assets/Game/Core/Stats Assets/Game/Core/Progression`.

## 4. The seven side channels, and when each is justified

One `Modifier` serves most of the game, but seven other ways to change an outcome sit beside it. A new use of one is
justified only by the test in the third column; otherwise it is a modifier.

| # | Channel | Where today | Justified when |
|---|---|---|---|
| 1 | `ParameterChange` (Set, Add, Multiply on a `SkillParameter`) | `SkillTrees/ParameterChange.cs:7`, `ParameterOp.cs:4` | the value is a field of one skill's definition (a geometry, a count of its own pieces) that no gear or support may change; if anything else could change it, it is a stat |
| 2 | `NodeBehaviour` keys | `SkillTrees/NodeBehaviour.cs:8`; 57 keys, `SkillTreeBehaviours.cs` | a new verb no stat, tag or parameter can say; read in `SkillUser` and turned into a plain struct there |
| 3 | `MonsterModEffects` fields | `Assets/Game/Core/Combat/MonsterModPool.cs:58`; copied to the sheet by `MonsterRules.ApplyMods`, `Monsters.cs:240` | the mod's effect is something Gameplay does (an aura, a pulse), not a number on the monster's hit or defence; a number goes to the sheet through `ApplyMods` |
| 4 | `MechanicModifier` | `Assets/Game/Core/Mechanics/MechanicModifier.cs:8` | the number belongs to an area, not an actor (PoE2 keeps area stats in a plain stat list, ch.02 §5.1) |
| 5 | Multipliers passed as arguments | `HitResolver.cs:91`, `:166`; `Supports.cs:333` | the value is the other actor's state at that moment (shock on the target, an aura on the hero) and a sheet would need a rebuild per hit to hold it; reason in the comment |
| 6 | Booleans on hit structs | `Combat.cs:27-40`; `Ailments.cs:139-145` | the effect belongs to one hit and not to every hit of the use; otherwise a switch stat on the use's copy says it for all of them. Several of today's (`Ignites`, `Bleeds`) could probably be such stats (a judgement, not tried) |
| 7 | Switch stats and specially combined stats | `StatId.cs:178-179`, `:242-247`; `CharacterStats.cs:157-180`, `:201-212` | a switch: always; a special combination: only with the spec that names the rule |

Folding channels 3 and 5 to 7 back into the modifier is part of the open stat-model choice (§7).

## 5. Tags

**A tag is added only when a reader exists**: a modifier condition, a support's fit, or a rule in the hit sequence reads
it. It takes an unused bit inside its kind's range (skill kind 0-15, weapon 16-27, ailment 28-31, damage type 32-39,
target state 40-47, user state 48-63: `Tags.cs:20-89`), 18 bits left.
Check: `rg -n 'Tags\.<Name>' Assets/Game` finds a reader outside `Tags.cs`.

**Never a tag made for one pair.** A tag that exactly one support and one skill read is a per-pair switch: Path of
Building's 53 `SupportedByX` skill types are the warning. Say it with a stat, a parameter or a behaviour. Check: the
reader count above is more than two, or there is a written reason.

**A condition means "all of these" and nothing else.** Any-of and not exist only on a support's fit
(`Supports.cs:92-94`), never on a modifier (`TagSet.Meets`, `Tags.cs:99-102`). An any-of line is written as two lines only
where its tags cannot both be on one hit (a hit carries one weapon tag; inferred from `WeaponHand.ApplyTo`, one hand a
hit, `CharacterStats.cs:280-283`). Otherwise it is a design question, not something to work around in code.

**Damage-type tags say what a skill deals; scaling a type uses its stat** (`FireDamage` follows converted damage;
`Tags.cs:12-13`). **State tags are set only by the hit sequence** (`Combat.ConditionsOf`, `Combat.cs:108-119`;
`AilmentState.Conditions`, `Ailments.cs:599`; `CombatRules.AttackerConditions`, `CombatRules.cs:112`), never by content.
Check: `rg -n 'Tags\.(Target[A-Z]|FullLife|LowLife|FullEnergyShield|DualWielding|HoldingShield)' Assets/Game --glob '!**/Core/Stats/Tags.cs'`
lists every reader and setter; one that sets a state tag outside those three is a fault. Content stores tags as
numbers, so its assets are checked by the content validator, not by this search.

## 6. What a conditional modifier costs

Measured on 4 Dec 2026: a sheet with 40 unconditional modifiers and K conditional ones, half met, PlayMode in batch on
Mono, on a busy machine, medians, no garbage at any K.

| K | One `StatSheet.Evaluate` | One outgoing fire hit (`DamageCalculator.OutgoingHit`) |
|---|---|---|
| 0 | 0.015 µs | 0.32 µs |
| 16 | 0.145 µs | 1.38 µs |
| 64 | | 4.84 µs |
| 256 | 2.14 µs | 12.0 µs |

Why it grows: each full read walks the conditional list three times (`StatSheet.cs:105-178`); a one-type fire hit makes
about 27 walks (an estimate); one modifier costs about 2.6 ns a walk (measured from the slopes). At K = 16 and 1,000
hits a second that is about 0.02 ms a frame: small today.

**Cost any widening against this table before proposing it.** A change that makes reads dearer (a wider condition, a
per-X multiplier, a source walked on read), adds conditional lines a build carries, or makes a hit read more stats,
states in its design:

    hit cost ≈ 0.32 µs + K x W x (2.6 ns x the new per-modifier factor)

where W is the walks a hit makes (about 27 for one type, more per extra type) and K the conditional lines a realistic
build carries. Then re-run the probe `ProbeConditionalModifierCost`
(`Docs/Studio/research/engineering/gameplay/probes/ProbeConditionalModifierCost.cs.txt`, copied into
`Assets/Tests/Performance.Tests/` as `.cs` for the run) at K = 0, 16, 64, 256 and report both columns. No figure here is
a calibrated threshold.

**Reading a stat allocates nothing; a sheet is made once and refilled.** Reads are 0 B at every K. Copies allocate only
when a new sheet is made: `SkillUser.TryUse` makes one or two a use (`SkillUser.cs:305`, `:316`; about 5 KB a use). Two
kinds of sheet, kept apart:

- an **owner's or scratch sheet** (an actor's, a tooltip's, a calculation's working copy) is kept as a field and
  refilled with `CopyFrom` (`StatSheet.cs:45-56`);
- a **use's snapshot** is not, because hits still in flight hold it (projectiles keep `HitInfo.Stats`, and
  `GroundBursts.Raise` keeps the sheet it is given in each wall). Refilling one field on the next use would rewrite the
  last use's numbers, perhaps with another skill's or weapon's. A snapshot comes from a pool and stays leased to its use
  until its last consumer (the last projectile, wall or delayed hit) has finished, then goes back.

Check: `rg -n 'new StatSheet\(\)' Assets/Game/Gameplay Assets/Game/Core/Combat` finds field initialisers (`Actor.cs:49`,
`ActiveSkill.cs:48`), the gem tooltip (`Progression/GemTooltip.cs:314`, `:421`) and the use's two (`SkillUser.cs:305`,
`:316`); a new one on a per-hit or per-use path is a fault.

## 7. The stat model: the options

As built, the folded sheet, the five-field modifier and the 64-bit all-of mask stay. Do not widen the modifier, add an
op or a source, or change stat identity inside a feature. None of these is chosen:

| Option | What it is | Gains | Costs, the hit path first |
|---|---|---|---|
| (a) Keep the folded sheet | as built | free; fastest reads at low K | no breakdowns, no removal by source; side channels keep growing (§4) |
| (b) Add a source to every modifier | a sixth field, {kind, id} as PoE2's key; lists kept beside the folded arrays | breakdowns, "strongest of a kind", a tooltip that says where a number comes from | reads unchanged if the arrays stay the read path; memory and rebuild work; `ModifierEntry` and the schema change |
| (c) Widen conditions | any-of and not on a modifier; "per X" | folds channels 6 and 7 back in; Path of Building's lines copy one to one | every conditional walk does more per modifier; a per-X line reads another stat inside the walk, multiplying W |
| (d) Flag and override ops | Path of Building's FLAG and OVERRIDE as `ModifierOp`s, folded like the rest | switch stats and "longest line" rules become data | near zero on reads if folded; `ModifierText`, content schema |
| (e) PoE2's shape | contributions by source, derived stats as registered calculators in a sorted order with a cycle check, context masks (ch.02 §5 to §8) | reads become cached values (cheaper than today at high K); incremental change; order for stats from stats is a machine fact | the largest refactor; floats against ints is a question of its own; the sweep's hash moves |
| (f) PoE2's stat ids as content | thousands of ids, as data | one to one with the client's tables and Path of Building's map | weaker compile-time checks; every stat read by name or id |
| (g) Lists with sources as truth, folded sheets as a cache | (b) and (e)'s explanations with today's read cost | | cache invalidation to get right (the stale-total bug) |

Whichever is picked, the one-hit cost is re-measured with the probe before and after, and the checklist below is what
the chosen shape must answer.

## 8. Path of Building's checklist, the modifier items

| Item | As built | Rule here |
|---|---|---|
| A. one modifier record, one combining rule, one place | yes: `Modifier`, `StatSheet` (`StatSheet.cs:162-165`); seven side channels beside it | one modifier type; the order of preference; §4 |
| B. a source on every modifier | no (`Modifier.cs:20-26`) | keep the lists; option (b) |
| C. a read's context built once per use | the skill's tags once a use (`ActiveSkill.cs:85`); a hit's context once a hit (`Combat.cs:152`) | context built once per hit |
| D. conditions read live or invalidated by named events | read live every read (`StatSheet.cs:167-178`); the character's inputs by dirty flag (`CharacterStats.cs:38-41`) | undo by rebuilding |
| E. a declared order for stats from stats, no cycles | code order in `Rebuild` (`CharacterStats.cs:150-153`); no registry | stats from stats in one stated order; option (e) |
| F. tag vocabularies split by meaning, a validator for unknown and unused tags | one mask, kinds by bit range (`Tags.cs:20-89`); no validator | §5 |
| G. support fit as data, settled to a fixed point | data, judged once (`Supports.cs:185-186`); PoE2 re-runs to a fixed point (`player/03-skills.md` §3.4) | as built |
