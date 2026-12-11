"""The runner: starts one fresh headless session for a task, follows it, and after it exits decides how it ended.

One runner process lives exactly as long as its session. It holds the task's lock, a seat, and the editor or batch
Unity lock if the task needs one, so all of them are free the moment it ends, however it ends. Hooks inside the
session only nudge: what happened to the task is decided here, after the session has exited (design document, 5).
Spec: docs/reference/specs/runner.md.
"""
from __future__ import annotations

import copy, ctypes, datetime, json, os, signal, subprocess, sys, threading, time, uuid
from typing import NamedTuple

from board import context, locks, messages, records, reviews, roster, session, tasks, usage, workspace
from board.store import Refused, Store, now

ROOT = session.ROOT
# Keys and addresses the sessions' tools need (an API key for a program a task drives, say), one NAME=value a line.
# George writes this file himself; the board passes it to each runner and never reads or prints it.
ENV_FILE = os.path.join(os.path.expanduser("~"), ".config", "arpg-board", "env")


def preflight(store: Store, task_id: str, by: str = "george", queueing: bool = False, orders: bool = False):
    """Refuse a task that can't start. Returns (the board, the task, the role its session runs as, that role). Queueing,
    what only makes it wait is not refused: an area another task holds, or the work-in-progress limit reached. Orders:
    a pass starts it because its standing orders let it start, whoever it starts as; it is held as autopilot's own
    starts are, by its orders and the autopilot setting."""
    task = tasks.get(store, task_id); board = tasks.Board(store); held = by == "autopilot" or orders
    if held and task["origin"] != "review" and not board.autopilot_may(task["id"]) and task["id"] not in board.usage_paused:
        # a review's fix goes on with its loop, and a task autopilot started resumes after a usage pause
        raise Refused("autopilot may not start %s: its standing orders are off. George can start it, or switch its tree or "
                      "page on with: board orders <task or page> run" % task["id"])
    if by == "autopilot" and task["owner"] == "george":                   # George's own work, whatever its orders or priority
        raise Refused("autopilot never starts %s: it is George's own to do" % task["id"])
    if held and task["origin"] != "review" and (why := autopilot_stopped(store)):
        raise Refused("autopilot may not start %s: %s" % (task["id"], why))
    why = board.not_ready(task["id"], areas=not queueing)
    if why: raise Refused("%s can't start: %s" % (task["id"], "; ".join(why)))
    if not queueing and (why := usage.held(store)): raise Refused("%s can't start: %s" % (task["id"], why))
    if not queueing and (first := _goes_first(store)): raise Refused("%s can't start: %s" % (task["id"], first))
    if not queueing: _within_wip(wip_limit(store), board, task)
    if records.setting(store, "sandbox") == "on" and session.sandbox_missing():
        raise Refused("the sandbox is on in settings and %s is not installed. Install it, or run: board settings sandbox off"
                      % " and ".join(session.sandbox_missing()))
    roles = roster.load(); name = roster.runs_as(task["owner"], roles)
    if not name:
        raise Refused("nobody can work %s yet: its owner is %s, which has no agent that can run (on the roster it is '%s')"
                      % (task["id"], task["owner"], roles[task["owner"]]["status"]))
    return board, task, name, roles[name]


def _goes_first(store, run_id: str = "") -> str | None:
    """After a reset, while the one session that goes first runs: why no other starts. Else None."""
    if not usage.state(store)["trial"]: return None
    r = store.one("SELECT task_id FROM runs WHERE kind = 'work' AND ended_at IS NULL AND id <> %s LIMIT 1", run_id)
    return "the usage window has reset and one session goes first: %s's, which runs now" % r["task_id"] if r else None


def _within_wip(limit: int, board, task: dict) -> None:
    """Refuse a new task while the work-in-progress limit is reached, however it is started. A fix is part of its
    task's flight, and is never held by the limit; a P0 may go over it, one at a time (expedite)."""
    if task["origin"] == "review": return
    flying = [i for i in board.in_flight() if i != task["id"]]     # its own run, recorded by the claim, is not counted against it
    if len(flying) >= limit and not expedite(board, task["id"], flying, limit):
        raise Refused("%s can't start: the work-in-progress limit is reached: %d of %d tasks are in flight. Without --here "
                      "board start queues it" % (task["id"], len(flying), limit))


def expedite(board, task_id: str, flying, limit: int) -> bool:
    """Whether a task may start though the work-in-progress limit is reached: it is on priority line P0, and nothing
    is in flight over the limit yet, so at most one task is ever over it, however the limit was reached. Flying: the
    tasks in flight, itself not among them. Seats still hold it."""
    return board.line(task_id) == 0 and len(flying) <= limit


def take_locks(store: Store, task: dict, branch_owner: str | None = None) -> list[locks.Lock]:
    """The board's code, shared, the task's own lock, a seat, and the shared resources it needs. All or none. A task that fixes a review works
    in the reviewed task's folder, so it takes that task's lock as well: one session or review in a folder at a time."""
    held: list[locks.Lock] = []
    def need(lock, why):
        if lock is None:
            for l in held: l.release()
            raise Refused(why)
        held.append(lock)
    def by(name): return (locks.holder(name) or {}).get("task", "another session")
    tid = task["id"]; seats = int(records.setting(store, "seats"))
    need(locks.share(locks.CODE, locks.CODE_WAIT), "the board's own checkout is being brought up to main; try again in a minute")
    need(locks.take(locks.task(tid), task=tid, what="starting"), "%s already has a session" % tid)
    need(locks.take_seat(seats, task=tid), "no seat is free: all %d are taken. board status shows by what" % seats)
    if branch_owner and branch_owner != tid:
        need(locks.take(locks.task(branch_owner), task=tid, what="fixing"), "%s's branch is in use: %s is working in it, or it is being reviewed"
             % (branch_owner, (locks.holder(locks.task(branch_owner)) or {}).get("task", "another session")))
    if task["needs_editor"]: need(locks.take(locks.EDITOR, task=tid), "the Unity Editor is held by %s" % by(locks.EDITOR))
    if task["needs_batch_unity"]: need(locks.take(locks.BATCH_UNITY, task=tid), "batch Unity is held by %s" % by(locks.BATCH_UNITY))
    return held


def _write(path: str, text: str) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f: f.write(text)
    os.replace(tmp, path)                          # a reader never sees half a file


def resumes(store: Store, task_id: str, folder: str) -> dict | None:
    """The session a task's start carries on: its last work session, when it was stopped for usage and Claude Code
    still has its conversation. None when the start is a fresh session."""
    last = store.one("SELECT id, session, ended_as FROM runs WHERE task_id = %s AND kind = 'work' ORDER BY started_at DESC, id DESC LIMIT 1", task_id)
    if not last or last["ended_as"] != "usage": return None
    sid = last["session"] or last["id"]
    return {"session": sid, "run": last["id"]} if os.path.isfile(session.transcript(folder, sid)) else None


