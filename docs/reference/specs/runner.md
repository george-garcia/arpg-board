---
title: Runner specification
description: How a task's session is started, what it is given and allowed, and what happens to the task when it ends. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-10 |
| Implementation | `board/runner.py`, `board/locks.py`, `board/workspace.py`, `board/context.py`, `board/session.py`, `board/hooks.py`, `board/migrations.py` |
| Design | `engdocs/design/board.md`, sections 4.5 and 5 |

The words "must", "must not" and "may" are normative in this page.

One runner process lives exactly as long as its session. Hooks inside the session only nudge. What happened to the
task is decided by the runner, after the session has exited.

## 1. Starting

- 1.1 Only a ready task can be started, and only when its owner's role, or that role's stand-in, can run sessions.
  A task that stops being ready while its workspace is being made does not start.
- 1.2 A start takes a seat. When every seat is taken the runner's start is refused and nothing is written;
  `board start` puts the task in the queue instead (8.3).
- 1.3 A task that needs the Unity Editor or batch Unity is refused while another session holds it.
- 1.4 A task must not have two sessions at once.
- 1.5 Seats and locks are kernel file locks held by the runner. They are free the moment it ends, however it ends.
- 1.6 Standing orders are off, run, copy or design, read up the tree and then from the page as store 4.2 says.
  Any but off let a task start by itself once it is ready, a task that becomes ready later included: a pass starts it,
  as 8.2 says whom. Autopilot may start a task only when its standing orders are not off; otherwise its start is
  refused and nothing is written. A task that fixes a review is not held by this: it goes on with its task's review
  loop, and a task autopilot started that was paused for usage resumes whatever its orders now (9.4). Orders switched
  off while its workspace is being made refuse the start at its claim, whoever it starts as.
- 1.7 The autopilot setting holds only what standing orders start, whoever it starts as, and a task autopilot started
  resuming after a usage pause: while it is off, a pass starts none of them, and such a start still making its
  workspace is refused at its claim. George's picks (8.4) and review fixes start
  whatever it says. Autopilot starts nothing else and changes nothing else.
- 1.8 Autopilot never starts a task owned by george, whatever its standing orders or its priority. A task whose
  owner changes while its workspace is being made does not start.
- 1.9 A pass of autopilot runs every two minutes on a timer: `service/arpg-board-autopilot.timer` starts the unit
  that runs `board autopilot`.
- 1.10 `board autopilot off` sets the autopilot setting off and starts nothing; from then on what standing orders start
  waits as 1.7 says, a start of it still making its workspace refused. `board autopilot on` sets it on and runs a pass at
  once. `board autopilot` alone runs a pass and leaves the setting as it is.
- 1.11 While the day_spend_cap setting is a number of dollars, autopilot starts nothing standing orders start once
  the runs that ended since this machine's midnight have cost that much or more, recorded as each run's cost; until
  then it starts as 1.7 says. The cap reached while such a start makes its workspace refuses that start at its claim.
  A review's fix, George's picks and his own starts are not held by it. The setting none, the default, sets no cap.

## 2. Workspaces

- 2.1 A task's session works in a folder of its own, on a branch of its own made from fresh main, never in the
  game's main checkout. A task started again works in the same folder, with its commits.
- 2.2 A task that fixes a review works in the folder and on the branch of the task that was reviewed.
- 2.3 A task that needs the Unity Editor works in the editor's checkout, on a branch of its own made from fresh
  main. It is refused when that setting is not set.
- 2.4 Tidy removes the workspace of a closed task, with whatever loose files are left in it: its work is on main,
  or it made none. It keeps a workspace whose task is not closed, and one that holds commits which are not on
  GitHub, and says why.
- 2.5 When an editor task's session ends, however it ends, the runner saves whatever is uncommitted in the
  editor's checkout under that task, resets the checkout, and takes it off the task's branch, before the editor's
  lock is free. Nothing is deleted, and files git ignores are left alone. Tidy removes what was saved once its
  task is closed.
