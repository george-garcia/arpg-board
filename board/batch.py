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

from board import balance, ledgers, locks, records, reviews, rules as rulebook, tasks, workspace
from board.store import Refused, Store

GENERATED = "generate"                             # the folder, among the workspaces, of the game checkout the generators run in
GENERATE_MINUTES = 90                              # the first run in a fresh checkout imports the whole Unity project
FAILED = ("FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ACTION_REQUIRED")     # a check's ends that fail it
LOG_LINES = 40                                     # lines kept from the end of each failing job's log, for its fix task
LOG_CHARS = 6000                                   # and at most this much of the logs in all
# what the generated commit may write besides the generators' output: how its message, its batch's body and a batch of
# it alone name each
WROTE = {"the rules pages": ("the rules pages, from its rule records", "The rules pages under Docs/Rules/, written from the board's rule records",
                             "The rules pages, from the board's rule records"),
         "the ledgers": ("the ledgers, from their entries", "The PoE2 ledgers under %s, written from the board's ledger entries" % ledgers.FOLDER,
                         "The ledgers, from the board's ledger entries"),
         "the balance log": ("the balance log, from its entries", "The balance log under Docs/BalanceLog/, written from the board's balance log entries",
                             "The balance log, from the board's entries")}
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
    """The tasks whose pull request may go into a batch now, highest priority first: reviewed, nothing holding it
    (reviews.holding: a P2 a later review left open does not), no fix unfinished, not being worked or reviewed, and touching nothing only George merges."""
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
        lost = strays(store, repo, workspace.MAIN) if repo_name == "game" else []
        if lost:                                   # writing the folder would delete them: nothing is built until they are records
            did.append("no batch is built for the game while its main's %s holds entries the board has no record of (%s): a batch would delete them. "
                       "George brings them in with board balance import --folder %s" % (balance.FOLDER, ", ".join(os.path.basename(p) for p in lost[:4]),
                                                                                     os.path.join(records.path_setting(store, "workspaces"), workspace.GAME_MAIN, balance.FOLDER)))
            _save(repo, st); return did
        if repo_name == "game":
            balance.wrote(store, repo, workspace.MAIN, current_only=True)      # main reads as the entries do: the board wrote it
            hand = balance.diverged(store, repo, workspace.MAIN)
            if hand:                               # a correction merged by hand: a batch would write over it
                folder = os.path.join(records.path_setting(store, "workspaces"), workspace.GAME_MAIN, balance.FOLDER)
                did.append("no batch is built for the game while its main's %s holds files changed or deleted by hand since the board wrote them (%s): "
                           "a batch would write over them. George brings main's text into its entry with board balance import --folder %s, "
                           "or, where the entry was rewritten on the board too or main deleted the file, says which stands with --take <code> or --overwrite <code>"
                           % (balance.FOLDER, ", ".join(hand[:4]), folder))
                _save(repo, st); return did
        first, pages = alone(store, repo) if repo_name == "game" else (None, [])
        if first and first == st.get("aside_pages"):           # they fail CI alone: a batch of pull requests would carry them
            if can: did.append("no batch of pull requests is built while the pages the board writes from its records (%s) fail CI alone "
                               "(pull request %s): a batch would fail for them, not for its pull requests; a record they come from changing frees it" % (" and ".join(pages), st.get("aside_pages_pr")))
            _save(repo, st); return did
        if not first and repo_name == "game":      # one waiting for George is out before the batch is counted: it holds no place
            for t in list(can):
                waiting = _unaccepted(store, repo, t)
                if waiting:
                    can.remove(t)
                    did.append("%s is left out of this batch: a test on it enforces a rule George has not accepted yet (%s); it waits for him to accept or refuse it"
                               % (t["id"], ", ".join(r["code"] or r["id"] for r in waiting)))
        if first:                                  # record changes waiting: they go alone first; the halves wait their turn
            did += _build(store, repo, repo_name, st, [])
        elif halves:
            want = [t for t in can if t["id"] in halves[0]]; st["next"] = halves[1:]
        else:
            want = can[:int(records.setting(store, "batch_size"))]
        if not first and (want or repo_name == "game"): did += _build(store, repo, repo_name, st, want, half=bool(halves))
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


