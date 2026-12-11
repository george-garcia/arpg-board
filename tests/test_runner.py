"""The runner: starting, workspaces, what a session is given, what it may do, and what happens after it exits.
Spec: docs/reference/specs/runner.md. Claude Code and gh are stand-ins (tests/fake_claude.py, tests/fake_gh.py)."""
import contextlib, datetime, io, json, os, re, shlex, signal, subprocess, sys, tempfile, time
from unittest import mock

from board import cli, hooks, locks, messages, migrations, questions, records, reviews, roster, runner, tasks, workspace
from board.store import Refused, now as store_now
from tests.support import HERE, RunnerCase, sh

ROOT = os.path.dirname(HERE)
COMMIT = "echo work > work.txt && git add -A && git commit -qm work && board check -- test -f work.txt"
DONE = "board done --outcome 'The assertion is in.'"


def wait_for(what, seconds=20):
    end = time.time() + seconds
    while time.time() < end:
        v = what()
        if v: return v
        time.sleep(0.1)
    raise AssertionError("waited %d seconds for nothing" % seconds)


class Starting(RunnerCase):
    def test_only_a_ready_task_whose_role_can_run_starts(self):
        """spec: runner 1.1"""
        t = self.task(); tasks.flag(self.store, t, "old wording")
        with self.assertRaises(Refused) as r: self.run_task(t)
        self.assertIn("can't start: it is flagged: old wording", str(r.exception))
        p = self.task("Score the culverts", owner="audio")                    # a planned role whose stand-in is a person
        with self.assertRaises(Refused) as r: self.run_task(p)
        self.assertIn("nobody can work %s yet" % p, str(r.exception))
        ui = self.task("The options screen", owner="ui")                       # a planned role runs as its stand-in
        self.assertEqual(self.run_row(self.run_task(ui, [{"sh": DONE}]))["role"], "engineering")
        self.assertEqual(self.store.all("SELECT id FROM runs WHERE task_id IN (%s, %s)", t, p), [])

    def test_needs_set_while_its_workspace_is_made_stop_the_start(self):
        """spec: store 6.7"""
        real = runner.open_run; t = self.task()
        def edited(*a, **kw):                      # its locks and folder are chosen; then board needs gives it the Editor
            tasks.set_needs(self.store, t, ["editor"]); return real(*a, **kw)
        with mock.patch.object(runner, "open_run", edited), self.assertRaises(Refused) as r: self.run_task(t, [{"sh": DONE}])
        self.assertIn("needs were changed while its workspace was made: it does not start", str(r.exception))
        self.assertEqual((self.row(t)["status"], self.row(t)["started_by"]), ("open", None))
        self.assertEqual(tasks.needs_of(self.row(t)), ["editor"])
        self.assertEqual(self.store.all("SELECT id FROM runs WHERE task_id = %s", t), [])

    def test_a_start_takes_a_seat_and_is_refused_when_none_is_free(self):
        """spec: runner 1.2"""
        records.set_setting(self.store, "seats", "1")
        taken = locks.take_seat(1, task="t-else"); self.addCleanup(taken.release)
        t = self.task()
        with self.assertRaises(Refused) as r: self.run_task(t)
        self.assertIn("no seat is free: all 1 are taken", str(r.exception))
        self.assertEqual(self.row(t)["status"], "open"); self.assertFalse(locks.live(t))
        taken.release()
        out = self.run_task(t, [{"sh": DONE}])
        self.assertEqual(out["ended"], "done"); self.assertIsNone(locks.holder(locks.seat(1)))

    def test_the_editor_and_batch_unity_are_one_at_a_time(self):
        """spec: runner 1.3"""
        editor = locks.take(locks.EDITOR, task="t-else"); batch = locks.take(locks.BATCH_UNITY, task="t-else")
        self.addCleanup(editor.release); self.addCleanup(batch.release)
        e = self.task("Light the culverts", needs=["editor"]); b = self.task("Run the arena suite", needs=["batch-unity"])
        with self.assertRaises(Refused) as r: self.run_task(e)
        self.assertIn("the Unity Editor is held by t-else", str(r.exception))
        with self.assertRaises(Refused) as r: self.run_task(b)
        self.assertIn("batch Unity is held by t-else", str(r.exception))
        self.assertEqual(self.run_task(self.task("Neither"), [{"sh": DONE}])["ended"], "done")     # a third task needs neither
        batch.release()
        out = self.run_task(b, [{"sh": DONE}])
        self.assertEqual(out["ended"], "done"); self.assertEqual(self.fake(out)["env"]["ARPG_UNITY_SLOTS"], "1")

    def test_autopilot_starts_only_what_standing_orders_switch_on(self):
        """spec: runner 1.6"""
        t = self.task(); child = tasks.file(self.store, "Found", "Body.", "qa", from_task=t)
        page = tasks.get(self.store, t)["page_id"]
        may = lambda x: tasks.Board(self.store).autopilot_may(x)
        with self.assertRaises(Refused) as r: self.run_task(t, by="autopilot")       # off, the default on every page
        self.assertIn("autopilot may not start %s: its standing orders are off" % t, str(r.exception))
        self.assertEqual((self.row(t)["status"], self.store.all("SELECT id FROM runs WHERE task_id = %s", t)), ("open", []))
        tasks.set_orders(self.store, page, "copy")
        self.assertEqual((may(t), may(child)), (True, True))
        tasks.set_orders(self.store, t, "off")                                         # a tree switched off under a page that is on
        self.assertEqual((may(t), may(child)), (False, False))
        tasks.set_orders(self.store, child, "design"); tasks.set_orders(self.store, page, "off")
        self.assertEqual((may(t), may(child)), (False, True))
        tasks.set_orders(self.store, t, "copy"); records.set_setting(self.store, "autopilot", "on")
        out = self.run_task(t, [{"sh": DONE}], by="autopilot")
        self.assertEqual((out["ended"], self.run_row(out)["started_by"]), ("done", "autopilot"))
        tasks.set_orders(self.store, t, "off"); tasks.set_orders(self.store, child, None)
        with self.store.change("test.fix", None) as (cur, d):                          # a review's fix goes on with its loop
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) "
                        "VALUES ('t-fixx', %s, 'review', 'A fix', 'Body.', 'qa', 'test', NOW())", (t,))
        self.assertFalse(may("t-fixx")); runner.preflight(self.store, "t-fixx", "autopilot")
        shown = TheCommands.run_(self, "show", "t-fixx")[1]
        self.assertIn("autopilot: may start it with its review's loop (standing orders off)", shown)
        self.assertIn("autopilot: won't start it (standing orders off)", TheCommands.run_(self, "show", child)[1])

    def autopilot_inline(self):
        os.environ["BOARD_STARTS"] = "inline"; records.set_setting(self.store, "autopilot", "on")
        self.steps([{"sh": DONE}])

    def started(self):
        return [r["task_id"] for r in self.store.all("SELECT task_id FROM runs WHERE started_by = 'autopilot' ORDER BY id")]

    def test_autopilot_with_orders_off_starts_nothing(self):
        """spec: runner 1.7"""
        a = self.task("One"); b = self.task("Two"); tasks.set_priority(self.store, b, 0)
        self.autopilot_inline()
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])                       # standing orders off, the default on every page
        self.assertEqual((self.row(a)["status"], self.row(b)["status"], self.started()), ("open", "open", []))
        tasks.set_orders(self.store, tasks.get(self.store, a)["page_id"], "copy")
        records.set_setting(self.store, "autopilot", "off")                       # the switch in settings, off: nothing either
        self.assertEqual(runner.started(runner.dispatch(self.store)), []); self.assertEqual(self.started(), [])
        self.assertIn("Autopilot is off", TheCommands.run_(self, "autopilot")[1])

    def test_autopilot_starts_a_switched_on_pages_ready_tasks_in_priority_order(self):
        """spec: runner 1.7"""
        page = tasks.new_page(self.store, "Combat")
        late = self.task("No line", page=page); low = self.task("P3", page=page); top = self.task("P0", page=page)
        mid = self.task("P1", page=page); flagged = self.task("Flagged", page=page); other = self.task("Off page")
        tasks.set_priority(self.store, low, 3); tasks.set_priority(self.store, top, 0); tasks.set_priority(self.store, mid, 1)
        tasks.set_priority(self.store, other, 0); tasks.flag(self.store, flagged, "old wording")
        editor = self.task("Needs the editor", page=page, needs=("editor",)); tasks.set_priority(self.store, editor, 0)
        held = locks.take(locks.EDITOR, task="t-else"); self.addCleanup(held.release)          # its resource is not free
        tasks.set_orders(self.store, page, "copy"); self.autopilot_inline()
        did = runner.started(runner.dispatch(self.store))
        self.assertEqual([d.split()[0] for d in did], [top, mid, low, late])         # in the order it started them
        self.assertEqual(sorted(self.started()), sorted([top, mid, low, late])); self.assertEqual(did[0], "%s started by autopilot: P0" % top)
        self.assertEqual([self.row(x)["status"] for x in (flagged, other, editor)], ["open"] * 3)
        records.set_setting(self.store, "seats", "1")
        a = self.task("Next", page=page); b = self.task("After", page=page)
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])                       # no seat free: it waits
        self.assertEqual((self.row(a)["status"], self.row(b)["status"]), ("open", "open"))

    def test_each_seat_takes_the_highest_priority_as_it_stands_when_that_seat_is_filled(self):
        """spec: runner 1.7"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        top = self.task("P0", page=page); mid = self.task("P1", page=page); low = self.task("P3", page=page)
        for t, p in ((top, 0), (mid, 1), (low, 3)): tasks.set_priority(self.store, t, p)
        self.autopilot_inline()
        def reorder(): tasks.set_priority(self.store, low, 0); tasks.set_priority(self.store, mid, 4)
        self.during_prepare(reorder, once=True)             # while the P0 task's workspace is made
        did = runner.started(runner.dispatch(self.store))
        self.assertEqual([d.split()[0] for d in did], [top, low, mid])
        self.assertEqual(sorted(self.started()), sorted([top, low, mid]))

    def test_autopilot_never_starts_a_task_george_owns(self):
        """spec: runner 1.8"""
        page = tasks.new_page(self.store, "Combat")
        mine = self.task("George's own", owner="george", page=page); tasks.set_priority(self.store, mine, 0)
        tasks.set_orders(self.store, mine, "copy"); tasks.set_orders(self.store, page, "copy")
        theirs = self.task("An agent's", page=page); tasks.set_priority(self.store, theirs, 4)
        self.autopilot_inline()
        runner.started(runner.dispatch(self.store))
        self.assertEqual(self.started(), [theirs]); self.assertEqual(self.row(mine)["status"], "open")
        with self.assertRaises(Refused) as r: runner.preflight(self.store, mine, "autopilot")
        self.assertIn("autopilot never starts %s: it is George's own to do" % mine, str(r.exception))
        self.assertEqual(runner.started(runner.dispatch(self.store)), []); self.assertEqual(self.row(mine)["status"], "open")

    def test_autopilot_runs_every_two_minutes_on_a_timer(self):
        """spec: runner 1.9"""
        self.verify_units("arpg-board-autopilot.timer")
        timer, service = self.unit("arpg-board-autopilot.timer"), self.unit("arpg-board-autopilot.service")
        self.assertEqual(timer["Timer"].get("OnUnitActiveSec"), ["2min"])        # in [Timer], where systemd reads it
        self.assertRegex(service["Service"].get("ExecStart", [""])[0], r"^\S*/bin/board autopilot$")

    def unit(self, name: str) -> dict:
        """A unit file of service/ as systemd reads it: each section's directives, by section, in order."""
        out, section = {}, None
        with open(os.path.join(ROOT, "service", name)) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith(("#", ";")): continue
                if line.startswith("[") and line.endswith("]"): section = out.setdefault(line[1:-1], {}); continue
                k, eq, v = line.partition("=")
                self.assertTrue(eq and section is not None, "%s: %r is no directive of a section" % (name, line))
                section.setdefault(k.strip(), []).append(v.strip())
        return out

    def verify_units(self, timer: str) -> None:
        """systemd's own parser passes the timer and the service it starts without a word: no key it would ignore, no
        section out of place, no service it would refuse. The service's command is pointed at this checkout's bin/board."""
        target = self.unit(timer).get("Timer", {}).get("Unit", [timer.rsplit(".", 1)[0] + ".service"])[0]
        board = os.path.join(ROOT, "bin", "board")
        with tempfile.TemporaryDirectory() as d:
            for name in (timer, target):
                with open(os.path.join(ROOT, "service", name)) as f: text = f.read()
                with open(os.path.join(d, name), "w") as f: f.write(re.sub(r"(?m)^(ExecStart=)\S*/bin/board\b", lambda m: m.group(1) + board, text))
            v = subprocess.run(["systemd-analyze", "verify", "--man=no", os.path.join(d, timer)], capture_output=True, text=True, timeout=60)
        # Loading them loads the host's own units too, whose warnings (a CI runner's, say) say nothing of ours: only the lines
        # about our two units count.
        ours = [l for l in (v.stdout + v.stderr).splitlines() if d in l or any(l.startswith(n) or (" " + n) in l for n in (timer, target))]
        self.assertEqual((v.returncode, ours), (0, []))

    def fire(self, timer: str) -> subprocess.CompletedProcess:
        """Fire a timer as systemd does: start the service it names (Unit=, or its own name's .service), with that
        service's Environment= lines and its ExecStart= command, run from this checkout instead of George's."""
        self.verify_units(timer)
        target = self.unit(timer).get("Timer", {}).get("Unit", [timer.rsplit(".", 1)[0] + ".service"])[0]
        service = self.unit(target).get("Service", {})                # only what systemd reads: the [Service] section's
        self.assertEqual(service.get("Type"), ["oneshot"])           # each firing is one pass, over before the next
        env = dict(os.environ, BOARD_STARTS="inline")                  # its starts run in the pass, so a launch is seen at once
        for e in service.get("Environment", []):
            for pair in shlex.split(e): k, _, v = pair.partition("="); env[k] = v
        command = shlex.split(service["ExecStart"][0])
        self.assertTrue(command[0].endswith("/bin/board"), command)
        return subprocess.run([os.path.join(ROOT, "bin", "board")] + command[1:], env=env, capture_output=True, text=True, timeout=120)

    def test_each_firing_of_the_timer_is_one_pass_that_starts_nothing_while_orders_are_off(self):
        """spec: runner 1.9"""
        page = tasks.new_page(self.store, "Combat")
        a = self.task("First", page=page); b = self.task("Second", page=page); tasks.set_priority(self.store, b, 0)
        records.set_setting(self.store, "autopilot", "on"); self.steps([{"sh": DONE}])
        for _ in range(3):                                             # orders off on the page: every firing leaves the ready tasks be
            fired = self.fire("arpg-board-autopilot.timer")
            self.assertEqual(fired.returncode, 0, fired.stderr); self.assertEqual(fired.stdout.strip(), "Nothing to start.")
            self.assertEqual((self.row(a)["status"], self.row(b)["status"], self.row(a)["queued_at"], self.row(b)["queued_at"]), ("open", "open", None, None))
            self.assertEqual(self.store.all("SELECT id FROM runs"), [])
        tasks.set_orders(self.store, page, "copy")
        fired = self.fire("arpg-board-autopilot.timer")
        self.assertEqual(fired.returncode, 0, fired.stderr)
        self.assertEqual(fired.stdout.splitlines()[0], "%s started by autopilot: Second" % b)
        self.assertEqual(sorted(r["task_id"] for r in self.store.all("SELECT task_id FROM runs WHERE started_by = 'autopilot'")), sorted([a, b]))
        self.assertEqual(self.row(b)["status"], "closed")

    def during_prepare(self, then, once=False):
        """Run then() while a start is making its workspace, as George might at that moment; once, only the first time."""
        real = workspace.prepare; armed = [True]
        def prepare(*a):
            if armed[0]: armed[0] = not once; then()
            return real(*a)
        workspace.prepare = prepare; self.addCleanup(setattr, workspace, "prepare", real)

    def test_autopilot_switched_off_mid_start_starts_nothing_more(self):
        """spec: runner 1.7"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        a = self.task("First", page=page); tasks.set_priority(self.store, a, 0); b = self.task("Second", page=page)
        self.autopilot_inline()
        self.during_prepare(lambda: records.set_setting(self.store, "autopilot", "off"))
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])        # the first start is refused at its claim, the second is never tried
        self.assertEqual((self.row(a)["status"], self.row(b)["status"], self.started()), ("open", "open", []))
        with self.assertRaises(Refused) as r: runner.preflight(self.store, b, "autopilot")
        self.assertIn("autopilot is off in settings", str(r.exception))
        self.assertEqual(self.run_task(b, [{"sh": DONE}])["ended"], "done")       # George's own start is not autopilot's

    def test_an_answered_task_george_started_that_its_orders_start_again_is_refused_at_its_claim_when_they_go_off(self):
        """spec: runner 1.6, 1.7"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "run")
        t = self.task("By hand", page=page)
        with self.store.change("test.ran", t) as (cur, _):                     # George started it by hand, and its session asked
            cur.execute("UPDATE tasks SET started_by = 'george' WHERE id = %s", (t,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as) "
                        "VALUES ('r-asked', %s, 'work', 'qa', 'george', NOW(), NOW(), 'asking')", (t,))
        from tests.test_questions import GOOD, TITLE
        questions.answer(self.store, questions.ask(self.store, t, TITLE, GOOD), "Stop at the wall.")
        b = tasks.Board(self.store); self.assertEqual((b.queued_as(t), b.starts_as(t)), ("orders", "george"))
        self.autopilot_inline()
        self.during_prepare(lambda: tasks.set_orders(self.store, page, "off"), once=True)     # its orders go off while it is made
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])
        self.assertEqual(self.row(t)["status"], "open")
        tasks.set_orders(self.store, page, "run")
        self.during_prepare(lambda: records.set_setting(self.store, "autopilot", "off"), once=True)   # and the autopilot setting
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])
        self.assertEqual(self.row(t)["status"], "open")
        records.set_setting(self.store, "autopilot", "on")
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: By hand" % t])
        self.assertEqual(self.store.one("SELECT started_by FROM runs WHERE task_id = %s AND id <> 'r-asked'", t)["started_by"], "george")

    def test_board_autopilot_off_stops_it_at_once_and_on_starts_it_again(self):
        """spec: runner 1.10"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        a = self.task("First", page=page); tasks.set_priority(self.store, a, 0); b = self.task("Second", page=page)
        self.autopilot_inline()
        self.during_prepare(lambda: TheCommands.run_(self, "autopilot", "off"), once=True)   # off while a start of its own makes its workspace
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])
        self.assertEqual((records.setting(self.store, "autopilot"), self.started()), ("off", []))
        code, out, _ = TheCommands.run_(self, "autopilot", "off")
        self.assertEqual(code, 0); self.assertIn("Autopilot is off", out); self.assertNotIn("Nothing to start", out)   # off runs no pass
        self.assertIn("Autopilot is off", TheCommands.run_(self, "autopilot")[1])   # alone, a pass, which leaves the setting as it is
        self.assertEqual((records.setting(self.store, "autopilot"), self.started()), ("off", []))
        code, out, _ = TheCommands.run_(self, "autopilot", "on")                    # on, and a pass at once
        self.assertEqual(code, 0); self.assertEqual(records.setting(self.store, "autopilot"), "on")
        self.assertIn("%s started by autopilot: First" % a, out); self.assertIn("%s started by autopilot: Second" % b, out)
        self.assertEqual(sorted(self.started()), sorted([a, b]))
        with self.assertRaises(SystemExit): TheCommands.run_(self, "autopilot", "pause")   # on and off are its only words

    def cost(self, task_id: str, dollars: float, ended_days_ago: int = 0) -> None:
        """A run of task_id that cost dollars and ended so many days ago."""
        import datetime
        at = store_now() - datetime.timedelta(days=ended_days_ago)
        with self.store.change("test.cost", task_id) as (cur, _):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as, cost_usd) "
                        "VALUES (%s, %s, 'review', 'qa', 'george', %s, %s, 'done', %s)", ("run-" + os.urandom(4).hex(), task_id, at, at, dollars))

    def test_autopilot_starts_below_the_days_spend_cap_and_nothing_once_it_is_reached(self):
        """spec: runner 1.11"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        old = self.task("Yesterday's", owner="george"); self.cost(old, 500, ended_days_ago=2)     # an earlier day's spend counts for nothing
        a = self.task("First", page=page); tasks.set_priority(self.store, a, 0)
        b = self.task("Second", page=page); tasks.set_priority(self.store, b, 1); c = self.task("Third", page=page)
        self.autopilot_inline(); records.set_setting(self.store, "day_spend_cap", "0.80")
        with self.assertRaises(Refused): records.set_setting(self.store, "day_spend_cap", "0")
        did = runner.started(runner.dispatch(self.store))        # $0, then $0.42 of $0.80: two start; at $0.84 the third does not
        self.assertEqual([d.split()[0] for d in did], [a, b]); self.assertEqual(self.row(c)["status"], "open")
        self.assertAlmostEqual(runner.spent_today(self.store), 0.84)
        self.assertEqual(runner.started(runner.dispatch(self.store)), [])
        records.set_setting(self.store, "day_spend_cap", "0.84")   # spend exactly at the cap: reached, nothing starts
        self.assertEqual(runner.started(runner.dispatch(self.store)), []); self.assertEqual(self.row(c)["status"], "open")
        records.set_setting(self.store, "day_spend_cap", "0.80")
        held = [q for q in runner.queue_view(self.store) if q["task"] == c][0]["held"]
        self.assertIn("the day's spend cap is reached: $0.84 spent today of $0.80", held)
        with self.assertRaises(Refused) as r: runner.preflight(self.store, c, "autopilot")
        self.assertIn("the day's spend cap is reached", str(r.exception))
        self.assertIn("the day's spend cap is reached", TheCommands.run_(self, "autopilot")[1])
        records.set_setting(self.store, "day_spend_cap", "5")    # raised: it starts again
        d = self.task("Fourth", page=page)
        self.during_prepare(lambda: self.cost(old, 10), once=True)   # reached while a start of its own makes its workspace: refused at its claim
        self.assertEqual(runner.started(runner.dispatch(self.store)), []); self.assertEqual(self.row(c)["status"], "open")
        records.set_setting(self.store, "day_spend_cap", "none")   # none: no cap
        self.assertEqual(sorted(x.split()[0] for x in runner.started(runner.dispatch(self.store))), sorted([c, d]))

    def test_the_days_spend_cap_holds_no_review_fix_and_no_start_george_queued(self):
        """spec: runner 1.11"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        auto = self.task("Standing orders'", page=page); tasks.set_priority(self.store, auto, 0)
        mine = self.task("George's queued"); tasks.queue(self.store, mine)
        parent = self.task("Autopilot's, in review")
        with self.store.change("test.review", parent) as (cur, _):
            cur.execute("UPDATE tasks SET status = 'review', started_by = 'autopilot' WHERE id = %s", (parent,))
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) "
                        "VALUES ('t-fixx', %s, 'review', 'Fix review round 1', 'Body.', 'qa', 'test', NOW())", (parent,))
            tasks.inherit_mark(cur, "t-fixx", parent)     # as a review files it: it starts as autopilot, who started its task
        self.autopilot_inline(); records.set_setting(self.store, "day_spend_cap", "0.80"); self.cost(parent, 1)
        self.assertIsNotNone(runner.autopilot_stopped(self.store))
        b = tasks.Board(self.store)
        self.assertEqual([(b.queued_as(t), b.starts_as(t)) for t in ("t-fixx", auto, mine)], [("fix", "autopilot"), ("orders", "autopilot"), ("george", "george")])
        did = runner.started(runner.dispatch(self.store))
        self.assertEqual(sorted(d.split()[0] for d in did), sorted(["t-fixx", mine]))
        self.assertEqual(self.started(), ["t-fixx"])                     # the fix ran as autopilot, and was not held for it
        self.assertEqual(self.row(auto)["status"], "open")
        held = [q for q in runner.queue_view(self.store) if q["task"] == auto][0]["held"]
        self.assertIn("the day's spend cap is reached", held)

    def test_the_day_begins_at_local_midnight_on_the_days_the_clocks_change(self):
        """spec: runner 1.11"""
        import datetime
        self.addCleanup(time.tzset); patch = mock.patch.dict(os.environ, {"TZ": "America/Chicago"}); patch.start(); self.addCleanup(patch.stop)
        time.tzset()
        for noon, midnight_utc in ((datetime.datetime(2026, 3, 8, 12), datetime.datetime(2026, 3, 8, 6)),     # CST at midnight, CDT at noon
                                   (datetime.datetime(2026, 11, 1, 12), datetime.datetime(2026, 11, 1, 5))):  # CDT at midnight, CST at noon
            self.assertEqual(runner.day_start(noon), midnight_utc)

    def test_autopilot_does_not_start_a_task_whose_page_orders_go_off_while_its_workspace_is_made(self):
        """spec: runner 1.6"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        t = self.task("Inherits copy", page=page); child = self.task("Under it", parent=t); self.autopilot_inline()
        self.during_prepare(lambda: tasks.set_orders(self.store, page, "off"))
        with self.assertRaises(Refused) as r: self.run_task(child, by="autopilot")
        self.assertIn("standing orders were switched off", str(r.exception))
        self.assertEqual((self.row(child)["status"], self.started(), self.store.all("SELECT id FROM runs WHERE task_id = %s", child)), ("open", [], []))
        tasks.set_orders(self.store, t, "copy")                    # orders nearer up the tree than the page still let it start
        self.during_prepare(lambda: tasks.set_orders(self.store, page, "off"))
        self.assertEqual(self.run_task(child, [{"sh": DONE}], by="autopilot")["ended"], "done")

    def test_autopilot_does_not_start_a_task_given_to_george_while_its_workspace_is_made(self):
        """spec: runner 1.8"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        t = self.task("An agent's", page=page); self.autopilot_inline()
        self.during_prepare(lambda: tasks.set_owner(self.store, t, "george"))
        with self.assertRaises(Refused) as r: self.run_task(t, by="autopilot")
        self.assertIn("no longer open, or no longer qa's", str(r.exception))
        self.assertEqual((self.row(t)["status"], self.row(t)["owner"], self.store.all("SELECT id FROM runs WHERE task_id = %s", t)), ("open", "george", []))

    def test_a_task_flagged_while_its_workspace_is_made_does_not_start(self):
        """spec: runner 1.1"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        t = self.task("An agent's", page=page); self.autopilot_inline()
        once = [t]                                 # flagged at the first start only
        self.during_prepare(lambda: once and tasks.flag(self.store, once.pop(), "hold: George wants a look first"))
        with self.assertRaises(Refused) as r: self.run_task(t, by="autopilot")
        self.assertIn("it is flagged: hold", str(r.exception))
        self.assertEqual((self.row(t)["status"], self.started(), self.store.all("SELECT id FROM runs WHERE task_id = %s", t)), ("open", [], []))
        tasks.flag(self.store, t, None)
        self.assertEqual(self.run_task(t, [{"sh": DONE}], by="autopilot")["ended"], "done")

    def test_a_task_has_one_session_at_a_time(self):
        """spec: runner 1.4"""
        t = self.task(); mine = locks.take(locks.task(t), task=t); self.addCleanup(mine.release)
        with self.assertRaises(Refused) as r: self.run_task(t)
        self.assertIn("%s already has a session" % t, str(r.exception))

    def test_a_lock_is_free_the_moment_its_holder_dies(self):
        """spec: runner 1.5"""
        p = subprocess.Popen([sys.executable, "-c", "import time\nfrom board import locks\nlocks.take(locks.seat(1), task='t-dead')\n"
                              "locks.take(locks.task('t-dead'), task='t-dead')\nprint('held', flush=True)\ntime.sleep(60)"],
                             cwd=ROOT, stdout=subprocess.PIPE, text=True)
        self.addCleanup(p.stdout.close); self.addCleanup(p.kill); p.stdout.readline()
        self.assertEqual(locks.holder(locks.seat(1))["task"], "t-dead"); self.assertTrue(locks.live("t-dead"))
        self.assertIsNone(locks.take(locks.seat(1), task="t-new"))
        p.send_signal(signal.SIGKILL); p.wait()
        self.assertIsNone(locks.holder(locks.seat(1))); self.assertFalse(locks.live("t-dead"))


