# 0003. One home for each kind of statement

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

On the old board, CLAUDE.md, skills and decision lines all told agents what to do and contradicted each other. In
Gas City, workflow rules written into prompts were not followed. Gas City's own documents give each thing one
home: the agent is who, the bead is what, the formula is how, and a gate that controls execution lives in a check,
not a prompt.

## Decision

`docs/reference/specs/prose.md` is the rule. In short: who an agent is lives in its prompt; how a craft is done
lives in its skill; what a piece of work is lives in the task; how work moves lives only in code; George's rules
and decisions are records in the store; anything several sessions may write is a record, not a file.

## Consequences

- A gate (`checks/prose_gate`) is the first code written in Phase 1.
- Existing skills are checked against it when they are carried over.
- The words an agent needs about board commands come only from messages the board's code emits.
