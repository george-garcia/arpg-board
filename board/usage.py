"""Claude usage: what the sessions' streams say of the plan's usage windows, and the usage stop.

Claude Code reports the account's usage on each session's stream (its rate_limit_event). The board keeps each
reading as an event. The usage stop holds while the latest reading has a window at or over the usage_stop setting,
or says the plan refused, until that window resets: no session starts, every running one is stopped, and each of
their tasks waits at the head of the queue to resume its own session. After the reset one session starts first;
the rest follow once a reading shows usage under the stop again. Spec: docs/reference/specs/runner.md, section 9.
"""
from __future__ import annotations

import datetime, json, os, signal, time

from board import locks, records
from board.store import Store

MARGIN = 120            # seconds after a window resets before anything starts again
UNKNOWN_WAIT = 3600     # a refusal that names no reset is tried again after this long


def _num(v):
    try: return float(v) if v is not None else None
    except (TypeError, ValueError): return None


def _share(v):
    """A window's share used, 0 to 1, as Claude Code's stream gives it."""
    return _num(v)


def reading(info: dict, at: float | None = None, refused: bool = False) -> dict:
    """One reading from a rate_limit_event's rate_limit_info: each window's share used and when it resets, and
    whether the plan refused (rejected, with no overage paying for it)."""
    info = info or {}; windows = {}
    for name, w in (info.get("unifiedWindows") or {}).items():
        if isinstance(w, dict): windows[name] = {"used": _share(w.get("utilization")), "resets": _num(w.get("resetsAt"))}
    top = info.get("rateLimitType") or info.get("rate_limit_type")
    if top and top not in windows and (info.get("utilization") is not None or info.get("resetsAt")):
        windows[top] = {"used": _share(info.get("utilization")), "resets": _num(info.get("resetsAt"))}
    refused = refused or (info.get("status") == "rejected" and not info.get("isUsingOverage"))
    return {"at": at or time.time(), "windows": windows, "refused": bool(refused), "resets": _num(info.get("resetsAt"))}


def _same(a: dict, b: dict) -> bool:
    """Whether two readings say the same: each window to the whole percent and its reset, and the refusal."""
    def key(r): return (r["refused"], sorted((n, None if w["used"] is None else round(w["used"] * 100), w["resets"]) for n, w in r["windows"].items()))
    return key(a) == key(b)


def record(store: Store, r: dict, task: str | None = None, run: str | None = None) -> None:
    """Keep a reading as the board's latest, unless the last one kept says the same and no window has reset since. A
    refusal that names no window or reset takes them from the readings before it, so the stop still knows when the
    window resets."""
    last = _merged(store)
    if r["refused"] and not r["windows"] and last:
        later = last.get("resets") if (last.get("resets") or 0) > r["at"] else None       # a reset already past says nothing
        r = dict(r, windows={n: {"used": w["used"], "resets": w["resets"]} for n, w in last["windows"].items()}, resets=r.get("resets") or later)
    newest = store.one("SELECT details FROM events WHERE kind = 'usage.seen' ORDER BY id DESC LIMIT 1")
    if not r["refused"] and newest and newest["details"] and _same(json.loads(newest["details"]), r) and not state(store)["trial"]: return    # a refusal is always kept; after a reset, the first reading ends the trial
    with store.change("usage.seen", task, run=run, **r): pass


def _merged(store) -> dict | None:
    """The latest of each window, each as of the reading that last named it, with the newest reading's refusal: a
    reading that names only some windows leaves the others as they were last read."""
    rows = store.all("SELECT details FROM events WHERE kind = 'usage.seen' ORDER BY id DESC LIMIT 200")
    out = None
    for row in rows:
        if not row["details"]: continue
        r = json.loads(row["details"])
        if out is None: out = {"at": r["at"], "windows": {}, "refused": r["refused"], "resets": r.get("resets")}
        for name, w in r["windows"].items():
            if name not in out["windows"]: out["windows"][name] = dict(w, at=r["at"])
    return out


