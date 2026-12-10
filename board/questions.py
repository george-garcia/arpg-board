"""Questions to George: the rules a question must meet, asking, and answering. Spec: docs/reference/specs/questions.md.

George reads a question on its own, with none of the session's context, and decides from it alone. He asked
(4 Dec 2026) that every question be "clear, descriptive, uses plain english, tells us what came from poe2 and what
didn't, why, and what its recommendation is".
"""
from __future__ import annotations

import re

from board import rules, tasks
from board.store import Refused, Store, actor, now

SECTIONS = ["The problem", "The choices", "Copied from PoE2 or not", "My recommendation",
            "If you change your mind later", "What waits"]
TAGS = ("PoE2:", "Our own design", "Not checked", "PoE2 doesn't answer this")
RULE = re.compile(r"\br-[2-9a-hjkmnp-z]{4}\b")       # a rule record's id, as a References line names one
ID = re.compile(r"\b(?:[tqpr]-[2-9a-hjkmnp-z]{4}|d-\d+|(?:rpg|as|ar)-[a-z0-9]{3,6})\b")
PATH = re.compile(r"(?<![\w.-])[\w.-]*/[\w./-]*\.\w{1,6}\b|\b[\w-]+\.(?:cs|py|md|toml|json|sh|asset|unity|hlsl|yaml)\b")
CURLY = chr(8217)                                  # a typographic apostrophe, read as a plain one

TEMPLATE = """\
The problem. <what the work is for, and why it stopped here, in two or three sentences>
The choices.
- <Short name>: <what it does; what George would notice in play, in cost or in time>
- <Short name>: <...>
Copied from PoE2 or not.
- PoE2: <what PoE2 does> (read from <file>, build <n>)
- Our own design: <what, and why not PoE2>
- Not checked: <what could not be checked>
My recommendation. <which choice>, because <reasons>.
If you change your mind later. <what would need redoing, or "nothing">
What waits. <the work that stops until George answers>
References: <task ids, files, commands>
"""

# How a proposal a question put to George stands now, as the page, board show and the next session's first message say it.
STANDING_WAITING = "waiting for George"
STANDING_ON_LANDING = "accepted by George, in force when its task lands"
STANDING = {"waiting": STANDING_WAITING, "on landing": STANDING_ON_LANDING, "in force": "in force", "dropped": "dropped", "retired": "retired"}

# The question rule about proposals, as board ask --rules prints it.
PROPOSALS_RULE = """\
A question may put proposals waiting for George to him with --proposal <rule>, and must put each its References line \
names: his answer accepts, refuses or leaves each."""


def broken_rules(title: str, body: str) -> list[str]:
    """Every question rule this title and body break, one line each. Empty when the question may be asked."""
    out = []
    title = title.strip(); body = body.strip()
    if not title.endswith("?") or title.count("?") != 1:
        out.append("rule 1: the title must be one question ending in '?'")
    if ID.search(title) or "`" in title or PATH.search(title):
        out.append("rule 1: no task ids, file paths or code in the title")
    lines = body.replace(CURLY, "'").splitlines()
    refs = [i for i, l in enumerate(lines) if l.strip().startswith("References:")]
    if len(refs) > 1 or (refs and refs[0] != len(lines) - 1):
        out.append("rule 3: one References line, and it must be the last line")
    main = lines[:refs[0]] if refs else lines
    text = "\n".join(main)

    def head(line, name):
        return re.sub(r"^[#*\s]+", "", line).lower().startswith(name.lower())
    pos = []
    for name in SECTIONS:
        at = [i for i, l in enumerate(main) if head(l, name)]
        if not at: out.append("rule 2: the section '%s' is missing" % name)
        pos.append(at[0] if at else None)
    found = [p for p in pos if p is not None]
    if found != sorted(found):
        out.append("rule 2: the sections are out of order: " + ", ".join(SECTIONS))

    def section(k):
        if pos[k] is None: return ""
        nxt = [p for p in pos[k + 1:] if p is not None]
        return "\n".join(main[pos[k]:(nxt[0] if nxt else len(main))])
    if len([l for l in section(1).splitlines() if l.strip().startswith("- ")]) < 2:
        out.append("rule 2: 'The choices' needs at least two options, each on its own '- ' line")
    if not any(t in section(2) for t in TAGS):
        out.append("rule 2: 'Copied from PoE2 or not' must tag its facts 'PoE2:', 'Our own design:' or 'Not checked:', "
                   "or say 'PoE2 doesn't answer this'")
    if ID.search(text) or "`" in text or PATH.search(text):
        out.append("rule 3: task ids, file paths and code go only on the last 'References:' line")
    words = len(text.split())
    if words < 120: out.append("rule 5: %d words is too thin to decide from (aim for 150 to 400)" % words)
    if words > 500: out.append("rule 5: %d words is too big for one question: split it" % words)
    return out


