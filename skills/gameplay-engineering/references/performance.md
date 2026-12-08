# Performance: hot paths, buffers, data layout, the stress tests, and when a loop earns Burst

The binding rules are `Docs/Engineering.md` §5: no allocations in per-frame or per-hit paths, pools, cached lookups,
NonAlloc queries, the 200-monster stress test and its budgets, profile before and after. This file says what the machine
does not read, the idioms the code already uses, and how to read a timing on a machine that is rarely quiet. No
threshold in this file is calibrated: each is a report, not a gate. Rendering budgets are outside this craft.

In web terms: the hot path is a request handler under load where every allocation is a GC pause the player sees as a
hitch. Where it breaks: the budget is per frame (16.7 ms at 60), not per request.

## 1. What the machine reads, and what it does not

`ArchitectureTests.PerFrameCodeDoesNotAllocateOrLookUpComponents`
(`Assets/Tests/Architecture.Tests/ArchitectureTests.cs:446`) reads the IL of one method body: Unity's `Update`,
`LateUpdate`, `FixedUpdate` on a MonoBehaviour, and any `Tick` or `LateTick` (`IsPerFrame`, `:645-651`), with a lambda
counted as the method it is written in. Its allow-list has four entries, all Presentation text rebuilt on change
(`:147-153`). It does **not** follow a call (`SkillUser.Update` is read; `ProjectileSystem.Step`, called from
`ProjectileSystem.Update`, is not), and it reads no hit or event handler.

**Treat every method a per-frame body calls, every hit (`Combat.Hit` and what it calls), every event handler and every
use of a skill as a per-frame path**: none allocates after its first use. Check: the stress test's game figure (§4) does
not rise; for a hit or use path, a `Measure.Method` probe reports 0 B (the probes in
`Docs/Studio/research/engineering/gameplay/probes/` show the shape).

**Know the allocations already on record and add none like them** (measured on 4 Dec 2026): per use, a `StatSheet` built
in `SkillUser.TryUse` (about 5 KB a use; `Assets/Game/Gameplay/Combat/SkillUser.cs:305`, `:316`); `ActorBodies.Of` in
`SkillUser.HitArc`; `CombatMeter.Dealt` from the proving ground's panel; `DamageNumbers.TextFor`'s `int.ToString` beyond
its cached strings (`Assets/Game/Presentation/Feedback/DamageNumbers.cs:199-202`); per kill,
`PlayerProgression.OnActorDied` and `LootSystem.DropProvenance`; `MonsterAuras.Tick` (2.2 KB once in 300 frames);
`ProvingGroundPanel.Update`, `FpsCounter.Update`'s text; `TelegraphView`'s first use of each pooled quad. A snapshot a
use must keep (hits in flight keep the use's stats) comes from a pool the system owns, never a `new` per use. Check: the
stress test's `GameAllocations` reading and its `ByOwner` table
(`Assets/Tests/Performance.Tests/GameAllocations.cs:23-32`) show no new owner.

## 2. The idioms

**The query idiom.** A physics query writes into a buffer the system owns, doubles the buffer while the query fills it,
sorts the finds with the system's `QueryOrder`, and skips an actor already caught with a reused array; one way, the way
`GroundBursts.Erupt` does it (`Assets/Game/Gameplay/Combat/GroundBursts.cs:126-144`). Do not write a third private
`OverlapAll`: two exist with different signatures (`ProjectileSystem.cs:1326`, `SkillUser.cs:840`), and the idiom is
written out in `Combat`, every `GroundBursts` partial, `ProjectileSystem` and `SkillUser`. Folding them into one helper is
a refactor with a plan, not a feature's side job. Check: `rg -n 'int OverlapAll' Assets/Game/Gameplay` still lists two;
`rg -n 'NonAlloc' <file>` sits in a loop that doubles its buffer.

**Buffers.** A scratch buffer is a field, sized at construction, grown by doubling (or to the next power of two), never
shrunk, never made per call; a type that sorts or queries holds its own (`QueryOrder.cs:17-18`, `:82-88`). A `List<T>`
field is given its capacity where it is made (`GroundBursts.Walls.cs:63-65`). Check:
`PerFrameCodeDoesNotAllocateOrLookUpComponents` for the body; its callees are read by eye.

**The clock in a loop.** Read `GameClock.Now` once at the top of a loop and pass `now` down; compare with
`GameClock.Reached(now, moment)` (`Assets/Game/Gameplay/AI/TickScheduler.cs:106-111`). One read per frame is also what
keeps every entry of one frame on the same moment.

**Data layout.** Many short-lived things of one kind are structs in an array or a `List<struct>` owned by one system
with one `Update` looping over them, not a GameObject or a MonoBehaviour each (`ProjectileSystem.cs:21`
`private struct Projectile`, `:195` `Projectile[] _items`; `GroundBursts.Walls.cs:63`, `GroundBursts.Rifts.cs:51-54`,
`GroundBursts.Slag.cs:64-67`). A visual a slot needs is made the first time the slot is used and kept with it. Lay data
out for the cache only where a profile says so. Check: `ObjectsAreMadeOnlyByPoolsAndLevelBuilds`
(`ArchitectureTests.cs:474`).

**Pools.** Each spawning system owns its pool and makes an object only when it has none put away; no shared pool type
exists, and a new `AllowedObjectMaking` entry is named with its reason (Engineering §5). Check:
`ObjectsAreMadeOnlyByPoolsAndLevelBuilds`; the measured sheet's allow-list row.

**Text and events.** Text is rebuilt when what it shows changes, never every frame; an event handler captures nothing
per raise and subscribes once (`OnEnable`/`Awake`), symmetric with its unsubscribe (the allow-list's reasons,
`ArchitectureTests.cs:149-152`). Check: `PerFrameCodeDoesNotAllocateOrLookUpComponents`; handlers are read by eye.

**A hit's cost grows with what it reads.** The measured table is in `stats-and-modifiers.md` §6 (0.32 µs a fire hit
with no conditional modifiers, 1.38 µs with 16, 4.84 µs with 64, 12.0 µs with 256, no garbage). A change that widens the
modifier or adds stat reads to a hit is costed against that table. Check: re-run the probe before and after and quote
both.

