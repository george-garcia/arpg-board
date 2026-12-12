---
title: Page specification
description: What the board's page shows, and what its buttons may do. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-12 |
| Implementation | `board/page.py`, `board/page.html` |
| Design | `engdocs/design/board.md`, section 7 |

The words "must", "must not" and "may" are normative in this page.

The page reads the store, and every button runs a board command. It decides nothing.

## 1. Who may use it

- 1.1 The page is served on this machine only, and answers only to a page it served itself: a request that names
  another host, or a change that does not come from the page, is refused.

## 2. What its buttons do

- 2.1 Each button runs one board command, as George, exactly as he would type it, and shows what it printed. A
  command that refuses shows its refusal.
- 2.2 The page runs only the commands it lists. It never runs a session in itself, and it can't start one as
  autopilot.

## 3. What it shows

- 3.1 Each page's trees, with every task where it sits and its stage, its owner and its priority line, the line
  inherited from above told apart from one of its own.
- 3.2 What waits for George: the open questions, each with a box to answer it; the tasks in trouble; and the pull
  requests only he merges.
- 3.3 For a task: its body, why it can't start, what it sits under and what is under it, its questions, its review
  findings, its sessions with their size and cost, and its pull request.
- 3.4 A session's log, read a piece at a time, so a running session can be followed live.
- 3.5 The settings, and each role's model and effort, each changed through `board settings`.
- 3.6 Each area's rules in force, how each is enforced, and a rule's history; and the proposals, each with its words,
  its area and section, why it holds or the decision it rests on beside that decision's own words, and the task that
  proposed it, with buttons to accept it, accept it reworded and refuse it. What waits for George says how many wait
  for him.
- 3.7 Finished work is hidden until asked for: a closed task whose whole subtree is closed folds into its parent as
  a count, and a tree whose every task is closed is left out. Asking for finished work shows all of it; opening
  one fold shows the tasks folded there.
- 3.8 A search finds a task on any page by its id, the id it had on a retired board, its title, its owner or the
  words of its body, finished work too, and goes to it: to its page, with what is folded over it opened, the task
  opened and its card in view. A search that finds nothing says so.
- 3.9 A page's filter marks the tasks it matches apart from the rest, brings them into view, steps from one to the
  next, and says when nothing on the page matches.
- 3.10 A task's needs show in its drawer as a choice of each need, and changing the choice runs `board needs`.
  Once the task has ever started the choice can't be changed, nor Unity chosen for a task in the board's repo.
  Changes are saved one at a time in order, so the last choice made is the one kept.
- 3.11 The costs of the work sessions and the reviews, by day, by role or reviewer and by task, a task's taking in
  its reviews', each with how much of it was reviews.
- 3.12 The Costs view shows the finished work sessions grouped by role and by kind of task, as `board sizes` does
  (runner 5.10).
- 3.13 A question that puts proposals to George shows, beside its answer box, each one's words, what it replaces
  and why it holds, with a choice for each still waiting: accept, refuse or leave it waiting. Answering runs
  `board answer` with his choices, and sends nothing while one is not chosen. An answered question shows how each
  stands now.
- 3.14 A page's header and a task's drawer carry its standing orders as one switch, Off, Run, Copy and Design side
  by side, the one in force marked. A task's orders read from above are marked so and say where they are set, and
  orders of its own can be dropped so it reads them from above again. One click runs `board orders`.
- 3.15 Every open or deferred task says, on its card and in its drawer, whether it will start by itself and why: the
  task it fixes, George queued it, standing orders and the page or tree that sets them (and what still holds it), or
  that it is not eligible and why. It is read from what the queue's pass reads.
- 3.16 The Next view lists what the queue's pass would start, in the order the pass starts it, from the same function
  the pass reads, each with why it is there, whom it starts as and why it is passed over now, the work-in-progress
  limit, the seats and a role that can work it among the reasons, each counted as the starts before it in the same
  pass leave them. One passed over by nothing is one the pass starts.
- 3.17 The Settings view draws each setting by its kind (store 7.4), so only a value it takes can be picked: a
  choice, a model, an effort, a folder and a page of the game as a list (a role's own model and effort with
  inherit, which says what it gives: the role's default where it has one, else the one for every role, and is shown
  picked until George picks a value of the role's own); checks as boxes; a number as a number field within its
  range, with the word it may take besides as a box; prices as three number fields. Only a command and the ledgers
  are typed, and a page of the game outside the list; and a page of the game when the game's pages can't be listed.
  A value held that is not valid is marked so, with what it takes. Each save runs `board settings`; a refused one
  shows the refusal, and the value held stays shown. The view waits only a few seconds for GitHub's check names;
  past that it uses those read before (or the checks set now), and the read goes on for the next time.
