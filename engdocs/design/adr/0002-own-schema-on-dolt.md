# 0002. Our own schema on Dolt, not beads

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

Putting tasks in a database is what made the old board fast: filing, moving and reordering needed no pull request
and decision numbers stopped clashing. That came from Dolt. Beads is a schema and tool over Dolt that changes
weekly, carries Gas City's record types, and has quirks (a moved child keeps an id that names its old parent).

## Decision

One Dolt database with our own tables (design document, section 4). Board commands talk to a local
`dolt sql-server`. Each command is one transaction and one Dolt commit. A timer pushes to GitHub.

## Spike results (7 Dec 2026, Dolt 2.2.0, files in `spikes/dolt-store/`)

| What was tested | Result |
|---|---|
| Schema with rules in it | A task set to closed without an outcome is refused by the database itself |
| Two copies edited at once, different fields of the same task | Merged by themselves: one copy's new title and the other's new status both kept, plus a task filed in one copy |
| Two copies edited at once, the same field | The pull stops and shows both values. One command picks a side |
| Push to GitHub | Pushed to a private GitHub repo in 8 seconds and cloned back with the same rows |

Two things learned:

- In daily use there is one copy, on this machine, and every session writes to it through the server. Merges only
  happen if a second copy is ever edited, so the same-field case should not arise.
- Dolt adds a branch named `__dolt_remote_info__` to the GitHub repo it pushes to. That is why the store should
  have its own repo (design document, Q1).

## Consequences

- The data model is ours and only changes when we change it.
- We write the few commands beads gave us for free (ready list, tree, claim).
- Dolt is one more service to keep running. The installed version (2.2.0) is behind the current one (2.8.0).
