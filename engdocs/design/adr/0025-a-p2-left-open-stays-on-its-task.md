# 0025. A P2 left open by a later review stays on its task

| | |
|---|---|
| Status | Proposed, 2026-12-09, approved by George on task t-r5pc |
| Replaces | Item 2 of `0014`, for findings at P2 |

## Context

- Item 2 of `0014` carried the retired studio's severity rule over: from the second review on, a P2 finding still
  open was filed at once as a follow-up task and marked accepted. No later round was shown it again, because a round
  is given only the findings still open.
- Later rounds go on changing the same code, so such a follow-up describes code that is no longer there. On game
  pull request 1244, five follow-ups (t-7w49, t-x8up, t-uex4, t-kyh9, t-zzdq) held 13 findings, every one fixed in
  the version that merged, each with line numbers from a draft.
- The merge already files one follow-up for whatever is still open when the pull request merges (reviews 3.13).

## Decision

- A later review still sends back only P0 and P1. A P2 still open after it stays open on its task.
- It holds nothing: a batch takes the pull request with it open, and the task's stage does not show it as held or
  stuck. What holds a pull request is an open finding at a grade its last review sends back (`reviews.holding`);
  what a round is given is every open finding at P0 to P2 (`reviews.still_open`).
- Every later round is given it and can report it resolved.
- No follow-up is filed while the review is under way. What is still open when the pull request merges goes to the
  merge's one follow-up.

## Consequences

- A follow-up for minor points is filed once, at the merge, against the code that merged, and holds every finding open
  when the task closes (reviews 3.13): what the last review read as still open, and any finding a review resolved
  by reading a commit that is not in what merged, which is open again when the task closes.
- Every later round's prompt lists the P2s left open, so a long review reads a little more.
- Findings an older review already moved to a follow-up stay where they are.
