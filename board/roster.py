"""The roster: the roles a task can belong to, read from roster.toml."""
from __future__ import annotations

import os, re, tomllib

from board.store import Refused

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUSES = ("built", "carry-over", "planned", "active", "person")
# The board commands the roster may give a role's sessions on top of every session's own. George's commands (answer,
# decide, rule, settings, priority, orders, defer, start, stop) can't be given to any role.
GRANTABLE = ("new", "wait", "unwait", "move", "owner", "rewrite")


def load(path: str | None = None) -> dict[str, dict]:
    with open(path or os.path.join(ROOT, "roster.toml"), "rb") as f:
        return tomllib.load(f)["roles"]


def problems(roles: dict[str, dict], root: str = ROOT) -> list[str]:
    """What is wrong with the roster, one line each. Empty when it is sound."""
    out = []
    for name, r in roles.items():
        st = r.get("status")
        if st not in STATUSES:
            out.append("%s: status %r is not one of %s" % (name, st, ", ".join(STATUSES)))
        if st in ("built", "active") and not r.get("identity"):
            out.append("%s: a role that runs sessions needs its identity" % name)
        if st == "built" and not isinstance(r.get("skills"), list):
            out.append("%s: a built role names its skill files, or none (skills = []) until its skill is written" % name)
        for a in r.get("rules", []):
            if not re.fullmatch(r"[a-z][a-z-]*", a): out.append("%s: rule area %r must be a lower-case word" % (name, a))
        for c in r.get("commands", []):
            if c not in GRANTABLE: out.append("%s: 'board %s' can't be given to a role; a role can be given: %s" % (name, c, ", ".join(GRANTABLE)))
        for s in r["skills"] if isinstance(r.get("skills"), list) else []:
            if not os.path.isfile(os.path.join(root, s)):
                out.append("%s: skill file %s is missing" % (name, s))
        if st == "planned":
            if r.get("stand_in") not in roles:
                out.append("%s: a planned role needs a stand-in that is on the roster" % name)
    return out


def check_owner(owner: str, roles: dict[str, dict] | None = None) -> None:
    roles = roles if roles is not None else load()
    if owner not in roles:
        raise Refused("%r is not a role on the roster. The roles are: %s" % (owner, ", ".join(sorted(roles))))


def runs_as(owner: str, roles: dict[str, dict] | None = None) -> str | None:
    """The role whose agent works this owner's tasks, following stand-ins. None when nobody can yet."""
    roles = roles if roles is not None else load()
    seen = set()
    while owner in roles and owner not in seen:
        seen.add(owner); r = roles[owner]
        if r["status"] in ("built", "active"): return owner
        if r["status"] != "planned": return None
        owner = r.get("stand_in")
    return None
