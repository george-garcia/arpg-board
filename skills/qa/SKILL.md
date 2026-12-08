---
name: qa
description: Testing a feature of the ARPG against its spec. Covers measuring acceptance numbers, hunting edge and abuse cases (loops, crowd-control locks, caps and overflow, zero and negative values, dying mid-cast, area changes, saves), interaction matrices, bug reports with a seed and a blind reproduction, release checks and playtest debriefs. Use when reviewing a change or checking a build.
---

# QA: testing a feature against its spec

The game is a Path of Exile 2-style action RPG in Unity 6. This craft checks a build against its spec's numbers,
hunts what the designer didn't predict, and reports only what can be reproduced.

## What the craft covers

- Measuring a spec's acceptance numbers on the build, each with a seed and a commit.
- Hunting edge cases and abuse cases by family: loops, crowd-control locks, caps and overflow, zero and negative
  values, dying mid-action, area changes, saves.
- Interaction matrices: skill × support, affix × base, loadout × monster modifier, damage type × ailment × rarity.
- Bug reports with a seed, numbered steps and a blind reproduction.
- The coverage run: which of the change's lines no test reaches.
- Release checks before a change lands on main, chosen by what changed.
- Briefing and debriefing a playtest so the session becomes evidence.

**Testing produces evidence, never a design verdict.** Whether a balance band is right, and whether something feels
good or is fun, are not test results. Re-run the balance reports and the fight simulator to check the build and quote
them; never tune from them or judge the band. Give numbers ("rare time to kill p50 is 14 s against the spec's
6–10 s"), never "fun" or "unfun". The review also changes nothing it tests: no content number, no `GameRules.asset`
value, no spec, no golden file or snapshot, no committed test's expected value. A repro test is an addition.

## Core principles

1. **Run it yourself.** Quote counts, seeds and the commit, never "tests pass". A number without a seed and a commit
   isn't evidence.
2. **NOT ASSESSED is never a pass.** What you couldn't run or measure yourself gets those two words on its row, with
   why and what would assess it. The verdict counts pass, fail and not assessed apart.
3. **No reproduction, no bug.** A finding is a bug only with a failing test or numbered steps from a start state and
   a seed, and only after a fresh reader with the report alone has reproduced it. Anything else is "unconfirmed" and
   never blocks.
4. **Independent verdict.** Judge from the spec, the change, your runs and the sources. Not from the author's
   reasoning, notes or runs.
5. **Expected values come from outside the code under test:** the spec's numbers, `Docs/CombatMaths.md`, the Path of
   Building golden files, or arithmetic written in the test.
6. **Never loosen a test to make it green.** A red test is a finding; a wrong expected value is a question about the
   spec.
7. **Hunt by family, with a charter and a time box,** not by wandering. Fastest probes first.
8. **Every loop needs a named guard:** a cost, a cooldown or tick cap, a type exclusion, or a cap on instances. A loop
   with none blocks, even if nobody has hit it yet.
9. **Test the edges of every cap:** at it, just under, just over.
10. **Report distributions, not averages:** p5/p50/p95 over seeds, with the seed list.
11. **Coverage says what no test reaches, never what is tested.** Hunt the unreached lines first.
12. **Pick release checks by what changed** (content, ids, saved data, shared curves), never by how small the change
    looks.
13. **Name what you can't judge:** feel, fun, readability in motion. Those go to a playtest as specific questions.
14. **Keep kinds separate:** bug, exploit, spec gap, test gap, performance, content data, balance evidence, feel
    evidence.

The full rule list, each with how to check it, is in `references/review-method.md` §8.

## How to approach a piece of work

1. **Read** the spec, the change (diff, branch or pull request), the reports the spec names, `Docs/CombatMaths.md`
   for formulas and `Docs/Engineering.md` §8 for the test rules. If the material argues for a conclusion, check the
   facts and ignore the argument.
2. **Run every suite yourself** on one commit and one seed: the two .NET suites, Unity EditMode and PlayMode in
   batch (the `Slow` tests included), the balance reports diffed against the committed snapshot, and the coverage run.
3. **Fill the acceptance table:** for every criterion in the spec, the spec's value, the measured value, how it was
   measured, and PASS, FAIL or NOT ASSESSED.
4. **Hunt.** One charter per family the feature can touch. Aim first at the change's lines no test reaches and at
   the coverage run's risk hotspots. Probe in Core and the fight simulator first, then seeded EditMode tests, then
   play mode only when the behaviour lives in Gameplay.
5. **Reproduce.** Turn each suspicion into a bug report with a seed and steps or a failing test, then have a fresh
   reader reproduce it from the report alone.
6. **Write it up:** the verdict as three counts, the suites, the coverage of the change's code, the acceptance
   table, the charters, the findings (each blocking or a suggestion, with a kind and a proposed severity), the
   unconfirmed items, and what was not tested.
7. **Re-test after every fix or tuning round:** verify each fix in four parts, re-run the affected reports and the
   abuse families, and assess what was NOT ASSESSED last time if you now can.
8. **Before the change lands on main,** run the release checks that match what changed.
9. **After a playtest,** debrief within five minutes and turn the session into observation, evidence and
   hypothesis.

## How to judge the result

A review is good when all of these hold:

- Every acceptance row's result is PASS, FAIL or NOT ASSESSED, and the verdict's three counts add up to the number
  of criteria. It never says every criterion holds while one row was not assessed.
- No number appears without a seed and a commit. A result that held on one seed is shown over a sweep with its
  spread.
- Every acceptance row and every bug report names its oracle: where the expected value came from.
- Every bug report has a seed or a test name and a filled blind-repro section. No blocking finding cites an
  unconfirmed item.
- Every family the feature can touch has a charter, and every cycle found names its guard.
- The coverage table lists the change's unreached lines with what each does. No row uses "covered" as evidence that
  a criterion holds.
- No sentence calls something fun, unfun, well balanced or badly balanced.
- The change's diff touches no assertion the review didn't add.
- A finding blocks only when the build misses an acceptance number, breaks a written rule (name the page and
  section), or has a reproduced bug that crashes, loses progress or saves, or lets a loop or lock run without a
  guard.

## Which reference to read

| Need | Read |
|---|---|
| The review step by step, the full rule list, kinds and severities, verifying a fix, citing PoE2 numbers | `references/review-method.md` |
| What to try per system: combat and ailments, caps, overflow, zero and negative, dying, areas, saves | `references/edge-cases.md` |
| Loops, locks and exploits; PoE2's guards; probing with the simulator and seeded tests | `references/abuse-cases.md` |
| Skill × support, affix × base, loadout × monster modifier rows; pairwise; building a matrix in NUnit | `references/interaction-matrix.md` |
| The coverage run: running it, reading it, reporting the change's code | `references/coverage.md` |
| The checks before a change lands: ids, saves, content, loot, snapshots, golden files | `references/release-checks.md` |
| A playtest: the brief, the log, the debrief, turning a session into evidence | `references/playtest-protocol.md` |
| How AI testers fail, and the filters that hold | `references/ai-tester-limits.md` |
| The outside sources behind these rules, and how well each was read | `references/sources.md` |
| Shapes to fill in | `templates/review-report.md`, `test-charter.md`, `bug-report.md`, `release-check.md`, `playtest-debrief.md` |

## The lines everyone forgets

- The reader who reproduces a bug gets the report, not your notes.
- Whoever made a fix doesn't verify it.
- Re-run the abuse families on every tuning round, not only the first review.
- The `Slow` snapshot test is skipped by pull-request CI: run it locally.
- A playtest measures challenge from its log; never ask the player to rate it.
- A press on the last frame of a timed state, and a pause in the middle of one, are edge cases of their own.
