"""What a session is given: its system prompt (who it is, its craft, its kind of work) and its first message (the task).
Built here in code from the roster, the skill files and the store. Spec: docs/reference/specs/runner.md, 3."""
from __future__ import annotations

import json, os

from board import messages, questions, records, roster, rules as rulebook
from board.store import Refused, Store


def skill_text(path: str) -> str:
    """A skill file without its front matter."""
    with open(path) as f: text = f.read()
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1: text = text[end + 5:]
    return text.strip()


def skill_folders(role: dict) -> list[str]:
    return sorted({os.path.dirname(os.path.join(roster.ROOT, s)) for s in role.get("skills", [])})


def role_text(role: dict) -> list[str]:
    """Who a role is and how its craft is done: its identity and its skill files."""
    parts = [role["identity"]]
    for s in role.get("skills", []):
        path = os.path.join(roster.ROOT, s)
        parts.append(messages.SKILL_FILES.format(folder=os.path.dirname(path)) + "\n\n" + skill_text(path))
    return parts


def work_page(store: Store, kind: str, folder: str | None = None) -> str:
    """The game repo's page on a kind of work (copy or design): from the folder when it is a game workspace, otherwise
    from main in the game's checkout."""
    rel = records.setting(store, kind + "_page")
    try:
        with open(os.path.join(folder or "", rel)) as f: page = f.read().strip()
    except OSError:
        from board import workspace
        try: page = workspace.git(records.path_setting(store, "game_repo"), "show", workspace.MAIN + ":" + rel)
        except workspace.GitFailed:
            raise Refused("the %s_page setting names %s, which is not in the game repo" % (kind, rel))
    return messages.WORK_PAGE.format(kind=kind, path=rel) + "\n\n" + page


def system_prompt(store: Store, board, task: dict, role: dict, folder: str) -> str:
    """Who the session is, how its craft is done, and what kind of work this is. Nothing about this task."""
    parts = role_text(role)
    kind = board.work_page(task["id"])
    if kind: parts.append(work_page(store, kind, folder))
    return "\n\n".join(parts) + "\n"


def task_text(store: Store, board, task: dict, role_name: str) -> str:
    """The task as a session reads it: the task, what it sits under, George's answers, and the rules in force."""
    parts = ["# Task %s: %s\n\n%s" % (task["id"], task["title"], task["body"].strip())]
    above, t = [], board.tasks[task["id"]]
    while t["parent_id"]:
        t = board.tasks[t["parent_id"]]
        above.append("- %s: %s (%s)" % (t["id"], t["title"], board.stage_of(t["id"])))
    if above: parts.append(messages.UNDER + "\n" + "\n".join(above))
    for q in questions.of_task(store, task["id"]):
        if q["state"] == "answered":
            parts.append(messages.ANSWERED.format(title=q["title"], body=q["body"].strip(), answer=q["answer"].strip()) + put_to_george(store, q))
    from board import tasks
    held = tasks.held_findings(store, task["id"])
    if held: parts.append(messages.HELD_FINDINGS.format(reviewed=held[0]["task_id"], list=finding_list(held)))
    rules = rulebook.in_force(store, role=role_name)
    if rules: parts.append(rule_list(rules))
    return "\n\n".join(parts)


def put_to_george(store: Store, q: dict) -> str:
    """The proposals a question put to George, each with its words and how it stands now; empty when it put none."""
    put = questions.proposals_of(store, q)
    if not put: return ""
    return "\n\n" + "\n".join([messages.PUT_TO_GEORGE] + [messages.PUT_ONE.format(id=r["id"], rule=rulebook.label(r), standing=questions.standing(r)) for r in put])


def finding_list(findings: list[dict]) -> str:
    """Findings as a session or a reviewer reads them: each by its id and severity, with its text."""
    return "\n\n".join("%s (%s). %s" % (f["id"], f["severity"], f["text"].strip()) for f in findings)


def rule_list(rules: list[dict]) -> str:
    """The rules in force, by area, as a session or a reviewer reads them."""
    out, area = [messages.RULES], None
    for r in rules:
        if r["area"] != area: area = r["area"]; out.append("\n" + messages.RULE_AREA.format(area=area))
        out.append("- " + rulebook.label(r))
    return "\n".join(out)


def first_message(store: Store, board, task: dict, role_name: str, earlier: int = 0, branch: str = "") -> str:
    parts = [task_text(store, board, task, role_name)]
    if earlier: parts.append(messages.EARLIER_WORK.format(n=earlier, branch=branch))
    sent = store.all("SELECT id, task_id FROM findings WHERE fix_task_id = %s AND state = 'open' ORDER BY id", task["id"]) if task["origin"] == "review" else []
    if sent:
        from board import tasks
        children = ", ".join(c["id"] for c in tasks.split_children(store, sent[0]["task_id"])) or messages.NO_SPLIT_CHILDREN
        parts.append(messages.ANSWER_FINDINGS.format(ids=", ".join(f["id"] for f in sent), reviewed=sent[0]["task_id"], children=children))
    if task["origin"] == "review" and task["parent_id"]:
        rounds = earlier_rounds(store, task)
        if rounds: parts.append(rounds)
    parts.append(messages.FOOTER.format(task=task["id"]))
    return "\n\n".join(parts) + "\n"


def earlier_rounds(store: Store, fix: dict) -> str:
    """For a fix task, each earlier round of its task's review that sent work back: the findings it sent, what the
    review after it said of each, and what its fix said it did. Empty for a first round's fix."""
    events = [json.loads(e["details"] or "{}") for e in
              store.all("SELECT details FROM events WHERE kind = 'review.done' AND task_id = %s ORDER BY id", fix["parent_id"])]
    made = {t["id"]: t for t in store.all("SELECT id, outcome FROM tasks WHERE parent_id = %s AND origin = 'review'", fix["parent_id"])}
    out = []
    for i, e in enumerate(events):
        f_id = e.get("fix_task")
        if f_id == fix["id"]: break                # the round that filed this fix, and none after it
        if not f_id or f_id not in made: continue
        after = {x["id"]: x for x in (events[i + 1].get("earlier") or [])} if i + 1 < len(events) else {}
        lines = []
        for fid in e.get("sends_back") or []:
            f = store.one("SELECT id, severity, text, state, fix_task_id FROM findings WHERE id = %s", fid)
            if not f: continue
            lines.append(messages.EARLIER_FINDING.format(id=f["id"], severity=f["severity"], title=f["text"].strip().split("\n")[0]))
            said = after.get(fid)
            if said: lines.append((messages.NEXT_RESOLVED if said["state"] == "resolved" else messages.NEXT_OPEN).format(note=said.get("note", "")).rstrip())
            if f["state"] == "accepted" and f["fix_task_id"]: lines.append(messages.NOW_HELD.format(task=f["fix_task_id"]))   # a split-off task took it (or, in a review before adr/0025, a follow-up)
        out.append(messages.EARLIER_ROUND.format(round=e.get("round"), fix=f_id, findings="\n".join(lines),
                                                 outcome=(made[f_id]["outcome"] or messages.FIX_SAID_NOTHING).strip()))
    return messages.EARLIER_ROUNDS.format(reviewed=fix["parent_id"], rounds="\n\n".join(out)) if out else ""


def talk_message(store: Store, board, task: dict, role_name: str) -> str:
    parts = [messages.TALK, task_text(store, board, task, role_name)]
    for q in questions.of_task(store, task["id"]):
        if q["state"] == "open": parts.append(messages.WAITING.format(title=q["title"], body=q["body"].strip()) + put_to_george(store, q))
    return "\n\n".join(parts) + "\n"
