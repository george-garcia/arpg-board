"""Workspaces: the folder each task's session works in, its branch, getting its work to GitHub, and tidying up.
Spec: docs/reference/specs/runner.md, 2 and 5."""
from __future__ import annotations

import contextlib, datetime, fcntl, json, os, re, subprocess

from board import locks, records
from board.store import Refused, Store

MAIN = "origin/main"
GAME_MAIN = "game-main"     # the folder, among the workspaces, of the board's own copy of the game at main
GAME_MAIN_WAIT = 120        # the seconds it waits for the hooks reading it to finish before it moves


class GitFailed(Exception):
    """A git or gh command failed. Its message is what the command said."""


def git(cwd: str, *args: str, tool: str = "git") -> str:
    exe = os.environ.get("BOARD_GH", "gh") if tool == "gh" else "git"
    try:
        p = subprocess.run([exe, *args], cwd=cwd, capture_output=True, text=True, timeout=900)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise GitFailed("%s %s: %s" % (tool, args[0], e)) from e
    if p.returncode != 0:
        raise GitFailed("%s %s: %s" % (tool, " ".join(args[:2]), (p.stderr or p.stdout).strip()[-400:]))
    return p.stdout.strip()


def branch_task(board, task_id: str) -> dict:
    """The task whose branch this one works on: its own, or for a review's fixes the task that was reviewed."""
    t = board.tasks[task_id]
    while t["origin"] == "review" and t["parent_id"]: t = board.tasks[t["parent_id"]]
    return t


def repo_of(store: Store, task: dict) -> str:
    """The checkout a task's workspace is made from: the game's, or the board's own."""
    name = "board_repo" if task.get("repo") == "board" else "game_repo"
    repo = records.path_setting(store, name)
    if not os.path.isdir(os.path.join(repo, ".git")):
        raise Refused("the %s setting names %s, which is not a git checkout" % (name, repo))
    return repo


PRE_COMMIT = {"game": "Tools/ci/pre-commit", "board": "checks/pre-commit"}     # each repo's prose check at a commit
PRE_COMMIT_MARK = "# Put here by the board."
PRE_COMMIT_HOOK = """#!/bin/sh
%s Every commit in this repo runs the prose check of the checkout being committed; CI runs it again.
hook="$(git rev-parse --show-toplevel)/%s"
if [ -x "$hook" ]; then exec "$hook"; fi
echo "This branch is from before the prose check ran at each commit ($hook is missing); CI still checks it." >&2
"""


POST_COMMIT_HOOK = """#!/bin/sh
%s In a task's session it notes each commit, with the process session git ran in
# (each shell call of a session is its own, kept by whatever the call leaves running), the process namespace, and
# each process that made it with when it began, for the run's record; then it runs the hook kept beside it from before the board's.
if [ -n "$BOARD_RUN" ]; then
  case "$(git reflog -1 --format=%%gs HEAD 2>/dev/null)" in
  commit*)
    s=$(cat /proc/$$/stat 2>/dev/null); set -- ${s##*) }; sid=${4:-null}
    ns=$(readlink /proc/self/ns/pid 2>/dev/null)
    procs=$(p=$$; while [ -r "/proc/$p/stat" ]; do
              s=$(cat "/proc/$p/stat") || break; set -- ${s##*) }; printf '[%%s,%%s],' "$p" "${20}"
              [ "$2" -gt 0 ] 2>/dev/null || break; p=$2
            done)
    printf '{"run": "%%s", "sid": %%s, "ns": "%%s", "procs": [%%s]}\\n' "$BOARD_RUN" "$sid" "$ns" "${procs%%,}" >> "$(git rev-parse --absolute-git-dir)/board-commits.jsonl" 2>/dev/null ;;
  esac
fi
before="$(dirname "$0")/post-commit.before-board"
if [ -x "$before" ] && ! grep -qF "%s" "$before"; then exec "$before" "$@"; fi
"""
POST_COMMIT_KEPT = "post-commit.before-board"
COMMITS_SEEN = "board-commits.jsonl"     # in a workspace's own git folder: the commits its sessions made, as the hook saw them


