"""The batch queue: how reviewed pull requests reach main (George, 8 Dec 2026; the old board's queue of 30 Nov 2026,
rebuilt). main only ever moves to a commit CI tested.

The board merges the reviewed pull requests onto main's latest commit, one merge commit each, with nothing checked
out; pushes the result as a branch of its own with a pull request, so CI tests it once; and when CI passes moves
main to exactly that commit. GitHub then shows every member pull request as merged. A member that will not merge is
left out. A batch that fails is run once more, then split in half until one pull request fails alone.
One batch is in flight in a repo at a time. Spec: docs/reference/specs/reviews.md, section 3.
"""
from __future__ import annotations

import json, os, re, subprocess, time

from board import locks, records, reviews, tasks, workspace
from board.store import Refused, Store

WHO = {"GIT_AUTHOR_NAME": "arpg-board", "GIT_AUTHOR_EMAIL": "board@arpg-board", "GIT_COMMITTER_NAME": "arpg-board", "GIT_COMMITTER_EMAIL": "board@arpg-board"}


def _path(repo: str) -> str:
    return os.path.join(locks.state_dir("batch"), re.sub(r"[^A-Za-z0-9]+", "-", repo).strip("-") + ".json")


def state(repo: str) -> dict:
    """What the queue remembers for a repo: the batch in flight, halves waiting to be tried, pull requests set aside."""
    try:
        with open(_path(repo)) as f: return json.load(f)
    except (OSError, ValueError): return {}


def _save(repo: str, st: dict) -> None:
    with open(_path(repo) + ".tmp", "w") as f: json.dump(st, f, indent=1)
    os.replace(_path(repo) + ".tmp", _path(repo))


def in_flight(task_id: str, repo: str) -> bool:
    return task_id in ((state(repo).get("batch") or {}).get("members") or [])


def _head(repo: str, ref: str) -> str | None:
    p = subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref], cwd=repo, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def required(store: Store, repo_name: str) -> list[str]:
    """The checks CI must pass on a batch in this repo before main moves to it. None for a repo with no CI."""
    v = records.setting(store, repo_name + "_checks")
    return [] if v == "none" else [c.strip() for c in v.split(",") if c.strip()]


def _landed(repo: str, branch: str) -> bool:
    head = _head(repo, "refs/remotes/origin/" + branch)
    return bool(head) and subprocess.run(["git", "merge-base", "--is-ancestor", head, workspace.MAIN], cwd=repo, capture_output=True).returncode == 0


def ready(store: Store, board, repo_name: str, waiting: list[dict], prs: dict[str, dict], own: dict[str, list]) -> list[dict]:
    """The tasks whose pull request may go into a batch now, highest priority first: reviewed, nothing holding it,
    no fix unfinished, not being worked or reviewed, and touching nothing only George merges."""
    takes = records.setting(store, "batch_takes"); out = []
    repo = workspace.repo_of(store, {"repo": repo_name})
    for t in waiting:
        if t["repo"] != repo_name or (prs.get(t["id"]) or {}).get("state") != "OPEN" or own.get(t["id"]): continue
        if _landed(repo, t["branch"]): continue                               # already in main: the pass closes it next
        from board import landing
        if landing.seen(t["id"]).get("ci") == "failed": continue              # its own checks failed: a batch would only fail too
        if reviews.reviewed_commit(store, t["id"]) != _head(repo, "refs/remotes/origin/" + t["branch"]): continue      # changed since its review
        if takes == "autopilot" and t["started_by"] != "autopilot": continue
        last = store.one("SELECT ended_as FROM runs WHERE task_id = %s AND kind = 'review' ORDER BY started_at DESC, ended_at DESC LIMIT 1", t["id"])
        if not last or last["ended_as"] != "done" or reviews.holding(store, t["id"]) or locks.live(t["id"]): continue
        if store.one("SELECT 1 AS x FROM tasks WHERE parent_id = %s AND origin = 'review' AND status NOT IN ('closed', 'review')", t["id"]): continue
        out.append(t)
    return out


