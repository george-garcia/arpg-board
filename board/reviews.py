"""Reviews: every pull request a task opens is read by the reviewer in settings, its findings are graded P0 to P3 and
stored, and what must be fixed goes back as one fix task for the round. A script, not a session of ours: the reviewer
is asked for an answer in a fixed form, and code decides what follows from it. Spec: docs/reference/specs/reviews.md."""
from __future__ import annotations

import json, os, subprocess, sys, tempfile, time, uuid

from board import locks, records, tasks, workspace
from board.store import Refused, Store, now

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SENDS_BACK = {True: ("P0", "P1", "P2"), False: ("P0", "P1")}      # first review; any later one: what it sends back holds the pull request

# The form the reviewer must answer in. The reviewer's program enforces it, and so does parse() below.
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["summary", "findings", "earlier"],
    "properties": {
        "summary": {"type": "string"},
        "findings": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["severity", "title", "detail", "file", "line"],
            "properties": {"severity": {"type": "string", "enum": ["P0", "P1", "P2", "P3"]}, "title": {"type": "string"},
                           "detail": {"type": "string"}, "file": {"type": "string"}, "line": {"type": "integer"}}}},
        "earlier": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["id", "state", "note"],
            "properties": {"id": {"type": "string"}, "state": {"type": "string", "enum": ["open", "resolved"]}, "note": {"type": "string"}}}},
    },
}

SCALE = """\
- P0, blocker. Blocks release, operation or major use. A universal bug or a security flaw that does not depend on assumptions about input.
- P1, major. A significant bug, logic error or reliability risk that should be dealt with now.
- P2, minor. A moderate issue: a maintainability concern, a performance risk, a non-fatal edge case.
- P3, advisory. Nice to have: small cleanup, style or quality suggestions.

Grade a finding by what it does with input the people and sessions who use this would actually write. A defect that only an input built to defeat it can reach is P3, unless the change guards against someone hostile: security, untrusted input from outside, money. A check over the repo's own documents, rules or records guards against honest mistakes, as a review of a .md page would."""

ASK = """\
You are reviewing one pull request for George's ARPG studio. You only read: change no file and run nothing that writes.

The change is everything on this folder's branch that main does not have. See it with: git diff origin/main...HEAD
Read the files it touches in full where you need the context. How this studio tests a change against what was asked
is described in {qa}; use it.

## What was asked

Task {id}: {title}

{body}
{split}{held}
## What the author says was done

{outcome}

## Checks the author recorded

{checks}
{records}{earlier}
{rules}{game}
## What to report

Every defect you find in this change is a finding: something wrong, missing or risky in what was changed, judged
against what was asked and against {prose}. The prose rules outrank the wording of what was asked: a change that
breaks them is a finding even when its task asked for it. Do not report what the change did not touch, and do not
report style you would merely have written differently. Grade each finding:

{scale}

Give each finding a short title, the detail someone needs to fix it, and the file and line (line 0 when it has none).
If a check that should exist was not run, or a recorded check does not test the change, that is a finding too.
{again}"""

EARLIER = """
## Findings from the earlier review still open

For each of these, say in "earlier" whether it is now resolved or still open, by its id, with one line of why.
Do not list any of them again under "findings".

{list}
{answers}"""

ANSWER_FIXED = "The author's answer: fixed."
ANSWER_NOT = "The author's answer: it does not apply, because {note}"
NO_ANSWER = "The author gave no answer to this one."

SPLIT = """
## What was split off

The author split the rest of the asked work into these tasks, each done and reviewed on its own. A part of the asked
work that one of them holds is not a finding here.

{list}
"""

SPLIT_CHILD = """\
### {id}: {title}

{body}

Split off because: {why}"""

HELD = """
## Findings this task took over

A review of {reviewed} found these, and they were answered as held by this task. Its change must settle each; one it
leaves unsettled is a finding here.

{list}
"""

ANSWERS = """
What the author says about the fixes:
{list}
"""

