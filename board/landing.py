"""Landing: what happens to a task once its pull request is open. One pass, run every two minutes by a timer:
a merged pull request closes its task, one closed without merging reopens it, and a task autopilot started is merged
by the board itself once its review is clean and CI is green. A task George started is never merged by the board.
Spec: docs/reference/specs/reviews.md, section 3."""
from __future__ import annotations

import json, os, time

from board import locks, records, reviews, tasks, workspace
from board.store import Refused, Store, now

# Paths whose changes always wait for George's own merge, even on a task autopilot started (design document, Q6).
GEORGE_MERGES = {"game": ("ProjectSettings/", "Packages/", ".github/"),
                 "board": ("board/hooks.py", "board/session.py", "service/", ".github/", "roster.toml")}
PASSED = ("SUCCESS", "NEUTRAL", "SKIPPED")


def ci(rollup: list[dict]) -> str:
    """What CI says about a pull request: green, pending or failed. No checks at all counts as green."""
    states = [(c.get("conclusion") or c.get("state") or c.get("status") or "").upper() for c in rollup or []]
    if any(s in ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE") for s in states): return "failed"
    if any(s not in PASSED for s in states): return "pending"
    return "green"


def seen(task_id: str) -> dict:
    """What the last pass saw of a task's pull request. Kept on this machine only, for the stage the board shows."""
    try:
        with open(os.path.join(locks.state_dir("prs"), task_id + ".json")) as f: return json.load(f)
    except (OSError, ValueError): return {}


def _note(task_id: str, **facts) -> None:
    path = os.path.join(locks.state_dir("prs"), task_id + ".json")
    with open(path + ".tmp", "w") as f: json.dump(dict(facts, at=int(time.time())), f)
    os.replace(path + ".tmp", path)


def waits_for_george(task: dict, files: list[dict]) -> list[str]:
    """The changed paths in a pull request that only George merges."""
    return [f["path"] for f in files or [] if f.get("path", "").startswith(GEORGE_MERGES[task["repo"]])]


def land(store: Store) -> list[str]:
    """One pass over every pull request the board is waiting on. Returns what it did, a line each."""
    did = []; busy = set()                         # one pull request at a time is merged or brought up to date in each repo
    still_open: dict[str, list[dict]] = {}
    board = tasks.Board(store)
    waiting = store.all("SELECT * FROM tasks WHERE status = 'review' AND origin <> 'review' AND pull_request IS NOT NULL ORDER BY created_at, pull_request")
    waiting.sort(key=lambda t: board.inherited(t["id"], "priority") if board.inherited(t["id"], "priority") is not None else 9)
    for t in waiting:
        try:
            repo = workspace.repo_of(store, t)
            pr = json.loads(workspace.git(repo, "pr", "view", str(t["pull_request"]), "--json",
                                          "state,mergeable,mergeStateStatus,statusCheckRollup,files", tool="gh"))
        except (workspace.GitFailed, Refused, ValueError) as e:
            did.append("%s: could not ask GitHub about pull request %s (%s)" % (t["id"], t["pull_request"], str(e)[:120])); continue
        checks = ci(pr.get("statusCheckRollup")); own = waits_for_george(t, pr.get("files"))
        was = seen(t["id"]).get("clashes", {})
        _note(t["id"], state=pr["state"], ci=checks, george=bool(own), clashes=was)
        if pr["state"] == "OPEN": still_open.setdefault(repo, []).append(t)
        if pr["state"] == "MERGED":
            with store.change("task.landed", t["id"], pull_request=t["pull_request"]) as (cur, _):
                cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s WHERE id = %s", (now(), t["id"]))
                cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s, flag = NULL, outcome = COALESCE(outcome, %s) "
                            "WHERE parent_id = %s AND origin = 'review' AND status <> 'closed'",
                            (now(), "Its pull request, %s, was merged." % t["pull_request"], t["id"]))
            did.append("%s: pull request %s is merged; the task is closed" % (t["id"], t["pull_request"]))
        elif pr["state"] == "CLOSED":
            with store.change("task.unmerged", t["id"], pull_request=t["pull_request"]) as (cur, _):
                cur.execute("UPDATE tasks SET status = 'open', flag = %s WHERE id = %s", ("closed without merging: pull request %s was closed" % t["pull_request"], t["id"]))
            did.append("%s: pull request %s was closed without merging; the task is open again and flagged" % (t["id"], t["pull_request"]))
        elif pr.get("mergeable") == "CONFLICTING":   # whoever started it: a branch that can't merge goes back as a task
            if not store.one("SELECT 1 AS x FROM tasks WHERE parent_id = %s AND origin = 'review' AND status NOT IN ('closed', 'review')", t["id"]):
                with store.change("task.conflict", t["id"]) as (cur, d):
                    tasks._insert(store, cur, dict(d, by="land"), title=("Bring this branch up to date with main: " + t["title"])[:290], owner=t["owner"],
                                  body="Pull request %s for %s conflicts with main. Merge main into the branch, settle the conflicts keeping what both sides meant, and run the checks.\n\nDone when the branch merges cleanly and the checks pass." % (t["pull_request"], t["id"]),
                                  origin="review", parent=t["id"], repo=t["repo"],
                                  needs=tasks.needs_of(t))
                did.append("%s: its branch conflicts with main; a task to bring it up to date is filed" % t["id"])
        elif t["started_by"] == "autopilot" and repo not in busy:
            step = _land_one(store, t, repo, pr, checks, own)
            if step: did.append("%s: %s" % (t["id"], step)); busy.add(repo)
    did += _warn(still_open)
    try:                                           # every pass: a closed task's workspace goes, however the task was closed
        removed, _ = workspace.tidy(store)
        did += ["removed the workspace %s" % f for f in removed if not f.startswith("what ")]
    except Refused: pass
    return did