def step(store: Store, board, repo: str, repo_name: str, waiting: list[dict], prs: dict[str, dict], own: dict[str, list]) -> list[str]:
    """Move a repo's queue one step: look at the batch in flight, or build the next one. Returns what it did."""
    if records.setting(store, "batch") == "off": return []
    st = state(repo); did = []
    try:
        workspace.git(repo, "fetch", "--quiet", "--prune", "origin")
        if st.get("batch"):
            did += _look(store, repo, repo_name, st, {t["id"]: t for t in waiting})
            if st.get("batch") or any("landed" in x for x in did): _save(repo, st); return did      # after a landing, the next pass builds
        can = ready(store, board, repo_name, waiting, prs, own)
        branch = {t["id"]: t["branch"] for t in waiting}
        st["aside"] = {k: v for k, v in (st.get("aside") or {}).items() if k in branch and _head(repo, "refs/remotes/origin/" + branch[k]) == v}
        can = [t for t in can if t["id"] not in st["aside"]]                # set aside until its branch changes
        halves = st.get("next") or []
        if halves:
            want = [t for t in can if t["id"] in halves[0]]; st["next"] = halves[1:]
        else:
            want = can[:int(records.setting(store, "batch_size"))]
        if want or repo_name == "game": did += _build(store, repo, repo_name, st, want)
        _save(repo, st)
    except workspace.GitFailed as e:
        did.append("the batch queue could not go on: %s" % str(e)[:200])
    return did


def _build(store: Store, repo: str, repo_name: str, st: dict, want: list[dict]) -> list[str]:
    main = _head(repo, workspace.MAIN); acc = main; members, heads, left = [], {}, []
    env = dict(os.environ, **WHO)
    for t in want:
        head = _head(repo, "refs/remotes/origin/" + t["branch"])
        if not head or head != _head(repo, "refs/heads/" + t["branch"]): left.append((t["id"], "its branch is not pushed as it stands here")); continue
        p = subprocess.run(["git", "merge-tree", "--write-tree", "--no-messages", acc, head], cwd=repo, capture_output=True, text=True)
        if p.returncode != 0: left.append((t["id"], "it does not merge with what is ahead of it")); continue
        tree = p.stdout.split()[0]
        c = subprocess.run(["git", "commit-tree", tree, "-p", acc, "-p", head, "-m", "%s (#%s)\n\nTask %s on the board." % (t["title"], t["pull_request"], t["id"])],
                           cwd=repo, capture_output=True, text=True, env=env)
        if c.returncode != 0: raise workspace.GitFailed("git commit-tree: %s" % c.stderr.strip()[-200:])
        acc = c.stdout.strip(); members.append(t["id"]); heads[t["id"]] = head
    did = ["%s is left out of this batch: %s" % x for x in left]
    pages_tree = None
    if repo_name == "game":                        # the rules pages, as the store and this batch's own proposals have them
        from board import export
        made = export.commit(repo, acc, export.pages(store, members))
        if made: acc, pages_tree = made
    if not members and (not pages_tree or st.get("aside_pages") == pages_tree): return did
    st["made"] = st.get("made", 0) + 1                                       # every batch has a name of its own, even one rebuilt in the same second
    branch = "batch/%s-%d" % (time.strftime("%Y%m%dt%H%M%S", time.gmtime()), st["made"])
    workspace.git(repo, "push", "--quiet", "origin", "%s:refs/heads/%s" % (acc, branch))
    body = "The board's batch of %d reviewed pull request(s), merged onto main at %s. When CI passes on this commit, main moves to it.\n\n%s%s" % (
        len(members), main[:8], "\n".join("- #%s %s (%s)" % (t["pull_request"], t["title"], t["id"]) for t in want if t["id"] in members),
        "\n- The rules pages under Docs/Rules/, written from the board's rule records" if pages_tree else "")
    title = "Batch of %d: %s" % (len(members), want[0]["title"][:80]) if members else "The rules pages, from the board's rule records"
    url = workspace.git(repo, "pr", "create", "--head", branch, "--base", "main", "--title", title, "--body", body, tool="gh")
    number = int(re.search(r"/pull/(\d+)", url).group(1))
    st["batch"] = {"members": members, "heads": heads, "sha": acc, "base": main, "branch": branch, "pr": number, "tries": 1, "since": int(time.time()), "pages": pages_tree}
    with store.change("batch.start", members=members, pull_request=number, commit=acc[:12], pages=bool(pages_tree)): pass
    what = (", ".join(members) + (" and the rules pages" if pages_tree else "")) if members else "the rules pages alone"
    return did + ["batch %s started with %s (pull request %d); CI tests it once" % (branch, what, number)]


