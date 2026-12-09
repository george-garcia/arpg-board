"""The batch queue: how reviewed pull requests reach main (George, 8 Dec 2026; the old board's queue of 30 Nov 2026,
rebuilt). main only ever moves to a commit CI tested.

The board merges the reviewed pull requests onto main's latest commit, one merge commit each, with nothing checked
out; pushes the result as a branch of its own with a pull request, so CI tests it once; and when CI passes moves
main to exactly that commit. GitHub then shows every member pull request as merged. A member that will not merge is
left out. A batch that fails is run once more (its failed workflow runs rerun once they have finished, and only the finished rerun counts); failing again, main is run through CI alone first, and only when main
passes (every check that failed the batch has succeeded on it; one skipped there gives the batch up) is the batch split in half until one pull request fails
alone. When main fails alone too, twice, the queue stops and says so, and blames no pull request until main changes.
A run of main alone that is closed or cannot be rerun is pushed again, a few times, before the batch is given up.
One batch is in flight in a repo at a time. Spec: docs/reference/specs/reviews.md, section 3.
"""
from __future__ import annotations

import json, os, re, subprocess, time

from board import locks, records, reviews, tasks, workspace
from board.store import Refused, Store

GENERATED = "generate"                             # the folder, among the workspaces, of the game checkout the generators run in
FAILED = ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ACTION_REQUIRED")
RERUN_REFUSALS = 3                                 # passes GitHub may refuse to rerun a failed batch's CI before it is built again
PROBES = 3                                         # times main alone is pushed for one failed batch before its diagnosis is given up
GENERATE_MINUTES = 90                              # the first run in a fresh checkout imports the whole Unity project
WHO = {"GIT_AUTHOR_NAME": "arpg-board", "GIT_AUTHOR_EMAIL": "board@arpg-board", "GIT_COMMITTER_NAME": "arpg-board", "GIT_COMMITTER_EMAIL": "board@arpg-board"}


def _path(repo: str) -> str:
    return os.path.join(locks.state_dir("batch"), re.sub(r"[^A-Za-z0-9]+", "-", repo).strip("-") + ".json")


def state(repo: str) -> dict:
    """What the queue remembers for a repo: the batch in flight, halves waiting to be tried, pull requests set aside,
    and the commit of main CI last found failing by itself (main_red). That main passed by itself is kept only in the
    run it was found for: each batch that fails twice has main run alone again before it is blamed."""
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
        main = _head(repo, workspace.MAIN)
        if st.get("main_red") == main: _save(repo, st); return did         # main fails CI by itself: nothing is built on it
        st.pop("main_red", None)
        can = ready(store, board, repo_name, waiting, prs, own)
        branch = {t["id"]: t["branch"] for t in waiting}
        st["aside"] = {k: v for k, v in (st.get("aside") or {}).items() if k in branch and _head(repo, "refs/remotes/origin/" + branch[k]) == v}
        can = [t for t in can if t["id"] not in st["aside"]]                # set aside until its branch changes
        halves = st.get("next") or []
        if halves:
            want = [t for t in can if t["id"] in halves[0]]; st["next"] = halves[1:]
        else:
            want = can[:int(records.setting(store, "batch_size"))]
        if want or repo_name == "game": did += _build(store, repo, repo_name, st, want, half=bool(halves))
        _save(repo, st)
    except workspace.GitFailed as e:
        did.append("the batch queue could not go on: %s" % str(e)[:200])
    return did