AGAIN = """
This is a review after fixes. New defects the fixes brought in are findings like any other.
"""

RECORDS = """
## What its sessions wrote on the board

The sessions of this work also wrote these to the board's store. They are in no pull request, so this review is where
they are judged: as you judge the files, against what was asked, the rules below, and {prose}. The prose rules
outrank a task's wording here too: a task whose words ask for what they forbid is a finding on that task, for it
would lead its session to break them. A finding on one names its id in place of the file, with line 0.

{list}
"""

PROSE_BOARD = "where each kind of statement belongs, as sections 1 and 2 of {page} say"
PROSE_GAME = (PROSE_BOARD + " for the board's code, its skills and the board's records, and as sections 1 and 2 of the "
              "game's {game}, given below, say for the game's repo and the tasks to be worked in it")
GAME_PROSE = """
## Where each kind of statement belongs in the game's repo

Sections 1 and 2 of the game's {page}, as {where} has them:

{text}
"""
GAME_PROSE_HERE = "this branch"
GAME_PROSE_MAIN = "the game's main"
GAME_PROSE_GONE = (GAME_PROSE_MAIN + ", for this branch's {page} is gone or lacks section 1 or 2: that the change moved, deleted "
                   "or cut it is judged with the rest")

RECORD_TASK = """\
### Task {id}, {how}, to be worked in {repo}: {title}

{body}"""

RECORD_QUESTION = """\
### Question {id}: {title}

{body}"""

RECORD_RULE = """\
### Rule {id}, proposed for the {area} area, enforced by {enforced}

{text}

Why: {why}"""

RECORD_ENTRY = """\
### Balance log entry {code} (record {id}), the file {file} in Docs/BalanceLog/ when this work lands

{text}"""

RECORD_HOW = {"task.file": "filed", "task.new": "made", "task.rewrite": "reworded"}
RECORD_REPO = {"game": "the game's repo", "board": "the board's repo"}
NOT_NAMED = "nothing named yet"

KEEP = """
## The rules this work must keep

A change that breaks one is a finding.

{rules}
"""

NO_CHECKS = "None was recorded."
CHECK = "- {result}: {command} (at commit {commit})"
CHECK_FAILED = "FAILED, exit {exit}"
NO_OUTCOME = "(nothing recorded)"


class ReviewFailed(Exception):
    """The reviewer could not be run, or did not answer in the form. usage: the tokens it reported, if it ran."""
    def __init__(self, why: str, usage: dict | None = None):
        super().__init__(why); self.usage = usage


def _usage(reviewer: str, out: str) -> dict | None:
    """The tokens a reviewer's output reports, as {input, cached, output}: input takes in what was cached, output what
    it thought. codex --json writes one event a line, a turn.completed with its usage for each turn; agy one object."""
    got = {"input": 0, "cached": 0, "output": 0}; seen = False
    for line in (out or "").splitlines() if reviewer != "neon" else [out or ""]:
        try: e = json.loads(line)
        except ValueError: continue
        if not isinstance(e, dict) or not isinstance(e.get("usage"), dict): continue
        if reviewer != "neon" and e.get("type") != "turn.completed": continue
        u = e["usage"]; seen = True
        if reviewer == "neon":                    # agy counts its input without what it read from the cache
            cached = int(u.get("cache_read_tokens") or 0); fresh = int(u.get("input_tokens") or 0) + cached
        else:                                     # codex's input takes in its cached input
            cached = int(u.get("cached_input_tokens") or 0); fresh = int(u.get("input_tokens") or 0)
        got["input"] += fresh; got["cached"] += cached; got["output"] += int(u.get("output_tokens") or 0)
    return got if seen else None


def cost(store: Store, reviewer: str, usage: dict | None) -> float | None:
    """What a review's tokens cost at its reviewer's list prices (the setting <reviewer>_prices), in dollars; None
    when the reviewer reported none."""
    if not usage: return None
    fresh, cached, out = (float(x) for x in records.setting(store, reviewer + "_prices").split())
    return (max(0, usage["input"] - usage["cached"]) * fresh + usage["cached"] * cached + usage["output"] * out) / 1e6


