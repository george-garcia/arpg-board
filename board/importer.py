"""Import a page built from the retired boards (migration/<name>/import.json) into the store, in one change."""
from __future__ import annotations

import json

from board import records, roster
from board.store import Refused, Store, now

SPLIT_WHY = "The next step of its intake (imported from the old board)."
SPLIT_CHECKED = "Not recorded on the old board."


def load(store: Store, path: str) -> dict:
    with open(path, encoding="utf-8") as f: data = json.load(f)
    page, items = data["page"], data["tasks"]
    roles = roster.load()
    for t in items: roster.check_owner(t["owner"], roles)
    src = "import:" + page["source"]
    if store.one("SELECT 1 AS x FROM pages WHERE source = %s", src):
        raise Refused("the page from %s is already imported" % page["source"])
    ids: dict[str, str] = {}
    with store.change("import", page=page["title"], tasks=len(items)) as (cur, d):
        pid = store.new_id(cur, "p", "pages")
        cur.execute("INSERT INTO pages (id, title, description, position, source, created_at) "
                    "SELECT %s, %s, %s, COALESCE(MAX(position), 0) + 1, %s, %s FROM pages",
                    (pid, page["title"], page.get("description"), src, now()))
        if page.get("decision"):
            cur.execute("INSERT INTO decisions (id, decided_on, title, words, reason, source, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                        (records._next_decision(cur), page.get("decided_on") or now().date(), page["title"],
                         page.get("description") or page["title"], page["decision"], page["source"], now()))
        taken: set[str] = set()
        for t in items:                                            # ids first: a task may wait on one later in the file
            i = store.new_id(cur, "t", "tasks")
            while i in taken: i = store.new_id(cur, "t", "tasks")
            taken.add(i); ids[t["key"]] = i
        todo = list(items); placed: set[str] = set()
        while todo:
            rest = []
            for t in todo:
                if t["parent"] and t["parent"] not in placed: rest.append(t); continue
                split = t["origin"] == "split"; closed = t["status"] == "closed"
                cur.execute(
                    "INSERT INTO tasks (id, parent_id, origin, page_id, title, body, owner, status, flag, needs_editor, priority, "
                    "split_why, split_checked, outcome, source, created_by, created_at, closed_at) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'import', %s, %s)",
                    (ids[t["key"]], ids[t["parent"]] if t["parent"] else None, t["origin"], None if t["parent"] else pid,
                     t["title"][:300], t.get("body") or "", t["owner"], t["status"], None if closed else t.get("flag"),
                     bool(t.get("needs")) and not closed, t.get("priority_line"), SPLIT_WHY if split else None,
                     SPLIT_CHECKED if split else None, t.get("outcome") if closed else None, ", ".join(t["sources"]) or None,
                     t.get("created") or now(), now() if closed else None))
                placed.add(t["key"])
            if len(rest) == len(todo):
                raise Refused("the import file has tasks whose parent is not in it: %s" % ", ".join(t["key"] for t in rest[:5]))
            todo = rest
        for t in items:
            for w in t.get("waits") or []:
                if w not in ids: raise Refused("%s waits on %s, which is not in the import file" % (t["key"], w))
                cur.execute("INSERT INTO waits (task_id, waits_on) VALUES (%s, %s)", (ids[t["key"]], ids[w]))
        d["page_id"] = pid
    return {"page": pid, "tasks": len(items), "ids": ids}
