# 0015. Reviewed pull requests land in batches, and main only moves to a commit CI tested

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

George's worry (8 Dec 2026): with one task, one pull request and one merge, ten finished tasks queue behind each
other, every one re-tested on the latest main. He asked whether combining them is possible and wise.

What the records show:

- The old board built exactly this on 30 Nov 2026 (`batch.py`) and ran it until its tools were deleted on 6 Dec.
  Before it, the Unity job ran 219 times for 95 pull requests, and two pull requests that each passed alone broke
  main together. With it, a batch of up to four took a median 15.4 minutes of Unity time.
- The game's ruleset on main requires "Core rules (.NET)" and "All suites (Unity EditMode and PlayMode)" on a branch
  that is up to date. So merging by hand means bringing every pull request up to date and re-running about 17
  minutes of Unity each time main moves.
- GitHub's own merge queue is not available to a private repo on a personal account.
- A conflict does not cascade: each task's branch is cut from main, so one that conflicts affects no other.

## Decision

1. **The board lands reviewed pull requests in batches**, the way Bors does and the old board did. It merges them
   onto main's latest commit with `git merge-tree` and `git commit-tree` (no checkout, no session), one merge commit
   each, pushes the result as `batch/<stamp>` with a pull request of its own, and CI tests that commit once.
2. **When every required check has passed on that commit, the board moves main to exactly that commit** by a plain
   push (never a forced one). GitHub then shows every member pull request as merged. George approved this exception
   to "never push to main" for the board's batch, as he did for the old queue.
3. **A batch takes every reviewed pull request, George's own included** (George, 8 Dec 2026: "the batch merge picks
   up any and every PR right? so that would include my tasks"). This replaces his 7 Dec decision that only
   autopilot-started work is merged by the board. `board settings batch_takes autopilot` puts the old rule back, and
   `board settings batch off` stops the board landing anything.
4. **Reviewed means its last review read the branch as it stands.** A branch that changed after its review waits
   for the next review.
5. **Still only George's:** a pull request that changes ProjectSettings, Packages, `.github` or the board's own hooks
   and settings never goes into a batch.
6. **A member that will not merge is left out**, and the rest go on. One that conflicts with main gets a task.
7. **A failing batch** is run once more, then split in half until one pull request fails alone. That one gets a fix
   task and is left out until its branch changes.
8. **No checks listed is not a pass.** GitHub lists none for the first moments after a push. Each repo's required
   checks are named in settings (`game_checks`, `board_checks`), and a batch is green only when each has passed.
9. **The batch needs no change to the game's CI to work.** Because the batch has a pull request, today's workflows
   test it. Running the Unity suites only on batches, and making the balance reports once per batch, are filed as
   tasks in the game repo.

## Not carried over from the old queue, yet

- Testing main alone before blaming a pull request (the old queue found about half of failed runs were not the
  pull request's doing), and telling a runner fault or a known flaky test from a real failure.
- Batches of their own for changes Unity never reads.

## Checked

The tests run the queue against a real git repo standing in for GitHub's side, with a stand-in for the `gh`
command: a batch of two lands as the exact tested commit; an unreviewed or held pull request is left out; a member
that clashes is left out; a failing batch is rerun, halved and the culprit set aside; a batch is rebuilt when main
or a member moves.

Not tried on GitHub itself: the push to main under the real ruleset, CI on a real batch pull request, and rerunning
failed jobs. The first real batch is that trial.

## Consequences

- George no longer merges task pull requests by hand, unless he switches the setting.
- A bad change that passes review and CI reaches main without his eyes on it. The review is posted on each pull
  request, and the batch's own pull request lists what it carried.