def rounds(store: Store, task_id: str) -> int:
    """How many reviews of this task have been completed."""
    return store.one("SELECT COUNT(*) AS n FROM runs WHERE task_id = %s AND kind = 'review' AND ended_as = 'done'", task_id)["n"]


def still_open(store: Store, task_id: str) -> list[dict]:
    """The findings a round is given, to say of each whether it is now resolved: open, at P0 to P2."""
    return store.all("SELECT * FROM findings WHERE task_id = %s AND state = 'open' AND severity IN ('P0', 'P1', 'P2') ORDER BY severity, id", task_id)


def holds(severity: str, done: int) -> bool:
    """Whether an open finding at this grade holds a pull request whose review has completed this many rounds: one
    at the grades its last review sends back. A P2 still open after a later review stays open and holds nothing."""
    return severity in SENDS_BACK[done <= 1]


def holding(store: Store, task_id: str) -> list[dict]:
    """The findings that hold a task's pull request: open, at the grades its last review sends back."""
    done = rounds(store, task_id)
    return [f for f in still_open(store, task_id) if holds(f["severity"], done)]


def checks(store: Store, task_ids: list[str]) -> list[dict]:
    """The checks sessions recorded for these tasks, oldest first."""
    marks = ", ".join(["%s"] * len(task_ids))
    rows = store.all("SELECT at, task_id, details FROM events WHERE kind = 'check' AND task_id IN (%s) ORDER BY id" % marks, *task_ids)
    return [dict(json.loads(r["details"]), task=r["task_id"], at=r["at"]) for r in rows]


GAME_PAGE = ("Docs", "Prose.md")      # the game's prose page, in a checkout of the game
BOARD_PAGE = os.path.join(ROOT, "docs", "reference", "specs", "prose.md")


def prose_sections(folder: str) -> str | None:
    """Sections 1 and 2 of the game's prose page in a checkout of the game, as the game's own prose hook gives them to
    its sessions; None when the checkout has no such page or it lacks either section, for half the rules is not them."""
    try:
        with open(os.path.join(folder, *GAME_PAGE)) as f: lines = f.read().splitlines()
    except OSError: return None
    kept, on, heads = [], False, set()
    for line in lines:
        if line.startswith("## 1.") or line.startswith("## 2."): on = True; heads.add(line[3])
        elif line.startswith("## "): on = False
        if on: kept.append(line)
    return "\n".join(kept).strip() if heads == {"1", "2"} else None


def written(store: Store, task_ids: list[str]) -> tuple[list[str], bool]:
    """What the sessions of these tasks wrote to the store, for the reviewer to judge: the tasks they filed, made or
    reworded, as they read now, the questions they asked, the rules they proposed, and their balance log entries as they
    read now. The tasks they split off are shown on their own (SPLIT). Also whether any task among them works in the
    game's repo, whose prose page it is judged by."""
    marks = ", ".join(["%s"] * len(task_ids))
    runs = ["run:" + r["id"] for r in store.all("SELECT id FROM runs WHERE task_id IN (%s)" % marks, *task_ids)]
    items, seen, game = [], set(), False
    if runs:
        events = store.all("SELECT kind, task_id, details FROM events WHERE actor IN (%s) AND kind IN ('task.file', 'task.new', "
                           "'task.rewrite', 'question.ask') ORDER BY id" % ", ".join(["%s"] * len(runs)), *runs)
        for e in events:
            d = json.loads(e["details"] or "{}")
            if e["kind"] == "question.ask":
                q = store.one("SELECT id, title, body FROM questions WHERE id = %s", d.get("question"))
                if q: items.append(RECORD_QUESTION.format(id=q["id"], title=q["title"], body=q["body"].strip()))
                continue
            t = store.one("SELECT id, title, body, repo FROM tasks WHERE id = %s", d.get("task") or e["task_id"])
            if t and t["id"] not in seen:
                seen.add(t["id"]); game = game or t["repo"] == "game"
                items.append(RECORD_TASK.format(id=t["id"], how=RECORD_HOW[e["kind"]], repo=RECORD_REPO[t["repo"]], title=t["title"], body=t["body"].strip()))
    from board import rules as rulebook
    for r in rulebook.proposals(store, task_ids):
        enforced = r["enforced_kind"] if r["enforced_kind"] in (None, "judged") else "%s %s" % (r["enforced_kind"], r["enforced_name"])
        items.append(RECORD_RULE.format(id=r["id"], area=r["area"], enforced=enforced or NOT_NAMED, text=r["text"].strip(), why=(r["why"] or "").strip()))
    from board import balance
    for e in store.all("SELECT * FROM balance_entries WHERE task_id IN (%s) ORDER BY created_at, code" % marks, *task_ids):
        items.append(RECORD_ENTRY.format(code=e["code"], id=e["id"], file=balance.name(e), text=balance.text(e).strip()))
    return items, game


