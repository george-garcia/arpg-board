# 0024. A fix is given the review's earlier rounds

| | |
|---|---|
| Status | Proposed, 2026-12-09, on George's word in conversation ("this sounds good to me, go ahead") |

## Context

- t-3pxf (pull request 45) was stuck after 5 rounds. Of its 11 P1 findings, five had one cause: the count of tasks
  in flight is worked out from statuses, and each round found one more state it missed. f-zygn, in round 5, was in
  round 4's own fix.
- Across the board, the 37 P0 and P1 findings of a review after the first sat: 16 on lines a fix changed, 12 within
  15 lines of one, 7 elsewhere in a file a fix changed, 2 in a file no fix touched. Most later findings are holes
  the fixes left or made, not parts of the change the first review missed.
- Each fix session started knowing only its own round's findings. The reviewer was given every fix's outcome; the
  fixer was not.
- Fix sessions had cost $46.71 over 47 runs, against $31.52 for the 22 work sessions they followed. A fix session
  spent 27 to 43% of its cost reading the change before its first edit, at 19k to 65k tokens of context.
- Options weighed, with George on 9 Dec 2026:
  - Resuming the previous session for each round (`claude -p --resume`). Replayed on t-3pxf's four fix sessions'
    token counts, it cost more in every round, even with a warm cache, because the context it carries is paid for on
    every call; resuming the author starts at 173k tokens, past the warning size before work begins.
  - Keeping the reviewer's session (`codex exec resume`). A review takes about a minute, so little is saved, and a
    reviewer holding its earlier opinions is less independent.
  - Reviewing only what changed since the last review. Dropped after George asked whether it would let bugs through:
    it would have missed 9 of the 37 later P1s, which were real.
  - Giving the fixer the earlier rounds, as hosted coding agents carry a pull request's earlier sessions forward.

## Decision

- Every session stays new (`runner 3.3`) and every review reads the whole change.
- A fix task's first message gives each earlier round of the same review that sent work back: the findings it sent,
  what the review after it said of each (resolved or still open, with its one line of why), and what that round's
  fix said it did. A first round's fix is given none.
- A review records what it said of each earlier finding, with its note, in its `review.done` event, so the next
  fix can be given it.

## Consequences

- A fixer sees when its findings share a cause with earlier ones, and what an earlier fix tried that the review then
  found still open.
- Rounds reviewed before this change have no notes recorded; their fixes are given what was sent and what each fix
  said, without what the review after it said.
- Whether this cuts rounds is read from the store: rounds per task and later-round P0 and P1 findings, before and
  after.