class Workspaces(RunnerCase):
    def test_each_task_has_its_own_folder_and_branch_from_fresh_main(self):
        """spec: runner 2.1; line: messages.py EARLIER_WORK"""
        sh(self.tmp, "git clone -q origin.git other && cd other && echo new > new.txt && git add -A && git commit -qm new && git push -q origin main")
        t = self.task()
        out = self.run_task(t, [{"sh": COMMIT}])                               # it ends without saying how
        folder = os.path.join(self.workspaces, t)
        self.assertEqual(self.fake(out)["cwd"], folder); self.assertTrue(os.path.exists(os.path.join(folder, "new.txt")))
        self.assertEqual(sh(folder, "git rev-parse --abbrev-ref HEAD"), "task/" + t)
        self.assertEqual(self.row(t)["branch"], "task/" + t)
        self.assertEqual(sh(self.game, "git status --porcelain"), "")           # George's own folder is untouched
        tasks.flag(self.store, t, None)
        again = self.run_task(t, [{"sh": DONE}])                                # started again: same folder, its commit still there
        self.assertEqual(self.fake(again)["cwd"], folder); self.assertTrue(os.path.exists(os.path.join(folder, "work.txt")))
        self.assertIn(messages.EARLIER_WORK.format(n=1, branch="task/" + t), self.fake(again)["stdin"])
        self.assertNotIn("An earlier session", self.fake(out)["stdin"])

    def test_a_reviews_fixes_are_made_on_the_reviewed_tasks_branch(self):
        """spec: runner 2.2"""
        t = self.task(); self.run_task(t, [{"sh": COMMIT}, {"sh": DONE}])
        with self.store.change("test") as (cur, _):
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) "
                        "VALUES ('t-fix1', %s, 'review', 'Fix review round 1', 'Two findings.', 'qa', 'test', NOW())", (t,))
        out = self.run_task("t-fix1", [{"sh": "echo fix > fix.txt && git add -A && git commit -qm fix && board check -- test -f fix.txt"}, {"sh": "board done --outcome Fixed."}])
        self.assertEqual(self.fake(out)["cwd"], os.path.join(self.workspaces, t))
        fix = self.row("t-fix1")
        self.assertEqual((fix["status"], fix["branch"], fix["pull_request"]), ("review", "task/" + t, self.row(t)["pull_request"]))
        self.assertIn("fix", sh(self.origin, "git log --format=%s task/" + t))

    def editor(self):
        sh(self.tmp, "git clone -q origin.git editor"); folder = os.path.join(self.tmp, "editor")
        with open(os.path.join(folder, ".gitignore"), "w") as f: f.write("Library/\n")
        sh(folder, "git add -A && git commit -qm ignore && git push -q origin HEAD:main")
        os.makedirs(os.path.join(folder, "Library")); sh(folder, "echo cache > Library/import.bin")     # Unity's import cache
        records.set_setting(self.store, "editor_checkout", folder)
        return folder

    def test_an_editor_task_works_in_the_editors_checkout(self):
        """spec: runner 2.3"""
        t = self.task("Light the culverts", needs=["editor"])
        with self.assertRaises(Refused) as r: self.run_task(t)
        self.assertIn("the editor_checkout setting is not set", str(r.exception))
        editor = self.editor()
        sh(self.tmp, "cd other 2>/dev/null || git clone -q origin.git other && cd other && git pull -q && echo new > new.txt && git add -A && git commit -qm new && git push -q origin main")
        out = self.run_task(t, [{"sh": "git rev-parse --abbrev-ref HEAD && ls"}, {"sh": DONE}])
        self.assertEqual(self.fake(out)["cwd"], editor)
        said = self.shell_log(out)[0]["out"]
        self.assertIn("task/" + t, said); self.assertIn("new.txt", said)        # its own branch, from fresh main
        self.assertFalse(os.path.exists(os.path.join(self.workspaces, t)))

    def test_when_an_editor_session_ends_the_folder_is_cleared_and_nothing_is_lost(self):
        """spec: runner 2.5"""
        editor = self.editor(); t = self.task("Light the culverts", needs=["editor"])
        out = self.run_task(t, [{"sh": "echo half > half.txt && echo changed >> .gitignore && git rm -q Docs/Reference/PoE2CopyWork.md"}])
        self.assertEqual(out["ended"], "badly")
        self.assertEqual(sh(editor, "git status --porcelain"), "")              # clean for whoever is next
        self.assertEqual(sh(editor, "git rev-parse --abbrev-ref HEAD"), "HEAD")  # and off the task's branch
        self.assertEqual(sh(editor, "git rev-parse HEAD"), sh(editor, "git rev-parse origin/main"))
        self.assertEqual(sh(editor, "cat Library/import.bin"), "cache")          # Unity's cache is left alone
        self.assertEqual(workspace.parked(editor), [t])
        self.assertIn("half.txt", sh(editor, "git show --stat --format= refs/board/parked/" + t))
        self.assertIsNone(locks.holder(locks.EDITOR))
        # a session that finishes and then leaves files behind: the work is pushed, the leftovers saved, the folder clear
        d = self.task("Bake the arena", needs=["editor"])
        done = self.run_task(d, [{"sh": COMMIT}, {"sh": DONE}, {"sh": "echo regenerated > Prefab.meta"}])
        self.assertEqual((done["ended"], self.row(d)["status"]), ("done", "review"))
        self.assertEqual(sh(editor, "git status --porcelain"), ""); self.assertEqual(sorted(workspace.parked(editor)), sorted([t, d]))
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = 'closed' WHERE id = %s", (d,))
        removed, kept = workspace.tidy(self.store)
        self.assertEqual(removed, ["what %s left uncommitted in the editor's folder" % d])
        self.assertEqual(kept, [("what %s left uncommitted in the editor's folder" % t, "its task is not closed")])
        self.assertEqual(workspace.parked(editor), [t])

    def test_saved_work_goes_back_to_its_task_and_a_dead_runners_leftovers_are_saved_at_the_next_start(self):
        """spec: runner 2.6"""
        editor = self.editor(); a = self.task("Light the culverts", needs=["editor"]); b = self.task("Bake the arena", needs=["editor"])
        self.run_task(a, [{"sh": COMMIT}, {"sh": "echo half > half.txt && echo changed >> Docs/Reference/PoE2CopyWork.md"}])
        seen = self.shell_log(self.run_task(b, [{"sh": "ls; git status --porcelain"}, {"sh": DONE}]))[0]["out"]
        self.assertNotIn("half.txt", seen); self.assertNotIn("work.txt", seen)  # the next task sees none of it
        tasks.flag(self.store, a, None)
        again = self.run_task(a, [{"sh": "cat half.txt work.txt; git status --porcelain"}, {"sh": "git add -A && git commit -qm rest && board check -- true"}, {"sh": DONE}])
        said = self.shell_log(again)[0]["out"]
        self.assertIn("half\nwork\n", said); self.assertIn(" M Docs/Reference/PoE2CopyWork.md", said); self.assertIn("?? half.txt", said)
        self.assertEqual(workspace.parked(editor), []); self.assertEqual(self.row(a)["status"], "review")
        # a runner that died could clear nothing: the folder is still on its task's branch, with loose work in it
        c = self.task("Fog the cistern", needs=["editor"])
        sh(editor, "git checkout -q -b task/%s origin/main && echo lost > lost.txt" % c)
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET branch = %s WHERE id = %s", ("task/" + c, c))
        seen = self.shell_log(self.run_task(b2 := self.task("Another bake", needs=["editor"]), [{"sh": "ls"}, {"sh": DONE}]))[0]["out"]
        self.assertNotIn("lost.txt", seen); self.assertEqual(workspace.parked(editor), [c])
        self.assertEqual(sh(editor, "git show refs/board/parked/%s:lost.txt" % c), "lost")
        sh(editor, "echo stray > stray.txt")                                    # loose work on no task's branch is saved too
        self.run_task(self.task("A third bake", needs=["editor"]), [{"sh": DONE}])
        self.assertEqual(len([p for p in workspace.parked(editor) if p.startswith("unknown-")]), 1)

    def test_an_editor_task_refused_at_its_claim_leaves_the_folder_cleared_and_its_work_saved(self):
        """spec: runner 2.5, 1.6"""
        editor = self.editor(); page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        t = self.task("Light the culverts", needs=["editor"], page=page)
        sh(editor, "git checkout -q -b task/%s origin/main && echo half > half.txt" % t)       # work saved for it before it ever ran
        self.assertEqual(workspace.leave(self.store, editor, t), t); self.assertIsNone(self.row(t)["branch"])
        Starting.autopilot_inline(self)
        Starting.during_prepare(self, lambda: tasks.set_orders(self.store, page, "off"), once=True)
        with self.assertRaises(Refused) as r: self.run_task(t, by="autopilot")
        self.assertIn("standing orders were switched off", str(r.exception))
        self.assertEqual(sh(editor, "git status --porcelain"), "")              # what it put back is not left for the next task
        self.assertEqual(sh(editor, "git rev-parse --abbrev-ref HEAD"), "HEAD")  # nor the task's branch
        self.assertEqual(workspace.parked(editor), [t])                         # saved under its task, though it never recorded its branch
        self.assertEqual(sh(editor, "git show refs/board/parked/%s:half.txt" % t), "half")
        self.assertIsNone(locks.holder(locks.EDITOR))
        tasks.set_orders(self.store, page, "copy")
        said = self.shell_log(self.run_task(t, [{"sh": "cat half.txt"}, {"sh": DONE}], by="autopilot"))[0]["out"]
        self.assertEqual(said.strip(), "half")                                  # and it gets it back when it does start

    def test_a_task_in_the_boards_repo_works_in_a_folder_made_from_it(self):
        """spec: runner 2.7"""
        sh(self.tmp, "git init -q --bare -b main board-origin.git && git init -q -b main boardrepo")
        repo = os.path.join(self.tmp, "boardrepo")
        sh(repo, "mkdir skills && echo craft > skills/qa.md && git add -A && git commit -qm start && git remote add origin %s/board-origin.git && git push -q -u origin main" % self.tmp)
        records.set_setting(self.store, "board_repo", repo)
        t = self.task("Tidy the qa skill", repo="board", work="copy")
        out = self.run_task(t, [{"sh": "ls"}, {"sh": COMMIT}, {"sh": DONE}])
        folder = os.path.join(self.workspaces, t)
        self.assertEqual(self.fake(out)["cwd"], folder); self.assertEqual(self.shell_log(out)[0]["out"].split(), ["skills"])
        self.assertEqual((self.row(t)["status"], self.row(t)["pull_request"]), ("review", 1))
        self.assertEqual(sh(os.path.join(self.tmp, "board-origin.git"), "git log --format=%s -1 task/" + t), "work")
        self.assertEqual(sh(self.origin, "git branch --format='%(refname:short)'"), "main")          # nothing reached the game's repo
        d = os.path.join(os.environ["BOARD_STATE"], "runs", out["run"])
        with open(os.path.join(d, "settings.json")) as f: reads = json.load(f)["permissions"]["additionalDirectories"]
        self.assertIn(os.path.join(self.workspaces, "game-main"), reads); self.assertNotIn(self.game, reads)     # the board's copy, not George's
        with open(os.path.join(d, "system-prompt.md")) as f: self.assertIn("Copy PoE2 exactly.", f.read())   # the work page, read from the game
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = 'closed' WHERE id = %s", (t,))
        self.assertEqual(workspace.tidy(self.store)[0], [folder]); self.assertFalse(os.path.exists(folder))

    def test_the_boards_copy_of_the_game_follows_main_and_georges_checkout_never_moves(self):
        """spec: runner 2.8"""
        from board import landing
        mine = sh(self.game, "git rev-parse HEAD")
        landing.land(self.store)                                                      # a pass makes the copy
        copy = os.path.join(self.workspaces, "game-main")
        with open(os.path.join(os.environ["BOARD_STATE"], "game-main")) as f: self.assertEqual(f.read().strip(), copy)
        other = os.path.join(self.tmp, "other")                                       # main moves on GitHub
        sh(self.tmp, "git clone -q %s other" % self.origin)
        sh(other, "echo new > Docs/New.md && git add -A && git commit -qm moved && git push -q origin main")
        landing.land(self.store)                                                      # and the next pass follows it
        self.assertEqual(sh(copy, "git rev-parse HEAD"), sh(other, "git rev-parse HEAD")); self.assertTrue(os.path.exists(os.path.join(copy, "Docs", "New.md")))
        self.assertEqual(sh(self.game, "git rev-parse HEAD"), mine); self.assertFalse(os.path.exists(os.path.join(self.game, "Docs", "New.md")))
        reader = locks.share(locks.GAME_MAIN)                                         # a hook reading it holds the copy still
        try:
            with mock.patch.object(workspace, "GAME_MAIN_WAIT", 0.3), self.assertRaises(Refused): workspace.game_main(self.store)
        finally:
            reader.release()
        self.assertEqual(workspace.tidy(self.store), ([], []))                        # tidy leaves it, and says nothing of it

    def test_every_commit_runs_the_repos_prose_check_and_a_session_may_not_skip_it(self):
        """spec: runner 2.9
        line: workspace.py PRE_COMMIT_HOOK, PRE_COMMIT_MARK"""
        os.makedirs(os.path.join(self.game, "Tools", "ci"))
        check = os.path.join(self.game, "Tools", "ci", "pre-commit")
        with open(check, "w") as f: f.write('#!/bin/sh\nif [ -f "$(git rev-parse --show-toplevel)/BROKEN" ]; then echo "the prose check fails" >&2; exit 1; fi\n')
        os.chmod(check, 0o755)
        sh(self.game, "git add -A && git commit -qm check && git push -q origin main")
        t = self.task()
        out = self.run_task(t, [{"sh": "touch BROKEN && git add -A && git commit -qm broken 2>&1; echo exit=$?"}, {"sh": "git log -1 --format=%s"}])
        said = self.shell_log(out)
        self.assertIn("the prose check fails", said[0]["out"]); self.assertIn("exit=1", said[0]["out"]); self.assertEqual(said[1]["out"].strip(), "check")
        with open(os.path.join(self.game, ".git", "hooks", "pre-commit")) as f: hook = f.read()                # shared by every checkout of the repo
        self.assertIn(workspace.PRE_COMMIT_MARK, hook); self.assertIn("Tools/ci/pre-commit", hook)
        with open(os.path.join(os.environ["BOARD_STATE"], "runs", out["run"], "settings.json")) as f: deny = json.load(f)["permissions"]["deny"]
        for way in ("git commit*--no-verify*", "git commit* -n*", "git -c *", "git -C * -c *"): self.assertIn("Bash(%s)" % way, deny)
        with open(os.path.join(self.game, ".git", "hooks", "pre-commit"), "w") as f: f.write("#!/bin/sh\nexit 0\n")   # someone else's hook
        with self.assertRaises(Refused) as r: workspace.pre_commit(self.game, "game")
        self.assertIn("already has a pre-commit hook of its own", str(r.exception))
        os.remove(os.path.join(self.game, ".git", "hooks", "pre-commit")); sh(self.game, "git config core.hooksPath elsewhere")
        with self.assertRaises(Refused) as r: workspace.pre_commit(self.game, "game")
        self.assertIn("core.hooksPath", str(r.exception))

    def test_the_board_sees_a_sessions_commits_and_keeps_the_repos_own_post_commit_hook(self):
        """spec: runner 2.9
        line: workspace.py POST_COMMIT_HOOK"""
        hooks = os.path.join(self.game, ".git", "hooks")
        with open(os.path.join(hooks, "post-commit"), "w") as f: f.write('#!/bin/sh\necho own >> "$(git rev-parse --git-common-dir)/own-hook-ran"\n')
        os.chmod(os.path.join(hooks, "post-commit"), 0o755)
        t = self.task(); out = self.run_task(t, [{"context": 30000}, {"sh": COMMIT}, {"sh": DONE}])
        self.assertEqual(out["ended"], "done", self.shell_log(out))
        with open(os.path.join(hooks, "post-commit")) as f: self.assertIn(workspace.PRE_COMMIT_MARK, f.read())
        with open(os.path.join(hooks, workspace.POST_COMMIT_KEPT)) as f: self.assertIn("echo own", f.read())
        with open(os.path.join(self.game, ".git", "own-hook-ran")) as f: self.assertEqual(f.read(), "own\n")    # it still runs
        sh(self.game, "echo x > x.txt && git add x.txt && git commit -qm x")                                          # George's own commit: not noted
        seen = os.path.join(sh(os.path.join(self.workspaces, t), "git rev-parse --absolute-git-dir"), workspace.COMMITS_SEEN)
        with open(seen) as f: self.assertEqual([json.loads(line)["run"] for line in f], [out["run"]])
        self.assertFalse(os.path.exists(os.path.join(self.game, ".git", workspace.COMMITS_SEEN)))
        workspace.post_commit(self.game)                                                    # again: nothing changes
        with open(os.path.join(hooks, workspace.POST_COMMIT_KEPT)) as f: self.assertIn("echo own", f.read())

    def test_two_tasks_starting_in_one_repo_put_the_post_commit_hook_there_one_at_a_time(self):
        """spec: runner 2.9
        line: workspace.py POST_COMMIT_HOOK"""
        import threading
        hooks = os.path.join(self.game, ".git", "hooks"); own = '#!/bin/sh\necho lfs >> "$(git rev-parse --git-common-dir)/own-hook-ran"\n'
        with open(os.path.join(hooks, "post-commit"), "w") as f: f.write(own)
        os.chmod(os.path.join(hooks, "post-commit"), 0o755)
        second, waited, looked = [], [], os.path.lexists
        def paused(path):                    # the first has found no hook kept yet: the second starts now, and must wait
            if path.endswith(workspace.POST_COMMIT_KEPT) and not second:
                second.append(threading.Thread(target=workspace.post_commit, args=(self.game,))); second[0].start()
                second[0].join(0.5); waited.append(second[0].is_alive())
            return looked(path)
        with mock.patch.object(workspace.os.path, "lexists", paused): workspace.post_commit(self.game)
        second[0].join(10)
        self.assertEqual(waited, [True])
        with open(os.path.join(hooks, workspace.POST_COMMIT_KEPT)) as f: self.assertEqual(f.read(), own)        # the repo's own, never the board's
        with open(os.path.join(hooks, "post-commit")) as f: self.assertIn(workspace.PRE_COMMIT_MARK, f.read())
        self.assertEqual([n for n in os.listdir(hooks) if ".board-" in n], [])                                  # nothing half written left
        with open(os.path.join(hooks, workspace.POST_COMMIT_KEPT), "w") as f: f.write(workspace.POST_COMMIT_HOOK % (workspace.PRE_COMMIT_MARK, workspace.PRE_COMMIT_MARK))
        p = subprocess.run("echo y > y.txt && git add y.txt && git commit -qm y", shell=True, cwd=self.game, timeout=30)   # a board hook kept is never run again
        self.assertEqual(p.returncode, 0)

    def test_a_post_commit_hook_put_in_place_halfway_is_finished_by_the_next_task_to_start(self):
        """spec: runner 2.9"""
        hooks = os.path.join(self.game, ".git", "hooks"); own = '#!/bin/sh\necho lfs >> "$(git rev-parse --git-common-dir)/own-hook-ran"\n'
        with open(os.path.join(hooks, "post-commit"), "w") as f: f.write(own)
        os.chmod(os.path.join(hooks, "post-commit"), 0o755)
        with mock.patch.object(workspace, "_publish", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            workspace.post_commit(self.game)                                        # cut off after keeping the repo's own, before the board's is in place
        self.assertTrue(os.path.samefile(os.path.join(hooks, "post-commit"), os.path.join(hooks, workspace.POST_COMMIT_KEPT)))
        workspace.post_commit(self.game)                                            # the next start finishes it
        with open(os.path.join(hooks, "post-commit")) as f: self.assertIn(workspace.PRE_COMMIT_MARK, f.read())
        with open(os.path.join(hooks, workspace.POST_COMMIT_KEPT)) as f: self.assertEqual(f.read(), own)
        t = self.task(); out = self.run_task(t, [{"sh": COMMIT}, {"sh": DONE}])
        self.assertEqual(out["ended"], "done", self.shell_log(out))
        with open(os.path.join(self.game, ".git", "own-hook-ran")) as f: self.assertEqual(f.read(), "lfs\n")
        with open(os.path.join(hooks, workspace.POST_COMMIT_KEPT), "w") as f: f.write("#!/bin/sh\necho other\n")     # two hooks of the repo's own: still refused
        with open(os.path.join(hooks, "post-commit"), "w") as f: f.write(own)
        with self.assertRaises(Refused) as r: workspace.post_commit(self.game)
        self.assertIn("one already kept", str(r.exception))

    def test_tidy_removes_a_closed_tasks_workspace_and_keeps_only_commits_that_are_not_on_github(self):
        """spec: runner 2.4"""
        landed = self.task("Landed"); self.run_task(landed, [{"sh": COMMIT}, {"sh": DONE}])
        unpushed = self.task("Not pushed"); self.run_task(unpushed, [{"sh": COMMIT}])
        dirty = self.task("Has loose files"); self.run_task(dirty, [{"sh": "echo x > loose.txt"}])
        going = self.task("Still open"); self.run_task(going, [{"sh": COMMIT}, {"sh": DONE}])
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET status = 'closed', flag = NULL, outcome = 'Done.' WHERE id IN (%s, %s, %s)", (landed, unpushed, dirty))
        os.makedirs(os.path.join(self.workspaces, "notes"))
        where = lambda t: os.path.join(self.workspaces, t)
        sh(where(landed), "echo regenerated >> work.txt && echo junk > left-behind.txt")     # what a finished session leaves is not work
        removed, kept = workspace.tidy(self.store, dry_run=True)
        self.assertEqual(sorted(removed), sorted([where(landed), where(dirty)])); self.assertTrue(os.path.isdir(where(landed)))
        removed, kept = workspace.tidy(self.store)
        self.assertEqual(sorted(removed), sorted([where(landed), where(dirty)]))
        self.assertFalse(os.path.exists(where(landed))); self.assertFalse(os.path.exists(where(dirty)))
        self.assertEqual(dict(kept), {where(unpushed): "it has commits that are not on GitHub",
                                      where(going): "its task is not closed", where("notes"): "it is not a task's workspace"})
        self.assertTrue(os.path.exists(os.path.join(where(unpushed), "work.txt")))


class TheSession(RunnerCase):
    def run_dir(self, out): return os.path.join(os.environ["BOARD_STATE"], "runs", out["run"])

    def test_the_system_prompt_is_the_role_its_skill_and_its_kind_of_work(self):
        """spec: runner 3.1; spec: prose 1.1, 1.2, 1.5; line: messages.py SKILL_FILES, WORK_PAGE; line: roster.toml qa"""
        out = self.run_task(self.task(work="copy"), [{"sh": DONE}])
        with open(os.path.join(self.run_dir(out), "system-prompt.md")) as f: prompt = f.read()
        self.assertTrue(prompt.startswith("You are the QA tester of George's ARPG studio.\n\nThe skill below names files"))
        self.assertIn(os.path.join(ROOT, "skills", "qa"), prompt); self.assertNotIn("\n---\n", prompt[:600])
        self.assertIn("# What copy work is", prompt); self.assertIn("Copy PoE2 exactly.", prompt)
        self.assertNotIn("stun assertion", prompt)                              # nothing about this task
        with open(os.path.join(self.run_dir(out), "settings.json")) as f: settings = json.load(f)
        self.assertIn("Skill", settings["permissions"]["deny"])
        self.assertEqual(settings["permissions"]["additionalDirectories"], [os.path.join(ROOT, "skills")])
        self.assertIn("Read(/%s)" % os.path.join(ROOT, "roster.toml"), settings["permissions"]["allow"])
        self.assertIn("Edit(/%s/**)" % os.path.join(self.workspaces, out["task"]), settings["permissions"]["allow"])
        argv = self.fake(out)["argv"]
        self.assertEqual(argv[argv.index("--append-system-prompt-file") + 1], os.path.join(self.run_dir(out), "system-prompt.md"))
        self.assertNotIn("--bare", argv)
        plain = self.run_task(self.task("No kind of work"), [{"sh": DONE}])
        with open(os.path.join(self.run_dir(plain), "system-prompt.md")) as f: self.assertNotIn("work is", f.read())

    def test_the_first_message_is_the_task_what_it_sits_under_georges_answers_and_his_rules(self):
        """spec: runner 3.2; spec: prose 1.3, 1.6; line: messages.py FOOTER, UNDER, ANSWERED, RULES"""
        from tests.test_questions import GOOD, TITLE
        root = self.task("Monsters D3b"); t = self.task("The 22 mod rows", parent=root)
        tasks.remove_wait(self.store, t, root) if self.store.one("SELECT 1 AS x FROM waits WHERE task_id = %s", t) else None
        q = questions.ask(self.store, t, TITLE, GOOD); questions.answer(self.store, q, "Stop at the wall.")
        from board import rules
        d = records.decide(self.store, "Copy first", "We copy PoE2."); rules.add(self.store, "Copy before tuning.", decision_id=d)
        rules.add(self.store, "Level design only.", decision_id=d, applies_to="level-design")
        text = self.fake(self.run_task(t, [{"sh": DONE}]))["stdin"]
        self.assertTrue(text.startswith("# Task %s: The 22 mod rows\n\nIn the combo test." % t))
        self.assertIn("%s\n- %s: Monsters D3b (Ready)" % (messages.UNDER, root), text)
        self.assertIn("The question: " + TITLE, text); self.assertIn("George's answer: Stop at the wall.", text)
        self.assertIn(messages.RULES + "\n\ndirection:\n- Copy before tuning.  [direction; enforced by not yet named]", text); self.assertNotIn("Level design only.", text)
        self.assertTrue(text.rstrip().endswith(messages.FOOTER.format(task=t).splitlines()[-1]))

    def test_a_talk_is_the_task_and_the_question_waiting_for_george(self):
        """line: messages.py TALK, WAITING"""
        from tests.test_questions import GOOD, TITLE
        from board import context
        t = self.task("The 22 mod rows"); questions.ask(self.store, t, TITLE, GOOD)
        text = context.talk_message(self.store, tasks.Board(self.store), tasks.get(self.store, t), "qa")
        self.assertTrue(text.startswith(messages.TALK + "\n\n# Task %s: The 22 mod rows" % t))
        self.assertIn(messages.WAITING.format(title=TITLE, body=GOOD.strip()), text)

    def test_every_session_is_new_and_is_recorded_as_a_run(self):
        """spec: runner 3.3"""
        t = self.task()
        a = self.run_task(t, []); tasks.flag(self.store, t, None); b = self.run_task(t, [{"sh": DONE}])
        self.assertNotEqual(a["run"], b["run"])
        for out in (a, b):
            argv = self.fake(out)["argv"]; self.assertEqual(argv[argv.index("--session-id") + 1], out["run"])
            r = self.run_row(out); self.assertEqual((r["kind"], r["role"], r["started_by"], r["workspace"]), ("work", "qa", "george", os.path.join(self.workspaces, t)))
        self.assertEqual(self.fake(b)["env"]["BOARD_TASK"], t); self.assertEqual(self.fake(b)["env"]["BOARD_RUN"], b["run"])

    def test_the_sessions_size_is_kept_for_the_hooks_and_a_helpers_size_is_not_counted(self):
        """spec: runner 3.4"""
        out = self.run_task(self.task(), [{"context": 50000}, {"context": 900000, "helper": True}, {"context": 61000}, {"context": 60000}, {"sh": DONE}])
        self.assertEqual(out["peak"], 61000); self.assertEqual(self.run_row(out)["context_peak"], 61000)
        with open(os.path.join(self.run_dir(out), "usage.json")) as f:
            self.assertEqual(json.load(f), {"context": 60000, "warn": 150000, "stop": 200000, "helper_cap": 4, "sandbox": False, "folder": os.path.join(self.workspaces, self.run_row(out)["task_id"])})

    def hook(self, what, event, tool="Edit", tool_input=None, context=None, d=None):
        d = d or os.path.join(self.tmp, "hookrun"); os.makedirs(d, exist_ok=True)
        if context is not None:
            with open(os.path.join(d, "usage.json"), "w") as f: json.dump({"context": context, "warn": 150000, "stop": 200000, "helper_cap": 2}, f)
        p = subprocess.run([sys.executable, os.path.join(ROOT, "board", "hooks.py"), what], env=dict(os.environ, BOARD_RUN_DIR=d), text=True, capture_output=True,
                           input=json.dumps({"hook_event_name": event, "tool_name": tool, "tool_input": tool_input or {}}))
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout) if p.stdout.strip() else None

    def test_the_budget_hook_warns_past_the_warning_size_and_refuses_work_past_the_stop_size(self):
        """spec: runner 3.5; line: messages.py OVER_BUDGET, PAST_STOP"""
        self.assertIsNone(self.hook("budget", "PostToolUse", context=149999)); self.assertIsNone(self.hook("budget", "PreToolUse"))
        told = self.hook("budget", "PostToolUse", context=150000)
        self.assertEqual(told["hookSpecificOutput"], {"hookEventName": "PostToolUse", "additionalContext": messages.OVER_BUDGET.format(context=150000, limit=150000)})
        self.assertIsNone(self.hook("budget", "PreToolUse"))                    # past the warning, work is still allowed
        no = self.hook("budget", "PreToolUse", context=200000)["hookSpecificOutput"]
        self.assertEqual((no["permissionDecision"], no["permissionDecisionReason"]), ("deny", messages.PAST_STOP.format(context=200000, limit=200000)))
        self.assertEqual(self.hook("budget", "PreToolUse", "Bash", {"command": "python3 Tools/build.py"})["hookSpecificOutput"]["permissionDecision"], "deny")
        for command in ("git add -A && git commit -m rows", "board split --title Rest --body Rows --why Size --checked Tests", "git status"):
            self.assertIsNone(self.hook("budget", "PreToolUse", "Bash", {"command": command}), command)
        self.assertIsNone(self.hook("budget", "PreToolUse", d=os.path.join(self.tmp, "no-reading")))      # nothing to read: say nothing
        full = os.path.join(self.tmp, "full"); os.makedirs(os.path.join(full, "refused"))             # the count can't be written
        self.assertEqual(self.hook("budget", "PreToolUse", context=200000, d=full)["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_the_stop_hook_reminds_three_times_while_no_ending_is_declared(self):
        """spec: runner 3.6; line: messages.py STOP_NUDGE"""
        t = self.task()
        with self.store.change("test") as (cur, _):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES ('run-1', %s, 'work', 'qa', 'george', NOW())", (t,))
        os.environ.update(BOARD_RUN="run-1", BOARD_TASK=t)
        for _ in range(3):
            self.assertEqual(self.hook("stop", "Stop"), {"decision": "block", "reason": messages.STOP_NUDGE.format(task=t)})
        self.assertIsNone(self.hook("stop", "Stop"))
        with self.store.change("test") as (cur, _): cur.execute("UPDATE runs SET declared = 'done' WHERE id = 'run-1'")
        self.assertIsNone(self.hook("stop", "Stop", d=os.path.join(self.tmp, "second")))
        os.environ["BOARD_PORT"] = "1"                                         # the store is away: the hook stays out of the way
        self.assertIsNone(self.hook("stop", "Stop", d=os.path.join(self.tmp, "third")))

    def test_a_session_is_started_with_the_turn_and_spend_caps_and_the_model_in_settings(self):
        """spec: runner 3.7"""
        def flags(out):
            argv = self.fake(out)["argv"]
            return [argv[argv.index(f) + 1] for f in ("--max-turns", "--max-budget-usd", "--model", "--effort")]
        self.assertEqual(flags(self.run_task(self.task(), [{"sh": DONE}])), ["400", "25", "claude-opus-5-5", "medium"])
        art = self.task("A wet floor", owner="technical-art")                  # a role that makes assets thinks harder
        self.assertEqual(flags(self.run_task(art, [{"sh": DONE}]))[2:], ["claude-opus-5-5", "high"])
        for name, value in (("max_turns", "50"), ("task_spend_cap", "7.5"), ("model", "sonnet"), ("effort.qa", "low"), ("effort.technical-art", "inherit")):
            records.set_setting(self.store, name, value)
        self.assertEqual(flags(self.run_task(self.task("Another"), [{"sh": DONE}])), ["50", "7.5", "sonnet", "low"])
        self.assertEqual(flags(self.run_task(self.task("A dry floor", owner="technical-art"), [{"sh": DONE}]))[2:], ["sonnet", "high"])
        records.set_setting(self.store, "model.technical-art", "claude-fable-5-2"); records.set_setting(self.store, "effort.technical-art", "medium")
        self.assertEqual(records.role_settings(self.store, "technical-art"), {"model": "claude-fable-5-2", "model_own": True, "effort": "medium", "effort_own": True})
        for name, value in (("effort.qa", "enormous"), ("effort.wizard", "high"), ("model.george", "opus"), ("colour.qa", "blue")):
            with self.assertRaises(Refused): records.set_setting(self.store, name, value)

    def test_with_the_sandbox_on_shell_commands_are_confined_and_board_commands_run_outside_it(self):
        """spec: runner 3.9, 3.10; line: messages.py ALONE, SANDBOXED"""
        from board import session
        records.set_setting(self.store, "sandbox", "on")
        out = self.run_task(self.task(), [{"sh": DONE}])
        argv = self.fake(out)["argv"]; self.assertEqual(argv[argv.index("--permission-mode") + 1], "dontAsk")     # what isn't allowed is refused
        with open(os.path.join(self.run_dir(out), "settings.json")) as f: box = json.load(f)["sandbox"]
        folder = os.path.join(self.workspaces, out["task"])
        self.assertEqual((box["enabled"], box["autoAllowBashIfSandboxed"], box["failIfUnavailable"], box["allowUnsandboxedCommands"]), (True, True, True, False))
        self.assertEqual(box["filesystem"]["allowWrite"][:2], [folder, os.path.join(self.game, ".git")])      # the workspace, and where its commits go
        self.assertIn("/tmp", box["filesystem"]["allowWrite"]); self.assertNotIn(os.path.expanduser("~"), box["filesystem"]["allowWrite"])
        self.assertEqual(box["filesystem"]["denyWrite"], [os.path.join(ROOT, "skills")])                       # readable, never writable
        self.assertIn("board *", box["excludedCommands"]); self.assertNotIn("github.com", box["network"]["allowedDomains"])
        self.assertEqual(box["network"]["allowAllUnixSockets"], True)       # the socket filter can't run here, so service sockets are hidden instead
        self.assertEqual(box["filesystem"]["denyRead"], ["/run/user/%d" % os.getuid()] + [p for p in session.SOCKETS_HIDDEN if os.path.exists(os.path.expanduser(p))])
        self.assertIn("/run/docker.sock", session.SOCKETS_HIDDEN)
        records.set_setting(self.store, "sandbox_sockets", "blocked")
        with open(os.path.join(self.run_dir(self.run_task(self.task("Sockets blocked"), [{"sh": DONE}])), "settings.json")) as f: strict = json.load(f)["sandbox"]
        self.assertNotIn("allowAllUnixSockets", strict["network"]); self.assertNotIn("denyRead", strict["filesystem"])
        env = self.fake(out)["env"]                                            # the session's git ignores the sandbox's placeholder files
        self.assertEqual(self.shell_log(self.run_task(self.task("Placeholders"), [{"sh": "touch .mcp.json .bashrc real.txt && git status --porcelain"}, {"sh": "rm .mcp.json .bashrc real.txt"}, {"sh": DONE}]))[0]["out"].split(), ["??", "real.txt"])
        seen = self.run_task(self.task("Stand-ins"), [{"sh": "test -f .gitmodules && test ! -s .gitmodules && git status --porcelain"}, {"sh": COMMIT}, {"sh": DONE}])
        self.assertEqual((self.shell_log(seen)[0]["code"], self.shell_log(seen)[0]["out"], seen["ended"]), (0, "", "done"))    # there, empty, and not counted as work
        self.assertFalse(os.path.exists(os.path.join(self.workspaces, seen["task"], ".gitmodules")))                       # and gone when the session is
        self.assertNotIn(".gitmodules", sh(self.origin, "git ls-tree -r --name-only task/" + seen["task"]))
        loop = {"command": "for n in 1 2 3; do echo $n; done | wc -l"}       # inside the sandbox any shape of shell command may run
        d = os.path.join(self.tmp, "boxed")
        self.hook("budget", "PreToolUse", context=1000, d=d)
        with open(os.path.join(d, "usage.json"), "w") as f: json.dump({"context": 1000, "warn": 150000, "stop": 200000, "helper_cap": 2, "sandbox": True}, f)
        said = self.hook("budget", "PreToolUse", "Bash", loop, d=d)["hookSpecificOutput"]
        self.assertEqual((said["permissionDecision"], said["permissionDecisionReason"]), ("allow", messages.SANDBOXED))
        self.assertIsNone(self.hook("budget", "PreToolUse", "Edit", d=d))        # only shell commands: the file tools keep their rules
        self.assertIsNone(self.hook("budget", "PreToolUse", "Bash", loop, context=1000))     # and only when the sandbox is on
        records.set_setting(self.store, "sandbox", "off")
        off = self.run_task(self.task("Unconfined"), [{"sh": DONE}])
        with open(os.path.join(self.run_dir(off), "settings.json")) as f: self.assertNotIn("sandbox", json.load(f))
        records.set_setting(self.store, "sandbox", "on")
        real = session.sandbox_missing; session.sandbox_missing = lambda: ["socat"]; self.addCleanup(setattr, session, "sandbox_missing", real)
        with self.assertRaises(Refused) as r: self.run_task(self.task("No sandbox here"))
        self.assertIn("the sandbox is on in settings and socat is not installed", str(r.exception))
        session.sandbox_missing = real
        os.environ.update(BOARD_RUN="run-x", BOARD_PORT="1")                   # a board command joined to another runs inside the sandbox,
        with self.assertRaises(Refused) as r: self.store.__class__().one("SELECT 1")     # where the store can't be reached: say what to do
        self.assertIn(messages.ALONE, str(r.exception))

    def test_by_default_a_session_is_judged_command_by_command_and_uses_the_repos_connected_programs(self):
        """spec: runner 3.11"""
        from board import session
        self.assertEqual(records.setting(self.store, "sandbox"), "off")
        out = self.run_task(self.task(), [{"sh": DONE}])
        argv = self.fake(out)["argv"]
        self.assertEqual(argv[argv.index("--permission-mode") + 1], "auto"); self.assertIn("--strict-mcp-config", argv); self.assertNotIn("--mcp-config", argv)
        with open(os.path.join(self.run_dir(out), "settings.json")) as f: settings = json.load(f)
        self.assertNotIn("sandbox", settings); allow, deny = settings["permissions"]["allow"], settings["permissions"]["deny"]
        self.assertIn("mcp__*", allow); self.assertIn("Bash(board done *)", allow)
        self.assertEqual([a for a in allow if a.startswith("Bash(") and not a.startswith("Bash(board ")], [])       # no list of programs: each command is judged
        for rule in ("Skill", "Bash(git push*)", "Bash(gh *)", "Bash(sudo *)"): self.assertIn(rule, deny)
        self.assertNotIn("GIT_CONFIG_COUNT", self.fake(out)["env"]); self.assertFalse(os.path.exists(os.path.join(self.workspaces, out["task"], ".gitmodules")))
        # a repo that names the programs its work connects to: its sessions are given exactly those
        sh(self.tmp, "cd other 2>/dev/null || git clone -q origin.git other; cd other && git pull -q && echo '{\"mcpServers\": {\"blender\": {\"command\": \"blender-mcp\"}}}' > .mcp.json && git add -A && git commit -qm mcp && git push -q origin main")
        with_mcp = self.run_task(self.task("Model the valve wheel"), [{"sh": DONE}])
        argv = self.fake(with_mcp)["argv"]
        self.assertEqual(argv[argv.index("--mcp-config") + 1], os.path.join(self.workspaces, with_mcp["task"], ".mcp.json"))

    def test_helper_sessions_past_the_cap_are_refused(self):
        """spec: runner 3.8; line: messages.py HELPER_CAP"""
        self.assertIsNone(self.hook("budget", "PreToolUse", "Agent", context=1000)); self.assertIsNone(self.hook("budget", "PreToolUse", "Agent"))
        no = self.hook("budget", "PreToolUse", "Agent")["hookSpecificOutput"]
        self.assertEqual((no["permissionDecision"], no["permissionDecisionReason"]), ("deny", messages.HELPER_CAP.format(cap=2)))
        self.assertIsNone(self.hook("budget", "PreToolUse", "Edit"))


class InsideASession(RunnerCase):
    def test_a_session_runs_only_its_own_commands_on_its_own_task(self):
        """spec: runner 4.1"""
        mine = self.task(); other = self.task("Another task")
        out = self.run_task(mine, [{"sh": "board settings seats 1"}, {"sh": "board done %s --outcome Closed." % other}, {"sh": "board unflag " + other},
                                   {"sh": "board file --from %s --owner qa --title Mine --body Body." % other},
                                   {"sh": "board show " + other}, {"sh": "board file --owner qa --title 'Found work' --body Body."}, {"sh": DONE}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [1, 1, 1, 1, 0, 0, 0])
        self.assertIn("a session can't run board settings", log[0]["out"]); self.assertIn("can't done for another task", log[1]["out"])
        self.assertEqual(records.setting(self.store, "seats"), "3"); self.assertEqual(self.row(other)["status"], "open")
        found = self.store.one("SELECT parent_id, origin, created_by FROM tasks WHERE title = 'Found work'")
        self.assertEqual((found["parent_id"], found["origin"], found["created_by"]), (mine, "found", "run:" + out["run"]))

    def test_a_roles_sessions_run_the_board_commands_the_roster_gives_it_and_never_georges(self):
        """spec: runner 4.3"""
        other = self.task("Monsters D3b (rpg-59r)", owner="gameplay-engineering"); tasks.flag(self.store, other, "old wording")
        p = self.task("Give the monsters tasks their right owner", owner="producer")
        out = self.run_task(p, [{"sh": "board owner %s game-design" % other}, {"sh": "board rewrite %s --body 'Daemons and the 22 mod rows.' --title 'Monsters D3b'" % other},
                                {"sh": "board new --title 'A new piece' --owner qa --body Body."}, {"sh": "board settings seats 1"},
                                {"sh": "board unflag " + other}, {"sh": "board done %s --outcome Closed." % other}, {"sh": DONE}])
        self.assertEqual([l["code"] for l in self.shell_log(out)], [0, 0, 0, 1, 1, 1, 0])
        row = self.row(other)
        self.assertEqual((row["owner"], row["title"], row["body"], row["flag"], row["status"]), ("game-design", "Monsters D3b", "Daemons and the 22 mod rows.", None, "open"))
        self.assertEqual(tasks.before(self.store, other)["by"], "run:" + out["run"]); self.assertEqual(records.setting(self.store, "seats"), "3")
        with open(os.path.join(os.environ["BOARD_STATE"], "runs", out["run"], "settings.json")) as f: allow = json.load(f)["permissions"]["allow"]
        self.assertIn("Bash(board owner *)", allow); self.assertNotIn("Bash(board answer *)", allow)
        qa = self.run_task(self.task("A tester's task"), [{"sh": "board owner %s qa" % other}, {"sh": DONE}])   # a role given nothing extra
        self.assertEqual(self.shell_log(qa)[0]["code"], 1); self.assertEqual(self.row(other)["owner"], "game-design")
        self.assertEqual(roster.problems({"x": {"status": "active", "identity": "A role.", "commands": ["owner", "answer"]}}),
                         ["x: 'board answer' can't be given to a role; a role can be given: new, wait, unwait, move, owner, rewrite"])
        self.assertEqual(roster.problems(roster.load()), [])

    def test_done_and_split_are_refused_while_work_is_not_committed(self):
        """spec: runner 4.2"""
        t = self.task()
        out = self.run_task(t, [{"sh": "echo work > work.txt"}, {"sh": DONE},
                                {"sh": "board split --title Rest --body Rows. --why Size. --checked Tests."},
                                {"sh": "git add -A && git commit -qm work"}, {"sh": DONE}, {"sh": "board check -- test -f work.txt"}, {"sh": DONE}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [0, 1, 1, 0, 1, 0, 0])              # committed, but no check yet: still refused
        self.assertIn("no passing check is recorded for the last commit", log[4]["out"])
        self.assertIn("1 file(s) have changes that are not committed (work.txt). Commit your work", log[1]["out"])
        self.assertEqual(out["ended"], "done"); self.assertEqual(self.store.all("SELECT id FROM tasks WHERE origin = 'split'"), [])


class AfterItExits(RunnerCase):
    def test_done_with_commits_is_pushed_and_goes_to_review(self):
        """spec: runner 5.1"""
        t = self.task(); out = self.run_task(t, [{"context": 30000}, {"sh": COMMIT}, {"sh": DONE}])
        row = self.row(t)
        self.assertEqual((out["ended"], row["status"], row["pull_request"], row["outcome"]), ("done", "review", 1, "The assertion is in."))
        self.assertEqual(sh(self.origin, "git log --format=%s -1 task/" + t), "work")
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")) as f: pr = json.load(f)["task/" + t]
        self.assertEqual((pr["title"], pr["body"]), ("Add the stun assertion", "The assertion is in.\n\nTask %s on the board." % t))

    def test_done_with_nothing_to_merge_closes_the_task(self):
        """spec: runner 5.2"""
        t = self.task(); child = tasks.file(self.store, "Found", "Body.", "qa", from_task=t)
        out = self.run_task(t, [{"sh": DONE}]); row = self.row(t)
        self.assertEqual((out["ended"], row["status"], row["pull_request"]), ("done", "closed", None)); self.assertIsNotNone(row["closed_at"])
        self.assertEqual(tasks.Board(self.store).not_ready(child), [])            # what waited on it can start

    def test_a_session_that_asks_leaves_the_task_asking_and_its_seat_free(self):
        """spec: runner 5.3"""
        from tests.test_questions import GOOD, TITLE
        body = os.path.join(self.tmp, "q.md")
        with open(body, "w") as f: f.write(GOOD)
        t = self.task(); out = self.run_task(t, [{"sh": COMMIT}, {"sh": "board ask --title %s --body-file %s" % (shlex.quote(TITLE), body)}])
        self.assertEqual((out["ended"], self.row(t)["status"], self.run_row(out)["ended_as"]), ("asking", "asking", "asking"))
        self.assertIsNone(locks.holder(locks.seat(1))); self.assertTrue(os.path.exists(os.path.join(self.workspaces, t, "work.txt")))
        q = questions.open_ones(self.store)[0]; questions.answer(self.store, q["id"], "Stop at the wall.")
        again = self.run_task(t, [{"sh": DONE}])
        self.assertIn("George's answer: Stop at the wall.", self.fake(again)["stdin"]); self.assertEqual(self.row(t)["status"], "review")

    def test_a_split_ends_the_task_like_done_and_its_outcome_says_so(self):
        """spec: runner 5.4"""
        split = "board split --title 'The other 11 rows' --body Rows. --why 'The session is near its size budget' --checked 'The suite passes.'"
        t = self.task(); out = self.run_task(t, [{"sh": COMMIT}, {"sh": split}])
        child = self.store.one("SELECT id FROM tasks WHERE origin = 'split'")["id"]; row = self.row(t)
        self.assertEqual((out["ended"], row["status"], row["pull_request"]), ("split", "review", 1))
        self.assertEqual(row["outcome"], "Split: The session is near its size budget. The rest is %s." % child)
        self.assertEqual(tasks.Board(self.store).not_ready(child), ["it waits on " + t])
        bare = self.task("Nothing to merge"); self.run_task(bare, [{"sh": split}])
        self.assertEqual(self.row(bare)["status"], "closed")

    def test_a_session_that_ends_any_other_way_leaves_the_task_open_and_flagged(self):
        """spec: runner 5.5"""
        for steps, why in (([{"context": 1000}], "its session stopped without board done, board split or board ask"),
                           ([{"subtype": "error_max_turns"}], "its session reached the turn cap"),
                           ([{"subtype": "error_max_budget_usd"}], "its session reached the spend cap"),
                           ([{"exit": 3}], "its session exited with no result (3)")):
            t = self.task("A task"); out = self.run_task(t, steps); row = self.row(t)
            self.assertEqual((out["ended"], row["status"], row["flag"]), ("badly", "open", "ended badly: " + why))
            self.assertEqual(tasks.Board(self.store).not_ready(t), ["it is flagged: ended badly"])

    def test_the_run_records_how_it_ended_its_size_and_cost_and_everything_is_free_again(self):
        """spec: runner 5.6"""
        t = self.task(needs=["batch-unity"]); out = self.run_task(t, [{"context": 42000}, {"sh": DONE}]); r = self.run_row(out)
        self.assertEqual((r["ended_as"], r["declared"], r["context_peak"], float(r["cost_usd"])), ("done", "done", 42000, 0.42))
        self.assertIsNotNone(r["ended_at"])
        for name in (locks.seat(1), locks.task(t), locks.BATCH_UNITY): self.assertIsNone(locks.holder(name))
        ev = self.store.one("SELECT actor, details FROM events WHERE kind = 'run.end'")
        self.assertEqual(json.loads(ev["details"])["ended"], "done")

    def kind_of(self, t, origin, parent):
        with self.store.change("test") as (cur, _):         # as a split or board file makes it, without waiting on its parent
            cur.execute("UPDATE tasks SET origin = %s, parent_id = %s, split_why = 'Size.', split_checked = 'Tests.' WHERE id = %s", (origin, parent, t))
        return t

    def test_a_run_records_its_turns_and_when_it_reached_the_warning_and_the_stop(self):
        """spec: runner 5.8"""
        t = self.task()
        out = self.run_task(t, [{"context": 100000, "id": "m1"}, {"context": 100500, "id": "m1"}, {"context": 150000}, {"sh": COMMIT},
                                {"context": 160000}, {"context": 200000}, {"sh": "ls"}, {"sh": "ls -a"}, {"sh": DONE}])
        self.assertEqual(out["ended"], "done", self.shell_log(out)); r = self.run_row(out)
        self.assertEqual([self.shell_log(out)[i]["code"] for i in (1, 2)], [None, None])        # the hook refused both calls
        self.assertEqual({k: r[k] for k in ("task_kind", "warn_limit", "stop_limit", "turns", "warn_turn", "commits_after_warn", "stop_turn", "refused", "handoff_tokens")},
                         {"task_kind": "new", "warn_limit": 150000, "stop_limit": 200000, "turns": 8, "warn_turn": 2, "commits_after_warn": 1,
                          "stop_turn": 5, "refused": 2, "handoff_tokens": None})
        quiet = self.run_row(self.run_task(self.task("Small"), [{"context": 40000}, {"sh": DONE}]))
        self.assertEqual((quiet["turns"], quiet["warn_turn"], quiet["commits_after_warn"], quiet["stop_turn"], quiet["refused"]), (2, None, None, None, 0))
        found = self.kind_of(self.task("Found on the way"), "found", t)
        self.assertEqual(self.run_row(self.run_task(found, [{"sh": DONE}]))["task_kind"], "follow")
        self.assertEqual(set(runner.TASK_KINDS), {"root", "split", "found", "review"})       # every origin a task has
        self.assertEqual(runner.TASK_KINDS["review"], "fix")

    def test_the_rest_of_a_split_records_what_it_used_before_its_first_commit(self):
        """spec: runner 5.9"""
        parent = self.task("The whole")
        rest = self.kind_of(self.task("The rest"), "split", parent)
        r = self.run_row(self.run_task(rest, [{"context": 30000}, {"context": 45000}, {"sh": COMMIT}, {"context": 52000}, {"sh": "echo more > more.txt && git add -A && git commit -qm more"}, {"context": 60000}, {"sh": DONE}]))
        self.assertEqual((r["task_kind"], r["handoff_tokens"]), ("rest", 45000))
        last = self.kind_of(self.task("Its last piece"), "split", parent)          # its first reply commits
        self.assertEqual(self.run_row(self.run_task(last, [{"context": 38000}, {"sh": COMMIT}, {"sh": DONE}]))["handoff_tokens"], 38000)
        idle = self.kind_of(self.task("Nothing to commit"), "split", parent)
        self.assertIsNone(self.run_row(self.run_task(idle, [{"context": 30000}, {"sh": "git commit -qm nothing"}, {"sh": DONE}]))["handoff_tokens"])   # a commit that failed
        new = self.run_row(self.run_task(self.task("Not a split"), [{"context": 30000}, {"sh": COMMIT}, {"context": 31000}, {"sh": DONE}]))
        self.assertIsNone(new["handoff_tokens"])

    def test_a_commit_is_what_git_recorded_not_what_the_call_said_or_how_it_exited(self):
        """spec: runner 5.8, 5.9"""
        rest = self.kind_of(self.task("The rest"), "split", self.task("The whole"))
        out = self.run_task(rest, [{"context": 160000}, {"sh": "echo 'git commit -m words' && grep -c 'git commit' /dev/null; true"},    # only names it
                                   {"sh": "git commit -qm nothing; git status"},                               # a commit that failed, then a call that did not
                                   {"context": 170000}, {"sh": "echo w > w.txt && git add -A && git commit -qm w && false"},   # a commit, then a check that failed
                                   {"context": 180000}, {"sh": "echo v > v.txt && git add -A && git commit -qm v && git commit --amend -qm v2"},
                                   {"sh": DONE}])
        self.assertEqual([l["code"] for l in self.shell_log(out)[:4]], [0, 0, 1, 0], self.shell_log(out))
        r = self.run_row(out)
        self.assertEqual((r["warn_turn"], r["commits_after_warn"], r["handoff_tokens"]), (1, 3, 170000))
        quiet = self.kind_of(self.task("Nothing committed"), "split", rest)
        r = self.run_row(self.run_task(quiet, [{"context": 160000}, {"sh": "echo git commit -m x"}, {"sh": "git commit -qm none; git log -1"}, {"sh": DONE}]))
        self.assertEqual((r["commits_after_warn"], r["handoff_tokens"]), (0, None))

    def test_a_commit_is_put_to_the_call_that_made_it_while_other_calls_run_and_end_beside_it(self):
        """spec: runner 5.8, 5.9"""
        rest = self.kind_of(self.task("The rest"), "split", self.task("The whole"))
        out = self.run_task(rest, [{"context": 40000}, {"bg": "sleep 1.5 && echo a > a.txt && git add a.txt && git commit -qm a"},   # asked for before the warning
                                   {"context": 160000}, {"sh": "sleep 3"},                     # ends after the first commits
                                   {"context": 170000}, {"sh": "echo b > b.txt && git add b.txt && git commit -qm b"}, {"sh": DONE}])
        self.assertEqual(sh(os.path.join(self.workspaces, rest), "git log --format=%s -2"), "b\na")
        r = self.run_row(out)
        self.assertEqual((r["warn_turn"], r["commits_after_warn"], r["handoff_tokens"]), (3, 1, 40000))
        late = self.kind_of(self.task("Left running"), "split", rest)      # the call's shell ends before the commit's process is made
        out = self.run_task(late, [{"context": 40000}, {"sh": "(sleep 1.5; sh -c 'echo a > a.txt && git add a.txt && git commit -qm a' &) >/dev/null 2>&1 &"},
                                   {"context": 160000}, {"sh": "sleep 3"}, {"context": 170000}, {"sh": DONE}])
        self.assertEqual(sh(os.path.join(self.workspaces, late), "git log --format=%s -1"), "a")
        r = self.run_row(out)
        self.assertEqual((r["warn_turn"], r["commits_after_warn"], r["handoff_tokens"]), (3, 0, 40000))

    def test_a_commit_is_put_to_the_call_by_its_process_session_and_the_ids_handed_out_in_turn(self):
        """spec: runner 5.8"""
        ns = "pid:[1]"
        calls = [{"call": "a", "at": 100, "pid": 500, "ns": ns, "sid": 7}, {"call": "b", "at": 200, "pid": 900, "ns": ns, "sid": 7},
                 {"call": "c", "at": 300, "pid": 4000, "ns": ns, "sid": 7}, {"call": "d", "at": 400, "pid": 30, "ns": ns, "sid": 7}]   # the ids wrapped round before d
        made = lambda sid, at, procs=(): {"sid": sid, "ns": ns, "procs": [[99999, at], *procs]}     # the hook's shell, then what made it
        self.assertEqual(runner._call_of(made(501, 450), calls), "a")             # a's call, ended long before
        self.assertEqual(runner._call_of(made(950, 450), calls), "b")
        self.assertEqual(runner._call_of(made(4100, 450), calls), "c")
        self.assertEqual(runner._call_of(made(10, 450), calls), "c")              # after c's, round past the last id
        self.assertEqual(runner._call_of(made(40, 450), calls), "d")
        self.assertEqual(runner._call_of(made(501, 150), calls), "a")
        self.assertIsNone(runner._call_of(made(950, 150), calls))                 # a session no call noted before the commit made
        self.assertEqual(runner._call_of(made(400, 450), calls), "d")             # ids run on from d's after the wrap
        self.assertEqual(runner._call_of(made(400, 450), calls[:3]), "c")         # the last call's, the ids wrapping round after its hook
        self.assertIsNone(runner._call_of(made(7, 450), calls))                   # the session's own processes, where its hooks run: no call's
        wrapped = [{"call": "a", "at": 100, "pid": 500, "ns": ns, "sid": 7}, {"call": "b", "at": 200, "pid": 4194000, "ns": ns, "sid": 7}]
        self.assertEqual(runner._call_of(made(301, 450, [[301, 210]]), wrapped), "b")  # wrapped between b's hook and its shell, which is still there
        self.assertEqual(runner._call_of(made(301, 450), wrapped), "b")           # and once it has ended
        self.assertEqual(runner._call_of(made(4194100, 450, [[4194100, 150]]), wrapped), "a")   # its shell began before b's hook: a's, whatever its id
        inside = {"sid": 2, "ns": "pid:[9]", "procs": [[5, 260], [4, 255], [1, 210], [0, 50]]}   # the sandbox's own namespace: by when its processes began
        self.assertEqual(runner._call_of(inside, calls), "b")

    def test_board_sizes_groups_the_runs_by_role_and_by_kind_of_task(self):
        """spec: runner 5.10; line: sizes.py LIMITS, KIND_NAMES"""
        t = self.task()
        rows = [  # role, kind, ended, peak, turns, warn_turn, commits after, stop_turn, refused, handoff
            ("engineering", "new", "done", 90000, 40, None, None, None, 0, None),
            ("engineering", "new", "split", 170000, 80, 60, 2, None, 0, None),
            ("engineering", "rest", "done", 120000, 50, None, None, None, 0, 40000),
            ("engineering", "rest", "done", 210000, 90, 50, 1, 85, 3, 70000),
            ("qa", "fix", "badly", 60000, 20, None, None, None, 0, None)]
        with self.store.change("test") as (cur, _):
            for i, (role, kind, ended, peak, turns, wt, ca, st, rf, ho) in enumerate(rows):
                cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as, context_peak, task_kind, turns, warn_limit, stop_limit, "
                            "warn_turn, commits_after_warn, stop_turn, refused, handoff_tokens) VALUES (%s, %s, 'work', %s, 'george', NOW(), NOW(), %s, %s, %s, %s, 150000, 200000, %s, %s, %s, %s, %s)",
                            ("r%d" % i, t, role, ended, peak, kind, turns, wt, ca, st, rf, ho))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as, context_peak) "     # from before these were recorded
                        "VALUES ('old', %s, 'work', 'qa', 'george', NOW(), NOW(), 'done', 155000)", (t,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES ('live', %s, 'work', 'qa', 'george', NOW())", (t,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, context_peak) VALUES ('rev', %s, 'review', 'qa', 'george', NOW(), NOW(), 500000)", (t,))
        from board import sizes
        v = sizes.view(self.store); self.assertEqual(v["runs"], 6)
        eng = {g["name"]: g for g in v["roles"]}["engineering"]
        self.assertEqual({k: eng[k] for k in ("runs", "typical_peak", "largest_peak", "typical_turns", "warned", "stopped", "refused", "turns_after_warn", "commits_after_warn", "splits", "handoffs", "typical_handoff", "largest_handoff")},
                         {"runs": 4, "typical_peak": 145000, "largest_peak": 210000, "typical_turns": 65, "warned": 2, "stopped": 1, "refused": 3, "turns_after_warn": 30,
                          "commits_after_warn": 3, "splits": 1, "handoffs": 2, "typical_handoff": 55000, "largest_handoff": 70000})
        self.assertEqual((eng["warned_share"], eng["stopped_share"]), (0.5, 0.25))
        self.assertEqual(eng["ended"], [{"as": "done", "runs": 3}, {"as": "split", "runs": 1}])
        qa = {g["name"]: g for g in v["roles"]}["qa"]
        self.assertEqual((qa["runs"], qa["warned"], qa["stopped"], qa["ended"]), (2, 1, 0, [{"as": "done", "runs": 1}, {"as": "badly", "runs": 1}]))  # the old run's peak passed the warning
        self.assertEqual([(g["name"], g["runs"]) for g in v["kinds"]], [("new work", 2), ("review fix", 1), ("rest of a split", 2), ("not known", 1)])
        self.assertEqual(sizes.view(self.store, days=1)["runs"], 6)
        records.set_setting(self.store, "context_warn", "175000")       # a measured run keeps its own limits; an older one takes today's
        qa = {g["name"]: g for g in sizes.view(self.store)["roles"]}["qa"]; self.assertEqual(qa["warned"], 0)
        eng = {g["name"]: g for g in sizes.view(self.store)["roles"]}["engineering"]; self.assertEqual(eng["warned"], 2)
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): self.assertEqual(cli.main(["sizes"]), 0)
        printed = buf.getvalue()
        for text in ("Now context_warn 175,000, context_stop 200,000; " + sizes.LIMITS, "By role", "By kind of task", "rest of a split", "done 3, split 1"):
            self.assertIn(text, printed)

    def test_board_sizes_counts_its_days_back_in_utc_and_leaves_unknown_runs_out_of_the_shares(self):
        """spec: runner 5.10"""
        from board import sizes
        now = store_now
        was = os.environ.get("TZ"); os.environ["TZ"] = "America/Chicago"; time.tzset()      # six hours behind UTC
        def back():
            if was is None: os.environ.pop("TZ", None)
            else: os.environ["TZ"] = was
            time.tzset()
        self.addCleanup(back)
        t = self.task()
        with self.store.change("test") as (cur, _):
            for rid, ago, peak, turns, wt in (("in", datetime.timedelta(days=6, hours=23), 160000, 30, 10), ("out", datetime.timedelta(days=7, hours=1), 90000, 20, None),
                                              ("lost", datetime.timedelta(hours=1), None, None, None)):
                cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as, context_peak, task_kind, turns, warn_limit, stop_limit, warn_turn, refused) "
                            "VALUES (%s, %s, 'work', 'qa', 'george', %s, %s, 'done', %s, 'new', %s, 150000, 200000, %s, 0)", (rid, t, now() - ago, now() - ago, peak, turns, wt))
        v = sizes.view(self.store, days=7)
        self.assertEqual((v["runs"], v["all"]["unknown"], v["all"]["warned"], v["all"]["warned_share"]), (2, 1, 1, 1.0))
        self.assertEqual(sizes.view(self.store)["all"]["warned_share"], 0.5)

    def test_a_push_that_fails_leaves_the_task_flagged_and_board_push_finishes_it(self):
        """spec: runner 5.7"""
        os.environ["FAKE_GH_FAIL"] = "1"
        t = self.task(); out = self.run_task(t, [{"sh": COMMIT}, {"sh": DONE}]); row = self.row(t)
        self.assertEqual((out["ended"], row["status"], row["pull_request"]), ("done", "open", None))
        self.assertTrue(row["flag"].startswith("not pushed: gh pr create: gh: could not reach GitHub"), row["flag"])
        with self.assertRaises(Refused): runner.push(self.store, t)
        del os.environ["FAKE_GH_FAIL"]
        with mock.patch.object(reviews, "begin") as begin:
            self.assertEqual(runner.push(self.store, t), 1); row = self.row(t)
        begin.assert_called_once_with(self.store, t)             # the review starts, as after a push that worked
        self.assertEqual((row["status"], row["flag"], row["pull_request"]), ("review", None, 1))
        with self.assertRaises(Refused): runner.push(self.store, t)

    def test_every_board_command_finds_gh_in_local_bin_whatever_path_it_was_started_with(self):
        """spec: runner 5.7"""
        home = tempfile.mkdtemp(dir=self.tmp); os.makedirs(os.path.join(home, ".local", "bin"))
        was = {k: os.environ.get(k) for k in ("HOME", "PATH")}
        def back():
            for k, v in was.items():
                if v is None: os.environ.pop(k, None)
                else: os.environ[k] = v
        self.addCleanup(back)
        os.environ.update(HOME=home, PATH="/usr/bin:/bin")     # systemd's PATH, as a unit started by the page has it
        with contextlib.redirect_stdout(io.StringIO()): cli.main([])
        self.assertIn(os.path.join(home, ".local", "bin"), os.environ["PATH"].split(os.pathsep))


