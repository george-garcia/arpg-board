"""The board's commands. Every button on the board's page runs one of these; so does every script."""
from __future__ import annotations

import argparse, json, os, signal, subprocess, sys, threading, uuid

from board import context, importer, landing, locks, messages, migrations, reviews, questions, records, roster, runlog, runner, session, tasks, tree, usage, workspace
from board.store import Refused, Store


def _body(a) -> str | None:
    if getattr(a, "body_file", None):
        if a.body_file == "-": return sys.stdin.read()
        try:
            with open(a.body_file, encoding="utf-8") as f: return f.read()
        except OSError as e: raise Refused("can't read %s: %s" % (a.body_file, e.strerror))
    return getattr(a, "body", None)


def _warn_similar(s, title, made):
    for x in tasks.similar(s, title):
        if x["id"] != made: print("  note: %s looks similar: %s" % (x["id"], x["title"]))


def c_init(s, a):
    import pymysql
    c = pymysql.connect(host=s.host, port=s.port, user=s.user, autocommit=True)
    c.cursor().execute("CREATE DATABASE IF NOT EXISTS `%s`" % s.database); c.close()
    if s.all("SHOW TABLES"): raise Refused("the store already has its tables")
    s.create_schema(); print("The store's tables are made.")

def c_rewrite(s, a):
    tasks.rewrite(s, a.task, _body(a), a.title); print("Reworded. board show %s --before prints what it said." % a.task)

def c_repo(s, a): tasks.set_repo(s, a.task, a.value); print("%s now works in the %s repo." % (a.task, a.value))

def c_needs(s, a):
    if "none" in a.need and len(a.need) > 1: raise Refused("'none' clears a task's needs and is given alone")
    tasks.set_needs(s, a.task, [n for n in a.need if n != "none"])
    t = tasks.get(s, a.task); print("%s now needs %s." % (t["id"], ", ".join(tasks.needs_of(t)) or "nothing"))

def c_as(s, a):
    code = locks.share(locks.CODE, locks.CODE_WAIT)    # as board talk does: the checkout does not move under the session
    if not code: raise Refused("the board's own checkout is being brought up to main; try again in a minute")
    try: _as(s, a, code)                               # held from the roster's read through Claude's exit
    finally: code.release()

def _as(s, a, code):
    roles = roster.load(); roster.check_owner(a.role, roles); r = roles[a.role]
    if not r.get("identity"): raise Refused("%s has no agent here yet (on the roster it is '%s')" % (a.role, r["status"]))
    folder = os.getcwd() if a.where == "here" else records.path_setting(s, a.where + "_repo")
    parts = context.role_text(r) + ([context.work_page(s, a.work)] if a.work else [])
    prompt = os.path.join(locks.state_dir("sessions"), a.role + ".md")
    with open(prompt, "w") as f: f.write("\n\n".join(parts) + "\n")
    env = {k: v for k, v in os.environ.items() if k not in ("BOARD_RUN", "BOARD_TASK", "BOARD_RUN_DIR")}
    subprocess.call([os.environ.get("BOARD_CLAUDE", "claude"), "--append-system-prompt-file", prompt,
                     "--settings", json.dumps({"permissions": {"additionalDirectories": context.skill_folders(r)}})], cwd=folder, env=env,
                    pass_fds=(code.fd,))    # Claude holds the shared lock too, until it exits, however the command ends

def c_new(s, a):
    t = tasks.new(s, a.title, _body(a), a.owner, page=a.page, parent=a.parent, work=a.work, needs=a.needs or (), repo=a.repo)
    print(t); _warn_similar(s, a.title, t)

def c_file(s, a):
    t = tasks.file(s, a.title, _body(a), a.owner, from_task=a.from_task, needs=a.needs or (), repo=a.repo)
    print("%s  filed under %s" % (t, tasks.get(s, t)["parent_id"])); _warn_similar(s, a.title, t)

def c_split(s, a):
    t = tasks.split(s, a.title, _body(a), a.why, a.checked, from_task=a.from_task, needs=a.needs or (), answers=a.answer or ())
    print("%s  holds the rest of %s, and waits for it" % (t, tasks.get(s, t)["parent_id"]))

def c_done(s, a):
    r = tasks.done(s, a.task, a.outcome, a.answer or ())
    print("Outcome recorded." if r == "recorded" else "Closed.")

def c_ask(s, a):
    if a.rules:
        print(questions.__doc__.split("\n\n", 1)[1].strip() + "\n\nThe sections, in order: " + ", ".join(questions.SECTIONS)
              + ".\nPlain English; task ids, paths and code only on a last References line; about 150 to 400 words.\n"
              + questions.PROPOSALS_RULE + "\n\n" + questions.TEMPLATE)
        return
    if not a.title: raise Refused("the question's title is missing (--title)")
    q = questions.ask(s, a.task, a.title, _body(a) or "", a.proposal)
    print("%s  asked. George answers on the board; the answer will be in this task's next session." % q)

def c_answer(s, a):
    text = a.text
    if a.file:
        with open(a.file, encoding="utf-8") as f: text = f.read()
    got = questions.answer(s, a.question, text, a.accept, a.refuse, a.leave); t = got["task"]
    for key, said in (("in force", "In force: %s"), ("on landing", "Accepted, in force when its task lands: %s"), ("refused", "Refused: %s"),
                      ("left", "Left waiting for you: %s"), ("decided before", "Decided before this answer, and left as it is: %s")):
        if got[key]: print(said % ", ".join(got[key]))
    for note in got["notes"]: print(note)
    b = tasks.Board(s); order = b.queue()          # marked by George, or under standing orders that are on: at the queue's head
    if t in order:
        held = next(x["held"] for x in runner.queue_view(s, b) if x["task"] == t)
        print("Answered. %s is back in the queue, at its head after any review fixes: %d of %d.%s" % (t, order.index(t) + 1, len(order),
              " Passed over now: %s." % held if held else ""))
    else: print("Answered. %s is now: %s. It is not queued: start it, or queue it, when you want it to go on." % (t, b.stage_of(t)))
    for line in runner.started(runner.dispatch(s)): print(line)

def c_questions(s, a):
    qs = questions.open_ones(s)
    if not qs: print("No question is waiting.")
    for q in qs: print("%s  %s\n    holds %s  %s\n    asked %s" % (q["id"], q["title"], q["task_id"], q["task_title"], q["asked_at"]))

