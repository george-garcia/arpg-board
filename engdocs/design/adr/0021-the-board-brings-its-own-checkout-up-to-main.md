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
- It keeps no record of what it means to do: the controller pattern of Kubernetes, the idempotent convergence of
  Ansible and Puppet. Each pass looks at what is and does only the steps still owed, each safe to repeat and each
  independent of the others: (1) the checkout is behind origin/main and may move, so it fast-forwards; (2) the
  checkout is on main and clean, so it runs that checkout's own `bin/board migrate`, a fresh process, which does
  nothing to a store already at its code's schema; (3) the checkout is on main and clean and the page runs older
  code than it, or has failed, so it restarts the page. A failed fetch is a problem but stops none of these, since
  each works from what is on this machine. Four review rounds of t-hmv2 found the gaps between doing a step and
  saving that it was done one by one; with nothing saved there are none.
- The page says which code it runs: as `board serve` starts, it writes its process id and the commit it loaded
  (none when that code has uncommitted changes) to `~/.local/state/arpg-board/page/running.json`. The pass believes
  it only when the id is the unit's main process (`systemctl --user show -p ActiveState -p MainPID`), and restarts a
  page whose code differs from the checkout's under `board/`, `bin/`, `roster.toml` or `requirements.txt`, or that
  has failed, with `restart`. A stopped page is left stopped, and one systemd is starting again is left to it. A page
  that is not running the checkout's code is a problem, and a failed one is restarted again on the next pass.
- Each action taken is one event, written after it, naming what it saw before and after: `board.moved`,
  `board.migrated`, `board.restarted`. Nothing else is recorded.
- What a pass saw wrong it writes to `~/.local/state/arpg-board/update/status.json`, replaced whole each pass: the
  page shows these problems, and the next pass reads it only to say each problem once. No step is decided by it.
- A second kernel lock, `board-update`, lets one pass at a time look and act; a manual pass that overlaps the timer's
  leaves the work to it.
- It does not reinstall `requirements.txt`; a change there still needs George.

## Consequences

- A merge on GitHub, the board's or George's, runs within one landing pass of no session running.
- With seats always busy the update can wait a long time. The page's events show `board.moved` when it happens.
- Each pass starts the checkout's `bin/board migrate`, which costs a process and a store connection every two
  minutes when there is nothing to migrate: that is how the pass learns the schema the checkout's code expects.
- The tests stand in for systemctl through `BOARD_SYSTEMCTL`, as they do for gh through `BOARD_GH`.
