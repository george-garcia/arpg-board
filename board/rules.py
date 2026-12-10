"""Rule records: one rule of the game, or of George's direction, per record. Decision record 0016.
Spec: docs/reference/specs/rules.md."""
from __future__ import annotations

import re

from board import roster, tasks
from board.store import Refused, Store, now

ENFORCED = ("test", "zone", "judged")
STATUSES = ("proposed", "in force", "retired", "dropped")
DIRECTION = "direction"                        # George's standing direction: every role's sessions get it
CODE = re.compile(r"^[A-Z]{1,4}[0-9]{1,3}[a-z]?$")


def areas() -> list[str]:
    """The areas rules may belong to: George's direction, and every area a role on the roster reads."""
    out = {DIRECTION}
    for r in roster.load().values(): out.update(r.get("rules", []))
    return sorted(out)


def areas_of(role: str) -> list[str]:
    return [DIRECTION] + list(roster.load().get(role, {}).get("rules", []))


def _enforced(enforced: str | None) -> tuple[str | None, str | None]:
    """'test:Name', 'zone:name' or 'judged' -> (kind, name)."""
    if not enforced: return None, None
    kind, _, name = enforced.partition(":")
    if kind not in ENFORCED: raise Refused("how a rule is enforced is test:<test name>, zone:<zone check> or judged, not %r" % enforced)
    if kind == "judged": return kind, None
    if not name.strip(): raise Refused("a rule enforced by a %s names it: %s:<its name>" % (kind, kind))
    return kind, name.strip()


def get(store: Store, rule_id: str) -> dict:
    r = store.one("SELECT * FROM rules WHERE id = %s", rule_id) or store.one("SELECT * FROM rules WHERE code = %s AND status = 'in force'", rule_id)
    if not r: raise Refused("there is no rule %s" % rule_id)
    return r


def _check(store: Store, area, text, why, decision_id, code, applies_to, replaces) -> None:
    if area not in areas(): raise Refused("%r is not a rule area. The areas are: %s" % (area, ", ".join(areas())))
    tasks._text("the rule's text (--text)", text)
    if not (why and why.strip()) and not decision_id: raise Refused("a rule says why it holds (--why), or names the decision that set it (--decision)")
    if decision_id and not store.one("SELECT 1 AS x FROM decisions WHERE id = %s", decision_id):
        raise Refused("there is no decision %s" % decision_id)
    if code and not CODE.match(code): raise Refused("a rule's code is a few capitals and a number, like LT18, not %r" % code)
    if applies_to != "all": roster.check_owner(applies_to)
    if replaces:
        old = get(store, replaces)
        if old["status"] != "in force": raise Refused("%s is %s: only a rule in force can be replaced" % (replaces, old["status"]))


def _held(store: Store, enforced: str | None, code: str | None, folder: str, where: str) -> None:
    """A rule enforced by a test is refused unless the test holds it already: it has a code, a test file in the
    checkout of the game it will be held in defines the test, and that file names the rule. Then the rules pages the
    batch writes never name a test the game lacks, which would fail every pull request's CI (Docs/Prose.md 2.6)."""
    kind, name = _enforced(enforced)
    if kind != "test": return
    if not code: raise Refused("a rule enforced by a test has a code (--code), which the test's file names as rule: <code>")
    from board import rulecheck
    names, marks = rulecheck.scan(folder)
    if name not in names:
        raise Refused("no test file in %s defines the test %s: write it first, with rule: %s in its file, then give the rule" % (where, name, code))
    if not names[name] & set(marks.get(code, [])):
        raise Refused("%s defines %s but doesn't name the rule: put rule: %s in it first, then give the rule" % (", ".join(sorted(names[name])), name, code))


def _unnamed(store: Store, refs: list[str]) -> None:
    """A rule is not retired, nor replaced under another code, while a test on the game's main still names it: the
    marker would name a rule not in force, which fails the game's batches (Docs/Prose.md 2.6)."""
    from board import rulecheck, workspace
    _, marks = rulecheck.scan(workspace.game_main(store))
    for ref in refs:
        if ref in marks:
            raise Refused("a test on the game's main still names rule %s (%s): take rule: %s out of it first, and retire the rule "
                          "once that has landed" % (ref, ", ".join(sorted(set(marks[ref]))[:3]), ref))


def _replaced(store: Store, code: str | None, replaces: str | None) -> list[str]:
    """How tests name the rules this one retires as it comes into force, where that is not its own code."""
    from board import export
    old = [get(store, replaces)] if replaces else []
    return [export.ref(r) for r in old if export.ref(r) != code]