def c_show(s, a):
    i = a.id
    if i.startswith("q-"):
        q = s.one("SELECT * FROM questions WHERE id = %s", i)
        if not q: raise Refused("there is no question %s" % i)
        print("%s  %s\nholds %s; %s; asked %s by %s\n\n%s" % (q["id"], q["title"], q["task_id"], q["state"], q["asked_at"], q["asked_by"], q["body"]))
        from board import rules
        put = questions.proposals_of(s, q)
        if put: print("\nThe proposals it puts to George, which his answer decides:")
        for r in put:
            print("- %s  %s (%s)%s" % (r["id"], rules.label(r), questions.standing(r),
                                     "\n    replaces %s: %s" % (r["replaces"], rules.get(s, r["replaces"])["text"]) if r["replaces"] else ""))
        if q["answer"]: print("\nGeorge's answer (%s):\n%s" % (q["answered_at"], q["answer"]))
        return
    if i.startswith("p-"):
        p = tasks.get_page(s, i)
        print("%s  %s\norders %s; priority line %s\n\n%s" % (p["id"], p["title"], p["orders"], "none" if p["priority"] is None else "P%d" % p["priority"], p["description"] or ""))
        return
    if i[:2] in ("d-", "D-"):                     # the board's own, or one of the old studio's D-001 to D-899
        d = s.one("SELECT * FROM decisions WHERE id = %s", i)
        if not d: raise Refused("there is no decision %s" % i)
        print("%s  %s  (%s)\n\n%s\n\nReason: %s" % (d["id"], d["title"], d["decided_on"], d["words"], d["reason"] or "not recorded"))
        return
    t = tasks.get(s, i); b = tasks.Board(s)
    if getattr(a, "before", False):
        was = tasks.before(s, t["id"])
        if not was: raise Refused("%s has not been reworded" % t["id"])
        print("%s  %s\n(what it said until %s reworded it, %s)\n\n%s" % (t["id"], was["title"], was["by"], was["at"], was["body"])); return
    page, under = b.place_of(i)
    print("%s  %s" % (t["id"], t["title"]))
    print("stage: %s    owner: %s    page: %s %s" % (b.stage_of(i), t["owner"], page, b.pages[page]["title"]))
    print("under: %s    origin: %s%s" % (under or "nothing (a root of its page)", t["origin"],
                                        "    moved from under %s" % t["parent_id"] if t["parent_id"] and not under else ""))
    pr = b.inherited(i, "priority")
    print("orders: %s    priority line: %s    work page: %s    needs: %s" % (
        b.inherited(i, "orders"), "none" if pr is None else "P%d" % pr, b.work_page(i) or "none",
        ", ".join(tasks.needs_of(t)) or "nothing")
          + ("    repo: the board's" if t["repo"] == "board" else ""))
    why = b.not_ready(i)
    if why and t["status"] != "closed": print("can't start: " + "; ".join(why))
    if t["status"] != "closed": print("autopilot: " + ("may start it (standing orders %s)" % b.inherited(i, "orders") if b.autopilot_may(i) else
                                                    "may start it with its review's loop (standing orders off)" if t["origin"] == "review" else
                                                    "won't start it (standing orders off)"))
    order = b.queue()
    if t["id"] in order: print("queue: %d of %d" % (order.index(t["id"]) + 1, len(order)))
    elif t["queued_at"] is not None and t["status"] != "closed":     # running, asking or in review: out of the queue for now
        print("queue: marked by George" + ("; it goes back in once you answer" if t["status"] == "asking" or i in b.asking else
                                           "; if it asks, it goes back in once you answer" if t["status"] == "running" else ""))
    if t["source"]: print("came from: " + t["source"])
    if t["origin"] == "split": print("split because: %s\nchecked: %s" % (t["split_why"], t["split_checked"]))
    print("\n" + (t["body"] or "(no body)"))
    for q in questions.of_task(s, i):
        print("\nQuestion %s (%s): %s" % (q["id"], q["state"], q["title"]))
        if q["answer"]: print("George's answer: " + q["answer"])
    if t["outcome"]: print("\nOutcome: " + t["outcome"])
    if t["branch"]: print("\nbranch: %s%s" % (t["branch"], "    pull request: %d" % t["pull_request"] if t["pull_request"] else ""))
    for other, files in (landing.seen(t["id"]).get("clashes") or {}).items() if t["status"] == "review" else []:
        print("will clash with %s when both land: %s" % (other, ", ".join(files[:6])))
    for f in s.all("SELECT * FROM findings WHERE task_id = %s ORDER BY state = 'open' DESC, severity, id", t["id"]):
        print("finding %s  %s  %s%s  %s" % (f["id"], f["severity"], f["state"], " (in %s)" % f["fix_task_id"] if f["fix_task_id"] else "", f["text"].split("\n")[0][:140]))
    for r in s.all("SELECT * FROM runs WHERE task_id = %s ORDER BY started_at", t["id"]):
        print("session %s  %s  %s, started by %s %s; %s%s%s" % (
            r["id"][:8], r["kind"], r["role"], r["started_by"], r["started_at"], "ended: " + r["ended_as"] if r["ended_as"] else "ended" if r["ended_at"] else "not ended",
            "; peak %s tokens" % format(r["context_peak"], ",") if r["context_peak"] else "", "; $%.2f" % r["cost_usd"] if r["cost_usd"] is not None else ""))

def c_tree(s, a):
    b = tasks.Board(s); page = task = None
    if a.id:
        if a.id.startswith("p-"): page = tasks.get_page(s, a.id)["id"]
        else: task = tasks.get(s, a.id)["id"]
    print("\n".join(tree.render(b, page, task, everything=a.all, color=sys.stdout.isatty())))

def c_ready(s, a):
    b = tasks.Board(s)
    ready = b.ready_in_order()
    if not ready: print("Nothing is ready to start.")
    for t in ready:
        pr = b.inherited(t, "priority")
        print("%s  %s  [%s; %s; orders %s]" % (t, b.tasks[t]["title"][:100], b.tasks[t]["owner"], "no priority line" if pr is None else "P%d" % pr, b.inherited(t, "orders")))

def c_page(s, a):
    if a.action == "new":
        if not a.title: raise Refused("the page's title is missing (--title)")
        print(tasks.new_page(s, a.title, a.description))
    else:
        print("\n".join(l for l in tree.render(tasks.Board(s)) if l and not l.startswith(" ")) or "There are no pages.")

def c_move(s, a):
    if bool(a.page) == bool(a.back): raise Refused("say where: --page <page>, or --back to put it under its parent again")
    tasks.move(s, a.task, a.page); print("Moved.")

def c_owner(s, a): tasks.set_owner(s, a.task, a.role); print("%s now belongs to %s." % (a.task, a.role))

def c_orders(s, a):
    tasks.set_orders(s, a.target, None if a.value == "inherit" else a.value); print("Set.")
    for line in runner.started(runner.dispatch(s)): print(line)      # switched on: what it lets start may start now

def c_priority(s, a):
    if a.value != "none" and not a.value.isdigit(): raise Refused("a priority is 0 (first) to 4, or 'none' to remove the line")
    tasks.set_priority(s, a.target, None if a.value == "none" else int(a.value)); print("Set.")

