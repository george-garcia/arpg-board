"""Where every rule row of the lighting sort went: a record, a proposal, or a pointer to the game page that says it.

    python3 migration/lighting-sort/disposition.py            # check and write disposition.md
    python3 migration/lighting-sort/disposition.py --apply    # also add the records and proposals not yet on the board

Fails when a rule row is in no place, when a row the sort found on no game page (or a judged row) is only a pointer, or
when a record names a row that isn't a rule row of the sort.
"""
from __future__ import annotations

import collections, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import records as R  # noqa: E402


def rule_rows() -> dict[str, dict]:
    out = {}
    for f in "ABC":
        n = 0; part = None
        for line in open(os.path.join(HERE, f + ".md"), encoding="utf-8"):
            if line.startswith("## "): part = line[3:].strip()
            if not line.startswith("|") or line.startswith("|---"): continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 6 or cells[0] == "Where": continue
            n += 1
            if cells[2] != "rule": continue
            game = cells[5]
            state = "differs" if game.startswith("differs") else "missing" if game.startswith("missing") else "same"
            out[f + str(n)] = dict(part=part, where=cells[0], text=cells[1], enforced=cells[4].split(" ")[0], game=game, state=state)
    return out


def place() -> tuple[dict, dict, list[str]]:
    rows = rule_rows(); where: dict[str, list[str]] = collections.defaultdict(list); bad = []
    for code, _s, _t, _w, _e, rs in R.RECORDS:
        for r in rs: where[r].append("record " + code)
    for area, _t, _w, rs in R.PROPOSALS:
        for r in rs: where[r].append("proposal (" + area + ")")
    for target, rs in R.POINTERS:
        for r in rs: where[r].append("pointer: " + target)
    for r in where:
        if r not in rows: bad.append("%s is named but is not a rule row of the sort" % r)
    for r, row in rows.items():
        if not where.get(r):
            if row["state"] == "same" and row["enforced"] != "judged":
                where[r].append("pointer: " + row["game"].split(":", 1)[-1].strip()[:140])
            else:
                bad.append("%s (%s, %s) has no record and no pointer" % (r, row["state"], row["enforced"]))
        kinds = {w.split(" ")[0] for w in where[r]}
        if row["enforced"] == "judged" and "record" not in kinds and r not in ("C64", "C336"):
            bad.append("%s is judged but is not a record" % r)
        if row["state"] == "missing" and kinds == {"pointer:"}:
            bad.append("%s is on no game page but only points" % r)
    codes = [c for c, *_ in R.RECORDS]
    for c, k in collections.Counter(codes).items():
        if k > 1: bad.append("code %s is used %d times" % (c, k))
    return rows, where, bad


def write(rows, where) -> str:
    fate = collections.Counter(); by_state = collections.Counter()
    for r, row in rows.items():
        k = where[r][0].split(" ")[0].rstrip(":")
        fate[k] += 1; by_state[(row["state"], k)] += 1
    out = ["# The lighting sort's rule rows, and where each went", "",
           "Written by `disposition.py` from `records.py` (task t-b3t7). A row is its sort file and its place among that "
           "file's table rows. A record is a rule in force in the board's `lighting` area, written to the game's "
           "`Docs/Rules/lighting.md` by the next batch; a proposal is a rule for another role's area, in force when the "
           "task lands; a pointer is a rule a game page already holds, which the skill now cites instead of restating.", "",
           "%d rule rows (the sort's README counts 493: one row of its tables is not a rule row as parsed here): "
           "%d records, %d proposals, %d pointers; %d records in all." % (
               len(rows), fate["record"], fate["proposal"], fate["pointer"], len(R.RECORDS)), "",
           "| In the game before | record | proposal | pointer |", "|---|---:|---:|---:|"]
    for s in ("missing", "same", "differs"):
        out.append("| %s | %d | %d | %d |" % (s, by_state[(s, "record")], by_state[(s, "proposal")], by_state[(s, "pointer")]))
    judged = [r for r in rows if rows[r]["enforced"] == "judged"]
    out += ["", "%d rows are judged; %d of them are records marked judged (the two others point at the game page that "
            "corrects them: C64 into LK4, C336 at LT6)." % (len(judged), sum(1 for r in judged if where[r][0].startswith("record"))), "",
            "| Row | Where in the skill | Before | Now |", "|---|---|---|---|"]
    for r, row in rows.items():
        out.append("| %s | %s %s | %s | %s |" % (r, row["part"].replace("references/", ""), row["where"].replace("|", "/"),
                                                 row["state"], "; ".join(where[r]).replace("|", "/")))
    return "\n".join(out) + "\n"


def apply() -> None:
    have = subprocess.run(["board", "rules", "--area", R.L], capture_output=True, text=True).stdout
    for code, section, text, why, enforced, _rows in R.RECORDS:
        if ("%s. " % code) in have: continue
        args = ["board", "rule", "add", "--area", R.L, "--code", code, "--section", section, "--text", text, "--why", why]
        if enforced: args += ["--enforced", enforced]
        p = subprocess.run(args, capture_output=True, text=True)
        print(code, (p.stdout or p.stderr).strip())
    proposed = subprocess.run(["board", "rules", "--proposed"], capture_output=True, text=True).stdout
    for area, text, why, _rows in R.PROPOSALS:
        if text[:60] in proposed: continue
        p = subprocess.run(["board", "rule", "propose", "--area", area, "--text", text, "--why", why], capture_output=True, text=True)
        print(area, (p.stdout or p.stderr).strip())


if __name__ == "__main__":
    rows, where, bad = place()
    for b in bad: print(b)
    if bad: sys.exit(1)
    if "--apply" in sys.argv: apply()
    with open(os.path.join(HERE, "disposition.md"), "w", encoding="utf-8") as f: f.write(write(rows, where))
    print("ok: %d rule rows placed; %d records, %d proposals" % (len(rows), len(R.RECORDS), len(R.PROPOSALS)))
