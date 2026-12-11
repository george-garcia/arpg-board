"""The pages the board writes into the game: the rules pages, one page per area under Docs/Rules/, written from the
rule records (decision record 0016; docs/reference/specs/rules.md, section 4); and the PoE2 ledgers, written from
their entries (decision record 0026; docs/reference/specs/ledgers.md). A batch writes them; nobody edits them by hand."""
from __future__ import annotations

import os, subprocess, tempfile

from board import rules as rulebook
from board.store import Store

FOLDER = "Docs/Rules/"
HEADER = ("<!-- Written by the board from its rule records (decision record 0016). Don't edit this file: a rule is changed "
          "with board rule, and the next batch writes it here. -->")
WHO = {"GIT_AUTHOR_NAME": "arpg-board", "GIT_AUTHOR_EMAIL": "board@arpg-board", "GIT_COMMITTER_NAME": "arpg-board", "GIT_COMMITTER_EMAIL": "board@arpg-board"}
TICK = "\x60"

LEDGER_HEADER = ("<!-- Written by the board from its ledger entries, one record a row (decision record 0026). Don't edit this "
                 "file: the next batch writes it again, and a pull request that changes it is sent back. -->")
LEDGER_NAMING = ("> **A new entry** is a record on the board: `board ledger add {ledger} --kind <kind> --text <what>`. The board "
                 "names it `{letters}-<its task's id>-<n>`, n counting that task's entries in this ledger from 1, so no two tasks take one "
                 "name and no entry takes the next number. An entry about an earlier line, to close or move it, adds `--about <its id>` "
                 "and its row carries that id. A task's entries are written here under its own heading when it lands.")
LEDGER_TASK = "## {title} ({tick}{task}{tick})"
LEDGER_TABLE = "| Line | Kind | What |\n|---|---|---|"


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
    """Every rules page, from the rules in force and the proposals George has accepted of the tasks in extra (a batch's
    own). A proposal he has not accepted is on no page."""
    by: dict[str, list[dict]] = {}
    for r in rulebook.in_force(store, extra=extra, accepted=True): by.setdefault(r["area"], []).append(r)
    if not by: return {}
    files = {FOLDER + area + ".md": page(area, rs) for area, rs in by.items()}
    index = [HEADER, "", "# The game's rules", "", "One page for each area. The board writes them from its rule records.", ""]
    index += ["- [%s](%s.md): %d rule%s" % (a, a, len(rs), "" if len(rs) == 1 else "s") for a, rs in sorted(by.items())]
    files[FOLDER + "README.md"] = "\n".join(index) + "\n"
    return files


def ledger_page(ledger: str, letters: str, rows: list[dict]) -> str:
    """A ledger's page: the board's head, its imported rows as they were written, then each task's entries under a
    heading of their own, in the order the tasks first added one."""
    page = LEDGER_HEADER + "\n\n" + LEDGER_NAMING.format(ledger=ledger, letters=letters) + "\n\n"
    page += "".join(r["text"] for r in rows if r["task_id"] is None)          # as it was written, to its last newline
    by: dict[str, list[dict]] = {}
    for r in rows:
        if r["task_id"] is not None: by.setdefault(r["task_id"], []).append(r)
    if not by: return page
    if not page.endswith("\n\n"): page += "\n" if page.endswith("\n") else "\n\n"
    out = []
    for task, rs in by.items():
        out.append(LEDGER_TASK.format(title=rs[0]["title"], task=task, tick=TICK) + "\n\n" + LEDGER_TABLE + "\n")
        out += ["| %s | %s | %s |\n" % (r["name"] or r["about"], _cell(r["kind"]), _cell(r["text"])) for r in rs]
        out.append("\n")
    return page + "".join(out).rstrip("\n") + "\n"


def _cell(text: str) -> str:
    return " ".join(text.split()).replace("|", "\\|")


def without_ledger_head(text: str) -> str:
    """A ledger's page without the head the board puts on it: the page as it was written."""
    return text.split("\n\n", 2)[2] if text.startswith(LEDGER_HEADER) and text.count("\n\n") >= 2 else text


def _git(repo: str, args: list[str], env=None, stdin: str | None = None) -> str:
    p = subprocess.run(["git", *args], cwd=repo, env=env, input=stdin, capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError("git %s: %s" % (args[0], (p.stderr or p.stdout).strip()[-300:]))
    return p.stdout.strip()


def tree_with(repo: str, tree: str, files: dict[str, str], folders: tuple[str, ...] = (FOLDER,)) -> str:
    """The tree that is this one with these files, and in each of these folders (Docs/Rules/) no other, made with nothing checked out."""
    with tempfile.TemporaryDirectory(prefix="board-pages-") as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, "index"), **WHO)
        _git(repo, ["read-tree", tree], env)
        there = [p for p in _git(repo, ["ls-tree", "-r", "--name-only", tree, "--", *folders]).splitlines() if p] if folders else []
        for p in there:
            if p not in files: _git(repo, ["update-index", "--force-remove", p], env)
        for p, text in sorted(files.items()):
            blob = _git(repo, ["hash-object", "-w", "--stdin"], env, text)
            _git(repo, ["update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, p)], env)
        return _git(repo, ["write-tree"], env)