def c_work(s, a): tasks.set_work(s, a.task, None if a.value == "none" else a.value); print("Set.")
def c_defer(s, a): tasks.defer(s, a.task); print("Deferred.")
def c_undefer(s, a): tasks.undefer(s, a.task); print("Open again.")
def c_flag(s, a): tasks.flag(s, a.task, " ".join(a.reason)); print("Flagged: it can't start until the flag is cleared.")
def c_unflag(s, a): tasks.flag(s, a.task, None); print("Flag cleared.")
def c_wait(s, a): tasks.add_wait(s, a.task, a.on); print("%s now waits on %s." % (a.task, a.on))
def c_unwait(s, a): tasks.remove_wait(s, a.task, a.on); print("%s no longer waits on %s." % (a.task, a.on))

def c_decide(s, a): print(records.decide(s, a.title, a.words, a.reason, a.on))

def c_rule(s, a):
    from board import rules
    task = None
    if os.environ.get("BOARD_RUN"):                # inside a session: every rule it writes is a proposal, waiting for George
        run = s.one("SELECT role FROM runs WHERE id = %s", os.environ["BOARD_RUN"]); role = run["role"] if run else ""
        task = tasks._session_task(None)
        if a.action in ("accept", "refuse"):
            raise Refused(messages.PUT_IT_TO_GEORGE)
        if a.action == "add": raise Refused("a rule a session writes is in force only once George accepts its words: board rule propose")
        if a.action == "retire":
            area = rules.get(s, a.id or "")["area"]
            if not rules.own(role, area):
                raise Refused("%s's sessions retire the rules of %s; a %s rule is %s"
                              % (role, ", ".join(rules.areas_of(role)[1:]) or "no area", area, "George's" if area == rules.DIRECTION else "another role's"))
    if a.action == "show":
        r = rules.get(s, a.id or "")
        print(rules.label(r)); print("%s  status %s%s%s%s" % (r["id"], r["status"], "; accepted by George" if r["status"] == "proposed" and r["accepted_at"] else "",
                                                          "; by " + r["task_id"] if r["task_id"] else "", "; replaces " + r["replaces"] if r["replaces"] else ""))
        if r["section"]: print("section: " + r["section"])
        print("applies to: " + r["applies_to"])
        print("why: " + (r["why"] or "set by " + str(r["decision_id"])))
        for h in rules.history(s, r["id"]): print("  %s  %s  %s" % (str(h["commit_date"])[:16], h["status"], h["committer"]))
        return
    if a.action in ("add", "propose"):
        fields = dict(text=a.text, area=a.area or rules.DIRECTION, why=a.why, code=a.code, section=a.section, enforced=a.enforced,
                      applies_to=a.role or "all", replaces=a.replaces, decision_id=a.decision)
        if a.action == "add": print(rules.add(s, **fields))
        else: print(rules.propose(s, task or tasks._session_task(a.from_task), **fields))
        return
    if a.action == "accept":
        if not a.id and not a.task: raise Refused("which proposal? board rule accept <rule>, or --task <task> for all of a task's")
        done = rules.accept(s, a.id, a.task, a.text)
        if done["in force"]: print("In force: " + ", ".join(done["in force"]))
        if done["on landing"]: print("Accepted, in force when its task lands: " + ", ".join(done["on landing"]))
        return
    if a.action == "refuse":
        if not a.id: raise Refused("which proposal? board rule refuse <rule>")
        still = rules.refuse(s, a.id); print("Refused." + (" " + still + "." if still else ""))
        return
    if not a.id: raise Refused("which rule? board rule retire <rule>")
    rules.retire(s, a.id, task); print("Retired.")

def c_rules(s, a):
    from board import rules
    if a.check:
        from board import records, rulecheck
        problems = rulecheck.check(s, workspace.game_main(s))
        print("\n".join(problems) if problems else "Every rule enforced by a test names one that exists, and every test names a rule in force.")
        if problems: raise SystemExit(1)
        return
    if a.proposed:
        rs = rules.proposals(s)
        if not rs: print("No rule is proposed.")
        for r in rs: print("%s  %s  (proposed by %s%s%s)" % (r["id"], rules.label(r), r["task_id"] or "George", "; replaces " + r["replaces"] if r["replaces"] else "",
                                                          "; accepted, in force when its task lands" if r["accepted_at"] else "; waits for George"))
        return
    rs = rules.in_force(s, role=a.role, area=a.area)
    if not rs: print("No rule is in force."); return
    area = section = None
    for r in rs:
        if r["area"] != area: area, section = r["area"], None; print("\n" + area)
        if (r["section"] or "") != (section or ""): section = r["section"]; print("  " + (section or ""))
        print("    %s  %s" % (r["id"], rules.label(r)))

def c_balance(s, a):
    from board import balance
    import datetime
    inside = bool(os.environ.get("BOARD_RUN"))
    if a.action == "import":
        if inside: raise Refused("bringing a folder of entries into the store is George's")
        if not a.folder: raise Refused("which folder? board balance import --folder <the game's Docs/BalanceLog>")
        print("Imported: " + ", ".join(balance.load_folder(s, a.folder, tuple(a.take or ()), tuple(a.overwrite or ()))) + ". The next batch writes Docs/BalanceLog/ from the board's entries."); return
    if a.action == "begin":
        if inside: raise Refused("beginning the balance log is George's")
        from board import workspace
        balance.begin(s, workspace.game_main(s)); print("Begun: the next batch writes Docs/BalanceLog/ from the board's entries."); return
    if a.action == "list":
        for e in s.all("SELECT code, entry_date, title, task_id FROM balance_entries ORDER BY entry_date DESC, created_at DESC, code"):
            print("%s  %s  %s%s" % (e["code"], e["entry_date"], e["title"], "  (" + e["task_id"] + ")" if e["task_id"] else ""))
        return
    if a.action == "show":
        e = balance.get(s, a.code or ""); print(balance.text(e), end=""); return
    task = os.environ.get("BOARD_TASK") if inside else a.task
    if a.action == "add":
        if inside and a.task not in (None, task): raise Refused("this session works %s, and can't add an entry for another task" % task)
        on = None
        if a.date:
            try: on = datetime.date.fromisoformat(a.date)
            except ValueError: raise Refused("a date is given as 2026-12-09, not %r" % a.date)
        print("Added %s. The batch that carries %s writes it into Docs/BalanceLog/." % (
            balance.add(s, a.title or "", _body(a) or "", a.slug or "", task, on), "its task" if task else "it"))
        return
    if not a.code: raise Refused("which entry? board balance rewrite <code>")
    balance.rewrite(s, a.code, a.title, _body(a), task if inside else None); print("Rewritten.")


def c_ledger(s, a):
    from board import ledgers
    task = tasks._session_task(a.from_task)
    name = ledgers.add(s, a.ledger, a.kind, a.text, task, about=a.about)
    print("%s added to the %s ledger. The first batch once %s lands or closes writes it into %s." % (
        "A line about " + name if a.about else name, a.ledger, tasks.Board(s).branch_owner(task), ledgers.path(a.ledger)))