- 2.6 When that task starts again, its saved work is put back as uncommitted changes. Uncommitted work found in
  the checkout at a start, left by a runner that died, is saved under the task whose branch the checkout is on.

- 2.7 A task in the board's repo works in a folder made from the board's checkout, and its pull request goes to
  the board's repo. It may read the board's copy of the game (2.8), and its kind-of-work page is read from the game.
- 2.8 The board keeps its own copy of the game at main, in a folder among the workspaces. A task in the board's repo
  reads the game there, the rule check checks it, and the board's prose hooks run the game's there. Every landing
  pass brings it up to main, holding its lock alone; a hook reading it shares the lock. George's own checkout is
  read for none of these and never moved. Tidy leaves the copy.
- 2.9 Every commit in either repo runs that repo's prose check first, and git refuses the commit while it fails. The
  board puts the pre-commit hook into the repo's git folder, which George's checkout and every workspace share, when
  it makes a workspace. It never overwrites a hook that is not its own, and refuses to start while one is there or
  while core.hooksPath would hide its hook. A session may not commit with the hook skipped. Beside it the board puts
  a post-commit hook that notes each commit a task's session makes (5.8); a post-commit hook of the repo's own is kept
  and run after the board's. Tasks starting side by side put the hooks there one at a time, each written whole.

## 3. The session

- 3.1 The session's system prompt is the role's identity, its skill files and, when the task has a kind of work,
  that work page. It says nothing about the task. The Skill tool is denied. The session may read every role's skill
  and the roster.
- 3.2 The session's first message is the task, the tasks it sits under, George's answers to its questions, the
  rules in force for its role, and the footer that names the three ways to end.
- 3.3 Every session is new. Its id is recorded as a run before it starts.
- 3.4 The runner keeps the session's size where the hooks read it. A helper session's size is not counted as the
  session's.
- 3.5 Past the warning size, the budget hook tells the agent after every tool call to wrap up. Past the stop
  size, it refuses every tool call that is not a git or board command.
- 3.6 The stop hook blocks a stop while the run has declared no ending, three times at most. A hook that can't
  read what it needs says nothing.
- 3.7 A session is started with the turn cap and spend cap in settings, and with its role's model and effort: the
  role's own setting if George set one, otherwise the default for that role, otherwise the one for every role.
- 3.8 Helper sessions past the cap in settings are refused.
- 3.9 With the sandbox setting on, a session's shell commands run inside Claude Code's sandbox, and whatever is not
  allowed is refused. They may write only
  to the workspace, its repo's git folder, temporary folders and the build tools' caches; they may reach only the
  listed package feeds; and they can't be run again outside it. The folders a session may only read can't be
  written. Board commands and the game's Unity launch scripts run outside it. Inside it a shell command of any shape
  may run. A start is refused when the sandbox is on and the programs it needs are missing.

- 3.10 A sandboxed session's git ignores the placeholder files the sandbox shows in its folder. The empty files the
  runner stands in for the sandbox are never counted as uncommitted work, never pushed, and gone when the session
  ends.

- 3.11 With the sandbox setting off, which is the default, a session runs in Claude Code's auto mode: each command is
  judged as it comes, there is no list of allowed programs, and the board's deny list and the repo's own still
  hold. Either way a session is given the programs its repo's `.mcp.json` connects, and no others.

## 4. Inside the session

- 4.1 A session may run only `file`, `split`, `ask`, `done` and the commands that read, and the first four only
  for its own task.
- 4.2 `done` and `split` are refused while the workspace holds changes that are not committed.
- 4.3 A role's sessions may also run the board commands the roster gives that role, on any task. The roster can
  give only `new`, `wait`, `unwait`, `move`, `owner` and `rewrite`: George's commands can be given to no role.

## 5. After the session exits

- 5.1 Done, with commits: the branch is pushed, its pull request is opened, and the task goes to review. What
  happens from there is `reviews.md`.