def _look(store: Store, repo: str, repo_name: str, st: dict, waiting: dict[str, dict]) -> list[str]:
    from board import landing
    b = st["batch"]; n = str(b["pr"])
    def drop(why):
        try: workspace.git(repo, "push", "--quiet", "origin", "--delete", b["branch"])
        except workspace.GitFailed: pass
        st.pop("batch"); return ["batch %s is dropped and will be built again: %s" % (b["branch"], why)]
    if _head(repo, workspace.MAIN) == b["sha"]:
        st.pop("batch"); return []                                         # it has landed; the pass closes its tasks
    if _head(repo, workspace.MAIN) != b["base"]: return drop("main moved under it")
    for tid, head in b["heads"].items():
        t = waiting.get(tid)
        if not t or _head(repo, "refs/remotes/origin/" + t["branch"]) != head: return drop("%s changed or closed" % tid)
    pr = json.loads(workspace.git(repo, "pr", "view", n, "--json", "state,statusCheckRollup", tool="gh"))
    checks = landing.ci(pr.get("statusCheckRollup"), required(store, repo_name))
    if checks == "pending": return []
    if checks == "green":
        try: workspace.git(repo, "push", "--quiet", "origin", "%s:refs/heads/main" % b["sha"])
        except workspace.GitFailed as e: return drop("GitHub would not move main to it (%s)" % str(e)[:120])
        workspace.git(repo, "fetch", "--quiet", "origin", "main")
        if _head(repo, workspace.MAIN) != b["sha"]: return drop("main is not at the tested commit after the push")
        with store.change("batch.landed", members=b["members"], pull_request=b["pr"], commit=b["sha"][:12]): pass
        st.pop("batch")
        return ["batch %s landed: main is at the commit CI tested, with %s" % (b["branch"], ", ".join(b["members"]) or "the rules pages")]
    failed = sorted({c.get("name") or c.get("context") or "a check" for c in pr.get("statusCheckRollup") or []
                     if (c.get("conclusion") or c.get("state") or "").upper() in ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ACTION_REQUIRED")})
    if b["tries"] == 1:                            # once more, so a test that depends on its order or its machine blames nobody
        b["tries"] = 2
        runs = sorted({m.group(1) for c in pr.get("statusCheckRollup") or [] for m in [re.search(r"/actions/runs/(\d+)", c.get("detailsUrl") or "")] if m})
        for r in runs:
            try: workspace.git(repo, "run", "rerun", r, "--failed", tool="gh")
            except workspace.GitFailed: pass
        return ["batch %s failed CI (%s); it is run once more" % (b["branch"], ", ".join(failed))]
    out = drop("it failed CI twice (%s)" % ", ".join(failed))
    if len(b["members"]) > 1:
        half = (len(b["members"]) + 1) // 2
        st["next"] = [b["members"][:half], b["members"][half:]] + (st.get("next") or [])
        return out + ["its pull requests are tried again in two halves, to find the one that fails"]
    if not b["members"]:                           # the pages alone failed: they wait until a rule changes
        st["aside_pages"] = b.get("pages")
        return out + ["the rules pages alone fail CI; no batch carries them again until a rule changes"]
    tid = b["members"][0]; t = waiting[tid]
    st.setdefault("aside", {})[tid] = b["heads"][tid]
    with store.change("batch.failed", tid, checks=failed) as (cur, d):
        tasks._insert(store, cur, dict(d, by="land"), title=("CI fails with this change: " + t["title"])[:290], owner=t["owner"], origin="review", parent=tid, repo=t["repo"],
                      needs=tasks.needs_of(t),
                      body="Pull request %s for %s fails CI when it is merged onto main by itself, twice running. The checks that failed: %s. The run is on the board's batch pull request %s.\n\nFind what the change breaks and fix it on the same branch.\n\nDone when those checks pass on the branch merged with main."
                      % (t["pull_request"], tid, ", ".join(failed), n))
    return out + ["%s fails CI by itself; a task to fix it is filed, and it is left out until its branch changes" % tid]
