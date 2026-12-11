"""Import George's decisions D-001 to D-899 from the old studio's decisions log into the board's decision records.

The log (DECISIONS.md beside this file) was a view the old studio generated from its decisions store, which is
retired; it was git-ignored in the game repo, so the decisions existed only in that untracked file. Each row becomes
one decision record under its own number, so the places that cite a D-number find it. Read by nothing as an
instruction: a decision is why and when something was decided.

    python3 migration/old-decisions/import_decisions.py            # what it would write
    python3 migration/old-decisions/import_decisions.py --apply    # writes them, once
"""
from __future__ import annotations

import datetime, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from board.store import Refused, Store, now                                    # noqa: E402

LOG = os.path.join(HERE, "DECISIONS.md")
SOURCE = "the old studio's decisions log (migration/old-decisions/DECISIONS.md)"
PROVENANCE = ("From {source}, {id}. The log's words: before 27 Oct 2026 its rows were backfilled by the old studio's "
              "producer from the docs; after it, each was added quoting George's own message.")
TITLE_ROOM = 300


def rows(path: str = LOG) -> list[dict]:
    """The log's rows: id, date, the decision's words, where it was applied, what it superseded. A row whose words
    hold a '|' keeps it; a row with no Supersedes cell has none."""
    out = []
    for line in open(path, encoding="utf-8"):
        if not line.startswith("| D-"): continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4: raise ValueError("a row with too few cells: %s" % line[:80])
        if len(cells) == 4: words, applied, sup = cells[2], cells[3], None
        else: words, applied, sup = "|".join(cells[2:-2]).strip(), cells[-2], cells[-1]
        out.append({"id": cells[0], "date": cells[1], "words": words, "applied": applied,
                    "supersedes": None if sup in (None, "", "—") else sup})
    return out


def title_of(words: str) -> str:
    """The decision's first sentence, cut at a word to fit the title's room."""
    first = re.split(r"(?<=[.!?])\s", words, maxsplit=1)[0]
    if len(first) <= TITLE_ROOM: return first
    return first[:TITLE_ROOM - 1].rsplit(" ", 1)[0] + "…"


def record(row: dict) -> dict:
    """One decision record from one row. A date of a month only is the month's first day, and the reason says so."""
    month_only = re.fullmatch(r"\d{4}-\d{2}", row["date"]) is not None
    day = datetime.date.fromisoformat(row["date"] + "-01" if month_only else row["date"])
    reason = [PROVENANCE.format(source=SOURCE, id=row["id"])]
    if month_only: reason.append("The log dates it to %s only." % row["date"])
    reason.append("Applied in: %s." % row["applied"].rstrip("."))
    if row["supersedes"]: reason.append("Supersedes: %s." % row["supersedes"].rstrip("."))
    return {"id": row["id"], "decided_on": day, "title": title_of(row["words"]), "words": row["words"],
            "reason": " ".join(reason), "source": SOURCE}


def apply(store: Store, records: list[dict]) -> int:
    """Write every record in one change, or none: refused if any of their ids is taken already."""
    ids = [r["id"] for r in records]
    taken = store.all("SELECT id FROM decisions WHERE id IN (%s)" % ", ".join(["%s"] * len(ids)), *ids) if ids else []
    if taken: raise Refused("decisions already recorded: %s" % ", ".join(sorted(t["id"] for t in taken)[:10]))
    with store.change("decision.import", count=len(records), source=SOURCE) as (cur, _):
        for r in records:
            cur.execute("INSERT INTO decisions (id, decided_on, title, words, reason, source, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                        (r["id"], r["decided_on"], r["title"], r["words"], r["reason"], r["source"], now()))
    return len(records)


def main(argv: list[str]) -> int:
    recs = [record(r) for r in rows()]
    if "--apply" not in argv:
        print("%d decisions, %s to %s; %d dated to the month only" % (len(recs), recs[0]["id"], recs[-1]["id"],
              sum("dates it to" in r["reason"] for r in recs)))
        for r in (recs[0], recs[239], recs[-1]): print("\n%s  %s  %s\n%s" % (r["id"], r["decided_on"], r["title"], r["reason"][:300]))
        return 0
    store = Store()
    try: print("Recorded %d decisions." % apply(store, recs))
    except Refused as e: print("refused: %s" % e, file=sys.stderr); return 1
    finally: store.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
