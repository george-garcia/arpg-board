# 0006. Budgets are numbers enforced by code

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

One Gas City job made about 78 records, 63 of them bookkeeping, and ran sessions of 600,000 tokens. The warning
that should have stopped them only fired between turns.

## Decision

The budgets in the design document, section 8: three sessions; one editor; one batch Unity; warn at 150,000
tokens of context and stop by 200,000; a spend cap per task and per day; five review rounds; no record kinds
beyond the ten; no rule without code. Each is a setting, and each has a test.

## Consequences

- A session over budget is told between tool calls (proved in the spike), and the turn and spend caps stop one
  that ignores the notice.
- The spend caps get their values in Phase 2, from real runs.