def c_settings(s, a):
    if not a.name or isinstance(records.kind_of(a.name)[0], records.Checks):
        records.read_checks_ahead(s)             # both repos read at once; a slow GitHub holds this up only CHECKS_WAIT seconds
    with records.checks_wait(records.CHECKS_WAIT): _settings(s, a)


def _settings(s, a):
    if a.name and a.value is not None:
        print("%s = %s" % (a.name, records.set_setting(s, a.name, a.value))); return
    if a.name:
        print("%s = %s" % (a.name, records.setting(s, a.name)))
        print("It is %s. It takes %s." % (records.kind_of(a.name)[0].name, records.takes(s, a.name)))
        bad = records.not_valid(s, a.name)
        if bad: print("NOT VALID, and used as it is until it is changed: " + bad)
        return
    rows = [(n, records.setting(s, n), records.SETTINGS[n][1]) for n in records.SETTINGS]
    wide = max(len(v) for _, v, _ in rows)
    for n, v, what in rows:
        print("%-16s %-*s  %s" % (n, wide, v, what))
        print("%-16s %s: it takes %s." % ("", records.SETTINGS[n][2].name, records.takes(s, n)))
        bad = records.not_valid(s, n)
        if bad: print("%-16s NOT VALID, and used as it is until it is changed: %s" % ("", bad))
    print("\nEach role's model and effort (change one with: board settings effort.lighting high; undo with inherit):")
    for name, r in roster.load().items():
        if r["status"] == "person": continue
        rs = records.role_settings(s, name)
        print("  %-22s %-18s %-7s %s" % (name, rs["model"], rs["effort"], "its own" if rs["model_own"] or rs["effort_own"] else ""))
        for field in ("model", "effort"):
            bad = records.not_valid(s, "%s.%s" % (field, name))
            if bad: print("  %-22s NOT VALID, and used as it is until it is changed: %s" % ("", bad))
    print("  A role's own model takes %s; its own effort takes %s." % (records.takes(s, "model"), records.takes(s, "effort")) + " Either may be inherit.")

def c_roster(s, a):
    roles = roster.load()
    for n, r in roles.items():
        as_ = roster.runs_as(n, roles)
        print("%-22s %-11s %s" % (n, r["status"], "" if r["status"] == "person" else "runs as " + as_ if as_ and as_ != n else "" if as_ else "can't run yet"))
    bad = roster.problems(roles)
    for b in bad: print("PROBLEM: " + b)
    if bad: raise Refused("the roster has %d problem%s" % (len(bad), "" if len(bad) == 1 else "s"))

def c_import(s, a):
    r = importer.load(s, a.file); print("Imported %d tasks onto page %s." % (r["tasks"], r["page"]))

def c_sync(s, a):
    import pymysql
    cur = s.conn.cursor()
    try: cur.execute("CALL DOLT_PUSH('origin', 'main')")
    except pymysql.err.MySQLError as e: raise Refused("the store could not be pushed to GitHub: %s" % e.args[-1])
    finally: cur.close()
    print("The store is pushed to GitHub.")

def c_docs(s, a): print(reference(), end="")


def _ended(out) -> str:
    words = {"done": "done", "split": "split", "asking": "asking George", "badly": "badly", "stopped": "stopped", "usage": "paused for usage; it resumes its own session after the reset"}[out["ended"]]
    bits = ["%s ended: %s" % (out["task"], words)]
    if out.get("pull_request"): bits.append("pull request %d" % out["pull_request"])
    if out.get("flag"): bits.append("flagged: " + out["flag"])
    if out.get("peak"): bits.append("peak %s tokens" % format(out["peak"], ","))
    if out.get("cost") is not None: bits.append("$%.2f at list prices" % out["cost"])
    return "; ".join(bits)

def c_start(s, a):
    if not a.here:                                 # it joins the queue, and starts now if it is the next that can
        out = runner.request(s, a.task, a.by)
        for line in out["started"]: print(line)
        if out.get("lines"): print("\n".join(out["lines"])); return
        print("%s is queued, %d of %d: %s. It starts when its turn comes; board status shows the queue."
              % (a.task, out["place"], out["of"], out["why"])); return
    def say(text):
        print(text, flush=True)
        if a.note:
            with open(a.note, "a") as f: f.write(text + "\n")
    try: out = runner.start(s, a.task, a.by, say, a.queued, orders=a.orders)
    except Refused as e:
        if a.note: say("refused: %s" % e)
        raise
    print(_ended(out))

def c_stop(s, a):
    runner.stop(s, a.task); print("Stopped. %s is open again and flagged as stopped; its workspace is kept." % a.task)

def c_status(s, a):
    st = runner.status(s); taken = [x for x in st["seats"] if x["task"]]; b = tasks.Board(s)
    george = [i for i, t in b.tasks.items() if t["status"] == "review" and b.waits_for_george(i)]
    print("%d of %d seats taken; %d of %d tasks in flight%s." % (len(taken), int(records.setting(s, "seats")), len(b.in_flight()), runner.wip_limit(s),
          "; %d wait%s for your merge and hold%s no place" % (len(george), "" if len(george) > 1 else "s", "" if len(george) > 1 else "s") if george else ""))
    for x in st["seats"]:
        if not x["task"]: print("  seat %d  free" % x["seat"]); continue
        bits = [x.get("role") or "", x.get("what") or "starting"]
        if x.get("context"): bits.append("%s tokens" % format(x["context"], ","))
        if x.get("silent") is not None: bits.append("last output %d s ago" % x["silent"])
        print("  seat %d  %s  %s" % (x["seat"], x["task"], "; ".join(b for b in bits if b)))
    for name, h in (("Unity Editor", st["editor"]), ("Batch Unity", st["batch_unity"])):
        print("%s: %s" % (name, "held by " + h.get("task", "?") if h else "free"))
    u = usage.view(s)
    seen = ", ".join("%s %d%%%s" % (w["name"], round(w["used"] * 100), " (resets %s)" % w["resets"] if w["resets"] else "") for w in u["windows"] if w["used"] is not None)
    print("Usage: %s; the usage stop is %s." % (seen + " as of " + u["seen"] if seen else "no reading yet", "%d%%" % u["stop"] if u["stop"] else "none"))
    if u["stopped"]: print("  Stopped until %s: %s. Nothing starts; each paused task resumes its own session then." % (u["until"], u["stopped"]))
    elif u["trial"]: print("  The window has reset: one session goes first, the rest once it reports usage under the stop.")
    q = runner.queue_view(s, b)
    print("Queue: %s" % ("empty" if not q else "%d, in the order they start" % len(q)))
    for n, x in enumerate(q, 1):
        who = "fixes %s" % x["fixes"] if x["kind"] == "fix" else ("answered; " if x["answered"] else "") + WHY_QUEUED[x["kind"]] % x
        line = "none" if x["priority"] is None else "P%d" % x["priority"]
        print("  %d  %s  %s  (%s; %s)%s" % (n, x["task"], x["title"][:70], line, who, "  passed over: " + x["held"] if x["held"] else ""))

