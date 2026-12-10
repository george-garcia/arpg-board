"""How a task's session is started: Claude Code's command line and the settings file it is given.

What a session may do is decided here, in code. Until the sandbox is installed (design document, Q5) this is a list
of what is allowed, with everything else refused without asking anyone. Spec: docs/reference/specs/runner.md, 3.
"""
from __future__ import annotations

import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The board commands a session may run (board/cli.py refuses the rest from inside a session as well).
BOARD_COMMANDS = ("file", "split", "ask", "done", "check", "rule", "show", "tree", "ready", "questions", "rules", "balance", "ledger")

# What no session may do, whatever else lets it through. The game repo's own deny rules are loaded on top of these.
DENY = ("Skill", "Workflow", "CronCreate", "CronDelete", "CronList", "RemoteTrigger", "PushNotification", "ScheduleWakeup",
        "EnterWorktree", "ExitWorktree", "DesignSync",
        "Bash(git push*)", "Bash(git -C * push*)", "Bash(git worktree *)", "Bash(git remote *)", "Bash(git config *)",
        "Bash(gh *)", "Bash(sudo *)", "Bash(curl *)", "Bash(wget *)", "Bash(ssh *)", "Bash(scp *)", "Bash(systemctl *)",
        "Bash(systemd-run *)", "Bash(dolt *)", "Bash(claude *)",
        # git's pre-commit check may not be skipped (runner 2.9)
        "Bash(git commit*--no-verify*)", "Bash(git -C * commit*--no-verify*)", "Bash(git commit* -n*)", "Bash(git -C * commit* -n*)",
        "Bash(git -c *)", "Bash(git -C * -c *)")


# With the sandbox on, shell commands run inside it. These run outside, because they can't work inside: a board command
# has to reach the store on this machine, and Unity needs the display, its licence and its own folders. Each still
# needs a permission rule above to run at all.
OUTSIDE_SANDBOX = ("board *", "bash Tools/ci/run_unity_tests.sh *", "bash Tools/ci/make_balance_reports.sh *", "python3 Tools/ci/unity_slots.py *")
# Folders outside the workspace a sandboxed command may write: temporary files, and the build tools' own caches.
SANDBOX_WRITABLE = ("/tmp", "~/.nuget", "~/.dotnet", "~/.local/share/NuGet", "~/.cache")
# Network names a sandboxed command may reach: the package feeds a build restores from. Nothing else.
SANDBOX_DOMAINS = ("api.nuget.org", "*.nuget.org", "packages.unity.com", "*.unity3d.com", "*.unity.com")


# With the socket filter off, the service sockets a command could do harm through are hidden from it instead: Docker
# and containerd (as good as root), the system bus, snapd, systemd's own, the screen, and the input method's bus.
SOCKETS_HIDDEN = ("/run/docker.sock", "/run/containerd", "/run/dbus", "/run/snapd.socket", "/run/snapd-snap.socket", "/run/systemd/private",
                  "/run/polkit", "/tmp/.X11-unix", "~/.cache/ibus")


def sandbox(folder: str, git_folder: str, read_folders: list[str], sockets_open: bool = True) -> dict:
    """Claude Code's sandbox for one session: its shell commands may write only the workspace, its repo's git folder
    and the folders above, may reach only the network names above, and can't be run again outside it.

    sockets_open: on Ubuntu with its limit on user namespaces, the sandbox's filter that blocks Unix sockets can't
    start and takes the whole sandbox down with it (engdocs/design/adr/0012). So the filter is left off, and the
    folder that holds this user's service sockets (the session bus, systemd) is made unreadable instead."""
    writable = [folder, git_folder] + [p for p in SANDBOX_WRITABLE if os.path.exists(os.path.expanduser(p))]
    out = {"enabled": True, "autoAllowBashIfSandboxed": True, "failIfUnavailable": True, "allowUnsandboxedCommands": False,
           "excludedCommands": list(OUTSIDE_SANDBOX),
           "filesystem": {"allowWrite": writable, "denyWrite": list(read_folders)},
           "network": {"allowedDomains": list(SANDBOX_DOMAINS)}}
    if sockets_open:
        out["network"]["allowAllUnixSockets"] = True
        out["filesystem"]["denyRead"] = ["/run/user/%d" % os.getuid()] + [p for p in SOCKETS_HIDDEN if os.path.exists(os.path.expanduser(p))]
    return out


