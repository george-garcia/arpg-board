---
title: Balance log specification
description: What a balance log entry is, who adds and rewrites one, and how the log reaches the game. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-09 |
| Implementation | `board/balance.py`, `board/export.py`, `board/batch.py`, `board/landing.py`, `board/reviews.py`, `board/cli.py` |
| Design | `engdocs/design/adr/0026-balance-log-entries-are-records.md` |

The words "must", "must not" and "may" are normative in this page.

## 1. What an entry is

- 1.1 A balance log entry is one record: its code, a one-line title, its date, a slug of lower-case words joined by
  hyphens, its body, and the task that made it, or none for George's own. An entry without a title, a body or a
  well-formed slug is refused.
- 1.2 An entry's code is `BL-` and its task's id without its `t-`. A task's second entry is `BL-<task>-2`, its third
  `-3`, and so on. An entry of no task is named the same way by its own id.

## 2. Who adds and rewrites one

- 2.1 A session adds entries to its own task only. It rewrites only the entries of the branch it works on, its own
  task's and, for a review's fix, those of the task it fixes and of that task's other fixes, and only until they are
  published (3.4). George adds and rewrites any. The reviewer of a task is given each entry of the task and of its
  fixes as it reads now, with its record's id (`reviews.md`, 2.15).
- 2.2 Bringing a folder of entry files into the store is George's. Each comes in as it is written, code, title, date
  and body, so the next batch writes the same file; an entry already in the store is refused.
- 2.3 George begins the log empty with `board balance begin` only where the game's main holds no entry file; where it
  holds some, he imports them (2.2).

## 3. In the game

- 3.1 A batch for the game repo writes `Docs/BalanceLog/` in its one generated commit (`reviews.md`, 3.9): a file
  `<code>-<slug>.md` for each entry, headed `# <code>: <title> (<date>)`, and an index, `README.md`, newest first.
  The folder holds the entries published (3.4) and those of the batch's own tasks and their fixes (3.4). An entry of
  a task not yet landed is not written.
- 3.2 When the published entries change, a batch carries the log alone, ahead of any pull request waiting
  (`reviews.md`, 3.17).
- 3.3 Until George has imported the game's own entries (2.2) or begun the log empty (2.3), a batch leaves
  `Docs/BalanceLog/` as it is, whatever entries the store holds.
- 3.4 George's entries are published when they are added. A task's are published when its pull request merges, or
  when it closes with nothing to merge. A review fix's are published when the pull request of the task it fixes
  merges, unless that merge closed the fix as not done, or as not known to be done; a batch of that task carries
  them on the same terms.
