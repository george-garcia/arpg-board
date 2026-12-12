"""The board's page: a local web page over the store. It reads the store, and every button runs a board command,
the same one George would type, so the page decides nothing. Spec: docs/reference/specs/page.md.

    board page [--port 3313]     # serves http://127.0.0.1:3313 on this machine only
"""
from __future__ import annotations

import json, os, re, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from board import batch, landing, locks, records, roster, runlog, runner, tasks, update, usage, workspace
from board.store import Refused, Store

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, "board", "page.html")
PORT = 3313
CHECKS_WAIT = 5                  # seconds the Settings view waits for GitHub's check names before it uses those kept before

# What the page's buttons may run. Each is a board command; nothing else can be run from the page.
ACTIONS = {"rule", "start", "stop", "answer", "flag", "unflag", "defer", "undefer", "owner", "priority", "orders", "work", "move",
           "wait", "unwait", "review", "land", "tidy", "settings", "repo", "needs", "watch", "queue", "unqueue"}
REFUSED_ARGS = ("--here", "--by", "--note")       # a start from the page always runs in the background, as George's

PROBLEM_FLAGS = ("ended badly", "crashed", "stopped", "not pushed", "closed without merging")
PROBLEM_STAGES = ("Crashed", "Review failed", "Review stuck", "CI failed")


def kind(stage: str, flag: str | None = None) -> str:
    """The colour a stage is shown in."""
    if stage.startswith(PROBLEM_STAGES) or (flag or "").startswith(PROBLEM_FLAGS): return "problem"
    if stage == "Done": return "done"
    if stage in ("Closed, not done", "Closed, not known if done"): return "waiting"
    if stage == "Ready": return "ready"
    if stage.startswith(("Running", "Being reviewed", "Landing")): return "active"
    if stage == "Asking": return "asking"
    if stage.startswith(("Fixes needed", "Waiting for your merge")): return "you" if stage.startswith("Waiting for your") else "attention"
    if stage.startswith(("Waiting for the next batch", "Waiting for its review", "Waiting for CI", "Fixed")): return "review"
    return "waiting"


_urls: dict[str, str] = {}
def pr_url(store: Store, t: dict) -> str | None:
    if not t.get("pull_request"): return None
    try: repo = workspace.repo_of(store, t)
    except Refused: return None
    if repo not in _urls:
        try: u = workspace.git(repo, "remote", "get-url", "origin")
        except workspace.GitFailed: u = ""
        u = re.sub(r"^https://[^@/]+@", "https://", u); u = re.sub(r"^git@github\.com:", "https://github.com/", u)
        _urls[repo] = u[:-4] if u.endswith(".git") else u
    return "%s/pull/%d" % (_urls[repo], t["pull_request"]) if _urls[repo] else None


def _node(board, tid: str, stopped: str | None, roles: dict) -> dict:
    t = board.tasks[tid]; stage = board.stage_of(tid); kids = board.children.get(tid, [])
    rest = [c for c in kids if board.tasks[c]["origin"] != "split"]; steps = [c for c in kids if board.tasks[c]["origin"] == "split"]
    children = [_node(board, c, stopped, roles) for c in rest + steps]
    pr = board.inherited(tid, "priority")
    return {"id": tid, "title": t["title"], "owner": t["owner"], "status": t["status"], "origin": t["origin"], "stage": stage,
            "kind": kind(stage, t["flag"]), "flag": t["flag"], "priority": pr, "own_priority": t["priority"], "needs": tasks.needs_of(t),
            "repo": t["repo"], "waits": board.waits.get(tid, []), "start": runner.why_start(board, tid, stopped, roles), "children": children, "size": 1 + sum(c["size"] for c in children),
            "all_done": t["status"] == "closed" and all(c["all_done"] for c in children)}


def _fold(n: dict, shown, whole: bool = False) -> dict:
    """Finished work folds into its parent: a child whose whole subtree is closed is left out and counted in its
    parent's "finished", unless all finished work is shown or this parent's fold was opened. Opening a fold shows
    every task it counted, so each finished subtree it held is shown whole."""
    opened = whole or shown is True or n["id"] in shown
    n["finished"] = 0 if opened else sum(c["size"] for c in n["children"] if c["all_done"])
    n["children"] = [_fold(c, shown, opened and c["all_done"]) for c in n["children"] if opened or not c["all_done"]]
    return n


