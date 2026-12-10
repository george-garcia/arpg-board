"""Tasks, pages and waits: every way a task is made, arranged and ended. Spec: docs/reference/specs/store.md."""
from __future__ import annotations

import datetime, json, os, re

from board import roster
from board.store import Refused, Store, now

OPEN_STATUSES = ("open", "running", "asking", "review", "deferred")
# What a session must hold alone while it runs (a machine's worth: one Editor, one batch run) ...
SHARED = {"editor": "the open Unity Editor", "batch-unity": "a batch Unity run"}
# ... and the parts of the game only one task may change at a time, from its start until its pull request is merged:
# two tasks that both take the next save version, or both edit the package list, clash however well each is written.
AREAS = {"catalog": "the content catalog", "saves": "the save format", "packages": "the package list"}


class Board:
    """The whole board read once, for anything that looks up or down the tree."""

    def __init__(self, store: Store, live=None):
        from board import landing, locks
        self.store = store
        self.live = live or locks.live           # is a runner alive for this task right now?
        self.tasks = {t["id"]: t for t in store.all(
            "SELECT id, parent_id, origin, page_id, title, owner, status, flag, needs_editor, needs_batch_unity, areas, work, repo, "
            "orders, priority, started_by, branch, pull_request, queued_at, queued_by, kept_out, source, created_at, "
            "status = 'closed' AND origin = 'review' AND outcome LIKE %s AS not_done, status = 'closed' AND origin = 'review' AND outcome LIKE %s AS not_known FROM tasks ORDER BY created_at, id", landing.NOT_DONE + "%", landing.UNKNOWN + "%")}
        self.pages = {p["id"]: p for p in store.all("SELECT * FROM pages ORDER BY position, created_at")}
        self.waits: dict[str, list[str]] = {}
        for w in store.all("SELECT task_id, waits_on FROM waits"):
            self.waits.setdefault(w["task_id"], []).append(w["waits_on"])
        self.asking = {q["task_id"] for q in store.all("SELECT task_id FROM questions WHERE state = 'open'")}
        self.working = {r["task_id"] for r in store.all("SELECT task_id FROM runs WHERE kind = 'work' AND ended_at IS NULL")}
        last: dict[str, str] = {}                  # how each task's latest ended work run ended
        for r in store.all("SELECT task_id, ended_as FROM runs WHERE kind = 'work' AND ended_at IS NOT NULL ORDER BY started_at, id"):
            last[r["task_id"]] = r["ended_as"]
        self.usage_paused = {i for i, e in last.items() if e == "usage"}  # stopped for usage: it resumes its own session after the reset
        self._george: dict[str, bool] = {}         # waits_for_george, worked out once for this reading
        self.answered: dict = {}                   # each task that asked and was answered and has not started since: when its last answer came
        for q in store.all("SELECT task_id, MAX(answered_at) AS at, MAX(CASE WHEN asked_by <> 'george' THEN 1 ELSE 0 END) AS by_session "
                           "FROM questions WHERE state = 'answered' GROUP BY task_id"):
            i = q["task_id"]                       # its last session asked and exited; or, never started, a session asked about it
            if i in self.tasks and i not in self.working and (last.get(i) == "asking" or (i not in last and q["by_session"])):
                self.answered[i] = q["at"]         # (a child holding the part that waits); a question George asks himself is not one
        self.reviews: dict[str, list] = {}         # each task's reviews so far, as how each ended
        for r in store.all("SELECT task_id, ended_as FROM runs WHERE kind = 'review' AND ended_at IS NOT NULL ORDER BY started_at"):
            self.reviews.setdefault(r["task_id"], []).append(r["ended_as"])
        from board import reviews
        self.holding: dict[str, int] = {}          # open findings that hold each pull request (reviews.holds): a P2 a later review left open does not
        for f in store.all("SELECT task_id, severity FROM findings WHERE state = 'open' AND severity IN ('P0', 'P1', 'P2')"):
            if reviews.holds(f["severity"], len([d for d in self.reviews.get(f["task_id"], []) if d == "done"])):
                self.holding[f["task_id"]] = self.holding.get(f["task_id"], 0) + 1
        self.children: dict[str, list[str]] = {}
        for t in self.tasks.values():
            if self.shown_under(t): self.children.setdefault(t["parent_id"], []).append(t["id"])

    def shown_under(self, t) -> bool:
        """A task sits under its parent unless it has a page of its own (a root, or a task George moved)."""
        return t["parent_id"] is not None and t["page_id"] is None

    def place_of(self, task_id: str) -> tuple[str, str | None]:
        """Where a task shows: (its page, the task it sits under or None). The one function every view uses."""
        t = self.tasks[task_id]
        if not self.shown_under(t): return t["page_id"], None
        top = t
        while self.shown_under(top): top = self.tasks[top["parent_id"]]
        return top["page_id"], t["parent_id"]

    def roots(self, page_id: str) -> list[str]:
        return [t["id"] for t in self.tasks.values() if not self.shown_under(t) and t["page_id"] == page_id]

    def inherited(self, task_id: str, field: str):
        """A value read up the tree, then from the page: the task's own, else its nearest ancestor's, else the page's."""
        t = self.tasks[task_id]
        while True:
            if t.get(field) is not None: return t[field]
            if not self.shown_under(t): break
            t = self.tasks[t["parent_id"]]
        return self.pages[t["page_id"]].get(field)

    def work_page(self, task_id: str) -> str | None:
        """Which PoE2 work page a session gets: the task's work kind, else what standing orders name."""
        w = self.inherited(task_id, "work")
        if w: return w
        o = self.inherited(task_id, "orders")
        return o if o in ("copy", "design") else None

    def autopilot_may(self, task_id: str) -> bool:
        """Whether autopilot may start a task: its standing orders, read up the tree then the page, are copy or design."""
        return self.inherited(task_id, "orders") in ("copy", "design")

    def line(self, task_id: str) -> int:
        """A task's priority line for ordering: P0 first, no line last."""
        p = self.inherited(task_id, "priority"); return 9 if p is None else p

    def ready_in_order(self) -> list[str]:
        """The ready tasks, highest priority first (P0 first, no priority line last), then oldest first."""
        return sorted((t for t in self.tasks if not self.not_ready(t)), key=lambda t: (self.line(t), self.tasks[t]["created_at"], t))

    def in_flight(self) -> list[str]:
        """The tasks in flight: started and not yet closed, running or in review, which takes in its fixes, its batch
        and its landing, or done and waiting for its push (flagged not pushed), which keeps its place for board push.
        A task whose work run has not ended is in flight however its status has moved meanwhile: asking, or open again
        once its question is answered, its runner still holds a seat until its session exits. Two waits on George hold
        no place: a task whose session asked and exited, asking or answered (answered, it goes first from the queue),
        and a pull request waiting only for his merge (waits_for_george); sent back from there, its fix makes it count
        again. One whose session was stopped for usage keeps its place until it is started again or closed; a run that
        crashed or was stopped leaves its task flagged, and a flagged task holds no place (only not pushed does). A fix
        is part of its task's flight, not one of its own."""
        return [i for i, t in self.tasks.items() if t["origin"] != "review" and (
            t["status"] == "running" or i in self.working
            or (t["status"] == "review" and not self.waits_for_george(i))
            or (i in self.usage_paused and t["status"] in ("asking", "open", "deferred") and not t["flag"])
            or (t["status"] == "open" and (t["flag"] or "").startswith("not pushed")))]

    def waits_for_george(self, task_id: str) -> bool:
        """A task in review that only George's merge moves now: its stage is Waiting for your merge, reviewed, nothing
        sent back, and it changes a path only he merges, or no batch takes it. It holds no place in flight. Read from
        the store and what the last landing pass saw, never from git, for every count of what is in flight reads it,
        a claim's inside its transaction; and only on what was seen: the pull request open at the commit its last
        review read, its own checks not failing, or passed when it waits for no path of his. Nothing seen yet, a
        branch moved since its review, or a fix of it that ended since its last review was done (what the fix pushed
        is not seen until the next landing pass), and it keeps its place."""
        from board import landing, records, reviews
        if task_id in self._george: return self._george[task_id]
        t = self.tasks[task_id]; waits = False
        if t["status"] == "review" and t["origin"] != "review" and self._loop_stage(t) is None and not self._fixed_since_review(task_id):
            seen = landing.seen(task_id)
            if seen.get("state") == "OPEN" and seen.get("head") and seen["head"] == reviews.reviewed_commit(self.store, task_id):
                if seen.get("george"): waits = seen.get("ci") != "failed"     # failing checks: it is sent back, or stuck, and keeps its place
                elif seen.get("ci") == "green":       # no path of his: only when no batch takes it, so the board does not move it
                    try: waits = not (records.setting(self.store, "batch") == "on"
                                      and (records.setting(self.store, "batch_takes") == "all" or t["started_by"] == "autopilot"))
                    except Refused: waits = True
        self._george[task_id] = waits; return waits

    def _fixed_since_review(self, task_id: str) -> bool:
        """A fix of this task's pull request ended after its last review was done: its round is not reviewed yet."""
        return bool(self.store.one(
            "SELECT 1 AS x FROM events e JOIN tasks c ON c.id = e.task_id WHERE e.kind = 'run.end' AND c.parent_id = %s AND c.origin = 'review' "
            "AND e.id > COALESCE((SELECT MAX(id) FROM events WHERE kind = 'review.done' AND task_id = %s), 0) LIMIT 1", task_id, task_id))

    def started_by(self, task_id: str) -> str:
        """Who a task starts as when it goes back to the queue by itself: whoever started it, else whoever started the
        nearest task above it (a child that holds only the part that waits), else George."""
        t = self.tasks[task_id]
        while True:
            if t["started_by"]: return t["started_by"]
            if not t["parent_id"] or t["parent_id"] not in self.tasks: return "george"
            t = self.tasks[t["parent_id"]]

    def is_fix(self, task_id: str) -> bool:
        """A fix of a task in review: it goes at the queue's head while it is queued."""
        t = self.tasks[task_id]
        return t["origin"] == "review" and bool(t["parent_id"]) and self.tasks[t["parent_id"]]["status"] == "review"

    def queue(self) -> list[str]:
        """The queue, in the order it is started from: first the queued fix tasks of tasks in flight, oldest first; then
        the queued tasks George has answered, by when each was answered; then the other open tasks queued, by priority
        line, then by when they were queued. A task George owns is in none."""
        waiting = [i for i, t in self.tasks.items() if t["queued_at"] is not None and t["status"] == "open" and t["owner"] != "george"]
        fixes = sorted((i for i in waiting if self.is_fix(i)), key=lambda i: (self.tasks[i]["created_at"], i))
        answered = sorted((i for i in waiting if self.tasks[i]["origin"] != "review" and i in self.answered), key=lambda i: (self.answered[i], i))
        queued = sorted((i for i in waiting if self.tasks[i]["origin"] != "review" and i not in self.answered),
                        key=lambda i: (self.line(i), self.tasks[i]["queued_at"], self.tasks[i]["created_at"], i))
        return fixes + answered + queued

    def tree_of(self, task_id: str) -> list[str]:
        """A task and everything shown under it."""
        out, todo = [], [task_id]
        while todo:
            i = todo.pop(0); out.append(i); todo += self.children.get(i, [])
        return out

    def on_page(self, page_id: str) -> list[str]:
        return [i for r in self.roots(page_id) for i in self.tree_of(r)]

    def not_ready(self, task_id: str, areas: bool = True) -> list[str]:
        """Why a task can't start, one reason each. Empty when it is ready. With areas False, an area another task
        holds is left out: that is busy, not unready, and a task waits in the queue for it."""
        t = self.tasks[task_id]; why = []
        if t["status"] != "open": why.append("it is %s" % {"review": "in review"}.get(t["status"], t["status"]))
        if t["flag"]: why.append("it is flagged: %s" % t["flag"].split(":")[0])
        if task_id in self.asking: why.append("a question on it is open")
        for w in self.waits.get(task_id, []):
            if self.tasks[w]["status"] != "closed": why.append("it waits on %s" % w)
        for area in (t["areas"] or "").split(",") if areas else ():
            holder = self.holds(area, task_id) if area else None
            if holder: why.append("it changes %s, which %s holds until its pull request is merged" % (AREAS[area], holder))
        return why

    def branch_owner(self, task_id: str) -> str:
        """The task whose branch this one works on: its own, or for a review's fixes the task that was reviewed."""
        t = self.tasks[task_id]
        while t["origin"] == "review" and t["parent_id"]: t = self.tasks[t["parent_id"]]
        return t["id"]

    def holds(self, area: str, asking: str) -> str | None:
        """The task that holds an area: one that has started and is not yet merged. A task on the same branch does not count."""
        mine = self.branch_owner(asking)
        for t in self.tasks.values():
            if t["status"] in ("running", "review") and area in (t["areas"] or "").split(",") and self.branch_owner(t["id"]) != mine:
                return t["id"]
        return None

    def stage_of(self, task_id: str) -> str:
        """The stage the board shows, worked out and never stored (design document, section 4.5)."""
        t = self.tasks[task_id]
        if t["status"] == "closed":                # a fix a merge closed unfinished, or without its work being checked
            return "Closed, not done" if t["not_done"] else "Closed, not known if done" if t["not_known"] else "Done"
        if t["status"] == "asking" or task_id in self.asking: return "Asking"
        if t["status"] == "running": return "Running" if self.live(task_id) else "Crashed"
        if t["status"] == "review": return self._review_stage(t)
        if t["status"] == "deferred": return "Waiting: deferred"
        why = self.not_ready(task_id)
        if not why and task_id in self.usage_paused: return "Paused for usage"
        return "Waiting: " + "; ".join(w.replace("it is ", "").replace("it waits ", "") for w in why) if why else "Ready"