STILL = {"fix": "a review's fix goes on with its task's review loop; board flag holds it",
         "usage": "paused for usage, it resumes as whoever started it; board flag holds it",
         "orders": "standing orders %(orders)s let it start; board orders off, or board flag, holds it"}
WHY_QUEUED = {"george": "queued by george", "orders": "standing orders %(orders)s", "usage": "paused for usage"}

def _last_run(s, task, run=None):
    rows = s.all("SELECT * FROM runs WHERE task_id = %s ORDER BY started_at", task)
    if run: rows = [r for r in rows if r["id"].startswith(run)]
    if not rows: raise Refused("%s has no session%s" % (task, " " + run if run else ""))
    return rows[-1]

def c_log(s, a):
    r = _last_run(s, a.task, a.run); path = os.path.join(locks.state_dir("runs", r["id"]), "stream.jsonl")
    if not os.path.exists(path): raise Refused("session %s left no log on this machine" % r["id"][:8])
    runlog.show(path, a.follow, lambda: r["ended_at"] is None and locks.live(a.task))

def c_talk(s, a):
    code = locks.share(locks.CODE, locks.CODE_WAIT)    # as a runner does: the checkout does not move under the talk
    if not code: raise Refused("the board's own checkout is being brought up to main; try again in a minute")
    try: _talk(s, a, code)
    finally: code.release()

def _talk(s, a, code):
    t = tasks.get(s, a.task); b = tasks.Board(s); roles = roster.load(); name = roster.runs_as(t["owner"], roles)
    if not name: raise Refused("%s's owner, %s, has no agent that can run" % (t["id"], t["owner"]))
    folder = os.path.join(records.path_setting(s, "workspaces"), workspace.branch_task(b, t["id"])["id"])
    if not os.path.isdir(folder): folder = records.path_setting(s, "game_repo")
    run = str(uuid.uuid4()); d = locks.state_dir("runs", run); prompt = os.path.join(d, "system-prompt.md")
    with open(prompt, "w") as f: f.write(context.system_prompt(s, b, t, roles[name], folder))
    with s.change("run.start", t["id"], run=run, role=name, by="george", folder=folder, talk=True) as (cur, _):
        cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, workspace) VALUES (%s, %s, 'talk', %s, 'george', %s, %s)",
                    (run, t["id"], name, records.now(), folder))
    env = dict(os.environ, BOARD_TASK=t["id"]); env.pop("BOARD_RUN", None)
    try:
        subprocess.call([os.environ.get("BOARD_CLAUDE", "claude"), "--session-id", run, "--append-system-prompt-file", prompt,
                         "--settings", json.dumps({"permissions": {"deny": ["Skill"], "additionalDirectories": context.skill_folders(roles[name])}}),
                         context.talk_message(s, b, t, name)], cwd=folder, env=env,
                        pass_fds=(code.fd,))    # Claude holds the shared lock too, until it exits, however talk ends
    finally:
        with s.change("run.end", t["id"], run=run, talk=True) as (cur, _):
            cur.execute("UPDATE runs SET ended_at = %s WHERE id = %s", (records.now(), run))

def c_review(s, a):
    out = reviews.review(s, a.task)
    if out.get("failed"): raise Refused("the review of %s failed: %s. Run it again with: board review %s" % (out["task"], out["failed"], out["task"]))
    print("Review round %d of %s: %d new finding(s)." % (out["round"], out["task"], out["new"]))
    if out["fix_task"]:
        print("Sent back as %s, which lists what to fix." % out["fix_task"])
        for line in runner.started(runner.dispatch(s)): print(line)      # its loop goes on by itself: a fix is first in the queue
    elif out["stuck"]: print("Still not clean after %d rounds. No fix task was filed; it is yours to decide." % out["round"])
    else: print("Nothing holds its pull request.")
    if out["follow_up"]: print("Minor points left open are filed as %s." % out["follow_up"])

def c_check(s, a):
    code = tasks.check(s, a.argv[1:] if a.argv[:1] == ["--"] else a.argv)
    print("board check: %s" % ("passed, and recorded" if code == 0 else "FAILED (exit %d), and recorded" % code))
    if code: raise SystemExit(code)

def c_land(s, a):
    did = landing.land(s)
    print("\n".join(did) if did else "Nothing to do.")

def c_tidy(s, a):
    removed, kept = workspace.tidy(s, a.dry_run)
    for f in removed: print("%s  %s" % ("would remove" if a.dry_run else "removed", f))
    for f, why in kept: print("kept  %s  (%s)" % (f, why))
    if not removed and not kept: print("There are no workspaces.")

def c_push(s, a): print("Pushed. %s is in review, pull request %d." % (a.task, runner.push(s, a.task)))

def c_autopilot(s, a):
    if a.switch:
        records.set_setting(s, "autopilot", a.switch)
        if a.switch == "off": print("Autopilot is off: standing orders start nothing more, and a start of theirs still making its workspace is refused. Your picks and review fixes still start."); return
        print("Autopilot is on.")
    why = runner.autopilot_stopped(s)
    if records.setting(s, "autopilot") != "on":
        print("Autopilot is off: what standing orders would start waits; your picks and review fixes still start. Switch it on with: board autopilot on")
    elif why: print("Autopilot starts nothing of its own: %s. Raise it with: board settings day_spend_cap <dollars>" % why)
    did = runner.started(runner.dispatch(s))
    print("\n".join(did) if did else "Nothing to start.")

def c_queue(s, a):
    done = tasks.queue(s, a.target); b = tasks.Board(s); order = [q["task"] for q in runner.queue_view(s, b)]
    if not done: print("Nothing more to queue: every open task of %s is queued already, or George's own." % a.target); return
    for t in done: print("%s  queued, %d of %d" % (t, order.index(t) + 1, len(order)) if t in order else "%s  queued; it goes in when it can start: %s" % (t, b.stage_of(t)))
    for line in runner.started(runner.dispatch(s)): print(line)

def c_unqueue(s, a):
    done = tasks.unqueue(s, a.target); still = tasks.still_queued(s, a.target, done); b = tasks.Board(s)
    left = {t for t, _ in still}
    if not done and not still: print("Nothing of %s is queued." % a.target); return
    for t in done:                                 # running, asking or in review: not in the queue now, and not after an answer
        if t in left: continue
        st = b.tasks[t]["status"]
        print("%s  out of the queue" % t if st in ("open", "deferred") else
              "%s  mark taken off: %s now%s" % (t, b.stage_of(t), "; after an answer it waits for you" if st in ("running", "asking") else ""))
    for t, why in still:                           # no mark keeps these in
        print("%s  still in the queue: %s" % (t, STILL[why] % {"orders": b.inherited(t, "orders")}))

