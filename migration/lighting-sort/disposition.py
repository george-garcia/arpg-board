"""Where every rule row of the lighting sort went: a record or a proposal, never a pointer (George, 9 Dec 2026).

    python3 migration/lighting-sort/disposition.py                          # read-only: reconcile and check, write nothing
    python3 migration/lighting-sort/disposition.py --write                  # also write disposition.md
    python3 migration/lighting-sort/disposition.py --apply --from t-4nu5    # also add the records and proposals, then read them back
    python3 migration/lighting-sort/disposition.py --finished [--game ~/dev/ARPG]   # is the skill and the game's page done?

Reconciles the parsed rows against the sort's own counts (the README's total and each file's summary tables). Fails when
a rule row is in no record and no proposal: a game page that says a rule is no place for it, since a rule lives in one
place; when a judged row is not a record marked judged, or a measured row's records name no zone check; when a record's
enforcement is not one the board takes; when a code is used twice or records.GEORGE names no record; or when a record
names a row that isn't a rule row of the sort.

--apply writes a record in George's own words (records.GEORGE) to lighting with board rule add, and proposes every other
record, in lighting with its code, section and enforcement, for George to approve line by line, as it proposes the rules
for other areas. It refuses before any write when it has no task for the proposals, when that task is not one board show
finds or is closed (it is resolved to its own id first), or, inside a board session, when it is named another task than
the session's (board rule propose would give them to the session's). It makes the proposals before it adds a record,
stops at the first board command that fails, and succeeds only when every record and proposal reads back from the board
as written. A rule counts as there, before a write and after, only when board rule show gives every field the import
supplies: its line, status, task, section, why and whom it applies to (every role: a rule scoped to one role is not
inherited by lighting's sessions). The proposals it looks at are the receiving task's alone: another task's proposal with
the same line is that task's and is left alone. A coded rule is found by its area and code, whatever its wording, an
uncoded one by its line (review round 1 of t-4nu5, f-sdrc). A record that differs is added again, which retires the one
in force under its code; a proposal that differs, and two proposals under one code, refuse the import before any write,
since a proposal made beside a stale one would leave two versions under the code.

--finished checks what t-b3t7's "Done when" asks beyond the placing (review round 4, f-7a6k): that the skill cites every
record by its code in a skill file one of the record's rows came from, as it will once each rule statement is replaced
by its record, and that the game's main carries Docs/Rules/lighting.md
with every record on it once, in its section, with the text, why and enforcement the board's export writes from
records.py. A citation is the code inside the skill's own prose: a paragraph, list item or table row with at least CITING
words of its own (the page's path and every code left out) for each code it names, so a list of codes, bare or under a
short heading, cites nothing (review round 1 of t-8wgk, f-cucn). It prints what is left and fails until both hold, so
neither the task nor its split is finished before. That a citing sentence is real prose, taking the copies out of the
skill, are judged in review.
"""
from __future__ import annotations

import collections, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import records as R  # noqa: E402

PIPE = re.compile(r"(?<!\\)\|")
# A game cell that starts "same:" says the page holds the rule, unless it goes on to name a part it lacks or a page it
# disagrees with, or says what it lacks ("without the three floors", "check not written there", "not in AS §3",
# "ArtStandards silent", "but R-567 keeps it"). Every other "same ..." (in part, in kind, for the interior column) holds
# only part of it.
GAP = re.compile(r"in part|in kind|in substance|missing|not named|not stated|not written|not in |only in|without|silent|\(but |differs")


def lines(name: str) -> list[str]:
    with open(os.path.join(HERE, name), encoding="utf-8") as f: return f.readlines()


def cells(line: str) -> list[str]:
    """A markdown table row's cells; an escaped pipe (\\|) is a pipe inside a cell."""
    return [c.strip().replace("\\|", "|") for c in PIPE.split(line.strip().strip("|"))]


def state(game: str) -> str:
    if game.startswith("differs"): return "differs"
    if game.startswith("missing"): return "missing"
    if game.startswith("same:") and not GAP.search(game): return "same"
    return "part"


def table_rows() -> dict[str, dict]:
    """Every row of the sort's six-column tables, named by file and place: A9 is A.md's ninth."""
    out = {}
    for f in "ABC":
        n = 0; part = None
        for line in lines(f + ".md"):
            if line.startswith("## "): part = line[3:].strip()
            if not line.startswith("|") or line.startswith("|---"): continue
            c = cells(line)
            if len(c) != 6 or c[0] == "Where": continue
            n += 1
            out[f + str(n)] = dict(part=part, where=c[0], text=c[1], kind=c[2], enforced=c[4].split(" ")[0], game=c[5], state=state(c[5]))
    return out


