# 0014. Reviews and landing as built

| | |
|---|---|
| Status | Proposed, 2026-12-08 |

## Context

The design (section 5.4) says every pull request gets one review, findings are graded P0 to P3, what must be fixed
goes back as one fix task per round, autopilot-started work lands by itself, and George's does not. Building it
settled the following.

## Decision

1. **The reviewer answers in a form, and code decides.** The review script runs `codex exec` read-only in the task's
   folder with a JSON schema for its answer (`agy` when the reviewer setting is neon). The script, not the reviewer,
   works out what is sent back. An answer that does not fit the form changes nothing and shows as "review failed".
2. **The severity rule is the retired studio's.** A first review sends back open findings at P0 to P2. A later
   review sends back only P0 and P1; P2 still open is filed as one follow-up task and no longer holds the pull
   request. P3 never sends work back.
3. **One fix task per round, listing every finding** (George, 7 Dec 2026). It works on the reviewed task's branch.
   When it ends, the reviewed task is reviewed again, and the reviewer is given the findings still open and what the
   author said about them.
4. **Proof of testing is a command, `board check -- <command>`.** The board runs the command itself, so the record is
   true: what ran, how it ended, on which commit. Work with commits can't be recorded as done without a passing check
   on its last commit, and the reviewer is shown the checks.
5. **After the rounds in settings (5), no more fix tasks are filed.** The task shows "review stuck" and waits for
   George. A flag can't say this, because a task in review is not open.
6. **One pass every two minutes** (`board land`, on a timer) closes tasks whose pull request has merged, reopens ones
   closed without merging, and for autopilot-started tasks brings the branch up to date, waits for CI and merges, one
   pull request in a repo at a time. A conflict with main goes back as a task.
7. **Each review is posted on the pull request**, so George reads it where he merges.
8. **What the last pass saw of CI is kept on this machine**, not in the store, and is only used for the stage the
   board shows. It can be up to two minutes old.
9. **The reviewer's craft is the studio's own:** it is pointed at the QA skill's review method.

## Trial (8 Dec 2026, real reviewer and a real fixing session, scratch repo)

| Step | Result |
|---|---|
| A session committed a planted bug (`add` subtracting) with a test that could not catch it, recorded a passing check, and said done | Pushed; pull request opened |
| First review, by Codex | 15 seconds. Two findings, both P1: the bug, and that the recorded check misses it |
| The fix task | One task listing both. A real session fixed both, showed the new test failing against the old code, recorded a check; 9 cents |
| Second review | 16 seconds. Both reported resolved; nothing holds the pull request; the task shows "waiting for your merge" |
| The merge | The next pass closed the task and its fix task and removed the workspace |
| The backup reviewer (Neon) | Answered in the same form in 40 seconds |

Also found: `board done` refused a session whose test run had left a `__pycache__` folder. That is the rule working;
a repo's `.gitignore` has to cover what its tests leave behind.

## Consequences

- A check can be trivial (`board check -- true`). The reviewer sees what was recorded and is told that a check which
  does not test the change is a finding; in the trial it raised exactly that.
- The board's own merges only happen for autopilot-started tasks, and autopilot is not built yet (Phase 2c). Until
  then every pull request waits for George's merge.
- Not tried: a review of a real game pull request, CI states from GitHub, and a real merge by the board. The tests
  use a stand-in for GitHub.
- Codex's and Neon's usage is not counted in a task's cost.
