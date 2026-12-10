---
title: Ledgers specification
description: What a PoE2 ledger's entry is, how a new one is named, and how the batch writes the ledgers into the game. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-10 |
| Implementation | `board/ledgers.py`, `board/export.py`, `board/batch.py`, `board/cli.py` |
| Design | `engdocs/design/adr/0026-the-poe2-ledgers-are-records.md` |

The words "must", "must not" and "may" are normative in this page.

## 1. What an entry is

- 1.1 A ledger's row is one record: its ledger, its place in it, its text, and the id it starts with, if any. An
  entry a task adds also names its task and its kind, and either has a name of its own or is about an earlier line.
- 1.2 The ledgers are those the setting `ledgers` names. A ledger's page in the game is
  `Docs/Reference/PoE2/<ledger>-ledger.md`, a view of its records; it is never a record itself.

## 2. Adding to a ledger

- 2.1 The first time a ledger is needed it is imported from its page on the game's main: each table row, list item
  and run of other text one record, in order, each keeping its id. The page written from them is the page as it was,
  under the board's head, to its last newline. A ledger with records is never imported again. A row whose first cell, or a list item
  whose bold, names several ids (`| R-679, R-043 |`) is one record, and has each of them.
- 2.2 A new entry is named by the board: the ledger's letters, its task's id and a count of that task's entries in
  the ledger, as `R-qcnn-1`. No two tasks take one name, and no entry takes the next number. An entry's task is the
  one whose branch the session works on: for a review's fixes, the task reviewed, whose pull request lands it.
- 2.3 An entry about an earlier line names it, and must name a line the ledger has; its row carries that line's id,
  a new entry's name (`R-qcnn-1`) in full. A line on main's page, still written by hand, that landed after the
  import is one the ledger has: the add brings the ledger up to that page first, as at 2.5. An add that names no
  line, or one the ledger has already, reads nothing of main. An entry belongs to a task that is not closed, and
  has a kind and a text.
- 2.4 Two sessions adding to one ledger at once both succeed: each holds the ledger while it takes its place, and
  the second takes the place after the first's. An add reads main's page, when it must, before it holds the ledger,
  so one waiting on the game's checkout keeps no other add waiting.
- 2.5 When a batch is built and a ledger's page on main is still written by hand (it has no board's head) but is not
  the page its imported rows make, as when a batch built before the ledger was imported lands after, its imported
  rows are made again from that page, and the tasks' entries keep their order after them. A row landed that way is
  never written over.

## 3. In the game

- 3.1 A batch for the game repo carries every ledger's page in its generated commit (`reviews.md`, 3.9), with the
  entries of closed tasks and of the batch's own members. When a ledger changes and no pull request waits, a batch
  carries the pages alone.
- 3.2 A pull request that changes a ledger's page itself, moving it to another name included, is left out of the batch and sent back to its owner as a
  fix task, as at `reviews.md` 3.7.
- 3.3 Each ledger's page starts with the board's head, which says it is written by the board and how a new entry is
  added and named.
