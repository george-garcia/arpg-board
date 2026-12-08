"""The board brings its own checkout up to main. Its services run from George's checkout of the board repo (the
board_repo setting), so when main moves there, by a board batch landing or by George's own merge, the next landing
pass fast-forwards that checkout, runs board migrate from the new code and restarts the page, whose process holds
the old code. The landing pass and the store push start fresh each time and need no restart.

It changes nothing in a checkout that is not on main, has uncommitted changes or untracked files or has commits of
its own, and says why once, on the page's problems. It holds the board's code lock alone (locks.CODE) for the whole
update, and every session and review shares it for as long as it runs: so a running session keeps the code it
started with, and none starts while the checkout moves. Its state, what it means to do and why it is held, is read
and written by one landing pass at a time (locks.UPDATE): a pass that finds another at it leaves it to that one. An update is finished, migrated, restarted and recorded,
before the checkout moves again. Spec: docs/reference/specs/reviews.md, section 5."""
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
    changed = _git(repo, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
    if changed: return "it has uncommitted changes or untracked files (%s)" % ", ".join(l[3:] for l in changed[:4])
    own = _git(repo, "rev-list", "--count", target + ".." + head).stdout.strip()
    if own and own != "0": return "it has %s commit(s) of its own that are not on main" % own
    return None


def _busy() -> list[str]:
    """The tasks a session or a review is on right now."""
    names = [n[:-5] for n in os.listdir(locks.state_dir("locks")) if n.startswith("task-") and n.endswith(".lock")]
    return sorted(n[5:] for n in names if locks.holder(n) is not None)


def _hold(st: dict, why: str) -> list[str]:
    """Note why the checkout is held, and say it once: again only when the reason changes."""
    if (st.get("held") or {}).get("why") == why: _save(st); return []
    st["held"] = {"why": why}; _save(st)
    return ["the board's own checkout is not brought up to main: %s" % why]


def _code_changed(repo: str, a: str, b: str) -> bool:
    return _git(repo, "diff", "--quiet", a, b, "--", *CODE).returncode != 0


def _systemctl(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([os.environ.get("BOARD_SYSTEMCTL", "systemctl"), "--user", *args], capture_output=True, text=True)


def step(store: Store) -> list[str]:
    """Bring the board's checkout up to origin/main when it may move, then migrate and restart. Returns what it did."""
    try: repo = records.path_setting(store, "board_repo")
    except Refused: return []
    if not repo or not os.path.exists(os.path.join(repo, ".git")): return []
    turn = locks.take(locks.UPDATE, what="update")    # one pass at a time reads and writes the update's state
    if not turn: return []                         # another pass is at it, and says what it does
    try: return _step(store, repo)
    finally: turn.release()


def _step(store: Store, repo: str) -> list[str]:
    st = state()
    try: workspace.git(repo, "fetch", "--quiet", "origin", "main")
    except workspace.GitFailed as e: return _hold(st, "git fetch failed (%s)" % str(e)[:160])
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    target = _git(repo, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/main").stdout.strip()
    if not st.get("pending") and (not target or head == target):
        if st.pop("held", None) is not None or st.pop("waits", None) is not None: _save(st)
        return []
    if not st.get("pending"):                      # George's to mend comes before waiting on a session
        why = held_by(repo, head, target)
        if why: return _hold(st, why)
    lock = locks.take(locks.CODE, what="update")
    if not lock:                                   # a session or a review runs on the code as it is
        if st.get("waits") == target: return []
        st["waits"] = target; _save(st)
        busy = _busy()
        return ["the board's own checkout waits for %s to end before it moves to main (%s)" % (", ".join(busy) or "a session", target[:8])]
    try: return _update(store, repo, st, target)
    finally: lock.release()


def _update(store: Store, repo: str, st: dict, target: str) -> list[str]:
    """With the code lock held alone: finish the update in hand, then move to target and finish that."""
    did = []
    while True:
        head = _git(repo, "rev-parse", "HEAD").stdout.strip()
        p = st.get("pending")
        if p and not p["merged"]:                  # the last pass meant to move the checkout and was cut off: did it?
            if head == p["from"]: st.pop("pending"); p = None
            else: p.update(to=head, restart=_code_changed(repo, p["from"], head), merged=True); _save(st)
        if not p:
            if not target or head == target:
                if st.pop("held", None) is not None or st.pop("waits", None) is not None: _save(st)
                return did
            why = held_by(repo, head, target)
            if why: return did + _hold(st, why)
            p = st["pending"] = {"from": head, "to": target, "merged": False, "migrate": True, "restart": _code_changed(repo, head, target),
                                 "ran": [], "restarted": [], "stopped": []}
            _save(st)                              # what it means to do is written before it does it
            m = _git(repo, "merge", "--ff-only", "--no-overwrite-ignore", "--quiet", target)
            if m.returncode != 0:
                st.pop("pending"); return did + _hold(st, "git merge --ff-only failed (%s)" % (m.stderr or m.stdout).strip()[-160:])
            p["merged"] = True; st.pop("waits", None); st.pop("held", None); _save(st)
            did.append("the board's own checkout moved from %s to %s" % (head[:8], target[:8]))
        why = _finish(store, repo, p, lambda: _save(st))
        _save(st)
        if why: return did + _hold(st, why)
        with store.change("board.updated", **{"from": p["from"][:12], "to": p["to"][:12], "migrations": p["ran"],
                                              "restarted": p["restarted"], "left_stopped": p["stopped"]}): pass
        st.pop("pending"); st.pop("held", None); _save(st)
        ran = ("; board migrate ran schema %s" % ", ".join(map(str, p["ran"]))) if p["ran"] else "; the store needed no migration"
        did.append("the board runs %s now%s%s%s" % (p["to"][:8], ran, "; restarted " + ", ".join(p["restarted"]) if p["restarted"] else "",
                                                   "; %s was not running and is left stopped" % ", ".join(p["stopped"]) if p["stopped"] else ""))


def _finish(store: Store, repo: str, p: dict, save) -> str | None:
    """Migrate the store from the checkout's new code and restart what runs the old. Why it could not, or None.
    Whether a unit ran is asked once, before its first restart, and saved: a restart that failed may leave it failed,
    and the next pass restarts it still, with restart, which starts it again, not try-restart, which would not."""
    if p["migrate"]:
        before = migrations.version(store)
        r = subprocess.run([os.path.join(repo, "bin", "board"), "migrate"], cwd=repo, capture_output=True, text=True)
        if r.returncode != 0: return "board migrate failed (%s)" % (r.stderr or r.stdout).strip()[-200:]
        p["ran"] = list(range(before + 1, migrations.version(store) + 1)); p["migrate"] = False
    if p["restart"]:
        running = p.setdefault("running", [])
        for unit in [u for u in SERVICES if u not in p["restarted"] + p["stopped"]]:
            retry = unit in running                    # it ran before the first try: whatever it is now, it is restarted
            if not retry:
                r = _systemctl("is-active", unit); now = r.stdout.strip()
                if now in ("inactive", "failed"): p["stopped"].append(unit); continue      # not running: nothing holds the old code
                if now not in ("active", "activating", "reloading"):
                    return "systemctl could not say whether %s runs (%s)" % (unit, (r.stderr or r.stdout).strip()[-160:])
                running.append(unit); save()           # the intent is written before the restart is tried
            r = _systemctl("restart" if retry else "try-restart", unit)
            if r.returncode != 0: return "systemctl could not restart %s (%s)" % (unit, (r.stderr or r.stdout).strip()[-160:])
            p["restarted"].append(unit)
        p["restart"] = False
    return None
