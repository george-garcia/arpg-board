"""The PoE2 ledgers as records: one record a row. A ledger's page, Docs/Reference/PoE2/<ledger>-ledger.md in the game,
is written from its records by the batch and never edited by hand, so two tasks that each add an entry never clash
on the text or on a number. Decision record 0026. Spec: docs/reference/specs/ledgers.md."""
from __future__ import annotations

import re

from board import records, tasks
from board.store import Refused, Store, now

FOLDER = "Docs/Reference/PoE2/"
SUFFIX = "-ledger.md"
ROW_ID = re.compile(r"^\|\s*([A-Z][A-Z0-9]{0,3}-[0-9]+[a-z]*)\s*\|")             # a table row that starts with its line's id
ITEM_ID = re.compile(r"^[-*] \*\*([A-Z][A-Z0-9]{0,3}-[0-9]+[a-z]*)\*\*")        # a list item that does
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
    text = read(path(ledger))
    if text and text.strip(): import_page(store, ledger, text)


def _from_main(store: Store):
    import os
    from board import workspace
    folder = workspace.game_main(store)
    def read(rel):
        try:
            with open(os.path.join(folder, rel), encoding="utf-8") as f: return f.read()
        except OSError: return None
    return read


def names(store: Store, ledger: str) -> set[str]:
    return {r["name"] for r in store.all("SELECT name FROM ledger_entries WHERE ledger = %s AND name IS NOT NULL", ledger)}


def add(store: Store, ledger: str, kind: str, text: str, task_id: str, about: str | None = None, read=None) -> str:
    """Add an entry for a task. A new entry is named <letters>-<its task's id>-<n>, n counting the task's entries in
    this ledger from 1; one about an earlier line names that line instead and carries its id. Returns the name."""
    _ledger(store, ledger)
    t = tasks.get(store, task_id)
    if t["status"] == "closed": raise Refused("%s is closed: an entry belongs to a task still being worked" % t["id"])
    kind = " ".join((kind or "").split()); text = " ".join((text or "").split())
    if not kind or len(kind) > 40: raise Refused("an entry has a kind (--kind) of a few words, such as bug, read PoE2 or closed")
    tasks._text("the entry's text (--text)", text)
    ensure(store, ledger, read or _from_main(store))
    if about is not None:
        about = about.strip()
        if about not in names(store, ledger): raise Refused("the %s ledger has no line %s to be about" % (ledger, about))
    with store.change("ledger.add", t["id"], ledger=ledger, about=about) as (cur, d):
        cur.execute("SELECT COALESCE(MAX(place), 0) AS n FROM ledger_entries WHERE ledger = %s", (ledger,))
        place = cur.fetchone()["n"] + 1
        name = None
        if about is None:
            cur.execute("SELECT COUNT(*) AS n FROM ledger_entries WHERE ledger = %s AND task_id = %s AND name IS NOT NULL", (ledger, t["id"]))
            name = "%s-%s-%d" % (ledgers(store)[ledger], t["id"].split("-", 1)[-1], cur.fetchone()["n"] + 1)
        cur.execute("INSERT INTO ledger_entries (ledger, place, name, about, kind, text, task_id, added_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (ledger, place, name, about, kind, text, t["id"], now()))
        d["entry"] = name or about
    return name or about


def entries(store: Store, ledger: str, extra: list[str] | None = None) -> list[dict]:
    """A ledger's rows as its page shows them: every imported row, and the entries of tasks that are closed or in
    extra (a batch's own members), in order."""
    rows = store.all("SELECT e.*, t.title, t.status FROM ledger_entries e LEFT JOIN tasks t ON t.id = e.task_id "
                     "WHERE e.ledger = %s ORDER BY e.place", ledger)
    return [r for r in rows if r["task_id"] is None or r["status"] == "closed" or r["task_id"] in (extra or [])]


def pages(store: Store, read, extra: list[str] | None = None) -> dict[str, str]:
    """Every ledger's page, importing any ledger not yet records from its page as read(path) gives it."""
    from board import export
    out = {}
    for ledger, letters in ledgers(store).items():
        ensure(store, ledger, read)
        if imported(store, ledger): out[path(ledger)] = export.ledger_page(ledger, letters, entries(store, ledger, extra))
    return out


def edited(changed: list[str], store: Store) -> list[str]:
    """Which of these changed paths are ledgers' pages, which no task edits by hand."""
    mine = {path(x) for x in ledgers(store)}
    return [p for p in changed if p in mine]
