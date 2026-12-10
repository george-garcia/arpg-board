# 0027. Waits on George hold no place in flight; an answered task goes first

| | |
|---|---|
| Status | Accepted by George, 2026-12-09 |

## Context

On 9 Dec 2026 the queue held 17 tasks and started none, with every seat free. All three places under the
work-in-progress limit were held: one by a pull request being reviewed, and two by engineering pull requests that
were reviewed and done but waiting for George's merge, because each changed a path only he merges. A merge wait is
out of the board's hands, but the limit counted every task in review until it closed. A question did the same:
since `adr/0023` was built, a task whose session asked and exited kept its place, asking and then answered, until
it started again or closed.

George, 9 Dec 2026: "while it's in a review loop it should take a slot", but a pull request that only asks for his
merge should not; and a question "should follow the same way one does in gas city and should release its spot", then
"fast forward it to the front of the queue unless that is a very expensive operation". In Gas City a question
was a human gate on a bead holding the part that waits; the worker closed its own bead and its session ended, so
nothing held a worker, and the answer was written into the bead for the next session. Gas City had no limit on
work in flight, only a cap on workers.

## Decision

- A task in review whose stage is Waiting for your merge holds no place in flight: reviewed, nothing sent back, its
  own checks not failing, and it changes a path only George merges, or no batch takes it. A fix filed for it from there (a conflict with main,
  failing checks) makes it count again while the fix is open or reviewed. The fix itself needs no place: it goes
  first in the queue and is part of its task's flight, as before.
- Everything else in review keeps its place: being reviewed, waiting for its review, fixes needed, waiting for the
  next batch or in one.
- A task whose session asked and exited holds no place, asking or answered.
- Once answered, a task that has not started since goes back to the queue by itself, as whoever started it (or the
  nearest task above it that was started, or George), at the queue's head after a review's fixes, by when it was
  answered, whatever its priority line. It is an ordering rule only: no new record, no new field. One autopilot
  started goes back only while its standing orders are on. `board unqueue` and switching orders off keep it out,
  as they keep out a fix. `board answer` runs a pass, so it starts at once when a place and a seat are free.
- The answered task starts a fresh session with the question and answer in its first message, as before. Resuming
  the session that asked was not chosen: hours later its conversation is no longer cached, so carrying it on reads it
  all again at full price, and it may be large.

## Consequences

- `board status` says how many pull requests wait for George's merge and hold no place; the queue marks a task that
  is there because George answered it.
- When this was built, no open task had an answer it had not started since, so nothing joined the queue by itself
  on the first pass.
- With batches switched off every reviewed pull request waits for George's merge, so none holds a place; open pull
  requests are then limited by George's merging, not by the limit.
- A task stopped for usage still keeps its place: it was working, not waiting on George.
- A pull request whose review is stuck, or whose checks failed past the `ci_fixes` setting, also waits on George but
  still holds its place; changing that is a separate decision.