def failing_output(repo: str, rollup: list[dict]) -> str:
    """The end of each failing job's log. A session can't reach GitHub, so its fix task carries what the checks said."""
    parts = []
    for c in rollup or []:
        if (c.get("conclusion") or c.get("state") or "").upper() not in FAILED: continue
        name = c.get("name") or c.get("context") or "a check"
        job = re.search(r"/actions/runs/(\d+)/job/(\d+)", c.get("detailsUrl") or "")
        if not job:
            parts.append("%s: it has no job log to read" % name); continue
        try: log = workspace.git(repo, "run", "view", job.group(1), "--job", job.group(2), "--log-failed", tool="gh")
        except workspace.GitFailed as e:
            parts.append("%s: its log could not be read (%s)" % (name, str(e)[:200])); continue
        lines = log.splitlines()[-LOG_LINES:]
        parts.append("%s, the last %d lines of its log:\n\n```\n%s\n```" % (name, len(lines), "\n".join(lines)[-LOG_CHARS:]))
    return "\n\n".join(parts)[-LOG_CHARS:]


def sent_back(store: Store, task_id: str) -> int:
    """How many fix tasks a pull request has been sent for failing CI, on its own or in a batch."""
    return store.one("SELECT COUNT(*) AS n FROM events WHERE task_id = %s AND kind IN ('batch.failed', 'ci.failed') AND details NOT LIKE %s",
                     task_id, '%"gave_up": true%')["n"]


def send_back(store: Store, t: dict, kind: str, title: str, body: str, **details) -> str | None:
    """File a task's owner a fix task for failing CI, up to the ci_fixes setting. Past it none is filed: the pull
    request waits for George. Returns the fix task, or None."""
    full = sent_back(store, t["id"]) >= int(records.setting(store, "ci_fixes"))
    with store.change(kind, t["id"], **details) as (cur, d):
        if full:
            d["gave_up"] = True; return None
        return tasks._insert(store, cur, dict(d, by="land"), title=(title + t["title"])[:290], owner=t["owner"], origin="review",
                             parent=t["id"], repo=t["repo"], needs=tasks.needs_of(t), body=body)


def _aside(store: Store, st: dict, t: dict, head: str, title: str, body: str, **details) -> str | None:
    """Set one pull request aside until its branch changes, and send it back to its owner as a fix task."""
    st.setdefault("aside", {})[t["id"]] = head
    return send_back(store, t, "batch.failed", title, body, **details)


def set_aside(store: Store, t: dict) -> bool:
    """Is this task's pull request set aside from batches, its branch unchanged since?"""
    try: repo = workspace.repo_of(store, t)
    except Refused: return False
    head = (state(repo).get("aside") or {}).get(t["id"])
    return bool(head) and head == _head(repo, "refs/remotes/origin/" + (t["branch"] or ""))


