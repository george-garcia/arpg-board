#!/usr/bin/env python3
"""The prose gate: fails when prose is doing what only code may do. Spec: docs/reference/specs/prose.md, section 3."""
from __future__ import annotations

import glob, os, re, sys, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TASK_WORDING = [
    (r"\bboard (?:new|file|split|done|ask|answer|start|stop|talk|move|owner|flag|defer|wait|tree|show)\b", "a board command"),
    (r"\b(?:bd|gc) (?:create|close|update|show|list|sling|ready|dep|gate|mail)\b", "a retired board's command"),
    (r"\b(?:file|open|create|raise) (?:a|an|the) (?:new |follow-?up )?(?:task|bead|ticket)\b", "an instruction to file a task"),
    (r"\bclose (?:the|this|your|a) (?:task|bead)\b", "an instruction to close a task"),
    (r"\b(?:split|hand off|hand over) (?:the|this|your) (?:task|bead)\b", "an instruction to split or hand off a task"),
    (r"\bdiscovered-from\b", "a retired board's link name"),
    (r"\b(?:[tq]-[2-9a-hjkmnp-z]{4}|(?:rpg|ar)-[a-z0-9]{3,5})\b", "a task id"),
]
DECISION_ID = re.compile(r"\b[Dd]-\d{1,4}\b")
RULE = re.compile(r"^- (\d+\.\d+) ")
NAMED = re.compile(r"spec: (\w+) ((?:\d+\.\d+(?:, )?)+)")


def prose_files(root: str) -> list[tuple[str, str]]:
    """Every piece of prose an agent is given as who it is or how its craft is done: (where, text)."""
    out = []
    for path in sorted(glob.glob(os.path.join(root, "skills", "**", "*.md"), recursive=True)):
        with open(path, encoding="utf-8") as f: out.append((os.path.relpath(path, root), f.read()))
    roster = os.path.join(root, "roster.toml")
    if os.path.isfile(roster):
        with open(roster, "rb") as f: roles = tomllib.load(f).get("roles", {})
        out += [("roster.toml, %s's identity" % n, r["identity"]) for n, r in roles.items() if r.get("identity")]
    return out


def task_wording(root: str) -> list[str]:                         # 3.1
    out = []
    for where, text in prose_files(root):
        for n, line in enumerate(text.splitlines(), 1):
            for pattern, what in TASK_WORDING:
                m = re.search(pattern, line, 0 if what == "a task id" else re.IGNORECASE)
                if m: out.append("3.1 %s:%d has %s: %r" % (where, n, what, m.group(0)))
    return out


def decision_ids(root: str) -> list[str]:                         # 3.3
    return ["3.3 %s:%d cites a decision as a rule: %r" % (where, n, m.group(0))
            for where, text in prose_files(root) for n, line in enumerate(text.splitlines(), 1)
            for m in [DECISION_ID.search(line)] if m]


def agents_md(root: str) -> list[str]:                            # 3.4
    path = os.path.join(root, "AGENTS.md")
    if not os.path.isfile(path): return []
    with open(path, encoding="utf-8") as f: n = len(f.read().splitlines())
    return ["3.4 AGENTS.md is %d lines; it must stay under 80" % n] if n >= 80 else []


def spec_rules(root: str) -> tuple[dict[str, list[str]], list[str]]:
    """The numbered rules of every spec, by spec name, and the ones stated but not yet enforced."""
    rules: dict[str, list[str]] = {}; waiting = []
    for path in sorted(glob.glob(os.path.join(root, "docs", "reference", "specs", "*.md"))):
        name = os.path.basename(path)[:-3]; enforced = True
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith("## "): enforced = "not yet enforced" not in line
                m = RULE.match(line)
                if m and enforced: rules.setdefault(name, []).append(m.group(1))
                elif m: waiting.append("%s %s" % (name, line.strip()[2:]))
    return rules, waiting


def untested_rules(root: str) -> list[str]:                       # 3.5
    named: set[tuple[str, str]] = set()
    for path in glob.glob(os.path.join(root, "tests", "*.py")):
        with open(path, encoding="utf-8") as f:
            for spec, nums in NAMED.findall(f.read()):
                named |= {(spec, n) for n in nums.split(", ")}
    rules, _ = spec_rules(root)
    return ["3.5 %s rule %s is named by no test" % (spec, n) for spec, nums in rules.items() for n in nums if (spec, n) not in named]


def unlisted_docs(root: str) -> list[str]:                        # 3.6
    index = os.path.join(root, "docs", "index.md")
    if not os.path.isdir(os.path.join(root, "docs")): return []
    listed = ""
    if os.path.isfile(index):
        with open(index, encoding="utf-8") as f: listed = f.read()
    out = []
    for path in sorted(glob.glob(os.path.join(root, "docs", "**", "*.md"), recursive=True)):
        rel = os.path.relpath(path, os.path.join(root, "docs"))
        if rel != "index.md" and "(%s)" % rel not in listed: out.append("3.6 docs/%s is not listed in docs/index.md" % rel)
    return out


def failures(root: str = ROOT) -> list[str]:
    return task_wording(root) + decision_ids(root) + agents_md(root) + untested_rules(root) + unlisted_docs(root)


def main() -> int:
    bad = failures()
    for line in bad: print("FAIL " + line)
    _, waiting = spec_rules(ROOT)
    for w in waiting: print("stated, not yet enforced: " + w[:110])
    print("prose gate: %s" % ("%d failure%s" % (len(bad), "" if len(bad) == 1 else "s") if bad else "passes"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
