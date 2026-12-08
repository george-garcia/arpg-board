"""How a task's session is started: Claude Code's command line and the settings file it is given.

What a session may do is decided here, in code. Until the sandbox is installed (design document, Q5) this is a list
of what is allowed, with everything else refused without asking anyone. Spec: docs/reference/specs/runner.md, 3.
"""
from __future__ import annotations

import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The board commands a session may run (board/cli.py refuses the rest from inside a session as well).
BOARD_COMMANDS = ("file", "split", "ask", "done", "show", "tree", "ready", "questions", "rules")

# Programs a session may run. Not a wall: python3 can do anything. The wall is the sandbox, when it is installed.
PROGRAMS = ("git", "python3", "python", "dotnet", "bash Tools/", "bash ./Tools/", "./Tools/", "ls", "cat", "head", "tail", "wc",
            "grep", "rg", "find", "sed", "awk", "sort", "uniq", "cut", "tr", "diff", "cmp", "mkdir", "cp", "mv", "rm", "touch",
            "echo", "printf", "pwd", "cd", "test", "true", "jq", "xxd", "file", "stat", "du", "df", "date", "sleep", "which",
            "basename", "dirname", "realpath", "tee", "xargs", "tree", "nproc", "free", "ps")

DENY = ("Skill", "mcp__*", "Workflow", "CronCreate", "CronDelete", "CronList", "RemoteTrigger", "PushNotification", "ScheduleWakeup",
        "EnterWorktree", "ExitWorktree", "DesignSync",
        "Bash(git push*)", "Bash(git -C * push*)", "Bash(git worktree *)", "Bash(git remote *)", "Bash(git config *)",
        "Bash(gh *)", "Bash(sudo *)", "Bash(curl *)", "Bash(wget *)", "Bash(ssh *)", "Bash(scp *)", "Bash(systemctl *)",
        "Bash(systemd-run *)", "Bash(dolt *)", "Bash(claude *)")


def settings(folder: str, read_folders: list[str], role_commands=()) -> dict:
    """The settings file for one session in one workspace folder. read_folders are folders outside the workspace it
    may read; role_commands are the board commands the roster gives this role."""
    hook = '"%s" "%s"' % (sys.executable, os.path.join(ROOT, "board", "hooks.py"))
    one = lambda what: [{"type": "command", "command": hook + " " + what}]
    allow = (["Bash(board %s *)" % c for c in (*BOARD_COMMANDS, *role_commands)] + ["Bash(board %s)" % c for c in BOARD_COMMANDS]
             + ["Bash(%s*)" % p if p.endswith("/") else "Bash(%s *)" % p for p in PROGRAMS] + ["Bash(%s)" % p for p in PROGRAMS if " " not in p and "/" not in p]
             + ["Edit(/%s/**)" % folder, "Edit(//tmp/**)", "Read(//tmp/**)", "Read(//mnt/c/**)", "Read(/%s)" % os.path.join(ROOT, "roster.toml"), "Bash(board --help)", "WebSearch", "WebFetch", "Agent", "Task"])
    return {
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


def command(run_id: str, run_dir: str, model: str, effort: str, max_turns: str, spend_cap: str) -> list[str]:
    """Claude Code's command line for a task's session. The first message goes in on standard input."""
    cmd = [os.environ.get("BOARD_CLAUDE", "claude"), "-p", "--output-format", "stream-json", "--verbose",
           "--session-id", run_id, "--permission-mode", "dontAsk",
           "--setting-sources", "project",               # the game repo's own settings; never George's personal ones
           "--strict-mcp-config",                        # and none of his connected services
           "--settings", os.path.join(run_dir, "settings.json"),
           "--append-system-prompt-file", os.path.join(run_dir, "system-prompt.md"),
           "--max-turns", max_turns, "--max-budget-usd", spend_cap]
    return cmd + ["--model", model, "--effort", effort]
