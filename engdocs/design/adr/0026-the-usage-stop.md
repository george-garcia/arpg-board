# 0026. A hard usage stop: everything stops, and each task resumes its own session after the reset

| | |
|---|---|
| Status | Accepted by George, 2026-12-09 |

## Context

George, 9 Dec 2026: his week should not end with usage left, so the board runs until the plan's usage is spent, and
running out must be handled gracefully. Until then a session the plan refused ended badly, its task was flagged,
and the queue started the next task, which was refused too: the whole queue was flagged within minutes, and each
task had to be unflagged by hand after the reset. He asked for no pacing ("I don't want a slow burn"): one hard
limit in settings, such as 99%, at which the queue stops and the running tasks stop, and everything working from the
page, commands only as backups.

## Research

- Claude Code reports usage on each session's stream as `rate_limit_event` (status allowed, allowed_warning or
  rejected; each window's utilization and resetsAt). Its own wait at a limit is not offered to `-p` runs, so the
  board must do it. A refusal shows in the result (`api_error` usage_limit_reached, status 429; its subtype can
  say success) and, in one reported case, only in the conversation's transcript.
- Orchestrators that handle it (Gas City, Gas Town, and smaller queue tools) agree: read structured signals, never
  text; stop every worker, since the limit is the account's; a stop is not a failure and counts no attempt (Gas
  City's issue 1400 was this board's cascade); resume the same conversation by its session id; check access before
  the rest resume. None of them knew the reset time as exactly as the stream gives it.
- Outside LLM tools the shape is a job queue's rate limiter that moves the job back to waiting without failing it
  (BullMQ), a pause until a known time (Slurm's begin time, HTTP Retry-After as a date), and a circuit breaker that
  lets one trial through when its wait ends.

## Decision

- One setting, `usage_stop`, a percentage (99 to begin with) or none. The stop holds while the latest reading has
  a window at or over it, or says the plan refused, until two minutes after that window resets (an hour after a
  refusal that names no reset).
- While it holds nothing starts, and every running session is stopped: its runner stops it on its next reading or
  within 30 seconds, and every pass sends each runner the stop. A session stopped so, or refused, ends as usage: its
  task is open, unflagged, keeps its place in flight and in the queue, and shows as Paused for usage.
- After the reset one session starts first; the rest start once a newer reading shows usage under the stop.
- A task paused for usage resumes its own session (`claude --resume` with the run's session id, kept on the run),
  told only to carry on (messages.RESUMED). Without the conversation it starts fresh in the same workspace.
- The page shows the usage and the stop, the stop in Needs you, and Resume on a paused task; the setting is on the
  Settings view. `board status` and `board start` are the backups.

## Consequences

- A resumed session reads its whole conversation again with no cache, once.
- Readings come only from running sessions: a window reset with nothing running is seen when the first session
  after it starts. The usage reported covers all of George's use of the plan, his own sessions too.
- A session stopped mid-turn loses that turn's unfinished work in the conversation; its files stay in the workspace.