def _show(repo: str, commit: str, path: str) -> str | None:
    """A file as it is at a commit, or None where the commit has none."""
    p = subprocess.run(["git", "show", "%s:%s" % (commit, path)], cwd=repo, capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def _ledgers_edited(store: Store, repo: str, main: str, head: str) -> list[str]:
    """The ledgers' pages a branch changes itself, since it last met main: a page moved away is one it changes, so
    renames are not detected and both of a rename's paths are listed."""
    base = subprocess.run(["git", "merge-base", main, head], cwd=repo, capture_output=True, text=True).stdout.strip()
    if not base: return []
    changed = workspace.git(repo, "diff", "--name-only", "--no-renames", base, head, "--", ledgers.FOLDER).splitlines()
    return ledgers.edited([c for c in changed if c], store)


def _fixes(store: Store, repo: str, t: dict, head: str) -> list[str]:
    """The review fixes on t's branch whose work the head a batch merges holds (balance.fixes_in), as its landing will
    take them: the batch admits, writes the pages of and lands these and no others."""
    cur = store.conn.cursor()
    try: return balance.fixes_in(cur, repo, t, head)
    finally:
        cur.close(); store.conn.rollback()


def _carried(store: Store, repo: str, want: list[dict], heads: dict[str, str]) -> list[str]:
    """The tasks whose rules and balance log entries a batch of these members writes: each member, and the review
    fixes on its branch whose work the head it merges holds (_fixes), as its landing will publish them."""
    return [x for t in want if t["id"] in heads for x in [t["id"]] + _fixes(store, repo, t, heads[t["id"]])]


def _unruled(store: Store, repo: str, main: str, head: str, carried: list[str]) -> tuple[list[dict], dict[str, list[str]]]:
    """The rules a branch's tests name, in the markers it adds since it left main, that would be on none of its batch's
    pages: the proposals of its tasks George has not accepted yet, and every other rule not in force nor accepted (one
    he refused, say) with the files that name it."""
    from board import export, rulecheck
    base = workspace.git(repo, "merge-base", main, head).strip()
    marks = rulecheck.added(repo, base, head)
    if not marks: return [], {}
    paged = rulebook.in_force(store, extra=carried, accepted=True)
    known = {export.ref(r) for r in paged} | {r["id"] for r in paged}
    waiting = [r for r in rulebook.proposals(store, carried, accepted=False) if export.ref(r) in marks and export.ref(r) not in known]
    told = {export.ref(r) for r in waiting}
    return waiting, {c: sorted(set(f)) for c, f in marks.items() if c not in known and c not in told}


def _unaccepted(store: Store, repo: str, t: dict) -> list[dict]:
    """The proposals of t and the fixes its head carries that a test on its branch names and George has not accepted
    yet: while there are any, no batch can carry it, so it takes no place in one."""
    head = _head(repo, "refs/remotes/origin/" + t["branch"])
    if not head: return []                         # not pushed: the batch leaves it out for that
    return _unruled(store, repo, workspace.MAIN, head, [t["id"]] + _fixes(store, repo, t, head))[0]


def _on_main(repo: str, sha: str) -> bool:
    """Is this commit on the game's main as last fetched: main at it, or past it?"""
    head = _head(repo, workspace.MAIN)
    return bool(head) and subprocess.run(["git", "merge-base", "--is-ancestor", sha, head], cwd=repo, capture_output=True).returncode == 0


def strays(store: Store, repo: str, commit: str) -> list[str]:
    """The entry files in a commit's Docs/BalanceLog/ that no entry of the store is written as: put there by hand, or
    by a pull request begun before the board wrote the folder. A batch writing the folder would delete them. None
    until the log is begun, when the folder is left as it is."""
    if not balance.begun(store): return []
    held = {balance.name(e) for e in store.all("SELECT code, slug FROM balance_entries")}
    there = workspace.git(repo, "ls-tree", "--name-only", commit, "--", balance.FOLDER).split()
    return [p for p in there if os.path.basename(p).startswith("BL-") and p.endswith(".md") and os.path.basename(p) not in held]


def edited(store: Store, repo: str, head: str) -> list[str]:
    """The files of Docs/BalanceLog/ the board writes that a branch changed or deleted by hand since it left main (its
    merge base with main). The batch writes them again from the entries, so a hand edit would be lost. None until the
    log is begun, when the folder is the game's own."""
    if not balance.begun(store): return []
    base = workspace.git(repo, "merge-base", workspace.MAIN, head).strip()
    changed = workspace.git(repo, "diff", "--name-only", "--no-renames", base, head, "--", balance.FOLDER).split()
    stray = set(strays(store, repo, head))
    return [p for p in changed if p not in stray]


def _records(store: Store, repo: str, tree: str, members: list[str], carried: list[str] | None = None) -> tuple[str, list[str]]:
    """The tree with the pages the board writes from its records, for a batch of these members: the rules pages, with
    the accepted proposals of the tasks carried (_carried), the PoE2 ledgers, and the balance log with those tasks'
    entries. Returns it, and which of them it changed."""
    from board import export
    main = _head(repo, workspace.MAIN)
    ruled = export.tree_with(repo, tree, export.pages(store, members if carried is None else carried))
    ledgered = export.tree_with(repo, ruled, ledgers.pages(store, lambda p: _show(repo, main, p), members), ())
    log = balance.files(store, carried or [])     # none until the log is begun: the folder is left as it is
    final = export.tree_with(repo, ledgered, log, (balance.FOLDER,)) if log is not None else ledgered
    return final, [x for x, changed in (("the rules pages", ruled != tree), ("the ledgers", ledgered != ruled),
                                        ("the balance log", final != ledgered)) if changed]


def alone(store: Store, repo: str) -> tuple[str | None, list[str]]:
    """The tree of main with the record changes that come from no pull request waiting (George's rules and entries,
    and those of tasks landed or closed since): None when main has them all. They go to main in a batch of their own,
    before any batch of pull requests, so a failure they cause is never taken for a pull request's. Returns the tree, and
    which pages it changes."""
    main = workspace.git(repo, "rev-parse", workspace.MAIN + "^{tree}")
    final, wrote = _records(store, repo, main, [])
    return (final, wrote) if final != main else (None, [])


def _build(store: Store, repo: str, repo_name: str, st: dict, want: list[dict], half: bool = False) -> list[str]:
    main = _head(repo, workspace.MAIN); acc = main; members, heads, left = [], {}, []
    env = dict(os.environ, **WHO)
    for t in want:
        head = _head(repo, "refs/remotes/origin/" + t["branch"])
        if not head or head != _head(repo, "refs/heads/" + t["branch"]): left.append((t["id"], "its branch is not pushed as it stands here")); continue
        if repo_name == "game":                    # a ledger's page is written by the board alone: a branch that edits one goes back
            hand = _ledgers_edited(store, repo, main, head)
            if hand:
                fix = _aside(store, st, t, head, "Take the hand edits out of the ledgers: ",
                             "Pull request %s for %s changes %s by hand. A PoE2 ledger's page is written by the board from its entries, "
                             "and the next batch would write over the change.\n\nPut each row it adds in as an entry with board ledger add "
                             "(the ledger's page says how an entry is named), and take the changes to %s out of the branch.\n\n"
                             "Done when the branch changes no ledger's page and its rows are entries of this task."
                             % (t["pull_request"], t["id"], ", ".join(hand), "it" if len(hand) == 1 else "them"), ledgers=hand)
                left.append((t["id"], "it edits %s by hand; %s" % (", ".join(hand), "a task to take that out is filed" if fix else
                             "it has been sent back %s times, so it waits for George" % records.setting(store, "ci_fixes"))))
                continue
        if repo_name == "game":                    # a test on the branch names a rule on none of the batch's pages: CI would fail
            _, stray = _unruled(store, repo, main, head, [t["id"]] + _fixes(store, repo, t, head))     # one waiting for George never comes (step)
            if stray:
                refused = {r["code"] or r["id"] for r in store.all("SELECT code, id FROM rules WHERE status = 'dropped'")}
                said = "; ".join("rule: %s in %s (%s)" % (c, ", ".join(f), "George refused it" if c in refused else "it is not a rule in force")
                                 for c, f in sorted(stray.items()))
                fix = _aside(store, st, t, head, "Take the markers of rules not in force out of its tests: ",
                             "Pull request %s for %s adds tests that name rules on no rules page: %s. The game's rule check fails a test "
                             "that names a rule not in force, so no batch can carry the branch while they do.\n\nTake each of those markers "
                             "out of the branch's tests, or name a rule in force instead.\n\nDone when no test the branch changes names a rule "
                             "that is not in force." % (t["pull_request"], t["id"], said), rules=sorted(stray))
                left.append((t["id"], "a test on it names %s, on no rules page; %s" % (", ".join(sorted(stray)), "a task to take the marker out is filed" if fix else
                             "it has been sent back %s times, so it waits for George" % records.setting(store, "ci_fixes"))))
                continue
        own = strays(store, repo, head) if repo_name == "game" else []
        hand = edited(store, repo, head) if repo_name == "game" else []
        if own or hand:                            # the folder changed by hand: the batch would delete or overwrite it
            names = ", ".join(os.path.basename(p) for p in own + hand)
            said = []
            if own: said.append("adds %s to %s as files. The board writes that folder from its balance log entries, so a batch would delete them. "
                                "Make each an entry of this task on the board, with the same title, slug and body, and remove the files from the branch."
                                % (", ".join(os.path.basename(p) for p in own), balance.FOLDER))
            if hand: said.append("changes or deletes %s in %s by hand. The board writes those files from its balance log entries, so a batch would "
                                 "write them back as the entries read and the change would be lost. Take the change off the branch: an entry of this "
                                 "branch's tasks is rewritten on the board, and one already published is rewritten by George, who is asked for it."
                                 % (", ".join(os.path.basename(p) for p in hand), balance.FOLDER))
            fix = _aside(store, st, t, head, "Make this branch's balance log changes entries on the board: ",
                         "Pull request %s for %s %s\n\nDone when the branch changes nothing in %s." % (
                             t["pull_request"], t["id"], "\n\nIt also ".join(said), balance.FOLDER), files=own + hand)
            left.append((t["id"], "it %s by hand, which the batch would %s; %s" % (
                " and ".join(x for x in ("adds %s to %s" % (", ".join(os.path.basename(p) for p in own), balance.FOLDER) if own else "",
                                         "changes %s in %s" % (", ".join(os.path.basename(p) for p in hand), balance.FOLDER) if hand else "") if x),
                "undo" if not own else "delete" if not hand else "delete and undo",
                "a task to make them entries is filed" if fix else "it has been sent back %s times, so it waits for George" % records.setting(store, "ci_fixes"))))
            continue
        p = subprocess.run(["git", "merge-tree", "--write-tree", "--no-messages", acc, head], cwd=repo, capture_output=True, text=True)
        if p.returncode != 0: left.append((t["id"], "it does not merge with what is ahead of it")); continue
        tree = p.stdout.split()[0]
        c = subprocess.run(["git", "commit-tree", tree, "-p", acc, "-p", head, "-m", "%s (#%s)\n\nTask %s on the board." % (t["title"], t["pull_request"], t["id"])],
                           cwd=repo, capture_output=True, text=True, env=env)
        if c.returncode != 0: raise workspace.GitFailed("git commit-tree: %s" % c.stderr.strip()[-200:])
        acc = c.stdout.strip(); members.append(t["id"]); heads[t["id"]] = head
    did = ["%s is left out of this batch: %s" % x for x in left]
    pages_tree, generated, wrote, carried = None, False, [], list(members)
    if repo_name == "game":                        # one generated commit: what the game's generators write, the rules pages, the ledgers and the balance log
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
                fix = _aside(store, st, t, heads[t["id"]], "The batch's generators fail with this change: ",
                       "When pull request %s for %s is merged onto main by itself, the command the board's batch runs before CI (%s) fails:\n\n%s\n\n"
                       "Find what the change breaks and fix it on the same branch.\n\nDone when that command passes on the branch merged with main."
                       % (t["pull_request"], t["id"], records.setting(store, "game_generate"), got), why=got[:300])
                if not fix: return did + ["%s makes the generators fail by itself, again; it has been sent back %s times, so it waits for George" % (t["id"], records.setting(store, "ci_fixes"))]
                return did + ["%s makes the generators fail by itself; a task to fix it is filed, and it is left out until its branch changes" % t["id"]]
            if how == "tree": tree = got; generated = tree != base
        carried = _carried(store, repo, want, heads)
        final, wrote = _records(store, repo, tree, members, carried)
        if final != tree: pages_tree = final
        if final != base:
            made = "Generated by the board: " + " and ".join(x for x in (generated and "what %s writes" % records.setting(store, "game_generate"),
                                                                          pages_tree and " and ".join(WROTE[x][0] for x in wrote)) if x)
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
        "".join("\n- " + WROTE[x][1] for x in wrote))
    title = "Batch of %d: %s" % (len(members), want[0]["title"][:80]) if members else "; ".join(WROTE[x][2] for x in wrote)
    url = workspace.git(repo, "pr", "create", "--head", branch, "--base", "main", "--title", title, "--body", body, tool="gh")
    number = int(re.search(r"/pull/(\d+)", url).group(1))
    st["batch"] = {"members": members, "heads": heads, "sha": acc, "base": main, "branch": branch, "pr": number, "tries": 1, "since": int(time.time()),
                   "pages": pages_tree, "wrote": wrote, "carried": carried}
    with store.change("batch.start", members=members, pull_request=number, commit=acc[:12], pages=bool(pages_tree), generated=generated): pass
    if not members: what = " and ".join(wrote) + " alone"
    else:
        parts = [", ".join(members)] + wrote + (["what the generators wrote"] if generated else [])
        what = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    return did + ["batch %s started with %s (pull request %d); CI tests it once" % (branch, what, number)]


