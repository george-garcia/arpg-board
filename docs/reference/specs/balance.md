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
- 1.3 No two entries are written as one file (3.1): an entry, added or brought in, whose `<code>-<slug>.md` another
  entry's is already, as `BL-<task>` with the slug `2-x` and `BL-<task>-2` with the slug `x`, is refused.

## 2. Who adds and rewrites one

- 2.1 A session adds entries to its own task only. It rewrites only the entries of the branch it works on, its own
  task's and, for a review's fix, those of the task it fixes and of that task's other fixes, and only until they are
  published (3.4). George adds and rewrites any. The reviewer of a task is given each entry of the task and of its
  fixes as it reads now, with its record's id (`reviews.md`, 2.15).
- 2.2 Bringing a folder of entry files into the store is George's. Each comes in as it is written, code, title, date
  and body, so the next batch writes the same file. A file the store already holds by its code and slug is passed
  over when it reads as the board last wrote or brought it in, or as its entry does now, so a folder can be brought in
  again for what reached it since; one changed since on main alone is a correction, and its entry takes it (3.7). One
  whose code the store holds under another slug is refused, and so is a folder with nothing new.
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
  merges and its head holds the commit the fix pushed, the fix being neither under way nor closed as not done or as
  not known to be done; a batch of that task carries them on the same terms, asked of the head it merges.
- 3.5 A batch never deletes an entry file the store holds no entry for. While the game's main holds one, no batch is
  built for the game, and the landing pass says which and how George brings them in (2.2); a pull request that adds
  one is left out of its batch and sent back to its owner to make it an entry.
- 3.6 Once the board writes `Docs/BalanceLog/` (3.3), a pull request that changes or deletes a file there since its
  merge base with main is left out of its batch and sent back to its owner, so a batch never writes over a hand
  edit; the change is made to the entry on the board instead.
- 3.7 Once the board writes `Docs/BalanceLog/`, a batch never writes over a file of it that the game's main holds
  otherwise than the board last wrote or brought it in, and otherwise than its entry reads now: a correction merged
  by hand, or a file deleted. While main holds one, no batch is built for the game, and the landing pass names it and
  says how George settles it. Importing the folder again (2.2) takes main's file into its entry; where the entry was
  rewritten on the board too, or main deleted the file, the import is refused until George says which stands, main's
  file (`--take`) or the board's entry (`--overwrite`), which the next batch writes.
