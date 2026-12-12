---
title: The runner: starting, watching and stopping sessions
description: How a task's session is run on this machine, where its files are, and what to do when one goes wrong.
---

## The page

Open http://127.0.0.1:3313 in a browser on this machine. It runs as the service `arpg-board-page`.

- **Needs you:** open questions with a box to answer each, and beside it a choice (accept, refuse, leave waiting) for
  each rule proposal a question puts to you; tasks in trouble; and pull requests only you merge.
- **A page:** its trees with every task's stage. Click a task for everything about it and its buttons. `/` filters.
- **Running:** the seats, the Unity locks, the batch in CI, and each running session's log, live.
- **Costs, Settings, Activity.**

Every button runs the board command you would type, and shows what it printed in the corner.

## Day to day

```
board ready                 # what could start
board start t-4k2m          # start it in the background; returns when the session is running
board status                # each seat, who holds the Unity Editor and batch Unity, each session's size
board log t-4k2m -f         # read what the session is doing, live
board stop t-4k2m           # end the session; the task is open again and flagged "stopped"
board tidy --dry-run        # which workspaces would be removed, and why the rest are kept
```

`board start t-4k2m --here` runs the session in this terminal until it ends, which is the easiest way to see a
failure.

## Autopilot

Autopilot starts work from the queue on its own. Every two minutes the timer `arpg-board-autopilot` runs
`board autopilot`, one pass of the queue. The queue is worked out afresh in each pass: a review's fixes, the tasks
you queued (`board queue`, or `board start` when the board is full), ready or not, the tasks paused for usage, and
the ready tasks on a page or tree whose standing orders are run, copy or design. While a seat is free and fewer tasks
than the work-in-progress limit are in flight (a P0 may go over it, one at a time), it starts them in order: the
fixes first, then the tasks you answered, then by priority line, yours before what standing orders start, then the
oldest, passing over one whose needs are busy. It never starts a task you own. What you queued starts whatever
autopilot's setting says, and your mark stays on it until it closes, so it goes on after your answer; what standing
orders start, starts only while autopilot is on and the day's spend is under its cap. A task you started by hand
that asks waits for you after your answer, unless you queue it or its standing orders are on.

```
board autopilot on              # switch it on, and run a pass now
board autopilot off             # stop it at once: nothing more of its own starts
board autopilot                 # one pass by hand; on or off stays as it is
board orders <page> run         # its tasks start by themselves once ready; copy or design also give that kind of work
board orders <page> off         # switch it off; what you queued stays queued
board settings day_spend_cap 40 # dollars a day; once the day's runs cost that much it starts nothing till midnight
board settings day_spend_cap none   # no cap, the default
board status                    # the queue, and why a task in it is passed over now
```

The timer is new: copy the units in and reload systemd before you enable it, as an update of the checkout leaves
the copies in `~/.config/systemd/user/` as they were.

```
cp service/arpg-board-autopilot.* ~/.config/systemd/user/ && systemctl --user daemon-reload
systemctl --user enable --now arpg-board-autopilot.timer
```

A pass does not wait while a task's workspace is made: it says the task "is making its workspace", goes on to the
next free seat, and `board status` shows the task running once its session has started.

The day's spend is the cost recorded for every run, of any kind, that ended since midnight by this machine's clock.
A run in progress counts once it ends, so a pass under the cap can start a task that takes the day over it.
A review counts too: its reviewer reports tokens, not dollars, so its cost is those tokens at the prices in the
settings `codex_prices` and `neon_prices`. Set them to what the reviewer's model costs at list prices.

## When usage runs out

The board stops everything at the `usage_stop` setting (99% of any Claude usage window to begin with), and when the
plan refuses. The page's header shows the usage and the stop; while it holds, Needs you says until when.

- Nothing starts, and every running session is stopped within a minute or two. Each of their tasks shows as Paused for
  usage, unflagged, and keeps its place in the queue.
- Two minutes after the window resets, one task starts first; the rest follow once it reports usage under the stop.
  Each paused task resumes its own conversation where it stopped. Nothing is to be done by hand.
- To stop sooner, lower `usage_stop` in Settings: what runs is stopped. To go on past it, raise it, or set it to
  none, when only the plan's own refusal stops the board. A paused task's Resume button starts it now, if the stop no
  longer holds.
- The backups: `board status` shows the same, `board settings usage_stop <percent>` changes it, and
  `board start <task>` resumes a paused task.