def rule_rows() -> dict[str, dict]:
    return {k: r for k, r in table_rows().items() if r["kind"] == "rule"}


def summary() -> dict[str, dict]:
    """What the sort's summary tables say of each skill file: its rows, its rule rows and how they are enforced."""
    out: dict[str, dict] = collections.defaultdict(dict)
    for f in "ABC":
        head = None
        for line in lines(f + ".md"):
            if line.startswith("## ") and line[3:].strip() != "Summary": break
            if not line.startswith("|") or line.startswith("|---"): head = None if not line.startswith("|") else head; continue
            c = cells(line)
            if c[0] == "File": head = c; continue
            if not head or c[0].startswith("**"): continue
            for h, v in zip(head[1:], c[1:]):
                m = re.match(r"\d+", v)
                if m: out[c[0]][h.lower()] = int(m.group())
    return out


def reconcile(rows: dict[str, dict]) -> list[str]:
    """The parsed rows against the sort's own counts. Every difference is a problem."""
    bad = []
    readme = "".join(lines("README.md"))
    total = int(re.search(r"([\d,]+) rows:", readme).group(1).replace(",", "")); rules = int(re.search(r"(\d+) game rules", readme).group(1))
    every = table_rows()
    if len(every) != total: bad.append("the sort has %d rows; %d were parsed" % (total, len(every)))
    if len(rows) != rules: bad.append("the sort has %d rule rows; %d were parsed" % (rules, len(rows)))
    by = collections.defaultdict(collections.Counter)
    for r in every.values(): by[r["part"]]["rows"] += 1
    for r in rows.values():
        by[r["part"]]["rule"] += 1; by[r["part"]][{"data": "data check"}.get(r["enforced"], r["enforced"])] += 1
    for f, said in sorted(summary().items()):
        rows_said = said.get("rows", said.get("total"))
        if rows_said is not None and by[f]["rows"] != rows_said: bad.append("%s: the sort counts %d rows, %d parsed" % (f, rows_said, by[f]["rows"]))
        for k in ("rule", "data check", "measured", "judged"):
            if k in said and by[f][k] != said[k]: bad.append("%s: the sort counts %d %s rows, %d parsed" % (f, said[k], k, by[f][k]))
    return bad


def place() -> tuple[dict, dict, list[str]]:
    rows = rule_rows(); where: dict[str, list[str]] = collections.defaultdict(list); bad = reconcile(rows)
    enforced = {}
    for code, _s, _t, _w, e, rs in R.RECORDS:
        if not (e is None or e == R.J or re.match(r"^(zone|test):\S", e)): bad.append("%s's enforcement %r is not one the board takes" % (code, e))
        for r in rs: where[r].append("record " + code); enforced.setdefault(r, []).append(e)
    for area, _t, _w, rs in R.PROPOSALS:
        for r in rs: where[r].append("proposal (" + area + ")")
    for r in where:
        if r not in rows: bad.append("%s is named but is not a rule row of the sort" % r)
    for r, row in rows.items():
        if not where.get(r):
            bad.append("%s (%s, %s) is in no record and no proposal" % (r, row["state"], row["enforced"])); continue
        if row["enforced"] == "judged" and R.J not in enforced.get(r, []):
            bad.append("%s is judged but no record of it is marked judged" % r)
        if row["enforced"] == "measured" and r in enforced and not any(e and (e == R.J or e.startswith("zone:")) for e in enforced[r]):
            bad.append("%s is measured but no record of it names a zone check" % r)
    codes = [c for c, *_ in R.RECORDS]
    for c, k in collections.Counter(codes).items():
        if k > 1: bad.append("code %s is used %d times" % (c, k))
    for c in sorted(set(R.GEORGE) - set(codes)): bad.append("%s is listed as George's words but is no record" % c)
    texts = [t[:60] for _a, t, *_ in R.PROPOSALS]
    for t, k in collections.Counter(texts).items():
        if k > 1: bad.append("two proposals start %r" % t)
    return rows, where, bad


