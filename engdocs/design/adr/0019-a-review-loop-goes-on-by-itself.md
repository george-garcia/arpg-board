# 0019. A task's review loop goes on by itself

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

A review that sends work back files a fix task. With autopilot off, nothing started it: George had to start every
round by hand. George, 8 Dec 2026, on the first one (t-tgyh): "doesn't that mean the review findings won't get
picked up until I manually start that new task?", and then "yes build both".

## Decision

- A fix task of a task in review starts by itself when a seat and what it needs are free: at once, from the review
  that filed it, or on the next landing pass. It is started as by whoever started the task, so the start that
  began the task began its loop.
- This covers every fix task a task in review gets: review rounds, a batch's "CI fails with this change" and
  "generators fail", and a branch to bring up to date.
- A follow-up for minor points is new work, and waits for a start until autopilot exists.

## Consequences

- A loop is bounded by `review_rounds`, and each session by `task_spend_cap` and `max_turns`.
- A fix task George flags or defers doesn't start, as with any task.
