---
title: Commands
description: Every board command. Generated from the commands themselves by board docs; never edited by hand.
---

## board new

Make a task: a root on a page (a new page if none is named), or under a parent.

```
board new [-h] --title TITLE --owner OWNER [--body-file FILE]
                 [--body BODY] [--page PAGE] [--parent PARENT]
                 [--work {copy,design}]
                 [--needs {editor,batch-unity,catalog,saves,packages}]
                 [--repo {game,board}]
```

| Argument | What it is |
|---|---|
| `--owner` | the role it belongs to |
| `--body-file` | the task's body, from a file ('-' reads standard input) |
| `--body` | the task's body, given here |
| `--page` | the page a root goes on |
| `--parent` | the task it goes under |
| `--work` | which PoE2 work page its sessions get |
| `--needs` | something the task must have alone: the open Editor or a batch Unity run while its session runs; the content catalog, the save format or the package list until its pull request is merged |
| `--repo` | the repo its sessions work in: the game's (the usual one), or the board's own for the board's code and the skills |

## board file

Inside a session: file work you came across, under this session's task. It waits until that task is closed.

```
board file [-h] --title TITLE --owner OWNER [--body-file FILE]
                  [--body BODY] [--from TASK]
                  [--needs {editor,batch-unity,catalog,saves,packages}]
                  [--repo {game,board}]
```

| Argument | What it is |
|---|---|
| `--owner` | the role the found work belongs to |
| `--body-file` | the task's body, from a file ('-' reads standard input) |
| `--body` | the task's body, given here |
| `--from` | the task it was found in, when not inside a session |
| `--needs` | something the task must have alone: the open Editor or a batch Unity run while its session runs; the content catalog, the save format or the package list until its pull request is merged |
| `--repo` | the repo its sessions work in: the game's (the usual one), or the board's own for the board's code and the skills |

## board split

Inside a session: file the rest of this task's work as a child with the same owner.

```
board split [-h] --title TITLE [--body-file FILE] [--body BODY]
                   --why WHY --checked CHECKED [--from TASK]
                   [--needs {editor,batch-unity,catalog,saves,packages}]
                   [--answer ANSWER]
```

| Argument | What it is |
|---|---|
| `--body-file` | the task's body, from a file ('-' reads standard input) |
| `--body` | the task's body, given here |
| `--why` | why the work is cut here |
| `--checked` | what was checked before cutting |
| `--from` | the task being split, when not inside a session |
| `--needs` | something the task must have alone: the open Editor or a batch Unity run while its session runs; the content catalog, the save format or the package list until its pull request is merged |
| `--answer` | for a task fixing a review's findings, one for each finding, as for done |

## board done

Record a task's outcome. Outside a session this closes it.

```
board done [-h] --outcome OUTCOME [--answer ANSWER] [task]
```

| Argument | What it is |
|---|---|
| `--outcome` | what was done, in a sentence or two |
| `--answer` | for a task fixing a review's findings, one for each finding: "<id> fixed", "<id> does not apply: <why>" or "<id> held by <task>", a task split off from the task reviewed |

## board ask

Ask George a question that a task must wait for. The question is checked against his rules.

```
board ask [-h] [--title TITLE] [--body-file FILE] [--body BODY]
                 [--rules] [--proposal RULE]
                 [task]
```

| Argument | What it is |
|---|---|
| `--title` | one plain question ending in '?' |
| `--body-file` | the task's body, from a file ('-' reads standard input) |
| `--body` | the task's body, given here |
| `--rules` | print the question rules and the template |
| `--proposal` | a proposal waiting for George that this question puts to him: his answer accepts, refuses or leaves it (once for each) |

## board answer

George answers a question. The answer is stored, and it accepts, refuses or leaves waiting each proposal the question puts to him. The task goes back to the queue's head, after review fixes, while his mark is on it or its standing orders are on; otherwise it waits for him to start it.

```
board answer [-h] [--text TEXT] [--file FILE] [--accept RULE]
                    [--refuse RULE] [--leave RULE]
                    question
```