def open_run(store: Store, board, task: dict, role_name: str, role: dict, folder: str, branch: str, by: str, queued: str | None = None,
             orders: bool = False) -> dict:
    """Write the session's files and record the run. From here the task is running. A task started from the queue
    names its place there (when it was queued), and starts only if it holds that place still. A task stopped for
    usage carries on its own session, told only that it may go on."""
    run_id = str(uuid.uuid4()); d = locks.state_dir("runs", run_id)
    earlier = workspace.commits(folder); back = resumes(store, task["id"], folder)
    _write(os.path.join(d, "system-prompt.md"), context.system_prompt(store, board, task, role, folder))
    _write(os.path.join(d, "first-message.md"), messages.RESUMED if back else context.first_message(store, board, task, role_name, earlier, branch))
    reads = [workspace.game_main(store)] if task["repo"] == "board" else []      # a board task may read the game, at main
    reads.append(os.path.join(ROOT, "skills"))     # every role may read every skill: each one's first section says what it covers
    git_folder = workspace.git(folder, "rev-parse", "--path-format=absolute", "--git-common-dir") if records.setting(store, "sandbox") == "on" else None
    _write(os.path.join(d, "settings.json"), json.dumps(session.settings(
        folder, reads, role.get("commands", ()), git_folder, records.setting(store, "sandbox_sockets") == "open"), indent=1))
    run = {"id": run_id, "task": task["id"], "role": role_name, "folder": folder, "branch": branch, "dir": d, "by": by,
           "session": back["session"] if back else run_id, "resumed": bool(back),
           "queued": queued, "task_kind": TASK_KINDS[task["origin"]],
           "convo_from": os.path.getsize(session.transcript(folder, back["session"])) if back else 0,     # what the earlier runs wrote
           "warn": int(records.setting(store, "context_warn")), "stop": int(records.setting(store, "context_stop")),
           "helper_cap": int(records.setting(store, "helper_sessions")), "sandbox": git_folder is not None,
           "command": session.command(run_id, d, records.setting(store, "model." + role_name), records.setting(store, "effort." + role_name),
                                      records.setting(store, "max_turns"), records.setting(store, "task_spend_cap"), git_folder is not None,
                                      mcp if os.path.isfile(mcp := os.path.join(folder, ".mcp.json")) else None,
                                      back["session"] if back else None)}
    _usage(run, 0)
    admit = locks.hold(locks.ADMIT, 30, task=task["id"], what="admitting")     # one claim at a time: the limit is counted by one
    if admit is None: raise Refused("%s did not start: another task's start held the board for 30 seconds; try again" % task["id"])
    try: _claim(store, task, run, role_name, folder, branch, by, queued, orders)
    finally: admit.release()
    return run


def _claim(store: Store, task: dict, run: dict, role_name: str, folder: str, branch: str, by: str, queued: str | None, orders: bool = False) -> None:
    run_id = run["id"]; limit = wip_limit(store)  # read before the claim's transaction opens
    with store.change("run.start", task["id"], run=run_id, role=role_name, by=by, folder=folder) as (cur, _):
        cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, workspace, session, task_kind, warn_limit, stop_limit) "
                    "VALUES (%s, %s, 'work', %s, %s, %s, %s, %s, %s, %s, %s)",
                    (run_id, task["id"], role_name, by, now(), folder, run["session"], run["task_kind"], run["warn"], run["stop"]))
        now_board = tasks.Board(tasks._Reading(cur))     # the board as this claim's own transaction sees it
        why = now_board.not_ready(task["id"])      # flagged, asked about or made to wait while its workspace was made: it does not start
        if why: raise Refused("%s can't start: %s" % (task["id"], "; ".join(why)))
        if (why := usage.held(tasks._Reading(cur))): raise Refused("%s can't start: %s, since its workspace began to be made" % (task["id"], why))
        if (why := _goes_first(tasks._Reading(cur), run_id)): raise Refused("%s can't start: %s" % (task["id"], why))
        if (by == "autopilot" or orders) and task["origin"] != "review":      # switched off while the workspace was made: it starts nothing
            why = autopilot_stopped(tasks._Reading(cur))         # switched off, or the day's cap reached, meanwhile
            if why: raise Refused("autopilot may not start %s: %s while its workspace was made" % (task["id"], why))
            if not now_board.autopilot_may(task["id"]) and task["id"] not in now_board.usage_paused:     # its orders switched off meanwhile: it does not start
                raise Refused("autopilot may not start %s: its standing orders were switched off while its workspace was made" % task["id"])
        _within_wip(limit, now_board, task)        # counted as this claim sees the board: a start elsewhere meanwhile counts
        cur.execute("SELECT * FROM tasks WHERE id = %s", (task["id"],))       # its locks and folder were chosen by the needs read before
        if tasks.needs_of(cur.fetchone()) != tasks.needs_of(task):             # board needs changed them meanwhile: it does not start
            raise Refused("%s's needs were changed while its workspace was made: it does not start; start it again" % task["id"])
        if queued is not None:                     # taken out of the queue, or queued again, meanwhile: it does not start
            cur.execute("SELECT queued_at FROM tasks WHERE id = %s AND queued_at = %s", (task["id"], queued))
            if cur.fetchone() is None: raise Refused("%s was taken out of the queue while its workspace was made: it does not start" % task["id"])
        cur.execute("UPDATE tasks SET status = 'running', started_by = %s, branch = %s WHERE id = %s AND status = 'open' AND owner = %s",
                    (by, branch, task["id"], task["owner"]))      # the owner its role was worked out from: reassigned meanwhile, it does not start
        if cur.rowcount != 1: raise Refused("%s changed while its workspace was being made: it is no longer open, or no longer %s's" % (task["id"], task["owner"]))
        tasks.claimed(cur, task["id"])             # a mark put on only so that a board start could wait comes off


TASK_KINDS = {"root": "new", "found": "follow", "review": "fix", "split": "rest"}   # a task's origin, as the kind of task a run ran


def fresh_seen() -> dict:
    """What a run has seen of its session before it starts."""
    return {"result": None, "peak": 0, "stopped": False, "exit": None, "usage": False, "refused": None,
            "turns": 0, "message": None, "last": 0, "warn_turn": None, "stop_turn": None, "calls": {}}


