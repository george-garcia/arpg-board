---
title: Review and landing specification
description: Recorded checks, the review of every pull request, what a review sends back, and how a task's pull request reaches main. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-08 |
| Implementation | `board/reviews.py`, `board/landing.py`, `board/tasks.py` (`check`) |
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
- 2.2 The reviewer is given the task, its outcome, the recorded checks, the findings still open and what the fixes'
  author said. It must answer in the form. An answer that does not fit the form changes nothing, and the task shows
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

## 3. Landing

- 3.1 When a task's pull request has merged, the task and its fix tasks are closed. Every pass removes the
  workspaces of closed tasks, however they were closed.
- 3.2 When a task's pull request is closed without merging, the task is open again and flagged.
- 3.3 The board merges a pull request only for a task autopilot started, and only when it has been reviewed, no
  finding at P0 to P2 is open, no fix task is unfinished, and CI is green. A task George started is never merged by
  the board.
- 3.4 A pull request that changes a path only George merges is never merged by the board.
- 3.5 A branch behind main is brought up to date before it is merged, and CI runs again on the result. One pull
  request in a repo is moved at a time, highest priority first. A branch that conflicts with main goes back as a
  task, whoever started it.

- 3.6 Every pass test-merges the open branches in a repo against each other, with nothing checked out, and names
  each pair that will clash, once.

## 4. Stages

- 4.1 A task with a pull request shows where it stands: waiting for its review, being reviewed, fixes needed, review
  failed, review stuck, waiting for CI, CI failed, waiting for George's merge, or landing.

## 5. Stated, not yet enforced

- 5.1 A pass over the pull requests runs every two minutes on a timer (the timer is installed; nothing tests that
  it fires).
- 5.2 George is alerted when a review is stuck or failed, or CI has failed (Phase 4).