## Reviews and merging

Every pull request a task opens is reviewed by Codex as soon as it is pushed. You do nothing to start it.

```
board show t-4k2m           # its findings, each with its grade, and where it stands
board review t-4k2m         # run a review by hand: after a failed one, or when you want another
board land                  # what the two-minute timer runs: closes merged tasks, reopens unmerged ones
board settings reviewer neon    # use the backup reviewer
board settings codex_prices "2 0.10 10"   # dollars per million tokens, input, cached input, output: what a review costs
board settings batch off        # the board lands nothing; you merge every pull request yourself
board settings batch_takes autopilot   # the board lands only what autopilot started
```

| What a task in review shows | What it means | What to do |
|---|---|---|
| Fixes needed | The review sent findings back as one fix task under it, or its branch conflicts with main and a task to bring it up to date was filed | Start that task. It is a new session in the same folder, on the same branch. When it ends, the review runs again by itself |
| Waiting for the next batch | Reviewed, and nothing holds it | Nothing. The next pass puts it in a batch |
| Landing: in a batch CI is testing | The board merged it with the other reviewed pull requests and CI is testing that one commit | Nothing. When CI passes, main moves to that commit and the task closes |
| Waiting for your merge | It changes ProjectSettings, Packages, `.github` or the board's own hooks, or batches are switched off | Read the pull request and merge it yourself. The task closes within two minutes |
| Review failed | The reviewer could not be run or did not answer in the form | `board review <task>` |
| Review stuck after N rounds | Findings are still open after the rounds in settings | Yours to decide: merge anyway, fix it yourself, or `board review <task>` after a change |
| CI failed, Waiting for CI | What GitHub said at the last pass | Look at the pull request's checks |

A session can't call work with commits done until it has run `board check -- <its test command>` and that passed on
the last commit. If its tests leave files behind (a `__pycache__`, say), the repo's `.gitignore` has to cover them.

## Rules

```
board rule add --area lighting --code LT18 --section "Small flames" --text "..." --why "..." --enforced test:WallTorchesStayInTheirBand
board rules --area lighting           # what is in force, by section
board rules --proposed                # what sessions have proposed
board rule accept r-4k2m              # or --task t-4k2m for all of a task's
board rule retire LT18                # a rule by its id or its code
board rules --check                   # rules against the game's tests
```

In a session, a role changes the rules of its own areas the same way, at once; elsewhere it uses `board rule propose`.
A rule you add is in force at once. A session's proposal comes into force when its task's pull request lands. The next
batch writes the pages into the game repo as `Docs/Rules/<area>.md`; when no pull request is waiting, a batch carries
the pages alone.

## What the batch generates

```
board settings game_generate "bash Tools/ci/make_balance_reports.sh"     # or none
```

A batch that merges a pull request runs this command on the merged result, in the board's own game checkout
(`~/dev/arpg-workspaces/generate`), holding batch Unity, and puts what it writes into the batch's generated commit
with the rules pages. The first run imports the whole project there.

## Talking to a role yourself

```
board as game-design               # an ordinary session with the game design skill in context, in the game's folder
board as producer --in board       # the same for the producer, in the board's folder
board talk t-4k2m                  # a session about one task, as its owner's role
```

These are your own sessions: every board command works in them, and nothing is recorded against a task.

## Workspaces after a task is done

Nothing to do. The two-minute pass removes the workspace of every closed task, with whatever loose files a finished
session left in it. A closed task's work is on main, or it made none. The one thing it keeps is a closed task's
folder holding commits that never reached GitHub; `board tidy --dry-run` lists those.

## Where things are

| What | Where |
|---|---|
| A task's workspace | The folder named after the task, under the `workspaces` setting (`~/dev/arpg-workspaces`) |
| A session's files | `~/.local/state/arpg-board/runs/<session id>/`: its system prompt, first message, settings, size and full output |
| Seats and locks | `~/.local/state/arpg-board/locks/`. Never delete these: a lock is free when no process holds it |
| A background runner | A systemd unit named `board-run-<task>-<time>`; `journalctl --user -u 'board-run-*'` shows what it printed |

A session can be opened again to look at with `claude --resume <session id>`, from its workspace.

## When a task is flagged

A flagged task can't start. `board show <task>` says why; `board unflag <task>` clears it.