def write(rows, where) -> str:
    fate = collections.Counter(); by_state = collections.Counter()
    for r, row in rows.items():
        k = where[r][0].split(" ")[0]
        fate[k] += 1; by_state[(row["state"], k)] += 1
    george = sum(1 for c, *_ in R.RECORDS if c in R.GEORGE)
    out = ["# The lighting sort's rule rows, and where each went", "",
           "Written by `disposition.py --write` from `records.py` (tasks t-b3t7 and t-4nu5). A row is its sort file and its "
           "place among that file's table rows. Every row is a record or a proposal, never a pointer to a game page: a rule "
           "lives in one place. A record is a rule of the board's `lighting` area, written to the game's "
           "`Docs/Rules/lighting.md` by the batch that carries it: one in George's own words is added at once, and every "
           "other is proposed, for George to approve line by line, its why naming the game page line that states it today. "
           "A proposal for another area is a rule for another role's area. A proposal comes into force once George accepts it and its task lands.", "",
           "%d rule rows, as the sort's README counts. %d went first to a record and %d to a proposal for another area; they "
           "make %d records (%d in George's own words, %d proposed) and %d proposals for other areas."
           % (len(rows), fate["record"], fate["proposal"], len(R.RECORDS), george, len(R.RECORDS) - george, len(R.PROPOSALS)), "",
           "| In the game before | record | proposal |", "|---|---:|---:|"]
    for s_ in ("missing", "part", "same", "differs"):
        out.append("| %s | %d | %d |" % ({"part": "same in part"}.get(s_, s_), by_state[(s_, "record")], by_state[(s_, "proposal")]))
    judged = [r for r in rows if rows[r]["enforced"] == "judged"]
    out += ["", "%d rows are judged, and each is in a record marked judged." % len(judged), "",
            "| Row | Where in the skill | Before | Now |", "|---|---|---|---|"]
    for r, row in rows.items():
        out.append("| %s | %s %s | %s | %s |" % (r, row["part"].replace("references/", ""), row["where"].replace("|", "/"),
                                                 row["state"], "; ".join(where[r]).replace("|", "/")))
    return "\n".join(out) + "\n"


# The import. A command is a list of arguments; run(args) gives (exit status, output).

def _run(args: list[str]) -> tuple[int, str]:
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def _how(e: str | None) -> str:
    if not e: return "not yet named"
    if e == R.J: return "judged"
    kind, _, name = e.partition(":")
    return ("test %s" if kind == "test" else "zone check %s") % name


def expected(task: str) -> tuple[list[dict], list[dict]]:
    """What board rule show must give for each record added (those in George's own words, R.GEORGE) and each proposal
    (every other record, in lighting with its code, and the proposals for other areas): its line in board rules --area
    lighting or board rules --proposed, less the id, and the stored fields that line leaves out (its status, task,
    section, why and whom it applies to: every role, as board rule add and propose store it when given no --for)."""
    recs = [dict(label="%s. %s  [%s; enforced by %s]" % (code, text, R.L, _how(e)), status="in force", section=section or None,
                 why=why.strip(), replaces=None, applies_to="all") for code, section, text, why, e, _r in R.RECORDS if code in R.GEORGE]
    props = [dict(label="%s. %s  [%s; enforced by %s]" % (code, text, R.L, _how(e)), status="proposed", task=task,
                  section=section or None, why=why.strip(), replaces=None, applies_to="all")
             for code, section, text, why, e, _r in R.RECORDS if code not in R.GEORGE]
    props += [dict(label="%s  [%s; enforced by not yet named]" % (text, area), status="proposed", task=task, section=None,
                   why=why.strip(), replaces=None, applies_to="all") for area, text, why, _r in R.PROPOSALS]
    return recs, props


def commands(task: str) -> tuple[list[list[str]], list[list[str]]]:
    """The board command that writes each record added and each proposal, in expected()'s order."""
    def fields(code, section, text, why, e):
        return ["--area", R.L, "--code", code, "--section", section, "--text", text, "--why", why] + (["--enforced", e] if e else [])
    adds = [["rule", "add"] + fields(c, s, t, w, e) for c, s, t, w, e, _r in R.RECORDS if c in R.GEORGE]
    props = [["rule", "propose"] + fields(c, s, t, w, e) + ["--from", task] for c, s, t, w, e, _r in R.RECORDS if c not in R.GEORGE]
    props += [["rule", "propose", "--area", area, "--text", text, "--why", why, "--from", task] for area, text, why, _r in R.PROPOSALS]
    return adds, props


