"""The PoE2 ledgers as records: one record a row. A ledger's page, Docs/Reference/PoE2/<ledger>-ledger.md in the game,
is written from its records by the batch and never edited by hand, so two tasks that each add an entry never clash
on the text or on a number. Decision record 0026. Spec: docs/reference/specs/ledgers.md."""
from __future__ import annotations

import contextlib, re

from board import records, tasks
from board.store import Refused, Store, now

FOLDER = "Docs/Reference/PoE2/"
SUFFIX = "-ledger.md"
ID = r"[A-Z][A-Z0-9]{0,3}-(?:[0-9a-z]{4}-[0-9]+|[0-9]+[a-z]*)"   # a new entry's name (R-qcnn-1, R-2abc-1), or a line written by hand (R-001i)
ROW_ID = re.compile(r"^\|\s*(%s)\b([^|]*)\|" % ID)              # a table row whose first cell starts with its line's id, and may name more
ITEM_ID = re.compile(r"^[-*] \*\*(%s)\b(.*?)\*\*" % ID)          # a list item that does, in its bold
IDS = re.compile(r"\b(%s)\b" % ID)
WAIT = 30                                                         # seconds an add waits for another add to the same ledger
ITEM = re.compile(r"^(?:[-*+]|[0-9]+\.) ")
NAME = re.compile(r"^[A-Z][A-Z0-9]{0,3}-[0-9A-Za-z.-]+$")
LEDGERS = re.compile(r"^([a-z][a-z0-9-]*:[A-Z]{1,4})( [a-z][a-z0-9-]*:[A-Z]{1,4})*$")


def ledgers(store: Store) -> dict[str, str]:
    """Each ledger, by its name, with the letters its new entries' names start with: the setting 'ledgers'."""
    return dict(x.split(":") for x in records.setting(store, "ledgers").split())


def path(ledger: str) -> str:
    return FOLDER + ledger + SUFFIX


def _ledger(store: Store, ledger: str) -> str:
    if ledger not in ledgers(store):
        raise Refused("%r is not a ledger. The ledgers are: %s" % (ledger, ", ".join(sorted(ledgers(store)))))
    return ledger


def blocks(text: str) -> list[tuple[str | None, str]]:
    """A ledger's page cut into its rows, in order, each with the id it starts with, or None. A row is a table's row,
    a list item with what is indented under it, or a run of other text; the blank lines after one go with it. Put
    back together they are the page, to the byte."""
    out: list[list] = []; kind = None
    for line in text.splitlines(keepends=True):
        blank = not line.strip()
        if out and blank: out[-1][1] += line; continue
        if line.startswith("|"): new, k = True, "row"
        elif ITEM.match(line): new, k = True, "item"
        elif kind == "item" and line[:1] in (" ", "\t") and not out[-1][1].endswith("\n\n"): new, k = False, "item"
        else: new, k = kind != "text", "text"
        if new or not out:
            m = ROW_ID.match(line) if k == "row" else ITEM_ID.match(line) if k == "item" else None
            out.append([m.group(1) if m else None, line])
        else: out[-1][1] += line
        kind = k
    return [(n, t) for n, t in out]


def ids(text: str) -> list[str]:
    """Every id a row names as its own: those in a table row's first cell, or a list item's bold, from the first on.
    A row that closes several lines at once (| R-679, R-043 | ...) is one row, found by each."""
    m = ROW_ID.match(text) or ITEM_ID.match(text)
    return [m.group(1)] + IDS.findall(m.group(2)) if m else []


@contextlib.contextmanager
def held(store: Store, ledger: str):
    """Hold a ledger while one session imports it or adds to it: a named lock of the store's server, so two adds from
    different connections take their places one after the other and never the same one."""
    key = "board.%s.ledger.%s" % (store.database, ledger)
    cur = store.conn.cursor()
    try:
        cur.execute("SELECT GET_LOCK(%s, %s) AS got", (key, WAIT))
        got = (cur.fetchone() or {}).get("got")
        store.conn.rollback()                      # what is read next is read after the add before this one committed
        if got != 1: raise Refused("the %s ledger is being added to by another session; run it again" % ledger)
        try: yield
        finally:
            cur.execute("SELECT RELEASE_LOCK(%s)", (key,)); store.conn.rollback()
    finally:
        cur.close()


