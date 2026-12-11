#!/usr/bin/env python3
"""The prose gate: fails when prose is doing what only code may do, and when a line of agent-facing prose is held by
nothing. Spec: docs/reference/specs/prose.md, section 3.

    prose_gate.py           every failure, one a line; exit 1 if there is any
    prose_gate.py --lines   every line of agent-facing prose and what holds it
"""
from __future__ import annotations

import ast, glob, io, os, re, sys, tokenize, tomllib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def read(root: str, rel: str) -> str:
    path = os.path.join(root, rel)
    if not os.path.isfile(path): return ""
    with open(path, encoding="utf-8") as f: return f.read()


def board_commands() -> list[str]:
    """Every command the board's CLI registers, read from board/cli.py's cmd("<name>", ...) calls, so a command added
    there is caught here at once."""
    tree = ast.parse(read(ROOT, "board/cli.py"))
    return [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            and n.func.id == "cmd" and n.args and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str)]


TASK_WORDING = [
    (r"\bboard (?:%s)\b" % "|".join(map(re.escape, board_commands())), "a board command"),
    (r"\b(?:bd|gc) (?:create|close|update|show|list|sling|ready|dep|gate|mail)\b", "a retired board's command"),
    (r"\b(?:file|open|create|raise) (?:a|an|the) (?:new |follow-?up )?(?:task|bead|ticket)\b", "an instruction to file a task"),
    (r"\bclose (?:the|this|your|a) (?:task|bead)\b", "an instruction to close a task"),
    (r"\b(?:split|hand off|hand over) (?:the|this|your) (?:task|bead)\b", "an instruction to split or hand off a task"),
    (r"\bdiscovered-from\b", "a retired board's link name"),
    (r"\b(?:[tq]-[2-9a-hjkmnp-z]{4}|(?:rpg|ar)-[a-z0-9]{3,5})\b", "a task id"),
]
DECISION_ID = re.compile(r"\b[Dd]-\d{1,4}\b")
NUMBER = r"(\d+\.\d+)"
RULE = re.compile(r"^- %s " % NUMBER)                      # a spec's numbered rule
ROW = re.compile(r"^\| %s \|" % NUMBER)                    # a numbered row of a table
NAMED = re.compile(r"\b(spec|line): ([\w.-]+) ((?:\S+, )*\S+)")    # each id runs to the next space, so a skill file's id is whole: qa/SKILL.md
MAPPED = re.compile(r"^(?:judged|check prose %s)$" % NUMBER)
SQL = re.compile(r"\s*(?:SELECT|INSERT|REPLACE|UPDATE|DELETE|SHOW|CREATE|ALTER|CALL|START)\b")
MARK = re.compile(r"\b(?:spec|line):")

# Every module of board/ that holds words is one of three kinds (2.10), and one in none fails (3.9):
# - a home a row of section 1 names: its named text is lines of 2.8;
# - a builder, which puts together what a session or a reviewer reads and writes no words inline, not even two
#   (None: every function of it; else the functions named);
# - one whose words are what a command prints, refuses with, or the page shows: read by George, or by the session
#   that ran the command, as the command's answer.
BUILDERS = {"board/context.py": None, "board/hooks.py": None, "board/session.py": None, "board/reviews.py": ("prompt",)}
COMMAND_OUTPUT = {"board/batch.py", "board/cli.py", "board/landing.py", "board/ledgers.py", "board/migrations.py", "board/page.py", "board/records.py", "board/roster.py",
                  "board/rulecheck.py", "board/rules.py", "board/runlog.py", "board/runner.py", "board/sizes.py", "board/store.py", "board/tasks.py",
                  "board/tree.py", "board/update.py", "board/usage.py", "board/workspace.py"}


# --- The places the board hands text to an agent ---------------------------------------------------------------

def identities(root: str) -> dict[str, str]:
    text = read(root, "roster.toml")
    roles = tomllib.loads(text).get("roles", {}) if text else {}
    return {n: r["identity"] for n, r in roles.items() if r.get("identity")}


# The review prompt's home (prose 1.10): read by the reviewer alone, and by no task's session.
REVIEW_PROMPT = "board/reviews.py"


def prose_files(root: str) -> list[tuple[str, str]]:
    """Every piece of prose an agent is given as who it is, how its craft is done or how a pull request is reviewed:
    (where, text)."""
    out = []
    for path in sorted(glob.glob(os.path.join(root, "skills", "**", "*.md"), recursive=True)):
        with open(path, encoding="utf-8") as f: out.append((os.path.relpath(path, root), f.read()))
    out += [("%s %s" % (REVIEW_PROMPT, n), t) for n, t in text_constants(root).get(REVIEW_PROMPT, {}).items()]
    return out + [("roster.toml, %s's identity" % n, t) for n, t in identities(root).items()]


