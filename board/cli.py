"""The board's commands. Every button on the board's page runs one of these; so does every script."""
from __future__ import annotations

import argparse, os, sys

from board import importer, questions, records, roster, tasks, tree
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

def c_new(s, a):
    t = tasks.new(s, a.title, _body(a), a.owner, page=a.page, parent=a.parent, work=a.work, needs=a.needs or ())
    print(t); _warn_similar(s, a.title, t)

def c_file(s, a):
    t = tasks.file(s, a.title, _body(a), a.owner, from_task=a.from_task, needs=a.needs or ())
    print("%s  filed under %s" % (t, tasks.get(s, t)["parent_id"])); _warn_similar(s, a.title, t)

def c_split(s, a):
    t = tasks.split(s, a.title, _body(a), a.why, a.checked, from_task=a.from_task, needs=a.needs or ())
    print("%s  holds the rest of %s, and waits for it" % (t, tasks.get(s, t)["parent_id"]))

def c_done(s, a):
    r = tasks.done(s, a.task, a.outcome)
    print("Outcome recorded." if r == "recorded" else "Closed.")

def c_ask(s, a):
    if a.rules:
        print(questions.__doc__.split("\n\n", 1)[1].strip() + "\n\nThe sections, in order: " + ", ".join(questions.SECTIONS)
              + ".\nPlain English; task ids, paths and code only on a last References line; about 150 to 400 words.\n\n" + questions.TEMPLATE)
        return
    if not a.title: raise Refused("the question's title is missing (--title)")
    q = questions.ask(s, a.task, a.title, _body(a) or "")
    print("%s  asked. George answers on the board; the answer will be in this task's next session." % q)

def c_answer(s, a):
    text = a.text
    if a.file:
        with open(a.file, encoding="utf-8") as f: text = f.read()
    t = questions.answer(s, a.question, text)
    b = tasks.Board(s)
    print("Answered. %s is now: %s. Nothing was started." % (t, b.stage_of(t)))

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
        if q["answer"]: print("\nGeorge's answer (%s):\n%s" % (q["answered_at"], q["answer"]))
        return
    if i.startswith("p-"):
        p = tasks.get_page(s, i)
        print("%s  %s\norders %s; priority line %s\n\n%s" % (p["id"], p["title"], p["orders"], "none" if p["priority"] is None else "P%d" % p["priority"], p["description"] or ""))
        return
    if i.startswith("d-"):
        d = s.one("SELECT * FROM decisions WHERE id = %s", i)
        if not d: raise Refused("there is no decision %s" % i)
        print("%s  %s  (%s)\n\n%s\n\nReason: %s" % (d["id"], d["title"], d["decided_on"], d["words"], d["reason"] or "not recorded"))
        return
    t = tasks.get(s, i); b = tasks.Board(s)
    page, under = b.place_of(i)
    print("%s  %s" % (t["id"], t["title"]))
    print("stage: %s    owner: %s    page: %s %s" % (b.stage_of(i), t["owner"], page, b.pages[page]["title"]))
    print("under: %s    origin: %s%s" % (under or "nothing (a root of its page)", t["origin"],
                                        "    moved from under %s" % t["parent_id"] if t["parent_id"] and not under else ""))
    pr = b.inherited(i, "priority")
    print("orders: %s    priority line: %s    work page: %s    needs: %s" % (
        b.inherited(i, "orders"), "none" if pr is None else "P%d" % pr, b.work_page(i) or "none",
        ", ".join(n for n, on in (("editor", t["needs_editor"]), ("batch-unity", t["needs_batch_unity"])) if on) or "nothing"))
    why = b.not_ready(i)
    if why and t["status"] != "closed": print("can't start: " + "; ".join(why))
    if t["source"]: print("came from: " + t["source"])
    if t["origin"] == "split": print("split because: %s\nchecked: %s" % (t["split_why"], t["split_checked"]))
    print("\n" + (t["body"] or "(no body)"))
    for q in questions.of_task(s, i):
        print("\nQuestion %s (%s): %s" % (q["id"], q["state"], q["title"]))
        if q["answer"]: print("George's answer: " + q["answer"])
    if t["outcome"]: print("\nOutcome: " + t["outcome"])

def c_tree(s, a):
    b = tasks.Board(s); page = task = None
    if a.id:
        if a.id.startswith("p-"): page = tasks.get_page(s, a.id)["id"]
        else: task = tasks.get(s, a.id)["id"]
    print("\n".join(tree.render(b, page, task, everything=a.all, color=sys.stdout.isatty())))

def c_ready(s, a):
    b = tasks.Board(s)
    ready = [t for t in b.tasks if not b.not_ready(t)]
    ready.sort(key=lambda t: (b.inherited(t, "priority") if b.inherited(t, "priority") is not None else 9, b.tasks[t]["created_at"]))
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

def c_orders(s, a): tasks.set_orders(s, a.target, None if a.value == "inherit" else a.value); print("Set.")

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
    if a.action == "add":
        if not a.text or not a.decision: raise Refused("a rule needs its text (--text) and the decision that set it (--decision)")
        print(records.add_rule(s, a.text, a.decision, a.role or "all"))
    else:
        if not a.id: raise Refused("which rule? board rule retire <rule>")
        records.retire_rule(s, a.id); print("Retired.")

def c_rules(s, a):
    rs = records.rules_in_force(s, a.role)
    if not rs: print("No rule is in force.")
    for r in rs: print("%s  %s  [for %s; set by %s]" % (r["id"], r["text"], r["applies_to"], r["decision_id"]))

