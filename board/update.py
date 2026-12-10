"""The board brings its own checkout up to main. Its services run from George's checkout of the board repo (the
board_repo setting), so when main moves there, by a board batch landing or by George's own merge, the landing pass
brings that checkout, the store and the page up to it. The landing pass and the store push start fresh each time and
need no restart.

It keeps no record of what it meant to do. Each pass looks at what is (the checkout, origin/main, the store's schema,
the page's unit and the code its process loaded) and does only the steps still owed, each safe to repeat and each
independent of the others, as a Kubernetes controller or an Ansible run converges on what it is given:
 1. the checkout is behind origin/main and may move: fast-forward it, holding the board's code lock alone;
 2. the checkout is on main and clean: run its own bin/board migrate, which does nothing to a store already at its
    schema;
 3. the checkout is on main and clean, and the page runs older code than it or has failed: restart the page.
Each action taken is one event, written after it, naming what was seen before and after. A pass cut off anywhere
leaves the next to find what is still owed. A failed fetch stops none of the local steps.

It changes nothing in a checkout that is not on main, has uncommitted changes or untracked files or has commits of
its own, nor in one where git fails to say which. What a pass saw wrong, it writes as the update's status, which the
page shows as problems and the next pass reads only to say each problem once; no step is decided by it. Spec: docs/reference/specs/reviews.md, section 5."""
from __future__ import annotations

import json, os, subprocess, time

from board import locks, migrations, records, workspace
from board.store import Refused, Store

# What the page's process loads: a change to anything else (docs, tests, specs) leaves it running.
CODE = ("board/", "bin/", "roster.toml", "requirements.txt")
PAGE = "arpg-board-page.service"
PAGE_WAIT = 15                  # the seconds a restarted page has to say it runs the checkout's code
ACTOR = "update"                # who the store says ran the migrations the update ran, so a later pass can find them
LEGACY_ACTOR = "land"           # who it said before ACTOR: the landing service's own, passed through by an older updater


def _status_path() -> str: return os.path.join(locks.state_dir("update"), "status.json")
def _running_path() -> str: return os.path.join(locks.state_dir("page"), "running.json")


def _read(path: str) -> dict:
    try:
        with open(path) as f: return json.load(f)
    except (OSError, ValueError): return {}


def _write(path: str, what: dict) -> None:
    with open(path + ".tmp", "w") as f: json.dump(what, f, indent=1)
    os.replace(path + ".tmp", path)


def status() -> dict:
    """What the last pass saw: its problems, and the main commit it waits for a session to end to move to."""
    return _read(_status_path())


def announce(root: str) -> None:
    """The page, as it starts: which process it is and the commit whose code it loaded (None when its code has
    uncommitted changes, so no commit names it)."""
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True)
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *CODE], cwd=root, capture_output=True, text=True)
    code = head.stdout.strip() if head.returncode == 0 and dirty.returncode == 0 and not dirty.stdout.strip() else None
    _write(_running_path(), {"pid": os.getpid(), "code": code})