def prompt(store: Store, task: dict, first: bool, folder: str | None = None) -> str:
    """The review prompt for a task's pull request, read in folder (its review folder unless given, when it has a branch). The change and
    the records its sessions wrote are judged by the board's prose spec, and by the game's prose page when the work, or
    a task its sessions wrote, is in the game's repo: read from the branch under review for game work, and from the
    board's copy of the game at main for board work or a game branch that has lost the page, said so. Refused when
    neither has the page, for the game's rules can't then be given."""
    fixes = store.all("SELECT id, title, outcome FROM tasks WHERE parent_id = %s AND origin = 'review' ORDER BY created_at", task["id"])
    recorded = checks(store, [task["id"]] + [f["id"] for f in fixes])
    lines = [CHECK.format(result="passed" if c["exit"] == 0 else CHECK_FAILED.format(exit=c["exit"]), command=c["command"], commit=c["commit"][:8])
             for c in recorded]
    still = still_open(store, task["id"])
    earlier = ""
    if still:
        answers = "\n".join("- %s" % f["outcome"].strip() for f in fixes if f["outcome"])
        earlier = EARLIER.format(list="\n".join("- %s (%s): %s\n  %s" % (f["id"], f["severity"], f["text"].replace("\n", " ")[:600],
                                                                       {"fixed": ANSWER_FIXED, "not": ANSWER_NOT}.get(f["answer"], NO_ANSWER).format(note=f["answer_note"]))
                                                for f in still),
                                 answers=ANSWERS.format(list=answers) if answers else "")
    again = "" if first else AGAIN
    children = tasks.split_children(store, task["id"])
    split = SPLIT.format(list="\n\n".join(SPLIT_CHILD.format(id=c["id"], title=c["title"], body=c["body"].strip(), why=(c["split_why"] or "").strip())
                                           for c in children)) if children else ""
    from board import context, roster, rules as rulebook
    taken = tasks.held_findings(store, task["id"])
    held = HELD.format(reviewed=taken[0]["task_id"], list=context.finding_list(taken)) if taken else ""
    role = roster.runs_as(task["owner"]) or task["owner"]
    own = rulebook.in_force(store, role=role, extra=[task["id"]] + [f["id"] for f in fixes])
    rules = KEEP.format(rules=context.rule_list(own)) if own else ""
    items, game_records = written(store, [task["id"]] + [f["id"] for f in fixes])
    game_page = os.path.join(*GAME_PAGE)
    page, where = None, GAME_PROSE_MAIN
    if task["repo"] == "game" and (folder or task["branch"]):
        page, where = prose_sections(folder or workspace.review_folder(store, tasks.Board(store), task)), GAME_PROSE_HERE
        if page is None: where = GAME_PROSE_GONE.format(page=game_page)
    if (task["repo"] == "game" or game_records) and page is None:   # no branch to read it on, or the branch lost it: main has it
        page = prose_sections(workspace.game_main(store))
        if page is None:
            raise Refused("the game's %s has no sections 1 and 2 on %s or at main, so %s can't be judged by them: it is not reviewed"
                          % (game_page, task["branch"] or "a branch", task["id"]))
    prose = PROSE_GAME.format(page=BOARD_PAGE, game=game_page) if page else PROSE_BOARD.format(page=BOARD_PAGE)
    return ASK.format(qa=os.path.join(ROOT, "skills", "qa", "references", "review-method.md"), id=task["id"], title=task["title"],
                      body=task["body"].strip(), outcome=(task["outcome"] or NO_OUTCOME).strip(),
                      checks="\n".join(lines) or NO_CHECKS, records=RECORDS.format(prose=prose, list="\n\n".join(items)) if items else "",
                      split=split, held=held, earlier=earlier, rules=rules, prose=prose, scale=SCALE, again=again,
                      game=GAME_PROSE.format(page=game_page, where=where, text=page) if page else "")


