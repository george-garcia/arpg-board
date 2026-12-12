---
title: Store specification
description: What a task, a page and the other records are, and what the store and its commands refuse. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-12 |
| Implementation | `board/schema.sql`, `board/store.py`, `board/tasks.py`, `board/records.py`, `board/importer.py` |
| Design | `engdocs/design/board.md`, section 4 |

The words "must", "must not" and "may" are normative in this page.

## 1. The store

- 1.2 Every change must be one transaction that writes an event row (who, what, which task) and one commit.
- 1.3 A refused change must write nothing.

## 2. What the database refuses

- 2.1 A closed task must have an outcome.
- 2.2 A task must have an owner and a title.
- 2.3 A root must be on a page and have no parent; any other task must have a parent.
- 2.4 A split must say why the work was cut and what was checked.
- 2.5 Status, origin, standing orders and priority must take only their known values.
- 2.6 An answered question must have its answer, and an open one none.

## 3. Making tasks

- 3.1 A task's owner must be a role on the roster.
- 3.2 A new root with no page named gets a page of its own with the same title.
- 3.3 Work filed from a task is its child, and waits on it until it is closed.
- 3.4 A split keeps its parent's owner, waits on its parent, and is refused without its why and its checked.
- 3.5 A task must have a body.
- 3.6 Making a task shows the open tasks whose titles are most like it.
- 3.8 A task may name parts of the game only one task may change at a time: the content catalog, the save format,
  the package list. It can't start while another task that names the same part has started and is not yet merged.
  A task that fixes its own review is not held by it.
- 3.7 A task works in the game's repo unless it names the board's own. Work filed from a task works where that task
  does unless it says otherwise; a split always does. A task in the board's repo can't need Unity, and a task that
  has work on a branch can't be moved to the other repo.

## 4. Where a task shows

- 4.1 A task sits under its parent unless it has a page of its own. Moving a task to a page makes it a root there
  with everything under it; moving it back puts it under its parent again. A root can't be moved back.
- 4.2 Standing orders and priority are read up the tree, then from the page. A moved task reads from its new page.
- 4.3 A session's PoE2 work page is the task's work kind if it has one, otherwise what standing orders name: copy or
  design. Run names none.

## 5. Ready, and stages

- 5.1 A task is ready only when it is open, not flagged, has no open question, and everything it waits on is closed.
- 5.2 The ready list is in priority order. Priority never makes a task ready.
- 5.3 A task's stage is worked out when asked for. The store has no place to keep one.

## 6. Changing and ending tasks

- 6.1 Recording a task as done needs an outcome, and outside a session closes it.
- 6.2 A task with an open question can't be recorded as done.
- 6.3 Inside its own session, done records the outcome and what the session declares; it does not close the task.
- 6.4 Waits must not form a ring.
- 6.5 Only an open task can be deferred, only an unstarted one flagged, and a task that is running, in review or
  closed keeps its owner.
- 6.6 Only a task that hasn't started can be reworded. What it said before is kept and can be shown. A flag for
  old wording is cleared; any other flag stays.
- 6.7 Only a task that has never started can have its needs set or cleared: one open again after a run keeps
  them. A start that read its needs before they were set does not start, and a setting that loses to a start is
  refused. A task in the board's repo can't be given Unity.

## 7. George's records

Rules are records of their own, in `rules.md`.

- 7.2 Decisions are numbered in order.
- 7.3 A setting takes only a known name and a value that name allows.
- 7.4 Each setting has a kind, declared in code beside its default, that says which values it takes: one of fixed
  choices; a number in its range, or the one word it may take besides (seats or none); three prices of 0 or more; a
  model of the engine its sessions run on; checks; a folder; a page of the game; a command; or the ledgers. A role's
  own model and effort take the kind of the one for every role, or inherit.
- 7.5 A value its kind does not take is refused, and nothing is written. The refusal says what the setting takes:
  its choices, its range, or why the folder, page, check or command is refused. context_stop must stay above
  context_warn: a change that would break that is refused.
- 7.6 A checks setting takes none, or checks GitHub has reported on its repo, on the last commits of main and on
  recent pull requests, in any order, with commas between; it is kept with ", " between. What GitHub reported is
  kept for some minutes, and one read of a repo is under way at a time: a second caller waits for it. The page and
  `board settings` read both repos at once and wait for them only some seconds; past that they use the names read
  before, however old, while the read goes on. When GitHub can't be read, or has not been read yet, the checks set
  now stay allowed and no other is.
- 7.7 A folder setting takes a folder that exists, given as /path or ~/path and kept as given; the game's, the
  board's and the editor's checkout take only a git checkout, and the editor's may be none. A page of the game is a
  file the game repo has at main, named by its path inside it. A command is one bash can read whose first word, after
  any NAME=value, is a shell builtin or keyword, a program on the PATH, or a file in the game checkout or a /path or
  ~/path that can be run; or it is none. A first word that holds a variable or a $(...), such as $UNITY or
  "$HOME/x", is expanded only when the batch runs it, so it is taken as it is.
- 7.8 A value held that its kind no longer takes (a check renamed in CI, a model dropped from the list) is still
  used as it is, and `board settings` and the page mark it not valid, with what it takes.
- 7.9 `board settings` lists each setting with its kind and what it takes; `board settings <name>` shows its value
  and what it takes.

## 8. Import

- 8.1 An import is one change. Each task keeps the ids it had on the retired boards, and can be looked up by one.
  A page can't be imported twice.
- 8.2 An import with an owner that is not on the roster is refused before anything is written.
