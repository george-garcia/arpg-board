# 0008. A task's stage is worked out from live facts, never stored

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

George asked whether tasks need finer stages (ready, running, being reviewed, landing) and pointed out that a
crashed task would stay "running" with no session behind it. The first draft of the design had the runner flag a
task whose session ended badly, but nothing covered the runner itself dying. A stored stage such as "pushing" is
exactly what goes stale in a crash.

## Decision

The store holds six statuses. One function, `stage_of(task)`, works out the stage the board shows from the status
plus what is alive: who holds the task's lock, the state of CI, the state of the pull request. Every in-between
stage has an owner process that holds a kernel file lock for the task. A watch script on a timer compares status
with live owners: an in-between status with no owner is a crash, and a live session with no output for a set time
is stalled. It alerts George, and for a crash sets the task back to open and flags it.

## Consequences

- No heartbeats, no leases with expiry times, nothing a session has to remember to do.
- A crash is handled the same way whether the session, the runner or the machine went down.
- The board's stage and the store can't disagree, because the stage is not in the store.
- A stalled session is only reported. Stopping it is George's decision.
