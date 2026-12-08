"""George's records: decisions (why, and when), the rules in force that they set, and the board's settings."""
from __future__ import annotations

import datetime, os

from board import tasks
from board.store import Refused, Store, now

# name: (default, what it is, how to check a new value)
SETTINGS = {
    "seats":            ("3", "sessions at once", lambda v: v.isdigit() and 1 <= int(v) <= 8),
    "context_warn":     ("150000", "tokens of context at which a session is told to wrap up", lambda v: v.isdigit() and int(v) >= 20000),
    "context_stop":     ("200000", "tokens of context by which a session must have stopped", lambda v: v.isdigit() and int(v) >= 20000),
    "review_rounds":    ("5", "review rounds before a task is flagged for George", lambda v: v.isdigit() and 1 <= int(v) <= 20),
    "reviewer":         ("codex", "which reviewer reads pull requests: codex or neon", lambda v: v in ("codex", "neon")),
    "autopilot":        ("off", "whether autopilot may start tasks: on or off", lambda v: v in ("on", "off")),
    "batch":            ("on", "whether the board lands reviewed pull requests itself, in batches: on or off", lambda v: v in ("on", "off")),
    "batch_size":       ("4", "pull requests in one batch", lambda v: v.isdigit() and 1 <= int(v) <= 12),
    "game_checks":      ("Core rules (.NET), All suites (Unity EditMode and PlayMode)", "the checks CI must pass on a batch in the game repo, by name, with commas between; or none", lambda v: bool(v.strip())),
    "board_checks":     ("none", "the checks CI must pass on a batch in the board's repo; or none", lambda v: bool(v.strip())),
    "batch_takes":      ("all", "whose reviewed pull requests a batch takes: all, or autopilot (only what autopilot started)", lambda v: v in ("all", "autopilot")),
    "stalled_minutes":  ("10", "minutes of silence before a session counts as stalled", lambda v: v.isdigit() and int(v) >= 1),
    "game_repo":        ("~/dev/ARPG", "the game's checkout that task workspaces are made from", lambda v: _is_path(v)),
    "board_repo":       ("~/dev/arpg-board", "the board's own checkout, for tasks that change the board or a skill", lambda v: _is_path(v)),
    "workspaces":       ("~/dev/arpg-workspaces", "the folder task workspaces are made in", lambda v: _is_path(v)),
    "editor_checkout":  ("none", "the game checkout the open Unity Editor uses, or none", lambda v: v == "none" or _is_path(v)),
    "copy_page":        ("Docs/Reference/PoE2CopyWork.md", "the copy-work page, inside the game repo", lambda v: _is_inside(v)),
    "design_page":      ("Docs/Reference/PoE2DesignWork.md", "the design-work page, inside the game repo", lambda v: _is_inside(v)),
    "task_spend_cap":   ("25", "dollars one session may spend, at list prices", lambda v: _is_number(v) and float(v) > 0),
    "max_turns":        ("400", "turns one session may take", lambda v: v.isdigit() and int(v) >= 5),
    "helper_sessions":  ("4", "helper sessions one session may start", lambda v: v.isdigit() and int(v) <= 20),
    "sandbox":          ("off", "whether a session's shell commands are shut inside Claude Code's sandbox: on or off (off: they are judged one by one, as on the old board)", lambda v: v in ("on", "off")),
    "sandbox_sockets":  ("open", "whether the sandbox blocks Unix sockets: blocked, or open where the machine can't run that filter", lambda v: v in ("open", "blocked")),
    "model":            ("claude-opus-5-5", "the model every role's sessions use, unless the role has its own", lambda v: _is_model(v)),
    "effort":           ("medium", "how hard every role's sessions think, unless the role has its own: low, medium, high, xhigh or max",
                         lambda v: v in EFFORTS),
}
EFFORTS = ("low", "medium", "high", "xhigh", "max")

# A role's own model or effort is the setting "model.<role>" or "effort.<role>". Where George has set none, these
# stand: the roles that make assets think harder (his defaults on the old board, 2 Dec 2026).
ROLE_DEFAULTS = {"effort": {r: "high" for r in ("lighting", "environment-art", "technical-art", "character-art", "animation", "vfx")},
                 "model": {}}


def _is_model(v: str) -> bool: return bool(v) and " " not in v and len(v) <= 60


def _is_path(v: str) -> bool: return v.startswith(("/", "~/")) and ".." not in v.split("/")
def _is_inside(v: str) -> bool: return bool(v.strip()) and not v.startswith(("/", "~")) and ".." not in v.split("/")
def _is_number(v: str) -> bool:
    try: float(v); return True
    except ValueError: return False


def path_setting(store: Store, name: str) -> str | None:
    """A setting that names a folder, with ~ opened out. None when it is set to none."""
    v = setting(store, name)
    return None if v == "none" else os.path.expanduser(v)