PROPOSALS_ROOM = 1000                              # the questions table's room for the ids it puts to George


def _waiting(r: dict) -> bool:
    """A proposal George has neither accepted nor refused: his answer to a question can decide it."""
    return r["status"] == "proposed" and r["accepted_at"] is None


def _put(store: Store, ids: list[str]) -> list[dict]:
    return [rules.get(store, i) for i in ids]


def put_to_george(store: Store, body: str, proposals: list[str]) -> list[str]:
    """Every rule about proposals this question breaks (rule 6), one line each: each proposal it puts to George must be
    one waiting for him, and every proposal waiting for him that its References line names must be one it puts to him,
    so that his answer decides it. Empty when it may be asked."""
    out, named = [], []
    for i in proposals:
        r = store.one("SELECT * FROM rules WHERE id = %s", i)
        if not r: out.append("rule 6: there is no rule %s to put to George" % i)
        elif not _waiting(r):
            out.append("rule 6: %s is not waiting for George: it is %s" % (i, "accepted already" if r["status"] == "proposed" else r["status"]))
    if len(" ".join(proposals)) > PROPOSALS_ROOM: out.append("rule 6: %d proposals are too many for one question: split it" % len(proposals))
    refs = [l for l in body.replace(CURLY, "'").splitlines() if l.strip().startswith("References:")]
    for i in dict.fromkeys(RULE.findall(refs[-1] if refs else "")):
        r = store.one("SELECT * FROM rules WHERE id = %s", i)
        if r and _waiting(r) and i not in proposals: named.append(i)
    if named:
        out.append("rule 6: the References line names %s, waiting for George: put each to him with --proposal, and his "
                   "answer accepts, refuses or leaves it" % ", ".join(named))
    return out