def pages(store: Store) -> dict:
    board = tasks.Board(store); count: dict[str, list[int]] = {}
    for tid, t in board.tasks.items():
        page, _ = board.place_of(tid); c = count.setdefault(page, [0, 0, 0])
        c[0] += 1
        if t["status"] != "closed": c[1] += 1
        if kind(board.stage_of(tid), t["flag"]) in ("problem", "you", "asking") and t["status"] != "closed": c[2] += 1
    return {"pages": [{"id": pid, "title": p["title"], "orders": p["orders"], "priority": p["priority"], "tasks": count.get(pid, [0])[0],
                       "open": count.get(pid, [0, 0])[1], "needs_you": count.get(pid, [0, 0, 0])[2]} for pid, p in board.pages.items()],
            "needs_you": len(needs_you(store, board)["items"])}


def tree(store: Store, page_id: str, finished: bool = False, unfold=()) -> dict:
    """A page's trees, finished work folded (page 3.7). finished shows all of it; unfold opens the folds of the
    tasks named, and naming the page itself shows its trees whose every task is closed."""
    board = tasks.Board(store); p = tasks.get_page(store, page_id)
    shown = True if finished else set(unfold)
    stopped = runner.autopilot_stopped(store); roles = roster.load(); roots = [_node(board, r, stopped, roles) for r in board.roots(page_id)]
    opened = shown is True or p["id"] in shown
    hidden = [] if opened else [r for r in roots if r["all_done"]]
    keep = [r for r in roots if opened or not r["all_done"]]
    return {"page": {"id": p["id"], "title": p["title"], "orders": p["orders"], "priority": p["priority"], "description": p["description"]},
            "roots": [_fold(r, shown, opened and r["all_done"]) for r in keep], "finished": {"trees": len(hidden), "tasks": sum(r["size"] for r in hidden)}}


def _reveal(board, tid: str) -> list[str]:
    """What must be unfolded for a task to be drawn: the parent whose fold holds it, or its page when its whole tree is
    finished (page 3.7). Nothing when it is drawn as it is."""
    done: dict[str, bool] = {}
    def all_done(x: str) -> bool:
        if x not in done: done[x] = board.tasks[x]["status"] == "closed" and all(all_done(c) for c in board.children.get(x, []))
        return done[x]
    chain = [tid]
    while board.shown_under(board.tasks[chain[-1]]): chain.append(board.tasks[chain[-1]]["parent_id"])
    chain.reverse()                                   # from its root down to it
    for i, x in enumerate(chain):
        if all_done(x): return [board.place_of(tid)[0]] if i == 0 else [chain[i - 1]]
    return []


SEARCH_SHOWN = 30
def search(store: Store, q: str) -> dict:
    """Every task on every page that the words find, finished work too (page 3.8): an id or a retired board's id first,
    then a title holding the words as typed, then one holding every word, then one whose body does. Each says where it
    sits and what must be unfolded to draw it."""
    q = " ".join((q or "").split()).lower(); words = q.split()
    if not q: return {"q": q, "hits": [], "total": 0}
    board = tasks.Board(store); found = []
    in_body = {w: {r["id"] for r in store.all("SELECT id FROM tasks WHERE LOCATE(%s, LOWER(body)) > 0", w)} for w in set(words)}
    for tid, t in board.tasks.items():
        ids = [tid.lower()] + ([t["source"].lower()] if t["source"] else [])
        title = t["title"].lower(); near = " ".join([title, tid.lower(), (t["source"] or "").lower(), t["owner"].lower()])
        if q in ids: tier = 0
        elif any(i.startswith(q) for i in ids): tier = 1
        elif q in title: tier = 2
        elif all(w in near for w in words): tier = 3
        elif all(w in near or tid in in_body[w] for w in words): tier = 4
        else: continue
        found.append((tier, t["status"] == "closed", title, tid))
    found.sort()
    hits = []
    for _, _, _, tid in found[:SEARCH_SHOWN]:
        t = board.tasks[tid]; page_id, _ = board.place_of(tid); stage = board.stage_of(tid)
        hits.append({"id": tid, "title": t["title"], "owner": t["owner"], "source": t["source"], "stage": stage, "kind": kind(stage, t["flag"]),
                     "page": {"id": page_id, "title": board.pages[page_id]["title"]}, "reveal": _reveal(board, tid)})
    return {"q": q, "hits": hits, "total": len(found)}