def _measure(run: dict, seen: dict, ev: dict) -> int:
    """One event of the session's own stream: a reply counts its turn, notes when it reached the warning and the
    stop, and notes each shell call it makes with its size, for the commits made in the call. A
    reply is one message, however many events carry it. Returns the reply's size (0 for any other event)."""
    if ev.get("type") != "assistant" or ev.get("parent_tool_use_id"): return 0     # a helper's size is not this session's
    msg = ev.get("message") or {}
    u = msg.get("usage") or {}
    size = (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
    if size: seen["peak"] = max(seen["peak"], size)
    if msg.get("model") == "<synthetic>": return size                              # a refusal is no reply
    if msg.get("id") is None or msg["id"] != seen["message"]:
        seen["turns"] += 1; seen["message"] = msg.get("id")
    if size:
        seen["last"] = size
        if size >= run["warn"] and seen["warn_turn"] is None: seen["warn_turn"] = seen["turns"]
        if size >= run["stop"] and seen["stop_turn"] is None: seen["stop_turn"] = seen["turns"]
    for c in msg.get("content") or []:
        if isinstance(c, dict) and c.get("type") == "tool_use" and c.get("name") == "Bash" and c.get("id"):
            seen["calls"][c["id"]] = {"size": seen["last"], "warned": seen["warn_turn"] is not None}
    return size


def _call_of(made: dict, begun: list[dict]) -> str | None:
    """The shell call a commit was made in. Claude Code runs each shell call as its own process session, whose id is
    the process id of the call's shell, and whatever the call starts keeps it, even after the call's shell has ended.
    While that shell is among the processes that made the commit, the call is the last one noted before it began.
    Once it has ended, process ids are handed out in turn, so the call is the one whose hook's id comes last before
    the session's id, among the calls noted before the commit; the last call ever noted takes whatever ids are left,
    the ids wrapping round after its hook included. The session the hooks themselves run in is the session's own, and
    no call's. A commit made in a process namespace of its own (the sandbox's, which ends with the call) is put to the
    last call noted before the first of its processes that began after the session's first call. Calls made side by
    side in one reply may be put to each other; they are one turn."""
    procs = [p for p in made.get("procs") or [] if isinstance(p, list) and len(p) == 2 and all(isinstance(x, int) for x in p)]
    starts = [s for _, s in procs]
    if not begun or not starts: return None
    if made.get("ns") != begun[0].get("ns"):                 # made inside the sandbox: its processes end with the call
        root = min((s for s in starts if s >= begun[0]["at"]), default=None)
        before = [b["call"] for b in begun if root is not None and b["at"] <= root]
        return before[-1] if before else None
    sid = made.get("sid")
    if not isinstance(sid, int) or sid in {b.get("sid") for b in begun}: return None
    noted = [b for b in begun if b["at"] <= starts[0]]       # noted before the commit
    if not noted: return None
    leader = next((s for p, s in procs if p == sid), None)
    if leader is not None:                                    # the call's shell is still there: when it began says which
        before = [b["call"] for b in noted if b["at"] <= leader]
        return before[-1] if before else None
    for i, b in enumerate(noted):
        nxt = begun[i + 1]["pid"] if i + 1 < len(begun) else None
        if nxt is None or _between(b["pid"], sid, nxt): return b["call"]   # past the last call's, whatever is left is its
    return None


def _between(low: int, pid: int, high: int) -> bool:
    """Whether a process id was handed out after one and before another, the ids wrapping round at most once."""
    return low < pid < high if low <= high else (pid > low or pid < high)


def commits_seen(run: dict) -> list[str]:
    """The shell calls of the run's commits, one per commit, as the post-commit hook saw them in its workspace (None
    for one no call of its session made)."""
    try:
        with open(os.path.join(run["dir"], "calls.jsonl")) as f:
            begun = sorted((c for c in map(json.loads, filter(str.strip, f)) if isinstance(c.get("pid"), int) and isinstance(c.get("at"), int)),
                           key=lambda c: (c["at"], c["pid"]))
    except (OSError, ValueError, AttributeError): begun = []
    try:
        path = os.path.join(workspace.git(run["folder"], "rev-parse", "--absolute-git-dir"), workspace.COMMITS_SEEN)
        with open(path) as f: lines = [line for line in f if line.strip()]
    except (OSError, workspace.GitFailed): return []
    out = []
    for line in lines:
        try: c = json.loads(line)
        except ValueError: continue                           # cut off as its hook died
        if isinstance(c, dict) and c.get("run") == run.get("id"): out.append(_call_of(c, begun))
    return out


def measures(run: dict, seen: dict) -> dict:
    """What the run records of how close it came to the limits, once its session has exited. A commit is one the
    post-commit hook saw git make in the workspace, put to the shell call of this session whose process made it, and
    so to the reply that asked for that call; the size of the reply that asked for the first is what a split's rest
    used before it."""
    try:
        with open(os.path.join(run["dir"], "refused")) as f: refused = int(f.read().strip() or 0)    # counted by the budget hook
    except (OSError, ValueError): refused = 0
    first, after = None, 0
    for made in commits_seen(run):
        call = seen["calls"].get(made)
        if call is None: continue                            # a helper's call, or no call of this session's
        if first is None: first = call["size"]
        if call["warned"]: after += 1
    return {"turns": seen["turns"], "warn_turn": seen["warn_turn"], "commits_after_warn": after if seen["warn_turn"] is not None else None,
            "stop_turn": seen["stop_turn"], "refused": refused, "handoff_tokens": first if run.get("task_kind") == "rest" else None}


def recovered(row: dict) -> tuple[int | None, dict | None]:
    """A run whose runner is gone: its peak and measures, read again from the stream it saved and the counts its
    hooks kept. (None, None) when they can't be: its threshold status is not known."""
    d = os.path.join(locks.state_dir("runs"), row["id"])
    if row.get("warn_limit") is None or row.get("stop_limit") is None or not row.get("workspace"): return None, None
    run = {"id": row["id"], "dir": d, "folder": row["workspace"], "warn": row["warn_limit"], "stop": row["stop_limit"], "task_kind": row.get("task_kind")}
    seen = fresh_seen()
    try:
        with open(os.path.join(d, "stream.jsonl")) as f:
            for line in f:
                try: ev = json.loads(line)
                except ValueError: continue                   # its last line, cut off as it died
                if isinstance(ev, dict): _measure(run, seen, ev)
        return seen["peak"], measures(run, seen)
    except Exception:                                         # no stream, or one that can't be read
        return None, None


def _usage(run: dict, context_now: int) -> None:
    _write(os.path.join(run["dir"], "usage.json"), json.dumps(
        {"context": context_now, "warn": run["warn"], "stop": run["stop"], "helper_cap": run["helper_cap"], "sandbox": run["sandbox"], "folder": run["folder"]}))


def _die_with_parent() -> None:
    """In the session's process: be ended by the kernel if the runner dies, so no session outlives its runner."""
    try: ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGTERM)        # PR_SET_PDEATHSIG
    except OSError: pass


def follow(store: Store, run: dict) -> dict:
    """Start the session and read its output until it exits. Returns what was seen."""
    env = dict(os.environ, BOARD_RUN=run["id"], BOARD_TASK=run["task"], BOARD_RUN_DIR=run["dir"], BOARD_HOST=store.host,
               BOARD_PORT=str(store.port), BOARD_DB=store.database, BOARD_USER=store.user,
               ARPG_UNITY_SLOTS="1",                                # the game's own limit: one batch Unity on this machine
               CLAUDE_CODE_DISABLE_AUTO_MEMORY="1",
               PATH=os.path.join(ROOT, "bin") + os.pathsep + session.tool_path(os.environ.get("PATH", "")))
    env.pop("BOARD_ACTOR", None)
    if run["sandbox"]: env.update(session.git_ignores(run["dir"]))
    seen = fresh_seen()
    try: told = _usage_asked.is_set() or usage.state(store)["stopped"]      # the stop began while its workspace was made
    except Exception: told = _usage_asked.is_set()
    if told:
        seen["usage"] = True; open(os.path.join(run["dir"], "stream.jsonl"), "w").close(); return seen    # Claude Code is not started
    with open(os.path.join(run["dir"], "first-message.md")) as first, open(os.path.join(run["dir"], "stream.jsonl"), "w") as log:
        try:
            proc = subprocess.Popen(run["command"], cwd=run["folder"], env=env, stdin=first, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, start_new_session=True, preexec_fn=_die_with_parent)
        except OSError as e:
            seen["exit"] = "could not start Claude Code: %s" % e
            return seen

        def end_session(signum=None, frame=None):
            seen["usage" if signum == signal.SIGUSR1 else "stopped"] = True       # SIGUSR1: the usage stop holds (usage.stop_running)
            try: os.killpg(proc.pid, signal.SIGINT)        # as Ctrl-C: Claude Code still writes its result, with what it cost
            except ProcessLookupError: return
            def kill():
                try: os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError: pass
            t = threading.Timer(20, kill); t.daemon = True; t.start()
        old = {}
        if threading.current_thread() is threading.main_thread():
            for s in (signal.SIGTERM, signal.SIGINT, signal.SIGUSR1): old[s] = signal.signal(s, end_session)
        if _usage_asked.is_set(): end_session(signal.SIGUSR1)     # told while its workspace was made
        checked = 0                                # looked at with its first output, then every USAGE_CHECK seconds
        try:
            for line in proc.stdout:
                log.write(line); log.flush()
                try: ev = json.loads(line)
                except ValueError: continue
                if not isinstance(ev, dict): continue
                if ev.get("type") == "assistant" and not ev.get("parent_tool_use_id"):     # a helper's size is not this session's
                    size = _measure(run, seen, ev)
                    if size: _usage(run, size)
                    limit = (ev.get("apiErrorParams") or {}).get("rate_limit_info") or {}
                    if ev.get("error") == "rate_limit" and (ev.get("apiError") == "usage_limit_reached" or limit.get("status") == "rejected"):
                        seen["refused"] = seen["refused"] or limit       # the plan's refusal, not a short throttle Claude Code retries
                elif ev.get("type") == "result":
                    seen["result"] = ev
                elif ev.get("type") == "rate_limit_event":          # the plan's usage, as of this session's last call
                    r = usage.reading(ev.get("rate_limit_info") or {})
                    if r["refused"]: seen["refused"] = ev.get("rate_limit_info") or {}
                    try: usage.record(store, r, run["task"], run["id"])
                    except Exception: pass         # the store out of reach: the session goes on, and the next reading is kept
                    checked = 0
                if not seen["usage"] and time.time() - checked > USAGE_CHECK:   # a reading, or the setting, may stop it
                    checked = time.time()
                    try: stopped = usage.state(store)["stopped"]
                    except Exception: stopped = None
                    if stopped: end_session(signal.SIGUSR1)
            seen["exit"] = proc.wait()
        finally:
            proc.stdout.close()
            for s, h in old.items(): signal.signal(s, h)
    return seen