def has_words(value: str) -> bool:
    """Any words at all, as a builder must not write: two of them, or one ending a sentence ('Stop.'). A key, an
    event's name or a format with no words in it is none."""
    if SQL.match(value) or re.fullmatch(r"[A-Z]\w*\(.*\)", value): return False          # a query, or a permission rule
    if re.fullmatch(r"[\w./-]+(?: [\w./-]+)* \*", value): return False                    # a shell command's pattern: 'board *'
    bare = re.sub(r"%[-#0 +]*\d*(?:\.\d+)?[sdrfx%]|\{[^{}]*\}", " ", value)
    words = [w for w in bare.split() if re.search(r"[A-Za-z]{2,}", w)]
    return len(words) >= 2 or bool(words and re.search(r"[A-Za-z][.!?]$", bare.strip()))


class Literal:
    """A piece of text written in code: a string, an f-string, or strings joined with +, read as one text with {} where
    a value goes in, so f"Read {task} now" is the words 'Read {} now' and not two words apart."""
    def __init__(self, node: ast.AST, value: str): self.node, self.value, self.lineno = node, value, node.lineno


def literal(node: ast.AST) -> str | None:
    """The text a node writes, or None if it writes none."""
    if isinstance(node, ast.Constant): return node.value if isinstance(node.value, str) else None
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = literal(node.left), literal(node.right)
        if left is None and right is None: return None
        return (left if left is not None else "{}") + (right if right is not None else "{}")
    return None


def written(node: ast.AST) -> set[int]:
    """The nodes whose text literal(node) reads: its strings, and not what goes in where it reads {}. So the words of
    f"{task or 'Read the spec.'}" or "Read " + say("the spec.") are still read, as a text of their own."""
    if isinstance(node, ast.Constant): return {id(node)}
    if isinstance(node, ast.JoinedStr):
        return {id(node)} | {id(v) for v in node.values} | {m for v in node.values if isinstance(v, ast.FormattedValue)
                                                            and v.format_spec for m in written(v.format_spec)}
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return {id(node)} | {m for side in (node.left, node.right) if literal(side) is not None for m in written(side)}
    return set()


def literals(root: ast.AST, skip: set[int] = frozenset()) -> list[Literal]:
    """Every piece of text written under a node, each the largest it is part of, and none of the nodes in skip."""
    out, inside = [], set(skip)
    for n in ast.walk(root):                                      # outermost first, so a part is seen after its whole
        if id(n) in inside: continue
        text = literal(n)
        if text is None: continue
        inside |= written(n)
        out.append(Literal(n, text))
    return out


def docstrings(tree: ast.AST) -> set[int]:
    """The nodes of every docstring of a module, its classes and its functions."""
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body \
                and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
            out.add(id(n.body[0].value))
    return out


def inline(tree: ast.AST, test=has_words, only=None) -> list[tuple[str, Literal]]:
    """The text written inside the functions of a module that passes test: (function, text). A docstring is not one."""
    out, skip = [], docstrings(tree)
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or (only and fn.name not in only): continue
        out += [(fn.name, t) for t in literals(fn, skip) if test(t.value)]
    return out


def has_text(tree: ast.AST) -> bool:
    """Whether a module writes words anywhere, inside a function or out of one, docstrings aside."""
    return any(has_words(t.value) for t in literals(tree, docstrings(tree)))


def table_words(node: ast.AST) -> str | None:
    """The words a table holds, as one text: the strings of a dict's values, or of a list's, a tuple's or a set's
    items, nested tables included, each of which is prose on its own. None when none is: a table of keys, names,
    paths or flags is data, not words."""
    parts = node.values if isinstance(node, ast.Dict) else node.elts if isinstance(node, (ast.List, ast.Tuple, ast.Set)) else None
    if parts is None: return None
    texts = []
    for p in parts:
        t = literal(p)
        if t is not None and has_words(t): texts.append(t)
        elif t is None:
            inner = table_words(p)
            if inner: texts.append(inner)
    return " / ".join(texts) if texts else None


def text_constants(root: str) -> dict[str, dict[str, str]]:
    """The named text of every module of the board, by module: each module-level string constant that is prose, and
    each module-level table holding prose (§2.10: words are words however they are written), named by its name."""
    out: dict[str, dict[str, str]] = {}
    for path in sorted(glob.glob(os.path.join(root, "board", "*.py"))):
        with open(path, encoding="utf-8") as f: tree = ast.parse(f.read())
        for node in tree.body:
            text = None
            if isinstance(node, ast.Assign):
                text = literal(node.value)
                if text is None: text = table_words(node.value)
            if text is not None and has_words(text):
                for t in node.targets:
                    if isinstance(t, ast.Name): out.setdefault(os.path.relpath(path, root), {})[t.id] = text
    return out


