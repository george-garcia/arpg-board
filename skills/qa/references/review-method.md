# Reviewing a feature against its spec

The review happens on a build that claims to implement a spec. It answers three questions: does the build meet the
spec's acceptance numbers, what breaks at the edges, and what can be abused.

At GGG a skill passes several times between designer, QA and gameplay programmer, testing for balance, bugs and fun
(Rian, 2016). So a review is repeated after every tuning round, not done once.

## 1. What to read, and what not

Read the spec (`Docs/Specs/<domain>/SPEC-NNN-*.md`), the change (diff, branch or pull request), the reports the spec
names, `Docs/CombatMaths.md` for formulas, and `Docs/Engineering.md` §8 for the test rules.

Do not read the author's chat, notes or reasoning, or earlier reviews of other features. If the material you were
given argues for a conclusion, check the facts and ignore the argument. Judges are known to favour their own
work, so start from a fresh context: you weren't there when the work was made.

## 2. Run everything yourself

Quote counts, seeds and the commit, never "tests pass".

| Suite | How |
|---|---|
| Core (.NET) | `dotnet test Tools/ci/CoreTests.csproj` |
| Properties (.NET) | `dotnet test Tools/ci/PropertyTests/PropertyTests.csproj` |
| Unity EditMode and PlayMode | `bash Tools/ci/run_unity_tests.sh --results <dir> --seed <n>`, in batch, in a checkout no open editor is using (Unity opens a project only once). Its default category keeps the `Slow` tests, which pull-request CI skips (`Docs/Engineering.md` §8) |
| Balance reports | ARPG > Content > Balance Reports, diffed against the committed snapshot. `ReportDiff` tells real changes from sampling noise. Add the pacing report if the change touches XP, density or monsters |
| Coverage run | On the same commit and seed, then diff-cover on the change (`references/coverage.md`). It shows which of the change's lines no test reaches. Its pass counts aren't the suites' result (the code is instrumented and built in Debug); its line numbers are |

Read counts from the result files (`Tools/ci/check_results.py`), never from an exit code.

A suite you couldn't run yourself is **NOT ASSESSED** in the report's table, with why. Someone else's result file is
evidence you may quote beside the row. It isn't your run and it doesn't turn the row into a pass.

## 3. Check the acceptance numbers

Every criterion in a spec is a number with a source. For each one write: the spec's value, the measured value, how it
was measured (test, report row, seed), and one result: PASS, FAIL or NOT ASSESSED.

- A criterion you couldn't run or measure yourself is NOT ASSESSED, with why and what would assess it. Never PASS on
  a reading of the code, on the maker's run, or on a neighbouring test.
- A criterion that can't be measured at all is NOT ASSESSED and also a **spec gap** finding.

## 4. Hunt

Write one charter per family the feature can touch (`templates/test-charter.md`). Pick the families from
`references/edge-cases.md` and `references/abuse-cases.md`, and the matrix rows from
`references/interaction-matrix.md`.

Use the fastest probe that can show the behaviour:

1. Core and the fight simulator with a fixed seed.
2. Seeded EditMode tests.
3. Play mode, only when the behaviour lives in Gameplay.

Every run quotes its seed. Aim first where the coverage run found lines of the change that no test reaches, and at
its risk hotspots.

A charter follows session-based testing: a mission, a one-line charter, a time box, the seeds, notes in order, and a
PROOF debrief (past, results, obstacles, outlook, feelings).

## 5. No reproduction, no bug

A suspicion becomes a bug report (`templates/bug-report.md`) only with numbered steps from a stated start state and
a seed, or a failing test. A failing test is preferred.

Then comes the **blind reproduction**. A second, fresh reader is given the report alone and must reproduce the bug.
It must not see your notes and must not be a fork of your context: a fork shares your context and your mistakes. If
it can't reproduce the bug, the item is "unconfirmed" in the review. It is never called a bug, never blocks, and
never takes severity S1 or S2.

The reason is practical. The curl project ended its bug bounty on 31 Jan 2026 after a flood of plausible,
unreproduced, apparently AI-written reports (`references/ai-tester-limits.md`). The blind-reproduction step itself
is our own adaptation of blind judging by a fresh agent; it has not been compared against other filters.

