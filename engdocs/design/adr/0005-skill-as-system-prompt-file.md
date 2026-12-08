# 0005. A role's skill is loaded as a system prompt file, and the Skill tool is denied

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

In Gas City no worker ever loaded a craft skill: skills were offered and the agent chose not to. A skill only
counts when its text is in the agent's context.

## Decision

The runner starts each session with the role's skill file or files given as a system prompt file
(`--append-system-prompt-file`), kept outside the workspace. The Skill tool is denied for task sessions.

## Spike results (7 Dec 2026)

Two made-up rules were used: one only in a system prompt file, one only in a skill named in the agent's
`skills:` setting.

| Run | System prompt file rule followed | `skills:` rule followed |
|---|---|---|
| Both present, Skill tool allowed | Yes, with no tool call | Yes, but only because the agent chose to call the Skill tool |
| Both present, Skill tool denied, file outside the workspace | Yes | No |
| `skills:` only, Skill tool denied | not applicable | No |

So `skills:` does not preload for a session's main agent, and the system prompt file needs no choice by the agent.
Our skills are 9,000 to 14,000 characters; a session-start hook is capped at 10,000, which rules that route out.

## Consequences

- One role, its skills, in context from the first message, every time.
- Denying the Skill tool also saves about 7,000 tokens per session.
- A task that needs two crafts is two tasks, or a role whose roster entry lists two skill files.
