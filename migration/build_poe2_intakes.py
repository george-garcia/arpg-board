#!/usr/bin/env python3
"""Build the import file for the PoE2 intakes page of the new board, from the two retired boards.

Reads the old board's archive (ARPG-beads/ar.jsonl) and the Gas City export (migration/gascity-export/), and writes
migration/poe2-intakes/import.json (what the new board's import command will load) and tree.md (the same tree, to
read). It changes nothing anywhere else. Run it again after editing the tables below.
"""
import collections, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.expanduser("~/dev/ARPG-beads/ar.jsonl")
GC = os.path.join(HERE, "gascity-export", "rig-arpg.json")
OUT = os.path.join(HERE, "poe2-intakes")
ROOT = "ar-bn8a"
OTHER_PAGES = {"ar-175u6": "Fix the codebase first"}   # tasks George moved to a page this file does not cover
OLD_INTAKES_PAGE = "ar-rka0k"                           # the page three stages were moved to; they come back here
ALSO = ["ar-g2bu", "ar-y62r", "ar-qkb5"]                # tasks from other trees that this page's tasks wait on (George, 7 Dec 2026)
OWNERS_TASK = "new-owners"                              # the producer task the Gas City tasks wait on (George, 7 Dec 2026)
OLD_WORDING = "old wording: its body was written for the old board; rewrite it before it starts"
BT = chr(96)

OWNER = {"George": "george", "engineering": "engineering", "arpg-producer": "producer"}
def owner_of(label): return OWNER.get(label, label.replace("arpg-", ""))

# Gas City work on the monsters intake: (id, parent key, origin, proposed owner). Owners are proposals for George.
GC_OPEN = [
    ("rpg-59r", "rpg-9pi", "split", "gameplay-engineering"),
    ("rpg-o2n", "ar-dqk7l", "found", "gameplay-engineering"),
    ("rpg-u9j", "ar-dqk7l", "found", "game-design"),
    ("rpg-wtb", "ar-dqk7l", "found", "game-design"),
    ("rpg-zot", "ar-dqk7l", "found", "gameplay-engineering"),
    ("rpg-8k1", "rpg-9pi", "found", "gameplay-engineering"),
    ("rpg-du5", "rpg-9pi", "found", "level-design"),
    ("rpg-y31", "rpg-9pi", "found", "game-design"),
    ("rpg-wvo", "rpg-9pi", "found", "game-design"),
    ("rpg-kmfa", "rpg-9pi", "found", "gameplay-engineering"),
    ("rpg-69fs", "rpg-9pi", "found", "gameplay-engineering"),
]
GC_FOLDED_INTO_D3A = ["rpg-97t", "rpg-eez", "rpg-1hn", "rpg-3ep", "rpg-cmk"]   # finished inside D3a's own pull request

rows = [json.loads(l) for l in open(OLD) if l.strip()]
by = {r["id"]: r for r in rows}
gc = {r["id"]: r for r in json.load(open(GC))}

def md(r): return r.get("metadata") or {}
def lab(r, k): return [l.split(":", 1)[1] for l in r.get("labels") or [] if l.startswith(k + ":")]
def parent_of(r):
    p = md(r).get("arpg.parent")
    if p: return p if p.startswith("ar-") else "ar-" + p
    for d in r.get("dependencies") or []:
        if d["type"] == "discovered-from" and d["issue_id"] == r["id"]: return d["depends_on_id"]

kids = collections.defaultdict(list)
for r in rows:
    p = parent_of(r)
    if p in by: kids[p].append(r["id"])

left_out = []
def below(x): return sum(1 + below(c) for c in kids[x])
def walk(x, out):
    r = by[x]
    pg = md(r).get("studio.page")
    if pg in OTHER_PAGES:
        left_out.append((x, OTHER_PAGES[pg], "%s [%s, %d below it]" % (r["title"][:70], r["status"], below(x)))); return
    out.append(x)
    for c in sorted(kids[x], key=lambda c: by[c]["created_at"]): walk(c, out)
order = []; walk(ROOT, order); order.remove(ROOT); order += ALSO; inset = set(order)   # the root becomes the page itself

def outcome_of(r):
    for v in (r.get("close_reason"), md(r).get("studio.outcome")):
        if v: return v.strip()
    m = re.search(r"Outcome: (.+)", r.get("notes") or "")
    return m.group(1).strip() if m else "Closed on the old board. No outcome was recorded."