def post_commit(repo: str) -> None:
    """Make sure a session's commits are seen as git makes them: a post-commit hook in the repo's git folder, which
    notes each commit a task's session makes and does nothing for anyone else's. A post-commit hook of the repo's own
    (Git LFS puts one there) is kept beside it, and run after it, never overwritten: an install cut off after keeping it
    and before putting the board's in place leaves both names on the one file, and the next finishes it. Two tasks starting in one repo put
    it there one at a time, and the hook is never missing or half written meanwhile."""
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    hooks = os.path.join(common, "hooks")
    path, want = os.path.join(hooks, "post-commit"), POST_COMMIT_HOOK % (PRE_COMMIT_MARK, PRE_COMMIT_MARK)
    os.makedirs(hooks, exist_ok=True)
    with _hooks_lock(common):
        try:
            with open(path) as f: now = f.read()
        except OSError: now = None
        if now == want: return
        if now is not None and PRE_COMMIT_MARK not in now:
            kept = os.path.join(hooks, POST_COMMIT_KEPT)
            if os.path.lexists(kept) and not _same_file(path, kept):     # the same file: an install cut off before it published
                raise Refused("%s has a post-commit hook of its own (%s) and one already kept beside the board's (%s); merge "
                              "them into the second and remove the first" % (repo, path, POST_COMMIT_KEPT))
            if not os.path.lexists(kept): os.link(path, kept)     # kept, and still in place until the board's replaces it
        _publish(path, want)


def _same_file(a: str, b: str) -> bool:
    try: return os.path.samefile(a, b)
    except OSError: return False


@contextlib.contextmanager
def _hooks_lock(common: str):
    """Held while the board changes a repo's hooks: one change at a time for every checkout sharing its git folder."""
    fd = os.open(os.path.join(common, "board-hooks.lock"), os.O_RDWR | os.O_CREAT, 0o644)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX); yield
    finally:
        os.close(fd)


def _publish(path: str, text: str) -> None:
    """Put a hook in place whole: written beside it, then moved over it in one step."""
    tmp = "%s.board-%d" % (path, os.getpid())
    try:
        with open(tmp, "w") as f: f.write(text)
        os.chmod(tmp, 0o755)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.remove(tmp)


def pre_commit(repo: str, name: str) -> None:
    """Make sure every commit in a repo runs its prose check first: a pre-commit hook in the repo's git folder, which
    George's checkout and every workspace made from it share. The board writes and updates its own hook and never
    overwrites anyone else's, nor one hidden by core.hooksPath: then it refuses, so the check is never quietly off."""
    if _has_config(repo, "core.hooksPath"):
        raise Refused("%s sets core.hooksPath, so the pre-commit hook that runs the prose check would not run; unset it "
                      "(git config --unset core.hooksPath) or have the hooks there run %s" % (repo, PRE_COMMIT[name]))
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    hooks = os.path.join(common, "hooks")
    path, want = os.path.join(hooks, "pre-commit"), PRE_COMMIT_HOOK % (PRE_COMMIT_MARK, PRE_COMMIT[name])
    os.makedirs(hooks, exist_ok=True)
    with _hooks_lock(common):
        try:
            with open(path) as f: now = f.read()
        except OSError: now = None
        if now == want: return
        if now is not None and PRE_COMMIT_MARK not in now:
            raise Refused("%s already has a pre-commit hook of its own (%s), so the board can't put the prose check there; have "
                          "it also run %s, or move it aside" % (repo, path, PRE_COMMIT[name]))
        _publish(path, want)


def _has_config(repo: str, key: str) -> bool:
    return subprocess.run(["git", "config", "--get", key], cwd=repo, capture_output=True).returncode == 0