- 5.2 Done, with nothing to merge: the task is closed.
- 5.3 Asking: the task stays asking, the seat is free, and it holds no place in flight (8.1).
- 5.4 Split: as for done. A task that recorded no outcome gets one that names the split.
- 5.5 Anything else: the task is open again and flagged "ended badly", with the reason.
- 5.6 The run records how it ended, its peak size and its cost. Every lock it held is free.
- 5.7 When the push or the pull request fails, the task is open and flagged "not pushed", and `board push`
  finishes the job: it pushes, opens the pull request and starts the review, as 5.1 does. Every board command
  adds `~/.local/bin`, `~/.dotnet` and `~/.dotnet/tools` to its PATH where they exist, so a runner started from
  the page or a timer finds gh as one started from a terminal does.
- 5.8 A work run records the kind of task it ran (new work, a review fix, the rest of a split, or a follow-up: a
  task filed from another), the warning and stop sizes in force, and its number of turns, a turn being one reply of
  its own session. It records the turn at which it first reached the warning size and how many commits it made from
  that turn on, and the turn at which it first reached the stop size and how many tool calls the budget hook refused
  past it. A commit is one git makes in its workspace and its log of HEAD records as a commit, as the post-commit hook
  sees it made, put to the shell call of its own session whose process made it and so to the reply that asked for
  that call: whatever that call's words or its exit status, whatever other calls run beside it or end while it
  runs, and whether the call's own shell has ended before the commit. A call that only names git commit makes none.
- 5.9 A run of the rest of a split records the context size of the reply that made its first commit: what the
  handoff cost. A run that made no commit records none.
- 5.10 `board sizes` groups the finished work runs by role and by kind of task: how many, the typical and the
  largest peak, the share that reached the warning and the stop, the turns and commits after the warning, the
  refusals, how they ended, and the splits and their handoffs. It names the sizes in force now as now's: a measured
  run reached a size by the sizes it recorded, and a run from before these were recorded reached one when its peak
  reached the size now. A run with neither turns nor a peak is counted as not known and left out of the shares.
  `--days` counts back from now in UTC, as the runs are stamped.

## 6. Stopping and crashes

- 6.1 `board stop` ends the session. The task is open again, flagged "stopped", and its workspace is kept.
- 6.2 A running task with no live runner shows as Crashed, and no session outlives its runner. `board watch`, and
  every pass of the queue, sets a crashed task open and flagged, records its run as crashed, and keeps its
  workspace; so is a task whose question was answered while its session ran, once its runner is gone. Each ends a
  run only while it holds the run's task lock, reading the run and its task again then: a run its runner ended
  meanwhile, as asking or any other way, is left as the runner ended it.
- 6.3 A run ended as crashed, by `board watch` or by its runner's own failure, records the peak and the measures of
  5.8 and 5.9 read again from the stream its session left and the counts its hooks kept; when they can't be read, it
  records neither turns nor a peak.

## 7. The schema

- 7.1 `board migrate` brings an older store up to the current schema. A new store is made current. A store at a
  newer schema than the code knows is refused and left as it is.

## 8. The queue

- 8.1 Seats limit how many sessions run at once, and a review holds none. The `wip_limit` setting, the number of
  seats unless George sets a number, limits how many tasks are in flight: started and not yet closed, running or in
  review, which takes in its fixes, its batch and its landing, or done and flagged not pushed, waiting for `board
  push`; a task whose work run has not ended is in flight whatever its status, asking or answered, until the run
  ends. Two waits on George hold no place: a task whose session asked and exited, asking or answered, and a task in
  review whose stage is Waiting for your merge (reviewed, nothing sent back, and the last landing pass saw its pull
  request open at the commit its last review read; and it changes a path only George merges, its own checks not
  failing, or its own checks passed and no batch takes it). Until that is seen it keeps its place. A fix filed for it from there, for a conflict or failing checks, makes it count again while
  the fix is open or reviewed. A task stopped for usage keeps its place (9.4); flagged since (crashed, stopped or by
  George), it holds none. While that many are in flight no new task starts,
  though a seat is free: not from the queue, and not by `board start --here`, which is refused; a task in flight
  already, one stopped for usage, starts again in its own place; the claim that makes a task running counts them again, one claim at a time.
  A run whose runner is gone holds no place: every pass ends it first, as `board watch` does (6.2).
  A fix of a task in flight is part of that task's flight and is not held by it. A task on priority line P0 may start
  while the limit is reached, when a seat is free and nothing in flight is over the limit yet: one at a time over it,
  however the limit was reached.