def _warn(still_open: dict[str, list[dict]]) -> list[str]:
    """Test-merge every pair of open branches in a repo, with nothing checked out, and note the pairs that will
    clash, before either lands. Says so once, when a clash is first seen."""
    did = []
    for repo, ts in still_open.items():
        found: dict[str, dict] = {t["id"]: {} for t in ts}
        for i, a in enumerate(ts):
            for b in ts[i + 1:]:
                try: files = workspace.clashes(repo, a["branch"], b["branch"])
                except workspace.GitFailed: continue
                if files: found[a["id"]][b["id"]] = files; found[b["id"]][a["id"]] = files
        for t in ts:
            facts = seen(t["id"]); before = facts.get("clashes", {})
            for other, files in found[t["id"]].items():
                if other not in before and t["id"] < other:
                    did.append("%s and %s will clash when both land (%s). The first to land wins; the other gets a task to bring it up to date" % (t["id"], other, ", ".join(files[:4])))
            facts.pop("at", None); _note(t["id"], **dict(facts, clashes=found[t["id"]]))
    return did


def _land_one(store: Store, t: dict, repo: str, pr: dict, checks: str, own: list[str]) -> str | None:
    """Move one autopilot-started pull request a step towards main, if it is ready for one. Returns what was done."""
    if own or reviews.holding(store, t["id"]) or reviews.rounds(store, t["id"]) == 0: return None
    if store.one("SELECT 1 AS x FROM tasks WHERE parent_id = %s AND origin = 'review' AND status NOT IN ('closed', 'review')", t["id"]): return None
    if store.one("SELECT 1 AS x FROM runs WHERE task_id = %s AND kind = 'review' AND ended_at IS NULL", t["id"]) or locks.live(t["id"]): return None
    n = str(t["pull_request"])
    try:
        if pr.get("mergeStateStatus") == "BEHIND":
            workspace.git(repo, "pr", "update-branch", n, tool="gh")
            return "its branch was behind main and is being brought up to date; CI runs again on the result"
        if checks != "green": return None
        with locks_held("land") as mine:
            if not mine: return None
            workspace.git(repo, "pr", "merge", n, "--merge", tool="gh")
        return "merged pull request %s: its review is clean and CI is green" % n
    except workspace.GitFailed as e:
        return "GitHub refused (%s)" % str(e)[:160]


class locks_held:
    """The landing lock, so two passes never merge at once."""
    def __init__(self, name): self.name = name
    def __enter__(self):
        self.lock = locks.take(self.name, what="landing"); return self.lock
    def __exit__(self, *a):
        if self.lock: self.lock.release()