PROPOSER = re.compile(r"  \(proposed by ([^;)]*)(?:; replaces [^;)]*)?(?:; [^;)]*)?\)$")
LABEL = re.compile(r"^([A-Z]{1,4}[0-9]{1,3}[a-z]?)\. .*  \[([^;\]]+); enforced by [^\]]*\]$", re.S)


def _key(label: str) -> tuple[str, str] | str:
    """What one version of a rule is matched by: a coded rule's area and code, which a change of wording keeps (review
    round 1 of t-4nu5, f-sdrc), an uncoded one's whole line."""
    m = LABEL.match(label)
    return (m.group(2), m.group(1)) if m else label


def _listed(out: str, task: str | None = None) -> dict:
    """board rules output: the ids of the rules on each line, by _key of the line without its id, so every version under
    one code is found whatever its wording. Given a task (board rules --proposed), only that task's proposals: another
    task's with the same line is no candidate for this import."""
    by: dict = collections.defaultdict(list)
    for line in out.splitlines():
        if line.startswith("    r-") or line.startswith("r-"):
            rid, label = line.strip().split("  ", 1)
            m = PROPOSER.search(label)
            if task is not None and (not m or m.group(1) != task): continue
            by[_key(label[:m.start()] if m else label)].append(rid)
    return by


HISTORY = re.compile(r"^  \d{4}-\d\d-\d\d")


def _shown(out: str) -> dict:
    """board rule show's fields: the line board rules gives, the status, the task, what it replaces, the section, whom it
    applies to, the why."""
    ls = out.splitlines()
    w = next((i for i, l in enumerate(ls) if l.startswith("why: ")), None)
    if len(ls) < 3 or w is None: return {}
    bits = ls[1].partition("  status ")[2].split("; ")
    end = next((i for i in range(w + 1, len(ls)) if HISTORY.match(ls[i])), len(ls))
    return dict(label=ls[0], status=bits[0], task=next((b[3:] for b in bits[1:] if b.startswith("by ")), None),
                replaces=next((b[9:] for b in bits[1:] if b.startswith("replaces ")), None),
                section=next((l[9:] for l in ls[2:w] if l.startswith("section: ")), None),
                applies_to=next((l[12:] for l in ls[2:w] if l.startswith("applies to: ")), None),
                why="\n".join(ls[w:end])[5:].strip())


class Failed(Exception):
    pass


def owner(named: str | None) -> str:
    """The task the proposals will belong to, as board rule propose decides it: inside a session its own task, whatever
    --from says, so a --from naming another task is refused; outside one, --from, else BOARD_TASK."""
    mine = os.environ.get("BOARD_TASK")
    if os.environ.get("BOARD_RUN"):
        if named and named != mine:
            raise Failed("this session works %s, so its proposals would belong to %s, not %s: run it outside a session "
                         "to make them for %s" % (mine, mine, named, named))
        return mine
    task = named or mine
    if not task: raise Failed("the proposals need a task: run inside a board session, or name it with --from <task>")
    return task


def receiver(task: str, call) -> str:
    """The task's own id, as board show gives it (a retired board's id finds the task it became), once it is shown to be
    a task that can take a proposal: board rule propose refuses a closed one."""
    out = call("show", task).splitlines()
    head = out[0].split("  ", 1)[0].strip() if out else ""
    stage = next((l.split("stage: ", 1)[1].split("  ", 1)[0].strip() for l in out if l.startswith("stage: ")), "")
    if not head.startswith("t-") or not stage: raise Failed("board show %s did not show a task" % task)
    if stage == "Done": raise Failed("%s is closed: its proposals would be refused, so nothing is written" % head)
    return head


