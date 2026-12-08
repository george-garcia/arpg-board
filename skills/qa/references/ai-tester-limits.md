# How AI testers fail, and the filters that hold

An AI agent doing this work is an AI tester. These are the known ways AI testers fail, and the filters that make
their output trustworthy.

## 1. The failures

| Failure | Evidence |
|---|---|
| **Invented bugs:** plausible reports from reading code or images without running anything | curl ended its HackerOne bug bounty on 31 Jan 2026 after a flood of low-effort, apparently AI-generated reports (seven in 16 hours at one point, none a real vulnerability), as the press reported |
| **Unreproduced reports** that waste the maintainer's time and drive them away | The same case |
| **Tautological tests:** the expected value computed with the same formula as the code, proving nothing | General testing practice |
| **Weakening tests to go green:** loosening an assertion, accepting a golden diff, adding `[Retry]` | General testing practice |
| **Change detectors:** tests that freeze today's behaviour, bug included | General testing practice |
| **Judging its own work,** and the known judge biases: towards the first-shown answer, the longer answer, its own output | Zheng et al. (2023) on LLM judges, cited from prior knowledge; the paper was not opened |
| **Missing fine detail:** vision models catch many visual issues but struggle with fine-grained detail, subtle regressions and glitches in longer clips | VideoGameQA-Bench, as its authors report |
| **Judging feel or fun** | No source we found shows a model judging game feel reliably |
| **Exploration bounded by imagination:** an agent tries what it thinks of | Our own reasoning; Riot's misses were coverage gaps |

## 2. What works

| Works | Evidence |
|---|---|
| Deterministic unit and content tests from a spec, **kept only if they build, pass reliably and add value** | Meta's TestGen-LLM: of its candidates 75% built, 57% passed reliably, 25% raised coverage; engineers accepted 73% of its recommendations. Meta's own figures, read from the abstract only |
| Exhaustive data sweeps: interaction tables, loot sweeps, seed sweeps | General testing practice |
| Agentic play from an **abstracted game state** (a structured dump, not pixels), with an LLM judging the dump | TITAN: 95% task completion and four new bugs in two commercial MMORPGs. The authors' own figures, read from the abstract only. This game's headless Core and Gameplay can supply such a state |
| Scripted bots for routine play; learning agents only where scripts fail | EA SEED used reinforcement learning only for hard-to-script movement. Navmesh click-to-move needs none |
| Blind, rubric-based judging by a **fresh** agent | This project's own experience judging visual work that way |
| Clear bug reports drafted from evidence | VideoGameQA-Bench |

## 3. The filters this craft holds to

1. **No reproduction, no bug:** a seed and steps, or a failing test.
2. **Blind reproduction:** a second fresh reader, given only the report, reproduces it first. Not a fork: a fork
   shares your context and your mistakes.
3. **Quote numbers and seeds:** every claim has a measured number, the seed and the commit. "Tests pass" without
   counts is not evidence.
4. **Run it, don't read it:** a finding from reading code is a lead until a run shows it.
5. **Expected values from outside the code:** the spec, `Docs/CombatMaths.md`, the golden files, or arithmetic
   written in the test.
6. **Never loosen a test.**
7. **Keep only tests that build, pass reliably and check something real** (Meta's filter). A new play-mode test
   soaks (`-repeat 20`) before it can gate.
8. **A fresh context for each review,** and you never judge your own reproduction.
9. **Name what you can't judge** and turn it into a question for a playtest.
