# 0026. The PoE2 ledgers are records, one row per entry

| | |
|---|---|
| Status | Proposed, 2026-12-09, task t-qcnn |
| Changes | Section 4.1 of the design document: an eleventh kind of record |

## Context

- Each PoE2 intake keeps a ledger in the game, `Docs/Reference/PoE2/<system>-ledger.md`: numbered rows added at the
  end, rows about earlier rows (closing or moving them), and the text around them. Rendering's has 1,072 rows that
  start with an id; zone generation's has 296.
- Two tasks that each add a row clash twice: on the text, because both add at the same place, and on the number,
  because both take the next one. `rendering-ledger.md` was changed by 35 of the 1,703 commits on main from 1 Nov to
  8 Dec 2026.
- What many sessions write while work is under way belongs in the store, not in a file (`0016`, item 2, for rules).

## Decision

1. **A ledger's row is a record**, of a new kind, the ledger entry: its ledger, its place, its text, and the id it
   starts with. One a task adds names its task and its kind, and has a name of its own or names the earlier line it
   is about.
2. **A ledger is imported once**, the first time it is needed (by a batch, or by the first entry added to it), from
   its page on the game's main: each table row, list item and run of other text one record, in order. Existing ids
   stay as they are, and the page written from the records is the page as it was, to the byte, under the board's
   head.
3. **The board names a new entry**: the ledger's letters, the task's id and a count of the task's entries in that
   ledger (`R-qcnn-1`). The name is unique because task ids are, so it needs no "next number". The letters are the
   setting `ledgers`.
4. **The batch writes the ledgers' pages**, as it writes the rules pages (`0016`, `0018`): every ledger in the
   generated commit, with the entries of closed tasks and of the batch's own members. An entry reaches the game when
   its task lands or closes, so the work it describes is there too.
5. **No task edits a ledger's page.** A pull request that does is left out of its batch and sent back to its owner
   as a fix task: the next batch would write over the change.
6. A task's new entries go at the end of the page under a heading of their own (its title and id), in one table of
   line, kind and what. Rows of different tasks never share a line of the page.

## Consequences

- Two tasks that each add an entry merge and land together with no clash (`tests/test_ledgers.py`).
- The store holds eleven kinds of record, not ten (`docs/reference/specs/prose.md` 2.7; the design document's G11).
- A row written before the import is changed only by an entry about it, never in place.
- Tasks in flight when this lands that edited a ledger by hand are sent back once to move their rows into entries.
- The inboxes (`<system>-inbox.md`) are not changed here: they are written by the game's own `producer.py`.
