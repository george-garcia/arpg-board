"""Landing: what happens to a task once its pull request is open. One pass, run every two minutes by a timer:
a merged pull request closes its task, one closed without merging reopens it, and a task autopilot started is merged
by the board itself once its review is clean and CI is green. A task George started is never merged by the board.
Spec: docs/reference/specs/reviews.md, section 3."""
from __future__ import annotations

import json, os, time

from board import batch, locks, records, reviews, tasks, workspace
from board import rules as rulebook
from board.store import Refused, Store, now

# Paths whose changes always wait for George's own merge, even on a task autopilot started (design document, Q6). In
# both repos a session's hooks wait for him, so do the settings that register them and say what it may not run, and
# so does what a session or a reviewer is given to read (adr/0034): a check reads words, not what they mean, so a
# person who reads meaning sees each change.
GEORGE_MERGES = {"game": ("ProjectSettings/", "Packages/", ".github/", ".claude/hooks/", ".claude/settings.json",
                          "AGENTS.md", "CLAUDE.md", ".claude/skills/", "Tools/ci/check_rule_tests.py"),
                 "board": ("board/hooks.py", "board/session.py", ".claude/hooks/", ".claude/settings.json", "service/", ".github/", "roster.toml",
                           "skills/", "AGENTS.md", "CLAUDE.md", "board/messages.py", "board/questions.py", "board/reviews.py")}
PASSED = ("SUCCESS", "NEUTRAL", "SKIPPED")
NOT_DONE = "Not done: "          # how the outcome of a fix closed by a merge before it was finished begins
UNKNOWN = "Not known if done: "  # and of one whose pushed commit can't be checked against what merged