def generate(store: Store, repo: str, base: str) -> tuple[str, str | None]:
    """Run the game_generate command on a commit, in the game checkout the board keeps for it (its Library and the like
    stay between batches), holding batch Unity. Returns ("tree", the tree it leaves), ("none", None) when no command is
    set, ("wait", why) when batch Unity is taken, or ("failed", why)."""
    cmd = records.setting(store, "game_generate")
    if cmd == "none": return "none", None
    lock = locks.take(locks.BATCH_UNITY, batch=base[:12])
    if not lock:
        who = locks.holder(locks.BATCH_UNITY) or {}
        return "wait", "batch Unity is held by %s" % (who.get("task") or "another process")
    try:
        folder = os.path.join(records.path_setting(store, "workspaces"), GENERATED)
        if os.path.exists(os.path.join(folder, ".git")):
            workspace.git(folder, "checkout", "--quiet", "--detach", "--force", base)
            workspace.git(folder, "clean", "-q", "-f", "-d")       # what the last batch's command left; ignored files (Unity's Library) stay
        else:
            workspace.git(repo, "worktree", "prune")
            workspace.git(repo, "worktree", "add", "--quiet", "--detach", folder, base)
        try:
            p = subprocess.run(["bash", "-c", cmd], cwd=folder, capture_output=True, text=True, timeout=GENERATE_MINUTES * 60,
                               env=dict(os.environ, BOARD_BATCH_BASE=base))
        except subprocess.TimeoutExpired:
            return "failed", "%s ran past %d minutes" % (cmd, GENERATE_MINUTES)
        if p.returncode != 0: return "failed", "%s ended with %d: %s" % (cmd, p.returncode, (p.stdout + p.stderr).strip()[-400:])
        workspace.git(folder, "add", "-A")
        return "tree", workspace.git(folder, "write-tree")
    finally:
        lock.release()


def _aside(store: Store, st: dict, t: dict, head: str, title: str, body: str, **details) -> None:
    """Set one pull request aside until its branch changes, and file its owner a task to fix it."""
    st.setdefault("aside", {})[t["id"]] = head
    with store.change("batch.failed", t["id"], **details) as (cur, d):
        tasks._insert(store, cur, dict(d, by="land"), title=(title + t["title"])[:290], owner=t["owner"], origin="review", parent=t["id"], repo=t["repo"],
                      needs=tasks.needs_of(t), body=body)


def _build(store: Store, repo: str, repo_name: str, st: dict, want: list[dict], half: bool = False) -> list[str]:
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
    pages_tree, generated = None, False
    if repo_name == "game":                        # one generated commit: what the game's generators write, and the rules pages
        from board import export
        base = workspace.git(repo, "rev-parse", acc + "^{tree}"); tree = base
        if members:                                # the generators only run on a batch that changes the game
            how, got = generate(store, repo, acc)
            if how == "wait":
                if half: st["next"] = [[t["id"] for t in want]] + (st.get("next") or [])
                return did + ["the batch waits for batch Unity, which its generators need: %s" % got]
            if how == "failed":
                with store.change("batch.generate_failed", members=members, why=got[:300]): pass
                if len(members) > 1:
                    cut = (len(members) + 1) // 2
                    st["next"] = [members[:cut], members[cut:]] + (st.get("next") or [])
                    return did + ["the generators fail on a batch of %s (%s); its pull requests are tried again in two halves, to find the one that fails" % (", ".join(members), got[:200])]
                t = next(x for x in want if x["id"] == members[0])
                _aside(store, st, t, heads[t["id"]], "The batch's generators fail with this change: ",
                       "When pull request %s for %s is merged onto main by itself, the command the board's batch runs before CI (%s) fails:\n\n%s\n\n"
                       "Find what the change breaks and fix it on the same branch.\n\nDone when that command passes on the branch merged with main."
                       % (t["pull_request"], t["id"], records.setting(store, "game_generate"), got), why=got[:300])
                return did + ["%s makes the generators fail by itself; a task to fix it is filed, and it is left out until its branch changes" % t["id"]]
            if how == "tree": tree = got; generated = tree != base
        final = export.tree_with(repo, tree, export.pages(store, members))
        if final != tree: pages_tree = final
        if final != base:
            made = "Generated by the board: " + " and ".join(x for x in (generated and "what %s writes" % records.setting(store, "game_generate"),
                                                                          pages_tree and "the rules pages, from its rule records") if x)
            c = subprocess.run(["git", "commit-tree", final, "-p", acc, "-m", made], cwd=repo, capture_output=True, text=True, env=env)
            if c.returncode != 0: raise workspace.GitFailed("git commit-tree: %s" % c.stderr.strip()[-200:])
            acc = c.stdout.strip()
    if not members and (not pages_tree or st.get("aside_pages") == pages_tree): return did
    st["made"] = st.get("made", 0) + 1                                       # every batch has a name of its own, even one rebuilt in the same second
    branch = "batch/%s-%d" % (time.strftime("%Y%m%dt%H%M%S", time.gmtime()), st["made"])
    workspace.git(repo, "push", "--quiet", "origin", "%s:refs/heads/%s" % (acc, branch))
    body = "The board's batch of %d reviewed pull request(s), merged onto main at %s. When CI passes on this commit, main moves to it.\n\n%s%s%s" % (
        len(members), main[:8], "\n".join("- #%s %s (%s)" % (t["pull_request"], t["title"], t["id"]) for t in want if t["id"] in members),
        "\n- What %s writes, run on the merged result" % records.setting(store, "game_generate") if generated else "",
        "\n- The rules pages under Docs/Rules/, written from the board's rule records" if pages_tree else "")
    title = "Batch of %d: %s" % (len(members), want[0]["title"][:80]) if members else "The rules pages, from the board's rule records"
    url = workspace.git(repo, "pr", "create", "--head", branch, "--base", "main", "--title", title, "--body", body, tool="gh")
    number = int(re.search(r"/pull/(\d+)", url).group(1))
    st["batch"] = {"members": members, "heads": heads, "sha": acc, "base": main, "branch": branch, "pr": number, "tries": 1, "since": int(time.time()), "pages": pages_tree}
    with store.change("batch.start", members=members, pull_request=number, commit=acc[:12], pages=bool(pages_tree), generated=generated): pass
    if not members: what = "the rules pages alone"
    else:
        parts = [", ".join(members)] + [x for x in (pages_tree and "the rules pages", generated and "what the generators wrote") if x]
        what = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return did + ["batch %s started with %s (pull request %d); CI tests it once" % (branch, what, number)]


