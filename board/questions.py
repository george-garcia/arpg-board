"""Questions to George: the rules a question must meet, asking, and answering. Spec: docs/reference/specs/questions.md.

George reads a question on its own, with none of the session's context, and decides from it alone. He asked
(4 Dec 2026) that every question be "clear, descriptive, uses plain english, tells us what came from poe2 and what
didn't, why, and what its recommendation is".
"""
from __future__ import annotations

import re

from board import tasks
from board.store import Refused, Store, actor, now

SECTIONS = ["The problem", "The choices", "Copied from PoE2 or not", "My recommendation",
            "If you change your mind later", "What waits"]
TAGS = ("PoE2:", "Our own design", "Not checked", "PoE2 doesn't answer this")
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


def ask(store: Store, task_id: str | None, title: str, body: str) -> str:
    """File a question to George and hold the task. Refuses a question that breaks the rules, saying which."""
    t = tasks.get(store, tasks._session_task(task_id))
    broken = broken_rules(title or "", body or "")
    if broken:
        raise Refused("the question breaks George's question rules:\n  " + "\n  ".join(broken)
                      + "\nRewrite it and ask again. The template:\n\n" + TEMPLATE)
    if t["status"] not in ("open", "running", "asking"):
        raise Refused("%s is %s: a question can hold only a task that is open or running" % (t["id"], t["status"]))
    with store.change("question.ask", t["id"], title=title.strip()) as (cur, d):
        qid = store.new_id(cur, "q", "questions")
        cur.execute("INSERT INTO questions (id, task_id, title, body, asked_by, asked_at) VALUES (%s, %s, %s, %s, %s, %s)",
                    (qid, t["id"], title.strip(), body.strip(), actor(), now()))
        cur.execute("UPDATE tasks SET status = 'asking', flag = NULL WHERE id = %s", (t["id"],))
        tasks._declare(cur, t["id"], "asking")
        d["question"] = qid
    return qid


def answer(store: Store, question_id: str, text: str) -> str:
    """Store George's answer on the question and let its task be started again. Starts nothing itself: the task goes
    to the queue's head when George's queue mark is on it or standing orders that are not off cover it (Board.queue);
    otherwise it waits for him to start it."""
    q = store.one("SELECT * FROM questions WHERE id = %s", question_id)
    if not q: raise Refused("there is no question %s" % question_id)
    if q["state"] == "answered": raise Refused("%s is already answered" % question_id)
    text = tasks._text("the answer", text)
    with store.change("question.answer", q["task_id"], question=question_id) as (cur, d):
        cur.execute("UPDATE questions SET state = 'answered', answer = %s, answered_at = %s WHERE id = %s", (text, now(), question_id))
        cur.execute("SELECT COUNT(*) AS n FROM questions WHERE task_id = %s AND state = 'open'", (q["task_id"],))
        if cur.fetchone()["n"] == 0:
            cur.execute("UPDATE tasks SET status = 'open' WHERE id = %s AND status = 'asking'", (q["task_id"],))
    return q["task_id"]


def of_task(store: Store, task_id: str) -> list[dict]:
    return store.all("SELECT * FROM questions WHERE task_id = %s ORDER BY asked_at, id", task_id)


def open_ones(store: Store) -> list[dict]:
    return store.all("SELECT q.*, t.title AS task_title FROM questions q JOIN tasks t ON t.id = q.task_id "
                     "WHERE q.state = 'open' ORDER BY q.asked_at, q.id")