def game_main(store: Store) -> str:
    """The board's own copy of the game, at main as GitHub has it: what a task in the board's repo reads of the game,
    what the rule check reads, and where the board's prose hooks run the game's. It is made from the game's checkout
    the first time and brought up to main each time it is asked for; George's own checkout is read for nothing and
    never moved. It is moved only holding its lock alone, and the hooks share that lock while they read it, so a
    check never reads it half moved. When GitHub can't be reached it stays where it was. Its folder is written down
    on this machine, for the hooks to find."""
    repo = records.path_setting(store, "game_repo")
    folder = os.path.join(records.path_setting(store, "workspaces"), GAME_MAIN)
    lock = locks.hold(locks.GAME_MAIN, GAME_MAIN_WAIT, what="bringing the board's copy of the game up to main")
    if not lock: raise Refused("the board's copy of the game is being read by a check that has not finished; try again in a minute")
    try:
        try: git(repo, "fetch", "--quiet", "origin", "main")
        except GitFailed: pass                             # GitHub is away: the copy stays where it was
        if not os.path.exists(os.path.join(folder, ".git")):
            os.makedirs(os.path.dirname(folder), exist_ok=True)
            git(repo, "worktree", "prune")
            git(repo, "worktree", "add", "--quiet", "--detach", folder, MAIN)
        elif git(folder, "rev-parse", "HEAD") != git(folder, "rev-parse", MAIN):
            git(folder, "checkout", "--quiet", "--force", "--detach", MAIN)
        with open(os.path.join(locks.state_dir(), GAME_MAIN), "w") as f: f.write(folder + "\n")
    except GitFailed as e:
        raise Refused("the board's copy of the game could not be brought up to main: %s" % e) from e
    finally:
        lock.release()
    return folder


def prepare(store: Store, board, task: dict) -> tuple[str, str]:
    """Make, or find again, the folder and branch a task's session works in. Returns (folder, branch)."""
    repo = repo_of(store, task)
    pre_commit(repo, task.get("repo") or "game"); post_commit(repo)
    owner = branch_task(board, task["id"])
    branch = store.one("SELECT branch FROM tasks WHERE id = %s", owner["id"])["branch"] or "task/" + owner["id"]
    try:
        if task["needs_editor"]:
            folder = records.path_setting(store, "editor_checkout")
            if not folder: raise Refused("%s needs the Unity Editor, and the editor_checkout setting is not set" % task["id"])
            if not os.path.isdir(os.path.join(folder, ".git")) and not os.path.isfile(os.path.join(folder, ".git")):
                raise Refused("the editor_checkout setting names %s, which is not a git checkout" % folder)
            leave(store, folder)                   # whatever a dead runner left is saved under its own task first
            git(folder, "fetch", "--quiet", "origin", "main")
            try:
                if _has_branch(folder, branch): git(folder, "checkout", "--quiet", branch)
                else: git(folder, "checkout", "--quiet", "-b", branch, MAIN)
                unpark(folder, owner["id"])
            except GitFailed:                      # half made: cleared again, what it put back saved under its task
                try: leave(store, folder, owner["id"])
                except GitFailed: pass
                raise
            return folder, branch
        folder = os.path.join(records.path_setting(store, "workspaces"), owner["id"])
        if os.path.exists(os.path.join(folder, ".git")):
            return folder, git(folder, "rev-parse", "--abbrev-ref", "HEAD")       # started again: its commits are here
        os.makedirs(os.path.dirname(folder), exist_ok=True)
        git(repo, "fetch", "--quiet", "origin", "main")
        git(repo, "worktree", "prune")
        if _has_branch(repo, branch): git(repo, "worktree", "add", "--quiet", folder, branch)
        else: git(repo, "worktree", "add", "--quiet", "-b", branch, folder, MAIN)
        return folder, branch
    except GitFailed as e:
        raise Refused("the workspace could not be made: %s" % e) from e


PARKED = "refs/board/parked/"


