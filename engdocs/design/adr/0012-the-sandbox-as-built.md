# 0012. Sessions run inside Claude Code's sandbox, with four things done around it

| | |
|---|---|
| Status | In force for when the `sandbox` setting is on. Since `adr/0013` it is off by default |

## Context

Until now a session was limited by a list of programs it may run. That list is not a wall (python3 can do anything),
and it tripped real sessions: Claude Code refuses a loop or a pipe whose every part is not on the list, and one
session concluded it could run no commands at all. George installed `socat` so the sandbox could be switched on.

## Decision

With the `sandbox` setting on (the default), a session's shell commands run inside Claude Code's sandbox:

- They may write only to the workspace, its repo's git folder, `/tmp` and the build tools' caches. The folders a
  session may only read (the skills, and the game for a board task) are write-denied.
- They may reach only the package feeds a build restores from. Everything else on the network is refused.
- They can't be run again outside the sandbox.
- Board commands run outside it, because inside it a command can't reach the store on this machine. So do the game's
  Unity launch scripts: Unity needs the display, its licence and its own folders, and has not been tried inside.

Four things had to be done around it, each found by a real trial on this machine (Ubuntu 26.04, Claude Code 2.1.339):

| What went wrong | What the runner does |
|---|---|
| The sandbox would not start at all: its filter that blocks Unix sockets needs a nested user namespace, which Ubuntu's AppArmor limit refuses (`apply-seccomp: write /proc/self/setgroups ... Permission denied`). The documented settings for nested namespaces did not help | Leaves that one filter off (`allowAllUnixSockets`) and instead hides the service sockets a command could do harm through: this user's (`/run/user/<uid>`: the session bus, systemd), Docker's and containerd's (George's account can use Docker, which is as good as root), the system bus, snapd, the screen (`/tmp/.X11-unix`) and the input method's bus. The setting `sandbox_sockets` can be set to `blocked` if the machine is ever changed to allow the filter |
| Claude Code still refused a loop before it reached the sandbox | The board's hook approves a shell command of any shape when the sandbox is on. The sandbox is the limit, so the command's shape need not be |
| Inside the sandbox, each protected file a folder lacks (`.bashrc`, `.mcp.json`, `.vscode` and 19 more) appears as an empty device. Git sees them as new files | The session's git is told to ignore those names, through its environment. Nothing in the repo changes |
| The .NET build reads `.gitmodules` and can't read the sandbox's placeholder for it, so the game's core tests would not build | Where a workspace has no `.gitmodules`, the runner puts an empty one there for the length of the session. It is never counted as work, never pushed, and removed when the session ends |

Also: the runner adds `~/.dotnet` and `~/.local/bin` to a session's PATH where they exist, so a session started by
a timer finds what one started from George's terminal finds.

## Trial results (8 Dec 2026, real sessions, started as systemd units like `board start`)

| Tried inside the sandbox | Result |
|---|---|
| A shell loop piped to `wc` | Ran |
| `touch` a file in the home folder | Refused: read-only file system |
| Fetch https://example.com | Refused by the sandbox's proxy |
| Connect to the session bus | Refused: the folder is hidden |
| Commit in the workspace, then `board done` | Worked; the runner pushed the branch and opened the pull request |
| The game's core tests, `dotnet test Tools/ci/CoreTests.csproj`, in a throwaway clone | 4,191 passed, 0 failed, in 41 seconds |

## Consequences

- The sandbox is weaker here than on a machine where the socket filter runs: a command can still open a Unix socket
  it can see. The ones that matter are hidden (checked from inside a sandbox: each shows as an empty placeholder or an
  empty folder). A service installed later with a socket of its own would need adding to `SOCKETS_HIDDEN` in
  `board/session.py`. Lifting Ubuntu's limit would allow the filter,
  but lifts it for every program on the machine; that is George's decision and needs sudo.
- Unity runs outside the sandbox. A trial of Unity inside it is still to do.
- The list of placeholder names is Claude Code's and may change with its version. A new one would show in a
  session's `git status`.
- Not tried: a build that has to download packages (the trial's were already cached).