def _look(store: Store, repo: str, repo_name: str, st: dict, waiting: dict[str, dict]) -> list[str]:
    from board import landing
    b = st["batch"]; n = str(b["pr"])
    def drop(why):
        _delete(repo, b["branch"]); st.pop("batch")
        a = b.get("alone")
        if a and _head(repo, workspace.MAIN) == b["base"]:       # the diagnosis goes on: main is pushed alone again, a fresh run of CI
            if (a.get("probes") or 1) < PROBES:
                return (["main alone, on %s, is dropped and run again: %s" % (b["branch"], why)]
                        + _alone(store, repo, st, dict(a, base=b["base"], probes=(a.get("probes") or 1) + 1)))
            return ["main alone, on %s, is dropped (%s), %d times for batch pull request %s; that batch is given up and its pull requests go back to the queue"
                    % (b["branch"], why, PROBES, a["pr"])]
        return ["batch %s is dropped and will be built again: %s" % (b["branch"], why)]
    if _head(repo, workspace.MAIN) == b["sha"]:
        st.pop("batch"); return []                                         # it has landed; the pass closes its tasks
    if _head(repo, workspace.MAIN) != b["base"]: return drop("main moved under it")
    for tid, head in b["heads"].items():
        t = waiting.get(tid)
        if not t or _head(repo, "refs/remotes/origin/" + t["branch"]) != head: return drop("%s changed or closed" % tid)
    for r, attempt in (b.get("reruns") or {}).items():   # run once more: only the rerun's own finished result counts
        run = json.loads(workspace.git(repo, "run", "view", r, "--json", "attempt,status", tool="gh"))
        if int(run.get("attempt") or 0) <= attempt or (run.get("status") or "").lower() != "completed": return []
    pr = json.loads(workspace.git(repo, "pr", "view", n, "--json", "state,statusCheckRollup", tool="gh"))
    if (pr.get("state") or "OPEN") != "OPEN": return drop("its pull request is %s" % (pr.get("state") or "").lower())    # closed by hand: CI will not finish on it
    rollup = pr.get("statusCheckRollup") or []
    need = required(store, repo_name)
    if b.get("alone"): need = need + [c for c in b["alone"]["failed"] if c != "a check"]     # main is clear only once the checks that failed the batch have run on it
    checks = landing.ci(rollup, need)
    if checks == "pending": return []
    if checks == "green" and b.get("alone") and len(rollup) < max(1, b["alone"].get("checks") or 0): return []   # CI not all scheduled yet: no evidence main passes
    if checks == "green" and b.get("alone"):
        a = b["alone"]
        unrun = sorted({c.get("name") or c.get("context") for c in rollup if (c.get("name") or c.get("context")) in a["failed"]
                        and (c.get("conclusion") or c.get("state") or "").upper() != "SUCCESS"})
        _delete(repo, b["branch"]); st.pop("batch")
        if unrun:                                  # skipped or neutral on main: no evidence main passes, and running it again would skip it again
            return ["main alone, on %s, did not run %s, which failed batch pull request %s; nobody is blamed, that batch is given up and its pull requests go back to the queue"
                    % (b["branch"], ", ".join(unrun), a["pr"])]
        # main passes by itself: now the failed batch is to blame
        return (["main passes CI by itself (pull request %s); batch pull request %s is to blame" % (n, a["pr"])]
                + _blame(store, repo, st, a, a["failed"], waiting))
    if checks == "green":
        try: workspace.git(repo, "push", "--quiet", "origin", "%s:refs/heads/main" % b["sha"])
        except workspace.GitFailed as e: return drop("GitHub would not move main to it (%s)" % str(e)[:120])
        workspace.git(repo, "fetch", "--quiet", "origin", "main")
        if _head(repo, workspace.MAIN) != b["sha"]: return drop("main is not at the tested commit after the push")
        with store.change("batch.landed", members=b["members"], pull_request=b["pr"], commit=b["sha"][:12]): pass
        st.pop("batch")
        return ["batch %s landed: main is at the commit CI tested, with %s" % (b["branch"], ", ".join(b["members"]) or "the rules pages")]
    bad = [c for c in rollup if (c.get("conclusion") or c.get("state") or "").upper() in FAILED]
    failed = sorted({c.get("name") or c.get("context") or "a check" for c in bad})
    what = "main alone, on " + b["branch"] if b.get("alone") else "batch " + b["branch"]
    reruns = b.setdefault("reruns", {})
    if set(b.get("first") or []) & {c.get("detailsUrl") for c in bad}: return []     # GitHub still shows the first attempt: a rerun's jobs are new
    fresh = sorted({m.group(1) for c in bad for m in [re.search(r"/actions/runs/(\d+)", c.get("detailsUrl") or "")] if m} - set(reruns))
    if fresh or not reruns:                        # once more, so a test that depends on its order or its machine blames nobody
        try:
            runs = {r: json.loads(workspace.git(repo, "run", "view", r, "--json", "attempt,status", tool="gh")) for r in fresh}
            if any((run.get("status") or "").lower() != "completed" for run in runs.values()): return []   # GitHub reruns only a finished run
            for r in fresh:
                workspace.git(repo, "run", "rerun", r, "--failed", tool="gh")
                reruns[r] = int(runs[r].get("attempt") or 1)
                b.setdefault("first", []).extend(c["detailsUrl"] for c in bad if "/actions/runs/%s/" % r in (c.get("detailsUrl") or "") + "/")
            if not fresh and not reruns: raise workspace.GitFailed("no check that failed has an Actions run to rerun")
        except workspace.GitFailed as e:
            b["refused"] = b.get("refused", 0) + 1
            if b["refused"] >= RERUN_REFUSALS: return drop("GitHub would not run its CI once more, %d passes running (%s)" % (b["refused"], str(e)[:120]))
            return ["%s failed CI (%s); GitHub would not run it once more (%s), so it is asked again on the next pass" % (what, ", ".join(failed), str(e)[:120])]
        b["tries"] = 2
        return ["%s failed CI (%s); it is run once more" % (what, ", ".join(failed))]
    if b.get("alone"):                             # main fails by itself, twice: the queue stops and blames nobody
        _delete(repo, b["branch"]); st.pop("batch"); st["main_red"] = b["base"]
        with store.change("batch.main_failed", commit=b["base"][:12], pull_request=b["pr"], checks=failed, members=b["alone"]["members"]): pass
        return ["main fails CI by itself (%s), twice running, on pull request %s; the batch queue stops and blames no pull request until main changes" % (", ".join(failed), n)]
    out = drop("it failed CI twice (%s)" % ", ".join(failed))
    return out + _alone(store, repo, st, dict(b, failed=failed, checks=len(rollup)))     # before blaming a pull request, CI runs on main alone, for this batch


