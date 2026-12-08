---
title: Prose specification
description: What may be written where, for the board and the game repo. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-07 |
| Enforced by | `checks/prose_gate.py`, run by the tests |

The words "must", "must not", "should" and "may" are normative in this page.

## 0. Purpose

On the old board, CLAUDE.md, skills and numbered decision lines all told agents what to do, and they contradicted
each other. This page gives every kind of statement one home.

## 1. One home per kind of statement

| § | Kind of statement | Its one home | Must not appear in |
|---|---|---|---|
| 1.1 | Who an agent is: its craft and role | That role's identity in the roster | Skills, AGENTS.md, task records |
| 1.2 | How a craft is done well: technique, standards, references | That craft's skill | Identities, AGENTS.md, decisions |
| 1.3 | What a piece of work is: what is wanted, where, done-when, George's answers | The task record | Skills, identities, AGENTS.md |
| 1.4 | How work moves: start, close, file, split, ask, review, land | Code: commands, hooks, checks | Any prose |
| 1.5 | What is true about the game: numbers, formulas, formats | The game's own pages | Skills (a skill links to the page) |
| 1.6 | George's rules in force for the game | Rule records in the store | Skills, identities, files |
| 1.7 | Why and when something was decided | Decision records in the store | Read by nothing as an instruction |
| 1.8 | How to build, test and find things in a repo | That repo's AGENTS.md | — |

## 2. Rules

- 2.2 A skill or a role's identity must not tell an agent what to do with a task: no filing, closing, splitting,
  routing, asking or reviewing instructions, no board commands, no task ids. The only text that names a board
  command to an agent inside a session is in `board/messages.py`, and every command it names must exist.
- 2.3 A skill or a role's identity must not cite a decision by its id. A decision that changes behaviour changes
  code or a rule record.
- 2.4 A rule that must hold must be enforced by code: every numbered rule in a spec must be named by a test.
- 2.5 AGENTS.md must stay under 80 lines.
- 2.7 The store must hold the ten kinds of record of the design document, section 4.1, and no other.

## 3. The gate

`checks/prose_gate.py` must fail when:

- 3.1 a skill or a role's identity contains a board command, task-handling wording or a task id (§2.2);
- 3.3 a skill or a role's identity cites a decision id (§2.3);
- 3.4 AGENTS.md is 80 lines or longer (§2.5);
- 3.5 a numbered rule in any spec is not named by a test (§2.4);
- 3.6 a page under `docs/` is not listed in `docs/index.md`.

## 4. Stated, not yet enforced

These are meant, and nothing checks them yet. The gate lists them each time it runs, so they are not forgotten.

- 4.1 A statement must appear once. Other places link to it and must not restate it.
- 4.2 A skill must not restate a number that a game page owns.
- 4.3 Anything several sessions may write, or that changes without a code change, must be a record in the store,
  not a file.
