# 0033. Each role runs on the engine George picks

| | |
|---|---|
| Status | Proposed, 2026-12-11; accepted when George merges the pull request that brings it |
| Replaces in part | `adr/0001` (Claude Code as the only engine), `adr/0013` (for Codex sessions), `adr/0014` (who reviews), `0026-the-usage-stop` (one stop for all) |

## Context

The board starts every session as headless Claude Code (`adr/0001`). On 11 Dec 2026 two agents made the same
material from the same reference in Houdini Apprentice, PoE2's Keth octagon floor with sand: Claude with the
material-art skill written for the test, and Codex (gpt-6.3-astra at high effort) with none. George judged Codex's work could go into PoE2
unnoticed, and decided that art tasks run on Codex, started by the board as their own sessions.

George, 11 Dec 2026: "we should be able to decide what skill runs on what AI subscription. Maybe that gets picked in
settings?"

What is Claude Code's in the runner today: `board/session.py` builds the command line (with the turn and spend caps
as its flags), Claude Code's settings file, its sandbox and its deny list; `board/hooks.py` reads and answers in
Claude Code's hook form and knows its tool names; `board/runner.py` reads the stream (size, cost, the usage readings
`board/usage.py` keeps), finds the transcript a resume and a refusal need, and recovers a crashed run from the stream it saved;
`board/runlog.py` shows the stream on the page; `board as` and `board talk` start `claude`; a run records no
engine, model or effort, so a resumed session is given the role's settings as they are when it resumes.

What codex-cli 0.177.1 offers, read on 11 Dec 2026: `codex exec --json`, one event a line; instructions given
before the first message (`developer_instructions`, `model_instructions_file`); hooks before and after a tool call
and at a stop (`PreToolUse`, `PostToolUse`, `Stop`), which run only once trusted; `codex exec resume`; command rules (`.rules` files); `--ignore-user-config`. It has no
turn cap or spend cap flag, and reports tokens, not dollars. Its `--json` stream gives the run's tokens once, at
the end; the size after each call and the plan's usage windows (`rate_limits`) are only in the session's file under
Codex's home, which an `--ephemeral` run, as the reviewer is started today, does not write. It compacts before its
window is full (at 258,400 of 272,000 tokens for gpt-6.3-astra). Its automatic reviewer of commands
(`--approve-for-me`) works only inside its own `workspace-write` sandbox.

The GPU, measured on this machine on 11 Dec 2026: inside Codex's `workspace-write` sandbox `/dev/nvidia0` does not
exist, so in the Keth test Karma rendered on the CPU. Inside a bubblewrap sandbox that binds the NVIDIA devices, the
GPU is seen, Houdini starts with its licence, and writes outside the folders bound writable are refused.

## Decision

### 1. Engines, and a role's engine in settings

- The board knows a fixed set of engines, each one module in code: `claude` and `codex` to begin with. An engine
  turns the board's session into its own: its command line; the role's identity and skill given before the first
  message; the first message; its session read into the board's one form (session id, size, turns, tokens, usage
  readings, how it ended), from its stream and, where the stream lacks them, its own session file, which the runner, the page's live log and crash recovery read; where its conversation is
  kept and how it is resumed; the board's two hooks in its own form, their logic staying in `board/hooks.py`; the
  repo's connected programs; and none of George's own settings, memories, skills or connected services.
- What an engine has no flag for, the runner does from the stream. A turn is one reply of the model. A session past
  the turn cap or the spend cap is stopped by the runner and ends as "ended badly", naming the cap, as a Claude
  session that reaches a cap does. The spend cap counts the whole conversation, the runs it resumed included. An
  engine that reports tokens is costed at its prices, a setting.
- An engine is used only with a model whose own compaction comes later than the board's stop size, so the size
  the hooks read is the session's.
- A role's engine is the setting `engine.<role>`; the setting `engine` is the default for a role without its own,
  and starts as `claude`, so nothing changes until George sets one.
- A model and an effort belong to one engine. Each engine has its own default model and effort, and its own efforts;
  today's `model`, `effort` and the art roles' default of high effort become Claude's. When a setting changes the
  engine of a role, its own or the default it follows, the role's own model and effort are cleared in the same
  change, so a role never carries another engine's model. An effort the role's engine does not have is refused when
  it is set.
- A run records its engine, model and effort. A session resumes on all three as they were, whatever the settings say
  by then.