def _delete(repo: str, branch: str) -> None:
    try: workspace.git(repo, "push", "--quiet", "origin", "--delete", branch)
    except workspace.GitFailed: pass


def _alone(store: Store, repo: str, st: dict, failed_batch: dict) -> list[str]:
    """Push main's own tree, as one empty commit on main, with a pull request of its own, so CI runs on main alone.
    What the failed batch held waits in the run until CI says whether main itself passes."""
    main = failed_batch["base"]
    c = subprocess.run(["git", "commit-tree", main + "^{tree}", "-p", main, "-m", "main alone, run through CI by the board's batch queue"],
                       cwd=repo, capture_output=True, text=True, env=dict(os.environ, **WHO))
    if c.returncode != 0: raise workspace.GitFailed("git commit-tree: %s" % c.stderr.strip()[-200:])
    sha = c.stdout.strip()
    st["made"] = st.get("made", 0) + 1
    branch = "batch/%s-%d-main" % (time.strftime("%Y%m%dt%H%M%S", time.gmtime()), st["made"])
    workspace.git(repo, "push", "--quiet", "origin", "%s:refs/heads/%s" % (sha, branch))
    body = ("The board's batch pull request %s failed CI twice. Before it blames any pull request, CI runs on main as it stands (%s), with nothing merged onto it. "
            "This pull request is never merged." % (failed_batch["pr"], main[:8]))
    url = workspace.git(repo, "pr", "create", "--head", branch, "--base", "main", "--title", "main alone, at %s" % main[:8], "--body", body, tool="gh")
    number = int(re.search(r"/pull/(\d+)", url).group(1))
    st["batch"] = {"members": [], "heads": {}, "sha": sha, "base": main, "branch": branch, "pr": number, "tries": 1, "since": int(time.time()), "pages": None,
                   "alone": {k: failed_batch.get(k) for k in ("members", "heads", "pages", "pr", "failed", "checks", "probes")}}
    with store.change("batch.main_alone", members=failed_batch["members"], pull_request=number, commit=main[:12]): pass
    return ["before it blames a pull request, CI runs on main alone (pull request %d)" % number]