def _git(repo: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


class CheckFailed(Exception):
    """A git command that says what the checkout is did not succeed, so what it printed says nothing."""


def _check(repo: str, *args: str, ok: tuple = (0,)) -> str:
    r = _git(repo, *args)
    if r.returncode not in ok:
        raise CheckFailed("git %s failed (%s)" % (args[0], (r.stderr or r.stdout).strip()[-160:] or "exit %d" % r.returncode))
    return r.stdout


def _commit(repo: str, ref: str, missing: str | None = None) -> str:
    """The commit a ref names. Raises CheckFailed when git cannot say, or when the ref does not exist: then with
    `missing`, the reason, as git says it is missing only by exiting 1 with nothing printed."""
    r = _git(repo, "rev-parse", "--verify", "--quiet", ref + "^{commit}")
    sha = r.stdout.strip()
    if r.returncode == 0 and len(sha) >= 40: return sha
    if r.returncode == 1 and not sha and not r.stderr.strip() and missing: raise CheckFailed(missing)
    raise CheckFailed("git rev-parse %s failed (%s)" % (ref, (r.stderr or r.stdout).strip()[-160:] or "exit %d" % r.returncode))


def _head(repo: str) -> str: return _commit(repo, "HEAD")


def held_by(repo: str, head: str, target: str) -> str | None:
    """Why the checkout is not plainly on main, so that nothing may move, migrate or restart from it; None when it is.
    Raises CheckFailed when git cannot say: an unread checkout is not a clean one."""
    branch = _check(repo, "symbolic-ref", "--quiet", "--short", "HEAD", ok=(0, 1)).strip()    # 1: a detached HEAD
    if branch != "main": return "it is on %s, not main" % (branch or "no branch (a detached HEAD)")
    changed = _check(repo, "status", "--porcelain", "--untracked-files=all").splitlines()
    if changed: return "it has uncommitted changes or untracked files (%s)" % ", ".join(l[3:] for l in changed[:4])
    own = _check(repo, "rev-list", "--count", target + ".." + head).strip()
    if own != "0": return "it has %s commit(s) of its own that are not on main" % (own or "an unknown number of")
    return None


def _busy() -> list[str]:
    """The tasks a session or a review is on right now."""
    names = [n[:-5] for n in os.listdir(locks.state_dir("locks")) if n.startswith("task-") and n.endswith(".lock")]
    return sorted(n[5:] for n in names if locks.holder(n) is not None)


def _code_changed(repo: str, a: str | None, b: str) -> bool:
    """Whether the code the page loads differs between two commits; an unknown commit differs."""
    return not a or _git(repo, "diff", "--quiet", a, b, "--", *CODE).returncode != 0


def _systemctl(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([os.environ.get("BOARD_SYSTEMCTL", "systemctl"), "--user", *args], capture_output=True, text=True)


def step(store: Store) -> list[str]:
    """One pass: do what is still owed to bring the checkout, the store and the page up to main. Returns what it did
    and each problem it sees that the last pass did not."""
    try: repo = records.path_setting(store, "board_repo")
    except Refused: return []
    if not repo or not all(os.path.exists(os.path.join(repo, p)) for p in (".git", "bin/board")): return []    # not the board's checkout
    turn = locks.take(locks.UPDATE, what="update")    # one pass at a time looks and acts
    if not turn: return []                         # another pass is at it, and says what it does
    try: return _step(store, repo)
    finally: turn.release()


def _step(store: Store, repo: str) -> list[str]:
    was, problems, did, waits = status(), [], [], None
    try: workspace.git(repo, "fetch", "--quiet", "origin", "main")
    except workspace.GitFailed as e: problems.append("git fetch failed in the board's own checkout (%s)" % str(e)[:160])
    try:
        head = _head(repo)
        target = _commit(repo, "refs/remotes/origin/main", missing="there is no origin/main to compare it with")
        why, failed = held_by(repo, head, target), False
    except CheckFailed as e: why, failed = str(e), True
    if why:                                        # George's checkout, or one git cannot read: nothing moves, migrates or restarts from it
        if failed or head != target: problems.append("the board's own checkout is not brought up to main: " + why)
    else:
        _unwritten_move(store, repo, head)         # what a cut-off pass did is logged before anything moves on from it
        _unwritten_migration(store, head)
        _unwritten_restart(store, repo, head)
        code = None
        try:
            if head != target:                     # 1. behind main
                code = locks.take(locks.CODE, what="update")
                if not code: waits = target        # a session or a review runs on the code as it is
                else:
                    moved, head = _fast_forward(store, repo, head, target, problems); did += moved
            if head:
                migrated, ok = _migrate(store, repo, head, problems)                   # 2.
                did += migrated
                if ok: did += _page(store, repo, head, problems)  # 3. only on a store at the checkout's schema
        finally:
            if code: code.release()
    _write(_status_path(), {"problems": problems, "waits": waits})
    said = [p for p in problems if p not in (was.get("problems") or [])]
    if waits and was.get("waits") != waits:
        said.append("the board's own checkout waits for %s to end before it moves to main (%s)" % (", ".join(_busy()) or "a session", waits[:8]))
    return did + said


def _fast_forward(store: Store, repo: str, head: str, target: str, problems: list) -> tuple[list[str], str | None]:
    """Move the checkout to main. Returns what it did and the commit it is on now: None when git cannot say, and
    then nothing is migrated or restarted from it."""
    m = _git(repo, "merge", "--ff-only", "--no-overwrite-ignore", "--quiet", target)
    if m.returncode != 0:                          # said before HEAD is read, so a failed read does not hide it
        problems.append("the board's own checkout is not brought up to main: git merge --ff-only failed (%s)" % (m.stderr or m.stdout).strip()[-160:])
    try: now = _head(repo)
    except CheckFailed as e:
        problems.append("the board's own checkout is not brought up to main: " + str(e)); return [], None
    if now != head:
        with store.change("board.moved", **{"from": head[:12], "to": now[:12]}): pass
    return (["the board's own checkout moved from %s to %s" % (head[:8], now[:8])] if now != head else []), now


def _migrate(store: Store, repo: str, head: str, problems: list) -> tuple[list[str], bool]:
    """Run the checkout's own board migrate, a fresh process, so the migrations are its code's. Its exit says whether
    the store is now at the schema the checkout's code expects: its migrate refuses a store at a schema newer than it
    knows."""
    before = migrations.version(store)
    r = subprocess.run([os.path.join(repo, "bin", "board"), "migrate"], cwd=repo, capture_output=True, text=True,
                       env=dict(os.environ, BOARD_ACTOR=ACTOR))
    after = migrations.version(store)
    if r.returncode != 0:
        problems.append("board migrate from %s failed, so %s is left on the code it runs (%s)" % (head[:8], PAGE, (r.stderr or r.stdout).strip()[-200:]))
    if after == before: return [], r.returncode == 0
    with store.change("board.migrated", **{"code": head[:12], "from": before, "to": after}): pass
    return ["board migrate from %s brought the store from schema %d to %d" % (head[:8], before, after)], r.returncode == 0


def _unit() -> tuple[str, int, str]:
    """The page unit's state, main process and invocation (systemd's id for each time the unit is started), as
    systemd sees them now."""
    r = _systemctl("show", "-p", "ActiveState", "-p", "MainPID", "-p", "InvocationID", PAGE)
    if r.returncode != 0: raise OSError((r.stderr or r.stdout).strip()[-160:])
    props = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)
    return props.get("ActiveState", ""), int(props.get("MainPID") or 0), props.get("InvocationID", "")


def _runs() -> tuple[str, str | None, str]:
    """The page's state, the commit whose code its running process loaded (None when it says none), and its
    invocation."""
    state, pid, invocation = _unit()
    said = _read(_running_path())
    return state, (said.get("code") if state == "active" and pid and said.get("pid") == pid else None), invocation


def _page(store: Store, repo: str, head: str, problems: list) -> list[str]:
    """Restart the page when it runs older code than the checkout or has failed. One George stopped is left stopped,
    and one systemd is starting again is left to it. Any but a stopped one is a problem until it runs the checkout's
    code."""
    try: state, code, _ = _runs()
    except OSError as e: problems.append("systemctl could not say whether %s runs (%s)" % (PAGE, e)); return []
    if not (state == "failed" or (state == "active" and _code_changed(repo, code, head))):
        if state not in ("active", "inactive"): _not_on(head, state, problems)        # systemd is starting it again
        return []
    r = _systemctl("restart", PAGE)
    end = time.monotonic() + PAGE_WAIT
    while True:
        try: now, now_code, invocation = _runs()
        except OSError: now, now_code, invocation = "unknown", None, ""
        if (now == "active" and now_code) or now == "failed" or time.monotonic() >= end: break
        time.sleep(0.2)
    with store.change("board.restarted", **{"unit": PAGE, "before": {"state": state, "code": code[:12] if code else None},
                                            "after": {"state": now, "code": now_code[:12] if now_code else None,
                                                                                      "invocation": invocation}}): pass
    was = "it had failed" if state == "failed" else "it ran %s" % (code[:8] if code else "code no commit names")
    err = (" (%s)" % (r.stderr or r.stdout).strip()[-160:]) if r.returncode != 0 else ""
    if now == "active" and not _code_changed(repo, now_code, head): return ["restarted %s: %s; it runs %s now" % (PAGE, was, head[:8])]
    _not_on(head, now, problems, err)
    return ["restarted %s: %s" % (PAGE, was)]


def _not_on(head: str, state: str, problems: list, err: str = "") -> None:
    problems.append("%s does not run the board's checkout (%s): it is %s%s" % (PAGE, head[:8], state if state != "active" else "not yet on it", err))


def _last(store: Store, *kinds: str) -> dict | None:
    marks = ", ".join(["%s"] * len(kinds))
    return store.one("SELECT id, kind, details FROM events WHERE kind IN (%s) ORDER BY id DESC LIMIT 1" % marks, *kinds)


def _unwritten_move(store: Store, repo: str, head: str) -> None:
    """Write the board.moved of a fast-forward a pass made and was cut off before writing, marked as seen by a later
    pass: git's reflog names the fast-forward to the checkout's commit, and no board.moved does."""
    log = _git(repo, "reflog", "-n2", "--format=%H %gs", "HEAD").stdout.splitlines()
    if len(log) == 2 and log[0].startswith(head + " merge ") and log[0].endswith(": Fast-forward"):
        if not store.one("SELECT id FROM events WHERE kind = 'board.moved' AND details LIKE %s", '%%"to": "%s"%%' % head[:12]):
            with store.change("board.moved", **{"from": log[1].split()[0][:12], "to": head[:12], "seen": True}): pass


def _unwritten_migration(store: Store, head: str) -> None:
    """Write the board.migrated of a migration a pass ran and was cut off before writing, marked as seen: the store
    logged migrations (schema.migrate, written with each) by the update's own migrate after the last board.migrated.
    Its actor, not a board event before it, says the update ran them: a store that has never seen an update has no
    such event, and a migrate George ran by hand is not the update's. An updater from before ACTOR passed the landing
    service's actor through; its migrations are the update's when a board.moved after the last board.migrated came
    before them, as that updater's own recovery read them."""
    mark = _last(store, "board.migrated")
    since = mark["id"] if mark else 0
    moved = store.one("SELECT MIN(id) AS id FROM events WHERE kind = 'board.moved' AND id > %s", since)["id"]
    numbers = [json.loads(e["details"])["number"] for e in store.all(
        "SELECT details FROM events WHERE kind = 'schema.migrate' AND id > %s AND (actor = %s OR (actor = %s AND id > %s))"
        " ORDER BY id", since, ACTOR, LEGACY_ACTOR, moved if moved is not None else 2**62)]
    if numbers:
        with store.change("board.migrated", **{"code": head[:12], "from": numbers[0] - 1, "to": numbers[-1], "seen": True}): pass


def _unwritten_restart(store: Store, repo: str, head: str) -> None:
    """Write the board.restarted of a restart a pass made and was cut off before writing, marked as seen: the page runs
    the checkout's code in an invocation the last board.restarted does not name. Before any board.restarted names an
    invocation, the evidence is that the page's code changed in the moves since the last board.restarted."""
    try: state, code, invocation = _runs()
    except OSError: return
    if state != "active" or code != head: return
    restart = _last(store, "board.restarted")
    named = json.loads(restart["details"])["after"].get("invocation") if restart else None
    moves = store.all("SELECT details FROM events WHERE kind = 'board.moved' AND id > %s ORDER BY id", restart["id"] if restart else 0)
    was = json.loads(moves[0]["details"])["from"] if moves else None
    if named and (not invocation or invocation == named): return
    if not named and not (moves and _code_changed(repo, was, head)): return
    with store.change("board.restarted", **{"unit": PAGE, "before": {"state": None, "code": was},
                                            "after": {"state": state, "code": code[:12], "invocation": invocation}, "seen": True}): pass
