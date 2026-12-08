# Testing: which test, where, and what it must catch

The game's testing standard. It comes from this project's own tests (measured on 4 Dec 2026) and Unity's documentation,
not from another studio's practice. `Docs/Engineering.md` §8 binds and is not repeated here: every Core rule has Core
tests, a Core fix starts with a failing test, determinism hashes, property tests, golden files, randomness bands at
α = 10⁻⁶, `LogAssert`, `SaveFolder`, the `Slow` and `Arena` categories, random order on CI. Read §8 itself.

Seven rules below go further than §8 as written. Each is marked "beyond §8" and says what to do today, because the
supporting pieces (a shared fixture, a `Mono` category) do not exist yet. The counts below were taken before several
clean-ups merged: measure again before quoting one as today's.

## 1. Which test for which layer

Every test is one of four kinds: **rule** (plain logic, no Unity API), **both** (a rule read through Unity types),
**data** (the shipped content or committed files), **wiring** (means nothing without the engine).

| What the behaviour is | Where its test goes | Kind | What it costs (measured) |
|---|---|---|---|
| A rule: a formula, a state machine, a roll, a stacking or ordering rule | `Assets/Tests/Core.Tests`, against `Game.Core`; it runs on .NET in the Core job and in Unity | rule | median 1 ms a case; 2,592 methods, none failed in pre-merge runs in two weeks |
| An invariant over any input | `Tools/ci/PropertyTests/` (CsCheck 4.9.1, `PropertyTests.csproj:24`), Engineering §8 | rule | runs in the Core job only |
| What the shipped content holds: ids, tables, numbers, catalog completeness | `Assets/Tests/Content.Tests`, asserting the data, not running the Core rule again | data | median 6 ms a case |
| A rule reachable only through a Unity type (a `ScriptableObject`, `JsonUtility`) | move the rule to Core; what stays tests the Unity half | both | about 100 such tests sat in EditMode before their rules were moved |
| Editor code: importers, shaders, the render pipeline, scene builders | `Assets/Tests/EditorTools.Tests` | wiring / data | median 10 ms a case; the engine side is what failed: 19 wiring tests on 10 branches in two weeks |
| A layer, ticking, lookup, allocation or static-state rule | `Assets/Tests/Architecture.Tests` (IL scans, `ArchitectureTests.cs`) | wiring | 13 tests, 0.03 min |
| Scene behaviour: input devices, physics and the walkable mesh, area changes, screens, lights, audio, effects | `Assets/Tests/Performance.Tests` (the one PlayMode assembly) | wiring / both | median 670 ms a test; wiring 131 and both 89 failing results in two weeks |
| A frame or CPU budget | `Performance.Tests` with the Performance Testing package 6.6.0 (`Packages/manifest.json:15`); `performance.md` | measures the machine | the one exception to "no wall clock" (Engineering §8) |

In web terms: Core.Tests are unit tests of pure functions, PlayMode tests are browser end-to-end tests. It breaks in
one place: an end-to-end test here also advances a simulated clock frame by frame, so it can be exact, not only
"eventually".

## 2. The standard

**Test a behaviour at the lowest level that can hold it.** A rule in Core is tested in Core.Tests; a rule found in
Gameplay, Presentation or the editor moves to Core first, with its test; the engine test that stays checks only what
needs the engine. A content rule is a data test that asserts the data. Engineering §1 already says "a new rule goes in
Core with tests first". *Measured:* a Core case costs a median 1 ms against 670 ms a play test; rule tests never failed
in pre-merge runs in two weeks while wiring and both did. *Unity:* use `[Test]` unless a test must yield. *Beyond §8:*
moving an existing scene-held rule to Core. Today: a new rule's test goes in Core; move an existing rule only as a
change of its own. Check: the measured sheet's row 4: a branch that adds a rule to `Assets/Game/Core` adds Core.Tests
methods.