- 8.2 The queue is worked out live, from the store, in each pass and before each start; it is never kept as a list.
  It holds the fixes of tasks in review; the tasks George marked (8.4), ready or not; the tasks whose session was
  stopped for usage (9.4); and the ready tasks whose standing orders are not off (1.6). A task asking, or one whose
  work run has not ended, is in none, and a task owned by george in none. Its order is: the fixes, oldest first;
  then the tasks that asked and were answered and have not started since, by when each was last answered, whatever
  their priority line; then by priority line read as store 4.2 says, George's picks before what standing orders
  start within a line, then the oldest: his by when he marked them, the others by when they were made. A change of
  priority line, orders or mark applies on the next pass. A pass starts them in that order while a seat is free. One
  that can't start now (it is not ready, or its Unity Editor, batch Unity, folder or area is busy) is passed over,
  and the next one starts. A fix starts as whoever started the task it fixes; George's picks as George; a task
  started before as whoever started it last, whatever brings it back (an answer, a usage pause, a stop or a crash set
  right); one answered and never started as the nearest task above it that was started, else autopilot; the rest of
  what standing orders start as autopilot.
- 8.3 `board start` without `--here` puts George's mark on the task and runs a pass at once. The task starts now when
  it is the next that can; otherwise it stays marked and the command says its place and why it waits. A mark put on
  only for this start is taken off by the claim that starts the task, whichever pass makes it: a task started by hand
  is not one of his picks. `board queue` on a task waiting so makes the mark his. An area another task holds makes it
  wait in the queue, not be refused. The runner a pass starts is told the mark's place and claims a task George marked
  only while the mark is still on it: taken off while its workspace is made, it does not start. `board start` without
  `--here` starts only as George; asked to start as autopilot, it is refused.
- 8.4 `board queue <page|task>` puts George's mark on every open task of the page, or of the task's tree, ready or
  not, in priority order; one not ready waits in the queue, passed over, and starts once it is ready: its wait
  cleared, its flag cleared, undeferred. The mark stays until the task closes or `board unqueue` takes it off, through
  its starts. A split's rest and a review's fix carry the mark of the task they come from; work a session files does
  not. `board unqueue <page|task>` takes the marks off every task of the page or tree that is not closed; what
  standing orders let start still starts, and a review's fix goes on with its loop, as does a task paused for usage:
  the command names each of those still in the queue, and what holds it. A task running, asking or in review it
  names as having lost its mark, not as out of the queue. A task owned by george is never queued: `board queue` on
  one is refused.
- 8.5 A task that asked and was answered and has not started since (one never started asked only when a session
  asked about it, not George himself) is in the queue only while George's mark is on it or its standing orders are
  not off; otherwise it waits for George, ready and not queued. Switching standing orders off takes no mark off:
  George's picks stay, and only what the orders let start leaves the queue; one already running carries on.
- 8.6 One pass starts tasks from the queue, wherever it runs: `board autopilot` on its timer, the review that files
  a fix, the landing pass, `board start`, `board queue`, `board orders` and `board answer`.
- 8.7 `board status` and the page show the queue in order: each task with its priority line, why it is there (the
  task it fixes, queued by george, the standing orders that let it start, paused for usage, and answered), and, when
  it is passed over, why.