| Argument | What it is |
|---|---|
| `--accept` | a proposal the question puts to you that your answer accepts, as worded; 'all' for every one not given otherwise (once for each) |
| `--refuse` | a proposal the question puts to you that your answer refuses, which drops it; 'all' for every one not given otherwise (once for each) |
| `--leave` | a proposal the question puts to you that your answer leaves waiting for you; 'all' for every one not given otherwise (once for each) |

## board questions

List the questions waiting for George.

```
board questions [-h]
```

## board show

Show one task, question, page or decision in full.

```
board show [-h] [--before] id
```

| Argument | What it is |
|---|---|
| `--before` | what a task said before it was last reworded |

## board tree

Show the board: every page's trees, or one page, or one task's tree.

```
board tree [-h] [--all] [id]
```

| Argument | What it is |
|---|---|
| `id` | a page or a task |
| `--all` | unfold the finished parts |

## board ready

List the tasks that could start now, in priority order.

```
board ready [-h]
```

## board page

Make a page, or list the pages.

```
board page [-h] [--title TITLE] [--description DESCRIPTION] {new,list}
```

## board move

Move a task, with everything under it, to another page, or back under its parent.

```
board move [-h] [--page PAGE] [--back] task
```

## board rewrite

Reword a task that hasn't started. What it said before is kept; a flag for old wording is cleared.

```
board rewrite [-h] [--body-file FILE] [--body BODY] [--title TITLE]
                     task
```

| Argument | What it is |
|---|---|
| `--body-file` | the task's body, from a file ('-' reads standard input) |
| `--body` | the task's body, given here |
| `--title` | a new title as well |

## board repo

Set which repo a task's sessions work in: the game's, or the board's own.

```
board repo [-h] task {game,board}
```

## board needs

Set what a task that has never started must have alone, in place of what it needed: the open Editor or a batch Unity run while its session runs; the content catalog, the save format or the package list until its pull request is merged. 'none' clears them.

```
board needs [-h] task need [need ...]
```

| Argument | What it is |
|---|---|
| `need` | any of editor, batch-unity, catalog, saves, packages, or none |

## board as

Open an ordinary session of your own as a role: its skill is in context and no task is attached.

```
board as [-h] [--in {board,game,here}] [--work {copy,design}] role
```

| Argument | What it is |
|---|---|
| `--in` | the folder it opens in: the board's checkout (the usual one), the game's, or this one |
| `--work` | also give it the copy-work or design-work page |

## board owner

Give a task to another role.

```
board owner [-h] task role
```

## board orders

Set standing orders on a page or a task's tree: off, or run, copy or design, each of which lets its tasks start by themselves once ready while autopilot is on; copy and design also give its sessions that kind of work. inherit makes a task read its parent's again.

```
board orders [-h] target {off,run,copy,design,inherit}
```

| Argument | What it is |
|---|---|
| `target` | a page or a task |

## board priority

Set a priority line, 0 (first) to 4, on a page or a task and everything under it.

```
board priority [-h] target value
```

| Argument | What it is |
|---|---|
| `target` | a page or a task |
| `value` | 0 to 4, or none |

## board work

Set which PoE2 work page a task's sessions get, apart from standing orders.

```
board work [-h] task {copy,design,none}
```

## board defer

Put an open task aside until it is undeferred.

```
board defer [-h] task
```

## board undefer

Bring a deferred task back.

```
board undefer [-h] task
```

## board flag

Flag a task with a reason: it can't start until the flag is cleared.

```
board flag [-h] task reason [reason ...]
```

## board unflag

Clear a task's flag.

```
board unflag [-h] task
```

## board wait

Make a task wait until another is closed.

```
board wait [-h] --on ON task
```

## board unwait

Stop a task waiting on another.

```
board unwait [-h] --on ON task
```

## board decide

Record a decision: George's words, the date and the reason.

```
board decide [-h] --title TITLE --words WORDS [--reason REASON]
                    [--on ON]
```

| Argument | What it is |
|---|---|
| `--words` | what George said |
| `--on` | the date, as 2026-12-07 (today if not given) |

## board rule

Add, propose, accept, refuse, retire or show a rule. A rule George adds is in force at once. A rule a session writes, in any area, is a proposal until George accepts its words, as they are or reworded; once accepted, it comes into force at once, or, when its test or what it retires is still in its open task's work, when that task lands.

