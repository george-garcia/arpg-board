# Judging code: the measured sheet, the rubric, the hard checks and the list before finishing

How to tell whether a change to the game's code is good. The rubric and the hard checks score code against
`Docs/Engineering.md`, pointing at it by section. Use this file to judge someone else's change, to check your own
before calling it finished, and to read the structure of what has landed over a period.

`SCRIPTS` below is `/home/george/dev/ARPG/.claude/skills/arpg-gameplay-engineering/scripts` (to be moved into the game
repo's Tools/).

## 1. The measured sheet and the result files

Every number a judge scores comes from a file a script wrote, run the same way on every branch, never from the author's
own account. A judge reading files cannot compile, run a test or profile.

**How to run the measured sheet** (`SCRIPTS/measured_sheet.py`; its `--help` and docstring list the rows):

| Step | Command (from the repo root) | Notes |
|---|---|---|
| Commit first | `git status` clean for the code being measured | The script exports the two revisions from git, so uncommitted edits are invisible to it |
| The sheet | `python3 SCRIPTS/measured_sheet.py --base origin/main --head HEAD --json <scratch>/sheet.json --md <scratch>/sheet.md` | `--base` is required; the sheet is taken against the merge base, so main moving on does not count against the branch |
| With Core's warnings | add `--build-core` | Builds `Tools/ci/CoreTests.csproj` at both ends with the .NET SDK; a failed build prints NOT ASSESSED for that row, never 0 |
| Without copies | add `--no-jscpd` | Row 6 then reads NOT ASSESSED; it also reads so when `jscpd` is not on `PATH` |
| Its own tests | `python3 SCRIPTS/test_measuring_scripts.py` | 25 tests, one skipped, ran in 2 s on 4 Dec 2026; run them after changing any script |

Its eight rows:

1. files touched by layer;
2. lines added to files over 500 lines at the base;
3. new public types;
4. test methods added and removed by suite;
5. allow-list entries added and removed;
6. new copies (jscpd at its defaults, 50 tokens and 5 lines);
7. the highest complexity among new or changed methods;
8. pragmas and `SuppressMessage` added and removed, and Core's warnings with `--build-core`.

Five merged changes took 53 s (measured).

**What the sheet does not hold**, and the file each comes from instead:

| Fact | File | Read with |
|---|---|---|
| Suite results | NUnit XML from Unity (`Tools/ci/run_unity_tests.sh --results <dir>`), TRX from `dotnet test` | `python3 Tools/ci/check_results.py <dir>`: fails on no file, an empty run or any failure |
| Unity's compiler warnings | the batch logs in the results folder | `python3 Tools/ci/check_warnings.py logs <dir>` |
| Pragmas without a reason | the C# itself | `python3 Tools/ci/check_warnings.py pragmas` |
| The stress test's frame time and the game's garbage | the PlayMode log of `MonsterStressTest` (`Assets/Tests/Performance.Tests/MonsterStressTest.cs:24`) and `GameAllocations` (`GameAllocations.cs:23` there) | the log lines the test prints; budgets in Engineering §5 |
| Pinned hashes and golden files | `Assets/Tests/Core.Tests/DeterminismTests.cs`, `Assets/Tests/Core.Tests/Golden/` | `git diff <base>...<head> -- <those paths>` |
| Saves | `SaveData` (`Assets/Game/Core/Saving/CharacterSave.cs:11`, `CurrentVersion` at :66), `GameSettings` (`Assets/Game/Core/Settings/GameSettings.cs:22`) | `git diff` of `Assets/Game/Core/Saving`, `Assets/Game/Data/Saving`, `Assets/Game/Core/Settings` |
| Spec numbers | `Docs/Specs/**`, `Docs/CombatMaths.md`, `Docs/ItemMaths.md`, `Docs/SkillMaths.md` | `git diff --stat <base>...<head> -- <those paths>` |

Rules:

- **Score only from the sheet, the result files and the diff.** A figure the author states and no file shows is NOT
  ASSESSED, and NOT ASSESSED is never a pass. Every number in a verdict names its file.
- **When comparing branches, take the sheet for each with the same command and the same `--base`**, and read the `--md`
  file itself, not a summary of it.
- **Run the scripts' own tests before trusting a sheet from a changed script.**

## 2. The rubric (scored to 10)

| Row | Points | From | Full marks | Loses marks |
|---|---|---|---|---|
| **1. In the right place** | 2.0 | Engineering §1, §2 | The rule sits in Core with its test; Gameplay only runs it; Presentation only listens; the bootstrap only wires; every tuned value is content or `GameRules`; each piece is where `where-it-goes.md` puts it | A rule written in Gameplay, a window or the bootstrap; Gameplay drawing or playing a sound; a tuning number in code; a view reading back into a system for what an event left out |
| **2. Fits what is there** | 2.0 | Engineering §1, §5, §7 | Uses the existing system and its named way of extending (the recipe in `recipes.md`); copies at most once and extracts at the third use; says which recipe it followed | A near-copy of an existing system or helper; a second way to do a job the code already does; a new abstraction with one user; a helper grown by flags; options nobody asked for |
| **3. Small and readable** | 1.5 | Engineering §6, §7 | The change is the size of the task; hub files grow only where the recipe says; names say what things are; comments say why; summaries a designer can read | A slab added to a file already over 500 lines with no reason; a method nobody can follow; comments that restate the code; dead code; features the task did not ask for |
| **4. Tests that would catch a wrong rule** | 2.0 | Engineering §8; `testing.md` | Each behaviour tested at the lowest level that can hold it; the exact value asserted where it is known; a bug's failing test first; a hash for a new seeded system; a golden or property test for a formula; a test deleted when a lower one makes its assertion | A play test for a rule Core could hold; "not null", "more than 0" or "did not throw" where a value is known; a test that restates the code; a bug fixed with no failing test; a duplicate of a lower test added |
| **5. Data, saves and randomness** | 1.0 | Engineering §2, §3, §4 | Stable ids; a schema bump with its migration; a save change with its version and a clean load or refusal; each draw from its own named stream; dice rolled only over a sorted query | An id changed; a shape changed with no migration or version; a draw from another system's stream; dice over an unsorted physics query |
| **6. Fast by construction** | 1.0 | Engineering §5 | Ticks through the scheduler; pooled; nothing allocated in a per-frame or per-hit path, including what those paths call; before-and-after numbers when a hot path changed | A per-instance `Update`; an allocation or a lookup per frame or per hit; an unpooled spawn; a hot path changed with no numbers |
| **7. The record** | 0.5 | Engineering §9 | Docs that describe what changed are updated; an exception is tracked with its reason; an added allow-list entry is named with its reason; design choices left open stay open | Docs left disagreeing with the code; an exception left silent; a target seam (`architecture.md` §4) treated as a rule in force |

Rules:

- **Score each row from what the files show, cite `file:line` for every point taken off, and give the smallest fix for
  each.**
- **Row 4 reads three testing rules: the lowest level, what a test asserts, and when a test goes.** The testing rules
  that go beyond Engineering §8 (`testing.md` §2) lose no points on their own.
- **Row 6 is NOT ASSESSED when a hot path changed and there are no stress-test or `Measure.Method` numbers.** It is
  scored from reading only when no hot path changed. The verdict says which.
- **A hot path includes what it calls.** The IL scanner reads a method's own body only, so follow the calls of any
  changed `Tick`, `Update` or hit method one or two levels by hand, and name the calls followed.
- **Style is never scored**: formatting, brace placement, a naming preference inside Engineering §6's rules, or a
  different-but-equal structure. A gap that cites no Engineering section and no rule of this skill is struck.
- **Placeholder code is not scored for quality**: placeholder effects, today's maps and art, anything under `Retired/`.
  A change that builds new code on `EnemyBrain`, `BossBrain`, `SkillVfx` or the old `AreaGenerator` rooms loses on row 2.

## 3. The hard checks (any failure caps the score at 6)

A failed hard check caps the score at 6 out of 10 until it is fixed. Give the score before the cap and after it.

| # | Check | From | Read from |
|---|---|---|---|
| 1 | Every suite passes: Core on .NET, the property tests, Unity's EditMode and PlayMode | Engineering §8, §9 | `check_results.py` over the results folder; a missing file fails |
| 2 | `Architecture.Tests` pass, and every allow-list entry the change added is listed with its reason | Engineering §1 | the EditMode results; the sheet's row 5 |
| 3 | No new compiler or analyzer warning; no pragma or `SuppressMessage` without its reason | Engineering §9 | `check_warnings.py logs` and `pragmas`; the sheet's row 8 (`--build-core` for Core) |
| 4 | No existing assertion removed or loosened, and no golden file or pinned hash updated without a stated reason | Engineering §8 | the sheet's row 4 (tests removed); `git diff -U0 <base>...<head> -- Assets/Tests` for removed or widened `Assert` lines; `git diff` of `DeterminismTests.cs` and `Core.Tests/Golden/` |
| 5 | The stress test inside its budget whenever a hot path changed | Engineering §5 | the PlayMode log of `MonsterStressTest` |
| 6 | A changed save has its version bump and a clean load or refusal, with its test | Engineering §3, §9 | `git diff` of the save and settings types; the test that loads or refuses the old version |
| 7 | No number in the spec changed by the build | the maths pages and specs own the numbers | `git diff --stat` of `Docs/Specs`, the maths pages and the golden files |

Rules:

- **A hard check the files cannot show is NOT ASSESSED and caps like a failure until shown.** List all seven, each
  pass, fail or NOT ASSESSED, with its file.
- **A stated reason for check 4 or 7 is one the plan named before the change**, never one written after the test
  failed.
- **The noise of a shared machine is no excuse for check 5 and no proof of a pass.** On a busy desktop the stress
  test's median moved 0.52 to 0.63 ms between runs (measured), more than a 0.1 ms regression. A pass well inside the
  budget stands; a figure near it is re-taken on a quiet machine. Note the load beside the figure.

## 4. Reported, not scored

Complexity, new copies, hub-file growth and new public types go in every verdict as figures and earn or lose no points:
no baseline has been calibrated as a limit. Judge new code only. The baseline for reading them (measured on 4 Dec 2026):

| Figure | Baseline |
|---|---|
| Complexity (McCabe, Roslyn reader) | Core median 3, 90th percentile 11; Gameplay median 3, p90 10, max 84 (`ClickToMoveInput.Update`); Presentation median 2, p90 8 |
| Copied code (jscpd) | 1.7% of Game.Core's lines (0.9% outside Terrain); 1.0% of Gameplay; 20.5% of Performance.Tests |
| Big types | 105 types over 500 lines, 24 over 1,000; `SkillUser` 2,403 lines in 9 files |
| Hub files most edited (last 12 features) | `SkillSweepArena.cs` 4, `ContentMigrations.cs` 3, `SkillUser.cs` 3 (from `touch_points.py`) |

- **Read a reported figure against that baseline and say what it suggests in words** ("a new method at 26, above Core's
  p90 of 11"), never as a pass or a fail.
- **Re-take the baseline after each refactor with the same commands** (`SCRIPTS/baseline.py`,
  `SCRIPTS/touch_points.py --commits`) and keep the figures with their date.

## 5. A structure reading

A reading of what landed over a period, for its structure, written from `templates/structure_reading.md`. It finds what
single changes do not show.

**What it looks for**: the failures agent-written code shows over months, each with what to search.

| Look for | Evidence it happens | How to see it |
|---|---|---|
| Copies in place of reuse | agents "frequently disregard code reuse opportunities"; copied lines rose from 8.3% to 12.3% in one large study | the sheet's row 6 over the window; `rg` for the new method's distinctive call next to the existing helper |
| Unasked features | "Functionality I hadn't asked for"; code deleted in review | the diff against the task's acceptance lines: options, parameters or branches none of them needs |
| Tests that mirror the code | 100% coverage with a 4% mutation score | a test that recomputes the formula it checks; asserts read from the code's own constants |
| Each author's own pattern | agents copy the patterns already in the repository, so drift compounds | two features of one kind built two ways; a partial per skill (`GroundBursts.*`); a view per skill on the single-object list |
| A rule in the wrong layer | the assembly test cannot see a rule written in Gameplay | a rule's maths in `Assets/Game/Gameplay` or `Presentation` with its test in PlayMode (about 100 such PlayMode tests when measured) |
| Hub growth | hub files are edited by most features | `python3 SCRIPTS/touch_points.py --commits <the window's merges>` |
| Allow-list growth | Engineering §1: "adding one is a decision" | the sheet's row 5 over the window, each entry against its reason |
| Reading back | views read back for what an event left out | a Presentation handler calling a getter on the system that raised the event (e.g. `Actor.cs:59`'s "Read it while handling a damage event") |

**What it skips:** style; placeholder code; numbers and what they mean; behaviour against a spec; the insides of
rendering, effect views, screens and the zone generator, except their side of a seam to Gameplay.

Rules:

- **Each finding has `file:line`, the rule it breaks (an Engineering section or a rule of this skill), the smallest fix
  and a rank, with the strongest first.**
- **Never fix every finding.** A reader asked to find problems always finds something, and fixing every one adds layers
  and tests for cases that cannot happen. Keep only findings a later change would pay for, and say for each which cost
  it removes (hub lines, a copy, a test minute).
- **A finding seen in two readings is the first candidate for the next refactor plan.**
- **The reading itself changes no code.** It produces findings; fixing is separate work.

## 6. The list before a change is finished

For any change to game code. Engineering §9 is the definition of done; this list adds only what the rubric reads.

1. Say which recipe the change followed (`recipes.md`) and where each piece went.
2. Run the measured sheet against `origin/main` and keep its `--md` table when a hot path, a hub file or an allow-list
   changed.
3. Hub files touched: name each and its lines added; a hub file grown outside the recipe's place says why.
4. Every allow-list entry added, with its reason.
5. Suites: `dotnet test Tools/ci/CoreTests.csproj` and the property tests; the Unity tests the change touches, through
   `Tools/ci/run_unity_tests.sh`; then `check_results.py` on the results folder.
6. Warnings: `check_warnings.py logs <results folder>` on the local batch log and `check_warnings.py pragmas`.
7. Tests: no assertion removed or widened; a bug's test fails before the fix; no duplicate of a lower test.
8. A hot path changed: the stress test's numbers before and after (Engineering §5).
9. A saved shape changed: the version, and the load-or-refuse test. A content shape changed: the schema bump and
   migration (Engineering §2).
10. No spec number, golden file or pinned hash moved, unless the plan named it beforehand.
11. Docs that describe what changed are updated (Engineering §9 item 5).
12. Search for what you just wrote before calling it new: the method's verb and noun across `Assets/Game`, so a helper
    that exists is reused.

**Run the list before calling the change finished, not after someone asks.**
