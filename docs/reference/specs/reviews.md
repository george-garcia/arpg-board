---
title: Review and landing specification
description: Recorded checks, the review of every pull request, what a review sends back, and how a task's pull request reaches main. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-10 |
| Implementation | `board/reviews.py`, `board/landing.py`, `board/batch.py`, `board/update.py`, `board/tasks.py` (`check`) |
| Design | `engdocs/design/board.md`, section 5.4 |

The words "must", "must not" and "may" are normative in this page.

A review is a script: the reviewer is asked for an answer in a fixed form, and code decides what follows from it.

## 1. Checks

- 1.1 `board check -- <command>` runs the command in the session's workspace and records the command, how it
  ended, and the commit it ran on. It runs only inside a task's own session.
- 1.2 Work with commits must not be recorded as done or split until a passing check is recorded for its last
  commit. Work with no commits needs none.

- 1.3 Work with commits must not be recorded as done or split while its branch no longer merges with main. The
  session that wrote it merges main in and settles the clash.

## 2. The review

- 2.1 When a task's work is pushed, its pull request is reviewed by the reviewer in settings. When a fix task ends,
  the task it fixes is reviewed again.
- 2.2 The reviewer is given the task, its outcome, the recorded checks, the findings still open, each with the
  fixing session's answer beside it, and what the fixes' author said. It must answer in the form. An answer that does not fit the form changes nothing, and the task shows
  that its review failed.
- 2.3 Each finding is stored with its grade, P0 to P3.
- 2.4 A first review sends back every open finding at P0, P1 or P2, as one fix task for the round that lists them
  all. The fix task is a child with origin review and the same owner, works on the same branch, and does not wait.
- 2.5 A later review sends back only open findings at P0 or P1. A finding at P2 still open after it stays open on
  the task: it holds neither the pull request nor the task's stage, every later round is given it, and no follow-up
  is filed for it while the review is under way. What is still open when the pull request merges goes to the one
  follow-up of 3.13.
- 2.6 A finding the reviewer reports resolved is fixed. One it reports still open stays open.
- 2.7 After the number of rounds in settings, no further fix task is filed, and the task shows its review as stuck.
- 2.8 Each review is posted on the pull request.
- 2.9 A fix task works in the folder of the task it fixes, and only one session or review works in a folder at a
  time: a fix can't start while the task is being reviewed or another fix is running, and a review can't start
  while a fix is.
- 2.10 A fix task of a task in review is in the queue from the moment it is filed, at its head (runner 8.2), whatever its
  standing orders and George's marks, and starts by itself when a seat and
  what it needs are free: at once after the review that filed it, or on a later pass. It is started as by whoever
  started the task. The follow-up a merge files (3.13) waits for a start, like other work.
- 2.11 The reviewer is given each task the reviewed task split into (origin split): its title, its body and why it
  was split off, and is told that a part of the asked work one of them holds is not a finding. A task that split
  into none is given none.
- 2.12 A fix task's session can't be recorded done, nor split, until it answers each finding it was sent, by its
  id: fixed, does not apply (saying why), or held by a task split off from the reviewed task (naming it). An answer
  that names a finding it was not sent, or is not in that form, is refused.
- 2.13 A finding answered as held by a task that exists, whose parent is the reviewed task and whose origin is
  split, moves to that task as accepted and no longer holds the pull request. An answer naming any other task is
  refused. The task that holds it is given each such finding, by its id and in full, in its session's first message
  and in its own review prompt.
- 2.14 An answer of fixed or does not apply changes no finding's state: the reviewer reads it beside its finding and
  judges it (2.6). A finding sent back again carries no answer until its next fix answers it.
- 2.15 The reviewer is given what the sessions of the task and of its fixes wrote to the board's store, which no pull
  request holds: the tasks they filed, made or reworded, as they read now, the questions they asked, and the rules
  they proposed, and their balance log entries as they read now, each with its record's id and the file the batch
  writes it as (`balance.md`). It judges them as it judges the change's files, and a finding on one names the record. Records
  George writes are not given; a task whose sessions wrote none is given no such section.
- 2.16 A fix task's session is given, in its first message, each earlier round of the review of the task it fixes
  that sent work back: the findings it sent, what the review after it said of each, resolved or still open and why,
  the task that now holds one a split-off task took, and what that round's fix said it did. The fix
  of a first round is given none.
- 2.17 A fixing session's answers (2.12) are held with how it means to end, and change a finding only when the
  runner accepts that ending as done or split. A session stopped, crashed or ended any other way first leaves each
  finding as it was: still open on the reviewed task, unanswered, and sent to the fix task's next session.
