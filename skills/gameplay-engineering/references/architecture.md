# The architecture: ours, and the target

What the game's code is made of, how long each thing lives, where the seams are, which decisions stand and why, what
would run on a server, and where ours differs from PoE2. `Docs/Engineering.md` §1 to §5 hold the binding rules (layers,
systems not singletons, no static state, ticking, randomness, performance); this file adds the map and the direction.

"Target" below means the shape new systems are designed toward. Existing code moves to a target only as a planned
refactor (`refactoring.md`), never inside a feature. New code follows Engineering.md as written and the recipes; a new
system is designed toward the target so it does not have to move twice.

## 1. The yardstick, in one paragraph

PoE2's client builds every object the same way: an object type lists named components and sets their keys, a table row
supplies one variety's numbers, every number is a stat, and every behaviour is a class found by name. A player skill is
one class per action type on a shared base with named moments, and a use is a new object. One buff model serves every
timed effect. Text is data keyed by stat ids. Input is a request. What decides an outcome someone could profit from is
the server's. `poe2-model.md` gives each of these with its page.

## 2. Lifetimes

| Lifetime | Starts / ends | What lives there today | Rule | Check |
|---|---|---|---|---|
| **Process** | the game starts / quits | nothing of ours | Nothing is cached in a static (Engineering §1) | `Architecture.Tests`' static-state rule |
| **Session** | the game scene's bootstrap / leaving to the menu | the session seed and its streams (Engineering §4), `PlaySession` (`Assets/Game/Core/Progression/PlaySession.cs`), `SessionCarrier` across an area change (`Assets/Game/Bootstrap/SessionCarrier.cs`), the player's progression (`Assets/Game/Gameplay/Progression/PlayerProgression.cs`) | A thing that outlives an area is made by the bootstrap and handed down; it never finds its way back by a scan (the one `SessionCarrier` exception is Engineering §1's) | the lookup rule's allow-list |
| **Area** | an area is built / the scene unloads | the area's systems (`Flooding`, the spawner, ground effects, projectiles), the scheduler (`Assets/Game/Gameplay/AI/TickScheduler.cs`) | An area system is owned by the area and dies with it; nothing of an area survives into the next but what the session carries | the area-change play tests |
| **Actor** | an actor is made or taken from its pool / put back | `Actor` and its components (`Assets/Game/Gameplay/Actors/Actor.cs`), `StatusEffects` (`Gameplay/Combat/StatusEffects.cs`) | An actor's state is cleared by its own `Clear` when it goes back to the pool, never by whoever took it out | the pool's play test spawns, kills and respawns |
| **Use** | a skill's use starts / finishes or is cancelled | today fields on `SkillUser` (`_useStats`, `_offStats`: `Gameplay/Combat/SkillUser.cs:305,316`), one use at a time | What a use needs (its stats, its aim, its outcome) is the use's, not the user's: new code keeps a use's state in one struct or object it passes along, never in more fields on `SkillUser`. PoE2 makes a new action object per use. Each new field on `SkillUser` needs a written reason | the measured sheet's lines added to `SkillUser*.cs` |

## 3. The systems and their target shapes

| System | Where | Target |
|---|---|---|
| The composition root | `Assets/Game/Bootstrap/GameBootstrap.cs` (770 lines; root and session controller at once) | wiring only; the session's flow (saves' timing, travel, pause) moved into a Gameplay object |
| Ticking and the clock | `Gameplay/AI/TickScheduler.cs`, `TickGroup.cs`, `GameClock.cs` | one clock handed over; Presentation's tickables on a scheduler of their own; a fixed step only if one is chosen (§6) |
| Input to commands | `Gameplay/Commands/*` (six files, device reads in each) | input readers that make commands shaped as PoE2's request |
| Where a hit lands | `Gameplay/Combat/Combat.cs:138` (`Hit`), Core's `HitResolver`, `DamageCalculator`, and the simulator's copy `Core/Balance/FightSimulator.cs:841` | one hit sequence in Core, which the game and the simulator both call (`combat-pipeline.md`) |
| The skill runtime | `Gameplay/Combat/SkillUser*.cs` (nine files), `ProjectileSystem.cs`, `GroundBursts*.cs` | a skill's behaviour as units behind one interface, registered by key, a use as its own object (PoE2's action classes) |
| Timed effects | `Gameplay/Combat/StatusEffects.cs`, `Core/Combat/Ailments.cs`, `Onslaught.cs`, `SkillDebuff.cs`, `MonsterAura.cs` | one container of instances of definition rows, with the merge rule a column (PoE2's buffs) |
| Stats and modifiers | `Core/Stats/StatSheet.cs`, `Modifier.cs`, `StatId.cs`, `Core/Progression/CharacterStats.cs`, `Supports.cs` | contributions keyed by source; a skill's sheet a child of its user's. What each stat means is the maths pages' |
| Content baking and migrations | `Data/Definitions/ContentCatalog.cs`, `Editor/Content/ContentMigrations.cs` | one migration file a feature, or a schema id a feature, so parallel changes stop colliding |
| Saves | `Core/Saving/CharacterSave.cs`, `Data/Saving/*` | a section a system; marked the server's |
| Gameplay's events | 125 `public event`s in Gameplay | typed payloads that carry what a view needs (`events-and-seams.md`) |
| Monsters | `Gameplay/AI/EnemyBrain*.cs`, `BossBrain.cs`, `EnemySpawner.cs`, Core's `Monster*` | the model in `Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md`; then one model of "an actor uses a skill", or two on purpose (§6) |
| The balance simulator and sweeps | `Core/Balance/**`, `Assets/Tests/Performance.Tests/SkillSweep*` | it calls the game's own hit and skill code instead of copying them. What it computes is defined by the specs |
| Items, loot, crafting | `Core/Items/**`, `Gameplay/Loot/LootSystem.cs` | rolls marked the server's |
| Screens | `Presentation/UI/**` | read Gameplay through view models, not the systems directly |
| The architecture tests and allow-lists | `Assets/Tests/Architecture.Tests/**` | deeper checks, each a report first (`judging-code.md`) |

Outside this craft, with only their seam to Gameplay covered here: rendering and lighting (`Presentation/Rendering/**`,
`Core/Rendering/**`), the zone generator (`Core/World/Terrain/**`), effect views (`Presentation/Feedback/**`).

## 4. The seams

### Rules new code follows today

These add practice on top of Engineering §1 as written. Each keeps a known gap from growing.

- **New gameplay code reads no input device.** A new control goes into the input readers in `Gameplay/Commands/` and
  reaches the system as a method call with plain values (a point, a bar row), the shape a command will take. Check:
  `rg -n 'Keyboard.current|Mouse.current' Assets/Game/Gameplay` adds no file outside `Commands/`.
- **New code reads time through `GameClock`, never `UnityEngine.Time`** (`GameClock.cs:25`). Check:
  `rg -n 'Time\.(time|deltaTime|timeAsDouble|unscaled)' Assets/Game/Gameplay Assets/Game/Core` adds nothing in the diff.
- **A new Presentation object that needs a tick does not register with Gameplay's `TickScheduler`.** It uses its own
  `LateUpdate` as a single object, or Presentation's own loop. Measured: the scheduler throws on a destroyed
  Presentation tickable (`TickScheduler.cs:116`) and draws its offsets from Gameplay's dice (`:56`). Check:
  `rg -n 'TickScheduler|TickGroup' Assets/Game/Presentation` gains no line.
- **A new event carries everything its views need.** A view never calls back into the system that raised it for more
  (`events-and-seams.md`).
- **A new rule that decides an outcome someone could profit from** (a roll, a hit's verdict, a buff's add, an object
  made, XP, a quest flag, anything saved) **is written in Core as a function of its inputs, with its randomness handed
  in**, so it can run on a server unchanged. Check: Engineering §4's randomness rule.

### The target seams

Seven rules the code is heading toward. `Docs/Engineering.md` does not state them yet, so none is in force: build to
Engineering.md as written, and never treat one of these as a rule a change can be failed on.

| Target | What it says | Evidence | The check it would become |
|---|---|---|---|
| **Player intent is data** | Gameplay acts on commands (walk to a point, use bar row N at an aim point, drink flask N, roll); one input reader per device turns keys and the mouse into commands, and nothing else in Gameplay reads a device | 18 lines reading `Keyboard.current` or `Mouse.current` in six Gameplay files (`ClickToMoveInput.cs` 6, `PlayerSkillInput.cs` 5, `DodgeRoll.cs` 3, `KeyboardMoveInput.cs` 2, `TownPortalInput.cs` 1, `PlayerFlasks.cs` 1) and a seventh importing the input system (`DodgeRoll.Sprint.cs`); `ClickToMoveInput.Update` is the second most complex member of the game, 84. PoE2: input becomes a request `{skill key, entity id or ground cell}` (ch.01 §6.1, ch.08 §4). Every networking model needs it first, and so do replayed input and rebinding | `Game.Gameplay` may not reference `UnityEngine.InputSystem` outside `Gameplay/Commands/*Input*.cs` (an IL-scanner rule) |
| **One clock, handed over** | Only the clock reads `UnityEngine.Time`; systems take it from the bootstrap; pause is the clock's, not `Time.timeScale` | `GameClock` is a static class whose `Now` is `Time.timeAsDouble` (`GameClock.cs:15,25`); pause sets `Time.timeScale` (`GameBootstrap.cs:577`). The same seeded pack fight clears 16 to 19% apart at 20 and 60 frames a second (measured). PoE2 steps the world by server frames in lockstep, and a paused world steps with dt 0 (ch.08 §2, §3). It changes no behaviour and is the step a fixed tick would need | only the clock's file may read `UnityEngine.Time` (IL scanner) |
| **Gameplay plays with Presentation absent, and a test proves it** | Presentation's objects never register with Gameplay's scheduler and never draw from Gameplay's dice; a play test runs a fight in a scene with no Presentation component and compares it with the same fight drawn | Measured: Presentation switched off replays to the byte; Presentation removed logs 15,586 errors and changes every pack fight, because six Presentation types register with `TickScheduler`, the scheduler throws on a destroyed one (`TickScheduler.cs:116`) and their first-tick offsets come from the scheduler's one stream (`:48-58`). Engineering §1 already says "Removing Presentation must leave a game that still plays correctly"; the test would make it true | a play test with no Presentation in its scene; an IL rule that Presentation never calls `TickScheduler.Register` |
| **Text from a stat id, its values and a format string held in data** | never joined fragments in code | `ModifierText.DescribeValue` (`Assets/Game/Core/Items/ModifierText.cs`) is complexity 61; fourteen ledger lines of difference (L-067 to L-080). PoE2: ch.07 | no string concatenation in `ModifierText`'s heirs (a report first) |
| **Event payloads carry what a view needs** | a view never reads back into the system for what an event left out | 125 `public event` declarations in Gameplay with positional signatures; views read back (`events-and-seams.md` §3) | a report of Presentation reads of Gameplay state inside an event handler |
| **Mark authority** | A rule that decides an outcome someone could profit from, or that must outlive a session, is marked as the server's in its Core namespace or by an attribute, even while the game runs in one process; a rule that only predicts or shows is marked as the client's | PoE2's split read system by system (ch.09, `player-split.csv`); our save, crafting, drops, AI, quests and XP all decide locally (L-091 to L-099). Marking costs nothing now and makes the later move a list, not a search | a test that lists each Core namespace's mark and fails on an unmarked one |
| **The test inventory generated, not hand-kept** | Engineering §8's list of suites and what each holds becomes a generated index, leaving §8 the rules | §8 is about 180 lines of inventory, edited by 9 features of 9 measured: every feature collides there | the index is generated and checked in CI |

## 5. Decisions that stand

Each with its reason and what was rejected, so nobody re-argues one without new evidence. Record a new one with
`templates/decision_record.md`.

| Decision | Why | Rejected |
|---|---|---|
| Five one-way layers, a pure C# Core, hand wiring from a bootstrap, one scheduler, pools, machine checks | Engineering §1 to §5; no source argues against any, and each is what a source recommends on its own | |
| Hand wiring, no dependency container | Unity makes components itself, so a container's main gain (constructor injection) does not reach them; one root is readable whole | VContainer, Reflex |
| C# events, no message bus library | events are typed, cost nothing when nobody listens, and the IL scanner reads them | MessagePipe, R3 |
| No `async` in game code; `Awaitable` if ever needed | Gameplay runs on the game's clock so a fight replays | UniTask |
| No ECS and no Burst until a measured trigger fires | the 200-monster test reads 0.52 to 0.63 ms against 4 ms (measured); ECS's costs | Entities now |
| Monsters' AI on SPEC-054's data model, not a behaviour-tree package | a component per monster that updates itself is what the ticking rule forbids | Unity's Behavior package |
| The terrain generator draws from PoE2's own streams | Engineering §4; it is checked against the client's tile hash | `GameRandom` there |
| Two models of "an actor uses a skill" (the player's and the monsters'), on purpose | the monsters' model must be proven first, and skill specs are written against today's player shape (`skills-runtime.md` §7) | merging now |
| Frame time, no fixed step, with play tests pinned to a frame rate | a fixed tick changes what players feel; the measured cost of not having one is in `simulation.md` §8 | none; it is an open design choice |

## 6. Open choices, and what holds meanwhile

These are undecided. Do not build ahead of any of them.

| Choice | What holds meanwhile |
|---|---|
| A fixed tick | frame time as built, play tests pinned to a frame rate (`simulation.md`) |
| One model of "an actor uses a skill", or two | two, on purpose (§5) |
| The stat model (sources, wider conditions, PoE2's shape) | as built; the options and their costs are in `stats-and-modifiers.md` §7 |
| Timed effects in one container | a type per effect, as built (`combat-pipeline.md`, `recipes.md`) |
| A refactor that moves a pinned hash, a report or a save's shape | not done without an explicit yes on that refactor's plan (`refactoring.md`) |
| Complexity, copies and size as gates | reports only, with no calibrated threshold (`judging-code.md`) |
| Audio middleware, a second language, rebinding, a controller | Unity's audio behind the seam; text toward the string seam; neither rebinding nor a controller (`libraries.md`) |
| The server's shape, the networking library, lockstep or prediction | none chosen (§7) |

## 7. What runs where: the client and server split

The game is online on PoE2's standard: everything PoE2 does not keep in its client, ours does not keep there either,
and it runs on the server. PoE2's split by system is `Docs/Reference/PoE2/player-split.csv` (43 systems;
`player/09-client-and-server.md`). For ours:

| System | PoE2: who decides | Ours today | Target mark |
|---|---|---|---|
| Monster AI | server (1,392 `.ais` files named, 1,272 of them by monster varieties, none shipped) | `Gameplay/AI/EnemyBrain*.cs`, local | server; the client predicts movement only |
| Every roll: packs, rarity, mods, drops, crafting | server | `Core/Items/**`, `Gameplay/Loot/LootSystem.cs`, `Core/Items/Crafting.cs`, local | server |
| Whether a hit lands, and what it deals | server; the client predicts evasion by a per-defender counter | `Gameplay/Combat/Combat.cs:138`, `Core/Combat/HitResolver.cs` | server; the counter seeded as PoE2's so both sides agree |
| A buff's add and removal | server; the client runs timers down | `Gameplay/Combat/StatusEffects.cs` | server adds and removes; client times and shows |
| An object's stat totals | server; the client computes skills, actions, the passive tree and a what-if copy | `Core/Progression/CharacterStats.cs` | server; a client mirror for the sheet and tooltips |
| Objects made (monsters, items on the ground) | server | the spawner, `LootSystem` | server |
| Instances and seeds | server | the session seed (`GameBootstrap.NewSessionSeed`, Engineering §4) | server |
| Quest flags, XP, passive points | server | `Core/Quests/**`, `Core/Progression/**` | server |
| The character, stash, trade | server; the client keeps no character (ch.09 §3) | a JSON file on the player's disk (`Core/Saving/CharacterSave.cs`) | server |
| The zone's generation | the client, from the server's seeds | `Core/World/Terrain/**` | client, from a seed the server hands over |
| Skills' timing, movement, the local player's requests | client, predicted (unless lockstep) | `Gameplay/Combat/SkillUser*.cs`, `Mover.cs` | client predicts; server confirms |
| Every screen, effect, sound, the loot filter | client | Presentation | client |

**A system's row here is its home when networking comes.** New code for a row marked "server" keeps its decision in
Core, takes its dice and inputs as arguments, and lets Gameplay only carry the result to the scene. The design of any
new system names its row.

**The server's shape is not chosen.** The options, each held against PoE2's behaviour as the bar (an action shown at
once, the server's verdict, what a player sees at 50 to 250 ms of latency):

- **A headless Unity server** running Gameplay without Presentation. It needs "Presentation absent" to be true (today a
  removed Presentation breaks the fights) and the fight independent of frame rate.
- **A server on the pure C# Core.** It needs movement, collision and pathing moved into Core (today Unity's physics and
  NavMesh in Gameplay).
- **A library.** Unity's own prediction for GameObjects needs Unity 6000.7.
- **Lockstep or prediction.** PoE2 has both (ch.08 §2, §3): lockstep steps the world only on the server's 33 ms frames;
  predictive steps on the drawn frame and runs the player's requests at once.

The method for choosing: the one or two options that meet the bar on paper are prototyped on one fight with added
latency, and the choice is made from what was measured. Intent as data, one clock and Presentation absent come first
whichever is chosen. `simulation.md` §9 has what each model needs of the code.

## 8. PoE2 beside ours: every ledger line

Each line of `Docs/Reference/PoE2/player-ledger.md` and what becomes of it. **Target**: designed in; it moves by a planned
refactor or when a new system is built to it. **Kept**: our way stays, with the reason. **Design**: a rule or number
players feel, so it belongs to a spec or a maths page, not to code structure. **Check**: a comparison nobody has made
yet. **Open**: an undecided choice from §6.

| Lines | What | Disposition |
|---|---|---|
| L-001 | `Actor` holds every part as fields | **Target**: an actor made of named components (life, stats, timed effects, actions, identity), each its own type |
| L-002 | no character class | **Design**: classes are content (a row on one character type); the type side is built when classes are specified |
| L-003 | the roll is its own component | **Target**: the roll as the first skill every class starts with, once the skill runtime is units. **Kept** until then: `DodgeRoll` is pinned by four bug-test files |
| L-004, L-007, L-009, L-010, L-089 | input acts on components; a press kind is queued | **Target**: commands shaped as PoE2's request `{skill key, entity or ground cell}`; the queue holds a command, not a press kind. L-007 and L-010 (bound keys, held keys polled) are **checks** for the input reader's design |
| L-090 | positions are float world units | **Kept** inside the simulation (Unity's physics is float); quantised to whole grid units only at the network seam, once a model is chosen |
| L-005, L-011, L-022, L-061 | no weapon sets or swap | **Design** (a mechanic players feel) and **Target** for the data: equipment as named inventories with sets, so a swap is a row, not code |
| L-006 | stances only in presentation | **Target**: a stance is gameplay state on the actor, raised as an event |
| L-008, L-046, L-047, L-049, L-050, L-051, L-054 | class base pools; debuff time floor; time stats by category; heavy stun, electrocute, pin constants; strongest-ailment rule; meters' decay | **Design**: numbers and rules for `Docs/CombatMaths.md` |
| L-012, L-014, L-019 | whole sheet rebuilt; derived values on every read; no virtual-stat registry | **Kept**: measured cheap (a hit 0.32 µs with no conditional modifier, 1.38 µs with 16); revisited when a profile names it. The registry's shape is **open** (the stat model) |
| L-013 | no source on a modifier | **Target**: every contribution keyed by its source (Path of Building has one); **open** under the stat model |
| L-015, L-031 | a skill's sheet is a copied snapshot, a new sheet a use | **Target**: a skill's sheet a child of its user's, pooled per use (it fixes the per-use allocation) |
| L-016, L-017 | about 122 float stats; PoE2 27,299 integer stats | **Open** (the stat model): carrying PoE2's ids as content is an option. Floats **kept** meanwhile because Path of Building's formulas, the baseline, are float |
| L-018, L-056 | locality per affix line | **Target**: locality a property of the stat, as PoE2's `IsLocal` |
| L-020, L-021, L-060 | the client folds gear into totals; no server-owned skill stats | **Target**: the totals the server's, with a client mirror (§7) |
| L-023, L-057 | mod-effect scaling; the local fold | **Check**: a Core test against PoE2's rule, with the next item spec |
| L-024, L-038, L-039, L-044 | one class with a shape switch; `SkillShape` for action types | **Target**: behaviour as registered units, shared middles for families (projectiles, melee, slams, areas), as PoE2's dozen middles |
| L-025, L-100, L-102 | the hit at a fixed fraction of use time | **Kept** until an animation pipeline exists: the effect point stays a definition field. **Target**: the contact event of the clip the use's duration picks (ch.10 §4) |
| L-026, L-027, L-030, L-033, L-034, L-035, L-036 | cost and cooldown model | **Design** (players feel costs and cooldowns) and **Target** for the shapes: a cost record and a refusal status, stored uses and shared groups |
| L-028, L-029, L-032 | support fit as three masks | **Target**: fit as an expression over skill types run to a fixed point (data) |
| L-037 | no trigger system | **Target**: one trigger path with loop guards (ch.03 §10; `combat-pipeline.md` §4), built in full when it is built |
| L-040 | a use's state in `SkillUser` fields | **Target**: the use lifetime's rule (§2) |
| L-041, L-042, L-063 | basic attack by hands; bow shot a separate skill; the attack on the item | **Design**: the hand rule (L-041) differs from PoE2's `charactermeleeskills` |
| L-043 | no trap, mine or totem | **Target**: a wrapper that turns any skill into one by its creator's stats (PoE2's shared wrappers), built when one is specified |
| L-045, L-048, L-052, L-053 | a type per mechanic; Onslaught its own type; no charges; meters only on the hero | **Target**: one timed-effect container, with charges and buildup meters on it; **open** meanwhile |
| L-055, L-058, L-062, L-065 | one flat item definition; size per kind; kinds an enum; flask numbers as fields | **Target**: an item kind's numbers in its own payload, sizes per base, flask numbers as stats |
| L-059 | the inventory grid fixed in code | **Target**: sizes from data (from the server, later) |
| L-064 | no quality | **Design**: itemization's spec |
| L-066 to L-079 | text joined from fragments | **Target**: text from data (§4) |
| L-080 | "Critical Strike" against PoE2's "Critical Hit" | **Design**: wording |
| L-081, L-083, L-084, L-085 | no server tick; the clock over drawn frames; no split of simulation from interpolation | **Open** (a fixed tick, the networking model); one clock handed over comes first |
| L-082, L-087 | the evasion counter's seed and type | **Target**: seeded from the defender's id and the attacker's skill, integer per cent, so client and server agree (ch.08). It moves the balance reports, so it is a behaviour change with its own plan |
| L-086 | pause is `Time.timeScale` | **Target**: pause is the clock's |
| L-088 | no stamp on gameplay events | **Target**: with the networking model (frame, step, sequence) |
| L-091, L-092, L-093, L-094, L-095, L-096, L-099 | save, crafting, drops, AI, quests, XP decided locally | **Target**: marked the server's (§7) |
| L-097 | nothing marks what decides and what predicts | **Target**: mark authority (§4) |
| L-098 | the loot filter | **Check**: ours hides and never prevents a drop |
| L-101, L-105, L-106 | clip choice by duration; no root motion; no per-class contact scale | **Kept** until an animation pipeline exists: Presentation follows gameplay's timing today, and movement stays gameplay's (`Mover`) because a server must decide it |
| L-103, L-104 | cancel windows; aim tracking | **Design** (feel) |