class StoppingAndCrashes(RunnerCase):
    def background(self, t, steps=()):
        self.steps(list(steps) + [{"sleep": 60}])
        p = subprocess.Popen([sys.executable, "-m", "board.cli", "start", t, "--here"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(p.wait); self.addCleanup(p.kill)
        run = wait_for(lambda: self.store.one("SELECT id FROM runs WHERE task_id = %s", t))["id"]
        fake = wait_for(lambda: os.path.exists(os.path.join(os.environ["BOARD_STATE"], "runs", run, "fake.json")) and self.fake({"run": run}))
        return p, run, fake["pid"]

    def gone(self, pid):
        try: os.kill(pid, 0); return False
        except ProcessLookupError: return True

    def test_stop_ends_the_session_and_leaves_the_task_open_flagged_with_its_workspace(self):
        """spec: runner 6.1"""
        t = self.task(); p, run, session_pid = self.background(t)
        self.assertEqual(tasks.Board(self.store).stage_of(t), "Running")
        st = runner.status(self.store)["seats"][0]
        self.assertEqual((st["task"], st["role"], st["what"]), (t, "qa", "running"))
        runner.stop(self.store, t); p.wait(10)
        row = self.row(t)
        self.assertEqual((row["status"], row["flag"]), ("open", "stopped: its session was stopped"))
        self.assertEqual(self.store.one("SELECT ended_as FROM runs WHERE id = %s", run)["ended_as"], "stopped")
        self.assertTrue(self.gone(session_pid)); self.assertTrue(os.path.isdir(os.path.join(self.workspaces, t)))
        with self.assertRaises(Refused): runner.stop(self.store, t)

    def test_a_stopped_task_open_again_keeps_its_needs(self):
        """spec: store 6.7"""
        t = self.task(); p, run, _ = self.background(t)
        runner.stop(self.store, t); p.wait(10); self.assertEqual(self.row(t)["status"], "open")
        with self.assertRaises(Refused) as r: tasks.set_needs(self.store, t, ["editor"])
        self.assertIn("only a task that has never started can be given other needs; %s is open again after a run" % t, str(r.exception))
        self.assertEqual(tasks.needs_of(self.row(t)), [])

    def test_a_task_whose_runner_is_gone_shows_as_crashed_and_watch_sets_it_open_and_flagged(self):
        """spec: runner 6.2"""
        t = self.task(); p, run, session_pid = self.background(t)
        self.assertEqual(runner.watch(self.store), [])                          # alive: nothing to find
        p.send_signal(signal.SIGKILL); p.wait(10)
        self.assertFalse(locks.live(t)); self.assertIsNone(locks.holder(locks.seat(1)))       # free at once
        self.assertEqual(tasks.Board(self.store).stage_of(t), "Crashed")
        wait_for(lambda: self.gone(session_pid))                                # no session outlives its runner
        self.assertEqual(runner.watch(self.store), [t]); row = self.row(t)
        self.assertEqual((row["status"], row["flag"].split(":")[0]), ("open", "crashed"))
        self.assertEqual(self.store.one("SELECT ended_as FROM runs WHERE id = %s", run)["ended_as"], "crashed")
        self.assertEqual(runner.watch(self.store), []); self.assertTrue(os.path.isdir(os.path.join(self.workspaces, t)))


    def test_a_crashed_run_keeps_the_sizes_its_stream_and_hooks_kept_or_is_not_known(self):
        """spec: runner 6.3"""
        t = self.task(); p, run, session_pid = self.background(t, [{"context": 160000}, {"sh": COMMIT}, {"context": 210000}, {"sh": "ls"}])
        wait_for(lambda: os.path.exists(os.path.join(os.environ["BOARD_STATE"], "runs", run, "sh.log")) and len(self.shell_log({"run": run})) == 2)
        p.send_signal(signal.SIGKILL); p.wait(10); wait_for(lambda: self.gone(session_pid))
        self.assertEqual(runner.watch(self.store), [t]); r = self.run_row({"run": run})
        self.assertEqual({k: r[k] for k in ("ended_as", "context_peak", "turns", "warn_turn", "commits_after_warn", "stop_turn", "refused")},
                         {"ended_as": "crashed", "context_peak": 210000, "turns": 4, "warn_turn": 1, "commits_after_warn": 1, "stop_turn": 3, "refused": 1})
        lost = self.task("Lost"); p, run, session_pid = self.background(lost, [{"context": 160000}])
        p.send_signal(signal.SIGKILL); p.wait(10); wait_for(lambda: self.gone(session_pid))
        os.remove(os.path.join(os.environ["BOARD_STATE"], "runs", run, "stream.jsonl"))
        self.assertEqual(runner.watch(self.store), [lost]); r = self.run_row({"run": run})
        self.assertEqual((r["ended_as"], r["context_peak"], r["turns"]), ("crashed", None, None))
        from board import sizes
        self.assertEqual((sizes.view(self.store)["all"]["unknown"], sizes.view(self.store)["all"]["warned_share"]), (1, 1.0))


class TheSchema(RunnerCase):
    def test_migrate_brings_an_older_store_up_and_a_new_store_is_current(self):
        """spec: runner 7.1; line: migrations.py MIGRATIONS"""
        self.assertEqual(migrations.version(self.store), migrations.CURRENT); self.assertEqual(migrations.migrate(self.store), [])
        cur = self.store.conn.cursor()                                         # make it the store as Phase 1 left it
        cur.execute("ALTER TABLE runs DROP CONSTRAINT run_ended_as")
        cur.execute("ALTER TABLE runs ADD CONSTRAINT run_ended_as CHECK (ended_as IS NULL OR ended_as IN ('done', 'split', 'asking', 'badly', 'crashed'))")
        cur.execute("ALTER TABLE tasks DROP CONSTRAINT task_repo"); cur.execute("ALTER TABLE tasks DROP COLUMN repo"); cur.execute("ALTER TABLE tasks DROP COLUMN areas")
        cur.execute("ALTER TABLE findings DROP CONSTRAINT finding_answer"); cur.execute("ALTER TABLE findings DROP CONSTRAINT answer_says_why")
        cur.execute("ALTER TABLE findings DROP COLUMN answer"); cur.execute("ALTER TABLE findings DROP COLUMN answer_note")
        cur.execute("ALTER TABLE tasks DROP COLUMN queued_at")
        cur.execute("ALTER TABLE runs DROP COLUMN session"); cur.execute("ALTER TABLE runs DROP COLUMN answers")
        cur.execute("DROP TABLE balance_entries"); cur.execute("DROP TABLE rules")      # the rules table as Phase 1 made it
        cur.execute("CREATE TABLE rules (id VARCHAR(12) NOT NULL PRIMARY KEY, text MEDIUMTEXT NOT NULL, decision_id VARCHAR(12) NOT NULL, applies_to VARCHAR(40) NOT NULL DEFAULT 'all', "
                    "active BOOLEAN NOT NULL DEFAULT TRUE, set_at DATETIME NOT NULL, retired_at DATETIME, CONSTRAINT rule_text CHECK (CHAR_LENGTH(TRIM(text)) > 0), "
                    "CONSTRAINT rule_retired CHECK ((active AND retired_at IS NULL) OR (NOT active AND retired_at IS NOT NULL)), CONSTRAINT rule_decision FOREIGN KEY (decision_id) REFERENCES decisions (id))")
        cur.execute("INSERT INTO decisions (id, decided_on, title, words, created_at) VALUES ('d-1', '2026-12-01', 'Old', 'Old words.', NOW())")
        cur.execute("INSERT INTO rules (id, text, decision_id, set_at) VALUES ('r-old1', 'An old rule.', 'd-1', NOW())")
        cur.execute("DROP TABLE ledger_entries")                              # no ledger was records before schema 9
        cur.execute("ALTER TABLE questions DROP COLUMN proposals")            # no question put proposals to George before schema 15
        cur.execute("DELETE FROM settings WHERE name = 'schema'"); cur.close(); self.store.conn.commit()
        self.assertEqual(migrations.version(self.store), 1)
        self.assertEqual(migrations.migrate(self.store), list(range(2, 16))); self.assertEqual(migrations.version(self.store), migrations.CURRENT)
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM information_schema.columns WHERE table_schema = DATABASE() "
                                        "AND table_name = 'questions' AND column_name = 'proposals'")["n"], 1)
        said = [json.loads(e["details"])["what"] for e in self.store.all("SELECT details FROM events WHERE kind = 'schema.migrate' ORDER BY id")]
        self.assertEqual(said[-2:], ["standing orders can be run; the queue is only George's mark, worked out live each pass", "a question puts proposals to George, and his answer decides them"])
        t = self.task("Tidy a skill", repo="board"); self.assertEqual(self.row(t)["repo"], "board")
        from board import balance
        self.assertEqual(balance.add(self.store, "Bosses hit harder", "x", "bosses", t), "BL-" + t[2:])
        old = self.store.one("SELECT area, status, decision_id FROM rules WHERE id = 'r-old1'")
        self.assertEqual((old["area"], old["status"], old["decision_id"]), ("direction", "in force", "d-1"))
        with self.store.change("test") as (cur, _):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_as) VALUES ('r', %s, 'work', 'qa', 'george', NOW(), 'stopped')", (t,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_as, session) VALUES ('r2', %s, 'work', 'qa', 'george', NOW(), 'usage', 'r')", (t,))

    def test_migration_12_gives_the_earlier_work_runs_their_kind_of_task(self):
        """spec: runner 7.1"""
        root = self.task("Root"); rest = self.task("Rest"); fix = self.task("Fix")
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET origin = 'split', parent_id = %s, split_why = 'Size.', split_checked = 'Tests.' WHERE id = %s", (root, rest))
            cur.execute("UPDATE tasks SET origin = 'review', parent_id = %s WHERE id = %s", (root, fix))
        cur = self.store.conn.cursor()                                         # make it the store as schema 11 left it
        cur.execute("ALTER TABLE runs DROP CONSTRAINT run_task_kind")
        for col in ("task_kind", "turns", "warn_limit", "stop_limit", "warn_turn", "commits_after_warn", "stop_turn", "refused", "handoff_tokens"):
            cur.execute("ALTER TABLE runs DROP COLUMN " + col)
        for rid, t, kind in (("a", root, "work"), ("b", rest, "work"), ("c", fix, "work"), ("d", root, "review")):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES (%s, %s, %s, 'qa', 'george', NOW())", (rid, t, kind))
        cur.execute("UPDATE settings SET value = '11' WHERE name = 'schema'"); cur.close(); self.store.conn.commit()
        self.assertEqual(migrations.migrate(self.store), [12, 13, 14, 15])
        self.assertEqual({r["id"]: r["task_kind"] for r in self.store.all("SELECT id, task_kind FROM runs")}, {"a": "new", "b": "rest", "c": "fix", "d": None})

    def test_migrations_7_and_14_bring_a_schema_6_store_to_the_queue_as_georges_marks_only(self):
        """spec: runner 7.1"""
        parent = self.task("Reviewed work"); other = self.task("Still open")
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET status = 'review', started_by = 'autopilot', pull_request = 9 WHERE id = %s", (parent,))
            for fid, under, owner in (("t-fix1", parent, "qa"), ("t-fix2", other, "qa"), ("t-fix3", parent, "george")):
                cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) "
                            "VALUES (%s, %s, 'review', 'Fix it', 'The finding.', %s, 'review', '2026-12-01 10:00:00')", (fid, under, owner))
        cur = self.store.conn.cursor()                                         # make it the store as schema 6 left it
        cur.execute("ALTER TABLE tasks DROP COLUMN queued_at")
        cur.execute("DROP TABLE balance_entries"); cur.execute("DROP TABLE ledger_entries")
        cur.execute("ALTER TABLE runs DROP COLUMN session"); cur.execute("ALTER TABLE runs DROP CONSTRAINT run_ended_as")      # and before migration 8
        cur.execute("ALTER TABLE runs DROP COLUMN answers")                                                                     # and 11
        cur.execute("ALTER TABLE runs ADD CONSTRAINT run_ended_as CHECK (ended_as IS NULL OR ended_as IN ('done', 'split', 'asking', 'badly', 'crashed', 'stopped'))")
        cur.execute("UPDATE settings SET value = '6' WHERE name = 'schema'"); cur.close(); self.store.conn.commit()
        self.assertEqual(migrations.version(self.store), 6)
        self.assertEqual(migrations.migrate(self.store), list(range(7, 16))); self.assertEqual(migrations.version(self.store), migrations.CURRENT)
        cols = {r["c"] for r in self.store.all("SELECT column_name AS c FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'tasks'")}
        self.assertIn("queued_at", cols); self.assertFalse({"queued_by", "kept_out"} & cols)
        for t in ("t-fix1", "t-fix2", "t-fix3", parent, other):       # the fix migration 7 queued as autopilot's starts as a fix, live
            self.assertIsNone(self.row(t)["queued_at"], t)
        self.assertEqual(tasks.Board(self.store).queue(), ["t-fix1"])

    def test_a_statement_naming_a_column_that_is_not_there_fails_its_migration_unless_its_migration_drops_it(self):
        """spec: runner 7.1"""
        with mock.patch.object(migrations, "MIGRATIONS", migrations.MIGRATIONS + [(99, "a typo", ["UPDATE tasks SET prioirty = 1"])]):
            with self.assertRaises(Exception): migrations.migrate(self.store)
        self.assertEqual(migrations.version(self.store), migrations.CURRENT)
        with mock.patch.object(migrations, "MIGRATIONS", migrations.MIGRATIONS + [(99, "gone", [migrations.IF_COLUMN("UPDATE tasks SET queued_by = NULL")])]):
            self.assertEqual(migrations.migrate(self.store), [99])

    def test_migration_14_keeps_georges_marks_and_existing_orders_and_takes_out_what_autopilot_queued(self):
        """spec: runner 7.1"""
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        mine = self.task("George's", page=page); auto = self.task("Autopilot's", page=page); plain = self.task("Not queued")
        answered = self.task("Put back by the board")
        asking = self.task("Picked, started, asking"); by_hand = self.task("Picked, then started by hand"); taken = self.task("Picked, then unqueued")
        cur = self.store.conn.cursor()                                         # make it the store as schema 13 left it
        def event(kind, task, **d):
            cur.execute("INSERT INTO events (at, actor, kind, task_id, details) VALUES (NOW(3), 'george', %s, %s, %s)", (kind, task, json.dumps(d)))
        event("queue.add", None, target=page, tasks=[asking, by_hand, taken], by="george")     # his board queue; each started and lost its mark
        event("queue.add", by_hand, by="george"); event("queue.remove", None, target=taken, tasks=[taken])
        cur.execute("UPDATE tasks SET status = 'asking', started_by = 'george' WHERE id = %s", (asking,))
        cur.execute("ALTER TABLE pages DROP CONSTRAINT page_orders"); cur.execute("ALTER TABLE pages ADD CONSTRAINT page_orders CHECK (orders IN ('off', 'copy', 'design'))")
        cur.execute("ALTER TABLE tasks DROP CONSTRAINT task_orders"); cur.execute("ALTER TABLE tasks ADD CONSTRAINT task_orders CHECK (orders IS NULL OR orders IN ('off', 'copy', 'design'))")
        cur.execute("ALTER TABLE tasks ADD COLUMN queued_by VARCHAR(10)"); cur.execute("ALTER TABLE tasks ADD COLUMN kept_out BOOLEAN NOT NULL DEFAULT FALSE")
        cur.execute("UPDATE tasks SET queued_at = NOW(6), queued_by = 'george' WHERE id = %s", (mine,))
        cur.execute("UPDATE tasks SET queued_at = NOW(6), queued_by = 'autopilot', kept_out = TRUE WHERE id = %s", (auto,))
        cur.execute("UPDATE tasks SET queued_at = NOW(6), queued_by = 'george' WHERE id = %s", (answered,))     # as keep_queue put an answered task back
        cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as) VALUES ('ra', %s, 'work', 'qa', 'george', NOW(), NOW(), 'asking')", (answered,))
        cur.execute("ALTER TABLE tasks ADD CONSTRAINT task_queued_by CHECK ((queued_at IS NULL AND queued_by IS NULL) OR (queued_at IS NOT NULL AND queued_by IN ('george', 'autopilot')))")
        cur.execute("UPDATE settings SET value = '13' WHERE name = 'schema'"); cur.close(); self.store.conn.commit()
        self.assertEqual(migrations.migrate(self.store), [14, 15])
        self.assertIsNotNone(self.row(mine)["queued_at"]); self.assertIsNone(self.row(auto)["queued_at"]); self.assertIsNone(self.row(plain)["queued_at"])
        self.assertIsNone(self.row(answered)["queued_at"])
        self.assertIsNotNone(self.row(asking)["queued_at"])                    # his pick goes on after his answer, as it now would
        self.assertIsNone(self.row(by_hand)["queued_at"]); self.assertIsNone(self.row(taken)["queued_at"])
        self.assertEqual(tasks.get_page(self.store, page)["orders"], "copy")
        b = tasks.Board(self.store); self.assertEqual((b.queued_as(mine), b.queued_as(auto), b.queued_as(plain)), ("george", "orders", None))
        tasks.set_orders(self.store, page, "run"); self.assertEqual(tasks.get_page(self.store, page)["orders"], "run")
        with self.store.change("test.rerun") as (cur, _):                      # a run cut off after its columns went runs again cleanly
            cur.execute("UPDATE settings SET value = '13' WHERE name = 'schema'")
        self.assertEqual(migrations.migrate(self.store), [14, 15])