tasks = []; outside_waits = []
for x in order:
    r = by[x]; p = parent_of(r)
    if p == ROOT or x in ALSO: p = None
    intake = "intake" in lab(r, "kind")
    chain = bool(intake and p and "intake" in lab(by[p], "kind"))
    step = (lab(r, "step") or lab(r, "stage") or [None])[0]
    title = r["title"]
    if intake and lab(r, "step"):
        title = title[:-1] + ", step %s)" % step if title.endswith(")") else "%s (step %s)" % (title, step)
    waits = []
    if r["status"] != "closed":
        for d in r.get("dependencies") or []:
            if d["type"] == "blocks" and d["issue_id"] == x:
                t = by.get(d["depends_on_id"])
                if t and t["status"] != "closed":
                    if t["id"] in inset: waits.append(t["id"])
                    else: outside_waits.append((x, t["id"], t["status"], t["title"]))
    tasks.append({"key": x, "sources": [x], "parent": p, "origin": "root" if p is None else ("split" if chain else "found"),
         "title": title, "owner": owner_of(lab(r, "owner")[0]), "status": r["status"], "step": step if intake else None,
         "was": r["issue_type"], "body": r.get("description") or "", "outcome": outcome_of(r) if r["status"] == "closed" else None,
         "priority_line": md(r).get("studio.line_priority"), "waits": waits, "created": r["created_at"][:10],
         "moved_back_from_intakes_page": md(r).get("studio.page") == OLD_INTAKES_PAGE,
         "flag": OLD_WORDING if r["status"] != "closed" else None,
         "came_from_another_tree": parent_of(r) if x in ALSO else None,
         "needs": [n for n in lab(r, "touches") if n == "unity"]})
T = {t["key"]: t for t in tasks}

# The monsters intake carried on in Gas City: D2c was finished there, D3a was done there, D3b is the open step.
T["ar-dqk7l"].update(status="closed", sources=["ar-dqk7l", "rpg-iml", "rpg-dgl"], waits=[], flag=None,
    outcome="Done on the Gas City board (rpg-iml, rpg-dgl): merged to main in pull request #1231 (commit a24781f87).")
folded = "; ".join("%s (%s)" % (gc[i]["title"], i) for i in GC_FOLDED_INTO_D3A)
def gc_task(i, parent, origin, owner, **over):
    r = gc[i]
    t = {"key": i, "sources": [i], "parent": parent, "origin": origin, "title": r["title"], "owner": owner, "status": r["status"],
         "step": None, "was": r["issue_type"], "body": r["description"], "outcome": r.get("close_reason") or None,
         "priority_line": None, "waits": [], "created": r["created_at"][:10], "moved_back_from_intakes_page": False, "needs": []}
    t.update(over); tasks.append(t)
gc_task("rpg-9pi", "ar-dqk7l", "split", "gameplay-engineering", sources=["rpg-9pi", "rpg-bka"], step="D3a",
        body=gc["rpg-9pi"]["description"] + "\n\n" + gc["rpg-bka"]["description"],
        outcome="Done on the Gas City board: merged in pull request #1233. Finished inside the same pull request: " + folded + ".")
gc_task("rpg-c3v", "rpg-9pi", "review", "gameplay-engineering")
for i, parent, origin, owner in GC_OPEN:
    gc_task(i, parent, origin, owner, step="D3b" if i == "rpg-59r" else None, owner_is_a_proposal=True, waits=[OWNERS_TASK])
tasks.append({"key": OWNERS_TASK, "sources": [], "parent": None, "origin": "root",
    "title": "Give the 11 monsters tasks that came from Gas City their right owner",
    "owner": "producer", "status": "open", "step": None, "was": "new",
    "body": "Gas City recorded no owner for these tasks. Each was imported with a proposed owner so that it has one, and waits "
            "on this task. For each, read the task and confirm or change its owner.\n\n"
            + "\n".join("- %s (proposed: %s): %s" % (i, o, gc[i]["title"]) for i, _, _, o in GC_OPEN),
    "outcome": None, "priority_line": None, "waits": [], "created": "2026-12-07", "moved_back_from_intakes_page": False, "needs": []})
T = {t["key"]: t for t in tasks}
ch = collections.defaultdict(list)
for t in tasks:
    if t["parent"]: ch[t["parent"]].append(t["key"])