def parse(text: str, known: set[str]) -> dict:
    """The reviewer's answer, checked against the form. Raises ReviewFailed with what is wrong."""
    try: d = json.loads(text)
    except ValueError: raise ReviewFailed("the reviewer's answer is not JSON")
    if not isinstance(d, dict) or not isinstance(d.get("findings"), list) or not isinstance(d.get("earlier"), list) or not isinstance(d.get("summary"), str):
        raise ReviewFailed("the reviewer's answer lacks its summary, findings or earlier list")
    for f in d["findings"]:
        if not isinstance(f, dict) or f.get("severity") not in ("P0", "P1", "P2", "P3") or not str(f.get("title") or "").strip():
            raise ReviewFailed("a finding lacks a severity of P0 to P3 or a title")
    for e in d["earlier"]:
        if not isinstance(e, dict) or e.get("state") not in ("open", "resolved"): raise ReviewFailed("an earlier finding's state is not open or resolved")
    d["earlier"] = [e for e in d["earlier"] if e.get("id") in known]
    return d


def ask(folder: str, text: str, reviewer: str) -> tuple[str, dict | None]:
    """Run the reviewer on a folder, read-only, and return its answer and the tokens it reported using."""
    with tempfile.TemporaryDirectory(prefix="board-review-") as d:
        schema, out = os.path.join(d, "schema.json"), os.path.join(d, "answer.json")
        with open(schema, "w") as f: json.dump(SCHEMA, f)
        if reviewer == "neon":
            cmd = [os.environ.get("BOARD_NEON", "agy"), "--mode", "plan", "--output-format", "json", "--json-schema", schema, "--print=" + text]
        else:
            cmd = [os.environ.get("BOARD_CODEX", "codex"), "exec", "-C", folder, "-s", "read-only", "--ephemeral",
                   "--json", "--output-schema", schema, "-o", out, text]
        try: p = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=1800)
        except subprocess.TimeoutExpired as e:   # what it printed before it was stopped may carry the tokens it used
            said = e.stdout.decode("utf-8", "replace") if isinstance(e.stdout, bytes) else e.stdout
            raise ReviewFailed("the reviewer could not be run: %s" % e, _usage(reviewer, said))
        except OSError as e: raise ReviewFailed("the reviewer could not be run: %s" % e)
        usage = _usage(reviewer, p.stdout)
        if reviewer == "neon":
            try: answer = json.loads(p.stdout); answer = answer.get("structured_output") or answer.get("result") or answer
            except ValueError: raise ReviewFailed("the reviewer's output is not JSON: %s" % (p.stdout or p.stderr)[-300:], usage)
            return (answer if isinstance(answer, str) else json.dumps(answer)), usage
        if not os.path.exists(out): raise ReviewFailed("the reviewer wrote no answer (exit %s): %s" % (p.returncode, (p.stderr or p.stdout).strip()[-300:]), usage)
        with open(out) as f: return f.read(), usage


