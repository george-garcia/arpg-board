# 0007. Questions are records, answered only on the board

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

George needs the whole question in plain English: the problem, the choices, whether it copies PoE2, the
recommendation and why. Answering must not start work. A session that waits for an answer holds a seat and grows.

## Decision

A question is a record tied to a task. `board ask` checks the question rules and refuses a question that breaks
them; the task becomes asking and the session ends. George answers on the board; `board answer` is a script that
stores the answer and sets the task back to open. The next session gets the question and answer in its first
message. Discord carries the whole question as an alert and takes no replies.

## Consequences

- One way to write an answer.
- No answering from a phone unless the board's page is reachable from it.
- A back-and-forth is a session George opens with `board talk`.