```
board rule [-h] [--text TEXT] [--area AREA] [--why WHY]
                  [--decision DECISION] [--code CODE] [--section SECTION]
                  [--enforced ENFORCED] [--replaces REPLACES] [--for ROLE]
                  [--task TASK] [--from TASK]
                  {add,propose,accept,refuse,retire,show} [id]
```

| Argument | What it is |
|---|---|
| `id` | the rule (or its code), for accept, refuse, retire and show |
| `--text` | what the rule says: one thing, true or false on its own; for accept, George's own words for it |
| `--area` | the area it belongs to: direction (the default), or one a role reads, such as lighting |
| `--why` | why it holds: its evidence or reason |
| `--decision` | the decision that set it, instead of --why |
| `--code` | a short code, such as LT18 |
| `--section` | the section of its area's page it sits in |
| `--enforced` | how it is enforced: test:<test name>, zone:<zone check> or judged |
| `--replaces` | a rule in force this one replaces |
| `--for` | one role; everyone if not given |
| `--task` | for accept: every proposal of this task |
| `--from` | for propose outside a session: the task it belongs to |

## board rules

List the rules in force, by area and section.

```
board rules [-h] [--for ROLE] [--area AREA] [--proposed] [--check]
```

| Argument | What it is |
|---|---|
| `--for` | the rules one role's sessions are given |
| `--proposed` | the proposals: those waiting for George, and those he accepted whose task has not landed |
| `--check` | check the rules against the game repo's tests |

## board balance

Add, rewrite, show or list the balance log's entries: one for each change to a balance number or a maths page. An entry belongs to its task, and the batch that carries the task writes it into the game's Docs/BalanceLog/; George's own go in the next batch. The board writes the folder once George has imported the game's own entries (import), or begun the log empty where the game has none (begin).

```
board balance [-h] [--title TITLE] [--slug SLUG] [--body-file FILE]
                     [--body BODY] [--on DATE] [--task TASK] [--folder FOLDER]
                     [--take CODE] [--overwrite CODE]
                     {add,rewrite,show,list,import,begin} [code]
```

| Argument | What it is |
|---|---|
| `code` | the entry, as BL-<task>, for rewrite and show |
| `--title` | what changed, in one line |
| `--slug` | a few lower-case words joined by hyphens, for the entry's file name |
| `--body-file` | the entry's body, from a file ('-' reads standard input) |
| `--body` | the entry's body, given here |
| `--on` | the entry's date, as 2026-12-09 (today if not given) |
| `--task` | outside a session: the task it belongs to |
| `--folder` | for import: a folder of BL-*.md entry files, such as the game's Docs/BalanceLog |
| `--take` | for import: where an entry changed on the game's main and on the board both, main's file stands |
| `--overwrite` | for import: where an entry changed on the game's main and on the board both, or main deleted it, the board's entry stands and the next batch writes it |

## board ledger

Add an entry to a PoE2 ledger, for a task. The board names it and writes it into the ledger's page in the game when the task lands; no task edits a ledger's page.

```
board ledger [-h] --kind KIND --text TEXT [--about ABOUT] [--from TASK]
                    {add} ledger
```

| Argument | What it is |
|---|---|
| `ledger` | which ledger: rendering, monsters, zone-generation or player (the setting ledgers) |
| `--kind` | what kind of line it is, in a few words: bug, read PoE2, closed ... |
| `--text` | what it says |
| `--about` | the id of an earlier line this one is about, to close or move it; its row carries that id |
| `--from` | outside a session: the task it belongs to |

## board settings

Show the settings, each with what it takes, or show or change one. Each setting has a kind (a choice, a number, prices, a model, checks, a folder, a game page, a command or the ledgers), and a value its kind does not take is refused. A role's own model or effort is model.<role> or effort.<role>.

```
board settings [-h] [name] [value]
```

| Argument | What it is |
|---|---|
| `name` | a setting: with no value, its value and what it takes |
| `value` | its new value |

## board roster

Show the roster of roles and check it.

```
board roster [-h]
```

## board start

Start a task: one fresh session as its owner's role, in its own workspace. Only a ready task starts. When no seat is free, the work-in-progress limit is reached or what it needs is busy, it is queued and its place is said.