def _loop_stage(self, t: dict) -> str | None:
    """Where a pull request stands while its review loop still holds it, read from the store alone; None once the loop
    is through with it."""
    if t["origin"] == "review": return "Fixed; lands with %s" % t["parent_id"]
    if self.live(t["id"]): return "Being reviewed"
    if any(self.tasks[c]["origin"] == "review" and self.tasks[c]["status"] not in ("closed", "review") for c in self.children.get(t["id"], [])):
        return "Fixes needed"
    done = self.reviews.get(t["id"], [])
    if not done: return "Waiting for its review"
    if done[-1] == "badly": return "Review failed"
    if self.holding.get(t["id"]): return "Review stuck after %d rounds" % len([d for d in done if d == "done"])
    return None


def _review_stage(self, t: dict) -> str:
    """Where a task with an open pull request stands, from what is alive and what was last seen of the pull request."""
    from board import landing
    if (stage := self._loop_stage(t)): return stage
    from board import reviews, workspace as ws
    try:
        if t["branch"] and reviews.reviewed_commit(self.store, t["id"]) != ws.git(ws.repo_of(self.store, t), "rev-parse", "refs/heads/" + t["branch"]):
            return "Waiting for its review"          # its branch changed after the last review
    except (ws.GitFailed, Refused): pass
    pr = landing.seen(t["id"])
    if pr.get("george"): return "Waiting for your merge"            # it changes a path only George merges
    from board import batch, records, workspace
    try:
        if batch.in_flight(t["id"], workspace.repo_of(self.store, t)): return "Landing: in a batch CI is testing"
        on = records.setting(self.store, "batch") == "on" and (records.setting(self.store, "batch_takes") == "all" or t["started_by"] == "autopilot")
    except Refused: on = False
    if batch.set_aside(self.store, t): return "CI failed in a batch"   # set aside, its branch unchanged: its fix changed nothing, or none was sent
    if pr.get("ci") == "failed": return "CI failed"                  # its own pull request's checks: it stays out of a batch
    if on: return "Waiting for the next batch"
    return "Waiting for CI" if pr.get("ci") == "pending" else "Waiting for your merge"


