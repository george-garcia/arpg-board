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

import fcntl, json, os, re, sys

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


def started() -> int | None:
    """When this process began, in the kernel's clock ticks since boot: the clock the post-commit hook reads each
    process that made a commit by."""
    try:
        with open("/proc/self/stat") as f: return int(f.read().rpartition(")")[2].split()[19])
    except (OSError, ValueError, IndexError):
        return None


def note_call(run_dir: str, call: str | None) -> None:
    """A shell call about to start: its hook's process id and when it began, both before the call's own process is
    made, the process namespace it runs in, and the process session of the session's own processes. The runner puts each commit the post-commit hook saw to the call whose
    process session it was made in. Best-effort: a failure here only loses a count."""
    at = started()
    if not call or at is None: return
    try: ns, sid = os.readlink("/proc/self/ns/pid"), os.getsid(0)
    except OSError: ns = sid = None
    try:
        with open(os.path.join(run_dir, "calls.jsonl"), "a") as f: f.write(json.dumps({"call": call, "at": at, "pid": os.getpid(), "ns": ns, "sid": sid}) + "\n")
    except OSError:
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
    if tool == "Bash" and event == "PreToolUse": note_call(run_dir, inp.get("tool_use_id"))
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