os.makedirs(OUT, exist_ok=True)
root = by[ROOT]
json.dump({"page": {"title": root["title"], "source": ROOT, "description": root["description"], "decision": outcome_of(root)}, "tasks": tasks,
           "left_out": [{"key": k, "page": p, "title": t} for k, p, t in left_out],
           "waits_on_tasks_outside_this_page": [{"task": a, "waits_on": b, "its_status": s, "its_title": t} for a, b, s, t in outside_waits]},
          open(os.path.join(OUT, "import.json"), "w"), indent=1, ensure_ascii=False)

def size(k): return 1 + sum(size(c) for c in ch[k])
def all_closed(k): return T[k]["status"] == "closed" and all(all_closed(c) for c in ch[k])
MARK = {"open": "**OPEN**", "deferred": "*deferred*", "closed": "done"}
NAMES = {"rendering and lighting": "rendering and lighting", "zone generation": "zone generation", "monsters and packs": "monsters"}
def short(t):
    s = t["title"]
    if s.startswith("Intake: PoE2's"):
        name = next((v for k, v in NAMES.items() if k in s), "?")
        m = re.search(r"\(([^()]*)\)$", s)
        s = "Intake, %s%s" % (name, ": " + m.group(1) if m else ": stage A, census")
    return s if len(s) <= 118 else s[:115] + "..."
lines = []
def show(k, d):
    t = T[k]; extra = []
    if t["status"] != "closed": extra.append("owner " + t["owner"] + (" (proposed)" if t.get("owner_is_a_proposal") else ""))
    if t["waits"]: extra.append("waits on " + ", ".join(t["waits"]))
    if t["priority_line"] is not None: extra.append("priority line P%s" % t["priority_line"])
    if t["moved_back_from_intakes_page"]: extra.append("was on the Intakes page")
    if t.get("flag"): extra.append("old wording")
    if t.get("came_from_another_tree"): extra.append("from another tree, under " + t["came_from_another_tree"])
    if len(t["sources"]) > 1: extra.append("also " + ", ".join(t["sources"][1:]))
    tail = (" [" + "; ".join(extra) + "]") if extra else ""
    cs = ch[k]; nxt = [c for c in cs if T[c]["origin"] == "split"]; rest = [c for c in cs if T[c]["origin"] != "split"]
    if all_closed(k) and cs and not nxt and t["origin"] != "root":
        lines.append("%s- %s %s%s%s %s (+%d done below)%s" % ("  " * d, MARK[t["status"]], BT, k, BT, short(t), size(k) - 1, tail)); return
    lines.append("%s- %s %s%s%s %s%s" % ("  " * d, MARK[t["status"]], BT, k, BT, short(t), tail))
    for c in rest: show(c, d + 1)
    for c in nxt: show(c, d if t["origin"] == "split" else d + 1)   # a chain's steps sit together under its first task
for t in tasks:
    if t["parent"] is None: show(t["key"], 0)
n = collections.Counter(t["status"] for t in tasks)
head = ["# PoE2 intakes: the tree to import", "",
        "Built by %smigration/build_poe2_intakes.py%s from the old board's archive and the Gas City export. Nothing is imported yet." % (BT, BT), "",
        "Page: **%s** (from %s%s%s)" % (root["title"], BT, ROOT, BT), "",
        "%d tasks: %d done, %d open, %d deferred. An intake's steps sit together under its first task." % (len(tasks), n["closed"], n["open"], n["deferred"]), ""]
tail = ["", "## Left out", ""] + ["- %s%s%s %s (on the page \"%s\")" % (BT, k, BT, t[:90], p) for k, p, t in left_out]
tail += ["", "## Waits on tasks outside this page", ""] + ["- %s%s%s waits on %s%s%s (%s): %s" % (BT, a, BT, BT, b, BT, s, t[:80]) for a, b, s, t in outside_waits]
open(os.path.join(OUT, "tree.md"), "w").write("\n".join(head + lines + tail) + "\n")
print(json.dumps({"tasks": len(tasks), "by_status": n, "open_by_owner": collections.Counter(t["owner"] for t in tasks if t["status"] == "open"),
                  "was": collections.Counter(t["was"] for t in tasks), "left_out": len(left_out), "outside_waits": len(outside_waits),
                  "moved_back": [t["key"] for t in tasks if t["moved_back_from_intakes_page"]],
                  "priority_lines": [(t["key"], t["priority_line"], t["status"]) for t in tasks if t["priority_line"] is not None],
                  "flagged_old_wording": sum(1 for t in tasks if t.get("flag")),
                  "bad_waits": [(t["key"], w) for t in tasks for w in t["waits"] if w not in T],
                  "orphans": [t["key"] for t in tasks if t["parent"] and t["parent"] not in T]}))