def _next_decision(cur) -> str:
    cur.execute("SELECT COALESCE(MAX(CAST(SUBSTRING(id, 3) AS UNSIGNED)), 0) + 1 AS n FROM decisions")
    return "d-%d" % cur.fetchone()["n"]


def decide(store: Store, title: str, words: str, reason: str | None = None, on: str | None = None, source: str | None = None) -> str:
    """Record a decision: George's words, the date, the reason. Never read as an instruction."""
    title = tasks._text("the decision's title", title); words = tasks._text("George's words (--words)", words)
    try: day = datetime.date.fromisoformat(on) if on else now().date()
    except ValueError: raise Refused("the date must look like 2026-12-07")
    with store.change("decision.new", title=title) as (cur, d):
        did = _next_decision(cur)
        cur.execute("INSERT INTO decisions (id, decided_on, title, words, reason, source, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (did, day, title, words, reason, source, now()))
        d["decision"] = did
    return did


def add_rule(store: Store, text: str, decision_id: str, applies_to: str = "all") -> str:
    """Put a rule in force. Every rule names the decision that set it."""
    from board import roster
    text = tasks._text("the rule's text", text)
    if not store.one("SELECT 1 AS x FROM decisions WHERE id = %s", decision_id):
        raise Refused("there is no decision %s: a rule names the decision that set it" % decision_id)
    if applies_to != "all": roster.check_owner(applies_to)
    with store.change("rule.add", decision=decision_id) as (cur, d):
        rid = store.new_id(cur, "r", "rules")
        cur.execute("INSERT INTO rules (id, text, decision_id, applies_to, set_at) VALUES (%s, %s, %s, %s, %s)", (rid, text, decision_id, applies_to, now()))
        d["rule"] = rid
    return rid


def retire_rule(store: Store, rule_id: str) -> None:
    r = store.one("SELECT active FROM rules WHERE id = %s", rule_id)
    if not r: raise Refused("there is no rule %s" % rule_id)
    if not r["active"]: raise Refused("%s is already retired" % rule_id)
    with store.change("rule.retire", rule=rule_id) as (cur, d):
        cur.execute("UPDATE rules SET active = FALSE, retired_at = %s WHERE id = %s", (now(), rule_id))


def rules_in_force(store: Store, role: str | None = None) -> list[dict]:
    """The rules a session of this role works under: those for everyone, and those for its role."""
    rows = store.all("SELECT * FROM rules WHERE active ORDER BY set_at, id")
    return [r for r in rows if role is None or r["applies_to"] in ("all", role)]


def _role_name(name: str) -> tuple[str, str] | None:
    """("model" or "effort", role) when a setting's name is a role's own, such as effort.lighting."""
    from board import roster
    field, _, role = name.partition(".")
    if field not in ROLE_DEFAULTS or not role: return None
    roles = roster.load()
    if role not in roles or roles[role]["status"] == "person":
        raise Refused("%r is not a role that runs sessions. The roles are: %s" % (role, ", ".join(sorted(r for r in roles if roles[r]["status"] != "person"))))
    return field, role


def _unknown(name: str) -> Refused:
    return Refused("there is no setting %r. The settings are: %s; and model.<role> and effort.<role>" % (name, ", ".join(SETTINGS)))


def setting(store: Store, name: str) -> str:
    own = _role_name(name) if "." in name else None
    if not own and name not in SETTINGS: raise _unknown(name)
    row = store.one("SELECT value FROM settings WHERE name = %s", name)
    if row and row["value"] != "inherit": return row["value"]
    if not own: return SETTINGS[name][0]
    return ROLE_DEFAULTS[own[0]].get(own[1]) or setting(store, own[0])


def role_settings(store: Store, role: str) -> dict:
    """The model and effort a role's sessions run with, and whether each is the role's own or the one for every role."""
    out = {}
    for field in ("model", "effort"):
        row = store.one("SELECT value FROM settings WHERE name = %s", "%s.%s" % (field, role))
        own = (row and row["value"] != "inherit") or role in ROLE_DEFAULTS[field]
        out[field] = setting(store, "%s.%s" % (field, role)); out[field + "_own"] = bool(own)
    return out


def set_setting(store: Store, name: str, value: str) -> None:
    own = _role_name(name) if "." in name else None
    if own:                                        # a role's own value, or "inherit" to go back to the one for every role
        if value != "inherit" and not SETTINGS[own[0]][2](value):
            raise Refused("%r is not a value %s can take (%s, or inherit)" % (value, name, SETTINGS[own[0]][1]))
    elif name not in SETTINGS: raise _unknown(name)
    elif not SETTINGS[name][2](value): raise Refused("%r is not a value %s can take (%s)" % (value, name, SETTINGS[name][1]))
    was = setting(store, name)
    with store.change("setting.set", name=name, value=value, was=was) as (cur, d):
        cur.execute("REPLACE INTO settings (name, value, changed_at) VALUES (%s, %s, %s)", (name, value, now()))
