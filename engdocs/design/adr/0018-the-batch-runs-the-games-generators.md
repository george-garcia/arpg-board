# 0018. The batch runs the game's generators before CI

| | |
|---|---|
| Status | Proposed, 2026-12-08: plan stage B4, which George approved with the plan; the details here are accepted when he merges the pull request that brings it |

## Context

Files the game makes from its own numbers, such as the four balance report pages, are rewritten by every task that
changes a number. Two such tasks in flight clash: 44 of the 226 conflict places counted on 3 Dec 2026 were these
four pages. George decided on 3 Dec 2026 that a task never commits them and the batch makes them, and decision
record 0016 put the rules pages in the same generated commit.

## Decision

- One setting, `game_generate`, names a command in the game repo. A batch that merges at least one pull request
  runs it on the merged result, before pushing, and what it writes goes into the batch's one generated commit with
  the rules pages. The command is the game's, so it changes with the game, inside the batch it runs on.
- It runs in a game checkout the board keeps among the workspaces (`generate`). Unity's Library there stays
  between batches, so only the first run imports the project. Before each run the checkout is moved to the merged
  commit and every file the last run left is removed, so a run sees only the batch.
- The command holds batch Unity, so no session's batch Unity runs beside it. While a session holds it, the batch
  waits for a later pass.
- A command that fails is treated like CI failing: the batch is halved until one pull request fails alone, and that
  one gets a fix task.

## Consequences

- A batch takes as long as the command more before CI starts (about two and a half minutes for the reports). The
  first run in the board's checkout imports the whole project, which is far longer; the command is given 90 minutes.
- The command is `none` until the game's task t-c4kw makes one command that writes the reports for a checkout;
  George sets it with `board settings game_generate "<command>"`.
- If the command fails on main by itself, every pull request is set aside one at a time. Stage E1 (test main alone
  before blaming a pull request) covers this, as it does for CI.
