# The board: design

| | |
|---|---|
| Status | Accepted by George, 7 Dec 2026 |
| Date | 2026-12-07 |
| Decisions behind it | `adr/0001` to `adr/0031` |

Section 11 lists what George decided. `adr/0009` records what building the runner settled.

## 1. Context

The board runs coding agents on the ARPG. It replaces two earlier attempts:

- **The old board** did the job, but grew without a plan. It changed its data model three times in five weeks and
  ended at about 24,000 lines of Python, 90 numbered prose rules and 900 decisions. Rules lived in CLAUDE.md, in
  skills and in decision lines, and contradicted each other.
- **Gas City** could not reliably close a worked task, put a skill in an agent's context, label found work, or
  split work before a session grew too large.

What the old board got right is kept as requirements: a tree of tasks, found work linked to its parent, pages that
group trees, done marked on the task, and edits that are instant because they live in a database.

## 2. Goals

Each goal has a test that passes or fails. Phase verification runs these.

| # | The board must | Test |
|---|---|---|
| G1 | Run every task in a fresh session | Two tasks run one after the other have different session ids and no shared conversation |
| G2 | Put the task's craft skill in context from the first message | A session with the Skill tool denied follows a rule that exists only in its skill file |
| G3 | Close a worked task | After a week of real work, no task is open whose pull request has merged |
| G4 | End every session in one of three ways: done, split, or asking | A session that ends any other way is flagged and George is alerted within 5 minutes |
| G5 | Split work before a session grows too large | A deliberately large task stops near the budget, commits, files its remainder as a child and ends |
| G6 | Link found work to its parent, with an owner | `board file` without a parent or an owner is refused |
| G7 | Start nothing by itself unless George switched it on | With standing orders off on every page, autopilot starts nothing for a day |
| G8 | Ask George in full, and wait without holding a seat | A question refuses to file when it breaks the question rules; its session ends; its answer is in the task's next prompt |
| G9 | Share the machine safely | Of three tasks started together, one needing the editor, one batch Unity and one neither, all run; a second editor task waits |
| G10 | Keep behaviour out of prose | The prose gate fails on a skill that contains a board command |
| G11 | Create no bookkeeping | Every record in the store is one of the twelve kinds in section 4.1. Nothing else exists to filter out |
| G12 | Survive a crash | Killing a session, or the runner that owns it, frees its seat and locks at once; within 5 minutes the task shows as crashed, is back to open and flagged, its workspace is intact, and George is alerted |
| G13 | Show the true stage of every task | For each stage in section 4.5, a task put in that situation shows that stage on the board; no stage is stored |

## 3. Non-goals

- Agents messaging each other, and supervisor agents that watch other agents.
- A workflow engine. A task is one session's work; a review is one script.
- Planning a large job into tasks up front. The tree grows as sessions split and find work.
- More than one machine, or more than one person.
- Chatting with agents from Discord. Discord only alerts.
- Any outside logging service.
- Policing which role may edit which file. A task's owner is the role that does the whole change; the review of
  every pull request and George's merge are the check (`adr/0011`).

## 4. The data model

The store is one Dolt database with our own tables. Every board command is one transaction and one Dolt commit, so
the history shows who changed what. A timer pushes it to GitHub.

### 4.1 Records

