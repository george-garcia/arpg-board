"""Workspaces: the folder each task's session works in, its branch, getting its work to GitHub, and tidying up.
Spec: docs/reference/specs/runner.md, 2 and 5."""
from __future__ import annotations

import os, re, subprocess

from board import locks, records
from board.store import Refused, Store

MAIN = "origin/main"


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


def prepare(store: Store, board, task: dict) -> tuple[str, str]:
    """Make, or find again, the folder and branch a task's session works in. Returns (folder, branch)."""
    repo = records.path_setting(store, "game_repo")
    if not os.path.isdir(os.path.join(repo, ".git")):
        raise Refused("the game_repo setting names %s, which is not a git checkout" % repo)
    owner = branch_task(board, task["id"])
    branch = store.one("SELECT branch FROM tasks WHERE id = %s", owner["id"])["branch"] or "task/" + owner["id"]
    try:
        if task["needs_editor"]:
            folder = records.path_setting(store, "editor_checkout")
            if not folder: raise Refused("%s needs the Unity Editor, and the editor_checkout setting is not set" % task["id"])
            if not os.path.isdir(os.path.join(folder, ".git")) and not os.path.isfile(os.path.join(folder, ".git")):
                raise Refused("the editor_checkout setting names %s, which is not a git checkout" % folder)
            if dirty(folder):
                raise Refused("the editor checkout has uncommitted changes on branch %s: commit or discard them first"
                              % git(folder, "rev-parse", "--abbrev-ref", "HEAD"))
            git(folder, "fetch", "--quiet", "origin", "main")
            if _has_branch(folder, branch): git(folder, "checkout", "--quiet", branch)
            else: git(folder, "checkout", "--quiet", "-b", branch, MAIN)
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


def _has_branch(repo: str, branch: str) -> bool:
    return subprocess.run(["git", "rev-parse", "--verify", "--quiet", "refs/heads/" + branch], cwd=repo, capture_output=True).returncode == 0


def dirty(folder: str) -> list[str]:
    """The files with uncommitted changes, untracked ones included."""
    return [l[3:] for l in git(folder, "status", "--porcelain").splitlines()]


def commits(folder: str) -> int:
    """How many commits the folder's branch has that main does not."""
    return int(git(folder, "rev-list", "--count", MAIN + "..HEAD"))


def publish(folder: str, branch: str, title: str, body: str) -> int:
    """Push the branch and open its pull request, or find the one already open. Returns the pull request's number."""
    git(folder, "push", "--quiet", "-u", "origin", branch)
    try:
        return int(git(folder, "pr", "view", branch, "--json", "number", "--jq", ".number", tool="gh"))
    except (GitFailed, ValueError):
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
            state = git(folder, "pr", "view", str(task["pull_request"]), "--json", "state,headRefOid", "--jq", ".state + \" \" + .headRefOid", tool="gh")
            if state == "MERGED " + head: return None
        except GitFailed: pass
    return "it has commits that are not on GitHub"


def tidy(store: Store, dry_run: bool = False) -> tuple[list[str], list[tuple[str, str]]]:
    """Remove the workspace of every closed task whose work is safe on GitHub. Returns (removed, [(kept, why)])."""
    root = records.path_setting(store, "workspaces"); repo = records.path_setting(store, "game_repo")
    removed, kept = [], []
    if not os.path.isdir(root): return removed, kept
    try: git(repo, "fetch", "--quiet", "--prune", "origin")
    except GitFailed as e: raise Refused("could not ask GitHub what is pushed, so nothing was removed: %s" % e) from e
    for name in sorted(os.listdir(root)):
        folder = os.path.join(root, name)
        if not os.path.isdir(folder): continue
        task = store.one("SELECT id, status, pull_request FROM tasks WHERE id = %s", name)
        try:
            if not task or not os.path.exists(os.path.join(folder, ".git")): why = "it is not a task's workspace"
            elif locks.live(name): why = "a session is working in it"
            elif store.one("SELECT 1 AS x FROM tasks WHERE status <> 'closed' AND (id = %s OR (parent_id = %s AND origin = 'review'))", name, name):
                why = "its task is not closed"
            elif dirty(folder): why = "it has uncommitted changes"
            else: why = _on_github(folder, task)
            if why is None and not dry_run:
                branch = git(folder, "rev-parse", "--abbrev-ref", "HEAD")
                git(repo, "worktree", "remove", folder)
                subprocess.run(["git", "branch", "--quiet", "-d", branch], cwd=repo, capture_output=True)   # only goes if merged
        except GitFailed as e:
            why = "git could not say: %s" % e
        if why is None: removed.append(folder)
        else: kept.append((folder, why))
    if removed and not dry_run:
        with store.change("tidy", removed=[os.path.basename(f) for f in removed]): pass
    return removed, kept