# Inside the sandbox, Claude Code shows each protected file a folder doesn't have as an empty device, so git sees it
# as a new file and "git add -A" fails on it. A session's git is told to ignore these names (Claude Code 2.1.339).
SANDBOX_PLACEHOLDERS = (".bash_profile", ".bashrc", ".profile", ".zprofile", ".zshrc", ".gitconfig", ".gitmodules", ".idea", ".mcp.json",
                        ".ripgreprc", ".vscode", ".claude/agents", ".claude/commands", ".claude/hooks", ".claude/launch.json", ".claude/loop.md",
                        ".claude/output-styles", ".claude/routines", ".claude/scheduled_tasks.json", ".claude/settings.json", ".claude/skills",
                        ".claude/workflows")


def git_ignores(run_dir: str) -> dict:
    """Environment that makes every git command of a sandboxed session ignore the sandbox's placeholders, on top of
    whatever the user's own git already ignores. Nothing in the repo is changed."""
    import subprocess
    mine = subprocess.run(["git", "config", "--global", "--get", "core.excludesFile"], capture_output=True, text=True).stdout.strip()
    lines = []
    if mine and os.path.isfile(os.path.expanduser(mine)):
        with open(os.path.expanduser(mine)) as f: lines = f.read().splitlines()
    path = os.path.join(run_dir, "git-ignore")
    with open(path, "w") as f: f.write("\n".join(lines + ["/" + p for p in SANDBOX_PLACEHOLDERS]) + "\n")
    return {"GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.excludesFile", "GIT_CONFIG_VALUE_0": path}


# The .NET build reads .gitmodules, and can't read the sandbox's placeholder for it. So where a workspace has none, the
# runner puts an empty one there for the length of the session, which the sandbox then shows as it is.
STAND_INS = (".gitmodules",)


def stand_ins(folder: str, remove: bool = False) -> None:
    """Put the empty stand-in files into a sandboxed session's folder, or take away the ones still empty."""
    for name in STAND_INS:
        path = os.path.join(folder, name)
        if remove:
            if os.path.isfile(path) and os.path.getsize(path) == 0: os.unlink(path)
        elif not os.path.lexists(path):
            open(path, "w").close()


def tool_path(path: str) -> str:
    """A PATH with the build tools' own folders added where they exist, so a session started by a timer finds what
    one started from George's terminal finds."""
    have = path.split(os.pathsep)
    extra = [p for p in (os.path.expanduser(x) for x in ("~/.dotnet", "~/.dotnet/tools", "~/.local/bin")) if os.path.isdir(p) and p not in have]
    return os.pathsep.join(have + extra)


def sandbox_missing() -> list[str]:
    """The programs the sandbox needs that are not installed."""
    import shutil
    return [p for p in ("bwrap", "socat") if not shutil.which(p)]


def settings(folder: str, read_folders: list[str], role_commands=(), git_folder: str | None = None, sockets_open: bool = True) -> dict:
    """The settings file for one session in one workspace folder. read_folders are folders outside the workspace it
    may read; role_commands are the board commands the roster gives this role; git_folder, when given, switches the
    sandbox on and names the workspace's repo's git folder, which commits write to."""
    hook = '"%s" "%s"' % (sys.executable, os.path.join(ROOT, "board", "hooks.py"))
    one = lambda what: [{"type": "command", "command": hook + " " + what}]
    allow = (["Bash(board %s *)" % c for c in (*BOARD_COMMANDS, *role_commands)] + ["Bash(board %s)" % c for c in BOARD_COMMANDS]
             + ["mcp__*",                          # the programs the repo's own .mcp.json connects (Blender, Houdini and the like)
                "Edit(/%s/**)" % folder, "Edit(//tmp/**)", "Read(//tmp/**)", "Read(//mnt/c/**)", "Read(/%s)" % os.path.join(ROOT, "roster.toml"), "Bash(board --help)", "WebSearch", "WebFetch", "Agent", "Task"])
    out = {
        "hooks": {
            "PreToolUse": [{"matcher": "*", "hooks": one("budget")}],
            "PostToolUse": [{"matcher": "*", "hooks": one("budget")}],
            "Stop": [{"hooks": one("stop")}],
        },
        "permissions": {
            "allow": allow,
            "deny": list(DENY) + ["Edit(/%s/.claude/**)" % folder],
            "additionalDirectories": list(read_folders),
        },
        "autoMemoryEnabled": False,
    }
    if git_folder: out["sandbox"] = sandbox(folder, git_folder, read_folders, sockets_open)
    return out


