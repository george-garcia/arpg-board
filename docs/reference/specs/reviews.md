---
title: Review and landing specification
description: Recorded checks, the review of every pull request, what a review sends back, and how a task's pull request reaches main. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-08 |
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
- 2.5 A later review sends back only open findings at P0 or P1. Findings at P2 still open are filed as one follow-up
  task and no longer hold the pull request.
- 2.6 A finding the reviewer reports resolved is fixed. One it reports still open stays open.
- 2.7 After the number of rounds in settings, no further fix task is filed, and the task shows its review as stuck.
- 2.8 Each review is posted on the pull request.
- 2.9 A fix task works in the folder of the task it fixes, and only one session or review works in a folder at a
  time: a fix can't start while the task is being reviewed or another fix is running, and a review can't start
  while a fix is.
- 2.10 A fix task of a task in review starts by itself when a seat and what it needs are free: at once after the
  review that filed it, or on a later pass. It is started as by whoever started the task. A follow-up for minor
  points waits for a start, like other work.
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

## 3. Landing

- 3.1 When a task's pull request has merged, the task and its fix tasks are closed. Every pass removes the
  workspaces of closed tasks, however they were closed.
- 3.2 When a task's pull request is closed without merging, the task is open again and flagged.
- 3.3 The board lands reviewed pull requests itself, in batches. It merges them onto main's latest commit, one merge
  commit each, with nothing checked out; pushes that as a branch with a pull request of its own, so CI tests it
  once; and when every check the repo requires has passed on that commit, moves main to exactly that commit. A pull
  request goes into a batch when its last review read its branch as it stands, no finding at P0 to P2 is open and
  no fix task is unfinished. A commit GitHub lists no checks for yet has not passed. The `batch` setting switches
  this off, and `batch_takes` limits it to what autopilot started.
- 3.4 A pull request that changes a path only George merges never goes into a batch.
- 3.5 One batch is in flight in a repo at a time, of at most the number in settings, highest priority first. A pull
  request that does not merge with what is ahead of it in the batch is left out of it. A branch that conflicts with
  main goes back as a task, whoever started it.
- 3.7 A batch that fails CI is run once more. Failing again, it is split in half and each half tried, until one pull
  request fails alone; that one gets a fix task naming the checks that failed, and is left out until its branch
  changes.
- 3.8 A batch is dropped and built again when main moves under it, or a member's branch changes or closes.
- 3.9 A batch in the game repo carries one commit the board generates, on top of its merges: what the
  `game_generate` command writes when it is run on the merged result, and the rules pages (`rules.md`, 4.1). The
  command runs in a game checkout the board keeps for it, cleaned before each batch, and only on a batch that
  merges a pull request.
- 3.10 The command holds batch Unity while it runs. While anything else holds it, the batch waits.
- 3.11 When the command fails on a batch, the batch is split in half and each half tried, as at 3.7, without
  waiting for CI. The pull request it fails with alone gets a fix task naming the command and its output, and is left
  out until its branch changes.
- 3.6 Every pass test-merges the open branches in a repo against each other, with nothing checked out, and names
  each pair that will clash, once.
- 3.12 A pass over the pull requests runs every two minutes on a timer: `service/arpg-board-land.timer` starts the
  unit that runs `board land`.

## 4. Stages

- 4.1 A task with a pull request shows where it stands: waiting for its review, being reviewed, fixes needed, review
  failed, review stuck, waiting for CI, CI failed, waiting for the next batch, landing in a batch, or waiting for
  George's merge.

## 5. The board's own code

- 5.1 When the board repo's main moves, by a batch landing or by George's own merge, the next landing pass
  fast-forwards the board's checkout (the `board_repo` setting, the one its services run from) to it, then runs
  `board migrate` from the new code.
- 5.2 A checkout that is not on main, has uncommitted changes or untracked files, or has commits of its own is left
  as it is, and a fast-forward never overwrites an ignored file. The reason is said once by the pass, and shown among
  the problems on the page until the checkout can move or has caught up.
- 5.3 While a session or a review is running, whatever its task's status, the checkout waits, so a running session
  keeps the code it started with; and no session or review starts while the checkout is being updated.
- 5.4 An update that changed the code (`board/`, `bin/`, `roster.toml`, `requirements.txt`) restarts the page's
  service, `arpg-board-page`, if it is running; one that is not running is left stopped and said to be. An update
  that changed nothing else restarts nothing. The landing
  pass and the store push start fresh each time and are never restarted.
- 5.5 Each update is recorded as an event, `board.updated`: the commit it moved from, the one it moved to, the
  migrations it ran, the services it restarted and those it left stopped. A migration or restart that fails is
  shown as at 5.2 and tried again on the next pass, and the checkout does not move again until it is done. A pass
  cut off around the fast-forward is finished by the next. A service that was running before its first restart was
  tried is restarted on the retry even if the failed try left it stopped or failed.
- 5.6 One landing pass at a time reads and writes what the update means to do and why the checkout is held; a pass
  that starts while another is at it leaves the update to that one and changes nothing.
