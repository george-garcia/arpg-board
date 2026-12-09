"""Balance log entries: one record for each change to a balance number or to a maths page, written into the game's
Docs/BalanceLog/ by the batch, never edited by hand. Decision record 0026. Spec: docs/reference/specs/balance.md."""
from __future__ import annotations

import datetime, os, re

from board import tasks
from board.store import Refused, Store, now

FOLDER = "Docs/BalanceLog/"
HEADER = ("<!-- Written by the board from its balance log entries (decision record 0026). Don't edit this file: an entry is "
          "added or rewritten with board balance, and the next batch writes it here. -->")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
HEADING = re.compile(r"^# (BL-[a-z0-9-]+): (.+) \((\d{1,2} [A-Z][a-z]{2} \d{4})\)$")


def get(store: Store, code: str) -> dict:
    e = store.one("SELECT * FROM balance_entries WHERE code = %s OR id = %s", code, code)
    if not e: raise Refused("there is no balance log entry %s" % code)
    return e


def _slug(slug: str) -> str:
    slug = (slug or "").strip()
    if not SLUG.match(slug) or len(slug) > 80: raise Refused("an entry's slug is a few lower-case words joined by hyphens, like freeze-chance-counted-once, not %r" % slug)
    return slug


def _code(cur, task_id: str | None, own: str) -> str:
    """BL-<task id>, BL-<task id>-2 for its second entry, and so on; an entry of no task is named by its own id."""
    stem = "BL-" + (task_id[2:] if task_id and task_id.startswith("t-") else task_id or own[2:])
    for n in range(1, 100):
        code = stem if n == 1 else "%s-%d" % (stem, n)
        cur.execute("SELECT 1 FROM balance_entries WHERE code = %s", (code,))
        if not cur.fetchone(): return code
    raise Refused("%s has too many balance log entries" % stem)


def add(store: Store, title: str, body: str, slug: str, task_id: str | None = None, on: datetime.date | None = None) -> str:
    """A new entry, dated today unless on is given. Returns its code."""
    tasks._text("the entry's title (--title)", title); tasks._text("the entry's body (--body or --body-file)", body)
    if "\n" in title.strip(): raise Refused("an entry's title is one line")
    slug = _slug(slug)
    if task_id: tasks.get(store, task_id)
    with store.change("balance.add", task_id=task_id) as (cur, d):
        eid = store.new_id(cur, "b", "balance_entries"); code = _code(cur, task_id, eid)
        cur.execute("INSERT INTO balance_entries (id, code, slug, title, entry_date, body, task_id, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (eid, code, slug, title.strip(), on or now().date(), body.strip() + "\n", task_id, now()))
        d.update(entry=eid, code=code)
    return code


def rewrite(store: Store, code: str, title: str | None = None, body: str | None = None, by_task: str | None = None) -> None:
    """Change an entry's title or body. A session changes only its own task's entries, and only before its task lands."""
    e = get(store, code)
    if by_task is not None:
        if e["task_id"] != by_task: raise Refused("%s belongs to %s; a session rewrites only its own task's entries" % (e["code"], e["task_id"] or "George"))
        if tasks.get(store, by_task)["status"] == "closed": raise Refused("%s has landed; its entry is history now. Add a new one" % by_task)
    if title is not None:
        tasks._text("the entry's title (--title)", title)
        if "\n" in title.strip(): raise Refused("an entry's title is one line")
    if body is not None: tasks._text("the entry's body (--body or --body-file)", body)
    if title is None and body is None: raise Refused("give a new --title, a new body, or both")
    with store.change("balance.rewrite", task_id=e["task_id"], entry=e["id"], code=e["code"]) as (cur, d):
        cur.execute("UPDATE balance_entries SET title = COALESCE(%s, title), body = COALESCE(%s, body) WHERE id = %s",
                    (title.strip() if title is not None else None, body.strip() + "\n" if body is not None else None, e["id"]))


def entries(store: Store, extra: list[str] | None = None) -> list[dict]:
    """The entries the game's main is to hold: George's own, those of tasks closed, and those of the tasks in extra (a
    batch's own). Newest first."""
    extra = list(extra or [])
    rows = store.all("SELECT e.*, t.status AS task_status FROM balance_entries e LEFT JOIN tasks t ON t.id = e.task_id "
                     "ORDER BY e.entry_date DESC, e.created_at DESC, e.code")
    return [e for e in rows if not e["task_id"] or e["task_status"] == "closed" or e["task_id"] in extra]


def name(e: dict) -> str:
    return "%s-%s.md" % (e["code"], e["slug"])


def day(d: datetime.date) -> str:
    return "%d %s" % (d.day, d.strftime("%b %Y"))


def text(e: dict) -> str:
    return "# %s: %s (%s)\n\n%s" % (e["code"], e["title"], day(e["entry_date"]), e["body"].rstrip("\n") + "\n")


def files(store: Store, extra: list[str] | None = None) -> dict[str, str] | None:
    """Every file of Docs/BalanceLog/: one per entry and an index. None while the store holds no entry, so a store not
    yet given the folder's own entries never empties it."""
    es = entries(store, extra)
    if not store.one("SELECT 1 AS x FROM balance_entries"): return None
    out = {FOLDER + name(e): text(e) for e in es}
    index = [HEADER, "", "# The balance log", "",
             "One entry for each change to a balance number or to a maths page (`Docs/CombatMaths.md`, `Docs/ItemMaths.md`, "
             "`Docs/SkillMaths.md`), a records-only change included. Each is named for the task that made it, and cited by its "
             "code (`BL-<task>`). Entries BL-001 to BL-061 are the closed `Docs/BalanceLog.md`. Newest first:", ""]
    index += ["- [%s](%s) %s: %s" % (e["code"], name(e), day(e["entry_date"]), e["title"]) for e in es]
    out[FOLDER + "README.md"] = "\n".join(index) + "\n"
    return out


def load_folder(store: Store, folder: str) -> list[str]:
    """Bring the entries the game's Docs/BalanceLog/ holds as files into the store, in one change, each as it is
    written: its code, title, date and body. An entry already in the store is refused. Returns the codes."""
    found = []
    for fn in sorted(os.listdir(folder)):
        if not (fn.startswith("BL-") and fn.endswith(".md")): continue
        with open(os.path.join(folder, fn), encoding="utf-8") as f: head, _, body = f.read().partition("\n\n")
        m = HEADING.match(head.strip())
        if not m or not fn.startswith(m.group(1) + "-"): raise Refused("%s does not start with a heading # BL-<code>: <title> (<date>) that its name begins with" % fn)
        found.append((m.group(1), _slug(fn[len(m.group(1)) + 1:-3]), m.group(2), datetime.datetime.strptime(m.group(3), "%d %b %Y").date(), body))
    if not found: raise Refused("%s holds no BL-*.md entry" % folder)
    for code, *_ in found:
        if store.one("SELECT 1 AS x FROM balance_entries WHERE code = %s", code): raise Refused("%s is in the store already" % code)
    with store.change("balance.import", folder=folder, entries=len(found)) as (cur, d):
        for code, slug, title, on, body in found:
            eid = store.new_id(cur, "b", "balance_entries")
            cur.execute("INSERT INTO balance_entries (id, code, slug, title, entry_date, body, task_id, created_at) VALUES (%s, %s, %s, %s, %s, %s, NULL, %s)",
                        (eid, code, slug, title, on, body.strip() + "\n", now()))
    return [c for c, *_ in found]