USAGE_CHECK = float(os.environ.get("BOARD_USAGE_CHECK", "30"))   # seconds between a running session's looks at the usage stop
_usage_asked = threading.Event()                   # the usage stop was sent before the session began


def _refused(store: Store, run: dict, seen: dict) -> bool:
    """Whether the plan refused this session for usage: in its stream, its result, or only at the end of its
    conversation. A refusal is kept as the latest reading, so the usage stop holds."""
    r = seen["result"] or {}
    info = seen["refused"]
    if info is None and r.get("api_error") == "usage_limit_reached": info = {}      # a bare 429 is a throttle, not the plan's limit
    if info is None and (not r or r.get("is_error")): info = session.refusal(run["folder"], run.get("session") or run["id"], run.get("convo_from", 0))
    if info is None: return False
    try: usage.record(store, usage.reading(info, refused=True), run["task"], run["id"])
    except Exception: pass                         # the store out of reach: still paused for usage, and the next reading is kept
    return True


def _why_badly(seen: dict) -> str:
    r = seen["result"]
    if r is None: return "its session exited with no result (%s)" % seen["exit"]
    return {"success": "its session stopped without board done, board split or board ask",
            "error_max_turns": "its session reached the turn cap",
            "error_max_budget_usd": "its session reached the spend cap"}.get(r.get("subtype"), "its session failed (%s)" % r.get("subtype"))


def _publish(store: Store, task: dict, folder: str, branch: str) -> int:
    body = "%s\n\nTask %s on the board." % ((task["outcome"] or "").strip(), task["id"])
    return workspace.publish(folder, branch, task["title"], body)


def finish(store: Store, run: dict, seen: dict) -> dict:
    """Decide how the session ended and put the task where that leaves it. The one place this is decided."""
    declared = store.one("SELECT declared FROM runs WHERE id = %s", run["id"])["declared"]
    task = tasks.get(store, run["task"])
    cost = (seen["result"] or {}).get("total_cost_usd")
    out = {"run": run["id"], "task": task["id"], "peak": seen["peak"], "cost": cost}
    sets: dict = {}
    if declared not in ("done", "split", "asking") and not seen["stopped"] and (seen["usage"] or _refused(store, run, seen)):
        out["ended"] = "usage"; sets = {"status": "open", "flag": None}      # it resumes its own session after the reset
    elif seen["stopped"]:
        out["ended"] = "stopped"; sets = {"status": "open", "flag": "stopped: its session was stopped"}
    elif declared in ("done", "split"):
        out["ended"] = declared
        if declared == "split" and not task["outcome"]:
            child = store.one("SELECT id, split_why FROM tasks WHERE parent_id = %s AND origin = 'split' ORDER BY created_at DESC, id LIMIT 1", task["id"])
            task["outcome"] = sets["outcome"] = "Split: %s The rest is %s." % (child["split_why"].rstrip(".") + ".", child["id"])
        try:
            if workspace.commits(run["folder"]):
                head = workspace.git(run["folder"], "rev-parse", "HEAD")                  # what it pushes
                out["pull_request"] = sets["pull_request"] = _publish(store, task, run["folder"], run["branch"])
                sets["status"] = "review"; out["commit"] = head
            else:
                sets.update(status="closed", closed_at=now())
        except workspace.GitFailed as e:
            sets.update(status="open", flag="not pushed: %s" % str(e)[:250]); sets.pop("pull_request", None)
    elif declared == "asking":
        out["ended"] = "asking"
    else:
        out["ended"] = "badly"; sets = {"status": "open", "flag": "ended badly: %s" % _why_badly(seen)}
    if sets.get("flag"): out["flag"] = sets["flag"]
    if cost is not None and run.get("resumed"):    # Claude Code's total takes in what its conversation carried, which leaves out an interrupted run's last request
        cost = max(0.0, float(cost) - session.carried(run["folder"], run["session"], run.get("convo_from", 0)))
    was = ("running", "open") if out["ended"] in ("done", "split") else ("running",)    # an answer mid-session leaves it open
    _end(store, run["id"], task["id"], out["ended"], seen["peak"], cost, sets, was, commit=out.get("commit"), answers=out["ended"] in ("done", "split"),
         measured=measures(run, seen))
    if sets.get("status") == "review" or (task["origin"] == "review" and sets.get("status") == "closed"):
        out["review"] = workspace.branch_task(tasks.Board(store), task["id"])["id"]       # pushed work, or a fix round ended: review it
    return out


def _end(store: Store, run_id: str, task_id: str, ended: str, peak, cost, sets: dict, was=("running",), commit: str | None = None, answers: bool = False,
         measured: dict | None = None) -> None:
    said = {k: v for k, v in sets.items() if k in ("flag", "pull_request")}
    if commit: said["commit"] = commit             # the commit it pushed: landing asks whether a merge took it
    with store.change("run.end", task_id, run=run_id, ended=ended, **said) as (cur, _):
        cur.execute("UPDATE runs SET ended_at = %s, ended_as = %s, context_peak = %s, cost_usd = %s WHERE id = %s", (now(), ended, peak or None, cost, run_id))
        if measured:
            cur.execute("UPDATE runs SET %s WHERE id = %%s" % ", ".join(k + " = %s" for k in measured), (*measured.values(), run_id))
        if answers: tasks.apply_answers(cur, run_id)   # the ending is accepted: what the session answered with it stands now
        if sets:                                   # only a task still running is ours to move: George may have closed it by hand
            cur.execute("UPDATE tasks SET %s WHERE id = %%s AND status IN (%s)" % (", ".join(k + " = %s" for k in sets), ", ".join("'%s'" % w for w in was)),
                        (*sets.values(), task_id))
            if sets.get("status") == "closed":     # closed with nothing to merge: its balance log entries go in the next batch
                from board import balance, landing
                balance.closed_alone(cur, task_id)
                landing.closed_unmerged(cur, task_id)    # and any review fix of it is not done
    if sets.get("status") == "closed":
        from board import rules
        rules.closed_alone(store, task_id)         # what George accepted while it was open is in force now: nothing will land it


