"""The rules pages the game reads: one page per area under Docs/Rules/, written from the rule records into a batch,
never edited by hand. Decision record 0016. Spec: docs/reference/specs/rules.md, section 4."""
from __future__ import annotations

import os, subprocess, tempfile

from board import rules as rulebook
from board.store import Store

FOLDER = "Docs/Rules/"
HEADER = ("<!-- Written by the board from its rule records (decision record 0016). Don't edit this file: a rule is changed "
          "with board rule, and the next batch writes it here. -->")
WHO = {"GIT_AUTHOR_NAME": "arpg-board", "GIT_AUTHOR_EMAIL": "board@arpg-board", "GIT_COMMITTER_NAME": "arpg-board", "GIT_COMMITTER_EMAIL": "board@arpg-board"}
TICK = "\x60"


def ref(r: dict) -> str:
    """How a test or a page names a rule: its code, or its id when it has none."""
    return r["code"] or r["id"]


def page(area: str, rules: list[dict]) -> str:
    out = [HEADER, "", "# The %s rules" % area, "",
           "Each rule says how it is enforced: a test (which names the rule as \"rule: <code>\"), a zone check, or judged in review.", ""]
    section = object()
    for r in rules:
        if r["section"] != section:
            section = r["section"]
            if section: out += ["## " + section, ""]
        name = TICK + str(r["enforced_name"]) + TICK
        how = {"test": "test " + name, "zone": "zone check " + name, "judged": "judged in review"}.get(r["enforced_kind"], "not yet named")
        out += ["**%s.** %s" % (ref(r), r["text"].strip()), ""]
        out += ["Why: %s  " % (r["why"].strip() if r["why"] else "set by decision " + str(r["decision_id"])), "Enforced by: %s." % how, ""]
    return "\n".join(out).rstrip() + "\n"


def pages(store: Store, extra: list[str] | None = None) -> dict[str, str]:
    """Every rules page, from the rules in force and the proposals of the tasks in extra (a batch's own)."""
    by: dict[str, list[dict]] = {}
    for r in rulebook.in_force(store, extra=extra): by.setdefault(r["area"], []).append(r)
    if not by: return {}
    files = {FOLDER + area + ".md": page(area, rs) for area, rs in by.items()}
    index = [HEADER, "", "# The game's rules", "", "One page for each area. The board writes them from its rule records.", ""]
    index += ["- [%s](%s.md): %d rule%s" % (a, a, len(rs), "" if len(rs) == 1 else "s") for a, rs in sorted(by.items())]
    files[FOLDER + "README.md"] = "\n".join(index) + "\n"
    return files


def _git(repo: str, args: list[str], env=None, stdin: str | None = None) -> str:
    p = subprocess.run(["git", *args], cwd=repo, env=env, input=stdin, capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError("git %s: %s" % (args[0], (p.stderr or p.stdout).strip()[-300:]))
    return p.stdout.strip()


def commit(repo: str, base: str, files: dict[str, str]) -> tuple[str, str] | None:
    """A commit on top of base whose Docs/Rules/ is exactly these files, made with nothing checked out. Returns
    (commit, tree), or None when the pages are already as they should be."""
    with tempfile.TemporaryDirectory(prefix="board-pages-") as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"), **WHO)
        _git(repo, ["read-tree", base], env)
        there = [p for p in _git(repo, ["ls-tree", "-r", "--name-only", base, "--", FOLDER]).splitlines() if p]
        for p in there:
            if p not in files: _git(repo, ["update-index", "--force-remove", p], env)
        for p, text in sorted(files.items()):
            blob = _git(repo, ["hash-object", "-w", "--stdin"], env, text)
            _git(repo, ["update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, p)], env)
        tree = _git(repo, ["write-tree"], env)
        if tree == _git(repo, ["rev-parse", base + "^{tree}"]): return None
        return _git(repo, ["commit-tree", tree, "-p", base, "-m", "The rules pages, written by the board from its rule records"], env), tree
