"""The runner: starts one fresh headless session for a task, follows it, and after it exits decides how it ended.

One runner process lives exactly as long as its session. It holds the task's lock, a seat, and the editor or batch
Unity lock if the task needs one, so all of them are free the moment it ends, however it ends. Hooks inside the
session only nudge: what happened to the task is decided here, after the session has exited (design document, 5).
Spec: docs/reference/specs/runner.md.
"""
from __future__ import annotations

import ctypes, json, os, signal, subprocess, sys, threading, time, uuid

from board import context, locks, records, reviews, roster, session, tasks, workspace
from board.store import Refused, Store, now

ROOT = session.ROOT
# Keys and addresses the sessions' tools need (an API key for a program a task drives, say), one NAME=value a line.
# George writes this file himself; the board passes it to each runner and never reads or prints it.
ENV_FILE = os.path.join(os.path.expanduser("~"), ".config", "arpg-board", "env")


def preflight(store: Store, task_id: str, by: str = "george"):
    """Refuse a task that can't start. Returns (the board, the task, the role its session runs as, that role)."""
    task = tasks.get(store, task_id); board = tasks.Board(store)
    if by == "autopilot" and task["origin"] != "review" and not board.autopilot_may(task["id"]):   # a review's fix goes on with its loop
        raise Refused("autopilot may not start %s: its standing orders are off. George can start it, or switch its tree or "
                      "page on with: board orders <task or page> copy" % task["id"])
    if by == "autopilot" and task["owner"] == "george":                   # George's own work, whatever its orders or priority
        raise Refused("autopilot never starts %s: it is George's own to do" % task["id"])
    if by == "autopilot" and task["origin"] != "review" and records.setting(store, "autopilot") != "on":
        raise Refused("autopilot may not start %s: autopilot is off in settings" % task["id"])
    why = board.not_ready(task["id"])
    if why: raise Refused("%s can't start: %s" % (task["id"], "; ".join(why)))
    if records.setting(store, "sandbox") == "on" and session.sandbox_missing():
        raise Refused("the sandbox is on in settings and %s is not installed. Install it, or run: board settings sandbox off"
                      % " and ".join(session.sandbox_missing()))
    roles = roster.load(); name = roster.runs_as(task["owner"], roles)
    if not name:
        raise Refused("nobody can work %s yet: its owner is %s, which has no agent that can run (on the roster it is '%s')"
                      % (task["id"], task["owner"], roles[task["owner"]]["status"]))
    return board, task, name, roles[name]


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


def open_run(store: Store, board, task: dict, role_name: str, role: dict, folder: str, branch: str, by: str) -> dict:
    """Write the session's files and record the run. From here the task is running."""
    run_id = str(uuid.uuid4()); d = locks.state_dir("runs", run_id)
    earlier = workspace.commits(folder)
    _write(os.path.join(d, "system-prompt.md"), context.system_prompt(store, board, task, role, folder))
    _write(os.path.join(d, "first-message.md"), context.first_message(store, board, task, role_name, earlier, branch))
    reads = [records.path_setting(store, "game_repo")] if task["repo"] == "board" else []      # a board task may read the game
    reads.append(os.path.join(ROOT, "skills"))     # every role may read every skill: each one's first section says what it covers
    git_folder = workspace.git(folder, "rev-parse", "--path-format=absolute", "--git-common-dir") if records.setting(store, "sandbox") == "on" else None
    _write(os.path.join(d, "settings.json"), json.dumps(session.settings(
        folder, reads, role.get("commands", ()), git_folder, records.setting(store, "sandbox_sockets") == "open"), indent=1))
    run = {"id": run_id, "task": task["id"], "role": role_name, "folder": folder, "branch": branch, "dir": d, "by": by,
           "warn": int(records.setting(store, "context_warn")), "stop": int(records.setting(store, "context_stop")),
           "helper_cap": int(records.setting(store, "helper_sessions")), "sandbox": git_folder is not None,
           "command": session.command(run_id, d, records.setting(store, "model." + role_name), records.setting(store, "effort." + role_name),
                                      records.setting(store, "max_turns"), records.setting(store, "task_spend_cap"), git_folder is not None,
                                      mcp if os.path.isfile(mcp := os.path.join(folder, ".mcp.json")) else None)}
    _usage(run, 0)
    with store.change("run.start", task["id"], run=run_id, role=role_name, by=by, folder=folder) as (cur, _):
        cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, workspace) VALUES (%s, %s, 'work', %s, %s, %s, %s)",
                    (run_id, task["id"], role_name, by, now(), folder))
        now_board = tasks.Board(_Reading(cur))     # the board as this claim's own transaction sees it
        why = now_board.not_ready(task["id"])      # flagged, asked about or made to wait while its workspace was made: it does not start
        if why: raise Refused("%s can't start: %s" % (task["id"], "; ".join(why)))
        if by == "autopilot" and task["origin"] != "review":      # switched off while the workspace was made: it starts nothing
            cur.execute("SELECT value FROM settings WHERE name = 'autopilot'")
            if (cur.fetchone() or {}).get("value") != "on": raise Refused("autopilot may not start %s: autopilot was switched off" % task["id"])
            if not now_board.autopilot_may(task["id"]):     # its orders switched off meanwhile: it does not start
                raise Refused("autopilot may not start %s: its standing orders were switched off while its workspace was made" % task["id"])
        cur.execute("UPDATE tasks SET status = 'running', started_by = %s, branch = %s WHERE id = %s AND status = 'open' AND owner = %s",
                    (by, branch, task["id"], task["owner"]))      # the owner its role was worked out from: reassigned meanwhile, it does not start
        if cur.rowcount != 1: raise Refused("%s changed while its workspace was being made: it is no longer open, or no longer %s's" % (task["id"], task["owner"]))
    return run


