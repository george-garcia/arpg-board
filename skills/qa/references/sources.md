# Sources

The outside sources this craft draws on, with what it takes from each and how well each was read. A source read
only as a summary or an abstract, or not opened at all, is a lead: open it before relying on a number from it.

Never attribute a rule to GGG or Blizzard unless a source below says it.

## Studios

| Source | Date | How it was read | What the craft takes from it |
|---|---|---|---|
| GGG, "We're Hiring!" (QA section), pathofexile.com/forum/view-thread/3910113 | 2 Feb 2026 | Summary of the full page | QA's four duties: test content, log and follow up issues, check candidate builds against checklists, script automated tests |
| GGG, "GGG is Hiring Quality Assurance Testers", pathofexile.com forum thread 2993112 | 15 Nov 2020 | Summary of the full page | The same duties in 2020; deep game knowledge as the entry bar |
| GGG, "0.2.0g Incident Report" (devtrackers mirror) | About Apr 2025 | Summary of the full page | A changed support-gem id deleted socketed gems; the Item Destruction Test was skipped for lettered patches. No small-patch exemption; the five-part incident note |
| PCGamesN, quoting Chris Wilson on the Ultimatum launch | About Apr 2021 | Summary | A migration step that didn't run despite passing tests: release checks cover the steps around the code |
| Kotaku via Yahoo, the NLRB ruling on Blizzard Albany QA | About Oct 2022 | Summary | Blizzard QA as a walled-off department: the case to avoid |
| Blizzard job ads: Senior Test Analyst and Senior SDET, Diablo IV | Undated, closed | Summary | Grey-box scenarios with developer tools; no balance duties in QA ads |
| Blizzard, "The 2.0 PTR: What You Need to Know" | Aug/Sep 2024 | Summary | Natural progression first, then the Boost NPC; "subject to change" |
| GGG interviews: Rian (2016), James (2020), Laz (2012) | Various | Through the project's own research note, not the interviews themselves | The designer, QA and programmer loop; designers triage; interactions and fine print cause most balance problems; abuse as a designer's first question |
| Press coverage of GGG's telemetry on Volatile Plant | Not recorded | Through the same research note | One monster caused nearly half of PoE2's endgame deaths: telemetry finds what feel misses |
| GGG's Fall of Oriath beta scope announcement | Not recorded | Through the project's research note | The one-page brief: what is in, what is out, known issues |
| Schaefer's Diablo II postmortem (2000) | 2000 | Through the project's research note | Testers split by system; one database mixed bugs, balance and suggestions; XP changes forced full retests |

## Automated testing