def ci(rollup: list[dict], required: list[str] | None = None) -> str:
    """What CI says about a pull request: green, pending or failed. With the checks a repo requires named, it is
    green only when each of them has passed: GitHub lists no checks at all for the first moments after a push, and
    that must read as pending, never as passed."""
    states = [(c.get("conclusion") or c.get("state") or c.get("status") or "").upper() for c in rollup or []]
    if any(s in ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE") for s in states): return "failed"
    if any(s not in PASSED for s in states): return "pending"
    passed = {c.get("name") or c.get("context") for c in rollup or []}
    return "pending" if any(name not in passed for name in required or []) else "green"


def seen(task_id: str) -> dict:
    """What the last pass saw of a task's pull request. Kept on this machine only, for the stage the board shows."""
    try:
        with open(os.path.join(locks.state_dir("prs"), task_id + ".json")) as f: return json.load(f)
    except (OSError, ValueError): return {}


def _note(task_id: str, **facts) -> None:
    path = os.path.join(locks.state_dir("prs"), task_id + ".json")
    with open(path + ".tmp", "w") as f: json.dump(dict(facts, at=int(time.time())), f)
    os.replace(path + ".tmp", path)


def _ci_failed(store: Store, t: dict, repo: str, pr: dict) -> list[str]:
    """A pull request whose own checks fail goes back to its owner as a fix task, once for each commit, carrying the
    end of each failing job's log; past the ci_fixes setting it waits for George (reviews 3.15)."""
    from board import batch
    head = pr.get("headRefOid") or ""
    if not head: return []                        # which commit failed can't be told: nothing is sent back twice for one
    if locks.live(t["id"]) or store.one("SELECT 1 AS x FROM tasks WHERE parent_id = %s AND origin = 'review' AND status NOT IN ('closed', 'review')", t["id"]):
        return []                                  # a review or a fix is under way: what it pushes is checked again
    if store.one("SELECT 1 AS x FROM events WHERE task_id = %s AND kind = 'ci.failed' AND details LIKE %s", t["id"], '%' + head + '%'):
        return []                                  # this commit was sent back already, or given up on
    rollup = pr.get("statusCheckRollup") or []
    failed = sorted({c.get("name") or c.get("context") or "a check" for c in rollup if (c.get("conclusion") or c.get("state") or "").upper() in batch.FAILED})
    fix = batch.send_back(store, t, "ci.failed", "CI fails on this pull request: ",
                          "The checks of pull request %s for %s fail at its commit %s: %s.\n\n%s\n\nFind what the change breaks and fix it on the same branch.\n\n"
                          "Done when those checks pass on the pull request." % (t["pull_request"], t["id"], head[:8], ", ".join(failed), batch.failing_output(repo, rollup)),
                          head=head, checks=failed)
    if not fix: return ["%s: CI fails on pull request %s again; it has been sent back %s times, so it waits for George" % (t["id"], t["pull_request"], records.setting(store, "ci_fixes"))]
    return ["%s: CI fails on pull request %s (%s); a task to fix it is filed" % (t["id"], t["pull_request"], ", ".join(failed))]


def waits_for_george(task: dict, files: list[dict]) -> list[str]:
    """The changed paths in a pull request that only George merges."""
    return [f["path"] for f in files or [] if f.get("path", "").startswith(GEORGE_MERGES[task["repo"]])]


def land(store: Store) -> list[str]:
    """One pass over every pull request the board is waiting on. Returns what it did, a line each."""
    did = []
    still_open: dict[str, list[dict]] = {}; prs: dict[str, dict] = {}; owns: dict[str, list] = {}; repos: dict[str, str] = {}
    board = tasks.Board(store)
    waiting = store.all("SELECT * FROM tasks WHERE status = 'review' AND origin <> 'review' AND pull_request IS NOT NULL ORDER BY created_at, pull_request")
    waiting.sort(key=lambda t: board.inherited(t["id"], "priority") if board.inherited(t["id"], "priority") is not None else 9)
    for t in waiting:
        try:
            repo = workspace.repo_of(store, t)
            pr = json.loads(workspace.git(repo, "pr", "view", str(t["pull_request"]), "--json",
                                          "state,headRefOid,mergeable,mergeStateStatus,statusCheckRollup,files", tool="gh"))
        except (workspace.GitFailed, Refused, ValueError) as e:
            did.append("%s: could not ask GitHub about pull request %s (%s)" % (t["id"], t["pull_request"], str(e)[:120])); continue
        checks = ci(pr.get("statusCheckRollup")); own = waits_for_george(t, pr.get("files"))
        was = seen(t["id"]).get("clashes", {})
        _note(t["id"], state=pr["state"], ci=checks, george=bool(own), head=pr.get("headRefOid"), clashes=was)
        prs[t["id"]] = pr; owns[t["id"]] = own; repos[repo] = t["repo"]
        if pr["state"] == "OPEN": still_open.setdefault(repo, []).append(t)
        if pr["state"] == "OPEN" and checks == "failed": did += _ci_failed(store, t, repo, pr)
        if pr["state"] == "MERGED":
            held = locks.take(locks.task(t["id"]), task=t["id"], what="landing")    # a review records its findings under this lock
            if not held:
                did.append("%s: pull request %s is merged; the task closes once %s on it ends" % (t["id"], t["pull_request"], (locks.holder(locks.task(t["id"])) or {}).get("what", "what is")))
                continue
            try:
                if store.one("SELECT status FROM tasks WHERE id = %s", t["id"])["status"] != "review": continue
                follow = _close(store, t, repo, merged=pr.get("headRefOid") or None)     # under the lock: a fix's push is done by now, or has not begun
            except workspace.GitFailed as e:
                did.append("%s: pull request %s is merged; the task closes once what merged can be read from GitHub (%s)" % (t["id"], t["pull_request"], str(e)[:120])); continue
            finally: held.release()
            did.append("%s: pull request %s is merged; the task is closed" % (t["id"], t["pull_request"]))
            if follow: did.append("%s: findings were still open when pull request %s merged; they are filed as %s" % (t["id"], t["pull_request"], follow))
        elif pr["state"] == "CLOSED":
            with store.change("task.unmerged", t["id"], pull_request=t["pull_request"]) as (cur, _):
                cur.execute("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", (t["id"],))
                rulebook.dropped(store, cur, [t["id"]] + [r["id"] for r in cur.fetchall()])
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
    for name in ("game", "board"):                 # a repo with nothing waiting may still have a batch in flight to look at
        path = records.path_setting(store, name + "_repo")       # the game's always: its rules pages may need a batch of their own
        if (name == "game" and os.path.exists(os.path.join(path, ".git"))) or batch.state(path).get("batch") or batch.state(path).get("next"):
            repos.setdefault(path, name)
    for repo, name in repos.items():
        did += batch.step(store, board, repo, name, waiting, prs, owns)
    did += _warn(still_open)
    from board import runner
    did += runner.started(runner.dispatch(store))  # what this pass freed (a seat, a place in flight) goes to the queue's next
    if "game" in repos.values():                   # every pass: the board's copy of the game follows main, for its readers
        try: workspace.game_main(store)
        except Refused as e: did.append(str(e))
    try:                                           # every pass: a closed task's workspace goes, however the task was closed
        removed, _ = workspace.tidy(store)
        did += ["removed the workspace %s" % f for f in removed if not f.startswith("what ")]
    except Refused: pass
    from board import update                       # last: it may move the code this pass runs from
    did += update.step(store)
    return did


def _pushed(cur, task_id: str) -> str | None:
    """The commit a task's last session pushed, as its run.end event says."""
    cur.execute("SELECT details FROM events WHERE kind = 'run.end' AND task_id = %s ORDER BY id DESC LIMIT 1", (task_id,))
    e = cur.fetchone()
    return json.loads(e["details"]).get("commit") if e and e["details"] else None


def _ran_to(cur, repo: str, branch: str, task_id: str) -> str | None:
    """The commit the branch pointed at when a task's last finished session ended, as the branch's reflog in the
    board's checkout says (the workspaces are its worktrees): what a session pushed before its run.end kept it."""
    cur.execute("SELECT ended_at FROM runs WHERE task_id = %s AND kind = 'work' AND ended_as = 'done' ORDER BY ended_at DESC LIMIT 1", (task_id,))
    r = cur.fetchone()
    return workspace.at(repo, branch, r["ended_at"]) if r and r["ended_at"] else None


def closed_unmerged(cur, task_id: str) -> None:
    """Inside the change that closes a task other than by its merge: each of its review fixes not yet closed closes as
    not done, since nothing will land its work. A pull request closed unmerged reopens its task instead (land), and its
    fixes stay, for the task may push them again."""
    cur.execute("SELECT status, pull_request FROM tasks WHERE id = %s", (task_id,))
    t = cur.fetchone()
    if not t or t["status"] != "closed": return
    cur.execute("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review' AND status <> 'closed'", (task_id,))
    fixes = [r["id"] for r in cur.fetchall()]
    cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s, flag = NULL, outcome = %s "
                "WHERE parent_id = %s AND origin = 'review' AND status <> 'closed'",
                (now(), NOT_DONE + "%s was closed without %s, so this fix's work will not land." % (
                    task_id, "its pull request, %s, being merged" % t["pull_request"] if t["pull_request"] else "a merge"), task_id))
    rulebook.dropped(None, cur, fixes)             # nor will the rules it proposed