def apply(task: str | None, board: list[str] | None = None, run=None, say=print) -> dict:
    """Make the proposals not yet made and add the records not yet in force as written, then read both back. Nothing is
    written until the proposals' task is resolved and shown open, and the proposals go first: a record is in force the
    moment it is added, a proposal only once George accepts it, so a refusal leaves no record in force."""
    board = board or ["board"]; run = run or _run
    task = owner(task)

    def call(*args) -> str:
        code, out = run(board + list(args))
        if code != 0: raise Failed("board %s failed (exit %d): %s" % (" ".join(args[:2]), code, out[-400:]))
        return out

    def stored(want: dict, ids: list[str]) -> tuple[list[str], list[str]]:
        """Of the rules listed with want's line, those whose stored fields are want's, and how each other differs."""
        good, off = [], []
        for rid in ids:
            got = _shown(call("rule", "show", rid)); diff = [k for k in want if got.get(k) != want[k]]
            if diff: off.append("%s (%s)" % (rid, ", ".join(diff)))
            else: good.append(rid)
        return good, off

    task = receiver(task, call)
    recs, props = expected(task); adds, proposes = commands(task)
    have = _listed(call("rules", "--area", R.L)); proposed = _listed(call("rules", "--proposed"), task)
    todo, stale, done = [], [], collections.Counter()
    for want, args in zip(props, proposes):
        good, off = stored(want, proposed.get(_key(want["label"]), []))
        stale += ["proposal %s: %s" % (o, want["label"][:80]) for o in off]
        stale += ["proposals %s are one twice: %s" % (", ".join(good), want["label"][:80])] if len(good) > 1 else []
        if good: done["proposal kept"] += 1
        else: todo.append(args)
    if stale:
        raise Failed("%d proposals already made differ from records.py, or are there twice, in what board rule show gives "
                     "(nothing is written; another proposal would sit beside the stale one under its code, not replace it): %s"
                     % (len(stale), "; ".join(stale[:3])))
    for args in todo: call(*args); done["proposal made"] += 1
    for want, args in zip(recs, adds):
        good, off = stored(want, have.get(_key(want["label"]), []))
        if good and not off: done["record kept"] += 1; continue
        call(*args); done["record replaced" if off else "record added"] += 1     # an add retires the rule in force under its code
    have = _listed(call("rules", "--area", R.L)); proposed = _listed(call("rules", "--proposed"), task)
    missing = []
    for want, listed in [(w, have) for w in recs] + [(w, proposed) for w in props]:
        ids = listed.get(_key(want["label"]), []); good, off = stored(want, ids)
        if len(good) > 1: off.append("%s are one twice" % ", ".join(good))
        if not good or off: missing.append(want["label"][:160] + (": " + "; ".join(off) if off else ""))
    if missing: raise Failed("%d rules don't read back as written, the first: %s" % (len(missing), missing[0][:300]))
    say("; ".join("%d %s" % (n, k) for k, n in sorted(done.items())))
    return dict(done)


SKILL = os.path.join(os.path.dirname(os.path.dirname(HERE)), "skills", "lighting")
PAGE = "Docs/Rules/lighting.md"
CITING = 3                                     # words of its own a unit of the skill has for each code it cites
CODE = re.compile(r"(?<![A-Za-z0-9])[A-Z]{1,4}[0-9]{1,3}[a-z]?(?![A-Za-z0-9])")    # a rule code, as board/rules.py CODE
WORD = re.compile(r"[A-Za-z][A-Za-z'-]{2,}")
UNIT = re.compile(r"\s*([-*+]|\d+\.|\||#+)\s")


def units(text: str) -> list[str]:
    """A skill file's units of prose: its paragraphs, every list item, table row and heading a unit of its own."""
    out: list[list[str]] = []; cur: list[str] | None = None
    for line in text.splitlines():
        if not line.strip(): cur = None; continue
        if cur is None or UNIT.match(line + " "): cur = []; out.append(cur)
        cur.append(line)
    return ["\n".join(u) for u in out]


def cited(text: str) -> set[str]:
    """The codes a skill file cites in its own prose: each named in a unit with at least CITING words of its own (the
    rules page's path and every code left out) for each code the unit names. A list of codes cites nothing."""
    out: set[str] = set()
    for u in units(text):
        codes = set(CODE.findall(u))
        if codes and len(WORD.findall(CODE.sub(" ", u.replace(PAGE, " ")))) >= CITING * len(codes): out |= codes
    return out


def entry(code: str, section: str, text: str, why: str, e: str | None) -> tuple[str | None, str]:
    """A record as the board's export writes it on its area's page (board/export.py page): its section, and its block."""
    kind, _, name = (e or "").partition(":")
    if not e: how = "not yet named"
    elif e == R.J: how = "judged in review"
    else: how = ("test `%s`" if kind == "test" else "zone check `%s`") % name
    return section or None, "**%s.** %s\n\nWhy: %s  \nEnforced by: %s." % (code, text.strip(), why.strip(), how)


