"""Rule records: one rule of the game, or of George's direction, per record. Decision record 0016.
Spec: docs/reference/specs/rules.md."""
from __future__ import annotations

import re

from board import records, roster, tasks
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
    batch writes never name a test the game lacks, which would fail every pull request's CI (the game's
    Tools/ci/check_rule_tests.py)."""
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
    marker would name a rule not in force, which fails the game's batches (the game's Tools/ci/check_rule_tests.py)."""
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


def _into_force(store: Store, cur, rule: dict) -> bool:
    """Bring one rule into force, retiring the rule it replaces and any other in force under its code. Only a rule
    still proposed: False, and nothing changed, for one dropped or in force meanwhile."""
    cur.execute("UPDATE rules SET status = 'in force', set_at = %s WHERE id = %s AND status = 'proposed'", (now(), rule["id"]))
    if cur.rowcount != 1: return False
    if rule["replaces"]:
        cur.execute("UPDATE rules SET status = 'retired', retired_at = %s WHERE id = %s AND status = 'in force'", (now(), rule["replaces"]))
    if rule["code"]:
        cur.execute("UPDATE rules SET status = 'retired', retired_at = %s WHERE code = %s AND status = 'in force' AND id <> %s", (now(), rule["code"], rule["id"]))
    return True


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
    """The proposals, of these tasks or of all; accepted True for those George has accepted (which wait for their task's
    work to land), False for those still waiting for him."""
    if task_ids is not None and not task_ids: return []
    where = "status = 'proposed'" + {None: "", True: " AND accepted_at IS NOT NULL", False: " AND accepted_at IS NULL"}[accepted]
    if task_ids is None: return store.all("SELECT * FROM rules WHERE %s ORDER BY set_at, id" % where)
    marks = ", ".join(["%s"] * len(task_ids))
    return store.all("SELECT * FROM rules WHERE %s AND task_id IN (%s) ORDER BY set_at, id" % (where, marks), *task_ids)


LOCK = "rules"                                 # held by an edit of a proposal, and by a batch while it checks its pages and moves main
LOCK_WAIT = 120


def _locked(what: str):
    """Hold the rules' lock, so George's edit of a proposal and a batch moving main to its pages never cross."""
    from board import locks
    held = locks.hold(LOCK, LOCK_WAIT, what=what)
    if not held: raise Refused("the board is bringing rules into force (a batch moving the game's main, or a task closing); try again in a moment")
    return held


def _ready(store: Store, r: dict) -> None:
    """Refused unless this proposal may come into force at once: its test holds it on the game's main, as George's own
    rule must (6.2), and no test there names a rule it retires under another code."""
    if r["enforced_kind"] == "test":
        from board import workspace
        _held(store, "test:" + r["enforced_name"], r["code"], workspace.game_main(store), "the game's main")
    if _replaced(store, r["code"], r["replaces"]): _unnamed(store, _replaced(store, r["code"], r["replaces"]))


BUSY = "the board was busy with the rules as its task closed, so it was never checked against the game's main"


def _pushing(store: Store, rows: list[dict]) -> None:
    """Refused while a batch that carries one of these proposals is moving the game's main: from just before its push
    until its rules are in force, which a pass after a stop mid-way finishes. Then what main carries of a proposal and
    what the store holds never part, whenever the process stops (4.4)."""
    from board import batch
    b = batch.state(records.path_setting(store, "game_repo")).get("batch") or {}
    if not b.get("pushing"): return
    carried = set(b.get("carried", b.get("members") or []))
    for r in rows:
        if r["task_id"] in carried:
            raise Refused("%s is on the rules pages of a batch moving the game's main (pull request %s): its words can't change until "
                          "that batch has landed or been dropped; try again after the next landing pass" % (r["id"], b.get("pr")))


def _closed(store: Store, r: dict) -> bool:
    return not r["task_id"] or store.one("SELECT status FROM tasks WHERE id = %s", r["task_id"])["status"] == "closed"


def _now_ok(store: Store, rows: list[dict], closed: dict) -> dict[str, bool]:
    """For each proposal being accepted: True when it may come into force at once, False when it waits for its open
    task's work to land. Refused for one of a closed task that may not: nothing will land it."""
    now_ok = {}
    for r in rows:
        try: _ready(store, r); now_ok[r["id"]] = True
        except Refused:
            if closed[r["id"]]: raise                    # nothing will land it: it may come into force now, or not at all
            now_ok[r["id"]] = False                      # its enforcement is in its task's work: it lands with it
    return now_ok


