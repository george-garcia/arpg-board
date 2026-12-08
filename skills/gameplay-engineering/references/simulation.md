# Simulation: ticking, the clock, dice, order, and play with no screen

How the game's scene simulation advances and stays replayable, and what online play on PoE2's split asks of it. The
binding rules are `Docs/Engineering.md` §1 (Ticking; Presentation removable), §4 (Randomness) and §8 (same seed, same
result). Four target seams touch this file (commands, one clock handed over, Presentation absent, authority marks):
`architecture.md` §4 states them; none is in Engineering.md yet, so build to Engineering.md as written. A fixed tick,
the server's shape and the networking library are not chosen.

In web terms: the scheduler is one job runner looping over registered jobs instead of every object running a timer of
its own; the clock is the `Date.now()` every service reads. Where it breaks: a game must replay a fight exactly from its
seed, so "when" is part of the result, not a log field.

## 1. What holds today (read 4 Dec 2026)

| Piece | Where | What it does |
|---|---|---|
| `TickScheduler` | `Assets/Game/Gameplay/AI/TickScheduler.cs:13` | One MonoBehaviour, two flat arrays. `Register(target, interval)` draws a first-tick offset from its own fixed-seed dice (`:27-29`, `:48-59`); `Update` reads `GameClock.Now` once and runs due entries in registration order with the seconds since each one's last tick (`:104-120`); `LateUpdate` passes `Time.deltaTime` to every late tickable (`:122-133`); removals are marked and compacted after the loop (`:61-71`, `:135-148`) |
| `TickGroup` | `Assets/Game/Gameplay/AI/TickGroup.cs:21-33` | Finds every `ITickable` and `ILateTickable` under an object once, so its maker registers them together |
| `ReseedOffsets` | `TickScheduler.cs:45`; called at `Assets/Tests/Performance.Tests/SkillSweepArena.cs:775` | Starts the offsets' dice over, so a measured fight thinks on the same frames whatever was registered before |
| `GameClock` | `Assets/Game/Gameplay/AI/GameClock.cs:15-40` | Static, over `Time.timeAsDouble`; moments in double seconds; `Reached` uses Core's tolerance, 1e-6 s (`Assets/Game/Core/GameTime.cs:15-18`) |
| Pause | `Assets/Game/Bootstrap/GameBootstrap.cs:577` | `Time.timeScale = paused ? 0 : 1` |
| Session seed and streams | `GameBootstrap.cs:127`, `:143-222`, `:324` | 64-bit seed from the OS; each system's stream handed in as `RandomStreams.For(session, stream)` (`Assets/Game/Core/RandomStreams.cs:25`). The stream ids are listed in Engineering §4 |
| `GameRandom` | `Assets/Game/Core/GameRandom.cs:13-92` | PCG32; what `NextFloat`, `NextDouble` and `Range` are for is in Engineering §4 |
| `QueryOrder` | `Assets/Game/Gameplay/Combat/QueryOrder.cs:15-88`; the order is `Assets/Game/Core/Combat/QueryOrderRule.cs:14-20` | Sorts a query's finds nearest first, then by x, z, y, in buffers it grows once |
| Device reads | `rg -c 'Keyboard\.current\|Mouse\.current\|Gamepad\.current' Assets/Game/Gameplay` | 18 lines in 6 files: `Commands/ClickToMoveInput.cs` 6, `Commands/PlayerSkillInput.cs` 5, `Commands/KeyboardMoveInput.cs` 2, `Commands/TownPortalInput.cs` 1, `Actors/DodgeRoll.cs` 3, `Actors/PlayerFlasks.cs` 1. No command type exists |
| `Time.*` in Gameplay | `rg -c '\bTime\.[a-zA-Z]' Assets/Game/Gameplay` | 32 lines in 15 files (one of `GameClock.cs`'s six is its doc comment); 25 lines in 13 files outside `GameClock` and `TickScheduler`. Float `Time.time` survives in `AI/BossBrain.cs:119,319-320`, `Actors/PlayerRespawn.cs:38,44`, `Commands/ClickToMoveInput.cs:409-410,532-533`, `Commands/TownPortalInput.cs:62,72`; `Time.deltaTime` in `Combat/ProjectileSystem.cs:505`, `Combat/SkillUser.cs:424`, `SkillUser.Heat.cs:108`, `SkillUser.Beam.cs:264-265`, `SkillUser.Held.cs:167`, `Actors/ManaPool.cs:81`, `Actors/PlayerFlasks.cs:133`, `Actors/DodgeRoll.Sprint.cs:99,113`; `Time.frameCount` in `Actors/Mover.cs:267-304` |

PoE2 for comparison (`Docs/Reference/PoE2/player/08-time-and-network.md`, cited as ch.08; build 0.5.5.10): the world
advances in server frames of 33 ms by default, each a message the client queues, with simulation and interpolation as
two separate steps and a catch-up speed of ×1.01 to ×5 by backlog (§1, §3); pause is a server message and a paused
world steps with 0 (§3); every world message carries the server frame, step and sequence it applies at (§6).

## 2. Ticking

**Anything there are many copies of ticks through the scheduler or one system's loop.** Monsters, projectiles' visuals,
props and hazards tick through `TickScheduler` or one system's loop over its own array, never a `MonoBehaviour.Update` of
their own (Engineering §1). A new single object on the `SingleObjects` list is named with its reason. Check:
`ArchitectureTests.ManyCopyObjectsTickThroughTheScheduler` (`Assets/Tests/Architecture.Tests/ArchitectureTests.cs:293`);
the measured sheet's allow-list row names each entry added.

**Whoever registers an object's updates unregisters them before the object is pooled or destroyed, in the same class**,
and a test destroys or pools one mid-fight and ticks on. The scheduler does not survive a destroyed tickable: `Update`
tests `entry.Target == null` on the interface type (`TickScheduler.cs:111`), which is C#'s plain reference test, not
Unity's "destroyed" test, so a destroyed component stays in the list and throws from `:116` every frame, skipping every
tickable after it (measured: 15,586 errors and different fights). Check: read by eye today; worth a play test (destroy
a registered prop, step 10 frames, `LogAssert.NoUnexpectedReceived`).

**A tick's work takes its seconds from the argument it is handed** (`ITickable.Tick(deltaTime)`,
`Assets/Game/Gameplay/AI/ITickable.cs:7`) **or a moment on `GameClock`**, never from `Time.deltaTime` or
`Time.frameCount`: one source of seconds per step. Late ticks are the exception the scheduler makes itself
(`TickScheduler.cs:124`). Check:
`rg -n '\bTime\.' Assets/Game/Gameplay --glob '!**/GameClock.cs' --glob '!**/TickScheduler.cs'` lists no line the branch
added (25 on 4 Dec 2026).