def imported(store: Store, ledger: str) -> bool:
    return bool(store.one("SELECT 1 AS x FROM ledger_entries WHERE ledger = %s LIMIT 1", ledger))


def import_page(store: Store, ledger: str, text: str) -> int:
    """Make a ledger's records from its page as it was written by hand: one record a row, each keeping its id. A page
    the board wrote already loses its head first. Done once: a ledger with records is never imported again."""
    from board import export
    if imported(store, ledger): raise Refused("the %s ledger is records already" % ledger)
    text = export.without_ledger_head(text)
    rows = blocks(text)
    with store.change("ledger.import", ledger=ledger, rows=len(rows)) as (cur, _):
        cur.executemany("INSERT INTO ledger_entries (ledger, place, name, text, added_at) VALUES (%s, %s, %s, %s, %s)",
                        [(ledger, i + 1, n, t, now()) for i, (n, t) in enumerate(rows)])
    return len(rows)


def ensure(store: Store, ledger: str, read) -> None:
    """Import a ledger the first time it is needed, from its page as read(path) gives it (None: no page yet)."""
    if imported(store, ledger): return
    with held(store, ledger): _ensure(store, ledger, read)


def _ensure(store: Store, ledger: str, read) -> None:
    if imported(store, ledger): return
    text = read(path(ledger))
    if text and text.strip(): import_page(store, ledger, text)


def _from_main(store: Store):
    """A reader of the game's main, which brings the board's copy of the game up to main only when it first reads, so
    an add that needs nothing of main never waits on the checkout."""
    import os
    from board import workspace
    folder = []
    def read(rel):
        if not folder: folder.append(workspace.game_main(store))
        try:
            with open(os.path.join(folder[0], rel), encoding="utf-8") as f: return f.read()
        except OSError: return None
    return read


def names(store: Store, ledger: str) -> set[str]:
    """Every id a line of the ledger has: an imported row's, each of them where it names several, and a new entry's."""
    out = set()
    for r in store.all("SELECT name, text, task_id FROM ledger_entries WHERE ledger = %s AND name IS NOT NULL", ledger):
        out.add(r["name"])
        if r["task_id"] is None: out.update(ids(r["text"]))
    return out


def add(store: Store, ledger: str, kind: str, text: str, task_id: str, about: str | None = None, read=None) -> str:
    """Add an entry for a task. The entry belongs to the task whose branch the task works on (its own, or for a
    review's fixes the task reviewed), since that is the pull request that lands it. A new entry is named
    <letters>-<that task's id>-<n>, n counting its entries in this ledger from 1; one about an earlier line names that
    line instead and carries its id. Returns the name."""
    _ledger(store, ledger)
    t = tasks.get(store, task_id)
    if t["status"] == "closed": raise Refused("%s is closed: an entry belongs to a task still being worked" % t["id"])
    owner = tasks.get(store, tasks.Board(store).branch_owner(t["id"]))
    if owner["status"] == "closed": raise Refused("%s, whose branch %s works on, is closed" % (owner["id"], t["id"]))
    kind = " ".join((kind or "").split()); text = " ".join((text or "").split())
    if not kind or len(kind) > 40: raise Refused("an entry has a kind (--kind) of a few words, such as bug, read PoE2 or closed")
    tasks._text("the entry's text (--text)", text)
    read = read or _from_main(store)
    if about is not None: about = about.strip()
    page = []                                      # main's page, read before the ledger is held: reading it may wait on
    if not imported(store, ledger) or (about is not None and about not in names(store, ledger)):    # the game's checkout,
        page.append(read(path(ledger)))           # and an add that holds the ledger meanwhile would keep every other add waiting
    with held(store, ledger):
        _ensure(store, ledger, lambda _: page[0] if page else None)                       # imported already: nothing read
        if about is not None and about not in names(store, ledger):
            if page and about in IDS.findall(page[0] or ""): _reconcile(store, ledger, page[0])    # a line landed on main since
            if about not in names(store, ledger): raise Refused("the %s ledger has no line %s to be about" % (ledger, about))
        return _add(store, ledger, kind, text, t, owner, about)