def start(store: Store, task_id: str, by: str = "george", say=lambda text: None, queued: str | None = None, orders: bool = False) -> dict:
    """Run a task's session from start to finish in this process. Returns how it ended. Started from the queue, it
    names its place there (queued), and starts only while it holds that place; started because its standing orders
    let it (orders), it starts only while they and the autopilot setting still do."""
    board, task, role_name, role = preflight(store, task_id, by, orders=orders)
    held = take_locks(store, task, workspace.branch_task(board, task["id"])["id"])
    _usage_asked.clear()
    usr1 = signal.signal(signal.SIGUSR1, lambda *a: _usage_asked.set()) if threading.current_thread() is threading.main_thread() else None
    try:
        return _start(store, board, task, role_name, role, held, by, say, queued, orders)
    finally:
        if usr1 is not None: signal.signal(signal.SIGUSR1, usr1 if usr1 not in (signal.SIG_DFL, None) else signal.SIG_IGN)   # a late usage signal ends nothing


def _start(store: Store, board, task: dict, role_name: str, role: dict, held: list, by: str, say, queued: str | None, orders: bool = False) -> dict:
    try:
        say("making the workspace")
        folder, branch = workspace.prepare(store, board, task)
        try: run = open_run(store, board, task, role_name, role, folder, branch, by, queued, orders)
        except BaseException:                      # refused at its claim, or failed before it: the editor's folder is cleared all the same
            if task["needs_editor"]: _leave(store, board, task, folder)
            raise
        mine, seat = held[1], held[2]              # held[0] is the board's code, shared
        mine.say(task=task["id"], run=run["id"], what="running", role=role_name, folder=folder, since=int(time.time()))
        say("started %s as %s in seat %s (run %s)" % (task["id"], role_name, seat.name.split("-")[1], run["id"][:8]))
        try:
            if run["sandbox"]: session.stand_ins(folder)
            seen = follow(store, run)
            if run["sandbox"]: session.stand_ins(folder, remove=True)
            out = finish(store, run, seen)
        except BaseException as e:                 # the runner itself failed: leave the task where George will see it
            peak, measured = recovered({"id": run["id"], "workspace": run["folder"], "task_kind": run["task_kind"], "warn_limit": run["warn"], "stop_limit": run["stop"]})
            try:
                _end(store, run["id"], task["id"], "crashed", peak, None, {"status": "open", "flag": "crashed: the runner failed: %s" % str(e)[:200]}, measured=measured)
            except Exception: pass
            raise
        finally:
            if run["sandbox"]: session.stand_ins(folder, remove=True)
            if task["needs_editor"]: _leave(store, board, task, folder)    # the session is over: clear the editor's folder before its lock is freed
    finally:
        for l in held: l.release()
    if out.get("review"): reviews.begin(store, out["review"])     # pushed work, or a fix round ended: the review takes the task's lock itself
    return out


def _leave(store: Store, board, task: dict, folder: str) -> None:
    """Clear the editor's folder before its lock is freed, what is uncommitted saved under the task whose branch it is."""
    try: workspace.leave(store, folder, workspace.branch_task(board, task["id"])["id"])
    except Exception: pass                         # the next editor task's start does it instead


def push(store: Store, task_id: str) -> int:
    """Finish what the runner could not: push a done task's branch, open its pull request and start its review."""
    task = tasks.get(store, task_id)
    if task["status"] != "open" or not (task["flag"] or "").startswith("not pushed"):
        raise Refused("%s is not waiting for a push: only a task flagged 'not pushed' is" % task["id"])
    folder = os.path.join(records.path_setting(store, "workspaces"), workspace.branch_task(tasks.Board(store), task["id"])["id"])
    if task["needs_editor"]: folder = records.path_setting(store, "editor_checkout")
    try: number = _publish(store, task, folder, task["branch"])
    except workspace.GitFailed as e: raise Refused("the push failed again: %s" % e) from e
    with store.change("task.push", task["id"], pull_request=number) as (cur, _):
        cur.execute("UPDATE tasks SET status = 'review', flag = NULL, pull_request = %s WHERE id = %s", (number, task["id"]))
    reviews.begin(store, workspace.branch_task(tasks.Board(store), task["id"])["id"])     # as finish does once work is pushed
    return number


def stop(store: Store, task_id: str, wait: float = 45) -> None:
    """End a task's session. Its runner sets the task back to open, flagged as stopped; the workspace stays."""
    task = tasks.get(store, task_id); who = locks.holder(locks.task(task["id"]))
    if not who or not who.get("pid"): raise Refused("no session is working %s" % task["id"])
    os.kill(who["pid"], signal.SIGTERM)
    end = time.time() + wait
    while time.time() < end:
        if not locks.live(task["id"]): return
        time.sleep(0.2)
    raise Refused("%s's runner (process %d) has not ended after %d seconds" % (task["id"], who["pid"], wait))


def watch(store: Store) -> list[str]:
    """Find runs whose runner is gone and say so in the store. Returns the tasks found crashed. Each run found is
    ended only while this holds its task's lock, and as the store has it then: a runner that ended its run normally
    and freed its lock meanwhile has said how it ended, and nothing is changed."""
    crashed = []
    for found in store.all("SELECT DISTINCT task_id FROM runs WHERE ended_at IS NULL AND kind = 'work'"):
        mine = locks.take(locks.task(found["task_id"]), task=found["task_id"], what="watching")
        if mine is None: continue                  # its runner is alive: the run is its to end
        try:
            for r in store.all("SELECT r.id, r.task_id, r.declared, r.workspace, r.task_kind, r.warn_limit, r.stop_limit, t.status FROM runs r "
                               "JOIN tasks t ON t.id = r.task_id WHERE r.ended_at IS NULL AND r.kind = 'work' AND r.task_id = %s", found["task_id"]):
                ended = "asking" if r["declared"] == "asking" and r["status"] == "asking" else "crashed"
                # running, or open again because its question was answered while its session ran: either way the session is gone
                sets = {"status": "open", "flag": "crashed: its session ended with nothing left running it"} if r["status"] in ("running", "open") else {}
                peak, measured = recovered(r)          # what its stream and its hooks kept, or nothing: not known
                _end(store, r["id"], r["task_id"], ended, peak, None, sets, was=("running", "open"), measured=measured)
                if sets: crashed.append(r["task_id"])
        finally:
            mine.release()
    return crashed