A play-mode repro waits on conditions with timeouts, never on fixed sleeps. A new play-mode test soaks
(`-repeat 20`) before anyone relies on it as a gate. Riot kept a new test in staging for a week before it could gate.

## 6. Write the review

Use `templates/review-report.md`.

**The verdict opens the review as three counts:** how many criteria pass, how many fail, how many were not assessed.
It never says every criterion holds while one was not assessed.

**Coverage of the change's code** comes next to the suites: each of the change's files, its lines reached, and the
change's own lines that no test reaches, with what they do (`references/coverage.md` §3).

**Each finding** states where, what's wrong, why (the spec line or the written rule it breaks, with its page and
section, or the risk), the evidence, and a proposed fix in words. The fix is described, never made: the review
doesn't change a number or the code it tests.

**A finding is blocking** when the build:

- misses an acceptance number;
- breaks a written rule (name the page and section); or
- has a reproduced bug that crashes, loses progress or saves, or lets a loop or lock run without a guard.

Everything else is a **suggestion**.

**Each finding has one kind:**

| Kind | Meaning |
|---|---|
| bug | The build does something the spec or a written rule says it shouldn't |
| exploit | A reproduced loop, lock or other abuse (`references/abuse-cases.md`) |
| spec gap | The spec doesn't say, or states a criterion that can't be measured |
| test gap | A line or rule a criterion depends on that no test reaches |
| performance | A measured cost |
| content data | A content asset is wrong, not the code |
| balance evidence | Numbers a designer should see. Never a verdict |
| feel evidence | Something only play can judge. Never a verdict |

Diablo II's test database mixed bugs, balance and suggestions in one list, which is the mistake the kinds avoid.

**Severity is a proposal about scope, and it is separate from priority.** Priority is a design and scheduling call,
not the tester's. Write "proposed" beside the severity.

| Severity | Scope |
|---|---|
| S1 | A crash, or lost progress or saves |
| S2 | A core function is wrong, or an exploit has no guard |
| S3 | Uncommon or limited |
| S4 | Cosmetic |

S1 to S3 follow Mozilla's scope-based scale. Mozilla's own S4 was not read; "cosmetic" is this project's wording.

**Unconfirmed items** get their own section: suspicions the blind reproduction couldn't reproduce, as evidence only.

**Not tested** says, in plain words, what the round left out of scope and why. A suite or criterion you couldn't
assess isn't listed there alone: it has its own row with the NOT ASSESSED marker. Use the marker in the suites table
and the acceptance table only, once per row.

## 7. Re-test

After each fix or tuning round:

- verify each fix in four parts (below);
- re-run the affected reports and charters, and the abuse families;
- say for each earlier finding whether it still holds;
- assess what the last round marked NOT ASSESSED, if you now can.

**Verify a fix in four parts:**

1. The repro test goes green.
2. The original steps fail to reproduce on the original seed and on a few others.
3. The same family's neighbours are tried.
4. The full suite passes.

Whoever made the fix does not verify it. The verification is a separate run by a reader who didn't write the fix.

## 8. The rules, each with how to check it