def entries(page: str) -> dict[str, list[tuple[str | None, str]]]:
    """Each rule on a rules page, by its code: the section it sits in and its block, every time the code is there."""
    out: dict[str, list] = collections.defaultdict(list); section = None; at = None
    for line in page.splitlines():
        if line.startswith("## ") or line.startswith("**"): at = None
        if line.startswith("## "): section = line[3:].strip()
        m = re.match(r"\*\*(\S+?)\.\*\* ", line)
        if m: at = [line]; out[m.group(1)].append((section, at))
        elif at is not None: at.append(line)
    return {c: [(sec, "\n".join(ls).rstrip()) for sec, ls in v] for c, v in out.items()}


def finished(skill: str = SKILL, game: str = "~/dev/ARPG", main_ref: str = "origin/main") -> list[str]:
    """What is left of t-b3t7's "Done when" once every row is placed: the records the skill does not cite by code, in its
    own prose (cited), in a file one of its rows came from (in any file, once none of those is left), and the records the game's main does not carry on
    its rules page exactly as the board's export writes them, in their section. Empty when the task is finished."""
    files = {}
    for d, _dirs, names in os.walk(skill):
        for f in sorted(names):
            if f.endswith((".md", ".json", ".env")):
                with open(os.path.join(d, f), encoding="utf-8") as fh: files[os.path.relpath(os.path.join(d, f), skill)] = fh.read()
    rows = rule_rows(); codes = [c for c, *_ in R.RECORDS]; uncited = []; cites = {p: cited(t) for p, t in files.items()}
    for code, *_x, rs in R.RECORDS:
        own = [p for p in sorted({rows[r]["part"] for r in rs if r in rows}) if p in files] or list(files)
        if not any(code in cites[p] for p in own): uncited.append(code)
    left = []
    if uncited:
        left.append("the skill cites %d of %d records by code in its prose where their rows were; not yet: %s" % (len(codes) - len(uncited), len(codes), ", ".join(uncited[:12]) + (", ..." if len(uncited) > 12 else "")))
    p = subprocess.run(["git", "-C", os.path.expanduser(game), "show", "%s:%s" % (main_ref, PAGE)], capture_output=True, text=True)
    if p.returncode != 0:
        left.append("the game's %s has no %s: the first real batch has not landed it" % (main_ref, PAGE))
    else:
        on = entries(p.stdout)
        off = [c for c in codes if c not in on]
        if off: left.append("the game's %s lacks %d of %d records, the first: %s" % (PAGE, len(off), len(codes), off[0]))
        wrong = [c for c, *x in R.RECORDS if c in on and on[c] != [entry(c, *x[:4])]]
        if wrong:
            c = wrong[0]; got = on[c]; want = entry(c, *next(x for x in R.RECORDS if x[0] == c)[1:5])
            why = ("is there %d times" % len(got) if len(got) > 1 else "sits in section %r, not %r" % (got[0][0], want[0]) if got[0][0] != want[0]
                   else "reads %r, not %r" % (got[0][1][:160], want[1][:160]))
            left.append("the game's %s holds %d of %d records not as records.py writes them (text, why, enforcement or section); "
                        "the first, %s, %s" % (PAGE, len(wrong), len(codes), c, why))
    return left


def main(argv: list[str], run=None) -> int:
    rows, where, bad = place()
    for b in bad: print(b)
    if bad: return 1
    task = argv[argv.index("--from") + 1] if "--from" in argv[:-1] else None
    if "--from" in argv and not task: print("failed: --from needs a task"); return 1
    if "--finished" in argv:
        game = argv[argv.index("--game") + 1] if "--game" in argv[:-1] else "~/dev/ARPG"
        skill = argv[argv.index("--skill") + 1] if "--skill" in argv[:-1] else SKILL
        left = finished(skill=skill, game=game)
        for l in left: print("not finished: %s" % l)
        if left: return 1
        print("finished: every rule row placed, every record cited by the skill and on the game's %s" % PAGE); return 0
    if "--apply" in argv:
        try: apply(task, run=run)
        except Failed as e: print("failed: %s" % e); return 1
    if "--write" in argv or "--apply" in argv:
        with open(os.path.join(HERE, "disposition.md"), "w", encoding="utf-8") as f: f.write(write(rows, where))
    print("ok: %d rule rows placed, as the sort counts them; %d records, %d proposals" % (len(rows), len(R.RECORDS), len(R.PROPOSALS)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