def leave(store: Store, folder: str, task_id: str | None = None) -> str | None:
    """Clear the editor's folder for the next task: save whatever is uncommitted under the task whose branch the
    folder is on (task_id when no task has recorded that branch yet, as before a task's first claim), reset the
    folder, and take it off that branch. Nothing is deleted; files git ignores (Unity's Library) stay where they are.
    Returns the name the work was saved under, or None when there was none."""
    branch = git(folder, "rev-parse", "--abbrev-ref", "HEAD")
    saved = None
    if dirty(folder):
        task = store.one("SELECT id FROM tasks WHERE branch = %s AND origin <> 'review' ORDER BY created_at LIMIT 1", branch)
        saved = task["id"] if task else task_id if task_id else "unknown-" + git(folder, "rev-parse", "--short", "HEAD") + "-" + str(os.getpid())
        git(folder, "add", "-A")
        tree = git(folder, "write-tree")
        parents = ["-p", "HEAD"]
        if _has_ref(folder, PARKED + saved): parents += ["-p", PARKED + saved]     # an earlier save not yet put back: keep it reachable
        commit = git(folder, "-c", "user.name=board", "-c", "user.email=board@board", "commit-tree", tree, *parents, "-m", "Work parked by the board for " + saved)
        git(folder, "update-ref", PARKED + saved, commit)
        git(folder, "reset", "--quiet", "--hard", "HEAD")
        git(folder, "clean", "--quiet", "-fd")
    if branch != "HEAD": git(folder, "checkout", "--quiet", "--detach", MAIN)
    return saved


def unpark(folder: str, task_id: str) -> bool:
    """Put a task's saved work back into the editor's folder, as uncommitted changes, when it starts again."""
    ref = PARKED + task_id
    if not _has_ref(folder, ref): return False
    git(folder, "read-tree", "-u", "--reset", ref)         # the folder becomes exactly what was saved
    git(folder, "reset", "--quiet")                       # and all of it shows as uncommitted again
    git(folder, "update-ref", "-d", ref)
    return True


def parked(repo: str) -> list[str]:
    """The names work is saved under in the editor's folder."""
    out = git(repo, "for-each-ref", "--format=%(refname)", PARKED)
    return [r[len(PARKED):] for r in out.splitlines() if r]


def review_folder(store: Store, board, task: dict) -> str:
    """The folder a review reads a task's branch in: its workspace, or for an editor task (whose folder is shared and
    has moved on) a folder of its own, set to the branch's last commit and on no branch."""
    folder = os.path.join(records.path_setting(store, "workspaces"), task["id"])
    if os.path.exists(os.path.join(folder, ".git")): return folder
    repo = repo_of(store, task); folder += "-review"
    try:
        if os.path.exists(os.path.join(folder, ".git")): git(folder, "checkout", "--quiet", "--detach", task["branch"])
        else: git(repo, "worktree", "add", "--quiet", "--detach", folder, task["branch"])
    except GitFailed as e:
        raise Refused("the folder to review %s in could not be made: %s" % (task["id"], e)) from e
    return folder


def _has_ref(repo: str, ref: str) -> bool:
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref], cwd=repo, capture_output=True).returncode == 0


def _has_branch(repo: str, branch: str) -> bool:
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", "refs/heads/" + branch], cwd=repo, capture_output=True).returncode == 0


def dirty(folder: str) -> list[str]:
    """The files with uncommitted changes, untracked ones included. The empty files the runner stands in for the
    sandbox while a session runs are not work, and are not counted."""
    from board import session
    return [l[3:] for l in git(folder, "status", "--porcelain").splitlines()
            if not (l[3:] in session.STAND_INS and l.startswith("??") and os.path.getsize(os.path.join(folder, l[3:])) == 0)]


def commits(folder: str) -> int:
    """How many commits the folder's branch has that main does not."""
    return int(git(folder, "rev-list", "--count", MAIN + "..HEAD"))