class TheCommands(RunnerCase):
    def run_(self, *argv):
        import contextlib, io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_start_status_log_tidy_and_watch_as_george_types_them(self):
        t = self.task(); self.steps([{"context": 30000}, {"sh": COMMIT}, {"sh": DONE}])
        code, out, _ = self.run_("start", t, "--here")
        self.assertEqual(code, 0); self.assertIn("started %s as qa in seat 1" % t, out)
        self.assertIn("%s ended: done; pull request 1; peak 30,000 tokens; $0.42 at list prices" % t, out)
        self.assertIn("0 of 3 seats taken; 1 of 3 tasks in flight.", self.run_("status")[1])
        log = self.run_("log", t)[1]
        self.assertIn("> Bash: " + COMMIT, log); self.assertIn("== ended: success", log)
        shown = self.run_("show", t)[1]
        self.assertIn("stage: Waiting for its review", shown); self.assertIn("pull request: 1", shown); self.assertIn("ended: done; peak 30,000 tokens; $0.42", shown)
        self.assertIn("kept  %s  (its task is not closed)" % os.path.join(self.workspaces, t), self.run_("tidy", "--dry-run")[1])
        self.assertEqual(self.run_("watch")[1].strip(), "Nothing has crashed.")
        code, _, err = self.run_("start", t, "--here"); self.assertEqual(code, 1); self.assertIn("can't start: it is in review", err)
        self.assertEqual(self.run_("migrate")[1].strip(), "The store is already at schema 15.")

    def test_start_refuses_autopilot_before_anything_goes_to_the_background(self):
        """spec: runner 1.6"""
        t = self.task(); launched = []
        real = runner.launch; runner.launch = lambda *x: launched.append(x) or (["started"], None)
        self.addCleanup(setattr, runner, "launch", real)
        code, _, err = self.run_("start", t, "--by", "autopilot")
        self.assertEqual(code, 1); self.assertIn("autopilot may not start %s: its standing orders are off" % t, err)
        self.assertEqual(launched, [])
        self.assertFalse(os.path.exists(os.path.join(locks.state_dir("starts"), t)))
        self.assertEqual(self.store.all("SELECT id FROM runs WHERE task_id = %s", t), [])

    def test_an_enabled_autopilot_pass_launches_runners_in_priority_order_until_the_seats_are_taken(self):
        """spec: runner 1.7"""
        os.environ.pop("BOARD_STARTS", None)                        # as the timer runs it: each start goes to the background
        records.set_setting(self.store, "seats", "2"); page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        low = self.task("P2", page=page); top = self.task("P0", page=page); mid = self.task("P1", page=page)
        for t, p in ((low, 2), (top, 0), (mid, 1)): tasks.set_priority(self.store, t, p)
        launched, held = [], []
        def launch(tid, by, queued=None, orders=False):            # a background runner: it holds its task and a seat until it ends
            launched.append((tid, by)); held.extend([locks.take(locks.task(tid), task=tid), locks.take_seat(2, task=tid)])
            with self.store.change("test.run", tid) as (cur, _): cur.execute("UPDATE tasks SET status = 'running' WHERE id = %s", (tid,))
            return ["making the workspace", "started %s" % tid], None
        real = runner.launch; runner.launch = launch; self.addCleanup(setattr, runner, "launch", real)
        self.addCleanup(lambda: [l.release() for l in held if l])
        self.assertIn("Autopilot is off", self.run_("autopilot")[1]); self.assertEqual(launched, [])
        self.assertEqual(self.run_("settings", "autopilot", "on")[0], 0)
        code, out, _ = self.run_("autopilot")
        self.assertEqual(code, 0); self.assertEqual(launched, [(top, "autopilot"), (mid, "autopilot")])    # two seats, two runners
        self.assertEqual(out.splitlines(), ["%s started by autopilot: P0" % top, "%s started by autopilot: P1" % mid])
        self.assertEqual(self.run_("autopilot")[1].strip(), "Nothing to start.")      # the seats are still held: the next pass waits
        self.assertEqual(launched, [(top, "autopilot"), (mid, "autopilot")])
        for l in held[2:]: l.release()                                                 # P1's runner ends and frees its seat
        held[2:] = []
        with self.store.change("test.ended", mid) as (cur, _): cur.execute("UPDATE tasks SET status = 'closed', closed_at = NOW(), outcome = 'Done.' WHERE id = %s", (mid,))
        self.assertEqual(self.run_("autopilot")[1].strip(), "%s started by autopilot: P2" % low)
        self.assertEqual(launched[-1], (low, "autopilot"))

    def test_talk_holds_the_boards_code_shared_until_its_session_ends(self):
        """spec: reviews 5.3 (f-runw)"""
        t = self.task(); seen = os.path.join(self.tmp, "seen.txt"); fake = os.path.join(self.tmp, "claude")
        with open(fake, "w") as f: f.write("""#!%s
import fcntl, os
fd = os.open(%r, os.O_RDWR)
try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); said = "free"
except OSError: said = "held"
open(%r, "w").write(said)
""" % (sys.executable, os.path.join(locks.state_dir("locks"), locks.CODE + ".lock"), seen))
        os.chmod(fake, 0o755); os.environ["BOARD_CLAUDE"] = fake
        self.assertEqual(self.run_("talk", t)[0], 0)
        with open(seen) as f: self.assertEqual(f.read(), "held")                    # the checkout cannot move while it runs
        mine = locks.take(locks.CODE); self.assertIsNotNone(mine); mine.release()   # and it is free once the session ends
        mine = locks.take(locks.CODE)                                               # while the checkout moves, no talk starts
        wait, locks.CODE_WAIT = locks.CODE_WAIT, 0.3
        try:
            os.remove(seen); code, _, err = self.run_("talk", t)
            self.assertEqual(code, 1); self.assertIn("being brought up to main", err)
            self.assertFalse(os.path.exists(seen))
            self.assertEqual(len(self.store.all("SELECT id FROM runs WHERE task_id = %s AND kind = 'talk'", t)), 1)
        finally:
            locks.CODE_WAIT = wait; mine.release()

    def test_a_talk_whose_command_is_killed_holds_the_boards_code_until_claude_exits(self):
        """spec: reviews 5.3 (f-c6d6)"""
        t = self.task(); pid = os.path.join(self.tmp, "claude.pid"); fake = os.path.join(self.tmp, "claude")
        with open(fake, "w") as f: f.write("#!/bin/sh\necho $$ > %s\nexec sleep 60\n" % shlex.quote(pid))
        os.chmod(fake, 0o755)
        talk = subprocess.Popen([os.path.join(HERE, "..", "bin", "board"), "talk", t], env=dict(os.environ, BOARD_CLAUDE=fake),
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.monotonic() + 20
        while not os.path.exists(pid) and time.monotonic() < end: time.sleep(0.05)
        with open(pid) as f: claude = int(f.read())
        try:
            talk.send_signal(signal.SIGKILL); talk.wait()                               # the command dies; Claude runs on
            self.assertIsNone(locks.take(locks.CODE))                                   # and the checkout still cannot move
        finally:
            os.kill(claude, signal.SIGKILL)
        end = time.monotonic() + 5
        while (mine := locks.take(locks.CODE)) is None and time.monotonic() < end: time.sleep(0.05)
        self.assertIsNotNone(mine); mine.release()                                      # free once Claude has exited

    def test_as_holds_the_boards_code_shared_until_its_session_ends(self):
        """spec: reviews 5.3 (t-qxe5)"""
        board = os.path.join(self.tmp, "boardrepo"); os.makedirs(board); records.set_setting(self.store, "board_repo", board)
        seen = os.path.join(self.tmp, "seen.txt"); fake = os.path.join(self.tmp, "claude")
        with open(fake, "w") as f: f.write("""#!%s
import fcntl, os
fd = os.open(%r, os.O_RDWR)
try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB); said = "free"
except OSError: said = "held"
open(%r, "w").write(said)
""" % (sys.executable, os.path.join(locks.state_dir("locks"), locks.CODE + ".lock"), seen))
        os.chmod(fake, 0o755); os.environ["BOARD_CLAUDE"] = fake
        self.assertEqual(self.run_("as", "game-design")[0], 0)
        with open(seen) as f: self.assertEqual(f.read(), "held")                    # the checkout cannot move while it runs
        mine = locks.take(locks.CODE); self.assertIsNotNone(mine); mine.release()   # and it is free once the session ends
        mine = locks.take(locks.CODE)                                               # while the checkout moves, no session opens
        wait, locks.CODE_WAIT = locks.CODE_WAIT, 0.3
        try:
            os.remove(seen); code, _, err = self.run_("as", "game-design")
            self.assertEqual(code, 1); self.assertIn("being brought up to main", err)
            self.assertFalse(os.path.exists(seen))
            code, _, err = self.run_("as", "no-such-role")                          # the lock comes before the roster is read
            self.assertEqual(code, 1); self.assertIn("being brought up to main", err)
        finally:
            locks.CODE_WAIT = wait; mine.release()

    def test_an_as_whose_command_is_killed_holds_the_boards_code_until_claude_exits(self):
        """spec: reviews 5.3 (t-qxe5)"""
        board = os.path.join(self.tmp, "boardrepo"); os.makedirs(board); records.set_setting(self.store, "board_repo", board)
        pid = os.path.join(self.tmp, "claude.pid"); fake = os.path.join(self.tmp, "claude")
        with open(fake, "w") as f: f.write("#!/bin/sh\necho $$ > %s\nexec sleep 60\n" % shlex.quote(pid))
        os.chmod(fake, 0o755)
        as_ = subprocess.Popen([os.path.join(HERE, "..", "bin", "board"), "as", "game-design"], env=dict(os.environ, BOARD_CLAUDE=fake),
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        end = time.monotonic() + 20
        while not os.path.exists(pid) and time.monotonic() < end: time.sleep(0.05)
        with open(pid) as f: claude = int(f.read())
        try:
            as_.send_signal(signal.SIGKILL); as_.wait()                                 # the command dies; Claude runs on
            self.assertIsNone(locks.take(locks.CODE))                                   # and the checkout still cannot move
        finally:
            os.kill(claude, signal.SIGKILL)
        end = time.monotonic() + 5
        while (mine := locks.take(locks.CODE)) is None and time.monotonic() < end: time.sleep(0.05)
        self.assertIsNotNone(mine); mine.release()                                      # free once Claude has exited

    def test_as_opens_a_session_of_georges_own_with_a_roles_skill_and_no_task(self):
        """line: roster.toml game-design"""
        os.environ["FAKE_ARGV_FILE"] = os.path.join(self.tmp, "argv.json")
        board = os.path.join(self.tmp, "boardrepo"); os.makedirs(board); records.set_setting(self.store, "board_repo", board)
        self.assertEqual(self.run_("as", "game-design")[0], 0)
        with open(os.environ["FAKE_ARGV_FILE"]) as f: self.assertEqual(json.load(f)["cwd"], board)      # the board's checkout, unless asked
        self.assertEqual(self.run_("as", "game-design", "--in", "game", "--work", "copy")[0], 0)
        with open(os.environ["FAKE_ARGV_FILE"]) as f: seen = json.load(f)
        self.assertEqual(seen["cwd"], self.game); self.assertNotIn("-p", seen["argv"]); self.assertNotIn("--permission-mode", seen["argv"])
        with open(seen["argv"][seen["argv"].index("--append-system-prompt-file") + 1]) as f: prompt = f.read()
        self.assertTrue(prompt.startswith("You are the game designer of George's ARPG studio.")); self.assertIn("# What copy work is", prompt)
        self.assertEqual(self.run_("as", "producer", "--in", "here")[0], 0)
        code, _, err = self.run_("as", "audio"); self.assertEqual(code, 1); self.assertIn("audio has no agent here yet", err)