def c_watch(s, a):
    found = runner.watch(s)
    for t in found: print("%s crashed: it is open again and flagged; its workspace is kept." % t)
    if not found: print("Nothing has crashed.")

def c_serve(s, a):
    from board import page, update
    httpd = page.serve(a.port)
    update.announce(page.ROOT)                     # which code this process loaded, for the landing pass to compare
    print("The board's page is at http://127.0.0.1:%d (this machine only). Ctrl-C ends it." % a.port, flush=True)
    try: httpd.serve_forever()
    except KeyboardInterrupt: pass

def c_sizes(s, a):
    from board import sizes
    print("\n".join(sizes.render(sizes.view(s, a.days))))

def c_migrate(s, a):
    if migrations.version(s) > migrations.CURRENT:     # its code expects tables this code does not make
        raise Refused("the store is at schema %d, newer than this code's %d: run the code that migrated it" % (migrations.version(s), migrations.CURRENT))
    done = migrations.migrate(s)
    print("The store is now at schema %d." % migrations.version(s) if done else "The store is already at schema %d." % migrations.version(s))


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="board", description="George's work board.")
    sub = p.add_subparsers(dest="command", metavar="<command>")
    def cmd(name, fn, help, store=True):
        c = sub.add_parser(name, help=help, description=help); c.set_defaults(fn=fn, needs_store=store); return c
    def body(c):
        c.add_argument("--body-file", metavar="FILE", help="the task's body, from a file ('-' reads standard input)")
        c.add_argument("--body", help="the task's body, given here")
    def needs(c): c.add_argument("--needs", action="append", choices=[*tasks.SHARED, *tasks.AREAS],
                                 help="something the task must have alone: the open Editor or a batch Unity run while its session runs; the content catalog, the save format or the package list until its pull request is merged")
    def repo(c): c.add_argument("--repo", choices=["game", "board"], help="the repo its sessions work in: the game's (the usual one), or the board's own for the board's code and the skills")

    c = cmd("new", c_new, "Make a task: a root on a page (a new page if none is named), or under a parent.")
    c.add_argument("--title", required=True); c.add_argument("--owner", required=True, help="the role it belongs to"); body(c)
    c.add_argument("--page", help="the page a root goes on"); c.add_argument("--parent", help="the task it goes under")
    c.add_argument("--work", choices=["copy", "design"], help="which PoE2 work page its sessions get"); needs(c); repo(c)
    c = cmd("file", c_file, "Inside a session: file work you came across, under this session's task. It waits until that task is closed.")
    c.add_argument("--title", required=True); c.add_argument("--owner", required=True, help="the role the found work belongs to"); body(c)
    c.add_argument("--from", dest="from_task", metavar="TASK", help="the task it was found in, when not inside a session"); needs(c); repo(c)
    c = cmd("split", c_split, "Inside a session: file the rest of this task's work as a child with the same owner.")
    c.add_argument("--title", required=True); body(c)
    c.add_argument("--why", required=True, help="why the work is cut here"); c.add_argument("--checked", required=True, help="what was checked before cutting")
    c.add_argument("--from", dest="from_task", metavar="TASK", help="the task being split, when not inside a session"); needs(c)
    c.add_argument("--answer", action="append", metavar="ANSWER",
                   help='for a task fixing a review\'s findings, one for each finding, as for done')
    c = cmd("done", c_done, "Record a task's outcome. Outside a session this closes it.")
    c.add_argument("task", nargs="?"); c.add_argument("--outcome", required=True, help="what was done, in a sentence or two")
    c.add_argument("--answer", action="append", metavar="ANSWER",
                   help='for a task fixing a review\'s findings, one for each finding: "<id> fixed", "<id> does not apply: <why>" or "<id> held by <task>", a task split off from the task reviewed')
    c = cmd("ask", c_ask, "Ask George a question that a task must wait for. The question is checked against his rules.")
    c.add_argument("task", nargs="?"); c.add_argument("--title", help="one plain question ending in '?'"); body(c)
    c.add_argument("--rules", action="store_true", help="print the question rules and the template")
    c.add_argument("--proposal", action="append", metavar="RULE", help="a proposal waiting for George that this question puts to him: "
                   "his answer accepts, refuses or leaves it (once for each)")
    c = cmd("answer", c_answer, "George answers a question. The answer is stored, and it accepts, refuses or leaves waiting each proposal the question puts to him. The task goes back to the queue's head, after review fixes, while his mark is on it or its standing orders are on; otherwise it waits for him to start it.")
    c.add_argument("question"); c.add_argument("--text"); c.add_argument("--file")
    for verb, what in (("accept", "accepts, as worded"), ("refuse", "refuses, which drops it"), ("leave", "leaves waiting for you")):
        c.add_argument("--" + verb, action="append", metavar="RULE", help="a proposal the question puts to you that your answer %s; "
                       "'all' for every one not given otherwise (once for each)" % what)
    cmd("questions", c_questions, "List the questions waiting for George.")
    c = cmd("show", c_show, "Show one task, question, page or decision in full."); c.add_argument("id")
    c.add_argument("--before", action="store_true", help="what a task said before it was last reworded")
    c = cmd("tree", c_tree, "Show the board: every page's trees, or one page, or one task's tree.")
    c.add_argument("id", nargs="?", help="a page or a task"); c.add_argument("--all", action="store_true", help="unfold the finished parts")
    cmd("ready", c_ready, "List the tasks that could start now, in priority order.")
    c = cmd("page", c_page, "Make a page, or list the pages."); c.add_argument("action", choices=["new", "list"])
    c.add_argument("--title"); c.add_argument("--description")
    c = cmd("move", c_move, "Move a task, with everything under it, to another page, or back under its parent.")
    c.add_argument("task"); c.add_argument("--page"); c.add_argument("--back", action="store_true")
    c = cmd("rewrite", c_rewrite, "Reword a task that hasn't started. What it said before is kept; a flag for old wording is cleared.")
    c.add_argument("task"); body(c); c.add_argument("--title", help="a new title as well")
    c = cmd("repo", c_repo, "Set which repo a task's sessions work in: the game's, or the board's own."); c.add_argument("task"); c.add_argument("value", choices=["game", "board"])
    c = cmd("needs", c_needs, "Set what a task that has never started must have alone, in place of what it needed: the open Editor or a batch Unity run while its session runs; the content catalog, the save format or the package list until its pull request is merged. 'none' clears them.")
    c.add_argument("task"); c.add_argument("need", nargs="+", metavar="need", choices=[*tasks.SHARED, *tasks.AREAS, "none"], help="any of %s, or none" % ", ".join((*tasks.SHARED, *tasks.AREAS)))
    c = cmd("as", c_as, "Open an ordinary session of your own as a role: its skill is in context and no task is attached.", store=True)
    c.add_argument("role"); c.add_argument("--in", dest="where", choices=["board", "game", "here"], default="board", help="the folder it opens in: the board's checkout (the usual one), the game's, or this one")
    c.add_argument("--work", choices=["copy", "design"], help="also give it the copy-work or design-work page")
    c = cmd("owner", c_owner, "Give a task to another role."); c.add_argument("task"); c.add_argument("role")
    c = cmd("orders", c_orders, "Set standing orders on a page or a task's tree: off, or run, copy or design, each of which lets its tasks start by themselves once ready while autopilot is on; copy and design also give its sessions that kind of work. inherit makes a task read its parent's again."); c.add_argument("target", help="a page or a task")
    c.add_argument("value", choices=["off", "run", "copy", "design", "inherit"])
    c = cmd("priority", c_priority, "Set a priority line, 0 (first) to 4, on a page or a task and everything under it.")
    c.add_argument("target", help="a page or a task"); c.add_argument("value", help="0 to 4, or none")
    c = cmd("work", c_work, "Set which PoE2 work page a task's sessions get, apart from standing orders.")
    c.add_argument("task"); c.add_argument("value", choices=["copy", "design", "none"])
    c = cmd("defer", c_defer, "Put an open task aside until it is undeferred."); c.add_argument("task")
    c = cmd("undefer", c_undefer, "Bring a deferred task back."); c.add_argument("task")
    c = cmd("flag", c_flag, "Flag a task with a reason: it can't start until the flag is cleared."); c.add_argument("task"); c.add_argument("reason", nargs="+")
    c = cmd("unflag", c_unflag, "Clear a task's flag."); c.add_argument("task")
    c = cmd("wait", c_wait, "Make a task wait until another is closed."); c.add_argument("task"); c.add_argument("--on", required=True)
    c = cmd("unwait", c_unwait, "Stop a task waiting on another."); c.add_argument("task"); c.add_argument("--on", required=True)
    c = cmd("decide", c_decide, "Record a decision: George's words, the date and the reason.")
    c.add_argument("--title", required=True); c.add_argument("--words", required=True, help="what George said"); c.add_argument("--reason")
    c.add_argument("--on", help="the date, as 2026-12-07 (today if not given)")
    c = cmd("rule", c_rule, "Add, propose, accept, refuse, retire or show a rule. A rule George adds is in force at once. A rule a session writes, in any area, is a proposal until George accepts its words, as they are or reworded; once accepted, it comes into force at once, or, when its test or what it retires is still in its open task's work, when that task lands.")
    c.add_argument("action", choices=["add", "propose", "accept", "refuse", "retire", "show"]); c.add_argument("id", nargs="?", help="the rule (or its code), for accept, refuse, retire and show")
    c.add_argument("--text", help="what the rule says: one thing, true or false on its own; for accept, George's own words for it"); c.add_argument("--area", help="the area it belongs to: direction (the default), or one a role reads, such as lighting")
    c.add_argument("--why", help="why it holds: its evidence or reason"); c.add_argument("--decision", help="the decision that set it, instead of --why")
    c.add_argument("--code", help="a short code, such as LT18"); c.add_argument("--section", help="the section of its area's page it sits in")
    c.add_argument("--enforced", help="how it is enforced: test:<test name>, zone:<zone check> or judged")
    c.add_argument("--replaces", help="a rule in force this one replaces"); c.add_argument("--for", dest="role", help="one role; everyone if not given")
    c.add_argument("--task", help="for accept: every proposal of this task"); c.add_argument("--from", dest="from_task", metavar="TASK", help="for propose outside a session: the task it belongs to")
    c = cmd("rules", c_rules, "List the rules in force, by area and section."); c.add_argument("--for", dest="role", help="the rules one role's sessions are given")
    c.add_argument("--area"); c.add_argument("--proposed", action="store_true", help="the proposals: those waiting for George, and those he accepted whose task has not landed")
    c.add_argument("--check", action="store_true", help="check the rules against the game repo's tests")
    c = cmd("balance", c_balance, "Add, rewrite, show or list the balance log's entries: one for each change to a balance number or a maths page. An entry belongs to its task, and the batch that carries the task writes it into the game's Docs/BalanceLog/; George's own go in the next batch. The board writes the folder once George has imported the game's own entries (import), or begun the log empty where the game has none (begin).")
    c.add_argument("action", choices=["add", "rewrite", "show", "list", "import", "begin"]); c.add_argument("code", nargs="?", help="the entry, as BL-<task>, for rewrite and show")
    c.add_argument("--title", help="what changed, in one line"); c.add_argument("--slug", help="a few lower-case words joined by hyphens, for the entry's file name")
    c.add_argument("--body-file", metavar="FILE", help="the entry's body, from a file ('-' reads standard input)"); c.add_argument("--body", help="the entry's body, given here")
    c.add_argument("--on", dest="date", help="the entry's date, as 2026-12-09 (today if not given)"); c.add_argument("--task", help="outside a session: the task it belongs to")
    c.add_argument("--folder", help="for import: a folder of BL-*.md entry files, such as the game's Docs/BalanceLog")
    c.add_argument("--take", action="append", metavar="CODE", help="for import: where an entry changed on the game's main and on the board both, main's file stands")
    c.add_argument("--overwrite", action="append", metavar="CODE", help="for import: where an entry changed on the game's main and on the board both, or main deleted it, the board's entry stands and the next batch writes it")
    c = cmd("ledger", c_ledger, "Add an entry to a PoE2 ledger, for a task. The board names it and writes it into the ledger's page in the game when the task lands; no task edits a ledger's page.")
    c.add_argument("action", choices=["add"]); c.add_argument("ledger", help="which ledger: rendering, monsters, zone-generation or player (the setting ledgers)")
    c.add_argument("--kind", required=True, help="what kind of line it is, in a few words: bug, read PoE2, closed ...")
    c.add_argument("--text", required=True, help="what it says")
    c.add_argument("--about", help="the id of an earlier line this one is about, to close or move it; its row carries that id")
    c.add_argument("--from", dest="from_task", metavar="TASK", help="outside a session: the task it belongs to")
    c = cmd("settings", c_settings, "Show the settings, each with what it takes, or show or change one. Each setting has a kind (a choice, a number, prices, a model, checks, a folder, a game page, a command or the ledgers), and a value its kind does not take is refused. A role's own model or effort is model.<role> or effort.<role>.")
    c.add_argument("name", nargs="?", help="a setting: with no value, its value and what it takes"); c.add_argument("value", nargs="?", help="its new value")
    cmd("roster", c_roster, "Show the roster of roles and check it.", store=False)
    c = cmd("start", c_start, "Start a task: one fresh session as its owner's role, in its own workspace. Only a ready task starts. When no seat is free, the work-in-progress limit is reached or what it needs is busy, it is queued and its place is said.")
    c.add_argument("task"); c.add_argument("--here", action="store_true", help="run in this terminal until the session ends, instead of in the background")
    c.add_argument("--by", choices=["george", "autopilot"], default="george", help=argparse.SUPPRESS); c.add_argument("--note", help=argparse.SUPPRESS)
    c.add_argument("--queued", help=argparse.SUPPRESS); c.add_argument("--orders", action="store_true", help=argparse.SUPPRESS)
    c = cmd("stop", c_stop, "Stop a task's session. The task is open again, flagged as stopped, and its workspace is kept."); c.add_argument("task")
    c = cmd("sizes", c_sizes, "Show how close the finished work sessions came to the context limits, by role and by kind of task: how many, the typical and the largest peak, the share that reached context_warn and context_stop, how they ended, and what a split's rest used before its first commit.")
    c.add_argument("--days", type=int, help="only the sessions started in the last this many days")
    cmd("status", c_status, "Show what is running: each seat, the Unity Editor and batch Unity, each session's size, and the queue in order.")
    c = cmd("log", c_log, "Print what a task's latest session did."); c.add_argument("task")
    c.add_argument("--follow", "-f", action="store_true", help="keep printing while the session runs"); c.add_argument("--run", help="an earlier session, by the start of its id")
    c = cmd("talk", c_talk, "Open an ordinary session to talk about a task, as its owner's role. It changes nothing on the task."); c.add_argument("task")
    c = cmd("review", c_review, "Review a task's pull request now. A review starts by itself when work is pushed; this runs one by hand.")
    c.add_argument("task")
    c = cmd("check", c_check, "Inside a session: run a test command in the workspace and record how it ended. Work with commits can't be called done without a passing one.")
    c.add_argument("argv", nargs=argparse.REMAINDER, metavar="-- command", help="the command to run, after --")
    cmd("land", c_land, "One pass over the open pull requests: close tasks whose pull request merged, reopen ones closed unmerged, and merge what autopilot started once it is clean.")
    c = cmd("tidy", c_tidy, "Remove the workspaces of closed tasks whose work is safe on GitHub. Anything else is kept, with the reason.")
    c.add_argument("--dry-run", action="store_true", help="say what would be removed and remove nothing")
    c = cmd("push", c_push, "Push a finished task's branch, open its pull request and start its review, when the runner could not."); c.add_argument("task")
    c = cmd("autopilot", c_autopilot, "One pass of the queue, worked out live: a review's fixes, then the tasks answered, then by priority line George's picks before what standing orders start. While a seat is free and fewer tasks than the work-in-progress limit are in flight (a P0 may go over it, one at a time), it starts them in that order, passing over one whose needs are busy. Never a task George owns. What standing orders start starts only while autopilot is on and the day's runs have cost less than the day_spend_cap setting; George's picks and review fixes start either way.")
    c.add_argument("switch", nargs="?", choices=["on", "off"], help="on switches autopilot on, then runs a pass; off switches it off at once and runs none")
    c = cmd("queue", c_queue, "Mark every open task of a page, or of a task's tree, as one of George's picks, ready or not, in priority order. Each starts once it is ready and its turn comes, and goes on after an answer. A split's rest and a review's fix carry the mark. George's own are never queued.")
    c.add_argument("target", help="a page or a task")
    c = cmd("unqueue", c_unqueue, "Take George's mark off every task of a page, or of a task's tree. One already running carries on; what standing orders let start still starts, and a review's fix goes on with its loop.")
    c.add_argument("target", help="a page or a task")
    cmd("watch", c_watch, "Find tasks whose session and runner are gone, and set them open and flagged as crashed.")
    c = cmd("serve", c_serve, "Serve the board's page on this machine: every page, task and question, and buttons that run these commands.", store=False)
    c.add_argument("--port", type=int, default=3313, help="the port, on 127.0.0.1 (3313 if not given)")
    cmd("migrate", c_migrate, "Bring the store's tables up to this code's schema.")
    c = cmd("import", c_import, "Import a page built from the retired boards."); c.add_argument("file")
    cmd("sync", c_sync, "Push the store to GitHub.")
    cmd("init", c_init, "Make the store's tables in an empty database.")
    cmd("docs", c_docs, "Print the command reference (docs/reference/cli.md is made from this).", store=False)
    return p


