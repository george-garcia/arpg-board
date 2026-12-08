"""The tree, as text: a page's trees with each task's stage. Done tasks are dim, and folded unless asked for."""
from __future__ import annotations

from board.tasks import Board

ESC = chr(27)
DIM, BOLD, OFF = ESC + "[2m", ESC + "[1m", ESC + "[0m"


def render(board: Board, page_id: str | None = None, task_id: str | None = None, everything: bool = False, color: bool = False) -> list[str]:
    out: list[str] = []
    kids = board.children

    def size(k): return 1 + sum(size(c) for c in kids.get(k, []))
    def all_done(k): return board.tasks[k]["status"] == "closed" and all(all_done(c) for c in kids.get(k, []))

    def line(k, depth, folded=0):
        t = board.tasks[k]; stage = board.stage_of(k)
        notes = []
        if t["status"] != "closed": notes.append(t["owner"])
        if t["priority"] is not None: notes.append("priority line P%d" % t["priority"])
        if t["orders"]: notes.append("orders " + t["orders"])
        text = "%s%s  %s  [%s%s]%s" % ("  " * depth, k, t["title"] if len(t["title"]) <= 110 else t["title"][:60] + " ... " + t["title"][-45:],
                                      stage, "".join("; " + n for n in notes), "  (+%d done below)" % folded if folded else "")
        if color: text = (DIM if stage == "Done" else BOLD if stage in ("Ready", "Asking", "Running") else "") + text + OFF
        out.append(text)

    def show(k, depth):
        t = board.tasks[k]; cs = kids.get(k, [])
        steps = [c for c in cs if board.tasks[c]["origin"] == "split"]
        rest = [c for c in cs if board.tasks[c]["origin"] != "split"]
        if not everything and all_done(k) and cs and not steps:
            line(k, depth, size(k) - 1); return
        line(k, depth)
        for c in rest: show(c, depth + 1)
        for c in steps: show(c, depth if t["origin"] == "split" else depth + 1)   # a chain's steps sit together

    if task_id:
        show(task_id, 0); return out
    for pid, p in board.pages.items():
        if page_id and pid != page_id: continue
        roots = board.roots(pid)
        n = sum(size(r) for r in roots)
        open_n = sum(1 for t in board.tasks.values() if t["status"] != "closed" and board.place_of(t["id"])[0] == pid)
        head = "%s  %s  (%d tasks, %d not done; orders %s%s)" % (pid, p["title"], n, open_n, p["orders"],
                                                                "; priority line P%d" % p["priority"] if p["priority"] is not None else "")
        out.append((BOLD + head + OFF) if color else head)
        for r in roots: show(r, 1)
        out.append("")
    return out