def ask(store: Store, task_id: str | None, title: str, body: str, proposals: list[str] | None = None) -> str:
    """File a question to George and hold the task. Refuses a question that breaks the rules, saying which. The
    proposals it puts to him are those his answer decides (answer)."""
    t = tasks.get(store, tasks._session_task(task_id))
    proposals = _ids(proposals)
    broken = broken_rules(title or "", body or "") + put_to_george(store, body or "", proposals)
    if broken:
        raise Refused("the question breaks George's question rules:\n  " + "\n  ".join(broken)
                      + "\nRewrite it and ask again. The template:\n\n" + TEMPLATE)
    if t["status"] not in ("open", "running", "asking"):
        raise Refused("%s is %s: a question can hold only a task that is open or running" % (t["id"], t["status"]))
    with store.change("question.ask", t["id"], title=title.strip()) as (cur, d):
        qid = store.new_id(cur, "q", "questions")
        cur.execute("INSERT INTO questions (id, task_id, title, body, proposals, asked_by, asked_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (qid, t["id"], title.strip(), body.strip(), " ".join(proposals) or None, actor(), now()))
        cur.execute("UPDATE tasks SET status = 'asking', flag = NULL WHERE id = %s", (t["id"],))
        tasks._declare(cur, t["id"], "asking")
        d["question"] = qid
        if proposals: d["proposals"] = proposals
    return qid


def proposals_of(store: Store, q: dict) -> list[dict]:
    """The proposals a question puts to George, as the store holds them now, in the order it named them."""
    return _put(store, (q.get("proposals") or "").split())


def standing(r: dict) -> str:
    """How a proposal a question put to George stands now, in the words of STANDING."""
    if r["status"] == "proposed": return STANDING["waiting"] if r["accepted_at"] is None else STANDING["on landing"]
    return STANDING[r["status"]]


def _ids(given) -> list[str]:
    """Rule ids given once each or together ("r-a,r-b"), in order, each once."""
    return list(dict.fromkeys(p for g in given or [] for p in re.split(r"[,\s]+", g) if p))


def answer(store: Store, question_id: str, text: str, accept: list[str] = (), refuse: list[str] = (),
           leave: list[str] = ()) -> dict:
    """Store George's answer on the question and let its task be started again. Starts nothing itself: the task goes
    to the queue's head when George's queue mark is on it or standing orders that are not off cover it (Board.queue);
    otherwise it waits for him to start it.

    The answer decides every proposal the question puts to him that is still waiting: accepted, refused or left
    waiting, each named in one of accept, refuse and leave, or 'all' in one of them for every one not named in
    another. One left undecided refuses the answer, and nothing is written. The accepts, the refusals and the answer
    are one change, all or none (rules.decide); one he decided elsewhere meanwhile is left as it is. Returns the task,
    and what was decided: {"task", "in force", "on landing", "refused", "left", "notes", "decided before"}."""
    q = store.one("SELECT * FROM questions WHERE id = %s", question_id)
    if not q: raise Refused("there is no question %s" % question_id)
    if q["state"] == "answered": raise Refused("%s is already answered" % question_id)
    text = tasks._text("the answer", text)
    put = proposals_of(store, q); named = [r["id"] for r in put]
    waiting = [r["id"] for r in put if _waiting(r)]
    picks = {"accept": _ids(accept), "refuse": _ids(refuse), "leave": _ids(leave)}
    alls = [k for k, ids in picks.items() if "all" in ids]
    if len(alls) > 1: raise Refused("'all' goes in one of --accept, --refuse and --leave, not %s" % " and ".join(alls))
    chosen: dict[str, str] = {}
    for k, ids in picks.items():
        for i in ids:
            if i == "all": continue
            if i not in named:
                raise Refused("%s is not a proposal %s puts to you%s" % (i, question_id, ": it puts " + ", ".join(named) if named else ""))
            if i in chosen: raise Refused("%s is given twice: to %s and to %s" % (i, chosen[i], k))
            chosen[i] = k
    if alls:
        for i in waiting: chosen.setdefault(i, alls[0])
    undecided = [i for i in waiting if i not in chosen]
    if undecided:
        raise Refused("%s puts %s to you: accept, refuse or leave each (--accept, --refuse, --leave; 'all' for every one). "
                      "To reword one, accept it in your words on the Rules page first" % (question_id, ", ".join(undecided)))

    def write(cur, d):
        cur.execute("UPDATE questions SET state = 'answered', answer = %s, answered_at = %s WHERE id = %s AND state = 'open'",
                    (text, now(), question_id))
        if cur.rowcount != 1: raise Refused("%s is already answered" % question_id)
        d["question"] = question_id
        cur.execute("SELECT COUNT(*) AS n FROM questions WHERE task_id = %s AND state = 'open'", (q["task_id"],))
        if cur.fetchone()["n"] == 0:
            cur.execute("UPDATE tasks SET status = 'open' WHERE id = %s AND status = 'asking'", (q["task_id"],))
    left = [i for i in waiting if chosen[i] == "leave"]
    out = {"task": q["task_id"], "in force": [], "on landing": [], "refused": [], "left": left, "notes": [],
           "decided before": [i for i in chosen if i not in waiting]}
    yes, no = [i for i in waiting if chosen[i] == "accept"], [i for i in waiting if chosen[i] == "refuse"]
    if not (yes or no):                              # nothing for the rules to do: the rules' lock is not needed
        with store.change("question.answer", q["task_id"]) as (cur, d): write(cur, d)
        return out
    got = rules.decide(store, yes, no, "question.answer", q["task_id"], write)
    for k in ("in force", "on landing", "refused", "notes"): out[k] = got[k]
    out["decided before"] += got["decided before"]
    return out


def of_task(store: Store, task_id: str) -> list[dict]:
    return store.all("SELECT * FROM questions WHERE task_id = %s ORDER BY asked_at, id", task_id)


def open_ones(store: Store) -> list[dict]:
    return store.all("SELECT q.*, t.title AS task_title FROM questions q JOIN tasks t ON t.id = q.task_id "
                     "WHERE q.state = 'open' ORDER BY q.asked_at, q.id")
