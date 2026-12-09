# 0026. A balance log entry is a record; the batch writes the game's Docs/BalanceLog/

| | |
|---|---|
| Status | Proposed, 2026-12-09: task t-835y; accepted when George merges the pull request that brings it |

## Context

Since 2 Dec 2026 the game's balance log is one file per entry under `Docs/BalanceLog/`, named for the task that made
it, so two tasks never take the same number. Its entries are still written by many sessions while work is under way,
which the game's prose page (2.10) says belongs in a record on the board, not a file. George asked for the entries to
be records, written into the repo by the batch, as the rules pages are (decision record 0016).

## Decision

1. **An entry is a record**, an eleventh kind: its code, title, date, slug, body (the entry's table, as the
   game-design skill's template gives it) and its task. The code stays the game's `BL-<task>`, so citations in the
   maths pages and specs keep working.
2. **It belongs to its task** and reaches the game with it: the batch that carries the task writes it. George's own,
   and those of tasks closed with nothing to merge, go in the next batch. A session can correct its own task's entry
   until the task lands; after that an entry is history.
3. **The batch writes the folder whole**, in the same generated commit as the rules pages: a file per entry with the
   name and heading the files had, and an index. While the store holds no entry the folder is left alone, so a
   store not yet given the existing files never empties it.
4. **The existing files are brought in once** by George with `board balance import`, each as written.

## Consequences

- A session logs a change with a command, given in its first message, instead of writing a file.
- The copy on GitHub is as current as the last batch, as with the rules.
- The game's `Docs/BalanceLog/README.md` becomes a generated index; what it said about naming files is now the
  board's code.
