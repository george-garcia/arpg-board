# 0029. A rule George accepts is in force at once, unless it needs its task's unmerged work

| | |
|---|---|
| Status | Proposed, 2026-12-10, task t-42jp; accepted when George merges the pull request that brings it |

## Context

`adr/0028` put an accepted proposal of an open task into force only when its task landed, so that a rule never came
into force before the work and the test that go with it. The review of t-amb9 (round 2) found that this left a rule
George had accepted at the mercy of its task: a judged rule stayed out of force and off the rules pages until the
task closed, and was dropped if its pull request closed unmerged. Its acceptance criteria say George's acceptance puts
the rule in force with the words he accepted.

## Decision

- A proposal George accepts comes into force at once, in the words he accepted, wherever it may on the game's main
  as it stands: its test, if it names one, holds it there, and no test there names a rule it retires under another
  code. This refines `adr/0028`, whose other decisions stand.
- Only a proposal of an open task that may not yet, because what enforces it is in that task's unmerged work, waits
  as accepted and comes into force when its task lands; it is dropped if its pull request closes unmerged.
- What brings a waiting proposal into force (a batch moving main, a task closing with nothing to merge) holds the
  same lock as George's accept and refuse, and reads the proposal as it stands then.

## Consequences

- A rule in force is never dropped by its task's pull request closing.
- A judged proposal accepted while its task is open reaches the game's rules pages in the next batch, ahead of the
  task's own work.