**A result that depends on which of two systems runs first in a frame is made independent of the order, or the order is
written down** with `[DefaultExecutionOrder]` on both and a test that fails if it flips. The order between
`SkillUser.Update`, `ProjectileSystem.Update`, `GroundBursts.Update` and `TickScheduler.Update` is stated nowhere today;
PoE2 runs named stages in one job graph (ch.08 §1). Check: `rg -n 'DefaultExecutionOrder' Assets/Game` shows the stated
orders.

**Registration order is part of a replay.** Every interval registration draws from the scheduler's one stream
(`TickScheduler.cs:56`), so a harness that must replay a fight calls `ReseedOffsets` before it, and new code never
registers an interval tickable conditionally on something a replay does not repeat (`TickScheduler.cs:41-45`). Check:
`SkillSweepArenaPlayTests.PresentationOffMovesNoReading`
(`Assets/Tests/Performance.Tests/SkillSweepArenaPlayTests.cs:586`).

## 3. The clock

**Every gameplay moment** (an effect point, a cooldown, a wind-up, a stun's end) **is a double on `GameClock`** (`After`,
`Reached`, `Until`, `Since`), read once per loop as `now` and passed down; never a float `Time.time` (`GameClock.cs:6-14`;
Engineering §8, "no wall-clock time"). Check: `rg -n '\bTime\.time\b' Assets/Game/Gameplay` lists only the 4 files of
§1; a branch adds none.