def _look(store: Store, repo: str, repo_name: str, st: dict, waiting: dict[str, dict]) -> list[str]:
    from board import landing
    b = st["batch"]; n = str(b["pr"])
    def drop(why):
        try: workspace.git(repo, "push", "--quiet", "origin", "--delete", b["branch"])
        except workspace.GitFailed: pass
        st.pop("batch"); _save(repo, st)            # at once: a batch marked as pushing no longer holds George's edits
        return ["batch %s is dropped and will be built again: %s" % (b["branch"], why)]
    if _on_main(repo, b["sha"]):                                           # it has landed (its push was not seen through): the pass closes its tasks
        # Marked as pushing before main moved, so no proposal it carries has changed since its pages were checked: they are main's words
        if repo_name == "game":
            held = locks.hold(rulebook.LOCK, rulebook.LOCK_WAIT, what="bringing a landed batch's rules into force")
            if not held: return []                                         # George is changing a rule: look again next pass
            try:
                with store.change("batch.landed", members=b["members"], pull_request=b["pr"], commit=b["sha"][:12]) as (cur, d):
                    d["rules"] = rulebook.landed(store, cur, b.get("carried", b["members"]))
            finally: held.release()
            balance.wrote(store, repo, b["sha"])
        st.pop("batch"); return []
    if _head(repo, workspace.MAIN) != b["base"]: return drop("main moved under it")
    for tid, head in b["heads"].items():
        t = waiting.get(tid)
        if not t or _head(repo, "refs/remotes/origin/" + t["branch"]) != head: return drop("%s changed or closed" % tid)
    pr = json.loads(workspace.git(repo, "pr", "view", n, "--json", "state,statusCheckRollup", tool="gh"))
    checks = landing.ci(pr.get("statusCheckRollup"), required(store, repo_name))
    if checks == "pending": return []
    if checks == "green":
        from board import export
        held = locks.hold(rulebook.LOCK, rulebook.LOCK_WAIT, what="moving the game's main to a batch") if repo_name == "game" else None
        if repo_name == "game" and not held: return []            # George is changing a rule: look again next pass
        try:
            carried = b.get("carried", b["members"])
            if repo_name == "game":                # its rules pages as the store has them now: a rule changed since it was built is not pushed
                tree = workspace.git(repo, "rev-parse", b["sha"] + "^{tree}").strip()
                if export.tree_with(repo, tree, export.pages(store, carried)) != tree: return drop("the rules it carries changed since it was built")
                b["pushing"] = True; _save(repo, st)   # kept on disk before main moves: should the pass stop before its rules are in force,
                                                       # George's edits of them still wait (rules.py _pushing) until the next pass brings them in
            try: workspace.git(repo, "push", "--quiet", "origin", "%s:refs/heads/main" % b["sha"])
            except workspace.GitFailed as e:       # the push may have moved main and failed only in its answer: main is read back first
                try: workspace.git(repo, "fetch", "--quiet", "origin", "main")
                except workspace.GitFailed:        # not known: it stays marked as pushing, so George's edits wait, and the next pass reads main
                    return ["batch %s: GitHub answered its push to main with an error (%s) and main could not be read back; "
                            "it is looked at again next pass" % (b["branch"], str(e)[:120])]
                if not _on_main(repo, b["sha"]): return drop("GitHub would not move main to it (%s)" % str(e)[:120])
            with store.change("batch.landed", members=b["members"], pull_request=b["pr"], commit=b["sha"][:12]) as (cur, d):
                if repo_name == "game": d["rules"] = rulebook.landed(store, cur, carried)    # on main now: in force, and no longer George's to change
        finally:                                   # held from the check of its pages until its rules are in force: no edit between
            if held: held.release()
        try: workspace.git(repo, "fetch", "--quiet", "origin", "main")
        except workspace.GitFailed: pass           # main is at it on GitHub, which the push said: the next fetch reads it
        if repo_name == "game": balance.wrote(store, repo, b["sha"])          # what main holds of the log now is the board's
        st.pop("batch")
        if b.get("pages"): st.pop("aside_pages", None); st.pop("aside_pages_pr", None); st.pop("aside_pages_what", None)           # the generated pages reached main
        return ["batch %s landed: main is at the commit CI tested, with %s" % (b["branch"], ", ".join(b["members"]) or " and ".join(b.get("wrote") or ["the rules pages"]))]
    failed = sorted({c.get("name") or c.get("context") or "a check" for c in pr.get("statusCheckRollup") or []
                     if (c.get("conclusion") or c.get("state") or "").upper() in FAILED})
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
    if not b["members"]:                           # the pages alone failed: they wait until a record they come from changes
        what = " and ".join(b.get("wrote") or ["the rules pages"])
        st["aside_pages"] = b.get("pages"); st["aside_pages_pr"] = b["pr"]; st["aside_pages_what"] = what
        return out + ["%s alone fail CI; no batch carries them again until they change" % what]
    tid = b["members"][0]; t = waiting[tid]
    fix = _aside(store, st, t, b["heads"][tid], "CI fails with this change: ",
                 "Pull request %s for %s fails CI when it is merged onto main by itself, twice running. The checks that failed: %s. The run is on the board's batch pull request %s.\n\n%s\n\nFind what the change breaks and fix it on the same branch.\n\nDone when those checks pass on the branch merged with main."
                 % (t["pull_request"], tid, ", ".join(failed), n, failing_output(repo, pr.get("statusCheckRollup"))), checks=failed)
    if not fix: return out + ["%s fails CI by itself, again; it has been sent back %s times, so it waits for George" % (tid, records.setting(store, "ci_fixes"))]
    return out + ["%s fails CI by itself; a task to fix it is filed, and it is left out until its branch changes" % tid]