def latest(store) -> dict | None:
    return _merged(store)


def stop_share(store) -> float | None:
    v = records.setting(store, "usage_stop")
    return None if v == "none" else int(v) / 100


def _hits(r: dict, stop: float | None) -> list[tuple[str, float]]:
    """What in this reading calls for the stop, each with when it ends, the clock aside."""
    hits = []
    if r["refused"]:                               # first, so a refusal is what is said when a window ends at the same time
        ahead = [w for w in r["windows"].values() if w["resets"] and w["resets"] > r["at"]]
        nearest = max(ahead, key=lambda w: (w["used"] or 0, -w["resets"]), default=None)    # naming no reset: the window nearest its limit
        resets = r.get("resets") if (r.get("resets") or 0) > r["at"] else (nearest["resets"] if nearest else None)
        hits.append(("the plan refused: a usage limit is reached", resets + MARGIN if resets else r["at"] + UNKNOWN_WAIT))
    for name, w in r["windows"].items():
        if stop is None or w["used"] is None or w["used"] < stop: continue
        why = "the %s window is at %d%%, at or over the usage stop of %d%%" % (name, round(w["used"] * 100), round(stop * 100)); seen = w.get("at", r["at"])
        if w["resets"] and w["resets"] > seen: hits.append((why, w["resets"] + MARGIN))
        elif not w["resets"]: hits.append((why, seen + UNKNOWN_WAIT))       # naming no reset: an hour after it was read
    return hits


def state(store, at: float | None = None) -> dict:
    """Whether the usage stop holds now. stopped: why, with until (seconds since the epoch); trial: the window has
    reset since, but no reading has shown usage under the stop yet, so one session goes first."""
    r = latest(store); stop = stop_share(store); out = {"reading": r, "stop": stop, "stopped": None, "until": None, "trial": False}
    if not r: return out
    t = at or time.time(); hits = _hits(r, stop)
    holding = [h for h in hits if t < h[1]]
    if holding:
        h = max(holding, key=lambda h: h[1]); out.update(stopped=h[0], until=h[1], refused=h[0].startswith("the plan refused"))
    elif hits and r["at"] < max(h[1] for h in hits): out["trial"] = True    # reset since, and no reading since: one goes first
    return out


def when(t: float) -> str:
    """A time as George reads it: this machine's local time."""
    return datetime.datetime.fromtimestamp(t).strftime("%a %d %b %H:%M")


def held(store) -> str | None:
    """Why nothing starts now, or None."""
    s = state(store)
    return "the usage stop holds until %s: %s" % (when(s["until"]), s["stopped"]) if s["stopped"] else None


def stop_running(store: Store) -> list[str]:
    """Tell every running task's runner that the usage stop holds: each ends its session as stopped for usage.
    Returns the tasks told."""
    told = []
    for r in store.all("SELECT id, task_id FROM runs WHERE kind = 'work' AND ended_at IS NULL"):
        who = locks.holder(locks.task(r["task_id"])) or {}
        if who.get("what") == "running" and who.get("pid") and who.get("run") == r["id"]:     # its runner, still on that run
            try: os.kill(who["pid"], signal.SIGUSR1); told.append(r["task_id"])
            except OSError: pass
    return told


def view(store) -> dict:
    """The usage as the page and board status show it."""
    s = state(store); r = s["reading"] or {}
    windows = [{"name": n, "used": w["used"], "resets": when(w["resets"]) if w["resets"] else None}
               for n, w in sorted((r.get("windows") or {}).items())]
    return {"windows": windows, "stop": None if s["stop"] is None else round(s["stop"] * 100), "seen": when(r["at"]) if r else None,
            "stopped": s["stopped"], "refused": bool(s.get("refused")), "until": when(s["until"]) if s["until"] else None, "trial": s["trial"]}
