# Specs, acceptance numbers and the balance simulation

How a system spec is written so it can be built and tested, what makes its acceptance numbers testable, when a skill's long sweep run is worth reading, how the balance simulation works, and the checks a spec and its numbers pass before review.

## 1. What a spec is

One page per system, from `templates/system-spec.md`, in `Docs/Specs/<domain>/` (`combat`, `itemization`, `skills`, `encounters`). It holds:
- purpose and the player-facing promise;
- the PoE2 baseline formula and where it was read (Path of Building's file, or the client's table and build);
- the game's deviations, each with a reason, or stated as an open question while undecided;
- the `GameRules` fields it reads or adds (with new defaults and a content migration note);
- interactions (buckets, ailments, other systems);
- edge cases, including level clamps;
- **acceptance criteria as numbers** (inputs → exact outputs, checkable in Path of Building);
- the reports that must pass.

A monster's numbers use `templates/monster-numbers.md`; its behaviour, pack role and attacks `templates/monster-spec.md`; a pack `templates/pack-spec.md`, a monster mod `templates/monster-modifier.md`, a boss `templates/boss-spec.md`, an act's roster `templates/act-monster-table.md` (`references/encounters/`). Items and skills have their own templates (`references/itemization/checks.md`, `references/skills-and-gems/checks.md`).

## 2. Acceptance criteria are numbers

