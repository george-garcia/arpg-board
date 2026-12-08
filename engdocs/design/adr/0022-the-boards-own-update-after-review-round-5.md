# 0022. The board's own update: no restart on a failed migration, talk holds the code, no lost event

| | |
|---|---|
| Status | Proposed, task t-ax7q, 2026-12-08 |

## Context

- George merged t-hmv2 (pull request 27, `adr/0021`) after review round 5 with three findings open.
- f-uyyp: when the checkout's `board migrate` failed, the pass still restarted the page, which then ran code whose
  queries need columns the store lacks: a healthy page went down.
- f-runw: `board talk` started Claude without the shared `board-code` lock that sessions and reviews hold, so the
  checkout could move under it.
- f-psfe: a pass killed between an action and its event (`board.moved`, `board.migrated`, `board.restarted`) left
  the next pass nothing to do, and the event was never written. The restart's window is the widest: it waits up to
  15 seconds for the page before writing its event.

## Decision

- The page is restarted only when that pass's `board migrate` exited 0, which is how the pass learns the store is
  at the schema the checkout's code expects (`adr/0021`). Otherwise the page is left as it is and the failed
  migration is a problem that names it.
- `board talk` shares `board-code` from before it reads the roster and builds its prompt until Claude exits, and is
  refused, as a start is, when the checkout is being updated for longer than the start's wait.
- A pass writes the event of an action it finds done but unlogged, marked `seen`, from records that already exist,
  so no pending state is kept: git's reflog for a fast-forward (`merge <commit>: Fast-forward`, and the commit
  before it); the store's own `schema.migrate` events, written in the same transaction as each schema change, for a
  migration; and, for a restart, a page running the checkout's code when that code changed in the `board.moved`
  events since the last `board.restarted`. The restart's state before is not known and is written as none.

## Consequences

- A `board talk` left open holds the checkout as a session does; the pass waits and says so.
- A migration or a page restart George makes by hand after the board's last event is logged as a `seen` event too.
- `board talk` crashed before it started Claude (`kind` was passed twice to the store's change); it is fixed here.