Board._loop_stage = _loop_stage
Board._review_stage = _review_stage


def get(store: Store, task_id: str) -> dict:
    t = store.one("SELECT * FROM tasks WHERE id = %s", task_id)
    if not t and not task_id.startswith("t-"):                 # an id from a retired board finds the task it became
        old = [r for r in store.all("SELECT * FROM tasks WHERE source LIKE %s", "%" + task_id + "%")
               if task_id in [s.strip() for s in r["source"].split(",")]]
        if len(old) == 1: t = old[0]
    if not t: raise Refused("there is no task %s" % task_id)
    return t


def get_page(store: Store, page_id: str) -> dict:
    p = store.one("SELECT * FROM pages WHERE id = %s", page_id)
    if not p: raise Refused("there is no page %s" % page_id)
    return p


def _words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9']+", s.lower()) if len(w) > 2}


def similar(store: Store, title: str, limit: int = 3) -> list[dict]:
    """The open tasks whose titles are most like this one, so the same work is not filed twice."""
    mine = _words(title); out = []
    for t in store.all("SELECT id, title FROM tasks WHERE status <> 'closed'"):
        theirs = _words(t["title"])
        if mine and theirs:
            score = len(mine & theirs) / len(mine | theirs)
            if score >= 0.5: out.append({"id": t["id"], "title": t["title"], "score": round(score, 2)})
    return sorted(out, key=lambda x: -x["score"])[:limit]


def _text(name: str, value: str | None) -> str:
    if value is None or not value.strip(): raise Refused("%s is missing" % name)
    return value.strip()


def new_page(store: Store, title: str, description: str | None = None) -> str:
    title = _text("the page's title", title)
    with store.change("page.new", title=title) as (cur, d):
        pid = store.new_id(cur, "p", "pages")
        cur.execute("INSERT INTO pages (id, title, description, position, created_at) "
                    "SELECT %s, %s, %s, COALESCE(MAX(position), 0) + 1, %s FROM pages", (pid, title, description, now()))
        d["page"] = pid
    return pid


REPOS = ("game", "board")


def _insert(store, cur, d, *, title, body, owner, origin, parent=None, page=None, work=None, needs=(), why=None,
            checked=None, wait_on_parent=False, repo="game") -> str:
    for n in needs:
        if n not in SHARED and n not in AREAS: raise Refused("a task can need %s, not %r" % (", ".join((*SHARED, *AREAS)), n))
    if repo not in REPOS: raise Refused("a task works in the game's repo or the board's (game or board), not %r" % repo)
    if repo == "board" and needs: raise Refused("the Unity Editor and batch Unity belong to the game's repo; a task in the board's repo can't need them")
    tid = store.new_id(cur, "t", "tasks")
    cur.execute("INSERT INTO tasks (id, parent_id, origin, page_id, title, body, owner, work, repo, needs_editor, needs_batch_unity, areas, "
                "split_why, split_checked, created_by, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (tid, parent, origin, page, title, body, owner, work, repo, "editor" in needs, "batch-unity" in needs,
                 ",".join(a for a in AREAS if a in needs) or None, why, checked, d["by"], now()))
    if wait_on_parent:
        cur.execute("INSERT INTO waits (task_id, waits_on) VALUES (%s, %s)", (tid, parent))
    d["task"] = tid
    return tid


