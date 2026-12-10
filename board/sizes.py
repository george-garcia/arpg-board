"""How close the work sessions came to the context limits, grouped by role and by kind of task: what board sizes and
the page's Costs view show. Spec: docs/reference/specs/runner.md, 5.10, and page.md, 3.12."""
from __future__ import annotations

import datetime, statistics

from board import records
from board.store import Store, now

KIND_NAMES = {"new": "new work", "fix": "review fix", "rest": "rest of a split", "follow": "follow-up", None: "not known"}
ENDINGS = ("done", "split", "asking", "badly", "crashed", "stopped", "usage")


def _typical(values: list) -> int | None:
    return int(statistics.median(values)) if values else None


def _group(rows: list[dict], warn: int, stop: int) -> dict:
    """One group's figures. A measured run reached a limit at the size in force when it ran; a run from before these
    were recorded, when its peak reached today's. A run with neither turns nor a peak (one whose runner died and whose
    stream could not be read) is not known to have reached either, and is left out of the shares."""
    peaks = [r["context_peak"] for r in rows if r["context_peak"]]
    known = [r for r in rows if r["turns"] is not None or r["context_peak"] is not None]
    warned = [r for r in known if r["warn_turn"] is not None or (r["turns"] is None and r["context_peak"] >= (r["warn_limit"] or warn))]
    stopped = [r for r in known if r["stop_turn"] is not None or (r["turns"] is None and r["context_peak"] >= (r["stop_limit"] or stop))]
    after = [r["turns"] - r["warn_turn"] for r in warned if r["turns"] is not None and r["warn_turn"] is not None]
    handoffs = [r["handoff_tokens"] for r in rows if r["handoff_tokens"]]
    ended: dict[str, int] = {}
    for r in rows: ended[r["ended_as"]] = ended.get(r["ended_as"], 0) + 1
    return {"runs": len(rows), "typical_peak": _typical(peaks), "largest_peak": max(peaks) if peaks else None,
            "typical_turns": _typical([r["turns"] for r in rows if r["turns"] is not None]),
            "unknown": len(rows) - len(known), "warned": len(warned), "stopped": len(stopped),
            "warned_share": len(warned) / len(known) if known else None, "stopped_share": len(stopped) / len(known) if known else None,
            "refused": sum(r["refused"] or 0 for r in rows), "turns_after_warn": _typical(after),
            "commits_after_warn": sum(r["commits_after_warn"] or 0 for r in warned),
            "ended": [{"as": e, "runs": ended[e]} for e in sorted(ended, key=lambda e: ENDINGS.index(e) if e in ENDINGS else len(ENDINGS))],
            "splits": len([r for r in rows if r["ended_as"] == "split"]),
            "handoffs": len(handoffs), "typical_handoff": _typical(handoffs), "largest_handoff": max(handoffs) if handoffs else None}


def view(store: Store, days: int | None = None) -> dict:
    """The finished work sessions, of the last days given or of all time, grouped by role and by kind of task."""
    since = now() - datetime.timedelta(days=days) if days else datetime.datetime(1970, 1, 1)      # runs are stamped in UTC
    rows = store.all("SELECT role, task_kind, ended_as, context_peak, turns, warn_limit, stop_limit, warn_turn, commits_after_warn, stop_turn, "
                     "refused, handoff_tokens FROM runs WHERE kind = 'work' AND ended_at IS NOT NULL AND started_at >= %s", since)
    warn, stop = int(records.setting(store, "context_warn")), int(records.setting(store, "context_stop"))
    def by(key, name):
        keys = sorted({r[key] for r in rows}, key=lambda k: (k is None, k or ""))
        if key == "task_kind": keys = [k for k in KIND_NAMES if k in keys]
        return [dict(_group([r for r in rows if r[key] == k], warn, stop), name=name(k)) for k in keys]
    return {"warn": warn, "stop": stop, "limits": LIMITS, "days": days, "runs": len(rows), "all": _group(rows, warn, stop) if rows else None,
            "roles": by("role", lambda k: k), "kinds": by("task_kind", lambda k: KIND_NAMES[k])}


LIMITS = ("a measured run is judged against the sizes in force when it ran, a run from before these were measured "
          "against the sizes now.")


def _pc(v) -> str:
    return "-" if v is None else "%.0f%%" % (100 * v)


def _n(v) -> str:
    return "-" if v is None else format(v, ",")


def render(v: dict) -> list[str]:
    """board sizes: the view as lines of text."""
    out = ["Work sessions %s: %d. Now context_warn %s, context_stop %s; %s" % (
        "of the last %d days" % v["days"] if v["days"] else "finished", v["runs"], _n(v["warn"]), _n(v["stop"]), LIMITS)]
    if not v["runs"]: return out
    head = "%-22s %5s %8s %9s %9s %6s %7s %6s %8s %8s %8s %7s %9s %9s  %s" % (
        "", "runs", "unknown", "typical", "largest", "turns", "warned", "after", "commits", "stopped", "refused", "splits", "handoff", "largest", "ended")
    def line(g):
        return "%-22s %5d %8d %9s %9s %6s %7s %6s %8d %8s %8d %7d %9s %9s  %s" % (
            g["name"][:22], g["runs"], g["unknown"], _n(g["typical_peak"]), _n(g["largest_peak"]), _n(g["typical_turns"]), _pc(g["warned_share"]),
            _n(g["turns_after_warn"]), g["commits_after_warn"], _pc(g["stopped_share"]), g["refused"], g["splits"], _n(g["typical_handoff"]), _n(g["largest_handoff"]),
            ", ".join("%s %d" % (e["as"], e["runs"]) for e in g["ended"]))
    out += ["", "By role" + head[7:]] + [line(g) for g in v["roles"]]
    out += ["", "By kind of task" + head[15:]] + [line(g) for g in v["kinds"]]
    out += ["", "unknown counts the runs whose runner died and whose stream could not be read again, which the shares of warned and stopped leave out; "
            "typical and largest are peak context in tokens; turns is the typical session's; after is the typical turns made "
            "after reaching context_warn, and commits all the commits made after it; refused counts commands refused past context_stop; handoff is what a split's rest used "
            "before its first commit, typical and largest."]
    return out
