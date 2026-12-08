# Release checks

The checks on a change before it lands on main, **whatever its size**. Fill `templates/release-check.md`.

## Why every change, with no small-patch exemption

**GGG's 0.2.0g.** The patch accidentally changed a database Type ID for one support gem. Gems socketed with that
support were deleted at login and the realm was down about 5 hours. The **Item Destruction Test**, which loads every
item to check it is valid, normally ran before significant patches but was **skipped for lettered patches** because
it is slow and they are usually small. GGG's commitments: mark that ID type unchangeable, and stop exempting
lettered patches.

**The Ultimatum launch** (as the press quoted Chris Wilson). Login queues of up to two hours came from a database
migration that didn't run, after internal tests, code review, alpha and load tests had all passed. The miss was a
step around the code, not the code.

In both cases the tests existed; the trigger for running them was wrong. That conclusion is ours, drawn from the two
reports. So pick the checks by **what changed** (content, ids, saved data, shared curves), never by how small the
change looks.

## The checks

| # | Check | How, in the game repo | When |
|---|---|---|---|
| 1 | **Every test suite, counted** | `dotnet test Tools/ci/CoreTests.csproj`; `dotnet test Tools/ci/PropertyTests/PropertyTests.csproj`; Unity EditMode and PlayMode in batch in a checkout no open editor is using (`bash Tools/ci/run_unity_tests.sh --results <dir>`). Read counts from the result files (`Tools/ci/check_results.py`), never from an exit code | Every change |
| 2 | **The `Slow` tests** | CI's ordinary runs skip `[Category("Slow")]` (the balance report snapshot: seconds locally, minutes on CI; `Docs/Engineering.md` §8). Run them locally (the default category of `run_unity_tests.sh` keeps them), or use the on-demand CI run (`batch.yml`'s `workflow_dispatch`, which keeps them) | Every change |
| 3 | **CI green** | The Core check passed, and the run that covers the landing commit passed "All suites (Unity EditMode and PlayMode)" (`.github/workflows/batch.yml`). A run whose `changes` job answered `unity=skip` (`Tools/ci/unity_skip.py`: every file it changes is on the allowlist) skips the suites on purpose: that skip meets this check, quoted with the job's answer. Any other skip, or a job that failed before running tests, is not green. Read the job, not the badge | Every change |
| 4 | **Id stability and former ids** | No content id removed, renamed or reused without its old id in `FormerIds` (`GameDataAsset`; the rule is in `Docs/Content.md`, Ids); `ContentIdTests`, `ContentValidationTests.EveryPieceOfContentHasAUniqueWellFormedId`. Diff the change's `.asset` ids against main | Content changed |
| 5 | **Saves** | The version is bumped if anything saved changed (`CharacterSave.CurrentVersion`); the current version round-trips (`SaveTests`); an older or unknown version loads or is refused cleanly. Whether old saves must load is `Docs/Engineering.md` §3: not until the first public build; from then, every previous version loads from a real file | Saved data changed |
| 6 | **Content validation** | ARPG > Content > Validate; `ContentValidationTests.TheCatalogBakesWithoutBreakingARule`, `EveryCatalogedPieceOfContentIsInTheCatalog` | Content changed |
| 7 | **The loot sweep** | `ContentValidationTests.LootFromTheRealContentIsValidAtEveryItemLevel` (runs on every pull request); for item or affix changes also ARPG > Content > Loot Sweep, which logs each rule-breaking item's seed (`Docs/Content.md`, Editing) | Items, affixes, drops changed |
| 8 | **The report-snapshot diff** | ARPG > Content > Balance Reports regenerated on the branch; `ReportDiff` read. Every real change is explained in the change's own description or balance-log entry, and sampling noise is named as noise. Whether the regenerated page is committed with the change is `Docs/Engineering.md` §8's rule (golden files, balance reports) | Any combat, monster, XP or content number changed |
| 9 | **The pacing gate** | `ContentValidationTests.ActOnesMainPathLevelsAtPathOfExilesPace`. Its band is the test's own (`Docs/Content.md`, Editing) | XP, density, monsters changed. Shared curves trigger the full suite: Diablo II retested everything after XP changes |
| 10 | **The golden files** | `PathOfBuildingGoldenTests` green; `DeterminismTests` (pinned same-seed hashes) green, or an updated hash with its reason in the commit (`Docs/Engineering.md` §8) | Formulas or randomness changed |
| 11 | **Steps around the code** | Content migrations run; scenes rebuilt if the builder or content changed, and committed only then; docs updated in the same commit; `Docs/CombatMaths.md` updated with any `GameRules` change (`Docs/Engineering.md` §9) | Every change |
| 12 | **Open findings** | No blocking finding is open: each is fixed, and its fix verified in four parts by someone other than the fixer (`references/review-method.md` §7) | Every change |

## The result

The release check ends with one word, "ready" or "not ready", and the reasons.

If a regression reaches main or a play build anyway, write an incident note with GGG's five parts: what happened,
the impact, which safeguard failed and why, the recovery, and numbered commitments. Then turn each commitment into a
test or a checklist line. The five parts are GGG's; turning each commitment into a test is our own addition.