**New code never sets `Time.timeScale`.** Something that must move while the game is paused is Presentation and uses
unscaled time. The target is pause as the clock's, as PoE2's is a server message with a world stepping at 0 (ch.08 §3).
Check: `rg -n 'timeScale\s*=' Assets/Game` finds only `GameBootstrap.cs:577` and `:737`.

**`GameClock` stays the one clock**: no second static clock, no clock field on a system that reads `Time` itself. A
system that needs time for a test takes `now` as a parameter. Check:
`rg -n 'Time\.(timeAsDouble|unscaledTime|realtimeSinceStartup)' Assets/Game/Gameplay` finds only `GameClock.cs`.

## 4. Dice

**A system's dice are a stream of the session seed, handed in by the bootstrap** (`RandomStreams.For(session, stream)`,
`GameBootstrap.cs:147`, `:170`, `:183`, `:222`), or a seed drawn from such a stream (an item's, a monster's:
`Assets/Game/Gameplay/AI/EnemySpawner.cs:182`, `:355`). A new stream id is a constant beside the others, and its row is
added to Engineering §4's list in the same change. Check:
`rg -n 'new GameRandom\(' Assets/Game/Gameplay Assets/Game/Bootstrap` lists no literal seed beyond `TickScheduler.cs:29`
(its fixed offset seed) and `World/AreaGenerator.cs:245` (the old room generator's, from a scene field or the OS's
entropy, `:243-244`). A literal seed in Gameplay passes `GameplayRandomnessIsSeeded`, so this one is read by eye.

**A chance rolls against `NextDouble()`, a position or angle on `NextFloat()`** (Engineering §4). **The code has outgrown
the rule's wording:** `rg -n 'NextFloat\(\)\s*<' Assets/Game/Core Assets/Game/Gameplay` finds 18 chance rolls on
`NextFloat`, among them the critical strike (`Assets/Game/Core/Combat/DamageCalculator.cs:183`), block and evasion
(`HitResolver.cs:187`, `:270`) and ailments (`Ailments.cs:438`, `:443`). Moving them moves the determinism hashes and the
sweep's reports, so it is a behaviour change with its own plan. New code uses `NextDouble`. Check: the same command; a
branch adds no line.

**A new seeded system adds its pinned hash** to `Assets/Tests/Core.Tests/DeterminismTests.cs`; a change that moves a
hash on purpose says why in the same commit (Engineering §8). Check: the measured sheet's test row shows a
`DeterminismTests` method added with the system.

**Presentation draws its cosmetic dice from `UnityEngine.Random` and never from a Gameplay stream or the scheduler's**
(Engineering §4). The scheduler's offset dice are shared today: a Presentation tickable registered at an interval moves
the monsters' offsets (`TickScheduler.cs:48-58`). Check: `GameplayRandomnessIsSeeded`.

## 5. Sorted queries

**A physics query whose finds each take a roll, or whose first few win, is sorted with a `QueryOrder` before the
loop**; one `QueryOrder` per buffer it sorts, a field of the system (Engineering §4; `QueryOrder.cs:7-13`; example
`Assets/Game/Gameplay/Combat/GroundBursts.cs:126-131`). The full idiom and its buffers are in `performance.md` §2.
Check: `rg -l 'NonAlloc' Assets/Game/Gameplay` (15 files) against `rg -l 'new QueryOrder' Assets/Game/Gameplay` (8
files): each file in the first and not the second is read for whether its finds take rolls. Worth a machine check: a
method calling a `*NonAlloc` query and a `GameRandom` method also calls `QueryOrder.Sort`.