| Record | What it is | Main fields |
|---|---|---|
| **task** | One piece of work for one session | id, parent, origin, page, title, body, owner, status, flag, needs, repo (the game's, or the board's own), orders, priority, started by, queued at (George's mark), outcome, branch, pull request |
| **wait** | "This task can't start until that one is closed" | task, waits on |
| **question** | A question to George, tied to a task (`adr/0031`) | id, task, title, body, the proposals it puts to George, state, answer, asked at, answered at |
| **page** | A named group of trees | id, title, orders, priority, position |
| **run** | One session that worked a task | session id, task, kind (work, review, talk), role, started by, start, end, how it ended, peak context, cost; for a work run also its kind of task, the context limits in force, its turns, when it reached each limit, its commits after the warning, the calls refused past the stop, and for the rest of a split what it used before its first commit |
| **finding** | One point from a review | id, review run, task, severity P0 to P3, text, state, the fixing session's answer |
| **decision** | Why something was decided: George's words, the date, the reason | id, date, words, reason |
| **rule** | One rule of the game or of George's direction (`adr/0016`, `adr/0028`) | id, area, code, section, text, why or decision, how it is enforced, applies to, status (proposed, in force, retired, dropped), the task that proposed it, when George accepted it, what it replaces |
| **balance entry** | One entry of the game's balance log: a change to a balance number or a maths page (`adr/0027`) | id, code (BL-&lt;task&gt;), title, date, slug, body, the task that made it |
| **ledger entry** | One row of a PoE2 ledger in the game (`adr/0026`) | ledger, place, name or the line it is about, kind, text, the task that added it |
| **setting** | One configurable value | key, value |
| **event** | The log: one row per command, hook or script action | time, actor, kind, task, details |

### 4.2 The tree

```mermaid
graph TD
  P[Page: Monsters] --> R[Task: Monsters D3b]
  R -->|split| S1[Task: D3b, the 22 mod rows]
  R -->|found| F1[Task: walk grid for hand-made areas]
  S1 -->|review| X1[Task: fix review round 1]
  S1 -->|found| F2[Task: confirm component values]
  P2[Page: Engine clean-up] --> F1m[Task: walk grid, moved here]
```

- Every task except a root has a **parent**, and an **origin** that says why it exists:
  `root` (George or the producer made it), `split` (the rest of its parent's work), `found` (work its parent
  came across), or `review` (fixes for its parent's review).
- A **split** must say why the work was cut and what was checked, as on the old board.
- A **page** groups trees. A new root task gets its own page unless one is named.
- **Moving** a task to another page sets one field, its page. It then shows as a root on that page and its children
  go with it. Its parent link stays as history. Moving it back clears the field. Every reader uses one function,
  `place_of(task)`, so two views can't disagree.
- Ids are short and random (`t-4k2m`). They never encode the parent, so a move never leaves a stale id.

### 4.3 What a task inherits

Standing orders and priority are read **up the tree, then the page**: the task's own value if set, otherwise its
nearest ancestor's, otherwise its page's, otherwise none.

- **Standing orders**: off, run, copy or design. Anything but off lets the tree's tasks start by themselves once ready
  (5.6). Copy and design also decide which PoE2 work page goes into context; run is for work that is neither, such as
  the board's own engineering.
- **Priority line**: P0 (first) to P4. The queue is ordered by it within each kind of start (5.6). Priority never
  makes a task ready.

### 4.4 Status

```mermaid
stateDiagram-v2
  [*] --> open
  open --> running: start
  running --> review: done, with a pull request
  running --> closed: done, nothing to merge
  running --> asking: ask
  running --> open: session ended badly (flagged)
  asking --> open: George answers
  review --> closed: pull request lands
  review --> open: closed without merging (flagged)
  open --> deferred: defer
  deferred --> open: undefer
  closed --> [*]
```

- **Ready** means: open, not flagged, not deferred, no open question, and nothing it waits on is still open. Only
  a ready task can start, by George or by autopilot.
- **Closed** needs an outcome. The database refuses a closed task without one (tested in the store spike).
- A split or found task **waits on its parent** until the parent closes, so nothing starts before the work it
  came from is on main. A review task doesn't wait: it works on its parent's
  branch, and closes with it.
- **Flagged** is a note on an open task, not a status. It says why: "ended badly" (its session ended without
  done, split or ask) or "crashed". Autopilot skips a flagged task until George clears the flag.

### 4.5 Stages

The six statuses are all the store holds. The **stage** the board shows is worked out each time, by one function,
`stage_of(task)`, from the status plus what is alive right now. A stage is never stored, so it can't go stale.

| Stage shown | How it's known |
|---|---|
| Waiting, with the reason | Open, and it waits on a task, has an open question, or is deferred |
| Ready | Open and nothing blocks it |
| Running | Status running, and a live session holds its lock |
| Asking | A question is open |
| Being reviewed | Status review, and a live review session holds its lock |
| Fixes needed | Status review, and a fix task under it is open |
| Waiting for CI | Status review, and CI is still running |
| Waiting for the next batch | Status review, reviewed as it stands, no finding open at a grade its last review sends back (a P2 a later review left open does not hold it) |
| Waiting for your merge | Status review, and it changes a path only George merges (or batches are switched off) |
| Landing | Status review, and it is in the batch CI is testing |
| Done | Closed |
| Closed, not done | A fix task closed because its task's pull request merged before the fix was finished, or without the commit it pushed |
| Closed, not known if done | A fix task closed because its task's pull request merged, when whether the merge took the commit it pushed can't be told |

**Every in-between stage has a live owner.** Running needs a session, being reviewed needs a review session,
landing needs the landing script. Each owner holds a file lock for the task, which the kernel releases when the
process ends, however it ends. So a task whose status says running while nobody holds its lock has crashed.
Nothing inside a session has to check in.

**Problems** are stages too, shown in their own group at the top of the board:

| Problem | How it's known | What the watch script does |
|---|---|---|
| Crashed | Running, being reviewed or landing, with no live owner | Sets a running task back to open and flags it "crashed"; starts nothing; keeps the workspace; alerts George |
| Stalled | A live session with no output for the time in settings (10 minutes to start) | Alerts George. It stops nothing |
| Ended badly | The session exited without done, split or ask | The runner flags it and alerts George (section 5.3) |
| CI stuck | A job has waited for a runner longer than the time in settings | Alerts George |

A crashed task that is started again works in the same workspace, with its commits intact.

## 5. How a task runs

### 5.1 Start

`board start <task>` (the page's Start button runs the same command; so does autopilot):

1. Refuses a task that isn't ready. Otherwise the task joins the queue (section 5.6) and a pass runs at once: it
   starts now if it is the next that can, and otherwise waits its turn, and the command says its place.
2. Takes a seat, and the editor lock or a batch-Unity slot if the task needs one. These are file locks held by the
   runner process. The kernel releases them when the process ends, however it ends, so a crash never leaves one
   taken. This is how the game repo's `Tools/ci/unity_slots.py` already works. The board's batch-Unity lock stops two
   such tasks running together; each Unity launch inside a session still takes the game's own slot, which is what
   protects the machine's memory.
3. Makes the workspace: a git worktree of the game repo on the task's own branch, from fresh main. A review-fix
   task uses its parent's branch instead. An editor task uses the editor's checkout, which the runner clears when the
   session ends: what is uncommitted is saved under the task and put back when it starts again (`adr/0010`).
4. Builds the session's context in code:
   - **System prompt**: the role's one-paragraph identity from the roster, its skill file or files, and the copy or
     design work page if standing orders name one.
   - **First message**: the task (title, body), its answered questions, one line for each ancestor, any review
     findings answered as held by it, the rules in
     force, and a fixed footer naming the three ways to end and the command to file found work.
5. Starts one headless Claude Code session as that role, with the Skill tool denied, in Claude Code's auto mode
   under the board's and the game repo's deny rules, and the budget and stop hooks installed. It is given the
   programs the repo's `.mcp.json` connects. The session takes none of George's personal Claude
   settings, plugins or connected services.

The runner is started in the background as its own systemd unit, so it outlives the terminal that started it.
`board start --here` runs it in the terminal instead.

### 5.2 During the session

| The agent runs | What it does | Refuses when |
|---|---|---|
| `board file` | Files found work as a child of this task | No owner, or no title, or the owner isn't on the roster |
| `board split` | Files the rest of this task's work as a child, and a fix task's answer to each finding | No "why", or no "checked"; as for `board done` otherwise |
| `board ask` | Files a question to George and holds the task, or a child of it | The question breaks the question rules |
| `board done` | Records the outcome, and a fix task's answer to each finding | Uncommitted changes, or no passing check recorded since the last commit; a fix task's finding left unanswered, or held by a task that was not split off from the task reviewed |

The runner follows the session's output and keeps its size up to date. Past the warning budget, the budget hook
tells the agent between tool calls to commit, split and stop. Past the stop budget the same hook refuses every tool
call that isn't a git or board command, so the session can only wrap up. `--max-turns` and `--max-budget-usd` are
the hard stop behind it.

### 5.3 After the session exits

The runner decides how the session ended. A hook only nudges.

| What the runner finds | What it does |
|---|---|
| `board done` ran, the branch has commits | Pushes the branch, opens the pull request, sets the task to review, starts the review |
| `board done` ran, nothing to merge | Closes the task |
| `board ask` ran | Leaves the task asking, alerts George with the whole question |
| `board split` ran and there are commits | As for done: the parent goes to review, the child waits on it |
| None of these | Sets the task back to open, flags it, alerts George |

Then it records the run (how it ended, peak context, cost) and frees the seat.

### 5.4 Review and landing

- Every pull request gets one Codex review (Neon when the setting says so). The review script gives the reviewer
  the diff, the task and the recorded check results, and requires its report in a fixed form.
- Each finding is graded P0 to P3 and stored. The existing severity check carries over.
- If any P0, P1 or P2 is open, the script files **one fix task for that review round**, listing the findings, as a
  child with origin `review`. A re-review sends back
  only P0 and P1. A P2 still open stays open on the task: it does not hold the pull request, every later round reads
  it again and can resolve it, and what is still open when the pull request merges goes to the one follow-up the
  merge files (`adr/0025`). After the number of rounds in settings no more fix tasks are filed and the task shows
  its review as stuck (`adr/0014`).
- The reviewer grades by the input the people and sessions who use the change would write, and is shown what the
  task split off, which is no finding of it. A fixing session answers each finding by its id: fixed, does not
  apply, or held by a task split off from the one reviewed, which the board's code settles by moving the finding
  there. The reviewer reads each answer beside its finding and judges the rest (`adr/0020`).
- A fixing session is given each earlier round of the same review: what it sent back, what the review after it said
  of each finding, and what that round's fix said it did. Each round's session is new; this is what it carries over
  (`adr/0024`).
- **Landing.** Reviewed pull requests land in batches (`adr/0015`): the board merges them onto main's latest commit,
  CI tests that one commit, and main moves to exactly it. A batch takes every reviewed pull request, George's own
  included, unless settings say otherwise. A pull request that touches a path on the approval list always waits for
  George.
- **Closing.** A timer checks open pull requests. When one has merged, by the board or by George, its task is
  closed with its outcome and its workspace is tidied.
- **The board's own code.** When the board repo's main moves, the same timer's next pass fast-forwards the checkout
  the services run from, runs `board migrate` from the new code and restarts the page if the code changed and the
  migration worked. It waits while a session or a `board talk` runs, and leaves a checkout George is working in as it
  is, saying why. An action whose pass was cut off before its event has the event written by the next pass, before
  it moves the checkout on (`adr/0021`, `adr/0022`).

### 5.5 Questions

1. The session runs `board ask` with a title and a body. The command checks the question rules: the title is one
   plain question; the body has the problem, the choices, copied from PoE2 or our own design, the recommendation
   and why, what changes if George changes his mind later, and what waits. A question may put proposals waiting for
   George to him (`--proposal`), and must put any its References line names (`adr/0031`).
2. The task, or a child holding only the part that waits, becomes asking. The session ends and frees its seat.
3. Discord alerts George with the whole question.
4. George answers on the board. `board answer` stores the answer on the question and sets the task back to open.
   The task goes back to the queue at its head, after a review's fixes, only while George's mark is on it or its
   standing orders are on; one he started by hand with no mark waits for him. The command runs a pass (`adr/0027`,
   `adr/0030`). The answer decides each proposal the question puts to him: accepted, refused or left
   waiting, every one chosen or nothing is written (`adr/0031`).
5. The task's next session gets the question and answer in its first message, with how each proposal it put stands.

For a conversation, `board talk <task>` opens an ordinary interactive session as the task's role, with the task
and its open question in context.

### 5.6 The queue and autopilot

Standing orders, the queue and autopilot are three features, each doing one job, with one ordering worked out live in
every pass (`adr/0030`, which replaced `adr/0023`'s queue):

- **Standing orders** say where work runs by itself: off, run, copy or design, on a page or a tree (4.3). Anything but
  off lets the scope's tasks start by themselves as soon as they are ready, tasks that become ready later included.
- **The queue** is George's picks: a mark on a task (`board queue`, or `board start` on a full board), ready or not.
  A marked task waits and starts once it is ready. The mark stays until the task closes or George takes it off, and a
  split's rest and a review's fix carry it. Nothing else writes into it.
- **Autopilot** is the run switch and the spend guard for what standing orders start: the autopilot setting and the
  day's spend cap (`day_spend_cap`, in dollars, against the cost recorded for the runs that ended since midnight;
  none, the default, sets no cap). George's picks and review fixes start whatever it says. The usage stop halts
  everything (5.6a).

Two limits, kept apart. Seats limit the sessions running at once; a review holds none. The
work-in-progress limit, a setting that is the number of seats unless George sets one, caps the tasks in flight:
running or in review, through fixes, batch and landing, or waiting for its push; a task whose session has not yet
ended counts however its status has moved. Two waits on George hold no place (`adr/0027`): a task whose session asked
and exited, and a pull request waiting only for his merge; a fix sent back to the second makes it count again. The limit holds every start, in the
queue or in a terminal, but one: a P0 may start over it while a seat is free and nothing is over it yet.

**The queue is worked out live**, never stored as a list (`Board.queue`): the fixes of tasks in review; the tasks
George marked; the tasks whose session was stopped for usage, as whoever started them; and the ready tasks under
standing orders that are not off. Its order: the fixes, oldest first; then the tasks answered, by when the answer
came; then by priority line, George's picks before what standing orders start within a line, then the oldest. A task
that asked and was answered goes back only through the queue or standing orders: one George started by hand with no
mark waits for him. A task whose needs are busy, an area among them, is passed over, and the next one starts. The
runner a pass starts claims a task George marked only while the mark is still on it, and one standing orders started,
whoever it starts as, only while they and the autopilot setting still let it. A task started before starts again as
whoever started it, so nothing that brings it back makes George's start autopilot's, which a batch merges.

**One pass** starts tasks from it, while a seat is free and the limit allows, working the queue out afresh before
each start; a fix is part of its task's flight. Autopilot's timer runs it, as do the review that files a fix, the
landing pass, `board start`, `board queue`, `board orders` and `board answer`. A pass first ends any run whose
runner is gone, as `board watch` does, so a dead runner holds no place in flight. It ends a run only while it holds
the run's task lock, and as the store has it then, so a runner that ended its run normally meanwhile is left as it
ended it. `board unqueue` takes George's marks off and names what stays in the queue: a review's fix, which goes on with its loop, a
task paused for usage, and one its standing orders start; a flag holds each. A task
George owns is never queued. `board autopilot off` sets the autopilot setting off and stops what standing orders
start at once, and `board autopilot on` sets it on again. The pause setting is no setting of its own: it is the
autopilot setting.

### 5.6a The usage stop

Claude Code reports the plan's usage on every session's stream (`rate_limit_event`: each usage window's share used
and when it resets, and whether the plan refused). The board keeps each reading as an event and stops hard at one
setting, `usage_stop` (99% to begin with), so a week ends with its usage spent and nothing is lost when it runs out
(`adr/0026`):

- At the stop, or when the plan refuses, no session starts and every running one is stopped: by its own runner on
  its next reading or within 30 seconds, and by every pass.
- A session stopped so ends as usage, not as a failure: its task keeps its place in flight and in the queue, unflagged,
  and shows as Paused for usage.
- Two minutes after the window resets, one session starts first; the rest follow once a reading shows usage under the
  stop. Each paused task resumes its own conversation (`claude --resume`), told only to carry on; a fresh session in
  the same workspace when Claude Code no longer has it.
- The page shows the usage and the stop in its header, the stop in Needs you while it holds, and a Resume button on a
  paused task. Lowering the setting in Settings stops what runs; raising it lets the queue go on.

### 5.7 The watch script

A script on a timer, every minute, costing no tokens. It runs `stage_of` over every task that isn't closed and
acts on the problems in section 4.5. Each problem is alerted once, and once more as "cleared" when it ends. It is
the only thing that changes a crashed task's status, so a crash is handled the same way whether the session, the
runner or the whole machine went down.

## 6. Roles and skills

- `roster.toml` is the one list of roles: id, status (built, planned), skill files, stand-in. Each role's model and
  effort are settings in the store, which George changes; they start as his defaults on the old board (Opus 5.5 at
  medium, and at high for the roles that make assets).
- A task's owner is a role id. A task for a planned role runs as its stand-in.
- A role's skill reaches the session as a system prompt file. The spike showed this needs no choice by the agent,
  and that Claude Code's own `skills:` setting does not preload for a session's main agent (`adr/0005`).
- The **producer** is one role among the others: the one whose skill is planning and knowing what each role covers.
  It has tasks of its own, run like any role's.
- The roster can give a role's sessions extra board commands. The producer has `new`, `wait`, `unwait`, `move`,
  `owner` and `rewrite`. George's commands can be given to no role.
- `board as <role>` opens an ordinary session of George's own with a role's skill in context and no task.
- Skills live in `skills/<role>/SKILL.md` in this repo, under the prose rules: craft only.

## 7. Interfaces

**Commands** (the page's buttons run these same commands):

| For | Commands |
|---|---|
| Making and arranging work | `new`, `show`, `tree`, `page`, `move`, `owner`, `rewrite`, `repo`, `orders`, `priority`, `defer`, `wait`, `flag` |
| Running work | `start`, `queue`, `unqueue`, `stop`, `talk`, `as`, `status`, `log`, `push`, `autopilot`, `tidy` |
| Inside a session | `file`, `split`, `ask`, `done`, `check` (runs a test command and records the result) |
| George's records | `answer`, `decide`, `rule`, `rules`, `settings` |
| Scripts on timers | `review`, `land`, `watch`, `sync`, `notify` |
| Upkeep | `migrate`, `import`, `docs` |

**Hooks**: two. The budget hook (after each tool call) and the stop hook (a nudge that names the three endings).

**The page**: a local web page at http://127.0.0.1:3313 (`board serve`, the service `arpg-board-page`). Pages and
their trees with each task's stage, finished work folded, a search over every task that goes to where it sits, what needs George (questions with an Answer box and a choice for each proposal one puts to him, problems,
what only he merges), Start and the other buttons, a live log per running task, cost per task and per day, settings.
Each button runs a board command. Moves are applied as they are chosen; staging them is not built yet.

**Built with** Python and one library (PyMySQL, to talk to Dolt).

## 8. Budgets

Every number is a setting, and each is enforced by code.

| Budget | Value | Enforced by |
|---|---|---|
| Sessions at once | 3 | Seats |
| Tasks in flight | as many as the seats | The queue's work-in-progress limit |
| Open Unity Editor | 1 | Editor lock |
| Batch Unity | 1 | `unity_slots.py` |
| Session context, warn | 150,000 tokens | Budget hook |
| Session context, stop | 200,000 tokens | Budget hook, then the turn and spend caps |
| Spend per task | 25 dollars at list prices, to begin with | The session's spend cap |
| Spend per day | none until George sets one: `day_spend_cap` | Autopilot |
| Claude usage | 99% of any usage window: `usage_stop` | The usage stop: no session starts, the running ones stop and resume after the reset |
| Turns per session | 400, to begin with | The session's turn cap |
| Helper sessions per session | 4 | Budget hook |
| Review rounds | 5 | Review script |
| Pull requests in one batch | 4 | Batch queue |
| Session silent before it counts as stalled | 10 minutes | Watch script |
| Crash to alert | 5 minutes at most | Watch script |
| Records that aren't one of the twelve kinds | 0 | The schema has no place for them |
| Rules without enforcing code | 0 | Prose gate |

Measured: a task's session starts at about 16,000 tokens with its skill and task in context (8 Dec 2026).

## 9. One task, start to finish

1. George opens a session, loads the producer and describes Monsters D3b. The producer runs `board new`. The task
   is a root, owner gameplay-engineering, on a new page "Monsters D3b".
2. George sets the page's standing orders to copy and presses Start.
3. The runner takes a seat and a batch-Unity slot, makes the workspace, and starts a session with the
   gameplay-engineering skill and the copy-work page in its system prompt.
4. The session finds that a QA test needs a new assertion. It runs `board file --owner qa`. The new task hangs
   under D3b and waits on it.
5. At 150,000 tokens the budget hook tells the session to wrap up. It commits, runs `board split` with why and
   checked for the remaining mod rows, and ends.
6. The runner sees a split with commits: it pushes, opens the pull request, sets D3b to review and starts the
   Codex review.
7. The review finds one P1. The script files "Fix review round 1" under D3b. George presses Start on it; it works
   on D3b's branch, and the re-review comes back clean.
8. George merges the pull request. Within minutes the timer closes D3b and the fix task with their outcomes, and
   tidies the workspace.
9. The split child and the QA task are now ready. Nothing starts them until George does, or autopilot if the page
   is switched on.

## 10. Alternatives considered

| Alternative | Why not |
|---|---|
| Stay on Gas City | Could not do G2, G3, G5 or G6 reliably; a large, young runtime we can't fix |
| Beads as the store | Changes weekly, carries Gas City's record types, quirks we'd work around (`adr/0002`) |
| SQLite or files in git | No background sync to GitHub; merge clashes return |
| BMAD | Its pack is the build workflow we rejected, with more stages. One idea kept: every goal has a test |
| The Agent SDK instead of the CLI | Its docs point to API-key billing rather than George's login. The CLI passed every spike |
| Sessions in tmux | Interactive screens are what stalled Gas City's sessions |
| Claude Code's `skills:` setting | Spike: it does not preload for a session's main agent |
| Timed leases with heartbeats | File locks give the same outcome with no timers |

## 11. Decided by George

George approved these choices of mine on 7 Dec 2026: filed work waits on its parent; file locks, not timed leases; one fix
task per review round, listing every finding; Python with PyMySQL.

| # | Question | Decision |
|---|---|---|
| Q1 | Where does the store live on GitHub? | Its own private repo |
| Q2 | Which folder does an editor task work in? | A second checkout of the game kept for the editor |
| Q3 | With standing orders off, which PoE2 work page does a hand-started task get? | None. A task can carry a work kind (copy, design) of its own, separate from the autopilot switch |
| Q5 | The sandbox needs a system package (`socat`) | Installed on 8 Dec 2026. The sandbox works (`adr/0012`) and is a setting, off by default: sessions run in auto mode, as on the old board (`adr/0013`) |
| Q6 | Which paths always wait for George's merge? | ProjectSettings, Packages, `.github`, and this board's own hooks (George, 8 Dec 2026: hooks wait for his merge, settings do not) |
| Q7 | Do the old studio's 858 decisions get imported? | No. The 14 from this month are; more tasks and pages are imported later, a page at a time |
| Q4 | Is the judge a role on the roster? | No. On the old studio it was never a skill and never owned a task: one read-only agent, started fresh by the session doing the work, given only the rubric, the captures and the last verdict, and kept blind to the author's notes. Here it is a command, `board judge`, that starts a fresh read-only session with a rubric and files and records the score on the run. Built when the first art task needs it |

## 12. Migration

- From the Gas City export in `migration/gascity-export/`: 11 open tasks and 14 decisions. Each open task is
  shown to George before import; nothing is imported unasked.
- The five skills in `arpg-studio/skills/` move to this repo's `skills/`. The older built skills (producer,
  lighting, environment art, imagegen) are carried over one at a time, each as a task, stripped of anything that
  tells an agent what to do with a task.
- `Docs/Direction.md` in the game repo becomes rule records, each one confirmed by George.
- arpg-studio and its store stay on disk as archives.