def task(store: Store, tid: str) -> dict:
    t = tasks.get(store, tid); board = tasks.Board(store); tid = t["id"]
    page, under = board.place_of(tid); stage = board.stage_of(tid)
    up, x = [], board.tasks[tid]
    while x["parent_id"]:
        x = board.tasks[x["parent_id"]]; up.append({"id": x["id"], "title": x["title"], "stage": board.stage_of(x["id"])})
    runs = store.all("SELECT id, kind, role, started_by, started_at, ended_at, ended_as, context_peak, cost_usd FROM runs WHERE task_id = %s ORDER BY started_at", tid)
    for r in runs:
        r["log"] = os.path.exists(os.path.join(locks.state_dir("runs", r["id"]), "stream.jsonl"))
        r["cost_usd"] = float(r["cost_usd"]) if r["cost_usd"] is not None else None
    pr = board.inherited(tid, "priority")
    return {"id": tid, "title": t["title"], "body": t["body"], "owner": t["owner"], "status": t["status"], "origin": t["origin"],
            "stage": stage, "kind": kind(stage, t["flag"]), "flag": t["flag"], "not_ready": board.not_ready(tid) if t["status"] != "closed" else [],
            "page": {"id": page, "title": board.pages[page]["title"]}, "under": under, "ancestors": up, "moved": bool(t["parent_id"] and not under),
            "children": [{"id": c, "title": board.tasks[c]["title"], "stage": board.stage_of(c), "kind": kind(board.stage_of(c), board.tasks[c]["flag"]),
                          "origin": board.tasks[c]["origin"]} for c in board.children.get(tid, [])],
            "waits": [{"id": w, "title": board.tasks[w]["title"], "stage": board.stage_of(w)} for w in board.waits.get(tid, [])],
            "priority": pr, "own_priority": t["priority"], "orders": board.inherited(tid, "orders"), "own_orders": t["orders"],
            "orders_from": runner.orders_where(board, tid), "start": runner.why_start(board, tid, runner.autopilot_stopped(store)), "work": board.work_page(tid),
            "needs": tasks.needs_of(t), "can_need": {**tasks.SHARED, **tasks.AREAS}, "ever_started": tasks.ever_started(store, t), "repo": t["repo"], "source": t["source"], "split_why": t["split_why"], "split_checked": t["split_checked"],
            "outcome": t["outcome"], "branch": t["branch"], "pull_request": t["pull_request"], "pr_url": pr_url(store, t),
            "clashes": (landing.seen(tid).get("clashes") or {}) if t["status"] == "review" else {},
            "questions": [dict(q, proposals=put_to_george(store, q)) for q in
                          store.all("SELECT id, title, body, proposals, state, answer, asked_at, answered_at FROM questions WHERE task_id = %s ORDER BY asked_at", tid)],
            "findings": store.all("SELECT id, severity, state, text, fix_task_id FROM findings WHERE task_id = %s ORDER BY state = 'open' DESC, severity, id", tid),
            "runs": runs, "live": locks.live(tid), "before": bool(tasks.before(store, tid)),
            "created_by": t["created_by"], "created_at": t["created_at"], "closed_at": t["closed_at"]}


def put_to_george(store: Store, q: dict) -> list[dict]:
    """The proposals a question puts to George, each with its words, what it replaces and how it stands now: his
    answer accepts, refuses or leaves each one still waiting."""
    from board import questions, rules as rulebook
    out = []
    for r in questions.proposals_of(store, q):
        old = rulebook.get(store, r["replaces"]) if r["replaces"] else None
        out.append({"id": r["id"], "label": rulebook.label(r), "section": r["section"], "why": r["why"], "task_id": r["task_id"],
                    "replaces": old and {"id": old["id"], "label": rulebook.label(old)},
                    "waiting": r["status"] == "proposed" and r["accepted_at"] is None, "standing": questions.standing(r)})
    return out