Write every criterion so a unit test can assert it: "armour 100 against a physical hit of 10 takes 5 (A/(A + 10 × hit) = 50%)", not "armour feels right". Each criterion names its source (a Path of Building formula, or the game's deliberate rule). Mirror the style of `DamageAndDefenceTests` and `AilmentTests`. Where Path of Building rounds (hit chance to whole percents, buildup to 0.1), state the tolerance.

Three habits apply to every spec, tuning note and answer:
- **Read the game before describing it.** Every sentence about what the game does today ("on revival, mana is…", "the boss keeps…") names the code file or data asset it came from. Pages describe intent; the code is the fact. If you didn't read it, say "not checked". "The game has no X" is written only after reading its definition (for monsters, `EnemyDefinition.cs` and `BossDefinition.cs`).
- **Acceptance tests as one pass/fail table:** test, measure (report row and seed, or a test name), pass if, and what happens on a fail (revert, retune, raise as a question). One table, not numbers spread through the text.
- **Show the working for every predicted number:** the arithmetic in a line, or the harness run with its seed and output path. A prediction with neither is a guess, and says so.

Two more:
- **Numbers players feel are questions, not defaults.** Every new range, rate, threshold, grace window or duration a player will feel is written as an open question with a recommendation and its evidence, never as a settled value in the text. The same goes for any deviation from the PoE2 baseline, a choice between pieces of evidence that conflict (for example PoE2's 0.2.0b life cut), a death penalty, a difficulty setting or the difficulty contract, a new status effect, the fantasy of a skill, item philosophy, and any change that reverses a promise to players.
- **Changing a rule:** name every existing test and spec row that encodes the old one, and say how each moves. (Example: a loot-rules test that kills the first area's boss for its guarantee encodes "areas end in a boss".)

## 3. When the spec is built

- A number the build shows to be wrong is changed in the spec, with its reason, not only in the code.
- Build with a content migration for `GameRules` changes and tests written from the acceptance criteria (`Docs/Engineering.md` §2, §8, §9).
- A placeholder effect the spec needs (a tree's readability stand-ins, a skill's telegraph) shows the gameplay and nothing more: the hit's true shape and size (`skills-and-gems/readability.md` R1), its timing, and what a tree node changes. Draw it from the game's existing effects where one can show it; where none can, write the plainest one that does (`Docs/Engineering.md` §10 applies to placeholders too: a new particle system is a VFX Graph). The spec's readability section says it is a placeholder, so it can be found and replaced by a finished effect.
- The maths page (`Docs/CombatMaths.md`, `Docs/ItemMaths.md` or `Docs/SkillMaths.md`) is updated in the same commit as the `GameRules` change.

## 4. What a review of the build needs

A reviewer checking the build against the spec needs only three things, so make each complete:
- the spec (its acceptance criteria are the checklist);
- the change itself;
- `templates/balance-test-plan.md`: reports, seeds, pass bands, the checks to make in play, regressions.

Reports come before the review. Fun is judged in play, after it.

## 4a. A skill's full sweep run

A full run of the skill sweep's arena and its tree run takes about a day (its last two runs took 22.9 h and 21.0 h), so it is worth running only for a skill that is complete with its tree. The sweep's spec is `Docs/Specs/skills/SPEC-029-skill-sweep.md` (§3b).

- **While the skill is designed and built,** read it with the quick tools: its hand model (`Docs/Balance/<spec>/*.py`), the bench half (`SkillSweep.md`, regenerated with the change, under 5 minutes), and a scratch run of one skill in one cell (a play test on a small `SkillSweepArenaPlan` or `SkillSweepTreePlan`, its script kept beside its output under `Docs/Balance/`, with the commit, seed and plan) for a behaviour the bench can't see. Never start the full arena run for a skill still being built, a sweep change, a code fix or a monster rule: their play tests on a small plan check them, and their readings move at the next skill's full run.
- **The spec's acceptance table names the tool** each row reads until the run (the budget line on the hand model and the bench half), and "read at the skill's full run" for what only the arena reads (hand prices, dominant and dead on the arena's measures, a behaviour's packs). Such a row is not "not assessed"; a quick tool's number is marked as one.
- **Once it is complete** (spec, gem and tree assets, tests and hand model all in the main branch, its open questions written down), its one full run reads the gem rows and the tree together. The balance test plan (`templates/balance-test-plan.md`) cites that run's commit, seed and content hash, and a review reads that run rather than running the arena again. Skills finished together share one run.
- **What the run plays.** It plays the main branch, so everything the run reads is merged first. It plays only the parts whose key changed (`SweepKeys`; a gameplay-code change plays them all). A full replay of every part is asked for only when every part must be played again whatever its key. The run is a CI job (`Tools/ci/arena.py`).
- **Reading its result.** On success, take `SkillSweep_Arena.md` and `SkillSweep_Trees.md` from the run and read them: the skill's gem rows and tree, each report's `Run time:` line against the run-time lines in the sweep's spec, and the commit, seed and content hash the balance test plan cites. On a failure, a cancel or the job's 24-hour limit, read the log, fix what the skill caused, and start it again without the full replay, so it plays only the parts the run didn't finish.
- **A balance problem the quick tools miss shows at that run:** read its diff against the hand model and the bench before tuning, as `skills-and-gems/skill-trees.md` §5 says, and tune as a separate change.

## 5. The balance simulation

- **Inputs:** a par character at a level (`combat-progression/balance-reports.md` §3; no par character is named yet, which is an open design question), an area id and level, a seed, the monster mix and pack rarity from the area's data. Today's areas and monsters are early test content: readings on them are no evidence for a band or a baseline.
- **Model** (`FightSimulator`, `BalanceReport`; `combat-progression/balance-reports.md` §1): rolled fights. The player's skill goes through the hit pipeline (`combat-progression/hit-pipeline.md`), with hit chance, crit, ailment chance and buildup; monsters' blows go through the defence pipeline with their AI's timing, block included. 10,000 fights per row by default, fixed seeds, one random stream per purpose.
- **Outputs per area × rarity (× par loadout):** time to kill and time to die, mean with a 95% interval, p5, p50 and p95; hits to die p5 and mean; one-shot chance with its Wilson interval; heaviest hit p95 as % of life; damage-over-time share; miss share. Survivability bands use p5 time to die and the one-shot chance, not the mean. Still to add: deaths per 100 packs and XP per minute (they need packs and travel time).
- **Oracle:** where Path of Building can compute the same quantity (a headless fixture runner on Path of Building v0.23.1, `Tools/pob-oracle/`), the simulation's single-hit numbers must agree within Path of Building's rounding.
- **Determinism:** same seed, same table.
- **Pass bands:** from `combat-progression/balance-reports.md` §4; provisional bands report only.

## 6. Checks before review (every spec and every tuning change)

1. **Baseline diff:** each changed constant against `combat-progression/poe2-baseline.md`; each difference has a reason.
2. **Unit tests** green (`AilmentTests`, `DamageAndDefenceTests`, `StatAndCombatTests`).
3. **The pacing gate** passes: the walk leaves each main-path area at most 2 levels behind and at most 2 ahead. Notes on reading it:
   - Its route is the early test areas with the early test monsters, so it is a regression check; its numbers are no evidence for a band until a production route is chosen.
   - Its monsters on each main route are PoE2's (`Docs/CombatMaths.md` §4, the Monsters per area row), so it passes at the central estimate only; at the calibration's low end it fails.
   - The walk has no boss. One cell of 300 falls 0.02 of a level short (the White Ash Flats, seed 18) and is held by name in the gate test. A held cell must stay short and within 0.05, so it never hides a new miss.
   - If it fails, change only the game's own content numbers, never a PoE2 number. Pack rarity chances are a content number. Pack size is PoE2's (`Docs/CombatMaths.md` §4), so it does not move to pass the gate. Monsters per area are density, which is level design's: a change there is asked for with the pacing diff attached. Log each change. If nothing works, it is an open design question.
4. **Survivability and time-to-kill tables** printed; spikes flagged and explained. Information only until real builds exist: report, don't fail the change on them.
5. **More-ledger** updated if a "more" was added (`combat-progression/balance-maths.md` M1).
6. **Exclusions:** nothing in the spec uses an excluded system; aggravate is not assumed (`principles.md` §1).
7. **Level ranges** declared and clamped.
8. **Pages agree:** `Docs/CombatMaths.md` and `combat-progression/poe2-baseline.md` agree, and the maths page is updated in the same commit as the `GameRules` change.
9. **Snapshots and golden files:** the Balance Reports regenerated on the change (`Docs/Balance/BalanceReports.md`) and the diff read, with real changes told apart from sampling noise and quoted with the change. The generated report pages (`DpsBench.md`, `SkillSweep.md`, `BalanceReports.md`, `LootReport.md`) are regenerated by the build, so the working copy is restored rather than committed. The Path of Building golden tests (`PathOfBuildingGoldenTests`) green. For a skill, the bench half (`SkillSweep.md`) is read the same way; the arena and tree reports only at the skill's full run (§4a).
10. **Today's monsters:** a new or changed monster rule says how today's monsters take it, moved with the rule or in a named content migration, with what it changes on each asset. "They're test content" is never a reason to leave them out.

Each domain adds its own checks: `combat-progression/checks.md`, `itemization/checks.md`, `skills-and-gems/checks.md`, `encounters/checks.md`.
