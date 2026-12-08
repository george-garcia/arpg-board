---
title: Prose specification
description: What may be written where, for the board and the game repo. Normative.
---

| | |
|---|---|
| Status | Draft, Phase 0 |
| Last verified | 2026-12-07 |
| Enforced by | `checks/prose_gate` (to be written first in Phase 1) |

The words "must", "must not", "should" and "may" are normative in this page.

## 0. Purpose

On the old board, CLAUDE.md, skills and numbered decision lines all told agents what to do, and they contradicted
each other. This page gives every kind of statement one home.

## 1. One home per kind of statement

| § | Kind of statement | Its one home | Must not appear in |
|---|---|---|---|
| 1.1 | Who an agent is: its craft and role | That agent's prompt | Skills, AGENTS.md, task records |
| 1.2 | How a craft is done well: technique, standards, references | That craft's skill | Prompts, AGENTS.md, decisions |
| 1.3 | What a piece of work is: what is wanted, where, done-when, George's answers | The task record | Skills, prompts, AGENTS.md |
| 1.4 | How work moves: start, close, file, split, ask, review, land | Code: commands, hooks, checks | Any prose |
| 1.5 | What is true about the game: numbers, formulas, formats | The game's own pages | Skills (a skill links to the page) |
| 1.6 | George's rules in force for the game | Rule records in the store | Skills, prompts, files |
| 1.7 | Why and when something was decided | Decision records in the store | Read by nothing as an instruction |
| 1.8 | How to build, test and find things in a repo | That repo's AGENTS.md | — |

## 2. Rules

- 2.1 A statement must appear once. Other places link to it and must not restate it.
- 2.2 A skill or prompt must not tell an agent what to do with a task: no filing, closing, splitting, routing,
  asking or reviewing instructions, and no board commands. The only text that may name a board command to an
  agent is a message the board's own code emits (the first message's footer, a hook's notice, a command's
  refusal). Each such message must live in one module and must have a test.
- 2.3 A decision record must not be cited as a rule by a prompt, skill or task. A decision that changes behaviour
  changes code or a rule record.
- 2.4 A rule that must hold must be enforced by code. A spec rule with no test that names it fails the gate.
- 2.5 AGENTS.md must stay under 80 lines and must hold only what §1.8 allows.
- 2.6 Anything several sessions may write, or that changes without a code change, must be a record in the store,
  not a file. Files are for what changes together with code in one pull request and is checked against it.
- 2.7 A unit of work is called a task. The record kinds are the ten in the design document, section 4.1. A new
  kind needs a decision record.

## 3. The gate

`checks/prose_gate` must fail when:

- 3.1 a skill or prompt contains a board command or task-handling wording (§2.2);
- 3.2 a skill restates a number that a game page owns (§1.5), where the page declares the number;
- 3.3 a prompt, skill or task cites a decision id as a rule (§2.3);
- 3.4 AGENTS.md breaks §2.5;
- 3.5 a rule in any spec has no test that names its section number (§2.4);
- 3.6 a file under `docs/` is not registered in its section's index.

## 4. Accepted but inert

Nothing yet.