**One way to set up a play test: a shared fixture.** A play test derives from one fixture that loads its scene with
`LoadSceneAsyncInPlayMode`, fixes the frame step, adds its devices, moves saves to `SaveFolder`'s temporary folder
(`Assets/Game/Data/Saving/SaveFolder.cs:15`, the `ARPG_SAVE_FOLDER` override) and puts back in its tear-down everything
it changed; it loads only the scene the test uses. A test that plays no frame is an EditMode test. *Measured:* 70 files
loaded the proving ground each its own way; a scene load is a median 0.51 s a test, up to 5.3 of PlayMode's 13.9
minutes; 8 tests loaded it and played nothing. *Unity:* clean up the editor state a test changes; with domain and scene
reload both off (`ProjectSettings/EditorSettings.asset:30`, `m_EnterPlayModeOptions: 3`), what a test leaves in a static
survives into the next. *Beyond §8, and the fixture is not built yet.* Today: a new play test copies the set-up of the
newest play test of the same kind and sets every item of the list above itself; it never plays no frame. Check:
`rg -l LoadSceneAsyncInPlayMode Assets/Tests` (76 files on 4 Dec 2026) should fall to the fixture's one file once it
exists.

**Count time in frames at a fixed step, never off the clock.** A play test fixes `Time.captureDeltaTime` and waits for a
number of frames or a condition; the wall clock is only a timeout guard that fails the test. No `WaitForSeconds`, no
`Thread.Sleep`, no `Stopwatch` in an assertion. An EditMode test has no clock (Engineering §8). *Measured:* 46 files fix
the step; 14 read `realtimeSinceStartup`, 4 used `WaitForSeconds` (2 files on 4 Dec 2026), 9 EditorTools tests poll with `Thread.Sleep`; two
past bugs came from a float clock. *Unity:* the Input System's test clock steps 1/60 s an update. Check:
`rg -n 'WaitForSeconds\b|Thread\.Sleep|Stopwatch' Assets/Tests` finds no new line in a branch's diff.

**Input comes from Unity's `InputTestFixture`.** A test that presses keys or moves the mouse does it through
`InputTestFixture`, held as a field and called from the shared fixture (our set-ups are coroutines), so the machine's
own devices are cut off and every input setting comes back after. *Measured:* 13 files add virtual devices to the live
input system and set focus by hand; none uses the fixture. *Unity:* Input System 1.20.0's testing pages; the fixture
needs `Unity.InputSystem.TestFramework` referenced and the package in the manifest's `testables`, which ours lacks (a
package manifest change). *Beyond §8, and not set up yet.* Today: §8's "simulated mouse and keyboard" as the 13 files
do it; no new way. Check: once the fixture exists, `rg -l 'InputSystem.AddDevice' Assets/Tests` finds only it.

**Assert our outcome, exactly where it is known.** Assert the value the spec, Path of Building or the client gives,
exactly (a float as §8's golden files compare it); a band only where the claim is about a distribution (§8's
α = 10⁻⁶). Never only "not null", "more than 0" or "did not throw" where a value is known; never only log; never restate
the code under test inside the test; never test Unity's own behaviour unless named as a canary for a Unity upgrade.
*Measured:* 480 rows assert a band where the value is known, 2 assert nothing, `WaterShadingTests` restates the shader's
maths, two tests test Unity. *Unity:* any logged error fails a test; `LogAssert.Expect` in order. *Beyond §8* as a
rule, but nothing in §8 forbids it: write new assertions this way, and never loosen an existing one to pass. Check: the
diff adds no `Is.Not.Null`, `Greater(…, 0)` or `Assert.DoesNotThrow` as a test's only assertion.

