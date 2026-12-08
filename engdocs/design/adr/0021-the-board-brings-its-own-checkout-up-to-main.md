# 0021. The landing pass brings the board's own checkout and store up to main

| | |
|---|---|
| Status | Proposed, task t-hmv2, 2026-12-08 |

## Context

- The board's services run from George's checkout, `~/dev/arpg-board`, and nothing updated it. On 8 Dec 2026 it
  sat at pull request 22 while 23, 24 and 26 had merged: the every-line prose gate, `.claude/hooks/` waiting for
  George's merge, and t-a8er's review changes were merged and none of them ran. t-a8er's schema 6 also needed
  `board migrate` from the new code. Pulling and migrating by hand is work moved by hand (prose 1.4).
- The page (`arpg-board-page`) is the one long-running process. The landing pass and the store push are timers that
  start fresh each run.
- A session calls `board` from that checkout, and its hooks are read from it, for as long as it runs. New code under
  a session that was told the old rules can refuse it: t-a8er's `board done` needs an answer per finding, which a
  session started before it was never told about.

## Decision

- At the end of every landing pass (`board/update.py`), after the batches, the board fetches origin/main in the
  `board_repo` checkout and, when main has moved, fast-forwards it with `git merge --ff-only`. It is last in the
  pass because it may move the code the pass itself runs from.
- It moves only a checkout on main with no uncommitted changes, no untracked files and no commits of its own.
  Otherwise it changes nothing and says why once, in the pass's output and among the page's problems, until the
  checkout can move or has caught up. It merges with `--no-overwrite-ignore`, so an ignored local file that main now
  tracks fails the fast-forward, shown the same way, rather than being overwritten.
- One kernel lock, `board-code`, guards the checkout. Every runner and review holds it shared for as long as it
  runs, whatever its task's status (a session that has run `board ask` is still running); the update holds it alone
  for the whole update: merge, migration, restart and event. So a running session keeps the code it started with,
  and a session or review that would start while the checkout moves waits up to two minutes for it. While a
  session holds it the update waits, said once per main commit it waits for; it is not a problem.
- Before it merges it writes what it means to do (from, to, what to migrate and restart) to its state file, and
  the next pass reconciles that against HEAD, so a pass cut off around the fast-forward is finished by the next.
- A second kernel lock, `board-update`, is held by a pass from before it reads that state file to after its last
  write, waiting on the code lock included. A manual pass that overlaps the timer's finds it taken and leaves the
  update to the other, so it can never save a stale copy over the intent the other wrote.
- It then runs the new checkout's own `bin/board migrate`, a fresh process, so the migration is the new code's.
- When the update changed `board/`, `bin/`, `roster.toml` or `requirements.txt`, it asks
  `systemctl --user is-active arpg-board-page.service`, and runs `try-restart` only when it is running. One that is
  stopped is left stopped and recorded as such, never as restarted. That it was running is saved before the first
  try; a try that failed may leave the page failed, so the next pass runs `restart`, which starts it again, and does
  not ask `is-active` afresh.
- It records one event, `board.updated`: from, to, the migrations run and the services restarted. A migration or
  restart that fails is held as a problem and tried again on the next pass; the event waits for it, and the checkout
  does not move to a newer main until that update is finished, so a later docs-only merge cannot drop its restart.
- It does not reinstall `requirements.txt`; a change there still needs George.

## Consequences

- A merge on GitHub, the board's or George's, runs within one landing pass of no session running.
- With seats always busy the update can wait a long time. The page's events show `board.updated` when it happens.
- The tests stand in for systemctl through `BOARD_SYSTEMCTL`, as they do for gh through `BOARD_GH`.