def gate_checks(root: str) -> set[str]:
    """The numbers of the checks the gate runs: each numbered rule of the prose spec's section 3 that CHECKS gives a
    function. A rule section 3 states and the gate does not implement is no check, and holds nothing."""
    out, on = set(), False
    for line in read(root, "docs/reference/specs/prose.md").splitlines():
        if line.startswith("## "): on = line.startswith("## 3.")
        m = RULE.match(line)
        if on and m and m.group(1) in CHECKS: out.add(m.group(1))
    return out


def homes(root: str) -> dict[str, set[str]]:
    """The rows of the prose spec's section 1, each with the places it names in backticks."""
    out, on = {}, False
    for line in read(root, "docs/reference/specs/prose.md").splitlines():
        if line.startswith("## "): on = line.startswith("## 1.")
        m = ROW.match(line)
        if on and m: out[m.group(1)] = set(re.findall(r"`([^`]+)`", line.split("|")[3]))
    return out


def unhomed(root: str) -> list[str]:                              # 3.9
    named = set().union(*homes(root).values()) if homes(root) else set()
    places = [p for p, there in (("skills/", os.path.isdir(os.path.join(root, "skills"))),
                                 ("roster.toml", bool(identities(root))),
                                 ("AGENTS.md", os.path.isfile(os.path.join(root, "AGENTS.md")))) if there]
    out = ["3.9 %s hands text to an agent and no row of prose section 1 names it" % p for p in places if p not in named]
    constants = text_constants(root)
    for path in sorted(glob.glob(os.path.join(root, "board", "*.py"))):
        rel = os.path.relpath(path, root)
        tree = ast.parse(read(root, rel))
        if rel in BUILDERS:
            raised = {id(n) for r in ast.walk(tree) if isinstance(r, ast.Raise) for n in ast.walk(r)}     # a refusal is the command's answer
            out += ["3.9 %s:%d writes words inline in %s(); name them in a place section 1 names: %r" % (rel, t.lineno, fn, t.value[:60])
                    for fn, t in inline(tree, only=BUILDERS[rel]) if id(t.node) not in raised]
            if rel not in named:                                  # nor out of a function: a table of prompts is words too
                infn = {id(m) for f in ast.walk(tree) if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) for m in ast.walk(f)}
                out += ["3.9 %s:%d writes words outside a function; name them in a place section 1 names: %r" % (rel, t.lineno, t.value[:60])
                        for t in literals(tree, docstrings(tree) | infn) if has_words(t.value)]
        if rel in named or rel in COMMAND_OUTPUT or (rel in BUILDERS and BUILDERS[rel] is None): continue
        if rel in constants or has_text(tree):
            out.append("3.9 %s hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output" % rel)
    return out


# --- The lines, and what holds each -----------------------------------------------------------------------------

def spec_rules(root: str) -> dict[str, list[str]]:
    """The numbered rules of every spec, by spec name: its numbered list lines and its numbered table rows."""
    rules: dict[str, list[str]] = {}
    for path in sorted(glob.glob(os.path.join(root, "docs", "reference", "specs", "*.md"))):
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = RULE.match(line) or ROW.match(line)
                if m: rules.setdefault(os.path.basename(path)[:-3], []).append(m.group(1))
    return rules


def agents_lines(root: str) -> tuple[list[str], list[str]]:
    """AGENTS.md's line ids, and its lines that carry none. A line carries its id as a spec's rule does: '- 1.2 ' or
    '| 1.2 |'. Headings, blank lines and a table's head need none, nor an indented line that goes straight on from a
    numbered line with no blank line between: Markdown renders that as the rest of the entry. An indented line after
    a blank line or a heading is a paragraph of its own and needs its id."""
    ids, bare, entry = [], [], False
    for n, line in enumerate(read(root, "AGENTS.md").splitlines(), 1):
        if not line.strip() or line.startswith("#"): entry = False; continue
        if line.startswith(("|---", "| § |")): continue
        if line.startswith((" ", "\t")) and entry: continue
        m = RULE.match(line) or ROW.match(line)
        entry = bool(m and RULE.match(line))
        if m: ids.append(m.group(1))
        else: bare.append("3.7 AGENTS.md:%d carries no id: %r" % (n, line[:60]))
    return ids, bare


