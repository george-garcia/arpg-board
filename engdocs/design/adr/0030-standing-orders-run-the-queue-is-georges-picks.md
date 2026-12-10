# 0030. Standing orders are Off, Run, Copy or Design; the queue is George's picks; each pass works out what starts, live

| | |
|---|---|
| Status | Proposed, 2026-12-10, task t-6mm9; accepted when George merges the pull request that brings it. Replaces `adr/0023`'s queue, and the rule of `adr/0027` that an answered task goes back as whoever started it |

## Context

Standing orders, autopilot and the queue each existed, and did not add up:

- Standing orders were off, copy or design. They bundled "may start by itself" with "this is copy or design work", so
  a page of the board's own engineering could not run by itself without being called copy or design.
- The queue was a stored list (`queued_at`, `queued_by`, `kept_out`). A reconciler, `tasks.keep_queue`, wrote the
  ready tasks of pages under standing orders into it as autopilot's, took them out again when orders went off, and
  kept out what George had taken out. `board queue <page>` was a snapshot of what was ready then: a task ready later
  never joined.
- An answered task went back to the queue by itself as whoever started it, so a task George had started by hand
  restarted after his answer without him.

George locked the design on 10 Dec 2026 (plan `lets-take-a-step-sleepy-moonbeam`). His answers:

- Standing orders are one switch per page or tree: Off / Run / Copy / Design. Run is for work that is neither copy nor
  design, such as the board's own engineering.
- Questions follow Gas City's convention: "They stop, they ask me a question, and they release their spot. once I
  answer the question the task becomes startable again with my question answered. They do not auto start or anything
  like that. autopilot/autoqueueing is the only thing that automatically starts tasks."
- A P0 may start over the work-in-progress limit, never over the seats, at most one at a time.
- The queue stays, as his explicit picks.

## Options considered

| | Complexity | Fit for an unattended week | One-off "run this" and "start when the board is full" |
|---|---|---|---|
| Standing orders alone (no queue) | Least code | Best | Poor: a one-off means switching a tree on, and the switch stays on |
| The queue alone (a stored list fed by policy) | Needs the reconciler, the source of the old bugs | Poor | Good |
| **All three, layered, with one ordering worked out live** | A mark and one function | Good | Good |

Job schedulers (Slurm, Kubernetes, CI queues) and Kanban both keep one scheduler with many ways to submit work, work
out priority every cycle rather than when a job is submitted, and let a pending job wait on its dependencies. Kanban's
expedite class may break the work-in-progress limit, with a limit of one of its own.

## Decision

- **Standing orders** take off, run, copy or design, inherited down the tree with a task's own value winning. Anything
  but off lets the scope's tasks start by themselves once ready, including tasks ready later: waits cleared, a split's
  rest, filed work once its parent closes. Copy and design also give the session that kind of work; run gives none.
- **The queue is George's mark on a task** (`queued_at`), nothing more. Nothing writes standing orders' eligibility
  into it: `keep_queue`, `queued_by` and `kept_out` are gone. A marked task need not be ready: it waits and starts
  once ready. The mark stays until the task closes or George takes it off, so a task he queued goes on after his
  answer. A split's rest and a review's fix carry the mark; filed work does not. `board queue <page|tree>` marks
  every open task there, ready or not. `board start` marks the task and runs a pass; the claim that starts it takes
  that mark off again, whichever pass starts it, for a start by hand is not one of his picks. `board queue` on a task
  waiting so makes the mark his.
- **Each pass works out what may start, live** (`Board.queue`): the fixes of tasks in review; the tasks George
  marked; the tasks whose session was stopped for usage, as whoever started them; and the ready tasks under standing
  orders that are not off. The order: fixes, then answered tasks, then priority line, George's picks before what
  standing orders start within a line, then oldest. A change of priority, orders or marks applies on the next pass.
- **An answered task starts again only through autopilot or the queue**: while standing orders that are on cover it
  (and the autopilot setting is on), or while George's mark is still on it. One he started by hand with no mark, its
  orders off, waits for him. It starts again as whoever started it, so an answer never turns George's start into
  autopilot's, which a batch would merge without him. So does any task started before that standing orders bring
  back, after a stop or a crash set right; and a start standing orders make is held by them and the autopilot setting
  up to its claim, whoever it starts as.
- **A task paused for usage resumes** as whoever started it, whatever its standing orders now: it holds a place in
  flight, so it must not be stranded. One autopilot started waits for the autopilot setting.
- **The autopilot setting pauses what standing orders start, and only that.** George's picks and review fixes start
  while it is off, and the day's spend cap does not hold them either. The usage stop halts everything.
- **P0 is the expedite class**: it may start while the work-in-progress limit is reached, when a seat is free and
  nothing in flight is over the limit yet, so at most one task is ever over it, however the limit was reached.
- A pass runs on George's answer, on `board queue` and on `board orders`, as it does on a fix filed, a landing and
  a start.
- Migration 14 allows run, keeps every existing orders value and George's marks, clears what autopilot queued and the
  marks on fixes (fixes are in the queue by what they are), and drops `queued_by` and `kept_out`.

## Consequences

- No list has to be kept in line with policy, so its bugs go: snapshot membership, leaving and rejoining, the
  `kept_out` cases. A task ready later on a Run page starts with nobody acting.
- `board unqueue` takes marks off only. It cannot hold a review's fix, which goes on with its task's review loop;
  flagging the fix holds it.
- A marked task that is flagged, deferred or waiting shows in the queue, passed over with the reason. Unflagged,
  undeferred or with its wait cleared, it starts by itself.
- Who a task starts as is worked out, not stored: a fix as whoever started its task, George's picks as George, a
  task started before as whoever started it last, the rest of what standing orders start as autopilot. Only
  autopilot's starts merge themselves.
- `board unqueue` can't keep a usage-paused task, or one its standing orders start, from going on; it says so, and
  what holds it.
- Migration 14 puts George's mark back on a task he picked with `board queue` that the old claim unmarked as it
  started, when nothing since took it off, so it goes on after his answer as it now would.
- Migration 14 also clears the marks the old code put back on answered and usage-paused tasks: those were the board's,
  not George's picks.
- Still to build on top of this: the switch on the page (header and task panel), and copy and design direction as
  rules of that kind of work with the page's description.