def needs_you(store: Store, board=None) -> dict:
    """What waits for George: questions, problems, pull requests only he merges."""
    board = board or tasks.Board(store); items = []
    for q in store.all("SELECT q.id, q.title, q.body, q.proposals, q.task_id, q.asked_at, t.title AS task_title FROM questions q JOIN tasks t ON t.id = q.task_id WHERE q.state = 'open' ORDER BY q.asked_at"):
        items.append(dict(q, what="question", proposals=put_to_george(store, q)))
    for tid, t in board.tasks.items():
        if t["status"] == "closed": continue
        stage = board.stage_of(tid); k = kind(stage, t["flag"])
        if k in ("problem", "you"):
            items.append({"what": "problem" if k == "problem" else "merge", "task_id": tid, "task_title": t["title"], "stage": stage, "flag": t["flag"],
                          "pr_url": pr_url(store, t)})
    items += [{"what": "board", "why": why} for why in update.status().get("problems") or []]
    u = usage.view(store)
    if u["stopped"]:                               # nothing runs until the window resets, or George raises the stop in Settings
        items.append({"what": "board", "why": "The usage stop holds until %s: %s. Nothing starts and the running sessions were stopped; "
                      "each paused task resumes its own session then.%s" % (u["until"], u["stopped"], "" if u["refused"] else " Raise usage_stop in Settings to go on now.")})
    from board import rules as rulebook
    waiting = len(rulebook.proposals(store, accepted=False))
    if waiting:                                    # a session's rule is in force only once George accepts its words
        items.append({"what": "board", "why": "%d rule%s written by sessions wait%s for you on the Rules page: accept, reword or refuse each."
                      % (waiting, "" if waiting == 1 else "s", "s" if waiting == 1 else "")})
    try: game = records.path_setting(store, "game_repo")
    except Refused: game = None
    st = batch.state(game) if game else {}
    if st.get("aside_pages"):                      # reviews 3.16: else nothing says the rules or the ledgers have stopped reaching the game
        what = st.get("aside_pages_what") or "the rules pages"
        items.append({"what": "board", "why": "%s fail CI on their own (the board's pull request %s), so no batch carries them "
                      "again until they change." % (what[:1].upper() + what[1:], st.get("aside_pages_pr", "?"))})
    return {"items": items}


def status(store: Store) -> dict:
    st = runner.status(store)
    for s in st["seats"]:
        if s.get("task") and s["task"] in tasks.Board(store).tasks: s["title"] = tasks.get(store, s["task"])["title"]
    batches = []
    for name in ("game", "board"):
        try: path = records.path_setting(store, name + "_repo")
        except Refused: continue
        b = batch.state(path)
        if b.get("batch"):
            url = pr_url(store, {"repo": name, "pull_request": b["batch"]["pr"]})
            batches.append({"repo": name, "url": url, **{k: b["batch"][k] for k in ("members", "branch", "pr", "tries", "since")}})
    events = store.all("SELECT at, actor, kind, task_id, details FROM events ORDER BY id DESC LIMIT 60")
    board = tasks.Board(store)
    return {"seats": st["seats"], "editor": st["editor"], "batch_unity": st["batch_unity"], "batches": batches, "events": events,
            "queue": runner.queue_view(store, board), "in_flight": len(board.in_flight()), "wip_limit": runner.wip_limit(store),
            "settings": {n: records.setting(store, n) for n in ("seats", "autopilot", "batch", "reviewer")}, "usage": usage.view(store)}