def status(store: Store) -> dict:
    """What is running now: each seat and shared lock with its holder, and each live session's size."""
    seats = int(records.setting(store, "seats")); out = {"seats": [], "editor": locks.holder(locks.EDITOR), "batch_unity": locks.holder(locks.BATCH_UNITY)}
    for n in range(1, max(seats, 8) + 1):
        h = locks.holder(locks.seat(n))
        if n > seats and not h: continue
        info = {"seat": n, "task": None}
        if h:
            info.update(locks.holder(locks.task(h.get("task", ""))) or {}, task=h.get("task"))
            d = os.path.join(locks.state_dir("runs"), info.get("run") or "-")
            try:
                with open(os.path.join(d, "usage.json")) as f: info["context"] = json.load(f)["context"]
                info["silent"] = int(time.time() - os.path.getmtime(os.path.join(d, "stream.jsonl")))
            except (OSError, ValueError): pass
        out["seats"].append(info)
    return out


def wip_limit(store: Store) -> int:
    """How many tasks may be in flight at once: the setting, or as many as there are seats."""
    v = records.setting(store, "wip_limit")
    return int(records.setting(store, "seats")) if v == "seats" else int(v)


def _seat_free(seats: int) -> bool:
    return any(locks.holder(locks.seat(n)) is None for n in range(1, seats + 1))


def _held(board, tid: str, roles: dict | None = None, taken: dict | None = None) -> str | None:
    """Why a task in the queue is passed over now, or None when nothing it needs is busy and a role can work it.
    Taken: the locks the starts before it in a pass would hold, each with the task that holds it (queue_view)."""
    t = board.tasks[tid]; why = board.not_ready(tid); taken = taken or {}
    if why: return "; ".join(why)
    mine = board.branch_owner(tid); busy = lambda i: locks.live(i) or locks.task(i) in taken
    if busy(tid) or (mine != tid and busy(mine)): return "a session or a review is in its folder"
    for need, lock, name in ((t["needs_editor"], locks.EDITOR, "the Unity Editor"), (t["needs_batch_unity"], locks.BATCH_UNITY, "batch Unity")):
        h = (locks.holder(lock) or ({"task": taken[lock]} if lock in taken else None)) if need else None
        if h is not None: return "%s is held by %s" % (name, h.get("task") or h.get("batch") or "another")
    return unrunnable(t["owner"], roles)


def unrunnable(owner: str, roles: dict | None = None) -> str | None:
    """Why no session can work an owner's tasks, as preflight refuses them: the roster has no agent that can run for
    it, itself or a stand-in. None when one can."""
    roles = roster.load() if roles is None else roles
    if roster.runs_as(owner, roles): return None
    return "nobody can work it yet: its owner is %s, which has no agent that can run (on the roster it is '%s')" % (
        owner, (roles.get(owner) or {}).get("status", "missing"))


def _over_limit(board, tid: str, flying, limit: int) -> str | None:
    """Why the work-in-progress limit holds a task of the queue now, or None: a fix is part of its task's flight, a task
    in flight already holds its place, and a P0 may go over the limit while nothing is over it yet (expedite)."""
    if board.queued_as(tid) == "fix" or tid in flying or len(flying) < limit or expedite(board, tid, flying, limit): return None
    return "the work-in-progress limit is reached: %d of %d tasks are in flight" % (len(flying), limit)


def _passed_over(board, tid: str, flying, limit: int, stopped: str | None, roles: dict, taken: dict | None = None) -> str | None:
    """Why the queue's pass passes a task over now, or None when it starts it: the one test _next and queue_view share.
    Stopped: why autopilot starts nothing of its own now (autopilot_stopped)."""
    return (_over_limit(board, tid, flying, limit) or _held(board, tid, roles, taken)
            or (stopped if board.waits_for_autopilot(tid) else None))


def day_start(now: datetime.datetime | None = None) -> datetime.datetime:
    """When today began, by this machine's clock, as the store keeps times: in UTC. Midnight is made in local time
    first and given its own offset, which on a day the clocks change is not the offset of now."""
    midnight = (now or datetime.datetime.now()).replace(hour=0, minute=0, second=0, microsecond=0)
    return midnight.astimezone(datetime.timezone.utc).replace(tzinfo=None)


def spent_today(store) -> float:
    """What the runs that ended today cost, in dollars: every kind of run, whoever started it."""
    row = store.one("SELECT COALESCE(SUM(cost_usd), 0) AS spent FROM runs WHERE ended_at >= %s", day_start())
    return float(row["spent"])


def autopilot_stopped(store) -> str | None:
    """Why autopilot may start nothing of its own now: switched off, or the day's spend cap reached. None when it may."""
    if records.setting(store, "autopilot") != "on": return "autopilot is off in settings"
    cap = records.setting(store, "day_spend_cap")
    if cap != "none" and (spent := spent_today(store)) >= float(cap):
        return "the day's spend cap is reached: $%.2f spent today of $%s" % (spent, cap)
    return None


def queue_view(store: Store, board=None) -> list[dict]:
    """The queue in order, as the next pass works it: each with whom it starts as, why it is passed over now, if it
    is: held, what it waits for itself, the autopilot setting or the usage stop; wip, the work-in-progress limit; and
    seat, no seat left for it; and starts, whether this pass starts it. It is worked out with the pass's own tests
    (_over_limit, _held and the autopilot gate, which _passed_over joins for the pass) on the board as each start before it in the pass leaves it: in flight, holding its folder, its
    areas, the shared locks it needs and a seat; after a reset of the usage window, only the first starts."""
    board = board or tasks.Board(store); stopped = autopilot_stopped(store); roles = roster.load(); out = []
    spent = usage.held(store) or _goes_first(store); trial = usage.state(store)["trial"]
    seats = int(records.setting(store, "seats")); free = sum(locks.holder(locks.seat(n)) is None for n in range(1, seats + 1))
    making = _making(board); limit = wip_limit(store); taken: dict = {}; first = None; ours = 0
    sim = copy.copy(board); sim.tasks = dict(board.tasks)      # the board as the starts before each task leave it
    for tid in board.queue():
        t = board.tasks[tid]; kind = board.queued_as(tid); fix = kind == "fix"; flying = set(sim.in_flight()) | making
        held = _held(sim, tid, roles, taken) or (stopped if board.waits_for_autopilot(tid) else None) or spent
        if not held and first: held = "the usage window has reset and one session goes first: %s's, which this pass starts" % first
        wip = _over_limit(sim, tid, flying, limit)
        seat = None if held or wip or free > 0 else "no seat is free: all %d are taken%s" % (seats, ", %d by the starts before it" % ours if ours else "")
        starts = not (held or wip or seat)
        if starts:                                 # what its start takes, as the pass reads the board afresh after it
            free -= 1; ours += 1; first = tid if trial else None
            sim.tasks[tid] = {**t, "status": "running"}
            taken[locks.task(tid)] = tid; taken[locks.task(board.branch_owner(tid))] = tid
            if t["needs_editor"]: taken[locks.EDITOR] = tid
            if t["needs_batch_unity"]: taken[locks.BATCH_UNITY] = tid
        out.append({"task": tid, "title": t["title"], "kind": kind, "by": board.starts_as(tid), "answered": not fix and tid in board.answered,
                    "fixes": t["parent_id"] if fix else None, "orders": board.inherited(tid, "orders") if kind == "orders" else None,
                    "priority": board.inherited(tid, "priority"), "held": held, "wip": wip, "seat": seat, "starts": starts})
    return out


def orders_where(board, tid: str) -> str:
    """Where a task's standing orders are set: on its page, by title, or on a task's tree."""
    kind, at = board.inherited_from(tid, "orders")
    return "on page %s" % board.pages[at]["title"] if kind == "page" else "on its own tree" if at == tid else "on %s's tree" % at


