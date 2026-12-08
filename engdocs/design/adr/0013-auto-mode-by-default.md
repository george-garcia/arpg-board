# 0013. Sessions run in auto mode by default; the sandbox is a setting

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

The sandbox (`adr/0012`) came from general research on agent orchestrators, not from a problem this project has
had. George asked whether it is needed: "We are building a game with this board, that is its purpose", and "our
tasks will be working via mcp and api with other programs too like blender, houdini, and many others".

- The old board ran sessions in Claude Code's auto mode with the game repo's deny rules (97 today: force-pushes,
  pushes to main, `git clean -f`, `rm -r` on the top folders). In five weeks and about 1,970 task records there is
  no incident a sandbox would have stopped.
- The sandbox needed five workarounds on this Ubuntu, and it stands in the way of exactly the tools the art roles
  use: image generation through Codex and Meshy need the network, and Blender, Houdini and Codex write to their own
  folders. Unity already ran outside it.
- What the sandbox does give, and auto mode does not: a shell command can't write outside its workspace, and can't
  send anything anywhere. Tried: in auto mode a session deleted a path under the home folder and made a file there.

## Decision

1. **The `sandbox` setting is off by default.** A session then runs in Claude Code's auto mode, where each command
   is judged as it comes. The board's deny list and the game repo's own still hold. The list of allowed programs is
   gone: it was neither a wall nor harmless, and it tripped real sessions.
2. **The sandbox stays as a setting**, built and tested. `board settings sandbox on` shuts shell commands in, for a
   run George wants confined.
3. **A session is given the programs its repo connects.** If the workspace's repo has a `.mcp.json`, the session
   gets exactly those servers. George's personal connected services are never loaded.
4. **Keys for those programs** go in `~/.config/arpg-board/env`, one `NAME=value` a line. George writes it; the board
   hands it to each runner and never reads or prints it.

## Tried (8 Dec 2026)

| What | Result |
|---|---|
| Auto mode in a headless session | A shell loop ran with no refusal; the judging cost about a fifth of a cent |
| The same session writing outside its folder | Allowed: auto mode is not a wall |

## Consequences

- Nothing but the deny rules and auto mode's judgement stops a mistaken command writing outside its workspace. The
  store is pushed to GitHub every ten minutes and the game is in git, so what can be lost is uncommitted work.
- Not tried: a session using a real connected program. None is set up yet; the first one will be the trial.
- If a task ever runs code that isn't ours, switch the sandbox on for it.