def costs(store: Store) -> dict:
    """What the work sessions and the reviews cost, by day, by role (a review's is its reviewer) and by task, whose
    cost takes in its reviews'."""
    counts = ("SUM(r.kind = 'work') AS sessions, SUM(r.kind = 'review') AS reviews, SUM(r.cost_usd) AS cost, "
              "SUM(CASE WHEN r.kind = 'review' THEN r.cost_usd END) AS review_cost")
    days = store.all("SELECT DATE(r.started_at) AS day, %s FROM runs r WHERE r.kind IN ('work', 'review') GROUP BY DATE(r.started_at) ORDER BY day DESC LIMIT 60" % counts)
    top = store.all("SELECT r.task_id, t.title, %s FROM runs r JOIN tasks t ON t.id = r.task_id WHERE r.kind IN ('work', 'review') GROUP BY r.task_id, t.title ORDER BY cost DESC LIMIT 25" % counts)
    roles = store.all("SELECT r.role, %s FROM runs r WHERE r.kind IN ('work', 'review') GROUP BY r.role ORDER BY cost DESC" % counts)
    f = lambda rows: [dict(r, cost=float(r["cost"] or 0), review_cost=float(r["review_cost"] or 0), sessions=int(r["sessions"] or 0), reviews=int(r["reviews"] or 0)) for r in rows]
    from board import sizes
    return {"days": f(days), "tasks": f(top), "roles": f(roles), "sizes": sizes.view(store)}


def settings(store: Store) -> dict:
    """Each setting with its kind and what it takes, so the page draws only what it can take; and each role's model
    and effort with theirs."""
    folders = []
    for repo in ("game_repo", "board_repo"):
        try: folders.append(records.path_setting(store, repo))
        except Refused: pass
    with records.checks_wait(0):             # GitHub is read for both repos at once, then kept for some minutes
        for f in folders:
            if f and os.path.isdir(f): records.checks_at(f)
    with records.checks_wait(CHECKS_WAIT):   # a slow GitHub: the names kept before, while the read goes on
        roles = [dict(name=n, **records.role_view(store, n)) for n, r in roster.load().items() if r["status"] != "person"]
        return {"settings": [records.view(store, n) for n in records.SETTINGS], "roles": roles, "efforts": list(records.EFFORTS)}


def roster_info() -> dict:
    return {"roles": [{"name": n, "status": r["status"], "can_run": roster.runs_as(n) is not None} for n, r in roster.load().items()]}


def rules_view(store: Store, area: str | None = None) -> dict:
    from board import rules as rulebook
    live = rulebook.in_force(store)
    count: dict[str, int] = {}
    for r in live: count[r["area"]] = count.get(r["area"], 0) + 1
    shown = [r for r in live if r["area"] == area] if area else live
    waiting = rulebook.proposals(store)                   # George's to accept, reword or refuse, each with what it rests on
    for r in waiting:
        d = store.one("SELECT title, words, decided_on FROM decisions WHERE id = %s", r["decision_id"]) if r["decision_id"] else None
        r["decision"] = d and {"id": r["decision_id"], "title": d["title"], "words": d["words"], "on": str(d["decided_on"])}
        r["accepted"] = r["accepted_at"] is not None
        r["returned"] = None if r["accepted"] else _returned(store, r["id"])
    return {"areas": [{"area": a, "rules": count.get(a, 0)} for a in rulebook.areas()], "area": area, "rules": shown,
            "proposals": [r for r in waiting if not area or r["area"] == area]}


def _returned(store: Store, rule_id: str) -> str | None:
    """Why a proposal George accepted came back to him, the last time it did: it could not come into force as its task
    merged by hand or closed. None when it never came back."""
    for e in store.all("SELECT details FROM events WHERE kind IN ('task.landed', 'rule.closed_alone') AND details LIKE %s ORDER BY id DESC",
                       '%"' + rule_id + '"%'):
        why = (json.loads(e["details"] or "{}").get("returned") or {}).get(rule_id)
        if why: return why
    return None


def rule_history(store: Store, rule_id: str) -> dict:
    from board import rules as rulebook
    r = rulebook.get(store, rule_id)
    return {"rule": r, "history": rulebook.history(store, r["id"])}


def log(store: Store, run_id: str, offset: int = 0) -> dict:
    if not re.fullmatch(r"[0-9a-f-]{36}", run_id or ""): raise Refused("there is no session %s" % run_id)
    path = os.path.join(locks.state_dir("runs", run_id), "stream.jsonl")
    if not os.path.exists(path): raise Refused("session %s left no log on this machine" % run_id[:8])
    with open(path, "rb") as f:
        f.seek(offset); data = f.read()
    end = data.rfind(b"\n") + 1; out = []
    for line in data[:end].splitlines():
        try: ev = json.loads(line)
        except ValueError: continue
        if isinstance(ev, dict): out += runlog.lines(ev)
    run = store.one("SELECT task_id, ended_at FROM runs WHERE id = %s", run_id)
    return {"lines": out, "offset": offset + end, "alive": bool(run and run["ended_at"] is None and locks.live(run["task_id"]))}


