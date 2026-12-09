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
- Review round 1 of t-ax7q (pull request 28) found four holes in that: a restart of a failed page, with no move
  since the last restart, left no evidence (f-7ujc); a pass that moved the checkout on before writing the events an
  earlier pass owed lost them (f-9gn6); killing `board talk` freed the lock while Claude ran on (f-c6d6); and an
  older checkout's `board migrate` skipped a newer store's schema and exited 0, so the page was restarted on it
  (f-us9w).

## Decision

- The page is restarted only when that pass's `board migrate` exited 0, which is how the pass learns the store is
  at the schema the checkout's code expects (`adr/0021`). Otherwise the page is left as it is and the failed
  migration is a problem that names it.
- `board talk` shares `board-code` from before it reads the roster and builds its prompt until Claude exits, and is
  refused, as a start is, when the checkout is being updated for longer than the start's wait. Claude inherits the
  lock's file, so the kernel holds the lock until both have exited, however the command ends.
- `board migrate` refuses a store at a schema newer than its code knows, so the pass sees that as a failed
  migration.
- A pass writes the event of an action it finds done but unlogged, marked `seen`, from records that already exist,
  so no pending state is kept: git's reflog for a fast-forward (`merge <commit>: Fast-forward`, and the commit
  before it); the store's own `schema.migrate` events, written in the same transaction as each schema change, for a
  migration; and, for a restart, a page running the checkout's code in a systemd invocation (`InvocationID`, new
  each time a unit starts) that the last `board.restarted` does not name. Each `board.restarted` names the
  invocation it left the page in. Before any does, the evidence is the page's code having changed in the
  `board.moved` events since the last `board.restarted`. The restart's state before is not known and is written
  as none.
- A pass writes those events first, before it moves the checkout, so the evidence it reads is of the checkout's
  commit as the cut-off pass left it.

## Consequences

- A `board talk` left open holds the checkout as a session does; the pass waits and says so.
- A migration or a page restart George makes by hand after the board's last event is logged as a `seen` event too.
  So is a start of the page that systemd makes itself, after a crash (`Restart=on-failure`) or at login: systemd
  does not say who started an invocation. At most one such event is written per pass.
- `board talk` crashed before it started Claude (`kind` was passed twice to the store's change); it is fixed here.