- 8.8 A pass that starts a task's runner in the background waits only until that runner holds its seat, not while it
  makes the task's workspace, and goes on to the next free seat. A queued task whose runner is making its workspace
  counts as in flight, and goes on counting while the runner claims it. The pass says such a task is making its workspace and has not started yet; it says a task
  started only once its runner says the session started. A runner that has not said it holds a seat by the launch's
  deadline is said to be not yet known to hold one, not to be making its workspace, and the pass starts nothing more.
  A fix whose runner is making its workspace is part of its task's flight, not a place of its own. `board start`
  waits for its own launch's runner to say it started or was refused, or to end without saying either; another launch
  of the same task, started meanwhile, is not its own, and what that one says is never read as its.

## 9. The usage stop

- 9.1 Each usage reading a session's stream carries (Claude Code's `rate_limit_event`) is kept in the store, unless
  it says the same as the last one kept: each usage window's share used and when it resets, and whether the plan
  refused. The board's latest is each window as last read, with the newest reading's refusal. `board status` and
  the page show it, with the `usage_stop` setting.
- 9.2 The usage stop holds while the latest reading has a window at or over `usage_stop` percent, or says the plan
  refused, until two minutes after that window resets; a refusal that names no reset holds until the reset of the
  window nearest its limit, or for an hour after it was read when no window's reset is ahead; a window at or over the
  stop that names no reset holds for an hour after it was read. A refusal is read from the stream (a rejected reading, or a usage-limit error), from the session's result
  (`api_error` usage_limit_reached), and, when the session ended with neither, from what its own last turn wrote at
  the end of its conversation (a resumed session's earlier runs wrote none of it); a refusal that names no window keeps the windows last read. Every refusal is kept,
  even one that says the same as the last. A 429 alone is a throttle
  Claude Code retries, not a refusal. With `usage_stop` none only a refusal stops it.
- 9.3 While the usage stop holds no session starts: no pass starts one, `board start --here` is refused, saying
  why, and a start whose workspace was being made when the stop began is refused at its claim; `board start` queues
  the task and says why it waits; one told of the stop after its claim does not start Claude Code. A board process
  ignores the stop's signal once its session is over, however its start ended. A runner that cannot reach the store
  for a reading carries on with its session. Each pass, and each running session's runner when its
  stream carries a reading or every 30 seconds while it has output, stops every running session, so lowering
  `usage_stop` in Settings stops what runs.
- 9.4 A session stopped by the usage stop, or refused by the plan, ends as usage. Its task is open and not flagged,
  keeps its place in flight, and shows as Paused for usage. Nothing is written into the queue for it: the queue holds
  it while it is so (8.2), and it resumes as whoever started it, whatever its standing orders now; one autopilot
  started only while the autopilot setting lets it (1.7). George's mark, if it has one, stays where it was. The usage stop ends a session as Ctrl-C does, so Claude Code still reports what the run cost. A session that
  declared done, split or ask before it ended ends as it declared; one George stopped ends as stopped.
- 9.5 A task whose last session ended as usage resumes that same session when it starts again, whether from the
  queue, the page's Resume button or `board start`: Claude Code is given `--resume` with that session and the same
  settings, and the first message RESUMED. The run's cost is what the resumed session added: Claude Code's total less the total its
  conversation carried in, which leaves out what an interrupted run spent. When Claude Code no
  longer has the session's conversation, a fresh session starts in the same workspace.
- 9.6 Once the window has reset, one session starts before any other, and `board start --here` is refused, saying
  why, while it runs, and the queue and `board start` say why the rest wait; the rest start once a reading newer than the
  reset shows usage under the stop. A window last read before its reset holds nothing once a newer reading has come.
  The first reading after the reset is kept even when it says the same as the last one kept.
- 9.7 While the usage stop holds, the page's Needs you says so, with when it ends, and, unless the plan refused,
  that raising `usage_stop` in Settings lets work go on.