def _close(store: Store, t: dict, repo: str, merged: str | None = None) -> str | None:
    """Close a task whose pull request merged, and its fix tasks, under its lock. Returns the follow-up's id, if any.
    merged is the head GitHub says the pull request merged at, if it says. A fix waiting for its review whose commit is not in what merged
    closes as not done, and a finding a review resolved by reading a commit that is not in it is open again."""
    workspace.git(repo, "fetch", "--quiet", "origin")          # what merged, and what was pushed since, can be read here
    merged = workspace.merge_head(repo, t["pull_request"], merged)     # and the merged head, kept on the pull request's ref when the branch is gone
    held = locks.hold(rulebook.LOCK, rulebook.LOCK_WAIT, what="checking a merged task's accepted rules against the game's main")
    try: return _closing(store, t, repo, merged, held)
    finally:
        if held: held.release()


def _closing(store: Store, t: dict, repo: str, merged: str | None, held) -> str | None:
    """_close, holding the rules' lock (held; None when it could not be had). A batch of the board's brought the
    proposals it carried into force as main moved to it, its pages checked and its CI run on them; what is accepted and
    still proposed now reached main some other way, by a merge George made by hand, so each is checked against the
    game's main first, as one George accepts is (rules spec 6.2). One that fails goes back to him, with why."""
    ids = [t["id"]] + [r["id"] for r in store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t["id"])]
    checked = rulebook.checking(store, ids) if held else {}      # the lock not had: none is checked, so each goes back to George
    returned: dict[str, str] = {}
    with store.change("task.landed", t["id"], pull_request=t["pull_request"]) as (cur, d):
        cur.execute("SELECT details FROM events WHERE kind = 'review.done' AND task_id = %s", (t["id"],))
        again = [i for e in cur.fetchall() for x in [json.loads(e["details"] or "{}")] if x.get("resolved")
                 and not workspace.merged_in(repo, x.get("commit"), merged) for i in x["resolved"]]
        if again:
            cur.execute("UPDATE findings SET state = 'open' WHERE state = 'fixed' AND task_id = %%s AND id IN (%s)" % ", ".join(["%s"] * len(again)), (t["id"], *again))
            d["reopened"] = sorted(set(again))
        follow = _left_open(store, cur, t)
        also = "; its findings are in " + follow if follow else ""
        cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s WHERE id = %s", (now(), t["id"]))
        cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s, flag = NULL, outcome = %s "      # a fix whose work never landed is not done work
                    "WHERE parent_id = %s AND origin = 'review' AND status NOT IN ('closed', 'review')",
                    (now(), NOT_DONE + "pull request %s was merged before this fix was finished%s." % (t["pull_request"], also), t["id"]))
        cur.execute("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review' AND status = 'review'", (t["id"],))
        for fix in cur.fetchall():                 # pushed, waiting for its review: did the merge take its commit?
            commit = _pushed(cur, fix["id"]) or _ran_to(cur, repo, t["branch"], fix["id"])   # pushed before run.end kept its commit: the branch then
            took = workspace.in_merge(repo, commit, merged)
            if took: continue
            if took is None:                       # no proof either way: it is not called not done
                outcome = UNKNOWN + "pull request %s was merged, and whether it took this fix's work can't be told: %s%s." % (
                    t["pull_request"], "the commit it pushed was not kept" if not commit
                    else "GitHub does not say what it merged, and main does not hold this fix's commit %s" % commit[:10] if not merged
                    else "its commit %s, or what merged, is not in the board's checkout" % commit[:10], also)
            else:
                outcome = NOT_DONE + "pull request %s was merged without this fix's commit %s; it is on %s and not in main%s." % (t["pull_request"], commit[:10], t["branch"], also)
            cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s, flag = NULL, outcome = %s WHERE id = %s", (now(), outcome, fix["id"]))
        cur.execute("UPDATE tasks SET status = 'closed', closed_at = %s, flag = NULL, outcome = COALESCE(outcome, %s) "
                    "WHERE parent_id = %s AND origin = 'review' AND status <> 'closed'",
                    (now(), "Its pull request, %s, was merged." % t["pull_request"], t["id"]))
        from board import balance
        took = balance.fixes_in(cur, repo, t, merged)     # the fixes the merge took: their entries and rules are main's now
        balance.landed(cur, t["id"], took)
        d["rules"] = rulebook.landed(store, cur, [t["id"]] + took, checked, returned)
        if returned: d["returned"] = returned      # George's again: why each may not come into force, on the Rules page
        cur.execute("SELECT id FROM tasks WHERE parent_id = %%s AND origin = 'review' AND outcome LIKE %%s%s" % (
                    " AND id NOT IN (%s)" % ", ".join(["%s"] * len(took)) if took else ""), (t["id"], NOT_DONE + "%", *took))
        rulebook.dropped(store, cur, [r["id"] for r in cur.fetchall()])    # a fix whose work was left out: its rules never land
        if follow: d["follow_up"] = follow
    return follow


