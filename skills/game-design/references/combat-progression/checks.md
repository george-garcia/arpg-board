# Combat and progression: checks and the rules that get forgotten

The domain's checks before review, on top of the general ones in `references/specs.md` §6, and the one-line rules that are most often missed.

## 1. What the domain covers

Damage, defence and ailment formulas (PoE2's ailment buildup and exposure), player stats and pools, attributes, monster scaling by level and rarity, XP, the level penalty, the resistance penalty and the death penalty, flask charges, and the balance reports and fight simulations. The record is `Docs/CombatMaths.md`; specs are in `Docs/Specs/combat/`.

## 2. How to approach the two kinds of work

**A tuning change** (`references/tuning-workflow.md`):
1. Read the evidence; run the reports for that kind of problem (`balance-reports.md` §2).
2. Find the outlier (area, monster, rule) before any global number (`references/principles.md` G15).
3. Predict with `balance-maths.md` §6; one variable, one expected number.
4. Change it in data (a content migration for shipped assets); re-run the same seeds; log it (`templates/change-log-entry.md`); keep or revert.
5. A set of changes toward one goal is a balance pass with a manifesto (`templates/balance-manifesto.md`).
6. Write what should be checked in play (`templates/balance-test-plan.md`).

**A system** (`references/specs.md`):
1. Baseline: the PoE2 formula and where it was read (`hit-pipeline.md`, `ailments.md`, `monster-scaling.md`, `progression-and-xp.md`).
2. Spec with `templates/system-spec.md`: deviations with reasons, `GameRules` fields, acceptance tests as numbers, reports that must pass.
3. Write the balance test plan (`templates/balance-test-plan.md`) the build is checked against.
4. Update `Docs/CombatMaths.md` in the same commit as any `GameRules` change.

**A monster's numbers:** `templates/monster-numbers.md`, multipliers against the level tables, XP % = life multiplier. Its behaviour, attacks and pack role: `templates/monster-spec.md` (`references/encounters/`).

## 3. Checks

The ten general checks in `references/specs.md` §6 are this domain's checks: baseline diff, unit tests, the pacing gate, survivability and time-to-kill tables, the more-ledger, exclusions, level ranges, pages agreeing, snapshots and golden files, today's monsters.

## 4. The rules that get forgotten

- Pools change with the monster tables, never alone: PoE2's hits to die come from the two together.
- Ailments use the pre-mitigation hit; a crit's ailments use the crit hit, with no extra +50%.
- Penetration stops at 0; only exposure goes below 0; exposure applies before the cap.
- Chill needs a raw 30% (cold hit ≥ 0.3 × threshold); uniques then halve the slow.
- XP % = the monster's life multiplier unless a reason is written.
- Rarity life and XP are PoE2's data. Unique life ×29 and damage ×0.65 are the rule for bosses (`Docs/CombatMaths.md` §4). No area has a boss today.
- XP and density changes are the costliest to retest: always attach the pacing diff.
- The balance sheet is generated, never hand-edited.
- Every number change is logged with its reason; a miss is reverted, not defended.
- A PoE2 number Path of Building lacks is in the client's files before it's in a video: read the client's tables and name the file and build first.
- Reports come before review; fun is judged in play.
- "Today the game does X" names the code or data file it was read from; acceptance tests go in one pass/fail table; predictions show their working.
- Never mark a row as a deliberate deviation without its reason and date.