def do(argv: list) -> dict:
    """Run one board command, as George, and return what it printed."""
    if not argv or not all(isinstance(a, str) for a in argv): raise Refused("a command is a list of words")
    if argv[0] not in ACTIONS: raise Refused("the page can't run board %s" % argv[0])
    if any(a.startswith(REFUSED_ARGS) for a in argv[1:]): raise Refused("the page can't pass %s" % ", ".join(a for a in argv[1:] if a.startswith(REFUSED_ARGS)))
    env = {k: v for k, v in os.environ.items() if k not in ("BOARD_RUN", "BOARD_TASK", "BOARD_RUN_DIR", "BOARD_ACTOR")}
    env["PYTHONPATH"] = ROOT
    try:
        p = subprocess.run([sys.executable, "-m", "board.cli", *argv], cwd=ROOT, env=env, capture_output=True, text=True, timeout=1500)
    except subprocess.TimeoutExpired:
        return {"code": None, "out": "", "err": "the command is still running after 25 minutes; the board shows how it is going", "argv": argv}
    return {"code": p.returncode, "out": p.stdout, "err": p.stderr, "argv": argv}


class Handler(BaseHTTPRequestHandler):
    server_version = "arpg-board"

    def log_message(self, fmt, *args): pass

    def _send(self, code: int, body, kind: str = "application/json") -> None:
        data = body if isinstance(body, bytes) else (json.dumps(body, default=str) if not isinstance(body, str) else body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8"); self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store"); self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data:")
        self.end_headers(); self.wfile.write(data)

    def _ours(self) -> bool:
        """Only a page served from this machine, at this address, may talk to it (not another site in the browser)."""
        port = self.server.server_address[1]
        return self.headers.get("Host", "") in ("127.0.0.1:%d" % port, "localhost:%d" % port)

    def do_GET(self):
        if not self._ours(): return self._send(403, {"error": "this page answers only to 127.0.0.1"})
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path in ("/", "/index.html"):
            with open(HTML, "rb") as f: return self._send(200, f.read(), "text/html")
        routes = {"/api/pages": lambda s: pages(s), "/api/tree": lambda s: tree(s, q.get("page", ""), q.get("finished") == "1", [x for x in q.get("unfold", "").split(",") if x]), "/api/task": lambda s: task(s, q.get("id", "")),
                  "/api/needs": lambda s: needs_you(s), "/api/search": lambda s: search(s, q.get("q", "")), "/api/status": lambda s: status(s), "/api/costs": lambda s: costs(s),
                  "/api/settings": lambda s: settings(s), "/api/roster": lambda s: roster_info(),
                  "/api/log": lambda s: log(s, q.get("run", ""), int(q.get("offset", "0") or 0)),
                  "/api/before": lambda s: tasks.before(s, q.get("id", "")) or {},
                  "/api/rules": lambda s: rules_view(s, q.get("area") or None), "/api/rule": lambda s: rule_history(s, q.get("id", ""))}
        if u.path not in routes: return self._send(404, {"error": "no such page"})
        s = Store()
        try: return self._send(200, routes[u.path](s))
        except Refused as e: return self._send(400, {"error": str(e)})
        finally: s.close()

    def do_POST(self):
        port = self.server.server_address[1]
        if not self._ours() or self.headers.get("X-Board") != "1" or self.headers.get("Origin", "http://127.0.0.1:%d" % port) not in ("http://127.0.0.1:%d" % port, "http://localhost:%d" % port):
            return self._send(403, {"error": "this page answers only to itself"})
        if urlparse(self.path).path != "/api/do": return self._send(404, {"error": "no such page"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            argv = json.loads(self.rfile.read(min(n, 200000)) or b"{}").get("argv")
            return self._send(200, do(argv))
        except Refused as e: return self._send(400, {"error": str(e)})
        except (ValueError, AttributeError): return self._send(400, {"error": "the request is not a command"})


def serve(port: int = PORT) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler); httpd.daemon_threads = True
    return httpd
