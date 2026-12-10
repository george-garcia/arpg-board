# Tuning workflow

How a number changes: the loop, exploring a range, the change log, balance passes and their manifestos, and what never to do.

## 1. The loop (one variable per measured pass)

1. **Observe.** A report, a review note or a note from play (the playtest log) names a problem. Write it down with its evidence (report, seed, run). Find the outlier first (`principles.md` G15).
2. **Diagnose with the reports.** Run the reports `combat-progression/balance-reports.md` §2 lists for that kind of problem. Name the area, monster or rule responsible. Check `combat-progression/balance-maths.md` §6's quick predictions before changing anything.
3. **Hypothesis.** One variable, one expected effect, as a number ("a normal monster's TTK at area level 10 falls from 3.2 s to 2.5 s"), with its working: the arithmetic in a line, or the harness run (seed, output path).
4. **Change one variable.** In data only (`GameRules` or a content asset), through a content migration if it's a shipped asset (`Docs/Engineering.md` §2). Never several unrelated variables in one measured pass.
5. **Measure.** Re-run the same reports with the same seeds; diff before and after.
6. **Log it** (`templates/change-log-entry.md`): field, old → new, evidence, expected, measured, kept or reverted.
7. **Kept or reverted.** If the measured effect misses the hypothesis by more than half, revert and log why (`principles.md` G20).
8. **Play.** The verdict from play is recorded in the entry. Write what should be checked in play in `templates/balance-test-plan.md`.

## 1a. PoE2 numbers are not tuning knobs yet

PoE2's values are the baseline as they are. While the game lacks real skills and weapons, a failing report is fixed in the game's own content numbers, never in a PoE2 constant or table. Pack rarity chances are a content number. Pack size is PoE2's and does not move. Monsters per area are density, which is level design's, and are PoE2's in the pacing walk: a change there is asked for with the pacing diff. If that can't keep the pacing gate, it is an open design question. Deliberate departures from PoE2 come later, from play with real builds.

## 2. Exploring: double it or cut it in half

When a value's right range is unknown, move it by ×2 or ×0.5 first to see the shape of the response, then narrow (Sid Meier's rule, as Soren Johnson reports it). Only one variable at a time even when exploring.

## 3. The change log

One entry per change, from `templates/change-log-entry.md`. An entry is a record on the board, belonging to the task that makes the change; the batch writes it into `Docs/BalanceLog/`, whose files are never edited by hand. Never add to `Docs/BalanceLog.md`: it is closed. A change to a maths page gets an entry too, a records-only one included: `Docs/CombatMaths.md` and `Docs/SkillMaths.md` carry no version line to bump. `Docs/ItemMaths.md` keeps its own, because it is the item rules' version (`LootRules.ItemRulesVersion`), stamped on items.

The log is the history of every tuning number after the PoE2 baseline. A `GameRules` value that differs from `combat-progression/poe2-baseline.md` without a log entry or a reason in `Docs/CombatMaths.md` is a defect.

## 4. Balance passes and manifestos

A **balance pass** is a set of changes made together toward one goal (the re-baseline onto PoE2's numbers; a gem pair's pass, such as `Docs/Balance/SPEC-048_manifesto.md`). Every pass gets a manifesto (`templates/balance-manifesto.md`): problem, evidence, goal, changes, expected effect, follow-up. Rebasing a skill onto PoE2's rows is a balance pass with a manifesto, not a fix.

A pass may hold several changes, but each change inside it is still measured and logged on its own where possible. When changes must move together (pools with monster tables), say so and measure the bundle.

## 5. Nerfs and buffs

- A nerf to a core build comes with an alternative, a buff elsewhere in the same pass (Diablo IV 1.1.0's lesson: `combat-progression/precedents.md` E11; `principles.md` IV-23).
- When a nerf or a buff ships is a release decision, not a tuning one. Never write a landing time as if it were decided.

## 6. Which report after which change

`combat-progression/balance-reports.md` §2. XP and density changes are the most expensive to retest: always attach the full pacing diff.

## 7. Never

- State a PoE2 number from memory or PoE1 data.
- Change several unrelated variables in one measured pass.
- Tune without running the report and logging the change.
- Add a new "more" without a ledger row (`combat-progression/balance-maths.md` M1).
- Make a sweeping change look local: say plainly when it shifts the whole curve (GGG's own lesson, 2021).
- Treat a passing report as proof of fun.
- Tune by editing engine code: tuning changes data.
- Hand-edit the balance sheet: it is generated.
- Defend a miss: a change that misses is reverted.

## 8. What GGG said about balancing at ExileCon 2026 (evidence, not rules)

- **Balance before difficulty:** "we want to make sure that the balance is right before we go too high with the difficulty, because … people just get funnelled into just a few builds". **Never both at once:** scaling difficulty up "while removing" power gives "now every character sucks and nothing's viable". Both quotes were heard by machine transcription (the Q&A has no captions) and not checked by ear.
- **Power moves to supports in 1.0:** the patch notes "a whole bunch of nerfs … then the buff section is the supports", so a nerf elsewhere is paired with a buff in the layer that needed it.
- **A mid-league bug players invested in waits for the next league;** caught on day one, it is fixed at once.
- **Feel first, then numbers:** Rogers balances "by vibes", then Roberts "makes it correct". An outside player reviewed every recommended support and found skills nobody had checked, for example minions at level 1 at any depth.
- **The directors play every boss before it ships;** endgame bosses balanced after going live is "kind of terrible".
- **Being generous without changing balance** is a tool of its own (grace periods).
- **A demo's numbers aren't a balance reading:** the Act 5 demo's damage was "too low" on purpose for the show floor. **A pre-made character with a full skill bar confuses the player** (machine-heard, not checked by ear). For this game, as an inference: a test build made for a playtest says what each of its skills is for (`templates/balance-test-plan.md`).
- In this skill, G15 and G20 cover the loop, and the two difficulty rules are XC9 (`principles.md`): the manifesto's goal says which one a pass moves.