def why_start(board, tid: str, stopped: str | None, roles: dict | None = None) -> dict | None:
    """Why an open or deferred task will or won't start by itself, worked out from what the pass reads (queued_as):
    {starts, why}. starts says whether a pass starts it once its turn comes and what it needs is free. A fix of which
    task, George queued it, standing orders on which page or tree, or not eligible and why. Stopped: why autopilot
    starts nothing of its own now (autopilot_stopped). A task no role can work yet, or whose session has not exited,
    does not start. Roles: the roster, read once by a caller that asks for many tasks. None for a task neither open
    nor deferred."""
    t = board.tasks[tid]
    if t["status"] not in ("open", "deferred"): return None
    unready = "; ".join(board.not_ready(tid, areas=False))
    wait = lambda s: s + (", once it is ready: " + unready if unready else "")
    if t["owner"] == "george": return {"starts": False, "why": "it never starts by itself: it is George's own to do"}
    if (nobody := unrunnable(t["owner"], roles)): return {"starts": False, "why": "it does not start: " + nobody}
    if tid in board.working:                       # answered while its session runs: its runner still holds it
        return {"starts": False, "why": "not yet: its session is still running, and it starts again only once that session exits"}
    if t["origin"] == "review":
        if board.is_fix(tid) and t["status"] == "open": return {"starts": True, "why": wait("it fixes %s: it starts with its review loop" % t["parent_id"])}
        return {"starts": False, "why": "not eligible: a review's fix of a task no longer in review; George starts it"}
    why = board.queued_as(tid); orders = board.inherited(tid, "orders")
    if why == "george" or t["queued_at"] is not None: return {"starts": True, "why": wait("George queued it")}
    if why == "usage":
        said = "paused for usage: it resumes as %s" % board.starts_as(tid)
        if stopped and board.waits_for_autopilot(tid): return {"starts": False, "why": said + ", but " + stopped}
        return {"starts": True, "why": said}
    if orders in tasks.ORDERS_ON:
        said = "it starts by standing orders %s %s" % (orders, orders_where(board, tid))
        if stopped: return {"starts": False, "why": wait(said + ", but " + stopped)}
        return {"starts": True, "why": wait(said)}
    return {"starts": False, "why": "not eligible: standing orders are off %s; George starts it or queues it" % orders_where(board, tid)
            + ("; " + unready if unready else "")}


def _making(board) -> set[str]:
    """The queued new tasks whose runner holds them now: making their workspace, or running already, claimed since the
    board was read, so the board still has them queued and does not count them in flight. A lock held whose note is
    being rewritten says nothing yet, and counts too. A fix being made is not one: it is part of its task's flight,
    which is counted already."""
    return {i for i in board.queue() if board.tasks[i]["origin"] != "review"
            and (h := locks.holder(locks.task(i))) is not None and h.get("what") in (None, "starting", "running")}


def _next(store: Store, board, limit: int, tried: set) -> str | None:
    """The first task of the queue as it stands now that may start, one not tried already in this pass; None when
    none may (_passed_over). The fixes come first, and while the work-in-progress limit is reached nothing after them
    may start but a task in flight already, one stopped for usage, which resumes in the place it holds, and a P0 while
    nothing is over the limit yet. What standing orders start waits while the autopilot setting is off or the day's cap
    is reached; George's picks and the fixes do not. A task no role can work yet is passed over."""
    flying = set(board.in_flight()) | _making(board); stopped = autopilot_stopped(store); roles = roster.load()
    return next((tid for tid in board.queue() if tid not in tried and _passed_over(board, tid, flying, limit, stopped, roles) is None), None)


def dispatch(store: Store) -> list[dict]:
    """One pass of the queue, the one place a task is started from it (design document, 5.6). While a seat is free,
    the queue, worked out afresh from the store each time (Board.queue), is started in its order, a task whose needs
    are busy passed over. A run whose runner is gone is ended first, as board watch ends it, so it holds no place in
    flight. A new task starts only while fewer than the work-in-progress limit are in flight, or it is a P0 and nothing
    is over the limit yet; a fix of a task in flight is part of that task's flight. What standing orders start
    starts only while the autopilot setting is on and the day's runs have cost less than the day's spend cap. With BOARD_STARTS=off it starts nothing; while another pass runs, this one does nothing.
    A runner in the background is waited for only until it holds its seat, not while it makes its workspace; a task
    being made counts as in flight. Returns each start tried: {task, lines} for one started, {task, lines, pending,
    attempt} for one still making its workspace or whose runner has not said it holds a seat by the launch deadline, which ends
    the pass, and {task, refused} for one refused. Its attempt is what confirm waits on."""
    mode = os.environ.get("BOARD_STARTS", "unit")
    if mode == "off": return []
    mine = locks.take(locks.DISPATCH, what="starting from the queue")
    if mine is None: return []                     # another pass is starting tasks now
    try:
        watch(store)                               # a run whose runner is gone holds no place in flight: its task is flagged crashed
        use = usage.state(store)
        if use["stopped"]:                         # the usage stop holds: nothing starts, and what runs is stopped
            usage.stop_running(store); return []
        if use["trial"] and store.one("SELECT 1 AS x FROM runs WHERE kind = 'work' AND ended_at IS NULL"): return []
        seats = int(records.setting(store, "seats")); limit = wip_limit(store); did = []; tried = set()
        while _seat_free(seats) and not (use["trial"] and any(d.get("said") for d in did)):   # after the reset, one goes first
            board = tasks.Board(store)             # read afresh each time: a fix filed meanwhile is at the head now, a task started may hold an area
            tid = _next(store, board, limit, tried)
            if tid is None: break
            tried.add(tid); t = board.tasks[tid]; fix = t["origin"] == "review"
            by = board.starts_as(tid); why = board.queued_as(tid)
            place = str(t["queued_at"]) if why == "george" else None      # George's mark: claimed only while it is still on it
            orders = why == "orders"               # standing orders': claimed only while they and the autopilot setting let it, whoever it starts as
            try:
                preflight(store, tid, by, orders=orders)
                if mode == "inline": start(store, tid, by, queued=place, orders=orders); lines, attempt = ["started %s" % tid], None
                else: lines, attempt = launch(tid, by, place, orders=orders)
            except Refused as e:
                did.append({"task": tid, "refused": str(e)}); continue
            if lines[-1].startswith("refused: "):
                did.append({"task": tid, "refused": lines[-1][9:]}); continue
            if lines[-1] == UNSEATED:                # its runner has not said it holds a seat: which seats are free is not known now
                did.append({"task": tid, "lines": lines, "pending": True, "attempt": attempt, "said": "%s's runner has not said within %d seconds that it "
                            "holds a seat, so it is not known to be making its workspace: board status shows whether it starts" % (tid, LAUNCH_WAIT)})
                break
            if not lines[-1].startswith("started"):      # its runner holds its seat and is making its workspace: on to the next seat
                said = ("%s is making its workspace: it fixes what was sent back on %s" % (tid, t["parent_id"]) if fix else
                        "%s is making its workspace for autopilot: %s" % (tid, t["title"]) if by == "autopilot" else
                        "%s is making its workspace, from the queue: %s" % (tid, t["title"]))
                did.append({"task": tid, "lines": lines, "pending": True, "attempt": attempt, "said": said + ". It has not started yet: board status shows when it does"})
                continue
            said = ("%s started on its own: it fixes what was sent back on %s" % (tid, t["parent_id"]) if fix else
                    "%s started by autopilot: %s" % (tid, t["title"]) if by == "autopilot" else "%s started from the queue: %s" % (tid, t["title"]))
            did.append({"task": tid, "lines": lines, "said": said})
        return did
    finally:
        mine.release()