def _left_open(store: Store, cur, t: dict, merged: bool = True) -> str | None:
    """A task closing on a merge leaves no finding open on it: every one still open, at any severity, goes to one
    follow-up task under it, the P2 findings a later review left open among them. One a split-off task holds is no
    longer open and stays where it is. Returns the follow-up's id, or None when nothing was open. merged: GitHub says
    the pull request merged; a task closed by hand without that is not said to have."""
    cur.execute("SELECT * FROM findings WHERE task_id = %s AND state = 'open' ORDER BY severity, id", (t["id"],))
    left = list(cur.fetchall())
    if not left: return None
    listed = "\n\n".join("%s (%s). %s" % (f["id"], f["severity"], f["text"]) for f in left)
    how = ("merged", "Pull request %s for %s was merged with these review findings still open." % (t["pull_request"], t["id"])) if merged else \
          ("closed", "%s was closed while its pull request %s was in review, and GitHub did not show it merged, with these review findings still open." % (t["id"], t["pull_request"]))
    follow = tasks._insert(store, cur, {"by": "land"}, title=("Findings left open when this %s: " % how[0] + t["title"])[:290], owner=t["owner"],
                           body="%s\n\n%s\n\nDone when each is fixed or shown not to apply." % (how[1], listed),
                           origin="found", parent=t["id"], repo=t["repo"], needs=[n for n in tasks.needs_of(t) if n in tasks.SHARED])
    cur.execute("UPDATE findings SET state = 'accepted', fix_task_id = %%s WHERE id IN (%s)" % ", ".join(["%s"] * len(left)), (follow, *[f["id"] for f in left]))
    return follow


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