```
board start [-h] [--here] task
```

| Argument | What it is |
|---|---|
| `--here` | run in this terminal until the session ends, instead of in the background |
| `--by` | ==SUPPRESS== |
| `--note` | ==SUPPRESS== |
| `--queued` | ==SUPPRESS== |
| `--orders` | ==SUPPRESS== |

## board stop

Stop a task's session. The task is open again, flagged as stopped, and its workspace is kept.

```
board stop [-h] task
```

## board sizes

Show how close the finished work sessions came to the context limits, by role and by kind of task: how many, the typical and the largest peak, the share that reached context_warn and context_stop, how they ended, and what a split's rest used before its first commit.

```
board sizes [-h] [--days DAYS]
```

| Argument | What it is |
|---|---|
| `--days` | only the sessions started in the last this many days |

## board status

Show what is running: each seat, the Unity Editor and batch Unity, each session's size, and the queue in order.

```
board status [-h]
```

## board log

Print what a task's latest session did.

```
board log [-h] [--follow] [--run RUN] task
```

| Argument | What it is |
|---|---|
| `--follow, -f` | keep printing while the session runs |
| `--run` | an earlier session, by the start of its id |

## board talk

Open an ordinary session to talk about a task, as its owner's role. It changes nothing on the task.

```
board talk [-h] task
```

## board review

Review a task's pull request now. A review starts by itself when work is pushed; this runs one by hand.

```
board review [-h] task
```

## board check

Inside a session: run a test command in the workspace and record how it ended. Work with commits can't be called done without a passing one.

```
board check [-h] ...
```

| Argument | What it is |
|---|---|
| `argv` | the command to run, after -- |

## board land

One pass over the open pull requests: close tasks whose pull request merged, reopen ones closed unmerged, and merge what autopilot started once it is clean.

```
board land [-h]
```

## board tidy

Remove the workspaces of closed tasks whose work is safe on GitHub. Anything else is kept, with the reason.

```
board tidy [-h] [--dry-run]
```

| Argument | What it is |
|---|---|
| `--dry-run` | say what would be removed and remove nothing |

## board push

Push a finished task's branch, open its pull request and start its review, when the runner could not.

```
board push [-h] task
```

## board autopilot

One pass of the queue, worked out live: a review's fixes, then the tasks answered, then by priority line George's picks before what standing orders start. While a seat is free and fewer tasks than the work-in-progress limit are in flight (a P0 may go over it, one at a time), it starts them in that order, passing over one whose needs are busy. Never a task George owns. What standing orders start starts only while autopilot is on and the day's runs have cost less than the day_spend_cap setting; George's picks and review fixes start either way.

```
board autopilot [-h] [{on,off}]
```

| Argument | What it is |
|---|---|
| `switch` | on switches autopilot on, then runs a pass; off switches it off at once and runs none |

## board queue

Mark every open task of a page, or of a task's tree, as one of George's picks, ready or not, in priority order. Each starts once it is ready and its turn comes, and goes on after an answer. A split's rest and a review's fix carry the mark. George's own are never queued.

```
board queue [-h] target
```

| Argument | What it is |
|---|---|
| `target` | a page or a task |

## board unqueue

Take George's mark off every task of a page, or of a task's tree. One already running carries on; what standing orders let start still starts, and a review's fix goes on with its loop.

```
board unqueue [-h] target
```

| Argument | What it is |
|---|---|
| `target` | a page or a task |

## board watch

Find tasks whose session and runner are gone, and set them open and flagged as crashed.

```
board watch [-h]
```

## board serve

Serve the board's page on this machine: every page, task and question, and buttons that run these commands.

```
board serve [-h] [--port PORT]
```

| Argument | What it is |
|---|---|
| `--port` | the port, on 127.0.0.1 (3313 if not given) |

## board migrate

Bring the store's tables up to this code's schema.

```
board migrate [-h]
```

## board import

Import a page built from the retired boards.

```
board import [-h] file
```

## board sync

Push the store to GitHub.

```
board sync [-h]
```

## board init

Make the store's tables in an empty database.

```
board init [-h]
```

## board docs

Print the command reference (docs/reference/cli.md is made from this).

```
board docs [-h]
```