def _add(store: Store, ledger: str, kind: str, text: str, t: dict, owner: dict, about: str | None) -> str:
    with store.change("ledger.add", t["id"], ledger=ledger, about=about, entry_of=owner["id"]) as (cur, d):
        cur.execute("SELECT COALESCE(MAX(place), 0) AS n FROM ledger_entries WHERE ledger = %s", (ledger,))
        place = cur.fetchone()["n"] + 1
        name = None
        if about is None:
            cur.execute("SELECT COUNT(*) AS n FROM ledger_entries WHERE ledger = %s AND task_id = %s AND name IS NOT NULL", (ledger, owner["id"]))
            name = "%s-%s-%d" % (ledgers(store)[ledger], owner["id"].split("-", 1)[-1], cur.fetchone()["n"] + 1)
        cur.execute("INSERT INTO ledger_entries (ledger, place, name, about, kind, text, task_id, added_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (ledger, place, name, about, kind, text, owner["id"], now()))
        d["entry"] = name or about
    return name or about


def reconcile(store: Store, ledger: str, text: str | None) -> bool:
    """Bring an imported ledger's rows up to its page on main where main's page is still written by hand and says
    something else: a batch built before the ledger was records (or any change outside the board) landed after it was
    imported. The page's rows replace the imported ones, and the tasks' entries keep their order after them. Returns
    whether it changed anything."""
    with held(store, ledger): return _reconcile(store, ledger, text)


def _reconcile(store: Store, ledger: str, text: str | None) -> bool:
    from board import export
    if not text or not text.strip() or text.startswith(export.LEDGER_HEADER) or not imported(store, ledger): return False
    rows = store.all("SELECT * FROM ledger_entries WHERE ledger = %s ORDER BY place", ledger)
    if "".join(r["text"] for r in rows if r["task_id"] is None) == text: return False
    new = blocks(text); kept = [r for r in rows if r["task_id"] is not None]
    with store.change("ledger.reimport", ledger=ledger, rows=len(new), was=len(rows) - len(kept)) as (cur, _):
        cur.execute("DELETE FROM ledger_entries WHERE ledger = %s", (ledger,))
        cur.executemany("INSERT INTO ledger_entries (ledger, place, name, text, added_at) VALUES (%s, %s, %s, %s, %s)",
                        [(ledger, i + 1, n, t, now()) for i, (n, t) in enumerate(new)])
        cur.executemany("INSERT INTO ledger_entries (ledger, place, name, about, kind, text, task_id, added_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                        [(ledger, len(new) + i + 1, r["name"], r["about"], r["kind"], r["text"], r["task_id"], r["added_at"]) for i, r in enumerate(kept)])
    return True


def entries(store: Store, ledger: str, extra: list[str] | None = None) -> list[dict]:
    """A ledger's rows as its page shows them: every imported row, and the entries of tasks that are closed or in
    extra (a batch's own members), in order."""
    rows = store.all("SELECT e.*, t.title, t.status FROM ledger_entries e LEFT JOIN tasks t ON t.id = e.task_id "
                     "WHERE e.ledger = %s ORDER BY e.place", ledger)
    return [r for r in rows if r["task_id"] is None or r["status"] == "closed" or r["task_id"] in (extra or [])]


def pages(store: Store, read, extra: list[str] | None = None) -> dict[str, str]:
    """Every ledger's page, importing any ledger not yet records from its page as read(path) gives it, and bringing
    one whose page there is still hand-written and has changed since up to it."""
    from board import export
    out = {}
    for ledger, letters in ledgers(store).items():
        ensure(store, ledger, read)
        reconcile(store, ledger, read(path(ledger)))
        if imported(store, ledger): out[path(ledger)] = export.ledger_page(ledger, letters, entries(store, ledger, extra))
    return out


def edited(changed: list[str], store: Store) -> list[str]:
    """Which of these changed paths are ledgers' pages, which no task edits by hand."""
    mine = {path(x) for x in ledgers(store)}
    return [p for p in changed if p in mine]