**A test's cost budget: EditMode 1 s, PlayMode 5 s.** Over it, the test says why in a comment and is made cheaper first:
an exact distribution (`DropOdds`, `Statistics.ChiSquare`) or a pinned count over a small seeded sample in place of
100,000 rolls; a catalog baked or a zone generated once per fixture. What is still over goes to `[Category("Slow")]`
with its reason. *Measured:* 70 EditMode methods over 1 s were 71% of EditMode's 7.35 minutes; PlayMode's tests over 1 s
are 70% of its time; the cost is sample sizes and repeated set-ups, not Unity. *Unity:* avoid long tests and mark the
unavoidable ones. *Beyond §8:* the two budgets. Today: `Slow` as §8 uses it (8 tests carry it); a new test over budget
says why in its comment. Check: the results XML, each case's `duration` (`Tools/ci/speed/em_classes.py`,
`pm_classes.py`).

**Delete a test another makes at a lower level; merge tests that share a set-up.** A test whose assertion an equal or
stronger lower-level test already makes is deleted in the change that notices it, naming the test that stays. A Content
test that runs a Core rule again on the shipped tables keeps only its data assertions. Tests that build the same thing
(a catalog, a zone, a renderer) share it in the fixture. *Measured:* 98 PlayMode and 9 EditMode full duplicates, 385
EditMode partial. *Beyond §8.* Today: a new test never duplicates a lower one; deleting the existing duplicates is a
change of its own. Check: the measured sheet's row 4 lists removed test methods, each with the test that stays.

**Name the Core tests that can differ under Mono, and run them in Unity on every batch.** A Core test whose outcome can
differ between .NET 8 and Unity's Mono carries `[Category("Mono")]`: the determinism hashes, float text written or
parsed, files read from the repo, `System.Numerics` in exact checks, text encodings, and pins of the client's generators
and hashes. The rest of Core runs on .NET on every change and in Unity once a day. Nothing seeds or keys from
`string.GetHashCode`, in tests either (Engineering §8; `ArchitectureTests.cs:357-368` checks it). *Measured:* 415 of
2,681 Core methods (30 s) are of that kind; the one Core test that failed in Unity in two weeks is one of them and
passed on .NET on the same branch. *Beyond §8, and no test carries `Mono` yet* (`rg 'Category\("Mono"\)' Assets/Tests`
finds none). Today: every Core test runs in both runners as §8 says.

**A test leaves nothing behind.** It writes only to a temporary folder, restores what it changes in a loaded asset, and
keeps no static it filled. *Measured:* 23 tests write files, 2 into the repo; `MechanicContentTests` changes a loaded
asset and relies on its tear-down. *Unity:* `fileCleanUpCheck` fails a test that leaves files; statics survive play mode
here. Check: `git status --porcelain` is empty after a local run.

**Pick the random-order seed yourself.** `Tools/ci/run_unity_tests.sh:20` defaults `SEED=0`, a value Unity's page does
not define; CI passes `run_number * 100 + run_attempt` (`.github/workflows/batch.yml:139`). Pass `--seed` with a non-zero
number and quote it with a failure.

## 3. Characterisation tests and fixes

**A fix starts with a test that fails for the bug, at the lowest level that can hold it.** Engineering §8 says it for
Core; for a bug in scene code the failing test is a Core test once the rule is moved, and a play test only when the bug
needs the engine. A bug's reproduction as a play test is the start, not the end: it moves down if it can. Check: the
test is seen failing before the fix.

**Pin what code does today before its structure changes, where no test pins it.** A characterisation test is written
with a dummy expectation, run, and the real value pasted in. A surprising value stays pinned and is recorded as a bug of
its own, never fixed in the same change. Keep them apart from tests of a spec: a comment on the class names it a
characterisation test, the refactor it serves, and what would make it a spec test or retire it. They sit in the suite of
the layer the behaviour is in, so moving the code to Core moves them with it. Check:
`rg -n 'Characterisation test' Assets/Tests` lists them; the refactor plan names each one it added.

What to pin, in this order: the determinism hashes and golden files already pinned (§4); then a seeded run of the
system's public calls, hashed as `DeterminismTests` hashes (`Assets/Tests/Core.Tests/DeterminismTests.cs`, FNV-1a over
the values' bits), for code with many outputs; then single values for the edges §5 names. A characterisation test of
scene code is a play test only if the code cannot run without the scene, which is itself the reason to move it.