def new(store: Store, title: str, body: str, owner: str, page: str | None = None, parent: str | None = None,
        work: str | None = None, needs=(), repo: str | None = None) -> str:
    """George or the producer makes a task: a root on a page (a new page if none is named), or under a parent."""
    from board.store import actor
    title = _text("the title", title); body = _text("the body", body); roster.check_owner(_text("the owner", owner))
    if parent and page: raise Refused("name a parent or a page, not both: a task under a parent is on its parent's page")
    if parent: repo = repo or get(store, parent)["repo"]           # work under a task is in its repo unless it says otherwise
    if page: get_page(store, page)
    with store.change("task.new", by=actor()) as (cur, d):
        if not parent and not page:
            page = store.new_id(cur, "p", "pages")
            cur.execute("INSERT INTO pages (id, title, position, created_at) SELECT %s, %s, COALESCE(MAX(position), 0) + 1, %s FROM pages",
                        (page, title, now()))
        return _insert(store, cur, d, title=title, body=body, owner=owner, origin="found" if parent else "root",
                       parent=parent, page=None if parent else page, work=work, needs=needs, repo=repo or "game")


def _session_task(from_task: str | None) -> str:
    t = from_task or os.environ.get("BOARD_TASK")
    if not t: raise Refused("which task is this from? Inside a session it is known; otherwise name it with --from")
    return t


def _declare(cur, task_id: str, what: str, answers=()) -> None:
    """Inside a session, note how it means to end, for the runner to read after it exits, with its answers to the
    findings it was sent. Those are staged here and stored only when the runner accepts the ending (apply_answers): a
    session stopped before then leaves every finding as it was, for its retry to answer."""
    run = os.environ.get("BOARD_RUN")
    if run and os.environ.get("BOARD_TASK") == task_id:
        cur.execute("UPDATE runs SET declared = %s, answers = %s WHERE id = %s AND task_id = %s",
                    (what, json.dumps([list(a) for a in answers]) if answers else None, run, task_id))


def _committed(store: Store, task_id: str) -> None:
    """Inside a session, refuse while its workspace holds changes that are not committed: they would be left behind."""
    run = os.environ.get("BOARD_RUN")
    if not run or os.environ.get("BOARD_TASK") != task_id: return
    row = store.one("SELECT workspace FROM runs WHERE id = %s", run)
    if not row or not row["workspace"] or not os.path.isdir(row["workspace"]): return
    from board import workspace
    files = workspace.dirty(row["workspace"])
    if files:
        raise Refused("%d file(s) have changes that are not committed (%s%s). Commit your work, then run this again"
                      % (len(files), ", ".join(files[:5]), ", ..." if len(files) > 5 else ""))


def _session_folder(store: Store, task_id: str) -> str | None:
    """Inside a task's own session, the folder it works in."""
    run = os.environ.get("BOARD_RUN")
    if not run or os.environ.get("BOARD_TASK") != task_id: return None
    row = store.one("SELECT workspace FROM runs WHERE id = %s", run)
    return row["workspace"] if row and row["workspace"] and os.path.isdir(row["workspace"]) else None