def lines(root: str) -> dict[str, str]:
    """Every line of agent-facing prose, by id, with where it is."""
    out = {"%s %s" % (spec, n): "docs/reference/specs/%s.md" % spec for spec, ns in spec_rules(root).items() for n in ns}
    out |= {"AGENTS.md %s" % n: "AGENTS.md" for n in agents_lines(root)[0]}
    out |= {"roster.toml %s" % n: "roster.toml" for n in identities(root)}
    out |= {"skill %s" % os.path.relpath(p, os.path.join(root, "skills")): os.path.relpath(p, root)
            for p in glob.glob(os.path.join(root, "skills", "**", "*.md"), recursive=True)}
    for rel, names in text_constants(root).items():
        out |= {"%s %s" % (os.path.basename(rel), n): rel for n in names}
    return out


TEST_CASES = {"TestCase", "IsolatedAsyncioTestCase"}               # unittest's own, by the name a test file uses


def base_name(node: ast.expr) -> str:
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else ""


def test_cases(trees: list[ast.Module]) -> set[str]:
    """The names of the classes under tests/ that unittest runs the test_ methods of: a subclass of TestCase, or of
    such a class in any file under tests/ (as RunnerCase from tests.support)."""
    classes = {c.name: [base_name(b) for b in c.bases] for t in trees for c in t.body if isinstance(c, ast.ClassDef)}
    out = set(TEST_CASES)
    while True:
        more = {n for n, bases in classes.items() if n not in out and any(b in out for b in bases)}
        if not more: return out
        out |= more


def mark_ids(named: re.Match) -> list[str]:
    """The ids a mark names, each whole up to the next space or the ", " that parts them: an id with any other mark
    in it (qa/SKILL.md,qa/odds.md, qa/SKILL.md/) is one id, and names no line. Only the full stop or semicolon that
    ends a sentence after the last id is left out."""
    ids = named.group(3).split(", ")
    if ids[-1][-1:] in (".", ";"): ids[-1] = ids[-1][:-1]
    return ids


