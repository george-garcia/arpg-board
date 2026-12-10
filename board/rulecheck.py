"""Rules and tests held together: a rule enforced by a test names a test that exists, and a test that names a rule
names one in force. Decision record 0016. Spec: docs/reference/specs/rules.md, section 5."""
from __future__ import annotations

import os, re, subprocess

from board import export, rules as rulebook
from board.store import Store

MARK = re.compile(r"\brule:\s*([A-Z]{1,4}[0-9]{1,3}[a-z]?|r-[2-9a-z]{4})\b")
NAMES = (re.compile(r"\b(?:public|internal|private)?\s*(?:static\s+)?(?:async\s+)?(?:void|Task|IEnumerator)\s+([A-Z]\w*)\s*\("),   # C# tests
         re.compile(r"^\s*def\s+(test\w*)\s*\(", re.M))                                                                          # Python tests
SKIP = (".git", "Library", "Temp", "Logs", "obj", "bin", "node_modules", "worktrees")


def _is_test(folder: str, f: str) -> bool:
    return (f.endswith(".cs") and ("Tests" in folder or f.endswith("Tests.cs"))) or (f.endswith(".py") and f.startswith("test_"))


def _test_files(repo: str):
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for f in files:
            if _is_test(root, f): yield os.path.join(root, f)


def added(repo: str, base: str, head: str) -> dict[str, list[str]]:
    """Which rules the test files a branch changes name in the lines it adds, from base to head, and in which files:
    the markers it brings to main."""
    p = subprocess.run(["git", "diff", "-U0", "--no-renames", "--no-color", base, head, "--", "*.cs", "*.py"], cwd=repo, capture_output=True, text=True, errors="replace")
    if p.returncode != 0: raise RuntimeError("git diff: %s" % p.stderr.strip()[-200:])
    marks: dict[str, list[str]] = {}; path = None
    for line in p.stdout.splitlines():
        if line.startswith("+++ "):
            name = line[4:]; name = name[2:] if name.startswith("b/") else None
            parts = name.split("/") if name else []
            path = name if name and not any(x in SKIP or x.startswith(".") for x in parts[:-1]) and _is_test(os.path.dirname(name), parts[-1]) else None
        elif path and line.startswith("+"):
            for code in MARK.findall(line): marks.setdefault(code, []).append(path)
    return marks


def scan(repo: str) -> tuple[dict[str, set[str]], dict[str, list[str]]]:
    """Which files define which tests, and which files name which rules."""
    names: dict[str, set[str]] = {}; marks: dict[str, list[str]] = {}
    for path in _test_files(repo):
        try:
            with open(path, encoding="utf-8", errors="replace") as f: text = f.read()
        except OSError: continue
        here = os.path.relpath(path, repo)
        for pattern in NAMES:
            for name in pattern.findall(text): names.setdefault(name, set()).add(here)
        for code in MARK.findall(text): marks.setdefault(code, []).append(here)
    return names, marks


def check(store: Store, repo: str) -> list[str]:
    """What is wrong between the rules in force and the repo's tests, a line each. Empty when they agree."""
    names, marks = scan(repo); out = []
    live = rulebook.in_force(store)
    known = {export.ref(r) for r in live} | {r["id"] for r in live}
    for r in live:
        if r["enforced_kind"] == "test":
            if r["enforced_name"] not in names:
                out.append("%s says it is enforced by the test %s, which no test file in the repo defines" % (export.ref(r), r["enforced_name"]))
            elif not names[r["enforced_name"]] & set(marks.get(export.ref(r), [])):     # the marker sits with the test, not anywhere
                out.append("%s's test %s exists but its file doesn't name the rule (rule: %s)" % (export.ref(r), r["enforced_name"], export.ref(r)))
    for code, files in sorted(marks.items()):
        if code not in known: out.append("%s names rule %s, which is not in force" % (", ".join(sorted(set(files))[:3]), code))
    return out
