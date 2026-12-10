#!/usr/bin/env python3
"""The two hooks Claude Code runs inside a task's session. Both only nudge; the runner decides how a session ended.

    hooks.py budget    before and after every tool call: the size budget, and the cap on helper sessions; for the
                       run's record it counts each call it refuses past the stop size, and the commits each shell
                       call made
    hooks.py stop      when the agent tries to stop: a reminder while the run has declared no ending

Spec: docs/reference/specs/runner.md, 3.5 to 3.8. A hook that can't read what it needs says nothing and lets the
session carry on: a broken hook must never trap a session.
"""
from __future__ import annotations

import fcntl, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from board import messages                                                        # noqa: E402

STOP_BLOCKS = 3            # Claude Code itself gives up after eight in a row
HELPER_TOOLS = ("Agent", "Task")


def _count(path: str, limit: int) -> bool:
    """Count one more in a file, under a lock. False when the count had already reached the limit."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        n = int(os.pread(fd, 20, 0).decode().strip() or 0)
        if n >= limit: return False
        os.ftruncate(fd, 0); os.pwrite(fd, str(n + 1).encode(), 0)
        return True
    finally:
        os.close(fd)


def note_commits(run_dir: str, folder: str, ended: str | None = None, begun: str | None = None) -> None:
    """The commits made in the workspace since the last look, as git's log of HEAD records them, are put down to a
    shell call: the one just ended, or else the last one begun, whose end no hook saw (a call that failed, or the
    session's last). A look appends {"call": id, "commits": n} to the run's file commits. Best-effort: a failure here
    only loses a count."""
    try:
        state_path = os.path.join(run_dir, "reflog.json")
        try:
            with open(state_path) as f: state = json.load(f)
        except (OSError, ValueError):
            log = subprocess.run(["git", "-C", folder, "rev-parse", "--path-format=absolute", "--git-path", "logs/HEAD"],
                                 capture_output=True, text=True, timeout=10).stdout.strip()
            if not log: return
            state = {"log": log, "at": os.path.getsize(log) if os.path.exists(log) else 0, "last": None}   # what was there before is not this run's
        size = os.path.getsize(state["log"]) if os.path.exists(state["log"]) else 0
        if size < state["at"]: state["at"] = 0                       # the log was cut: read it again from its start
        n = 0
        if size > state["at"]:
            with open(state["log"], "rb") as f:
                f.seek(state["at"]); new = f.read()
            done = new.rsplit(b"\n", 1)[0] if b"\n" in new else b""       # whole lines only
            state["at"] += len(done) + (1 if done else 0)
            n = sum(1 for line in done.decode(errors="replace").splitlines() if line.partition("\t")[2].startswith("commit"))
        whose = ended or state["last"]
        if n and whose:
            with open(os.path.join(run_dir, "commits"), "a") as f: f.write(json.dumps({"call": whose, "commits": n}) + "\n")
        if begun: state["last"] = begun
        with open(state_path, "w") as f: json.dump(state, f)
    except Exception:
        pass


def winding_up(tool: str, tool_input: dict) -> bool:
    """Is this call part of ending the session: a git or board command?"""
    return tool == "Bash" and re.match(r"\s*(git|board)\s", (tool_input or {}).get("command", "") + " ") is not None


def budget(inp: dict, run_dir: str) -> dict | None:
    try:
        with open(os.path.join(run_dir, "usage.json")) as f: u = json.load(f)
    except (OSError, ValueError):
        return None
    event, tool = inp.get("hook_event_name"), inp.get("tool_name")
    if tool == "Bash" and event in ("PreToolUse", "PostToolUse", "PostToolUseFailure"):
        note_commits(run_dir, u.get("folder") or inp.get("cwd") or os.getcwd(),
                     ended=inp.get("tool_use_id") if event != "PreToolUse" else None, begun=inp.get("tool_use_id") if event == "PreToolUse" else None)
    def deny(reason): return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}
    if event == "PreToolUse":
        if u["context"] >= u["stop"] and not winding_up(tool, inp.get("tool_input")):
            try: _count(os.path.join(run_dir, "refused"), 1 << 30)     # the runner records how many were refused
            except OSError: pass                                        # a count lost; the refusal still stands
            return deny(messages.PAST_STOP.format(context=u["context"], limit=u["stop"]))
        if tool in HELPER_TOOLS and not _count(os.path.join(run_dir, "helpers"), u["helper_cap"]):
            return deny(messages.HELPER_CAP.format(cap=u["helper_cap"]))
        if tool == "Bash" and u.get("sandbox"):    # the sandbox is the limit on a shell command, so its shape need not be:
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",    # loops and pipes run
                                           "permissionDecisionReason": messages.SANDBOXED}}
    elif event == "PostToolUse" and u["context"] >= u["warn"]:
        return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": messages.OVER_BUDGET.format(context=u["context"], limit=u["warn"])}}
    return None


def stop(inp: dict, run_dir: str) -> dict | None:
    from board.store import Refused, Store
    run, task = os.environ.get("BOARD_RUN"), os.environ.get("BOARD_TASK")
    store = Store()
    try:
        row = store.one("SELECT declared FROM runs WHERE id = %s", run)
    except Exception:                                                              # the store is away: say nothing
        return None
    finally:
        store.close()
    if row is None or row["declared"] is not None: return None
    if not _count(os.path.join(run_dir, "stop-blocks"), STOP_BLOCKS): return None
    return {"decision": "block", "reason": messages.STOP_NUDGE.format(task=task)}


def main(argv: list[str]) -> int:
    run_dir = os.environ.get("BOARD_RUN_DIR")
    if not run_dir or len(argv) != 1 or argv[0] not in ("budget", "stop"): return 0
    try: inp = json.load(sys.stdin)
    except ValueError: inp = {}
    out = (budget if argv[0] == "budget" else stop)(inp, run_dir)
    if out: print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