def check(store: Store, command: list[str], task_id: str | None = None) -> int:
    """Inside a session: run a test command in the workspace and record what it was, how it ended and on which commit.
    The record is what lets the work be called done, and what the reviewer is shown."""
    import subprocess, time
    from board import workspace
    t = get(store, _session_task(task_id)); folder = _session_folder(store, t["id"])
    if not folder: raise Refused("board check runs inside a task's own session, in its workspace")
    if not command: raise Refused("give the command to run after --, as in: board check -- dotnet test Tools/ci/CoreTests.csproj")
    began = time.time()
    p = subprocess.run(command, cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    print(p.stdout, end="")
    with store.change("check", t["id"], command=" ".join(command)[:500], exit=p.returncode, commit=workspace.git(folder, "rev-parse", "HEAD"),
                      seconds=round(time.time() - began, 1), tail=p.stdout[-1500:]): pass
    return p.returncode


def needs_of(t: dict) -> list[str]:
    """Everything a task needs alone, as the words --needs takes."""
    return [n for n, on in (("editor", t["needs_editor"]), ("batch-unity", t["needs_batch_unity"])) if on] + [a for a in (t["areas"] or "").split(",") if a]


def _merges(store: Store, task_id: str) -> None:
    """Inside a session, refuse to call work done whose branch no longer merges with main. The session that wrote the
    work settles the clash now, with everything still in mind, instead of a new session later."""
    from board import workspace
    folder = _session_folder(store, task_id)
    if not folder or not workspace.commits(folder): return
    try: workspace.git(folder, "fetch", "--quiet", "origin", "main")
    except workspace.GitFailed: return                     # GitHub is away: the landing pass will see a clash later
    clash = workspace.clashes(folder, workspace.MAIN, "HEAD")
    if clash:
        raise Refused("main has moved, and your branch no longer merges with it (%s%s). Merge it in with: git merge origin/main, settle the "
                      "conflicts keeping what both sides meant, run your check again, then run this again"
                      % (", ".join(clash[:5]), ", ..." if len(clash) > 5 else ""))


def _checked(store: Store, task_id: str) -> None:
    """Inside a session, refuse to call work done whose last commit no passing check was recorded for."""
    import json
    from board import workspace
    folder = _session_folder(store, task_id)
    if not folder or not workspace.commits(folder): return
    head = workspace.git(folder, "rev-parse", "HEAD")
    for e in store.all("SELECT details FROM events WHERE kind = 'check' AND task_id = %s", task_id):
        d = json.loads(e["details"])
        if d["exit"] == 0 and d["commit"] == head: return
    raise Refused("no passing check is recorded for the last commit (%s). Run your tests as: board check -- <command>, then run this again" % head[:8])


def file(store: Store, title: str, body: str, owner: str, from_task: str | None = None, needs=(), repo: str | None = None) -> str:
    """A session files work it came across: a child of its task, which waits until that task is closed."""
    from board.store import actor
    parent = get(store, _session_task(from_task))
    title = _text("the title", title); body = _text("the body", body); roster.check_owner(_text("the owner", owner))
    with store.change("task.file", by=actor(), parent=parent["id"]) as (cur, d):
        return _insert(store, cur, d, title=title, body=body, owner=owner, origin="found", parent=parent["id"], needs=needs,
                       wait_on_parent=parent["status"] != "closed", repo=repo or parent["repo"])


def split(store: Store, title: str, body: str, why: str, checked: str, from_task: str | None = None, needs=(), answers=()) -> str:
    """A session files the rest of its own task's work: same owner, and it must say why and what it checked. The
    runner finishes a split like a done, so a session fixing a review's findings answers each of them here too."""
    from board.store import actor
    parent = get(store, _session_task(from_task))
    if parent["status"] == "closed": raise Refused("%s is closed: there is no rest of its work to split off" % parent["id"])
    title = _text("the title", title); body = _text("the body", body)
    why = _text("why the work is cut here (--why)", why); checked = _text("what was checked before cutting (--checked)", checked)
    in_run = os.environ.get("BOARD_RUN") and os.environ.get("BOARD_TASK") == parent["id"]
    answered = answers_to(store, parent, answers, required=bool(in_run) and parent["origin"] == "review")
    _committed(store, parent["id"]); _merges(store, parent["id"]); _checked(store, parent["id"])
    with store.change("task.split", by=actor(), parent=parent["id"], **({"answers": [list(a) for a in answered]} if answered else {})) as (cur, d):
        if not in_run: _answer(cur, answered)
        tid = _insert(store, cur, d, title=title, body=body, owner=parent["owner"], origin="split", parent=parent["id"],
                      needs=needs, why=why, checked=checked, wait_on_parent=True, repo=parent["repo"])
        _declare(cur, parent["id"], "split", answered)
        return tid


ANSWER = re.compile(r"\s*(f-\w+)\s*:?\s+(fixed|does not apply|held by)\b\s*:?\s*(.*)", re.S | re.I)


def answers_to(store: Store, t: dict, given, required: bool) -> list[tuple[str, str, str | None]]:
    """A fixing session's answer to each finding its task was sent, by id: (finding, fixed | not | held, why or the
    task that holds it). Held by a task is settled here: that task must exist, sit under the task the finding is on
    and have been split off from it. Refused unless each answer is in the form and names a finding this task was
    sent, and, when required, unless every finding it was sent has one."""
    form = '"<id> fixed", "<id> does not apply: <why>" or "<id> held by <the split-off task that holds it>"'
    sent = {f["id"]: f for f in store.all("SELECT id, task_id FROM findings WHERE fix_task_id = %s AND state = 'open' ORDER BY id", t["id"])}
    out = []
    for a in given or ():
        m = ANSWER.fullmatch(a or "")
        if not m: raise Refused("an answer to a finding is %s, not %r" % (form, a))
        fid, what, rest = m.group(1), m.group(2).lower(), m.group(3).strip()
        if fid not in sent: raise Refused("%s is not a finding %s was sent to fix%s" % (fid, t["id"], ": those are " + ", ".join(sent) if sent else ""))
        if fid in [o[0] for o in out]: raise Refused("%s is answered twice" % fid)
        if what == "fixed":
            if rest: raise Refused("an answer of fixed takes nothing after it (%s): say what was done in the outcome" % fid)
            out.append((fid, "fixed", None))
        elif what == "does not apply":
            if not rest: raise Refused("say why %s does not apply: \"%s does not apply: <why>\"" % (fid, fid))
            out.append((fid, "not", rest))
        else:
            under = sent[fid]["task_id"]
            child = store.one("SELECT id, parent_id, origin FROM tasks WHERE id = %s", rest)
            if not child: raise Refused("%s is held by %r, which is no task" % (fid, rest))
            if child["parent_id"] != under or child["origin"] != "split":
                raise Refused("%s is not a task split off from %s, so it can't hold %s; the tasks that can are: %s" % (
                    rest, under, fid, ", ".join(c["id"] for c in split_children(store, under)) or "none"))
            out.append((fid, "held", child["id"]))
    missing = [f for f in sent if f not in [o[0] for o in out]]
    if required and missing:
        raise Refused("answer each finding %s was sent, by its id, with --answer: %s. Not yet answered: %s" % (t["id"], form, ", ".join(missing)))
    return out


def split_children(store: Store, task_id: str) -> list[dict]:
    """The tasks a task split the rest of its work into, oldest first."""
    return store.all("SELECT id, title, body, split_why FROM tasks WHERE parent_id = %s AND origin = 'split' ORDER BY created_at, id", task_id)


def held_findings(store: Store, task_id: str) -> list[dict]:
    """The findings a review made on another task that a fixing session answered as held by this one, oldest first."""
    return store.all("SELECT id, task_id, severity, text FROM findings WHERE fix_task_id = %s AND answer = 'held' ORDER BY id", task_id)


def _answer(cur, answers) -> None:
    """Store each answer beside its finding. A finding held by a split-off task moves to it and holds the pull
    request no longer; fixed and does not apply stay the reviewer's to judge."""
    for fid, what, note in answers:
        if what == "held":
            cur.execute("UPDATE findings SET answer = 'held', answer_note = %s, state = 'accepted', fix_task_id = %s WHERE id = %s", (note, note, fid))
        else:
            cur.execute("UPDATE findings SET answer = %s, answer_note = %s WHERE id = %s", (what, note, fid))


def apply_answers(cur, run_id: str) -> None:
    """Store the answers a run's session staged with its ending, once the runner has accepted that ending."""
    cur.execute("SELECT answers FROM runs WHERE id = %s", (run_id,))
    row = cur.fetchone()
    if row and row["answers"]: _answer(cur, [tuple(a) for a in json.loads(row["answers"])])


def done(store: Store, task_id: str | None, outcome: str, answers=()) -> str:
    """Record a task's outcome. Inside a session the runner finishes the job; otherwise the task closes now. A session
    fixing a review's findings answers each of them (answers_to)."""
    t = get(store, _session_task(task_id)); outcome = _text("the outcome (--outcome)", outcome)
    if t["status"] == "closed": raise Refused("%s is already closed" % t["id"])
    if store.one("SELECT 1 AS x FROM questions WHERE task_id = %s AND state = 'open'", t["id"]):
        raise Refused("%s has an open question: it can't be done until George answers" % t["id"])
    in_run = os.environ.get("BOARD_RUN") and os.environ.get("BOARD_TASK") == t["id"]
    answered = answers_to(store, t, answers, required=bool(in_run) and t["origin"] == "review")
    if in_run: _committed(store, t["id"]); _merges(store, t["id"]); _checked(store, t["id"])
    with store.change("task.done", t["id"], closed=not in_run, **({"answers": [list(a) for a in answered]} if answered else {})) as (cur, d):
        if in_run:
            cur.execute("UPDATE tasks SET outcome = %s WHERE id = %s", (outcome, t["id"]))
            _declare(cur, t["id"], "done", answered)
            return "recorded"
        _answer(cur, answered)
        cur.execute("UPDATE tasks SET outcome = %s, status = 'closed', flag = NULL, closed_at = %s WHERE id = %s", (outcome, now(), t["id"]))
        from board import balance, landing
        balance.closed_alone(cur, t["id"])
        landing.closed_unmerged(cur, t["id"])
    from board import rules
    rules.closed_alone(store, t["id"])             # what George accepted while it was open is in force now: nothing will land it
    return "closed"


def _set(store: Store, kind: str, task_id: str, sql: str, *args, **details) -> None:
    get(store, task_id)
    with store.change(kind, task_id, **details) as (cur, d):
        cur.execute(sql, (*args, task_id))


def defer(store: Store, task_id: str) -> None:
    t = get(store, task_id)
    if t["status"] != "open": raise Refused("only an open task can be deferred; %s is %s" % (task_id, t["status"]))
    _set(store, "task.defer", task_id, "UPDATE tasks SET status = 'deferred' WHERE id = %s")


def undefer(store: Store, task_id: str) -> None:
    t = get(store, task_id)
    if t["status"] != "deferred": raise Refused("%s is not deferred" % task_id)
    _set(store, "task.undefer", task_id, "UPDATE tasks SET status = 'open' WHERE id = %s")


def flag(store: Store, task_id: str, why: str | None) -> None:
    """Set a flag (the task can't start until it is cleared), or clear it with no reason."""
    t = get(store, task_id)
    if why is not None:
        why = _text("the reason", why)
        if t["status"] not in ("open", "deferred"): raise Refused("only a task that hasn't started can be flagged; %s is %s" % (task_id, t["status"]))
    _set(store, "task.flag" if why else "task.unflag", task_id, "UPDATE tasks SET flag = %s WHERE id = %s", why, flag=why)


def set_owner(store: Store, task_id: str, owner: str) -> None:
    roster.check_owner(owner)
    t = get(store, task_id)
    if t["status"] in ("running", "review", "closed"): raise Refused("%s is %s: its owner can't change now" % (task_id, {"review": "in review"}.get(t["status"], t["status"])))
    _set(store, "task.owner", task_id, "UPDATE tasks SET owner = %s WHERE id = %s", owner, owner=owner, was=t["owner"])


def _unstarted(t: dict, what: str) -> None:
    if t["status"] not in ("open", "deferred"):
        raise Refused("only a task that hasn't started can be %s; %s is %s" % (what, t["id"], {"review": "in review"}.get(t["status"], t["status"])))


def set_repo(store: Store, task_id: str, repo: str) -> None:
    """Which repo a task's session works in: the game's, or the board's own (for the board's code and the skills)."""
    t = get(store, task_id); _unstarted(t, "moved to another repo")
    if repo not in REPOS: raise Refused("a task works in the game's repo or the board's (game or board), not %r" % repo)
    if t["branch"]: raise Refused("%s already has work on branch %s in the %s repo" % (task_id, t["branch"], t["repo"]))
    if repo == "board" and (t["needs_editor"] or t["needs_batch_unity"]): raise Refused("%s needs Unity, which belongs to the game's repo" % task_id)
    _set(store, "task.repo", task_id, "UPDATE tasks SET repo = %s WHERE id = %s", repo, repo=repo, was=t["repo"])


def ever_started(store, t: dict) -> str | None:
    """Why a task has started at some time, kept however it was ended since: a stopped, crashed or usage-paused run
    leaves it open, with who started it, its branch and its runs. None when it never has."""
    if t["status"] not in ("open", "deferred"): return {"review": "in review"}.get(t["status"], t["status"])
    if t["started_by"] or t["branch"] or store.one("SELECT 1 AS x FROM runs WHERE task_id = %s LIMIT 1", t["id"]):
        return "open again after a run" + (" on branch %s" % t["branch"] if t["branch"] else "")
    return None


def set_needs(store: Store, task_id: str, needs) -> None:
    """Set everything a task needs alone, as the words --needs takes; none clears them. Only while it never started.
    Made under the claim's own lock and checked again in its transaction, so a start either sees the new needs or
    this is refused: a start that read the old ones finds them changed at its claim and does not start."""
    from board import locks
    tid = get(store, task_id)["id"]                # an id from a retired board names the task it became
    needs = list(dict.fromkeys(needs))
    for n in needs:
        if n not in SHARED and n not in AREAS: raise Refused("a task can need %s, not %r" % (", ".join((*SHARED, *AREAS)), n))
    admit = locks.hold(locks.ADMIT, 30, task=tid, what="setting needs")
    if admit is None: raise Refused("%s's needs were not set: a task's start held the board for 30 seconds; try again" % tid)
    try:
        with store.change("task.needs", tid, needs=needs) as (cur, d):
            r = _Reading(cur); t = r.one("SELECT * FROM tasks WHERE id = %s", tid)
            if (why := ever_started(r, t)): raise Refused("only a task that has never started can be given other needs; %s is %s" % (tid, why))
            if t["repo"] == "board" and any(n in SHARED for n in needs):
                raise Refused("%s works in the board's repo; the Unity Editor and batch Unity belong to the game's" % tid)
            if sorted(needs) == sorted(needs_of(t)): raise Refused("%s already needs %s" % (tid, ", ".join(needs) or "nothing"))
            d["was"] = needs_of(t)
            cur.execute("UPDATE tasks SET needs_editor = %s, needs_batch_unity = %s, areas = %s WHERE id = %s "
                        "AND status IN ('open', 'deferred') AND started_by IS NULL AND branch IS NULL",
                        ("editor" in needs, "batch-unity" in needs, ",".join(a for a in AREAS if a in needs) or None, tid))
            if cur.rowcount != 1: raise Refused("%s started while its needs were being set: they are as they were" % tid)
    finally: admit.release()


def rewrite(store: Store, task_id: str, body: str, title: str | None = None) -> None:
    """Reword a task that hasn't started. What it said before is kept, and a flag for old wording is cleared."""
    t = get(store, task_id); _unstarted(t, "reworded")
    body = _text("the new body", body); title = _text("the new title", title) if title is not None else t["title"]
    if body == t["body"].strip() and title == t["title"]: raise Refused("that is what %s already says" % task_id)
    flag = None if (t["flag"] or "").startswith("old wording") else t["flag"]
    with store.change("task.rewrite", t["id"], was_title=t["title"], was_body=t["body"], was_flag=t["flag"]) as (cur, d):
        cur.execute("UPDATE tasks SET title = %s, body = %s, flag = %s WHERE id = %s", (title, body, flag, t["id"]))


def before(store: Store, task_id: str) -> dict | None:
    """What a task said before it was last reworded: its title and body then, who reworded it and when."""
    import json
    ev = store.one("SELECT at, actor, details FROM events WHERE kind = 'task.rewrite' AND task_id = %s ORDER BY id DESC LIMIT 1", task_id)
    if not ev: return None
    d = json.loads(ev["details"])
    return {"title": d["was_title"], "body": d["was_body"], "by": ev["actor"], "at": ev["at"]}


def _target(store: Store, target: str) -> tuple[str, dict]:
    return ("pages", get_page(store, target)) if target.startswith("p-") else ("tasks", get(store, target))


def set_priority(store: Store, target: str, priority: int | None) -> None:
    """A priority line, P0 (first) to P4, on a task or a page; None removes it."""
    if priority is not None and priority not in range(5): raise Refused("a priority is 0 (first) to 4, or 'none' to remove the line")
    table, _ = _target(store, target)
    with store.change("priority.set", target if table == "tasks" else None, target=target, priority=priority) as (cur, d):
        cur.execute("UPDATE %s SET priority = %%s WHERE id = %%s" % table, (priority, target))


def set_orders(store: Store, target: str, orders: str | None) -> None:
    """Standing orders (off, copy, design) on a page or a tree's task; None makes a task inherit again."""
    table, _ = _target(store, target)
    if orders is None and table == "pages": orders = "off"
    if orders is not None and orders not in ("off", "copy", "design"): raise Refused("standing orders are off, copy or design")
    with store.change("orders.set", target if table == "tasks" else None, target=target, orders=orders) as (cur, d):
        before = Board(_Reading(cur)); on = {i for i in before.tasks if before.autopilot_may(i)}
        cur.execute("UPDATE %s SET orders = %%s WHERE id = %%s" % table, (orders, target))
        after = Board(_Reading(cur))               # switched off: every task of it waiting leaves, whoever queued it, fixes too,
        off = [i for i in on if not after.autopilot_may(i) and after.tasks[i]["queued_at"] is not None]
        if off:                                    # in the same commit, so no claim finds it still queued under orders off;
            d["unqueued"] = off                    # a fix taken out is kept out, as board unqueue keeps it, until board queue
            _take_out(cur, after, off)
    keep_queue(store)                              # on: its ready tasks join the queue


class _Reading:
    """Reads through a transaction's own cursor, so a Board built on it sees what the transaction sees."""
    def __init__(self, cur): self.cur = cur
    def all(self, sql, *args) -> list[dict]:
        self.cur.execute(sql, args); return list(self.cur.fetchall())
    def one(self, sql, *args) -> dict | None:
        self.cur.execute(sql, args); return self.cur.fetchone()


def _stamps(n: int) -> list:
    """n times, to the microsecond and one apart: when tasks queued together were queued, in their order."""
    at = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
    return [at + datetime.timedelta(microseconds=k) for k in range(n)]


def _queueable(board: Board, task_id: str) -> bool:
    """Whether a task may wait in the queue: not George's, ready but for an area another task holds, and new work or
    a fix of a task in review."""
    t = board.tasks[task_id]
    return t["owner"] != "george" and (t["origin"] != "review" or board.is_fix(task_id)) and not board.not_ready(task_id, areas=False)


def queue_fix(store: Store, cur, fix_id: str, by: str) -> None:
    """A review's fix joins the queue as it is filed, at its head, as whoever started the task it fixes."""
    cur.execute("UPDATE tasks SET queued_at = %s, queued_by = %s WHERE id = %s", (_stamps(1)[0], by, fix_id))


def enqueue(store: Store, task_id: str, by: str = "george") -> None:
    """Put one task in the queue, as George's own or autopilot's; one already there keeps its place. A fix of a task in
    flight is in the queue already, at its head."""
    board = Board(store); t = board.tasks[get(store, task_id)["id"]]
    if t["owner"] == "george": raise Refused("%s is George's own to do: it is never queued" % t["id"])
    if t["id"] in board.queue() and (t["queued_by"] == by or t["origin"] == "review"): return    # a fix keeps whom it starts as
    with store.change("queue.add", t["id"], by=by) as (cur, _):
        cur.execute("UPDATE tasks SET queued_at = COALESCE(queued_at, %s), queued_by = %s, kept_out = FALSE WHERE id = %s", (_stamps(1)[0], by, t["id"]))


def queue(store: Store, target: str) -> list[str]:
    """board queue: put every ready task of a page, or of a task's tree, in the queue in priority order, as George's. A
    task George owns is never queued; a fix of a task in review taken out goes back at the queue's head. Returns those queued."""
    table, row = _target(store, target); board = Board(store)
    if table == "tasks" and row["owner"] == "george": raise Refused("%s is George's own to do: it is never queued" % row["id"])
    ids = board.tree_of(row["id"]) if table == "tasks" else board.on_page(row["id"])
    todo = sorted((i for i in ids if _queueable(board, i) and board.tasks[i]["queued_by"] != "george"
                   and not (board.is_fix(i) and board.tasks[i]["queued_at"] is not None)),
                  key=lambda i: (board.line(i), board.tasks[i]["created_at"], i))
    if not todo: return []
    with store.change("queue.add", None, target=row["id"], tasks=todo, by="george") as (cur, _):
        for i, at in zip(todo, _stamps(len(todo))):
            cur.execute("UPDATE tasks SET queued_at = COALESCE(queued_at, %s), queued_by = 'george', kept_out = FALSE WHERE id = %s", (at, i))
    return todo


def unqueue(store: Store, target: str) -> list[str]:
    """board unqueue: take every queued task of a page, or of a task's tree, out of the queue. A review's fix taken out
    is kept out: it does not join again by itself until board queue puts it back. Returns those taken out."""
    table, row = _target(store, target); board = Board(store)
    ids = board.tree_of(row["id"]) if table == "tasks" else board.on_page(row["id"])
    out = [i for i in ids if board.tasks[i]["queued_at"] is not None]
    if out:
        with store.change("queue.remove", None, target=row["id"], tasks=out) as (cur, _): _take_out(cur, board, out)
    return out


def _take_out(cur, board: Board, ids: list[str]) -> None:
    """Take tasks out of the queue. What would join again by itself, a review's fix or a task George answered, is
    kept out until board queue or board start puts it back."""
    cur.execute("UPDATE tasks SET queued_at = NULL, queued_by = NULL, kept_out = FALSE WHERE id IN (%s)" % ", ".join(["%s"] * len(ids)), ids)
    keep = [i for i in ids if board.tasks[i]["origin"] == "review" or i in board.answered]
    if keep: cur.execute("UPDATE tasks SET kept_out = TRUE WHERE id IN (%s)" % ", ".join(["%s"] * len(keep)), keep)


def keep_queue(store: Store) -> dict:
    """Bring the queue in line with standing orders: every ready task whose orders are on joins it, as autopilot's,
    the moment it is ready (an area another task holds does not keep it out); one autopilot queued whose orders are
    now off leaves it, as does any queued task that is no longer open or is now George's own, and a fix whose task is
    no longer in review. A fix of a task in review joins again whenever it is ready and not in it, whatever the page's
    orders: after a start that took it out and a question since answered, say. So does a task George answered, as
    whoever started it, and at the queue's head after the fixes (Board.queue); one autopilot started only while its
    orders are on. Only one board unqueue or orders switched off took out stays out by itself. Returns what joined and
    what left."""
    board = Board(store)
    def rejoins(i: str, t: dict) -> bool:
        if t["origin"] == "review": return not t["kept_out"]
        if i in board.answered and t["kept_out"]: return False    # George took it out after his answer: whatever its orders
        return board.autopilot_may(i) or (i in board.answered and board.started_by(i) != "autopilot")
    joins = sorted((i for i, t in board.tasks.items() if t["queued_at"] is None and _queueable(board, i) and rejoins(i, t)),
                   key=lambda i: (board.line(i), board.tasks[i]["created_at"], i))
    leaves = [i for i, t in board.tasks.items() if t["queued_at"] is not None and (
        t["status"] != "open" or t["owner"] == "george" or (t["origin"] == "review" and not board.is_fix(i))
        or (t["queued_by"] == "autopilot" and t["origin"] != "review" and not board.autopilot_may(i)))]
    if joins or leaves:
        with store.change("queue.keep", None, joined=joins, left=leaves) as (cur, _):
            for i, at in zip(joins, _stamps(len(joins))):
                fix = board.tasks[i]["origin"] == "review"     # a fix as whoever started the task it fixes, as a review files it
                by = (board.tasks[board.tasks[i]["parent_id"]]["started_by"] or "george") if fix else board.started_by(i) if i in board.answered else "autopilot"
                cur.execute("UPDATE tasks SET queued_at = %s, queued_by = %s WHERE id = %s AND queued_at IS NULL", (at, by, i))
            if leaves:
                cur.execute("UPDATE tasks SET queued_at = NULL, queued_by = NULL WHERE id IN (%s)" % ", ".join(["%s"] * len(leaves)), leaves)
    return {"joined": joins, "left": leaves}


def set_work(store: Store, task_id: str, work: str | None) -> None:
    if work is not None and work not in ("copy", "design"): raise Refused("a work kind is copy or design, or 'none'")
    _set(store, "task.work", task_id, "UPDATE tasks SET work = %s WHERE id = %s", work, work=work)


def add_wait(store: Store, task_id: str, on: str) -> None:
    get(store, task_id); get(store, on)
    if task_id == on: raise Refused("a task can't wait on itself")
    seen, todo = set(), [on]
    while todo:                                    # would this make a ring of waits?
        x = todo.pop()
        if x == task_id: raise Refused("%s already waits on %s, directly or through others: that would be a ring" % (on, task_id))
        if x in seen: continue
        seen.add(x); todo += [w["waits_on"] for w in store.all("SELECT waits_on FROM waits WHERE task_id = %s", x)]
    with store.change("wait.add", task_id, on=on) as (cur, d):
        cur.execute("INSERT IGNORE INTO waits (task_id, waits_on) VALUES (%s, %s)", (task_id, on))


def remove_wait(store: Store, task_id: str, on: str) -> None:
    with store.change("wait.remove", task_id, on=on) as (cur, d):
        cur.execute("DELETE FROM waits WHERE task_id = %s AND waits_on = %s", (task_id, on))


def move(store: Store, task_id: str, page_id: str | None) -> None:
    """Move a task, with everything under it, to another page. None moves a moved task back under its parent."""
    t = get(store, task_id)
    if page_id is None:
        if t["parent_id"] is None: raise Refused("%s is a root: it has no parent to go back under. Move it to a page" % task_id)
        if t["page_id"] is None: raise Refused("%s was not moved: it already sits under its parent" % task_id)
    else:
        get_page(store, page_id)
    _set(store, "task.move", task_id, "UPDATE tasks SET page_id = %s WHERE id = %s", page_id, page=page_id, was=t["page_id"])