| Source | Date | How it was read | What the craft takes from it |
|---|---|---|---|
| Rare's GDC 2019 talk, "Automated Testing of Gameplay Features in Sea of Thieves" | Talk 2019; summary posted 2021 | A third-party summary (Glasp) only; the talk was not watched | Unit, integration and actor test layers; prototypes exempt until a feature goes in |
| Riot Games, "Automated Testing for League of Legends" (technology.riotgames.com/node/33) | About 2016 | Full text | Conditional waits, not sleeps; a week in staging before a test gates; automation caught about 50% of critical bugs; the misses were coverage gaps |
| Wube, Friday Facts #62 (Factorio) | Nov 2014 | Full text | Test the trickiest parts first; replays and determinism |
| Gillberg et al. (EA/DICE, SEED), reinforcement-learning agents for game testing, arXiv 2307.11105 | Jul 2023 | Full text, through a summary | Scripted bots first; learning agents only where scripts fail |
| CsCheck README | Oct 2026 | Full text | Property tests with a printed seed (the game repo's `Tools/ci/PropertyTests`) |
| NIST combinatorial testing (Kuhn et al., 2004); Microsoft PICT; Stryker.NET | Various | **Not opened** | Pairwise coverage; mutation testing. Verify before quoting any number |

## Testing craft and AI testers

| Source | Date | How it was read | What the craft takes from it |
|---|---|---|---|
| Wang et al., TITAN, LLM agents for game testing, arXiv 2509.22170 | Sep 2025 | Abstract only | Agentic play from an abstracted game state with LLM oracles |
| VideoGameQA-Bench (Taesiri et al., NeurIPS 2025), through Sony's summary page | 2025 | Summary page | Vision models miss fine detail, subtle regressions and long clips; drafting clear bug reports works |
| Sportskeeda, the Cast on Freeze nerf, PoE2 0.1.0d | Dec 2024 | Summary | A per-event trigger resource broken by cheap events; fixed by scaling with monster power |
| Mozilla, Firefox defect severity guide | 2026 | Partly (S1 to S3) | Severity as scope, separate from priority. S4 was not read: this craft's S4 "cosmetic" is its own |
| Wikipedia, "Session-based testing" (J. and J. Bach, 2000) | Not recorded | Full text, through a summary | Mission, charter, time box, session report, the PROOF debrief |
| Haider et al., test-retest reliability of the miniPXI, arXiv 2407.19516 | 2024 | Partly | Single questionnaire items are noisy; challenge is among the least stable |
| BleepingComputer, curl ends its bug bounty over AI-generated reports | 22 Jan 2026 | Full text | No reproduction, no bug |
| Alshahwan, Harman et al. (Meta), TestGen-LLM, arXiv 2402.09171 | Feb 2024 | Abstract only | Keep a generated test only if it builds, passes reliably and adds value |
| Icy Veins, the Diablo IV Season 6 elixir bug | 21 Nov 2024 | Full text | Life fed damage until a hit showed about −9.2 quintillion, the 64-bit signed minimum |
| Hendrickson's test heuristics cheat sheet; Bach's test-strategy model; Bolton's HICCUPPS; RITE (Medlock et al., 2002); think-aloud (Nielsen); Zheng et al. on LLM-judge bias (2023) | 2000–2024 | **Not opened**; written from prior knowledge | Charter heuristics, RITE, judge bias. Leads, not evidence |

## PoE2 itself

| Source | How it was read | What the craft takes from it |
|---|---|---|
| Path of Building for PoE2, tag v0.23.1 (github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2; a local clone at `~/pob-poe2`, commit `7d6f530`). The loop-guard lines were read at a later commit, `bb52d6b`: `Data/Skills/act_int.lua` (Cast on Elemental Ailment), the supports' `excludeSkillTypes`, `Modules/CalcTriggers.lua`, `Modules/Data.lua` (`ServerTickTime`, `LeechRateBase`), `Modules/CalcOffence.lua` (the leech instance cap), `Data/Global.lua` (`InbuiltTrigger`) | In full for those lines (Jul 2026). Re-check line numbers at the tag | PoE2's loop guards; the baseline for every PoE2 formula |
| The Path of Building golden file, `Assets/Tests/Core.Tests/Golden/pob_golden_v0.23.1.json` in the game repo | Generated by Path of Building itself (`Tools/pob-oracle/`) | Expected values for formulas and constants |
| The installed PoE2 client, read with `Tools/poe2/poe2_client.py` and `Tools/poe2/poe2_dat.py`; committed readings in `Docs/Reference/PoE2/` | Each reading names its file and the client's build | PoE2 data that Path of Building doesn't hold |

## Tools

| Source | How it was read | What the craft takes from it |
|---|---|---|
| Unity Code Coverage 1.3.0's documentation, shipped in the package (`Documentation~/CoverageBatchmode.md`, `HowToInterpretResults.md`) | Full text | The batch options, the merged EditMode and PlayMode report, line-only coverage, risk hotspots |
| diff-cover 11.0.1 (PyPI, Apache-2.0): its `--help` and a run on the game repo | In full | The change's own lines that no test reaches |
| Unity's NUnit fork (`com.unity.ext.nunit`): the attributes in its `nunit.framework.dll` | Inspected in the package | `[Pairwise]`, `[Combinatorial]`, `[Sequential]`, `[TestCaseSource]` for matrices |