- 2.18 A review's cost is recorded on its run, a failed review's too: the tokens its reviewer reports (codex's usage
  for each turn, agy's usage), input not cached, cached input and output, at the list prices of the setting
  `codex_prices` or `neon_prices`, in dollars per million tokens. A reviewer that reports no tokens leaves the cost
  unknown.
- 2.19 The reviewer is told to judge the change, and the records of 2.15, by where each kind of statement belongs:
  as sections 1 and 2 of the board's prose spec say, and, when the work is in the game's repo or a task its sessions
  filed, made or reworded is, as sections 1 and 2 of the game's `Docs/Prose.md` say. Those sections are given in
  full: from the branch under review for game work, and from the board's copy of the game at main for board work. A
  game branch whose page is gone or lacks either section is judged by main's, which the prompt says is main's and why; when main has none
  either, the review refuses to start. A review of board work whose sessions wrote no task in the game's repo is given
  no part of the game's page. Each task of 2.15 is shown with the repo it is to be worked in.
- 2.20 The reviewer is told that the prose rules outrank a task's wording: a change that breaks them is a finding
  even when its task asked for it, and a task its sessions wrote whose words ask for it is a finding on that task.

## 3. Landing

- 3.1 When a task's pull request has merged, the task and its fix tasks are closed. Every pass removes the
  workspaces of closed tasks, however they were closed.
- 3.13 When a task closes because its pull request merged while findings on it are still open, at any severity,
  one follow-up task is filed under it, owned by the same role, in the same repo, at its priority, listing each of
  them in full, and each moves to it. The pass says so, and so does its event. A finding a split-off task holds stays
  where it is. A fix task whose work was not finished, or whose pushed commit is not
  in what merged, closes as not done, and the board shows it as Closed, not done. A fix whose pushed commit the
  board did not keep is taken to have pushed what the branch's history in the board's checkout says it pointed at
  when the fix's session ended, and never the branch's head now; when that history moved in the second the end was
  kept in, and so can't tell which commit came before it, the fix's commit is not known; what merged is the head GitHub reports, or else the
  one it keeps on the pull request's ref, fetched before anything is checked against it. A fix whose commit, or what
  merged, can't be found, and that main does not hold, closes as not known if done, and the board shows it as Closed,
  not known if done. A task merged while its review
  reads it closes only once that review has recorded what it found; a review that finds its pull request merged
  sends nothing back, and one that finds its task already closed puts what it found in that follow-up, which says
  the pull request merged only when GitHub says so. A review
  resolves a finding only by reading a commit that is in what merged; a finding resolved by one that is not is open
  again when the task closes, and goes to the follow-up. The review's comment on the pull request gives each earlier
  finding as the board took it, and says when the commit it read is not in what merged, or that it can't be told; a
  review that can't tell resolves nothing.
- 3.2 When a task's pull request is closed without merging, the task is open again and flagged. Its fix tasks
  stay as they are, for the task may push them again.
- 3.18 When a task closes other than by its merge, each of its fix tasks not yet closed closes as not done, its
  outcome saying the task closed without its pull request being merged.
- 3.3 The board lands reviewed pull requests itself, in batches. It merges them onto main's latest commit, one merge
  commit each, with nothing checked out; pushes that as a branch with a pull request of its own, so CI tests it
  once; and when every check the repo requires has passed on that commit, moves main to exactly that commit. A pull
  request goes into a batch when its last review read its branch as it stands, no finding is open at a grade its last
  review sends back (P0 to P2 after a first review, P0 or P1 after a later one, 2.5) and no fix task is unfinished. A commit GitHub lists no checks for yet has not passed. The `batch` setting switches
  this off, and `batch_takes` limits it to what autopilot started.
- 3.4 A pull request that changes a path only George merges never goes into a batch.
- 3.5 One batch is in flight in a repo at a time, of at most the number in settings, highest priority first. A pull
  request that does not merge with what is ahead of it in the batch is left out of it. A branch that conflicts with
  main goes back as a task, whoever started it.
- 3.7 A batch that fails CI is run once more. Failing again, it is split in half and each half tried, until one pull
  request fails alone; that one gets a fix task naming the checks that failed, with the end of each failing job's
  log, and is left out until its branch changes.
- 3.8 A batch is dropped and built again when main moves under it, or a member's branch changes or closes.
- 3.9 A batch in the game repo carries one commit the board generates, on top of its merges: what the
  `game_generate` command writes when it is run on the merged result, the rules pages (`rules.md`, 4.1), the PoE2
  ledgers (`ledgers.md`, 3.1) and the balance log (`balance.md`, 3.1). The command runs in a game checkout the board
  keeps for it, cleaned before each batch, and only on a batch that merges a pull request.
- 3.10 The command holds batch Unity while it runs. While anything else holds it, the batch waits.
- 3.11 When the command fails on a batch, the batch is split in half and each half tried, as at 3.7, without
  waiting for CI. The pull request it fails with alone gets a fix task naming the command and its output, and is left
  out until its branch changes.
- 3.6 Every pass test-merges the open branches in a repo against each other, with nothing checked out, and names
  each pair that will clash, once.
- 3.15 A pull request whose own checks fail goes back to its owner as a fix task, once for each commit, carrying the
  end of each failing job's log, while no review or fix is under way on it. It is not batched while they fail.
- 3.16 A pull request is sent at most as many fix tasks for failing CI, on its own pull request or alone in a batch,
  as the ci_fixes setting says; then none is filed and it waits for George, shown as CI failed. One set aside from
  batches whose branch has not changed since, because its fix changed nothing or none was sent, shows CI failed in
  a batch, and waits for George. When the rules pages alone fail CI, that waits for George too.
- 3.17 The changes to the pages the board writes from its records (3.9) that come from no pull request waiting,
  George's rules and balance log entries, a PoE2 ledger's first import, and those of tasks landed or closed since, go
  to main in a batch of their own, before any batch of pull requests. While they fail CI alone, no batch of pull
  requests is built and none is sent back for them; a rule or an entry changing tries them again.
- 3.12 A pass over the pull requests runs every two minutes on a timer: `service/arpg-board-land.timer` starts the
  unit that runs `board land`.

## 4. Stages

- 4.1 A task with a pull request shows where it stands: waiting for its review, being reviewed, fixes needed, review
  failed, review stuck, waiting for CI, CI failed, CI failed in a batch, waiting for the next batch, landing in a
  batch, or waiting for George's merge.

## 5. The board's own code

- 5.1 When the board repo's main moves, by a batch landing or by George's own merge, the next landing pass
  fast-forwards the board's checkout (the `board_repo` setting, the one its services run from) to it, runs
  `board migrate` from the checkout's own code and restarts the page if it runs older code.
- 5.2 A checkout that is not on main, has uncommitted changes or untracked files, or has commits of its own is left
  as it is, and nothing is migrated or restarted from it; so is one where a git command that would say so fails, or
  there is no origin/main to compare it with, and
  its failure is the reason. A fast-forward never overwrites an ignored file. The reason
  is said once by the pass, and shown among the problems on the page until the checkout can move or has caught up.
- 5.3 While a session, a review, a `board talk` or a `board as` is running, whatever its task's status, the checkout
  waits, so a running session keeps the code it started with; and none of them starts while the checkout is being
  updated. The Claude Code that a `board talk` or a `board as` starts holds the checkout until it exits, even when
  the command is killed first.
- 5.4 The page's service, `arpg-board-page`, is restarted when the code its process loaded (`board/`, `bin/`,
  `roster.toml`, `requirements.txt`) differs from the checkout's, or when it has failed. One that is stopped is left
  stopped; an update that changed nothing the page loads restarts nothing. A page that does not come up on the
  checkout's code is shown as a problem until it does, and restarted again on each pass. While the checkout's
  `board migrate` fails, the page is not restarted, whatever it runs, and the failure is shown as a problem until it
  works; a store at a newer schema than the checkout's code knows is such a failure. The landing pass and the store push start fresh each time and are never restarted.
- 5.5 No file or row holds what an update means to do. Each pass looks at the checkout, origin/main, the store's
  schema and the page, and does only the steps still owed, each safe to repeat: a pass cut off after any step leaves
  the next to do only the rest, and a pass with nothing owed changes nothing. A failed fetch is shown as at 5.2 and
  stops none of the steps on this machine.
- 5.6 Each action taken is one event, written after it, naming what was seen before and after: `board.moved` (the
  commit it moved from and to), `board.migrated` (the checkout's commit and the schema before and after) and
  `board.restarted` (the page's state and code before and after). An action whose pass was cut off before its event
  is written by a later pass, marked `seen`, before that pass moves the checkout again: a fast-forward git's reflog
  names that no `board.moved` does, migrations the store logged as run by the update's own `board migrate` after
  the last `board.migrated` (none before it, in a store that has never had one; an older updater's, logged as the
  landing service, only after a `board.moved` that follows it), and a page running the checkout's code in a systemd
  invocation the last `board.restarted` does not name (before any names one: when its code changed in the moves
  since the last `board.restarted`).
- 5.7 One landing pass at a time looks and acts on the board's own code; a pass that starts while another is at it
  leaves it to that one and changes nothing.