def _insert(store: Store, cur, *, area, text, why, decision_id, code, section, enforced, applies_to, status, task_id, replaces) -> str:
    kind, name = _enforced(enforced)
    rid = store.new_id(cur, "r", "rules")
    cur.execute("INSERT INTO rules (id, area, code, section, text, why, decision_id, applies_to, enforced_kind, enforced_name, status, task_id, replaces, set_at) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (rid, area, code or None, section or None, text.strip(), (why or "").strip() or None, decision_id, applies_to, kind, name, status, task_id, replaces, now()))
    return rid


def _into_force(store: Store, cur, rule: dict) -> None:
    """Bring one rule into force, retiring the rule it replaces and any other in force under its code."""
    if rule["replaces"]:
        cur.execute("UPDATE rules SET status = 'retired', retired_at = %s WHERE id = %s AND status = 'in force'", (now(), rule["replaces"]))
    if rule["code"]:
        cur.execute("UPDATE rules SET status = 'retired', retired_at = %s WHERE code = %s AND status = 'in force' AND id <> %s", (now(), rule["code"], rule["id"]))
    cur.execute("UPDATE rules SET status = 'in force', set_at = %s WHERE id = %s", (now(), rule["id"]))


def add(store: Store, text: str, area: str = DIRECTION, why: str | None = None, decision_id: str | None = None, code: str | None = None,
        section: str | None = None, enforced: str | None = None, applies_to: str = "all", replaces: str | None = None) -> str:
    """George puts a rule in force, at once. In force at once, so a test that enforces it must already hold it on the
    game's main. A session's rule is never added: it is proposed, and waits for George (propose)."""
    _check(store, area, text, why, decision_id, code, applies_to, replaces)
    if _enforced(enforced)[0] == "test":
        from board import workspace
        _held(store, enforced, code, workspace.game_main(store), "the game's main")
    if _replaced(store, code, replaces): _unnamed(store, _replaced(store, code, replaces))
    with store.change("rule.add", None, area=area, code=code) as (cur, d):
        rid = _insert(store, cur, area=area, text=text, why=why, decision_id=decision_id, code=code, section=section, enforced=enforced,
                      applies_to=applies_to, status="proposed", task_id=None, replaces=replaces)
        cur.execute("SELECT * FROM rules WHERE id = %s", (rid,)); _into_force(store, cur, cur.fetchone())
        d["rule"] = rid
    return rid


def propose(store: Store, task_id: str, text: str, area: str, why: str | None = None, code: str | None = None, section: str | None = None,
            enforced: str | None = None, applies_to: str = "all", replaces: str | None = None, decision_id: str | None = None) -> str:
    """A session writes a rule for its task, in any area. It is a proposal until George accepts its words (accept)."""
    t = tasks.get(store, task_id)
    if t["status"] == "closed": raise Refused("%s is closed: a proposal belongs to a task still being worked" % t["id"])
    _check(store, area, text, why, decision_id, code, applies_to, replaces)
    if _enforced(enforced)[0] == "test":              # it lands with the task's pull request: its test is in the task's work
        from board import workspace
        folder = tasks._session_folder(store, t["id"])
        _held(store, enforced, code, folder or workspace.game_main(store), "this session's workspace" if folder else "the game's main")
    with store.change("rule.propose", t["id"], area=area, code=code, replaces=replaces) as (cur, d):
        d["rule"] = _insert(store, cur, area=area, text=text, why=why, decision_id=decision_id, code=code, section=section, enforced=enforced,
                            applies_to=applies_to, status="proposed", task_id=t["id"], replaces=replaces)
    return d["rule"]


def proposals(store: Store, task_ids: list[str] | None = None, accepted: bool | None = None) -> list[dict]:
    """The proposals, of these tasks or of all; accepted True for those George has accepted (which wait for their task
    to land), False for those still waiting for him."""
    if task_ids is not None and not task_ids: return []
    where = "status = 'proposed'" + {None: "", True: " AND accepted_at IS NOT NULL", False: " AND accepted_at IS NULL"}[accepted]
    if task_ids is None: return store.all("SELECT * FROM rules WHERE %s ORDER BY set_at, id" % where)
    marks = ", ".join(["%s"] * len(task_ids))
    return store.all("SELECT * FROM rules WHERE %s AND task_id IN (%s) ORDER BY set_at, id" % (where, marks), *task_ids)


def accept(store: Store, rule_id: str | None = None, task_id: str | None = None, text: str | None = None) -> dict[str, list[str]]:
    """George accepts a proposal, in his own words if he gives them (text), or every proposal of one task. One whose
    task has closed comes into force at once; one whose task is still open comes into force when its task lands.
    Returns the ids of each: {"in force": [...], "on landing": [...]}."""
    if text is not None:
        if not rule_id: raise Refused("a proposal is reworded one at a time: board rule accept <rule> --text <its words>")
        tasks._text("the rule's text (--text)", text)
    rows = [get(store, rule_id)] if rule_id else proposals(store, [tasks.get(store, task_id)["id"]], accepted=False)
    if not rows: raise Refused("there is no proposal to accept")
    for r in rows:
        if r["status"] != "proposed": raise Refused("%s is %s, not proposed" % (r["id"], r["status"]))
        if r["accepted_at"] and text is None: raise Refused("%s is accepted already: it comes into force when %s lands" % (r["id"], r["task_id"]))
    closed = {r["id"]: not r["task_id"] or store.one("SELECT status FROM tasks WHERE id = %s", r["task_id"])["status"] == "closed" for r in rows}
    for r in rows:
        if not closed[r["id"]]: continue          # in force now: its test must hold it on the game's main, as George's own (6.2)
        if r["enforced_kind"] == "test":
            from board import workspace
            _held(store, "test:" + r["enforced_name"], r["code"], workspace.game_main(store), "the game's main")
        if _replaced(store, r["code"], r["replaces"]): _unnamed(store, _replaced(store, r["code"], r["replaces"]))
    out: dict[str, list[str]] = {"in force": [], "on landing": []}
    with store.change("rule.accept", rules=[r["id"] for r in rows], reworded=text is not None) as (cur, _):
        for r in rows:
            if text is not None: cur.execute("UPDATE rules SET text = %s WHERE id = %s", (text.strip(), r["id"]))
            cur.execute("UPDATE rules SET accepted_at = %s WHERE id = %s", (now(), r["id"]))
            if closed[r["id"]]: _into_force(store, cur, r); out["in force"].append(r["id"])
            else: out["on landing"].append(r["id"])
    return out


def refuse(store: Store, rule_id: str) -> None:
    """George refuses a proposal: it is dropped, and never comes into force."""
    r = get(store, rule_id)
    if r["status"] != "proposed": raise Refused("%s is %s, not proposed" % (r["id"], r["status"]))
    with store.change("rule.refuse", r["task_id"], rule=r["id"]) as (cur, _):
        cur.execute("UPDATE rules SET status = 'dropped', retired_at = %s WHERE id = %s", (now(), r["id"]))


def landed(store: Store, cur, task_ids: list[str]) -> list[str]:
    """Inside a landing's change: the proposals of these tasks that George has accepted come into force. The rest stay
    proposals, waiting for him."""
    marks = ", ".join(["%s"] * len(task_ids))
    cur.execute("SELECT * FROM rules WHERE status = 'proposed' AND accepted_at IS NOT NULL AND task_id IN (%s) ORDER BY set_at, id" % marks, task_ids)
    rows = list(cur.fetchall())
    for r in rows: _into_force(store, cur, r)
    return [r["id"] for r in rows]


def dropped(store: Store, cur, task_ids: list[str]) -> None:
    """Inside a change: these tasks' work was not merged, so their proposals are dropped."""
    marks = ", ".join(["%s"] * len(task_ids))
    cur.execute("UPDATE rules SET status = 'dropped', retired_at = %%s WHERE status = 'proposed' AND task_id IN (%s)" % marks, (now(), *task_ids))


def retire(store: Store, rule_id: str, task_id: str | None = None) -> None:
    r = get(store, rule_id)
    if r["status"] != "in force": raise Refused("%s is %s: only a rule in force can be retired" % (r["id"], r["status"]))
    from board import export
    _unnamed(store, [export.ref(r)])
    with store.change("rule.retire", task_id, rule=r["id"]) as (cur, d):
        cur.execute("UPDATE rules SET status = 'retired', retired_at = %s WHERE id = %s", (now(), r["id"]))


def own(role: str, area: str) -> bool:
    """Is this one of the areas a role's sessions may retire a rule of? George's direction is no role's."""
    return area != DIRECTION and area in areas_of(role)


def in_force(store: Store, role: str | None = None, area: str | None = None, extra: list[str] | None = None,
             accepted: bool | None = None) -> list[dict]:
    """The rules in force: for one role (its areas and George's direction, for everyone or that role), or for one area.
    extra names tasks whose proposals count as in force, replacing what they replace: those George accepted (accepted
    True: a batch's own), or all of them (a review's own)."""
    rows = store.all("SELECT * FROM rules WHERE status = 'in force' ORDER BY area, section, code, set_at, id")
    if extra:
        new = proposals(store, extra, accepted=accepted or None); gone = {r["replaces"] for r in new if r["replaces"]} | {r["code"] for r in new if r["code"]}
        rows = [r for r in rows if r["id"] not in gone and (not r["code"] or r["code"] not in gone)] + new
    if role is not None:
        mine = set(areas_of(role)); rows = [r for r in rows if r["area"] in mine and r["applies_to"] in ("all", role)]
    if area is not None: rows = [r for r in rows if r["area"] == area]
    return sorted(rows, key=lambda r: (r["area"], r["section"] or "", r["code"] or "~", str(r["set_at"]), r["id"]))


def history(store: Store, rule_id: str) -> list[dict]:
    """Every version of a rule, from Dolt's history of the table."""
    return store.all("SELECT commit_hash, committer, commit_date, status, text, why, enforced_kind, enforced_name FROM dolt_history_rules WHERE id = %s ORDER BY commit_date", rule_id)


def label(r: dict) -> str:
    how = {"test": "test %s" % r["enforced_name"], "zone": "zone check %s" % r["enforced_name"], "judged": "judged"}.get(r["enforced_kind"], "not yet named")
    return "%s%s  [%s; enforced by %s]" % (r["code"] + ". " if r["code"] else "", r["text"], r["area"], how)