class _Reading:
    """Reads through a transaction's own cursor, so a Board built on it sees what the transaction sees."""
    def __init__(self, cur): self.cur = cur
    def all(self, sql, *args) -> list[dict]:
        self.cur.execute(sql, args); return list(self.cur.fetchall())


def _usage(run: dict, context_now: int) -> None:
    _write(os.path.join(run["dir"], "usage.json"), json.dumps(
        {"context": context_now, "warn": run["warn"], "stop": run["stop"], "helper_cap": run["helper_cap"], "sandbox": run["sandbox"]}))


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
    seen = {"result": None, "peak": 0, "stopped": False, "exit": None}
    with open(os.path.join(run["dir"], "first-message.md")) as first, open(os.path.join(run["dir"], "stream.jsonl"), "w") as log:
        try:
            proc = subprocess.Popen(run["command"], cwd=run["folder"], env=env, stdin=first, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, start_new_session=True, preexec_fn=_die_with_parent)
        except OSError as e:
            seen["exit"] = "could not start Claude Code: %s" % e
            return seen

        def end_session(signum=None, frame=None):
            seen["stopped"] = True
            try: os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError: return
            def kill():
                try: os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError: pass
            t = threading.Timer(20, kill); t.daemon = True; t.start()
        old = {}
        if threading.current_thread() is threading.main_thread():
            for s in (signal.SIGTERM, signal.SIGINT): old[s] = signal.signal(s, end_session)
        try:
            for line in proc.stdout:
                log.write(line); log.flush()
                try: ev = json.loads(line)
                except ValueError: continue
                if not isinstance(ev, dict): continue
                if ev.get("type") == "assistant" and not ev.get("parent_tool_use_id"):     # a helper's size is not this session's
                    u = (ev.get("message") or {}).get("usage") or {}
                    size = (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
                    if size:
                        seen["peak"] = max(seen["peak"], size); _usage(run, size)
                elif ev.get("type") == "result":
                    seen["result"] = ev
            seen["exit"] = proc.wait()
        finally:
            proc.stdout.close()
            for s, h in old.items(): signal.signal(s, h)
    return seen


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
    if seen["stopped"]:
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
    was = ("running", "open") if out["ended"] in ("done", "split") else ("running",)    # an answer mid-session leaves it open
    _end(store, run["id"], task["id"], out["ended"], seen["peak"], cost, sets, was, commit=out.get("commit"))
    if sets.get("status") == "review" or (task["origin"] == "review" and sets.get("status") == "closed"):
        out["review"] = workspace.branch_task(tasks.Board(store), task["id"])["id"]       # pushed work, or a fix round ended: review it
    return out


def _end(store: Store, run_id: str, task_id: str, ended: str, peak, cost, sets: dict, was=("running",), commit: str | None = None) -> None:
    said = {k: v for k, v in sets.items() if k in ("flag", "pull_request")}
    if commit: said["commit"] = commit             # the commit it pushed: landing asks whether a merge took it
    with store.change("run.end", task_id, run=run_id, ended=ended, **said) as (cur, _):
        cur.execute("UPDATE runs SET ended_at = %s, ended_as = %s, context_peak = %s, cost_usd = %s WHERE id = %s", (now(), ended, peak or None, cost, run_id))
        if sets:                                   # only a task still running is ours to move: George may have closed it by hand
            cur.execute("UPDATE tasks SET %s WHERE id = %%s AND status IN (%s)" % (", ".join(k + " = %s" for k in sets), ", ".join("'%s'" % w for w in was)),
                        (*sets.values(), task_id))


def start(store: Store, task_id: str, by: str = "george", say=lambda text: None) -> dict:
    """Run a task's session from start to finish in this process. Returns how it ended."""
    board, task, role_name, role = preflight(store, task_id, by)
    held = take_locks(store, task, workspace.branch_task(board, task["id"])["id"])
    try:
        say("making the workspace")
        folder, branch = workspace.prepare(store, board, task)
        run = open_run(store, board, task, role_name, role, folder, branch, by)
        mine, seat = held[1], held[2]              # held[0] is the board's code, shared
        mine.say(task=task["id"], run=run["id"], what="running", role=role_name, folder=folder, since=int(time.time()))
        say("started %s as %s in seat %s (run %s)" % (task["id"], role_name, seat.name.split("-")[1], run["id"][:8]))
        try:
            if run["sandbox"]: session.stand_ins(folder)
            seen = follow(store, run)
            if run["sandbox"]: session.stand_ins(folder, remove=True)
            out = finish(store, run, seen)
        except BaseException as e:                 # the runner itself failed: leave the task where George will see it
            try: _end(store, run["id"], task["id"], "crashed", None, None, {"status": "open", "flag": "crashed: the runner failed: %s" % str(e)[:200]})
            except Exception: pass
            raise
        finally:
            if run["sandbox"]: session.stand_ins(folder, remove=True)
            if task["needs_editor"]:               # the session is over: clear the editor's folder before its lock is freed
                try: workspace.leave(store, folder)
                except Exception: pass             # the next editor task's start does it instead
    finally:
        for l in held: l.release()
    if out.get("review"): reviews.begin(store, out["review"])     # pushed work, or a fix round ended: the review takes the task's lock itself
    return out


def push(store: Store, task_id: str) -> int:
    """Finish what the runner could not: push a done task's branch and open its pull request."""
    task = tasks.get(store, task_id)
    if task["status"] != "open" or not (task["flag"] or "").startswith("not pushed"):
        raise Refused("%s is not waiting for a push: only a task flagged 'not pushed' is" % task["id"])
    folder = os.path.join(records.path_setting(store, "workspaces"), workspace.branch_task(tasks.Board(store), task["id"])["id"])
    if task["needs_editor"]: folder = records.path_setting(store, "editor_checkout")
    try: number = _publish(store, task, folder, task["branch"])
    except workspace.GitFailed as e: raise Refused("the push failed again: %s" % e) from e
    with store.change("task.push", task["id"], pull_request=number) as (cur, _):
        cur.execute("UPDATE tasks SET status = 'review', flag = NULL, pull_request = %s WHERE id = %s", (number, task["id"]))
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
    """Find runs whose runner is gone and say so in the store. Returns the tasks found crashed."""
    crashed = []
    for r in store.all("SELECT r.id, r.task_id, r.declared, t.status FROM runs r JOIN tasks t ON t.id = r.task_id WHERE r.ended_at IS NULL AND r.kind = 'work'"):
        if locks.live(r["task_id"]): continue
        ended = "asking" if r["declared"] == "asking" and r["status"] == "asking" else "crashed"
        sets = {"status": "open", "flag": "crashed: its session ended with nothing left running it"} if r["status"] == "running" else {}
        _end(store, r["id"], r["task_id"], ended, None, None, sets)
        if sets: crashed.append(r["task_id"])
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


def loops(store: Store, only: list[str] | None = None) -> list[str]:
    """Start each review fix task that can start now (a seat and what it needs are free). Its task is in review, so
    the start that began the task began its review loop too; the fix is started as by whoever started the task. A
    follow-up for minor points is new work, and waits for a start like any other."""
    mode = os.environ.get("BOARD_STARTS", "unit")
    if mode == "off": return []
    rows = store.all("SELECT f.id, p.id AS parent, p.started_by FROM tasks f JOIN tasks p ON p.id = f.parent_id "
                     "WHERE f.origin = 'review' AND f.status = 'open' AND p.status = 'review' ORDER BY f.created_at, f.id")
    seats = int(records.setting(store, "seats")); did = []
    for r in rows:
        if only is not None and r["id"] not in only: continue
        if all(locks.holder(locks.seat(n)) is not None for n in range(1, seats + 1)): break
        if locks.live(r["id"]) or locks.live(r["parent"]): continue          # a session or a review is in its folder
        try: preflight(store, r["id"])
        except Refused: continue                    # flagged, deferred, waiting: it starts when that clears
        by = r["started_by"] or "george"
        try:
            if mode == "inline": start(store, r["id"], by); said = "started"
            else: said = launch(r["id"], by)[-1]
        except Refused: continue
        if said.startswith("refused"): continue
        did.append("%s started on its own: it fixes what was sent back on %s" % (r["id"], r["parent"]))
    return did


def autopilot(store: Store) -> list[str]:
    """One pass of autopilot (design document, 5.6): while a seat is free, start the highest-priority ready task whose
    standing orders are copy or design and whose resources are free. It never starts a task George owns, and leaves a
    review's fix tasks to their loop. It decides nothing else. Off in settings, or with BOARD_STARTS=off, it starts nothing."""
    mode = os.environ.get("BOARD_STARTS", "unit")
    if mode == "off" or records.setting(store, "autopilot") != "on": return []
    board = tasks.Board(store); seats = int(records.setting(store, "seats")); did = []
    for tid in board.ready_in_order():
        t = board.tasks[tid]
        if t["owner"] == "george" or t["origin"] == "review" or not board.autopilot_may(tid): continue
        if all(locks.holder(locks.seat(n)) is not None for n in range(1, seats + 1)): break
        if records.setting(store, "autopilot") != "on": break     # switched off during this pass: the starts so far stand
        if locks.live(tid): continue
        if t["needs_editor"] and locks.holder(locks.EDITOR) is not None: continue
        if t["needs_batch_unity"] and locks.holder(locks.BATCH_UNITY) is not None: continue
        try:
            preflight(store, tid, "autopilot")     # read afresh: a task started earlier in this pass may now hold an area
            if mode == "inline": start(store, tid, "autopilot"); said = "started"
            else: said = launch(tid, "autopilot")[-1]
        except Refused: continue
        if said.startswith("refused"): continue
        did.append("%s started by autopilot: %s" % (tid, t["title"]))
    return did


def launch(task_id: str, by: str = "george") -> list[str]:
    """Start a task's runner in the background, as its own systemd unit, so it outlives this terminal. Returns its
    progress lines, the last of which says it started or why it was refused."""
    note = os.path.join(locks.state_dir("starts"), task_id)
    try: os.unlink(note)
    except OSError: pass
    unit = "board-run-%s-%d" % (task_id, int(time.time()))
    keep = [k for k in os.environ if k.startswith("BOARD_") or k in ("PATH", "DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "LANG")]
    cmd = ["systemd-run", "--user", "--collect", "--quiet", "--unit", unit, "--working-directory", ROOT,
           "-p", "KillMode=mixed", "-p", "TimeoutStopSec=60", "-p", "EnvironmentFile=-" + ENV_FILE,
           *["--setenv=%s=%s" % (k, os.environ[k]) for k in keep],
           sys.executable, "-m", "board.cli", "start", task_id, "--here", "--by", by, "--note", note]
    try: p = subprocess.run(cmd, capture_output=True, text=True)
    except OSError as e: raise Refused("systemd-run is not here (%s). Start it in this terminal with --here" % e) from e
    if p.returncode != 0: raise Refused("the runner could not be started in the background: %s" % p.stderr.strip()[-300:])
    lines, end = [], time.time() + 900             # a new workspace of the whole game can take minutes
    while time.time() < end:
        try:
            with open(note) as f: lines = f.read().splitlines()
        except OSError: lines = []
        if lines and lines[-1].startswith(("started", "refused")): return lines
        if subprocess.run(["systemctl", "--user", "is-active", "--quiet", unit]).returncode != 0:
            time.sleep(0.5)                        # it has ended: one last look at what it said
            with open(note) if os.path.exists(note) else open(os.devnull) as f: lines = f.read().splitlines()
            if lines and lines[-1].startswith(("started", "refused")): return lines
            raise Refused("the runner ended before the session started. journalctl --user -u %s shows why" % unit)
        time.sleep(0.3)
    return lines + ["still making the workspace: board status shows when it starts"]