## 6. Commands (none yet)

**A new system that acts on the player's intent exposes it as a method taking plain values** (a point, a row, an aim
point, a flask slot) called by the `Gameplay/Commands` input classes; it never reads a device itself. That method is the
shape a command would call. PoE2's input builds a numbered request, sends it and, unless in lockstep, runs the same
request locally at once (ch.08 §4). Check: the device-read count of §1 names no new file.

## 7. Playing without Presentation

**Gameplay plays the same with Presentation switched off.** A change that could make a gameplay result depend on
something shown (an animation event, a renderer's bounds, a camera) keeps `PresentationOffMovesNoReading` passing.
Measured: 8 of 8 pack fights the same to the byte, switched off. The test is in the `Slow` category and is not part of
the fast checks, so run it yourself. Check: `SkillSweepArenaPlayTests.PresentationOffMovesNoReading`.

**Know where "removed" breaks today, and add nothing to it** (measured):

- the scheduler's destroyed-tickable throw (§2);
- Presentation's tickables register with Gameplay's scheduler: seven Presentation types implement the interfaces
  (`rg -n 'class \w+ *:.*(ITickable|ILateTickable)' Assets/Game/Presentation`: `HumanoidAnimator`, `ClipAnimator`,
  `CrabAnimator`, `CandleFlames`, `HealthBar`, `HitFlash`, `LightFlicker`), and `AreaDressing` registers its props' groups
  (`Assets/Game/Presentation/World/AreaDressing.cs:335`); their interval registrations draw from Gameplay's offset dice;
- Unity refuses to remove some components another needs (`UIDocument`, `EventSystem`, a URP camera): a scene with no
  Presentation is built without them, never stripped.

With tickables unregistered first, 7 of 8 pack fights matched; the eighth is unexplained.

## 8. Frame rate and the fixed tick

Measured on one seeded plan at 20, 60 and 240 frames a second: pack fights clear up to 19% apart between 20 and 60
(Spark Bolt 0.1-19%, Cleave 3-18%), while one-target damage a second agrees within 0.4%, and 2.2% for Cleave at 20; the
mean hit is the same at all three. So the dice and the damage maths do not depend on the frame rate; movement, NavMesh
steps, aiming and when a use starts do. A fight replays from its seed only at the same frame times.

**Frame time, as built.** Every play test that reads a fight, a timing or a distance fixes the step
(`Time.captureDeltaTime`) and counts frames. A harness limit is derived from the step it fixes (seconds divided by the
step), so it means the same seconds at another rate. The arena's limits multiply seconds by a constant 60
(`SkillSweepArena.cs:33-46`), which cut a 240 fps fight off at 30 game seconds when measured. Check:
`rg -l 'captureDeltaTime|captureFramerate' Assets/Tests` (46 files on 4 Dec 2026) includes every new play test file.

**A quantity a spec states per second is written as a rate times the tick's seconds or as a moment on the clock**, never
as a per-frame step, and a gameplay constant is never a count of frames. Unity also caps one frame's seconds at the
project's Maximum Allowed Timestep, 1/3 s (`ProjectSettings/TimeManager.asset:7`; `Time.maximumDeltaTime`), so below 3
frames a second game time runs slow. Check: a play test of the rule at two fixed steps (30 and 60) where the spec's
number must not move.

**A fixed tick is not chosen, and is never built ahead.** The options: PoE2's server frames (33 ms, simulated by their
own length, interpolated between, ch.08 §1, §3); an accumulator with a cap against the spiral of death (Overwatch's).
Either would separate simulation from drawing and change what players feel.

## 9. Online play on PoE2's split

The game is online on PoE2's standard: what PoE2's client does not hold, ours does not hold either, and it runs on the
server. PoE2's rule, as the evidence draws it (`player/09-client-and-server.md` §2): the client holds what it needs to
show the game and guess the next moment; it lacks (a) any decision with a roll whose seed it must not know, (b) anything
economic, (c) anything persistent, (d) the AI. Ours decides everything on the player's machine today.

**A new rule that decides an outcome** (a roll, a hit's verdict, a drop, a craft, a grant of XP or points, a quest
flag) **is a Core function of the state and the stream handed to it, with no Unity type**, so a server can run the same
function. Note which row of `Docs/Reference/PoE2/player-split.csv` says which side PoE2 runs it on. SPEC-054 already
rules "Core stays server-ready".

**A decision never keys on data only one machine has**: frame time, a physics broadphase's order, Unity's instance ids,
or a dictionary's walk order. Each differs between client and server (reasoned, not measured). PoE2 seeds its evasion
counter from the defender's object id and the skill's id so both sides agree (ch.08 §4). Check:
`rg -n 'GetInstanceID' Assets/Game/Core Assets/Game/Gameplay` finds none; string hashing is
`ArchitectureTests.NothingHashesStringsByTheRuntime` (`ArchitectureTests.cs:355`); §5 for query order; a dictionary walk
that feeds a decision is read by eye.

**What each system would be asked for** (PoE2's split; our side today; nothing here is chosen):

| System | PoE2's client | PoE2's server | Ours today |
|---|---|---|---|
| Input | builds a numbered request; runs it locally unless lockstep (ch.08 §4) | acts on it, corrects (`InstanceClientActionUpdate`) | Gameplay polls devices (§1) |
| Time | plays server frames; pauses on a message (ch.08 §3) | owns the tick (33 ms default) | one static clock on frame time |
| Hits | predicts evasion with a shared-data counter; defers melee damage (ch.08 §4) | the verdict and the damage (`CalculateDamage`) | decided locally, entropy from a random start |
| Buffs, ailments | 193 of 416 implementations, to show and predict | every add, merge and removal | decided locally |
| Drops, crafting, XP, quests | the tables, to show | every roll and grant | decided locally |
| AI | none of the 1,392 `.ais` | all AI, player minions too | `Assets/Game/Gameplay/AI/` |
| The character | nothing between sessions | the whole save | a JSON file on disk (`data-and-saves.md` §5) |
| Events | stamped with frame, step, sequence (ch.08 §6) | sends them | positional C# events, unstamped |
| Positions | whole grid units in requests (×0.092, ch.08 §1) | authoritative | floats in world units |

**What each networking model needs of our code** (the model and library are not chosen):

| Model | Needs | Where we stand |
|---|---|---|
| A headless Unity server running Gameplay | commands, a clock it is handed, Presentation absent; Unity's Dedicated Server build target | switched off replays; absent breaks (§7) |
| A pure C# server on Core | movement, collision and pathing moved into Core | Gameplay holds them on Unity: `Physics.*` calls in 16 files (25 query calls), `NavMesh` named 102 times in 16 files (`rg -o 'NavMesh\w*' Assets/Game/Gameplay`) |
| A library | Netcode for GameObjects 2.14 is pre-release on 6000.6 without full prediction; Unity's GhostObject prediction needs 6000.7 | compared after the move to Unity 6.7; accounts or paid tiers are an owner's decision |
| Lockstep | the same simulation to the bit on every machine | Unity's physics and NavMesh are not ours; Mono gives no cross-machine float promise; Burst's `FloatMode.Deterministic` does, 64-bit only. PoE2 0.5.5.10's instance world is made in lockstep (ch.08 §2, inferred from the code read whole) |
| Prediction | numbered commands, replay of unconfirmed ones, a rollback of changed state | none of the three exists |

Whichever is chosen, commands, one clock and Presentation absent come first. Do not build any of them ahead of the
choice.