def _blame(store: Store, repo: str, st: dict, b: dict, failed: list[str], waiting: dict[str, dict]) -> list[str]:
    """main passes by itself: the batch that failed twice is halved, or its one pull request set aside with a fix task."""
    n = str(b["pr"])
    if len(b["members"]) > 1:
        half = (len(b["members"]) + 1) // 2
        st["next"] = [b["members"][:half], b["members"][half:]] + (st.get("next") or [])
        return ["its pull requests are tried again in two halves, to find the one that fails"]
    if not b["members"]:                           # the pages alone failed: they wait until a rule changes
        st["aside_pages"] = b.get("pages")
        return ["the rules pages alone fail CI; no batch carries them again until a rule changes"]
    tid = b["members"][0]; t = waiting.get(tid)
    if not t or b["heads"][tid] != _head(repo, "refs/remotes/origin/" + t["branch"]): return []      # closed or changed meanwhile: nothing to blame
    _aside(store, st, t, b["heads"][tid], "CI fails with this change: ",
           "Pull request %s for %s fails CI when it is merged onto main by itself, twice running. The checks that failed: %s. The run is on the board's batch pull request %s.\n\nFind what the change breaks and fix it on the same branch.\n\nDone when those checks pass on the branch merged with main."
           % (t["pull_request"], tid, ", ".join(failed), n), checks=failed)
    return ["%s fails CI by itself; a task to fix it is filed, and it is left out until its branch changes" % tid]