def merged_in(repo: str, commit: str | None, merged: str | None) -> bool:
    """Whether a commit is in what a pull request merged: its head, an ancestor of that head, or already in main.
    A commit not known, or not in the folder's history, is not in it."""
    if not commit: return False
    if commit == merged: return True
    for into in ([merged] if merged else []) + [MAIN]:
        if subprocess.run(["git", "merge-base", "--is-ancestor", commit, into], cwd=repo, capture_output=True).returncode == 0: return True
    return False


def in_merge(repo: str, commit: str | None, merged: str | None) -> bool | None:
    """Whether a commit is in what a pull request merged, as merged_in, or None when it can't be told: the commit is
    not known, the merged head is not known, or either is not in the folder's history. False is proof it was left out:
    a squash or rebase merge leaves no ancestry in main, so only the merged head can show what was left out."""
    if not commit: return None
    if merged_in(repo, commit, merged): return True
    if not merged: return None
    for c in (commit, merged):
        if not _has_commit(repo, c): return None
    return False


def _has_commit(repo: str, commit: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=repo, capture_output=True).returncode == 0


def merge_head(repo: str, pull_request, head: str | None) -> str | None:
    """Fetch what a merged pull request merged into the folder, so it can be checked, and return its head: the one
    GitHub reported, or else the head GitHub keeps on the pull request's own ref, which a push to its branch after the
    merge does not move. None when neither can be had."""
    ref = "refs/board/pull/%s" % pull_request
    try: git(repo, "fetch", "--quiet", "origin", "+refs/pull/%s/head:%s" % (pull_request, ref))
    except GitFailed: pass
    if head and not _has_commit(repo, head):
        try: git(repo, "fetch", "--quiet", "origin", head)      # GitHub serves a commit by its id
        except GitFailed: pass
    if head: return head
    p = subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref + "^{commit}"], cwd=repo, capture_output=True, text=True)
    return p.stdout.strip() or None if p.returncode == 0 else None


def at(repo: str, branch: str, when) -> str | None:
    """The commit a local branch pointed at, at a time (a naive UTC datetime, truncated to the second), as its reflog
    says; None when it does not say. The reflog keeps whole seconds too, so a move in the time's own second may have
    come before it or after: when such a move, or the one before it, could name another commit, the order can't be
    told and it says None."""
    p = subprocess.run(["git", "log", "-g", "--date=unix", "--format=%H %gd", "refs/heads/" + branch], cwd=repo, capture_output=True, text=True)
    second = int(when.replace(tzinfo=datetime.timezone.utc).timestamp())
    could = set()                                  # the commits it may have pointed at then
    for line in p.stdout.splitlines() if p.returncode == 0 else []:
        m = re.match(r"([0-9a-f]+) .*@\{(\d+)\}$", line)
        if not m or int(m.group(2)) > second: continue
        could.add(m.group(1))
        if int(m.group(2)) < second: break         # before the time for certain: nothing older can be what it pointed at
    return could.pop() if len(could) == 1 else None


def clashes(repo: str, ours: str, theirs: str) -> list[str]:
    """The files two commits both changed in ways git can't merge. Empty when they merge. Nothing is checked out."""
    p = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", "--no-messages", ours, theirs], cwd=repo, capture_output=True, text=True)
    if p.returncode == 0: return []
    if p.returncode != 1: raise GitFailed("git merge-tree: %s" % p.stderr.strip()[-300:])
    return [l for l in p.stdout.splitlines()[1:] if l.strip()]


def publish(folder: str, branch: str, title: str, body: str) -> int:
    """Push the branch and open its pull request, or find the one already open. Returns the pull request's number."""
    git(folder, "push", "--quiet", "-u", "origin", branch)
    try:
        return int(json.loads(git(folder, "pr", "view", branch, "--json", "number", tool="gh"))["number"])
    except (GitFailed, ValueError, KeyError):
        url = git(folder, "pr", "create", "--head", branch, "--base", "main", "--title", title, "--body", body, tool="gh")
        m = re.search(r"/pull/(\d+)", url)
        if not m: raise GitFailed("gh pr create did not say which pull request it opened: %s" % url[-200:])
        return int(m.group(1))


