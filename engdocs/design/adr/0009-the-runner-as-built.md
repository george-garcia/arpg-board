# 0009. The runner as built: one process per session, a hard stop in a hook, none of George's personal settings

| | |
|---|---|
| Status | Proposed, 2026-12-08 |

## Context

Building the runner (Phase 2) settled five things the design left open or got slightly wrong. Each was tried with
real Claude Code sessions (2.1.339) against a scratch store and a scratch repo.

## Decision

1. **One runner process per session, started as its own systemd unit.** `board start` returns once the session is
   running. The unit outlives the terminal, and stopping it ends the session and everything it started.
   The session is also told by the kernel to end if its runner dies, so none outlives its runner.
2. **The stop size is a hard stop, inside the session.** The budget hook runs before each tool call as well as
   after. Past the stop size it refuses every call that is not a git or board command.
3. **A session takes none of George's personal Claude settings.** It loads the game repo's own settings and the
   file the runner writes: no personal plugins, no connected services, no memory folder. Tools a task has no use
   for (scheduling, remote sessions, workflows, its own worktrees) are denied.
4. **Batch Unity has two layers.** The board's lock stops two tasks that need batch Unity from running together.
   Each Unity launch inside a session still takes the game's own slot (`Tools/ci/unity_slots.py`), which is what
   protects memory, including from a Unity left running. The runner does not hold the game's slot: a session's own
   launches would then wait on it for ever.
5. **Three more commands.** `board log` (read a session), `board push` (finish a push that failed) and
   `board migrate` (bring the store's tables up to the code).

## Trial results (8 Dec 2026)

| What was tried | Result |
|---|---|
| A whole task: make a file, commit, file found work for another role, record done | Ended done in 11 seconds. Branch pushed, pull request opened, task in review, found work filed under it with its owner. Cost about 13 cents at list prices |
| Skill in context with the Skill tool denied | The outcome named the QA skill's bug-report template, which only the skill file mentions |
| Ending with the task still open | The stop hook blocked once; the agent ran `board done`; the task closed |
| Past the warning size | The notice reached the agent after its next tool call |
| Past the stop size | A non-git command was refused; the agent ran `board split` with why and checked, and ended. Parent in review, child waiting on it |
| What the session loaded | 24 built-in tools, no Skill tool, no connected services, none of George's plugins. It started at about 16,000 tokens |
| Start in the background | `board start` returned in 0.3 seconds; `board status` showed the seat, role and size while it ran |
| Killing the runner | Its seat and locks were free at once, the session ended within seconds, the task showed as Crashed |

## Consequences

- The permission list in `board/session.py` is a list of what a session may run. It is not a wall: an allowed
  program such as python3 can do anything. The wall is the sandbox, which needs `socat` installed.
- Inside the sandbox on Linux a command can't reach a service on this machine's localhost, so board commands will
  have to run outside it. That is for when the sandbox is switched on.
- The caps on turns (400) and spend ($25 a session, at list prices) are starting values. They want real runs.
- A crashed task is only shown as crashed until `board watch` runs. Its timer and its alert come in Phase 4; until
  then George runs it by hand.