## 3. Profiling a change

**A change to a hot path is profiled before and after on the same machine**, and the numbers are recorded with the
machine's load average and how many runs (Engineering §5). Tools by question:

- the 200-monster stress test for the frame;
- `Measure.Method` (Unity's Performance Testing package, installed) for one method;
- BenchmarkDotNet under `Tools/ci` for a Core path outside Unity;
- Unity's Profiler written to a file and read back for whose allocation it is (`GameAllocations.cs:13-21`).

Batch Unity goes through the slot guard (`python3 Tools/ci/unity_slots.py run -- ...`; `Docs/Project.md`, "Batch Unity
on the desktop").

**Do not measure garbage the ways that failed** (observed on 4 Dec 2026): the editor's profiler window in the arena
never takes in its frames and grew Unity past 12 GB in under a minute; `GC.GetAllocatedBytesForCurrentThread` reads 0 on
Unity's Mono; `GC.GetTotalAllocatedBytes` is not in its API.

## 4. The stress tests and how to read them

| Test | What it times | Measured (4 Dec 2026, busy machine) | Budget |
|---|---|---|---|
| `MonsterStressTest.TwoHundredMonstersStayWithinTheSimulationBudget` (`Assets/Tests/Performance.Tests/MonsterStressTest.cs:71`) | 200 monsters, 120 warm-up and 300 measured frames; the game's own CPU parts (AI and NavMesh, Update, LateUpdate) | median 0.52 to 0.63 ms over three runs; 90th percentile 0.59 to 0.86 ms. Of run 1's median, NavMesh AI 0.359 ms | Engineering §5: 4 ms in the editor, 10 ms in batch (`:30`, `:36`) |
| Its `GameAllocations` reading (`:144-146`) | the player loop's garbage, the test runner left out | game median 32 B a frame (uGUI's `EventSystem.Update`), max 1,964 B; the whole frame 402 B | none (Engineering §5 asks for none on per-frame paths) |
| The skills probe (`Docs/Studio/research/engineering/gameplay/probes/ProbeArenaFights.cs.txt`, `SkillsStress`; copy in to run) | every catalog skill into two packs plus 30 zombies, presentation off, 60 fps | 0.204 ms median, 0.314 ms p90 over 85,542 frames; busiest Long Draw 0.283 ms median; ~814 KB peaks fall on a fight's reset, not in it | none |

How to read them:

- **The 290 B a frame is the editor's test runner, not the game** (`TestJobRunner.ExecuteStep`,
  `Executer.ExitIfRunIsCompleted`, once an editor tick). The game's 32 B is uGUI's:
  `UIToolkitInteroperabilityBridge.CreatePanelGameObject` captures a lambda per call (`com.unity.ugui`,
  `UIToolkitInteroperabilityBridge.cs:150`), in a player too. Ours is per event, not per frame. Read the game's figure,
  never the whole-frame counter.
- **The stress test casts no skill**: it times thinking, moving and NavMesh. A skill change is read with the skills
  probe or a `Measure.Method` of the use and hit, not with the stress test alone.
- **Run-to-run spread exceeds a small regression**: 0.52 to 0.63 ms medians on one machine in one morning. A difference
  smaller than the spread of three runs is "no change measured", never a gain or a loss.
- **These figures are batch mode on the developer's desktop.** The 4 ms target is the editor's (Engineering §5); batch
  and editor are not the same number, and the frame with drawing is rendering's to time.

**A timing taken on a busy machine says so and is an upper bound.** The runs above shared the desktop at a load average
of 12 to 21 and have not been re-taken quiet. Quote `uptime`'s load average beside each timing. A reading that must be
quiet is taken again on a quiet machine, not argued from a noisy one.

## 5. When a loop earns Burst

Burst is built into Unity 6000.6: the project's `com.unity.burst@2.0.0` is a shim of type forwarders, and its manual is
in the 6000.6 Manual. No game code is Burst-compiled or a job today.

**A loop earns Burst only at a trigger.** The proposed trigger, never calibrated or agreed: the stress test's **editor**
median on the developer's desktop passes **3 ms**, or a profile names **one loop of ours** (not Unity's physics or
NavMesh) above **1 ms**. Then that loop only, in Gameplay only, its data moved to structs and native arrays first, with
its before and after measured. Core stays plain C#, built without Unity (`Tools/ci/CoreTests.csproj`). Today's batch
median is 0.52 to 0.63 ms with NavMesh AI the largest part, which Burst cannot touch. Check: the stress test's editor
median and the profile, quoted.

**A Burst-compiled loop that feeds a replayed result changes float results against Mono's**, so it moves the determinism
hashes and the sweep's reports (the claim that Burst's float results can differ from Mono's comes from research and was
never measured here). That makes it a behaviour change that needs its own plan and an explicit yes. `FloatMode.Deterministic`
gives the same results on every supported platform, 64-bit only, at some cost to speed; that is the lockstep question's
(`simulation.md` §9), not a performance fix. Check: `Assets/Tests/Core.Tests/DeterminismTests.cs` and the sweep's hash
unchanged, or the change named.