def _accept_in(store: Store, cur, rows: list[dict], now_ok: dict, out: dict, text: str | None = None) -> None:
    for r in rows:
        if text is not None: cur.execute("UPDATE rules SET text = %s WHERE id = %s", (text.strip(), r["id"]))
        cur.execute("UPDATE rules SET accepted_at = %s WHERE id = %s", (now(), r["id"]))
        if now_ok[r["id"]] and _into_force(store, cur, r): out["in force"].append(r["id"])
        else: out["on landing"].append(r["id"])


def _refusal_note(store: Store, r: dict) -> str | None:
    """What a refused proposal's task's branch must still change, when a test there names it: None when nothing."""
    if r["enforced_kind"] != "test" or _closed(store, r): return None
    from board import export
    return ("Its task %s has the test %s name it (rule: %s): that pull request is left out of batches until the marker is taken out, "
            "and its owner is sent a task to take it out when it next comes up for a batch" % (r["task_id"], r["enforced_name"], export.ref(r)))


def accept(store: Store, rule_id: str | None = None, task_id: str | None = None, text: str | None = None) -> dict[str, list[str]]:
    """George accepts a proposal, in his own words if he gives them (text), or every proposal of one task. It comes into
    force at once, with his words, wherever it may on the game's main as it stands (6.2), whether its task is open or
    closed. Only one of an open task whose enforcement needs that task's unmerged work (its test is not on main yet,
    or a test there still names the rule it retires) waits, and comes into force when its task lands. Returns the
    ids of each: {"in force": [...], "on landing": [...]}."""
    if text is not None:
        if not rule_id: raise Refused("a proposal is reworded one at a time: board rule accept <rule> --text <its words>")
        tasks._text("the rule's text (--text)", text)
    held = _locked("accepting a rule")
    try:
        rows = [get(store, rule_id)] if rule_id else proposals(store, [tasks.get(store, task_id)["id"]], accepted=False)
        if not rows: raise Refused("there is no proposal to accept")
        _pushing(store, rows)
        closed = {r["id"]: _closed(store, r) for r in rows}
        for r in rows:
            if r["status"] != "proposed": raise Refused("%s is %s, not proposed" % (r["id"], r["status"]))
            if r["accepted_at"] and text is None and not closed[r["id"]]:
                raise Refused("%s is accepted already: it comes into force when %s lands" % (r["id"], r["task_id"]))
        now_ok = _now_ok(store, rows, closed)
        out: dict[str, list[str]] = {"in force": [], "on landing": []}
        with store.change("rule.accept", rules=[r["id"] for r in rows], reworded=text is not None) as (cur, _):
            _accept_in(store, cur, rows, now_ok, out, text)
        return out
    finally: held.release()


def refuse(store: Store, rule_id: str) -> str | None:
    """George refuses a proposal: it is dropped, and never comes into force. Returns what its task's branch must still
    change, when a test there names it: None when nothing."""
    held = _locked("refusing a rule")
    try:
        r = get(store, rule_id)
        if r["status"] != "proposed": raise Refused("%s is %s, not proposed" % (r["id"], r["status"]))
        _pushing(store, [r])
        with store.change("rule.refuse", r["task_id"], rule=r["id"]) as (cur, _):
            cur.execute("UPDATE rules SET status = 'dropped', retired_at = %s WHERE id = %s", (now(), r["id"]))
    finally: held.release()
    return _refusal_note(store, r)


def decide(store: Store, accept_ids: list[str], refuse_ids: list[str], kind: str, task_id: str | None, write) -> dict:
    """George's answer to a question decides the proposals it put to him (questions 2.5): its accepts, as worded, its
    refusals and the answer itself (write(cur, details)) are one change, under the rules' lock, all or none. Each is
    read afresh under the lock: one decided elsewhere meanwhile (accepted, refused, or in force) is left as it is. An
    accept that can't come into force (its task closed, its test not on the game's main) refuses the whole answer.
    Returns {"in force", "on landing", "refused", "notes", "decided before"}."""
    held = _locked("answering a question")
    try:
        rows = {i: get(store, i) for i in [*accept_ids, *refuse_ids]}
        waiting = {i for i, r in rows.items() if r["status"] == "proposed" and r["accepted_at"] is None}
        yes = [rows[i] for i in accept_ids if i in waiting]; no = [rows[i] for i in refuse_ids if i in waiting]
        _pushing(store, yes + no)
        now_ok = _now_ok(store, yes, {r["id"]: _closed(store, r) for r in yes})
        out = {"in force": [], "on landing": [], "refused": [r["id"] for r in no], "notes": [],
               "decided before": [i for i in rows if i not in waiting]}
        with store.change(kind, task_id) as (cur, d):
            _accept_in(store, cur, yes, now_ok, out)
            for r in no: cur.execute("UPDATE rules SET status = 'dropped', retired_at = %s WHERE id = %s", (now(), r["id"]))
            d["decided"] = {"accepted": [r["id"] for r in yes], "refused": out["refused"], "decided before": out["decided before"]}
            write(cur, d)
    finally: held.release()
    out["notes"] = [n for n in (_refusal_note(store, r) for r in no) if n]
    return out