def _on_github(folder: str, task: dict) -> str | None:
    """None when everything in the folder is safe on GitHub; otherwise why it is not."""
    head = git(folder, "rev-parse", "HEAD")
    branch = git(folder, "rev-parse", "--abbrev-ref", "HEAD")
    if subprocess.run(["git", "merge-base", "--is-ancestor", head, MAIN], cwd=folder, capture_output=True).returncode == 0:
        return None
    pushed = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "refs/remotes/origin/" + branch], cwd=folder, capture_output=True, text=True)
    if pushed.returncode == 0 and pushed.stdout.strip() == head: return None
    if task.get("pull_request"):
        try:
            pr = json.loads(git(folder, "pr", "view", str(task["pull_request"]), "--json", "state,headRefOid", tool="gh"))
            if pr.get("state") == "MERGED" and pr.get("headRefOid") == head: return None
        except (GitFailed, ValueError): pass
    return "it has commits that are not on GitHub"


def tidy(store: Store, dry_run: bool = False) -> tuple[list[str], list[tuple[str, str]]]:
    """Remove the workspace of every closed task. Returns (removed, [(kept, why)]).

    A closed task's folder goes, with whatever loose files are left in it: its work is on main, or it never made any.
    The one thing kept is a closed task's folder that holds commits which are not on GitHub."""
    root = records.path_setting(store, "workspaces")
    removed, kept, asked = [], [], set()
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        folder = os.path.join(root, name)
        if not os.path.isdir(folder) or name == GAME_MAIN: continue      # the board's copy of the game stays
        reviewing = name.endswith("-review")
        task = store.one("SELECT id, status, pull_request, repo FROM tasks WHERE id = %s", name[:-7] if reviewing else name)
        try:
            if not task or not os.path.exists(os.path.join(folder, ".git")): why = "it is not a task's workspace"
            elif locks.live(task["id"]): why = "a session or a review is working in it"
            elif store.one("SELECT 1 AS x FROM tasks WHERE status <> 'closed' AND (id = %s OR (parent_id = %s AND origin = 'review'))", task["id"], task["id"]):
                why = "its task is not closed"
            elif reviewing: why = None                # a copy made only to be read
            else:
                repo = repo_of(store, task)
                if repo not in asked:                  # ask GitHub once for each repo what is pushed, and only when a folder may go
                    git(repo, "fetch", "--quiet", "--prune", "origin"); asked.add(repo)
                why = _on_github(folder, task)
            if why is None and not dry_run:
                repo = repo_of(store, task)
                branch = git(folder, "rev-parse", "--abbrev-ref", "HEAD")
                git(repo, "worktree", "remove", "--force", folder)
                if not reviewing: subprocess.run(["git", "branch", "--quiet", "-d", branch], cwd=repo, capture_output=True)   # only goes if merged
        except (GitFailed, Refused) as e:
            why = "git could not say: %s" % e
        if why is None: removed.append(folder)
        else: kept.append((folder, why))
    editor = records.path_setting(store, "editor_checkout")
    for name in parked(editor) if editor and os.path.exists(os.path.join(editor, ".git")) else []:
        task = store.one("SELECT status FROM tasks WHERE id = %s", name)    # work saved from the editor's folder
        if task and task["status"] == "closed":
            if not dry_run: git(editor, "update-ref", "-d", PARKED + name)
            removed.append("what %s left uncommitted in the editor's folder" % name)
        else:
            kept.append(("what %s left uncommitted in the editor's folder" % name, "its task is not closed" if task else "it belongs to no task: look at it with git show %s%s" % (PARKED, name)))
    if removed and not dry_run:
        with store.change("tidy", removed=[os.path.basename(f) for f in removed]): pass
    return removed, kept