| Flag | What happened | What to do |
|---|---|---|
| ended badly | The session ended without `board done`, `board split` or `board ask`. The flag says how: stopped by itself, reached the turn cap, reached the spend cap, or exited | Read `board log <task>`. Its commits are in the workspace. Unflag and start it again, or change the task first |
| stopped | George ran `board stop` | Unflag when it should run again |
| crashed | The runner died: killed, or the machine went down | `board watch` set it open. Its workspace is intact. Unflag and start it again |
| not pushed | The work is done and committed, but the push or the pull request failed | Fix what the flag names (GitHub sign-in, network), then `board push <task>` |

## The sandbox

The `sandbox` setting is off by default: a session runs in Claude Code's auto mode, which judges each command, under
the board's deny list and the game repo's own. `board settings sandbox on` shuts a session's shell commands inside
Claude Code's sandbox instead. They can then write only to the workspace, its repo's git folder, `/tmp` and the build
tools' caches, and can reach only the package feeds. Board commands and the game's Unity launch scripts run outside it.

With the sandbox on:

| What you see | Why | What to do |
|---|---|---|
| "the sandbox is on in settings and socat is not installed" | The sandbox needs `bwrap` and `socat` | Install it, or `board settings sandbox off` |
| A session reports `apply-seccomp ... Permission denied` on every command | `sandbox_sockets` was set to `blocked`, and this machine can't run that filter | `board settings sandbox_sockets open` |
| A session can't write a folder a build tool needs, or can't reach a package feed | The sandbox's lists are short on purpose | Add the folder or the name in `board/session.py` (`SANDBOX_WRITABLE`, `SANDBOX_DOMAINS`) |
| "the store is not reachable" from a board command inside a session | It was joined to another command, so it ran inside the sandbox | Nothing: the message tells the session to run it alone |
| Odd new files such as `.bashrc` in a session's `git status` | A placeholder Claude Code's sandbox shows that the board doesn't know yet | Add its name to `SANDBOX_PLACEHOLDERS` in `board/session.py` |

## Other programs: Blender, Houdini and the rest

A session is given the programs its repo's `.mcp.json` connects, and no others. To connect one for every task in
the game, add it to the game repo:

```
cd ~/dev/ARPG && claude mcp add --scope project <name> -- <command and arguments>     # writes .mcp.json; commit it
```

A key or address such a program needs goes in `~/.config/arpg-board/env`, one `NAME=value` a line, and `.mcp.json`
refers to it as `${NAME}`. You write that file yourself; the board passes it to each runner and never reads it.
Your personal connected services (Slack, Drive and so on) are never loaded into a task's session.

## The editor's folder

Editor tasks share one folder, the `editor_checkout` setting, one at a time. The runner clears it when a session
ends: uncommitted work is saved under the task and put back when that task starts again. Nothing is deleted.

```
git -C <editor checkout> for-each-ref refs/board/parked/     # what is saved, and for which task
git -C <editor checkout> show --stat refs/board/parked/t-4k2m
```

`board tidy` removes saved work once its task is closed.

## When something else is wrong

| What you see | Why | What to do |
|---|---|---|
| A task shows as Crashed | Its runner is gone and `board watch` has not run since | Run `board watch` |
| "is queued, 2 of 3: no seat is free" | Every seat has a session | Nothing: it starts when its turn comes. `board status` shows the queue; `board unqueue` takes it out |
| "is queued ...: the work-in-progress limit is reached" | As many tasks as `wip_limit` are running or in review | Land or close one, or raise `wip_limit` in settings |
| "no seat is free" from `board start --here` | Every seat has a session; `--here` does not queue | `board start` without `--here` queues it |
| "the Unity Editor is held by ..." | Another editor task is running | Wait for it or stop it |
| "nobody can work ... yet" | The task's owner is a role with no agent that can run | `board roster`; give the task to another role with `board owner`, or build the role |
| "the store refused this: ... run_ended_as" | The store's tables are older than the code | `board migrate` |
| A session is refused commands it needs | The list of what a session may run is short on purpose | The refused commands are at the end of the session's output; add the program to `board/session.py` |

## Settings the runner reads

`board settings` shows them all, each with what it takes, and refuses a value a setting can't take. Those that matter here: `seats`, `wip_limit`, `context_warn`, `context_stop`, `max_turns`,
`task_spend_cap`, `helper_sessions`, `model`, `effort`, `game_repo`, `workspaces`, `editor_checkout`, `copy_page`,
`design_page`.