def started(did: list[dict]) -> list[str]:
    """What a pass started, and what it left making its workspace, one line each."""
    return [d["said"] for d in did if d.get("said")]


def request(store: Store, task_id: str, by: str = "george") -> dict:
    """board start, in the background: George's mark goes on the task and a pass runs at once, so it starts now if it
    is the next that can, and otherwise waits its turn in the queue. A mark put on only for this start comes off at its
    claim, whichever pass starts it: started by hand, it is not one of his picks, and after a question it waits for him. Returns
    {lines} when it started, else {place, of, why}."""
    preflight(store, task_id, by, queueing=True)   # what can be refused at once is refused here; what only makes it wait, waits
    if by != "george": raise Refused("only a pass of the queue starts a task as autopilot: board start without --here starts it as George")
    tid = tasks.get(store, task_id)["id"]
    tasks.enqueue(store, tid, once=True)           # its claim takes the mark off again, however long it waits
    did = dispatch(store); mine = next((d for d in did if d["task"] == tid), {})
    out = {"started": [d["said"] for d in did if d.get("said") and d["task"] != tid]}
    if mine.get("pending"):                        # the pass went on to other seats; this command waits for its own start
        try: mine["lines"] = confirm(mine["attempt"])
        except Refused as e: mine = {"task": tid, "refused": str(e)}
    if mine.get("lines"): return dict(out, lines=mine["lines"])
    view = queue_view(store); order = [q["task"] for q in view]
    if tid not in order: return dict(out, lines=["%s is no longer in the queue: board show %s says where it is" % (tid, tid)])
    me = view[order.index(tid)]; seats = int(records.setting(store, "seats"))
    why = (mine.get("refused") or me["held"]
           or (not _seat_free(seats) and "no seat is free: all %d are taken" % seats)
           or (me["kind"] != "fix" and tid not in (flying := (b := tasks.Board(store)).in_flight()) and len(flying) >= wip_limit(store)
               and not expedite(b, tid, flying, wip_limit(store))
               and "the work-in-progress limit is reached: %d of %d tasks are in flight" % (len(flying), wip_limit(store)))
           or (os.environ.get("BOARD_STARTS") == "off" and "starts are off here (BOARD_STARTS=off)")
           or (locks.holder(locks.DISPATCH) is not None and "another pass is starting tasks now; it or the next one starts this")
           or "the tasks before it start first")
    return dict(out, place=order.index(tid) + 1, of=len(order), why=why)


class Attempt(NamedTuple):
    """One background launch of a task's runner: its systemd unit and the progress note only that runner writes. A
    retry of the same task is another attempt, with a unit and a note of its own, so what one says is never read as
    the other's."""
    task: str
    unit: str
    note: str


def _said(note: str) -> list[str]:
    try:
        with open(note) as f: return f.read().splitlines()
    except OSError: return []


def _final(lines: list[str]) -> bool: return bool(lines) and lines[-1].startswith(("started", "refused"))


def _drop(note: str) -> None:
    try: os.unlink(note)
    except OSError: pass


NOTE_DAYS = 1                                      # a note no one confirmed is dropped by a launch this many days on
LAUNCH_WAIT = 120                                  # the seconds a launch waits for its runner to hold its seat, or be refused
UNSEATED = "the runner has not said it holds a seat yet"


def launch(task_id: str, by: str = "george", queued: str | None = None, wait: float | None = None, orders: bool = False) -> tuple[list[str], Attempt]:
    """Start a task's runner in the background, as its own systemd unit, so it outlives this terminal, and wait only
    until the runner holds its seat or is refused: making the workspace can take minutes, and a pass does not wait for
    it before it starts the next task. Returns the runner's progress lines and the attempt: the last line says it
    started, why it was refused, or, while its workspace is made, not yet started (confirm waits for that, given the
    attempt); UNSEATED alone when the runner has said nothing by the deadline. Queued names its place; orders, that
    standing orders let it start (preflight)."""
    starts = locks.state_dir("starts")
    for n in os.listdir(starts):                   # notes of attempts no one confirmed, long over
        try:
            if time.time() - os.path.getmtime(os.path.join(starts, n)) > NOTE_DAYS * 86400: os.unlink(os.path.join(starts, n))
        except OSError: pass
    unit = "board-run-%s-%d" % (task_id, time.time_ns())          # one of its own for each attempt, a retry in the same second too
    a = Attempt(task_id, unit, os.path.join(starts, unit))
    keep = [k for k in os.environ if k.startswith("BOARD_") or k in ("PATH", "DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "LANG")]
    cmd = ["systemd-run", "--user", "--collect", "--quiet", "--unit", unit, "--working-directory", ROOT,
           "-p", "KillMode=mixed", "-p", "TimeoutStopSec=60", "-p", "EnvironmentFile=-" + ENV_FILE,
           *["--setenv=%s=%s" % (k, os.environ[k]) for k in keep],
           sys.executable, "-m", "board.cli", "start", task_id, "--here", "--by", by, "--note", a.note,
           *(["--queued", queued] if queued else []), *(["--orders"] if orders else [])]
    try: p = subprocess.run(cmd, capture_output=True, text=True)
    except OSError as e: raise Refused("systemd-run is not here (%s). Start it in this terminal with --here" % e) from e
    if p.returncode != 0: raise Refused("the runner could not be started in the background: %s" % p.stderr.strip()[-300:])
    end = time.time() + (LAUNCH_WAIT if wait is None else wait)     # the runner's first line comes once it holds its locks, or is refused
    while time.time() < end:
        lines = _said(a.note)
        if lines:
            if _final(lines): _drop(a.note)
            return lines, a
        if not _active(unit):
            time.sleep(0.5)                        # it has ended: one last look at what it said
            lines = _said(a.note); _drop(a.note)
            if lines: return lines, a
            raise Refused("the runner ended before the session started. journalctl --user -u %s shows why" % unit)
        time.sleep(0.3)
    return [UNSEATED], a


def _active(unit: str) -> bool:
    return subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode == 0


def confirm(a: Attempt, wait: float = 900) -> list[str]:
    """Wait for a background launch left making its workspace, or not yet seated, to start its session or be refused.
    Only that attempt's own unit and note are read: a retry of the same task started meanwhile is another attempt.
    Returns its progress lines, the last of which says it started; refused, or ended without saying either, raises
    Refused."""
    end = time.time() + wait                       # a new workspace of the whole game can take minutes
    while time.time() < end:
        lines = _said(a.note)
        if not _final(lines) and not _active(a.unit):
            time.sleep(0.5); lines = _said(a.note)      # it has ended: one last look at what it said
            if not _final(lines):
                _drop(a.note)
                raise Refused("the runner of %s ended before the session started. journalctl --user -u %s shows why" % (a.task, a.unit))
        if _final(lines):
            _drop(a.note)
            if lines[-1].startswith("refused: "): raise Refused(lines[-1][9:])
            return lines
        time.sleep(0.3)
    lines = _said(a.note)
    return lines + (["still making the workspace: board status shows when it starts"] if lines else
                    ["its runner has not said it holds a seat yet: board status shows whether it starts"])
