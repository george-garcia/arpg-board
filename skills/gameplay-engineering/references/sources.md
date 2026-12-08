# Sources

The outside sources this skill draws on, one line each, and what the skill uses each for. A talk about another engine is
evidence for an idea, never for a Unity API. Web pages behind the research were read through a summarising fetcher, so
re-open a page before quoting its words as a rule's wording.

## Path of Exile 2 and Path of Building

| Source | Used for |
|---|---|
| The installed Path of Exile 2 client, build 0.5.5.10, read with `Tools/poe2/poe2_client.py` and `Tools/poe2/poe2_dat.py` | the yardstick: how PoE2 builds an object, a stat, a skill, a buff, text, time and the network |
| The committed readings of that client: `Docs/Reference/PoE2/player.md` and `player/01` to `10`, `player-ledger.md` (106 differences between our code and PoE2's shape), `player-split.csv` (43 systems, client or server), `player-actions.csv`, `monsters.md` and `monsters-ledger.md` | every PoE2 fact in `poe2-model.md` and the difference table in `architecture.md` |
| `Docs/Reference/PoE2Sources.md` | the order PoE2's sources are read in, and what may be copied |
| Path of Building for PoE2, tag v0.23.1 (github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2): `src/Modules` (ModTools, ModParser, Calcs, CalcSetup, CalcPerform, CalcActiveSkill, CalcOffence, CalcDefence, CalcTriggers, CalcTools, Common, Data), `src/Classes` (ModStore, ModDB, ModList), `src/Data` (Global, SkillStatMap) | how modifiers are named, scoped and combined; the order of the offence and defence passes; the modifier checklist in `stats-and-modifiers.md` |
| GGG's 2014 removal of snapshotting for persistent effects (developer statement) | the snapshot-or-live rule in `combat-pipeline.md` |
| A PoE2 patch note fixing skills that "were not considered triggered skills (and could therefore generate energy)" | the trigger and loop-guard rule in `combat-pipeline.md` |

## Talks

| Talk | Used for |
|---|---|
| Two Decades of PoE Boss Design, the live tooling demo (Mark Roberts, GGG, ExileCon 2026) | GGG's tooling and data-driven content; integrity checks on content |
| Character Skills in Path of Exile 2 (Rackham, Tate, Rogers, GGG, ExileCon 2023) | how GGG builds a player skill |
| The Trials of Game Engineering (Jonathan Rogers, GGG) | GGG's engineering practice |
| Overwatch Gameplay Architecture and Netcode (Timothy Ford, Blizzard, GDC 2017) | ECS discipline, prediction and rollback, the fixed-step accumulator (another engine) |
| Networking Scripted Weapons and Abilities in Overwatch (Dan Reed, Blizzard, GDC 2017) | abilities as networked script (another engine) |
| Game Architecture with Scriptable Objects (Ryan Hipple, Unite Austin 2017) | ScriptableObjects as content, and their limits |
| Harness Engineering (Ryan Lopopolo, OpenAI, 2026) | guiding agent-written code with checks; agents copy the patterns already in a repository |
| Through the Grinder: Refining Diablo III's Game Systems (Wyatt Cheng, Blizzard, GDC 2013) | ARPG systems iterated |
| From Pong to 15 person project (Mikael Kalms, Unite Berlin 2018) | Unity project structure as a team grows |
| Overthrowing the MonoBehaviour Tyranny (Richard Fine, Unity, Unite 2016) | plain C# beside MonoBehaviours |
| Is There More to Game Architecture than ECS? (Bob Nystrom, 2018) | composition and its alternatives; data locality only where a profile asks |
| Making V Rising (Stunlock Studios with Unity, 2023) | a shipped online Unity ARPG's server and ECS; content tests |
| Tapping the ECS for Cities: Skylines II (Damien Morello, Unite 2024) | DOTS at scale and its costs |
| Building Evolutionary Architectures (Parsons, Ford, Lewis, GOTO 2023) | fitness functions: rules as machine checks |
| Working Effectively with Legacy Code and AI (Michael Feathers, Tech Lead Journal 195) | characterisation tests kept apart from test-first ones; seams |
| All the Little Things (Sandi Metz, RailsConf 2014) | small refactoring steps; "duplication is far cheaper than the wrong abstraction" |

## Books and documentation

| Source | Used for |
|---|---|
| Unity e-book: Level up your code with design patterns and SOLID (PDF of 19 Jul 2024, 148 pp.) | patterns in Unity's words; where it conflicts with `Docs/Engineering.md`, Engineering.md stands |
| Unity e-book: Create modular game architecture with ScriptableObjects (Unity 6 edition, PDF of 22 Aug 2025, 76 pp.) | ScriptableObject architecture |
| Unity e-book: Use a C# style guide (Unity 6 edition, PDF of 20 Jan 2025, 65 pp.) | style; judging skips style beyond the analyzers |
| Unity Manual 6000.6: the Test Framework section, Enter Play Mode settings, domain and scene reload, serialization; package `com.unity.test-framework` 1.8.0's changelog and API | `testing.md`: test levels, set-up and tear-down order, logs, `-randomOrderSeed`, the command line |
| Input System 1.20.0 testing pages; Performance Testing 6.6.0; Code Coverage 1.3.0 (each package's own documentation) | input in tests, the performance tests' measures, coverage |
| Unity Manual 6000.6, Burst, and the editor's own package manifest | Burst's determinism modes; the package versions this editor offers |
| The rule of three (Don Roberts, in Martin Fowler's *Refactoring*); Fowler's bliki pages Strangler Fig (22 Aug 2024), Technical Debt (21 May 2019) and Opportunistic Refactoring (1 Nov 2011) | `refactoring.md` |
| Characterization Testing (Michael Feathers, 8 Aug 2016) | characterisation tests in `testing.md` |
| The Wrong Abstraction (Sandi Metz, 20 Jan 2016) | never grow a helper by flags |
| Augmented Coding: Beyond the Vibes (Kent Beck, 25 Jun 2025) | never mix structural and behavioural changes; unasked features in agent-written code |
| Google's engineering practices: What to look for in a code review; Small CLs | style is never scored; refactoring goes in a separate change from behaviour |
| Best practices for Claude Code (Anthropic) | never fix every finding; give the author something it can run |
| AI Copilot Code Quality: 2025 look back (GitClear, 2025; page text only): copied lines rose from 8.3% to 12.3% | what a structure reading looks for |
| More Code, Less Reuse (Huang et al., MSR 2026; abstract only): agents "frequently disregard code reuse opportunities" | the same |
| What to Cut? Predicting Unnecessary Methods in Agentic Code Generation (Watanabe et al., 2026; abstract only) | unasked code deleted in review |
| Mutation-Guided Unit Test Generation with a Large Language Model (Wang, Xu, Briand, Liu, IEEE TSE; abstract only): 100% coverage beside a 4% mutation score | tests that mirror the code |
| FMOD's and Wwise's licence terms, read 4 Dec 2026 | the register in `libraries.md` |

## Tools

| Tool | Used for |
|---|---|
| Stryker.NET 4.8.1 (Apache-2.0) | mutation testing as a report (`testing.md`) |
| jscpd | copied code, in the measured sheet and the baseline |
| Roslyn (through `csharp_metrics/`) | complexity, type sizes, public types, pragmas |
| CsCheck 4.9.1 | property tests |
| BenchmarkDotNet | ranking changes to a Core hot path outside Unity |
| Microsoft.Unity.Analyzers 1.28.0, Roslynator, .NET's own analyzers | warnings as checks |

## The project's own measurements

Figures marked "measured" in this skill (the baseline, touch points, stress tests, a conditional modifier's cost,
headless and frame-rate fights, mutation testing, the tests' costs) were taken in the game repository on 4 Dec 2026 on a
busy desktop. Their method and probes are in `Docs/Studio/research/engineering/gameplay/` (`L_code_measurements.md`,
`M_tests.md`, `probes/`). Statements about the code are audits at that date: re-read a line before quoting it, and take a
measurement again before quoting it as today's.
