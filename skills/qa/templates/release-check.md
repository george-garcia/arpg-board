# Release check: <spec id> <feature>, <pull request or branch>

- **Build checked:** <commit SHA>, working tree clean: yes / no
- **What changed:** content / ids / saved data / formulas or randomness / shared curves (XP, density, monster scaling, drops) / code only
- **Date:** <date>

The checks run by what changed, never by the change's size (`references/release-checks.md`).

| # | Check | Applies? | Result, with counts or evidence |
|---|---|---|---|
| 1 | Every suite, counted from its result file (Core .NET, properties .NET, Unity EditMode, Unity PlayMode) | always | <passed / total each> |
| 2 | `Slow` tests run locally (or the on-demand CI run) | always | |
| 3 | CI green; no job skipped or failed before its tests | always | <run id, each job> |
| 4 | Id stability: no id removed, renamed or reused without `FormerIds` | content | |
| 5 | Saves: version bumped if saved data changed; current version round-trips; older or unknown versions load or are refused cleanly (all versions load from the first public build) | saved data | |
| 6 | Content validation (Validate; `ContentValidationTests`) | content | |
| 7 | Loot sweep (the pull-request test; the full sweep for item changes) | items, affixes, drops | |
| 8 | Report snapshot regenerated and its diff explained | combat, monsters, XP, content numbers | <cells changed, cells within noise> |
| 9 | Pacing gate | XP, density, monsters | |
| 10 | Golden files and pinned hashes (`PathOfBuildingGoldenTests`, `DeterminismTests`) | formulas, randomness | |
| 11 | Steps around the code: migrations, scene rebuilds, docs, `Docs/CombatMaths.md` | always | |
| 12 | No blocking finding open (each fixed and its fix verified) | always | <the review, its round> |

## Result

**Ready / not ready**, because: <reasons>.