def _text(f: dict) -> str:
    where = (" (%s%s)" % (f["file"], ":%d" % f["line"] if f.get("line") else "")) if f.get("file") else ""
    return "%s%s\n\n%s" % (f["title"].strip(), where, (f.get("detail") or "").strip())


def review(store: Store, task_id: str) -> dict:
    """Review a task's pull request once, and put what follows from it on the board."""
    board = tasks.Board(store)
    owner = workspace.branch_task(board, tasks.get(store, task_id)["id"])
    task = tasks.get(store, owner["id"])
    if task["status"] != "review" or not task["pull_request"]:
        raise Refused("%s has no pull request waiting for review: it is %s" % (task["id"], task["status"]))
    code = locks.share(locks.CODE, locks.CODE_WAIT)
    if not code: raise Refused("the board's own checkout is being brought up to main; the review of %s waits for it" % task["id"])
    lock = locks.take(locks.task(task["id"]), task=task["id"], what="review")
    if not lock: code.release(); raise Refused("a session or a review is already on %s" % task["id"])
    task = tasks.get(store, task["id"])           # landing closes a merged task under this lock: look again now it is held
    if task["status"] != "review": lock.release(); code.release(); raise Refused("%s has no pull request waiting for review: it is %s" % (task["id"], task["status"]))
    reviewer = records.setting(store, "reviewer"); run_id = str(uuid.uuid4())
    try:
        folder = workspace.review_folder(store, board, task)
        n = rounds(store, task["id"]) + 1; first = n == 1
        text = prompt(store, task, first, folder); known = {f["id"] for f in still_open(store, task["id"])}
        lock.say(task=task["id"], what="review", run=run_id, role=reviewer, since=int(time.time()))
        with store.change("review.start", task["id"], run=run_id, reviewer=reviewer, round=n) as (cur, _):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, workspace) VALUES (%s, %s, 'review', %s, %s, %s, %s)",
                        (run_id, task["id"], reviewer, task["started_by"] or "george", now(), folder))
        commit = workspace.git(folder, "rev-parse", "HEAD")       # what exactly is being read: a later commit is not covered by this review
        usage = None
        try:
            said, usage = ask(folder, text, reviewer)
            answer = parse(said, known)
        except ReviewFailed as e:
            usage = usage or e.usage; spent = cost(store, reviewer, usage)
            with store.change("review.failed", task["id"], run=run_id, why=str(e)[:300], usage=usage) as (cur, _):
                cur.execute("UPDATE runs SET ended_at = %s, ended_as = 'badly', cost_usd = %s WHERE id = %s", (now(), spent, run_id))
            return {"task": task["id"], "round": n, "failed": str(e), "cost": spent}
        merge = _merged(store, task)              # GitHub asked now, after the reading: it may have merged meanwhile
        covered = True if merge is None else workspace.in_merge(       # what merged is fetched first: this folder may never have seen it
            folder, commit, workspace.merge_head(folder, task["pull_request"], merge.get("headRefOid") or None))
        out = _apply(store, task, run_id, n, answer, commit, merged=merge is not None, covered=covered, usage=usage, spent=cost(store, reviewer, usage))
        _comment(store, task, out, answer)
        return out
    finally:
        lock.release(); code.release()


def reviewed_commit(store: Store, task_id: str) -> str | None:
    """The commit a task's last completed review read."""
    e = store.one("SELECT details FROM events WHERE kind = 'review.done' AND task_id = %s ORDER BY id DESC LIMIT 1", task_id)
    return json.loads(e["details"]).get("commit") if e else None


def _merged(store: Store, task: dict) -> dict | None:
    """What GitHub says of a task's pull request once merged ({state, headRefOid}); None while it is open, or when
    GitHub can't be asked (landing checks again what merged before it closes the task)."""
    try: pr = json.loads(workspace.git(workspace.repo_of(store, task), "pr", "view", str(task["pull_request"]), "--json", "state,headRefOid", tool="gh"))
    except (workspace.GitFailed, Refused, ValueError): return None
    return pr if pr.get("state") == "MERGED" else None


