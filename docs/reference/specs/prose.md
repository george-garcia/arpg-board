---
title: Prose specification
description: What may be written where, for the board and the game repo. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-08 |
| Enforced by | `checks/prose_gate.py`, run by the tests |

The words "must", "must not", "should" and "may" are normative in this page.

## 0. Purpose

On the old board, CLAUDE.md, skills and numbered decision lines all told agents what to do, and they contradicted
each other. This page gives every kind of statement one home.

## 1. One home per kind of statement

| § | Kind of statement | Its one home | Must not appear in |
|---|---|---|---|
| 1.1 | Who an agent is: its craft and role | That role's identity in the roster, `roster.toml` | Skills, AGENTS.md, task records |
| 1.2 | How a craft is done well: technique, standards, references | That craft's skill, under `skills/` | Identities, AGENTS.md, decisions |
| 1.3 | What a piece of work is: what is wanted, where, done-when, George's answers | The task record | Skills, identities, AGENTS.md |
| 1.4 | How work moves: start, close, file, split, ask, review, land | Code: commands, hooks, checks | Any prose |
| 1.5 | What is true about the game: numbers, formulas, formats | The game's own pages | Skills (a skill links to the page) |
| 1.6 | George's rules in force for the game | Rule records in the store | Skills, identities, files |
| 1.7 | Why and when something was decided | Decision records in the store | Read by nothing as an instruction |
| 1.8 | How to build, test and find things in a repo | That repo's `AGENTS.md` | — |
| 1.9 | What the board itself says to a session: its notices, the frame of a first message, the form of a question, the head of a page it writes | Named text in `board/messages.py`, `board/questions.py`, `board/export.py`, `board/balance.py`, `board/importer.py` | Skills, identities, AGENTS.md |
| 1.10 | How a reviewer reads and grades a pull request: what it is given, what is a finding, the scale it grades by | The review prompt: named text in `board/reviews.py`, read by the reviewer and by no task's session | Skills, identities, task records |

## 2. Rules

- 2.2 A skill, a role's identity or the review prompt must not tell an agent what to do with a task: no filing,
  closing, splitting, routing, asking or reviewing instructions, no board commands, no task ids. The only text that names a board
  command to an agent inside a session is in `board/messages.py`, and every command it names must exist.
- 2.3 A skill, a role's identity or the review prompt must not cite a decision by its id. A decision that changes behaviour changes
  code or a rule record.
- 2.4 A rule that must hold must be enforced by code: every numbered rule in a spec must be named by a test.
- 2.5 AGENTS.md must stay under 80 lines.
- 2.7 The store must hold the twelve kinds of record of the design document, section 4.1, and no other.
- 2.8 Every line of agent-facing prose carries an id and is held by a test, a check or George's judgement. The
  lines are a spec's numbered rules (`prose 2.8`), AGENTS.md's lines, each carrying its number as a spec's rule
  does (`AGENTS.md 2.1`), each role's identity (`roster.toml qa`), each file of a skill (`skill qa/SKILL.md`), and
  each piece of named text of the places section 1 names under `board/` (`messages.py FOOTER`): a string named at
  a module's top level, or a table named there (a dict, list, tuple or set) any of whose strings is words, which is
  one line under its name (`questions.py SECTIONS`). A test names the
  lines it holds in its own docstring, as `spec: prose 2.8` or `line: messages.py FOOTER`, and nowhere else: a
  test is what unittest runs, a method named `test...` of a `TestCase` class in a file under `tests/`.
  `checks/lines.toml` holds the others, each by at least one check of section 3 the gate implements
  (`check prose 3.1`) or as `judged`; a rule outside section 3, or one the gate does not implement, is no check.
  A spec's rule is held by a test only.
- 2.9 A spec states only rules something enforces. A rule meant but not yet enforced is work still to do, and its
  home is its task record (§1.3), not a section of the spec.
- 2.10 Every place the board hands text to an agent is named by a row of section 1. Every module of `board/` that
  holds words is a place section 1 names, a builder the gate lists, or one the gate lists as speaking only as a
  command's output (what it prints, refuses with or shows on the page). A builder puts together a session's
  prompt, its first message, its hooks' words, its settings or the review prompt; it takes its words from named
  text in the places section 1 names and writes none inline, not even two. Words are words however they are
  written: a string, an f-string or strings joined with `+`, inside a function or out of one.
- 2.11 Every path AGENTS.md's table names must exist.

## 3. The gate

`checks/prose_gate.py` must fail when:

- 3.1 a skill, a role's identity or the review prompt contains a board command, task-handling wording or a task id
  (§2.2);
- 3.3 a skill, a role's identity or the review prompt cites a decision id (§2.3);
- 3.4 AGENTS.md is 80 lines or longer (§2.5);
- 3.5 a numbered rule in any spec is not named by a test (§2.4);
- 3.6 a page under `docs/` is not listed in `docs/index.md`;
- 3.7 a line of §2.8 is held by nothing or carries no id, or a test or `checks/lines.toml` names a line that does not
  exist, holds one by a rule that is no check of section 3 the gate implements, or holds one by nothing; or a test file names a line anywhere but in a
  test's docstring, names one in a malformed mark, or does not parse (§2.8);
- 3.8 a spec has a section titled "not yet enforced" (§2.9);
- 3.9 a place that hands text to an agent is named by no row of section 1, a module of `board/` that holds words
  is of none of the three kinds of §2.10, or a builder writes words inline (§2.10);
- 3.10 a path AGENTS.md's table names does not exist (§2.11).

`checks/prose_gate.py --lines` lists every line of §2.8 and what holds it.