- The settings refuse an engine its module does not mark ready, and a module is marked ready only by the pull
  request whose tests show it passes, with its own stand-in in the tests and once for real, the
  design's goals about a session: G1, G2, G4, G5, G9 and G12. Its module is one of the builders the prose gate lists
  (`docs/reference/specs/prose.md` 2.10): it takes its words from `board/messages.py`.

### 2. The usage stop holds per engine

- Each usage reading names its engine, and the stop (`0026-the-usage-stop`) holds for that engine only: at Claude's
  stop no Claude session starts and the running ones pause, while Codex sessions go on, and the other way round.
  After a reset one session of that engine goes first. Reviews run on Codex spend Codex's plan, and their readings
  count toward its stop.

### 3. A change is never reviewed by an engine that made it

- Each reviewer runs on an engine: `codex` on `codex`, `neon` on `agy`. A commit is made by an engine when a run
  of that engine recorded it; George's own commits, merges of main and the batch's generated commit are made by none.
  A pull request is reviewed by the reviewer the setting names, unless that reviewer's engine made any of its
  commits; then by a reviewer whose engine made none, and the review's comment names the reviewer that read it. When
  no reviewer is left, the review waits and the task is flagged for George; it is never given to the engine that
  made the change.
- A review on an engine under its usage stop waits for the reset, as a session would. A Codex review's usage
  readings are read from its session file like a session's, so it is no longer started `--ephemeral`. `agy` reports none, so a Neon review is held by no stop.

### 4. A Codex session runs inside the board's sandbox, with the GPU

- Codex's own sandbox hides the GPU, and its automatic reviewer of commands works only inside it. So a Codex session
  runs with Codex's sandbox off, inside a sandbox the board makes, always, whatever the `sandbox` setting says.
- Nothing judges each command as Claude Code's auto mode does, so the sandbox holds what the judge would. It holds
  against mistakes and against an agent working its way around a refusal, not against an attacker. Each of these is
  shown by a test that tries to break it, in the pull request that marks Codex ready:
  - **The GPU** is there: its devices are bound.
  - **Writes** reach only the task's own files. The workspace is writable. Commits go into a git folder of the
    session's own that reads the repo's objects without writing them; the runner takes the branch out of it. The
    repo's hooks, config, other branches and main are out of reach.
  - **The board** is reached only through the runner: the store, the page and the board's state folder are out of
    reach, and the session's board commands go to its own runner, outside the sandbox, which runs only the commands
    that session may run, on its own task. A board command's own work outside the session (fetching main to check for
    clashes, taking the board's locks) is done there.
  - **Local services:** none but a named list, which a setting holds: the tools' licence services (Houdini's), the
    name resolver and the runner's channel. Not this user's service sockets or the container socket.
  - **No secrets:** not the credentials of GitHub, ssh or git's credential store. The commit identity is readable.
    Codex runs on a home of the board's own, holding its login and the board's hooks, trusted there, and none of
    George's settings, history or sessions.
  - **The internet** is open, as auto mode leaves it.
  - **Tools' own folders** a task runs (Houdini's, Unity's, their licences and caches) are writable where a setting
    names them, the reason `adr/0013` gave for turning Claude Code's sandbox off. The game's Unity slot lock is
    reached.
  - **It ends** with its runner.
- What the board measures and enforces about a session stays as it is for Claude Code: the hooks nudge and refuse
  past the stop size, the runner decides how the session ended, and both read what the engine records of the
  session. A session could write those records; holding them out of its reach is not required, as it is not today.
- Claude Code sessions in auto mode are held by its judge, not by these. Whether they move inside the same sandbox is
  decided on its own.

## Consequences

- Runs gain engine, model and effort (schema 16). Usage readings name their engine.
- The design's sections 5.1, 5.2, 5.6a, 6, 7 and 8, and the runner spec's sections 3 and 9, say "the role's engine"
  where they say Claude Code when this is built.
- `board sizes` groups runs by engine as well as by role.
- Not decided here: moving the roles, their identities and craft skills out of this repo into the game's, and the
  board's other ties to Unity and the ARPG. That move collides with the game's own `Docs/Prose.md` (its 1.9, 2.7 and
  2.11) and with this repo's `prose.md` section 1, and is decided on its own.
- Not decided here: how a session comes to use the game's own technologies. That is the game's: what it builds, its
  pages, its rules, and the checks that hold them.