def _apply(store: Store, task: dict, run_id: str, n: int, answer: dict, commit: str | None = None,
           merged: bool = False, covered: bool | None = True, usage: dict | None = None, spent: float | None = None) -> dict:
    """Record a review's answer. merged: the pull request has merged; covered: what was read is in what merged (or
    nothing has), None when that can't be told; usage and spent: the tokens the reviewer reported and what they cost. A finding is resolved only by a commit shown to be in what merged:
    one read past the merge is not, nor one that can't be checked."""
    limit = int(records.setting(store, "review_rounds")); first = n == 1
    out = {"task": task["id"], "round": n, "new": len(answer["findings"]), "fix_task": None, "follow_up": None, "stuck": False, "cost": spent}
    with store.change("review.done", task["id"], run=run_id, round=n, commit=commit, usage=usage) as (cur, d):
        resolved = [e["id"] for e in answer["earlier"] if e["state"] == "resolved"] if covered is True else []
        for i in resolved: cur.execute("UPDATE findings SET state = 'fixed' WHERE id = %s AND task_id = %s", (i, task["id"]))
        d["resolved"] = resolved
        d["earlier"] = [{"id": e["id"], "state": "resolved" if e["id"] in resolved else "open", "note": (e.get("note") or "").strip()[:600]}
                        for e in answer["earlier"]]                 # as the board took it: a reading past the merge resolves nothing
        if covered is False: d["not_merged"] = True
        if covered is None: d["not_known"] = True
        out.update(earlier=d["earlier"], not_merged=covered is False, not_known=covered is None, commit=commit)    # the comment says what the board took, not what was said
        for f in answer["findings"]:
            cur.execute("INSERT INTO findings (id, run_id, task_id, severity, text) VALUES (%s, %s, %s, %s, %s)",
                        (store.new_id(cur, "f", "findings"), run_id, task["id"], f["severity"], _text(f)))
        cur.execute("SELECT status FROM tasks WHERE id = %s", (task["id"],))
        closed = cur.fetchone()["status"] == "closed"
        if closed or merged:                       # merged: nothing goes back on this branch; landing closes it and takes what is open
            if closed:                             # closed while it was read: what it found goes where landing puts a merged task's
                from board import landing           # said to have merged only when GitHub says so
                out["follow_up"] = landing._left_open(store, cur, task, merged=merged)
            cur.execute("UPDATE runs SET ended_at = %s, ended_as = 'done', cost_usd = %s WHERE id = %s", (now(), spent, run_id))
            cur.execute("SELECT COUNT(*) AS n FROM findings WHERE task_id = %s AND state = 'open'", (task["id"],))
            out.update(merged=merged, closed=closed, still_open=cur.fetchone()["n"])
            out["sends_back"] = []; d.update(follow_up=out["follow_up"], fix_task=None, stuck=False, sends_back=[]); d.pop("by", None); d.pop("task", None)
            return out
        cur.execute("SELECT * FROM findings WHERE task_id = %s AND state = 'open' ORDER BY severity, id", (task["id"],))
        still = list(cur.fetchall())
        back = [f for f in still if f["severity"] in SENDS_BACK[first]]    # a P2 a later review leaves open stays open here: the next round reads it again, the merge's follow-up takes it
        def listed(fs): return "\n\n".join("%s (%s). %s" % (f["id"], f["severity"], f["text"]) for f in fs)
        if back and n >= limit:
            out["stuck"] = True
        elif back:
            out["fix_task"] = tasks._insert(store, cur, dict(d, by="review:" + run_id[:8]), title=("Fix review round %d of: %s" % (n, task["title"]))[:290],
                                    body="The review of %s (pull request %s, round %d) found these. Fix every one, on the same branch.\n\n%s\n\nDone when each finding is answered by its id: fixed, does not apply (and why), or held by a task split off from %s; and the checks pass."
                                    % (task["id"], task["pull_request"], n, listed(back), task["id"]),
                                    owner=task["owner"], origin="review", parent=task["id"], repo=task["repo"], wait_on_parent=False, needs=tasks.needs_of(task))
            cur.execute("UPDATE findings SET fix_task_id = %%s, answer = NULL, answer_note = NULL WHERE id IN (%s)" % ", ".join(["%s"] * len(back)),
                        (out["fix_task"], *[f["id"] for f in back]))
            tasks.inherit_mark(cur, out["fix_task"], task["id"])    # it starts as a fix of a task in review: the queue's head, worked out live
        cur.execute("UPDATE runs SET ended_at = %s, ended_as = 'done', cost_usd = %s WHERE id = %s", (now(), spent, run_id))
        out["sends_back"] = [f["id"] for f in back]
        d.update(fix_task=out["fix_task"], follow_up=out["follow_up"], stuck=out["stuck"], sends_back=out["sends_back"]); d.pop("by", None); d.pop("task", None)
    return out