def reference() -> str:
    """The command reference, made from the commands themselves."""
    p = parser(); sub = next(a for a in p._actions if isinstance(a, argparse._SubParsersAction))
    out = ["---", "title: Commands", "description: Every board command. Generated from the commands themselves by board docs; never edited by hand.", "---", ""]
    for name, c in sub.choices.items():
        out += ["## board " + name, "", c.description, "", "```", c.format_usage().replace("usage: ", "").strip(), "```", ""]
        rows = [(", ".join(a.option_strings) or a.dest, a.help) for a in c._actions if a.help and a.dest != "help"]
        if rows: out += ["| Argument | What it is |", "|---|---|"] + ["| `%s` | %s |" % r for r in rows] + [""]
    return "\n".join(out).rstrip() + "\n"


def main(argv=None) -> int:
    if threading.current_thread() is threading.main_thread(): signal.signal(signal.SIGUSR1, signal.SIG_IGN)   # the usage stop's signal (usage.stop_running), late, ends nothing
    os.environ["PATH"] = session.tool_path(os.environ.get("PATH", ""))   # gh and dolt, whether started from a terminal, the page or a timer (runner 5.7)
    p = parser(); a = p.parse_args(argv)
    if not getattr(a, "fn", None): p.print_help(); return 2
    store = Store()
    try:
        if os.environ.get("BOARD_RUN"):            # inside a task's session: its own task, and nothing that is George's
            mine = os.environ.get("BOARD_TASK")
            run = store.one("SELECT role FROM runs WHERE id = %s", os.environ["BOARD_RUN"])
            may = (*session.BOARD_COMMANDS, *(roster.load().get(run["role"], {}).get("commands", ()) if run else ()))
            if a.command not in may:
                raise Refused("a session can't run board %s. This one can run: %s" % (a.command, ", ".join(may)))
            for name in ("task", "from_task"):
                if a.command in ("file", "split", "ask", "done", "ledger") and getattr(a, name, None) not in (None, mine):
                    raise Refused("this session works %s, and can't %s for another task" % (mine, a.command))
        if a.needs_store:                          # an id from a retired board is turned into the task it became, once, here
            for name in ("task", "target", "on", "parent", "from_task", "id"):
                v = getattr(a, name, None)
                if isinstance(v, str) and a.command != "rule" and v[:2] not in ("t-", "p-", "q-", "d-", "D-", "r-"):
                    setattr(a, name, tasks.get(store, v)["id"])
        a.fn(store if a.needs_store else None, a); return 0
    except Refused as e:
        print("refused: %s" % e, file=sys.stderr); return 1
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