def closed_alone(store: Store, task_id: str) -> list[str]:
    """After a task closed with nothing to merge: the proposals George accepted while it was open, which waited for it to
    land, come into force now, as one he accepts once its task has closed does. One that may not yet (its test does not
    hold it on the game's main) waits for him again. Under the rules' lock, reading them afresh: one he refused or
    reworded meanwhile is taken as it now stands. Returns the ids brought into force."""
    t = store.one("SELECT origin, pull_request, status FROM tasks WHERE id = %s", task_id)
    if not t or t["status"] != "closed" or t["origin"] == "review" or t["pull_request"] is not None: return []
    from board import locks
    held = locks.hold(LOCK, LOCK_WAIT, what="bringing a closed task's accepted rules into force")
    try:
        rows = proposals(store, [task_id], accepted=True)
        if not rows: return []
        ok, back, why = [], [], {}
        for r in rows:
            try: _ready(store, r)
            except Refused as e: back.append(r); why[r["id"]] = str(e)
            else:
                if held: ok.append(r)
                else: back.append(r); why[r["id"]] = BUSY       # the lock not had: none comes into force unseen; each waits for George
        with store.change("rule.closed_alone", task_id, waiting=[r["id"] for r in back], returned=why) as (cur, d):
            marks = ", ".join(["%s"] * len(rows))
            cur.execute("SELECT * FROM rules WHERE status = 'proposed' AND accepted_at IS NOT NULL AND id IN (%s)" % marks, [r["id"] for r in rows])
            still = {r["id"]: r for r in cur.fetchall()}  # as they stand now: one refused since is dropped, one reworded has his new words
            d["rules"] = [r["id"] for r in ok if r["id"] in still and _into_force(store, cur, still[r["id"]])]
            for r in back: cur.execute("UPDATE rules SET accepted_at = NULL WHERE id = %s AND status = 'proposed'", (r["id"],))
        return d["rules"]
    finally:
        if held: held.release()


def landed(store: Store, cur, task_ids: list[str], checked: dict[str, str | None] | None = None,
           returned: dict[str, str] | None = None) -> list[str]:
    """Inside a change: the work of these tasks has reached the game's main, so the proposals of theirs that George has
    accepted come into force. The rest stay proposals, waiting for him. checked, for work that reached main by no
    batch of the board's (a pull request George merged by hand): what checking each accepted proposal against the
    game's main found (checking), None for one that may come into force. Only those come into force; any other is
    George's again, and why is put in returned. Returns the ids brought into force."""
    if not task_ids: return []
    marks = ", ".join(["%s"] * len(task_ids))
    cur.execute("SELECT * FROM rules WHERE status = 'proposed' AND accepted_at IS NOT NULL AND task_id IN (%s) ORDER BY set_at, id" % marks, task_ids)
    out = []
    for r in cur.fetchall():
        if checked is not None and checked.get(r["id"], BUSY) is not None:       # one not checked is not brought in unseen
            cur.execute("UPDATE rules SET accepted_at = NULL WHERE id = %s AND status = 'proposed'", (r["id"],))
            if returned is not None: returned[r["id"]] = checked.get(r["id"], BUSY)
        elif _into_force(store, cur, r): out.append(r["id"])
    return out




def checking(store: Store, task_ids: list[str]) -> dict[str, str | None]:
    """Hold the rules' lock first. Each accepted proposal of these tasks, checked against the game's main as it stands
    after their work merged by hand, as a proposal George accepts is (6.2): None for one that may come into force, or
    why it may not (its test is not on main, or doesn't name it, or a test there names the rule it retires)."""
    out: dict[str, str | None] = {}
    for r in proposals(store, task_ids, accepted=True):
        try: _ready(store, r); out[r["id"]] = None
        except Refused as e: out[r["id"]] = str(e)
    return out


def dropped(store: Store, cur, task_ids: list[str]) -> None:
    """Inside a change: these tasks' work was not merged, so their proposals are dropped."""
    if not task_ids: return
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