def _comment(store: Store, task: dict, out: dict, answer: dict) -> None:
    """Post the review on the pull request, for whoever reads it there. A failure to post changes nothing."""
    lines = ["**Review round %d** (%s)" % (out["round"], records.setting(store, "reviewer")), "", answer["summary"].strip(), ""]
    for f in answer["findings"]: lines.append("- **%s** %s" % (f["severity"], _text(f).replace("\n\n", ": ", 1).replace("\n", " ")))
    said = {e["id"]: e["state"] for e in answer["earlier"]}
    for e in out.get("earlier", []):
        past = ("" if e["state"] != "open" or said.get(e["id"]) != "resolved" else
                " The reviewer read it as resolved, at a commit the merge did not take." if out.get("not_merged") else
                " The reviewer read it as resolved, at a commit not shown to be in what merged.")
        lines.append("- earlier finding %s: %s.%s %s" % (e["id"], e["state"], past, e["note"]))
    if out.get("not_merged"):
        lines += ["", "The commit this review read, %s, is not in what pull request %s merged, so it resolves nothing." % ((out.get("commit") or "(unknown)")[:10], task["pull_request"])]
    if out.get("not_known"):
        lines += ["", "Whether the commit this review read, %s, is in what pull request %s merged can't be told from here, so it resolves nothing." % ((out.get("commit") or "(unknown)")[:10], task["pull_request"])]
    if out["fix_task"]: lines += ["", "Sent back as task %s." % out["fix_task"]]
    elif out["stuck"]: lines += ["", "Still not clean after %d rounds. No further fix task is filed; George decides." % out["round"]]
    elif out.get("follow_up"): lines += ["", "The task was closed with findings still open; they are filed as task %s." % out["follow_up"]]
    elif out.get("merged") and out.get("still_open"):
        lines += ["", "This pull request has merged, so nothing goes back on its branch. The findings still open go to one follow-up task as the task closes."]
    elif out.get("merged") or out.get("closed"): lines += ["", "Nothing is left open."]
    else: lines += ["", "Nothing holds this pull request."]
    try: workspace.git(workspace.repo_of(store, task), "pr", "comment", str(task["pull_request"]), "--body", "\n".join(lines), tool="gh")
    except (workspace.GitFailed, Refused): pass


def begin(store: Store, task_id: str) -> None:
    """Start a task's review as its own background unit, so the runner that finished the work can end."""
    mode = os.environ.get("BOARD_REVIEWS", "unit")
    if mode == "off": return
    if mode == "inline": review(store, task_id); return
    keep = [k for k in os.environ if k.startswith("BOARD_") and k not in ("BOARD_RUN", "BOARD_TASK", "BOARD_RUN_DIR")] + ["PATH"]
    subprocess.run(["systemd-run", "--user", "--collect", "--quiet", "--unit", "board-review-%s-%d" % (task_id, int(time.time())),
                    "--working-directory", ROOT, *["--setenv=%s=%s" % (k, os.environ[k]) for k in keep if k in os.environ],
                    sys.executable, "-m", "board.cli", "review", task_id], capture_output=True)
