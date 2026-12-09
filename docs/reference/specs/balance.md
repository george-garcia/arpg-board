---
title: Balance log specification
description: What a balance log entry is, who adds and rewrites one, and how the log reaches the game. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-09 |
| Implementation | `board/balance.py`, `board/export.py`, `board/batch.py`, `board/cli.py` |
| Design | `engdocs/design/adr/0026-balance-log-entries-are-records.md` |

The words "must", "must not" and "may" are normative in this page.

## 1. What an entry is

- 1.1 A balance log entry is one record: its code, a one-line title, its date, a slug of lower-case words joined by
  hyphens, its body, and the task that made it, or none for George's own. An entry without a title, a body or a
  well-formed slug is refused.
- 1.2 An entry's code is `BL-` and its task's id without its `t-`. A task's second entry is `BL-<task>-2`, its third
  `-3`, and so on. An entry of no task is named the same way by its own id.

## 2. Who adds and rewrites one

- 2.1 A session adds entries to its own task only. It rewrites only its own task's entries, and only while its task
  is not closed. George adds and rewrites any.
- 2.2 Bringing a folder of entry files into the store is George's. Each comes in as it is written, code, title, date
  and body, so the next batch writes the same file; an entry already in the store is refused.

## 3. In the game

- 3.1 A batch for the game repo writes `Docs/BalanceLog/` in its one generated commit (`reviews.md`, 3.9): a file
  `<code>-<slug>.md` for each entry, headed `# <code>: <title> (<date>)`, and an index, `README.md`, newest first.
  The folder holds George's entries, those of closed tasks and those of the batch's own tasks. An entry of a task
  not yet landed is not written.
- 3.2 When the entries change and no pull request waits, a batch carries the log alone.
- 3.3 While the store holds no entry, a batch leaves `Docs/BalanceLog/` as it is.