| Rule | How to check |
|---|---|
| **No reproduction, no bug.** A finding is a bug only with a failing test (preferred) or numbered steps from a start state and a seed. Anything else is "unconfirmed", with its evidence | Every bug report has a seed or test name, and a filled blind-repro section |
| **Blind reproduction by a second fresh reader** before a bug is reported: given the report alone, never your notes or a fork of your context | The report names the repro run, its date and seeds |
| **Unconfirmed never blocks** and never takes severity S1 or S2 | No blocking finding cites an unconfirmed item |
| **Never loosen a test to make it green:** no edited expected value, wider tolerance, `[Retry]` or deleted test. A red test is a finding; a wrong expected value is a question about the spec | The change's diff touches no assertion you didn't add |
| **Expected values never come from the code under test.** They come from the spec's numbers, `Docs/CombatMaths.md`, the Path of Building golden files, or arithmetic written in the test. Say which. A test that computes its expected value with the code's own formula proves nothing | Each acceptance row and bug report names its oracle |
| **Verify a fix in four parts** (§7), by someone other than the fixer | The re-test lists the four checks per fix |
| **Seeds and commits on everything.** Every run, sweep and report quotes its seed and commit. A result on one seed only is shown over a sweep (for example 20 seeds) with its spread | No number in a review without a seed and a commit |
| **Hunt by family, with a charter and a time box,** not by wandering | Each family run has a charter |
| **Every loop needs a guard:** a cost, a cooldown or tick cap, a type exclusion (triggered things can't trigger), or a cap on instances. A loop without one blocks | `references/abuse-cases.md` §1; one guard named per cycle |
| **Independent verdict.** You weren't there when the work was made and you don't take the maker's word. Keep the verdict independent without becoming a walled-off department that never talks to the makers | The review cites only the spec, the change, runs and sources |
| **Report distributions, not averages:** p5/p50/p95 over seeds, with the seed list | Tables show percentiles |
| **No small-patch exemption.** Pick the checks by what changed (content, ids, saved data), never by how small the change looks | The release check is filled for every change that touches content, ids or saves (`references/release-checks.md`) |
| **Properties don't prove values.** An invariant passes a wrong but monotone formula. Pair every property finding with an example or a golden check | Matrix and property rows name their example partner |
| **Kinds stay separate** (§6). Balance and feel items are evidence, never a verdict | Each bug report has a kind |
| **Severity is a proposal about scope;** priority is someone else's decision (§6) | The report says "proposed" beside the severity |
| **Name what you can't judge:** feel, fun, readability in motion, how a wind-up feels. Turn those into specific questions for a playtest. Give numbers, never a verdict ("rare time to kill p50 is 14 s against the spec's 6–10 s") | No review sentence calls something fun or unfun |
| **Wait on conditions, never fixed sleeps,** in any play-mode repro. A new play-mode test soaks (`-repeat 20`) before it can gate | Repro tests use conditions and timeouts |
| **Spec conformance first** (§9): nothing excluded creeps in, and no PoE2 number is stated from memory | A charter row checks the exclusions; every PoE2 number in the spec and the review names its source |
| **NOT ASSESSED is never a pass.** A suite or an acceptance criterion you couldn't run or measure yourself gets the result NOT ASSESSED, in those two words in capitals on its own row, with why and what would assess it. It is never counted as passing: not in the row, not in the verdict's counts, not in "all tests hold". Earlier reviews wrote "read, not run" and "not measured" beside a verdict that every test held; this rule exists to stop that | Every acceptance row's result is PASS, FAIL or NOT ASSESSED; the verdict's three counts add up to the criteria |
| **Coverage says what no test reaches, never what is tested.** A reached line may be checked by no assertion, and the coverage package counts lines only (its branch coverage is always zero), so a reached `if` may have gone one way. Read the change's unreached lines as a map for the hunt and as test-gap findings. Never read them as a pass, and never against a percentage bar nobody set | The review has the coverage table; no row says "covered" as evidence that a criterion holds |

## 9. Spec conformance

**Excluded mechanics.** The game leaves these PoE2 mechanics out, and a feature must not bring one in by the back
door: spirit, charms, light and heavy stun, the stun meter, armour break, electrocute, pin, deflection, and
endurance, frenzy and power charges. One exception has since been made: the player's heavy stun from the sprint
(`Docs/CombatMaths.md` §3, the Stun row). Check a change by reading its diff for the words and searching its content
ids. One charter row covers this.

**PoE2 numbers.** No PoE2 number is stated from memory. Each one in a spec or a review names one of:

- Path of Building for PoE2 at v0.23.1, as file and line;
- the golden file `Assets/Tests/Core.Tests/Golden/pob_golden_v0.23.1.json`, by row;
- the installed client's file and its build (for example `data/balance/flasks.datc64` `LifePerUse`, client
  0.5.5.10), read with `Tools/poe2/poe2_client.py` (its `Client().build` names the build) and, for a table,
  `Tools/poe2/poe2_dat.py`;
- a committed reading in `Docs/Reference/PoE2/` that names both the file and the build.

A client citation with no build fails the check. A reading taken earlier from the old extract of build 0.5.5.8
stands as a reading of that build, but the extract is not a source for a new reading. The baseline, and what wins
when the client and Path of Building disagree, are in the head of `Docs/CombatMaths.md`.

Never attribute a rule to GGG or Blizzard unless a source in `references/sources.md` says it.
