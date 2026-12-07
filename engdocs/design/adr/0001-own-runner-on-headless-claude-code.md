# 0001. Our own runner, on the Claude Code CLI run headless

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

Gas City's runtime failed in ways we could not fix: spare workers woken for nothing, a missed approval screen,
sleeping sessions that did not wake, a context warning that only fired between turns. The board needs little from
a runtime: one fresh session per task, a few seats, two Unity locks, timers.

## Decision

The board starts each session itself with `claude -p` (no screen), reads its structured output, and decides how
the session ended after it exits. Hooks nudge; the runner is the authority. Gas City is stopped.

## Spike results (7 Dec 2026, Claude Code 2.1.339, files in `spikes/claude-headless/`)

| What was tested | Result |
|---|---|
| Structured output | The stream gives the session id, the context size after every model reply, and at the end the turn count, token use and a cost estimate |
| A notice between tool calls | The budget hook's notice reached the agent after its second tool call. It stopped, ran `board-file` with what remained (10 of 12 files) and ended. 7 seconds |
| The stop nudge | The agent tried to end with its task open. The stop hook blocked once and named the command; the agent ran `board-done` and ended. The runner's own check then read the task as closed |
| Deny by default | With permission mode `dontAsk` and only `ls` allowed, `curl` was refused at once and the session carried on. Nothing waited for a person |
| Speed and size | Each session took 5 to 8 seconds. A session starts at about 27,000 tokens with the Skill tool on and about 20,000 with it denied |

Hook input carries no token count, so the runner writes the reading to a file the hook reads.

## Consequences

- We own a runner of a few hundred lines, and its faults are ours to fix.
- Claude Code's version is pinned; these behaviours are version-gated.
- Sessions are never started with `--bare`, which turns hooks off.
- Costs shown are Claude Code's estimate at list prices, not a bill.
- George cannot attach to a running session. He reads its live log, or opens `board talk`.