def command(run_id: str, run_dir: str, model: str, effort: str, max_turns: str, spend_cap: str, sandboxed: bool = False,
            mcp_config: str | None = None, resume: str | None = None) -> list[str]:
    """Claude Code's command line for a task's session. The first message goes in on standard input. Resuming, it
    carries on the session named, with the same settings, instead of starting a new one.

    A session runs in Claude Code's auto mode, which judges each command as the old board's sessions were judged; with
    the sandbox on it runs in the mode that refuses whatever is not allowed, since the sandbox is then the limit."""
    cmd = [os.environ.get("BOARD_CLAUDE", "claude"), "-p", "--output-format", "stream-json", "--verbose",
           *(["--resume", resume] if resume else ["--session-id", run_id]), "--permission-mode", "dontAsk" if sandboxed else "auto",
           "--setting-sources", "project",               # the game repo's own settings; never George's personal ones
           "--strict-mcp-config",                        # the repo's own connected programs, and none of his personal services
           *(["--mcp-config", mcp_config] if mcp_config else []),
           "--settings", os.path.join(run_dir, "settings.json"),
           "--append-system-prompt-file", os.path.join(run_dir, "system-prompt.md"),
           "--max-turns", max_turns, "--max-budget-usd", spend_cap]
    return cmd + ["--model", model, "--effort", effort]


def transcript(folder: str, session_id: str) -> str:
    """Where Claude Code keeps a session's conversation: under its projects folder, by the folder it ran in."""
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    return os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(folder)), session_id + ".jsonl")


def carried(folder: str, session_id: str, until: int) -> float:
    """What Claude Code carries into a resumed session's total_cost_usd: the total its conversation last recorded (a
    cost-state line) before this run's part began at until, or 0. An interrupted run records its total without the
    request it was in, so this is what Claude Code counts again, not the sum of the earlier runs' costs."""
    try:
        with open(transcript(folder, session_id), "rb") as f: head = f.read(until)
    except OSError: return 0.0
    for line in reversed(head.decode("utf-8", "replace").splitlines()):
        if '"cost-state"' not in line: continue
        try: e = json.loads(line)
        except ValueError: continue
        if isinstance(e, dict) and e.get("type") == "cost-state":
            try: return float(e.get("totalCostUSD") or 0)
            except (TypeError, ValueError): return 0.0
    return 0.0


def refusal(folder: str, session_id: str, since: int = 0) -> dict | None:
    """The plan's refusal at the end of a session's conversation, when that is the only place it shows: its
    rate_limit_info, or {} when it names none. None when the conversation does not end on one. since: where this
    run's part of the conversation begins, so a resumed run that wrote nothing is not read as the earlier run."""
    try:
        with open(transcript(folder, session_id), "rb") as f:
            f.seek(0, 2); end = f.tell()
            if end <= since: return None
            f.seek(max(since, end - 65536)); tail = f.read().decode("utf-8", "replace").splitlines()
    except OSError: return None
    for line in reversed(tail[-20:]):
        try: e = json.loads(line)
        except ValueError: continue
        if not isinstance(e, dict): continue
        limit = (e.get("apiErrorParams") or {}).get("rate_limit_info") or {}
        if e.get("isApiErrorMessage") and (e.get("apiError") == "usage_limit_reached" or limit.get("status") == "rejected"):
            return limit                           # a 429 alone is a throttle Claude Code retried, not the plan's refusal
        if e.get("type") in ("assistant", "user"): return None       # what came before this session's last turn is not its refusal
    return None
