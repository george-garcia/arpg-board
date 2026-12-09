# 0023. Tasks queue for seats, under a work-in-progress limit

| | |
|---|---|
| Status | Accepted by George, 2026-12-09 |

## Context

George, 9 Dec 2026 (t-3pxf): starting more tasks than there are seats should queue them in line, and a whole page
should be queueable at once, as slinging many beads did in Gas City. Until then `board start` was refused when no
seat was free, and a review's fix task started only when a landing pass found a seat free, with no priority over a
new start that took the seat first.

## Decision

The method is Kanban's work-in-progress limit with a priority queue that finishes work before starting new work, the
same shape as a job scheduler's concurrency limit with queue priority.

- Two limits, kept apart. Seats limit how many sessions run at once; a session holds its seat only while it runs,
  and a review holds none. The `wip_limit` setting, the number of seats by default, caps the tasks in flight:
  running or in review, which takes in fixes, batch and landing. With it equal to the seats, a review's fix always
  finds a seat once it is filed, without seats sitting idle while a review runs.
- One queue, in the store: two fields on the task, when it was queued and by whom (George or autopilot), so the
  store still holds only the ten kinds of record. Its order: the open fix tasks of tasks in review, oldest first;
  then queued tasks by priority line, then by when they were queued. A queued task whose needs are busy is passed
  over, not left blocking the tasks behind it.
- One dispatcher, `runner.dispatch`: autopilot's pass, extended. The timer, a review that files a fix, the landing
  pass, `board start` and `board queue` all run that same pass, one at a time under a lock. `runner.loops` is gone.
- Standing orders keep a page's ready tasks in the queue: each pass and each change of orders queues, as
  autopilot's, every ready task not yet queued. Switching orders off takes those back out. `board queue` is the
  one-off fling for a page or tree, as George's; `board unqueue` takes them out. George's own tasks are never queued.

## Consequences

- An asking task is not in flight: it holds no seat and no place, so questions waiting on George do not stop work.
- `board start --here`, which the background runner itself runs, still starts at once or is refused: it is the
  runner's own start, not a request to the queue.
- A task George queued starts with the autopilot setting off; one autopilot queued waits for it to be on.
- A migration's ADD of a column or constraint already there is now skipped, as a DROP of one already gone was, so a
  migration cut off partway runs again cleanly.