def c_settings(s, a):
    if a.name and a.value: records.set_setting(s, a.name, a.value); print("%s = %s" % (a.name, a.value)); return
    for n in ([a.name] if a.name else records.SETTINGS):
        print("%-16s %-8s %s" % (n, records.setting(s, n), records.SETTINGS[n][1] if n in records.SETTINGS else ""))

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


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="board", description="George's work board.")
    sub = p.add_subparsers(dest="command", metavar="<command>")
    def cmd(name, fn, help, store=True):
        c = sub.add_parser(name, help=help, description=help); c.set_defaults(fn=fn, needs_store=store); return c
    def body(c):
        c.add_argument("--body-file", metavar="FILE", help="the task's body, from a file ('-' reads standard input)")
        c.add_argument("--body", help="the task's body, given here")
    def needs(c): c.add_argument("--needs", action="append", choices=["editor", "batch-unity"], help="a shared resource the task's session must hold")

    c = cmd("new", c_new, "Make a task: a root on a page (a new page if none is named), or under a parent.")
    c.add_argument("--title", required=True); c.add_argument("--owner", required=True, help="the role it belongs to"); body(c)
    c.add_argument("--page", help="the page a root goes on"); c.add_argument("--parent", help="the task it goes under")
    c.add_argument("--work", choices=["copy", "design"], help="which PoE2 work page its sessions get"); needs(c)
    c = cmd("file", c_file, "Inside a session: file work you came across, under this session's task. It waits until that task is closed.")
    c.add_argument("--title", required=True); c.add_argument("--owner", required=True, help="the role the found work belongs to"); body(c)
    c.add_argument("--from", dest="from_task", metavar="TASK", help="the task it was found in, when not inside a session"); needs(c)
    c = cmd("split", c_split, "Inside a session: file the rest of this task's work as a child with the same owner.")
    c.add_argument("--title", required=True); body(c)
    c.add_argument("--why", required=True, help="why the work is cut here"); c.add_argument("--checked", required=True, help="what was checked before cutting")
    c.add_argument("--from", dest="from_task", metavar="TASK", help="the task being split, when not inside a session"); needs(c)
    c = cmd("done", c_done, "Record a task's outcome. Outside a session this closes it.")
    c.add_argument("task", nargs="?"); c.add_argument("--outcome", required=True, help="what was done, in a sentence or two")
    c = cmd("ask", c_ask, "Ask George a question that a task must wait for. The question is checked against his rules.")
    c.add_argument("task", nargs="?"); c.add_argument("--title", help="one plain question ending in '?'"); body(c)
    c.add_argument("--rules", action="store_true", help="print the question rules and the template")
    c = cmd("answer", c_answer, "George answers a question. The answer is stored and the task can be started again; nothing is started.")
    c.add_argument("question"); c.add_argument("--text"); c.add_argument("--file")
    cmd("questions", c_questions, "List the questions waiting for George.")
    c = cmd("show", c_show, "Show one task, question, page or decision in full."); c.add_argument("id")
    c = cmd("tree", c_tree, "Show the board: every page's trees, or one page, or one task's tree.")
    c.add_argument("id", nargs="?", help="a page or a task"); c.add_argument("--all", action="store_true", help="unfold the finished parts")
    cmd("ready", c_ready, "List the tasks that could start now, in priority order.")
    c = cmd("page", c_page, "Make a page, or list the pages."); c.add_argument("action", choices=["new", "list"])
    c.add_argument("--title"); c.add_argument("--description")
    c = cmd("move", c_move, "Move a task, with everything under it, to another page, or back under its parent.")
    c.add_argument("task"); c.add_argument("--page"); c.add_argument("--back", action="store_true")
    c = cmd("owner", c_owner, "Give a task to another role."); c.add_argument("task"); c.add_argument("role")
    c = cmd("orders", c_orders, "Set standing orders on a page or a task's tree."); c.add_argument("target", help="a page or a task")
    c.add_argument("value", choices=["off", "copy", "design", "inherit"])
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
    c = cmd("rule", c_rule, "Put a rule in force, or retire one. A rule names the decision that set it.")
    c.add_argument("action", choices=["add", "retire"]); c.add_argument("id", nargs="?")
    c.add_argument("--text"); c.add_argument("--decision"); c.add_argument("--for", dest="role", help="one role; everyone if not given")
    c = cmd("rules", c_rules, "List the rules in force."); c.add_argument("--for", dest="role")
    c = cmd("settings", c_settings, "Show the settings, or change one."); c.add_argument("name", nargs="?"); c.add_argument("value", nargs="?")
    cmd("roster", c_roster, "Show the roster of roles and check it.", store=False)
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
    p = parser(); a = p.parse_args(argv)
    if not getattr(a, "fn", None): p.print_help(); return 2
    store = Store()
    try:
        if a.needs_store:                          # an id from a retired board is turned into the task it became, once, here
            for name in ("task", "target", "on", "parent", "from_task", "id"):
                v = getattr(a, name, None)
                if isinstance(v, str) and a.command != "rule" and v[:2] not in ("t-", "p-", "q-", "d-", "r-"):
                    setattr(a, name, tasks.get(store, v)["id"])
        a.fn(store if a.needs_store else None, a); return 0
    except Refused as e:
        print("refused: %s" % e, file=sys.stderr); return 1
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
