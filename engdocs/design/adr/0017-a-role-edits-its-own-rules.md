# 0017. A role changes its own area's rules directly

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

Decision record 0016 made every change a session makes to a rule a proposal that comes into force when its task
lands. George, 8 Dec 2026: "the lighting skill will be the one primarily edits the lightings column so skills
should be able to edit directly the way they could edit their owns skills and relevant documents in the past."

## Decision

- A session changes the rules of its own role's areas (`rules` in `roster.toml`) directly: `board rule add`
  (with `--replaces` to change one) and `board rule retire` are in force at once. Each change records its task,
  so the change and who made it are in the rule's history.
- A rule in another role's area is still a proposal, which comes into force when the task lands or when George
  accepts it.
- George's direction stays George's alone.

## Consequences

- A rule-only task, such as moving lighting's rules into records, needs nothing from George.
- A change in a role's own area takes effect for every session at once, and reaches the game's pages with the next
  batch. A session whose rule only holds once its code lands can propose instead, so the two arrive together.
- No review reads a rule-only change before it takes effect. Every change is in the rule's history and can be put
  back with `board rule add --replaces`.