## 4. Determinism hashes

Engineering §8 sets the rule: a pinned hash per seeded system in `Core.Tests/DeterminismTests`, the same from Unity and
`dotnet test`, updated in the same commit with a reason. What this craft adds:

**Treat a moved hash as a moved behaviour.** A structure change never updates a pinned hash, golden file or report. If
one moves, the change is a behaviour change: it goes in its own change, named in its plan, with an explicit yes before
it lands (`refactoring.md` §4). A new seeded system adds its hash before any code that depends on it is restructured.
The hashes are Mono-sensitive by kind. Check:
`git diff <base> -- Assets/Tests/Core.Tests/DeterminismTests.cs Assets/Tests/Core.Tests/Golden` is empty on a
structure-only branch.

Remember what else is pinned by content: the skill sweep's key hashes the code folders `Core`, `Data`, `Gameplay`,
`Bootstrap` and `Diagnostics` (`Assets/Tests/Performance.Tests/SweepKeys.cs:24-27`), so any edit there marks the arena's
pages stale. That is expected, not a moved behaviour.

## 5. What a test must be able to catch

**Pin every edge and branch a rule names.** For each rule a test covers: a case at each named boundary and one either
side of it; each branch a spec states (a rarity, a clamp's two ends); guards and "never yet" markers; and every
combining rule with two different inputs. A test that would still pass with `<` changed to `<=`, or a branch forced
true, is not holding the rule. *Measured on Core's `Combat/` by mutation testing:*

- boundaries moved by one survive: `Assets/Game/Core/Combat/WallRules.cs:24` (`distance < 1e-4f`), `RainRules.cs:29`
  (`arrows <= 0`);
- whole branches pass untested: `Ailments.cs:216` (the magic rarity's exposure reduction), `HitResolver.cs:43` (the
  exposure clamp's two ends);
- guards and defaults: `HeldUseClock.cs:23-25` (the `-1f` "not yet" markers), `RainRules.cs:30` (its argument check);
- combining rules: `MonsterAura.cs:58` and `:62` (two auras merged; never tested with two different auras).

**Run mutation testing as a report on a named folder, outside CI.** Stryker.NET (Apache-2.0) on one Core folder with
that folder's own tests, weekly, the score and the survivors kept, and the survivors turned into tests by the rule
above. Never a per-change check, never a gate. What a trial measured:

- Stryker.NET 4.8.1 refuses `Tools/ci/CoreTests.csproj` (it compiles sources and tests in one project); a scratch split
  into a Core project and a test project referencing it runs all 3,982 tests in 70 s;
- `--mutate` does not narrow the work (98,209 mutants for all of Core); the coverage pass over all tests did not finish
  in 1 h 43 min;
- filtered (`test-case-filter` in the config file) to the 69 classes naming Combat's types it ran in **1 h 12 min
  46 s**: 4,012 mutants, **82.64%**, 617 survived, 96 uncovered;
- weakest: `SkillDot.cs` 51.6%, `HeldUseClock.cs` 58.8%, `MonsterAura.cs` 59.5%, `WallRules.cs` 67.1%, `Leech.cs` 68.3%;
  `Ailments.cs` has the most survivors (134).

The scratch split was not committed and is gone; a repeat run needs it written again. Thresholds: Stryker's defaults
(high 80, low 60, break 0) are reported, never enforced. Check: the run's `mutation-report.json`.

Line coverage (Code Coverage 1.3.0) finds untested code; it is not a score. Combat's 96 uncovered and 617 surviving
mutants show line coverage overstating how well the rules are held.

## 6. When judging tests

The rubric's row "tests that would catch a wrong rule" (`judging-code.md`) reads three of the rules above: the lowest
level, what a test asserts, and when a test goes; and §5 for a rule with edges. Its hard checks include: no existing
assertion removed or loosened, no golden file or pinned hash updated without a stated reason.