def test_marks(root: str) -> tuple[dict[str, list[str]], list[str]]:
    """Each line id the tests name, with the tests that name it, and every mark that is malformed or misplaced. A
    test names its lines in its own docstring and nowhere else: a test is what unittest discovers and runs, a method
    named test... of a class that is a TestCase. A function outside such a class is never run, and holds nothing."""
    out: dict[str, list[str]] = {}; bad: list[str] = []
    parsed = []
    for path in sorted(glob.glob(os.path.join(root, "tests", "*.py"))):
        rel = os.path.relpath(path, root); src = read(root, rel)
        try: parsed.append((rel, src, ast.parse(src)))
        except SyntaxError as e: parsed.append((rel, src, e))
    cases = test_cases([t for _, _, t in parsed if isinstance(t, ast.Module)])
    for rel, src, tree in parsed:
        if isinstance(tree, SyntaxError):
            bad.append("3.7 %s does not parse, so the lines its tests name cannot be read: %s" % (rel, tree.msg)); continue
        tests = [n for c in tree.body if isinstance(c, ast.ClassDef) and c.name in cases
                 for n in c.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test")]
        docs = set()
        for fn in tests:
            doc = ast.get_docstring(fn, clean=False)
            if not doc: continue
            docs.add(id(fn.body[0].value)); text = " ".join(doc.split())
            for m in MARK.finditer(text):
                named = NAMED.match(text, m.start())
                if not named:
                    bad.append("3.7 %s:%d %s has a malformed mark %r; write it as 'spec: prose 2.8, 2.9' or 'line: messages.py FOOTER'"
                               % (rel, fn.lineno, fn.name, text[m.start():m.start() + 40])); continue
                for n in mark_ids(named): out.setdefault("%s %s" % (named.group(2), n), []).append("%s %s" % (rel, fn.name))
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs and NAMED.search(n.value):
                bad.append("3.7 %s:%d names a line outside a test's docstring, which holds nothing: %r" % (rel, n.lineno, NAMED.search(n.value).group(0)[:60]))
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            if tok.type == tokenize.COMMENT and NAMED.search(tok.string):
                bad.append("3.7 %s:%d names a line in a comment, which holds nothing: %r" % (rel, tok.start[0], NAMED.search(tok.string).group(0)[:60]))
    return out, bad


def named_by_tests(root: str) -> dict[str, list[str]]:
    """Each line id the tests name in their docstrings, with the tests that name it."""
    return test_marks(root)[0]


def mapping(root: str) -> dict[str, list[str]]:
    """checks/lines.toml: each line id held by a boundary of the gate or by George's judgement."""
    text = read(root, "checks/lines.toml")
    return {k: v if isinstance(v, list) else [v] for k, v in (tomllib.loads(text) if text else {}).items()}


def unheld(root: str) -> list[str]:                               # 3.5, 3.7
    have, tested, mapped = lines(root), named_by_tests(root), mapping(root)
    specs, checks = set(spec_rules(root)), gate_checks(root)
    out = []
    for lid in sorted(have):
        spec_rule = lid.split(" ")[0] in specs
        if spec_rule and lid not in tested: out.append("3.5 %s rule %s is named by no test" % tuple(lid.split(" ")))
        elif lid not in tested and lid not in mapped: out.append("3.7 %s (%s) is held by no test, check or judgement" % (lid, have[lid]))
    out += agents_lines(root)[1] + test_marks(root)[1]
    for spec, ns in sorted(spec_rules(root).items()):
        out += ["3.7 %s numbers two lines %s" % (spec, n) for n in sorted({n for n in ns if ns.count(n) > 1})]
    ids = agents_lines(root)[0]
    out += ["3.7 AGENTS.md numbers two lines %s" % n for n in sorted({n for n in ids if ids.count(n) > 1})]
    out += ["3.7 %s names %s, which is no line" % (where, lid) for lid, wheres in sorted(tested.items()) if lid not in have for where in wheres]
    for lid, by in sorted(mapped.items()):
        if lid not in have: out.append("3.7 checks/lines.toml maps %s, which is no line" % lid)
        if lid.split(" ")[0] in specs: out.append("3.7 checks/lines.toml maps spec rule %s; a spec rule is held by a test" % lid)
        if not by: out.append("3.7 checks/lines.toml maps %s to nothing; a line is held by at least one holder" % lid)
        for b in by:
            m = MAPPED.match(b)
            if not m: out.append("3.7 checks/lines.toml maps %s to %r; a line is held by 'judged' or 'check prose N.N'" % (lid, b))
            elif m.group(1) and m.group(1) not in checks:
                out.append("3.7 checks/lines.toml holds %s by prose %s, which is no check the gate runs (prose section 3)" % (lid, m.group(1)))
    return out


def held_by(root: str) -> dict[str, list[str]]:
    tested, mapped = named_by_tests(root), mapping(root)
    return {lid: tested.get(lid, []) + mapped.get(lid, []) for lid in lines(root)}


def unenforced_sections(root: str) -> list[str]:                  # 3.8
    return ["3.8 docs/reference/specs/%s:%d is a section of rules not yet enforced: give each its test, or move it to its task" % (os.path.basename(p), n)
            for p in sorted(glob.glob(os.path.join(root, "docs", "reference", "specs", "*.md")))
            for n, line in enumerate(read(root, os.path.relpath(p, root)).splitlines(), 1)
            if line.startswith("#") and "not yet enforced" in line.lower()]


# --- What prose must not say -------------------------------------------------------------------------------------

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


def missing_paths(root: str) -> list[str]:                        # 3.10
    """Each path AGENTS.md's table names must exist: from the top of the repo, or inside the folder its row is about."""
    out = []
    for n, line in enumerate(read(root, "AGENTS.md").splitlines(), 1):
        if not ROW.match(line): continue
        cells = line.split("|")
        folders = [p for p in re.findall(r"`([^`]+)`", cells[2]) if p.endswith("/")]
        for p in re.findall(r"`([^`]+)`", cells[2] + cells[3]):
            if not any(os.path.exists(os.path.join(root, f, p)) for f in ["", *folders]):
                out.append("3.10 AGENTS.md:%d names %s, which does not exist" % (n, p))
    return out


# Each check of prose section 3 the gate implements, by its number, and the function that runs it.
CHECKS = {"3.1": task_wording, "3.3": decision_ids, "3.4": agents_md, "3.5": unheld, "3.6": unlisted_docs, "3.7": unheld,
          "3.8": unenforced_sections, "3.9": unhomed, "3.10": missing_paths}


def failures(root: str = ROOT) -> list[str]:
    return [f for check in dict.fromkeys(CHECKS.values()) for f in check(root)]


def main(argv: list[str]) -> int:
    if argv == ["--lines"]:
        for lid, by in sorted(held_by(ROOT).items()): print("%-28s %s" % (lid, "; ".join(by) or "NOTHING"))
        return 0
    bad = failures()
    for line in bad: print("FAIL " + line)
    print("prose gate: %s" % ("%d failure%s" % (len(bad), "" if len(bad) == 1 else "s") if bad else "passes"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
