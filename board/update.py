"""The board brings its own checkout up to main. Its services run from George's checkout of the board repo (the
board_repo setting), so when main moves there, by a board batch landing or by George's own merge, the next landing
pass fast-forwards that checkout, runs board migrate from the new code and restarts the page, whose process holds
the old code. The landing pass and the store push start fresh each time and need no restart.

It changes nothing in a checkout that is not on main, has uncommitted changes or has commits of its own, and says
why once, on the page's problems. It waits while a session runs, so a running session keeps the code it started
with. Spec: docs/reference/specs/reviews.md, section 5."""
from __future__ import annotations

import json, os, subprocess

from board import locks, migrations, records, workspace
from board.store import Refused, Store

# What the page's process loads: a change to anything else (docs, tests, specs) leaves it running.
CODE = ("board/", "bin/", "roster.toml", "requirements.txt")
SERVICES = ("arpg-board-page.service",)


def _path() -> str: return os.path.join(locks.state_dir("update"), "board.json")


def state() -> dict:
    """What the last pass left: why the checkout is held, and an update whose migration or restart is unfinished."""
    try:
        with open(_path()) as f: return json.load(f)
    except (OSError, ValueError): return {}


def _save(st: dict) -> None:
    with open(_path() + ".tmp", "w") as f: json.dump(st, f, indent=1)
    os.replace(_path() + ".tmp", _path())


def _git(repo: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def held_by(repo: str, head: str, target: str) -> str | None:
    """Why the checkout may not be fast-forwarded to target, or None when it may."""
    branch = _git(repo, "symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    if branch != "main": return "it is on %s, not main" % (branch or "no branch (a detached HEAD)")
    changed = _git(repo, "status", "--porcelain", "--untracked-files=no").stdout.splitlines()
    if changed: return "it has uncommitted changes (%s)" % ", ".join(l[3:] for l in changed[:4])
    own = _git(repo, "rev-list", "--count", target + ".." + head).stdout.strip()
    if own and own != "0": return "it has %s commit(s) of its own that are not on main" % own
    return None


def _live(store: Store) -> list[str]:
    return [t["id"] for t in store.all("SELECT id FROM tasks WHERE status IN ('running', 'review') ORDER BY id") if locks.live(t["id"])]


def _hold(st: dict, why: str) -> list[str]:
    """Note why the checkout is held, and say it once: again only when the reason changes."""
    if (st.get("held") or {}).get("why") == why: return []
    st["held"] = {"why": why}; _save(st)
    return ["the board's own checkout is not brought up to main: %s" % why]


def step(store: Store) -> list[str]:
    """Bring the board's checkout up to origin/main when it may move, then migrate and restart. Returns what it did."""
    try: repo = records.path_setting(store, "board_repo")
    except Refused: return []
    if not repo or not os.path.exists(os.path.join(repo, ".git")): return []
    st = state(); did = []
    try: workspace.git(repo, "fetch", "--quiet", "origin", "main")
    except workspace.GitFailed as e: return _hold(st, "git fetch failed (%s)" % str(e)[:160])
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    target = _git(repo, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main").stdout.strip()
    if target and head != target:
        why = held_by(repo, head, target)
        if why: return _hold(st, why)
        busy = _live(store)
        if busy:
            if st.get("waits") != target:
                st["waits"] = target; _save(st)
                return ["the board's own checkout waits for %s to end before it moves to main (%s)" % (", ".join(busy), target[:8])]
            return []
        m = _git(repo, "merge", "--ff-only", "--quiet", target)
        if m.returncode != 0: return _hold(st, "git merge --ff-only failed (%s)" % (m.stderr or m.stdout).strip()[-160:])
        code = _git(repo, "diff", "--quiet", head, target, "--", *CODE).returncode != 0
        st["pending"] = {"from": head, "to": target, "migrate": True, "restart": code, "restarted": [], "ran": []}
        st.pop("waits", None); st.pop("held", None); _save(st)
        did.append("the board's own checkout moved from %s to %s" % (head[:8], target[:8]))
    p = st.get("pending")
    if not p:
        if st.pop("held", None) is not None or st.pop("waits", None) is not None: _save(st)
        return did
    if p["migrate"]:
        before = migrations.version(store)
        r = subprocess.run([os.path.join(repo, "bin", "board"), "migrate"], cwd=repo, capture_output=True, text=True)
        if r.returncode != 0: _save(st); return did + _hold(st, "board migrate failed (%s)" % (r.stderr or r.stdout).strip()[-200:])
        p["ran"] = list(range(before + 1, migrations.version(store) + 1)); p["migrate"] = False; _save(st)
    if p["restart"]:
        for unit in [u for u in SERVICES if u not in p["restarted"]]:
            r = subprocess.run([os.environ.get("BOARD_SYSTEMCTL", "systemctl"), "--user", "try-restart", unit], capture_output=True, text=True)
            if r.returncode != 0: _save(st); return did + _hold(st, "systemctl could not restart %s (%s)" % (unit, (r.stderr or r.stdout).strip()[-160:]))
            p["restarted"].append(unit)
        p["restart"] = False
    with store.change("board.updated", **{"from": p["from"][:12], "to": p["to"][:12], "migrations": p["ran"], "restarted": p["restarted"]}): pass
    st.pop("pending"); st.pop("held", None); _save(st)
    ran = ("; board migrate ran schema %s" % ", ".join(map(str, p["ran"]))) if p["ran"] else "; the store needed no migration"
    return did + ["the board runs %s now%s%s" % (p["to"][:8], ran, "; restarted " + ", ".join(p["restarted"]) if p["restarted"] else "")]
