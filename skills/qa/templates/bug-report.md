# <what, where, when; for example "Ignite keeps burning on the player after a town portal">

- **Kind:** bug / exploit / spec gap / test gap / performance / content data / balance evidence / feel evidence
- **Severity (proposed; priority is a separate decision):** S1 crash or lost progress / S2 core function wrong or an unguarded loop or lock / S3 uncommon or limited / S4 cosmetic
- **Spec:** <spec id>
- **Build:** <commit SHA>, branch, working tree clean: yes / no
- **Data:** save version, content catalog schema, GameRules commit

## Start state

- **Seed:** <GameRandom seed; or the test's seed>
- **Where:** <area id and level, or a Core test fixture>
- **Who:** <character level, loadout id (`loadout.*`) or save fixture>

## Steps

1.
2.
3.

## Expected

<What should happen, with its source: the spec line, a `Docs/CombatMaths.md` formula, a golden-file row, or the
previous behaviour.>

## Actual

<What happens, with numbers.>

## Frequency

<N of M attempts; the seeds tried.>

## Evidence

<Failing test name (preferred), log excerpt, report cells, capture path.>

- **Suspected layer:** Core / Data / Gameplay / Presentation
- **Regression?** <last good commit, if bisected>

## Blind reproduction

- **Reproduced by a second fresh reader from this report alone:** yes / no
- **Its run:** <date, seeds, what it saw>

A report without a passing blind reproduction is "unconfirmed" and is never reported as a bug.
