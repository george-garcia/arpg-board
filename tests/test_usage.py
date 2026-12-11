"""The usage stop: a hard stop at a share of Claude's usage, every session stopped, each resumed in its own session
after the reset. Spec: docs/reference/specs/runner.md, section 9. Claude Code is the stand-in tests/fake_claude.py."""
import contextlib, io, os, subprocess, sys, time

from board import cli, locks, messages, page, records, runner, tasks, usage
from board.store import Refused
from tests.support import HERE, RunnerCase
from tests.test_page import PageCase
from tests.test_queue import QueueCase
from tests.test_runner import DONE, wait_for

ROOT = os.path.dirname(HERE)


def info(used, resets=None, status="allowed"):
    """A rate_limit_info as Claude Code sends it: the seven-day window at that share."""
    resets = resets or int(time.time()) + 3 * 86400
    return {"status": status, "resetsAt": resets, "rateLimitType": "seven_day", "isUsingOverage": False,
            "unifiedWindows": {"seven_day": {"utilization": used, "resetsAt": resets, "status": status}}}


class UsageCase(RunnerCase):
    def run_(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def under(self):
        """A reading well under the stop, as a session after the reset would bring."""
        usage.record(self.store, usage.reading(info(0.1)))

    def background(self, t):
        self.steps([{"context": 1000}, {"sleep": 60}])
        p = subprocess.Popen([sys.executable, "-m", "board.cli", "start", t, "--here"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(p.wait); self.addCleanup(p.kill)
        wait_for(lambda: (locks.holder(locks.task(t)) or {}).get("what") == "running")
        return p

    def ended(self, out):
        return self.store.one("SELECT ended_as FROM runs WHERE id = %s", out["run"])["ended_as"]


class TheUsageStop(UsageCase):
    def test_each_reading_is_kept_and_status_and_the_page_show_it_with_the_stop(self):
        """spec: runner 9.1"""
        t = self.task(); self.run_task(t, [{"rate": info(0.42)}, {"sh": DONE}])
        r = usage.latest(self.store)
        self.assertEqual(r["windows"]["seven_day"]["used"], 0.42); self.assertFalse(r["refused"])
        self.assertIn("seven_day 42%", self.run_("status")[1]); self.assertIn("the usage stop is 99%", self.run_("status")[1])
        u = page.status(self.store)["usage"]
        self.assertEqual((u["windows"][0]["name"], u["windows"][0]["used"], u["stop"], u["stopped"]), ("seven_day", 0.42, 99, None))

    def test_a_reading_at_the_stop_ends_the_session_for_usage_and_its_task_waits_in_the_queue_unflagged(self):
        """spec: runner 9.2, 9.4; line: cli.py WHY_QUEUED"""
        resets = int(time.time()) + 7200
        t = self.task(); out = self.run_task(t, [{"context": 1000}, {"rate": info(0.99, resets)}, {"sleep": 30}])
        row = self.row(t); run = self.run_row(out)
        self.assertEqual((out["ended"], self.ended(out), row["status"], row["flag"]), ("usage", "usage", "open", None))
        b = tasks.Board(self.store)                # nothing is written into the queue: it resumes from it as George started it
        self.assertIsNone(row["queued_at"]); self.assertEqual((b.queued_as(t), b.starts_as(t)), ("usage", "george"))
        self.assertEqual(b.stage_of(t), "Paused for usage"); self.assertIn(t, b.in_flight()); self.assertEqual(b.queue(), [t])
        self.assertIn("(none; paused for usage)", self.run_("status")[1])
        s = usage.state(self.store)
        self.assertEqual(s["until"], resets + usage.MARGIN); self.assertIn("the seven_day window is at 99%", s["stopped"])
        self.assertTrue(os.path.isdir(os.path.join(self.workspaces, t)))

    def test_the_plans_refusal_stops_it_from_the_stream_the_result_or_only_the_conversation(self):
        """spec: runner 9.2"""
        resets = int(time.time()) + 5 * 3600; records.set_setting(self.store, "wip_limit", "8")    # each paused task keeps its place in flight
        ways = {"stream": [{"context": 1000}, {"refused": info(1.0, resets, "rejected")}, {"exit": 1}],
                "result": [{"context": 1000}, {"result": {"is_error": True, "api_error": "usage_limit_reached", "api_error_status": 429}}],
                "conversation": [{"context": 1000}, {"quiet_refusal": info(1.0, resets, "rejected")}, {"exit": 1}]}
        for way, steps in ways.items():
            with self.subTest(way):
                self.under(); t = self.task(way); out = self.run_task(t, steps)
                self.assertEqual((out["ended"], self.row(t)["flag"]), ("usage", None))
                s = usage.state(self.store); self.assertTrue(s["stopped"].startswith("the plan refused"))
                self.assertEqual(s["until"], resets + usage.MARGIN if way != "result" else s["until"])
        self.under(); t = self.task("A plain failure"); out = self.run_task(t, [{"context": 1000}, {"exit": 1}])
        self.assertEqual(out["ended"], "badly")                                  # no refusal anywhere: it ended badly, as before

    def test_with_the_stop_set_to_none_only_the_plans_refusal_stops_it(self):
        """spec: runner 9.2"""
        records.set_setting(self.store, "usage_stop", "none")
        usage.record(self.store, usage.reading(info(0.995)))
        self.assertIsNone(usage.state(self.store)["stopped"])
        usage.record(self.store, usage.reading(info(1.0, status="rejected")))
        self.assertTrue(usage.state(self.store)["stopped"].startswith("the plan refused"))
        for bad in ("0", "101", "half"):
            with self.assertRaises(Refused): records.set_setting(self.store, "usage_stop", bad)
        records.set_setting(self.store, "usage_stop", "100")

    def test_a_session_that_declared_done_before_the_stop_ends_done(self):
        """spec: runner 9.4"""
        t = self.task(); out = self.run_task(t, [{"sh": DONE}, {"rate": info(0.99)}])
        self.assertEqual((out["ended"], self.row(t)["status"]), ("done", "closed"))


class WhileItHolds(UsageCase):
    def test_nothing_starts_and_start_says_why_it_waits(self):
        """spec: runner 9.3"""
        usage.record(self.store, usage.reading(info(0.995)))
        t = self.task()
        code, _, err = self.run_("start", t, "--here")
        self.assertEqual(code, 1); self.assertIn("can't start: the usage stop holds until", err)
        code, out, _ = self.run_("start", t)
        self.assertEqual(code, 0); self.assertIn("%s is queued, 1 of 1: the usage stop holds until" % t, out)
        os.environ["BOARD_STARTS"] = "unit"; self.assertEqual(runner.dispatch(self.store), [])
        self.assertIn("Stopped until", self.run_("status")[1])

    def test_a_pass_stops_every_running_session_and_lowering_the_setting_does_it(self):
        """spec: runner 9.3, 9.4"""
        a, b = self.task("First"), self.task("Second")
        records.set_setting(self.store, "seats", "2")
        pa, pb = self.background(a), self.background(b)
        usage.record(self.store, usage.reading(info(0.42)))
        records.set_setting(self.store, "usage_stop", "40")                     # George lowers the stop in Settings
        os.environ["BOARD_STARTS"] = "unit"; self.assertEqual(runner.dispatch(self.store), [])
        pa.wait(20); pb.wait(20)
        for t in (a, b):
            row = self.row(t)
            self.assertEqual((row["status"], row["flag"], tasks.Board(self.store).stage_of(t)), ("open", None, "Paused for usage"))
            self.assertEqual(self.store.one("SELECT ended_as FROM runs WHERE task_id = %s", t)["ended_as"], "usage")

    def test_a_running_session_stops_itself_on_the_next_look_at_the_stop(self):
        """spec: runner 9.3"""
        os.environ["BOARD_USAGE_CHECK"] = "0"
        t = self.task(); self.steps([{"context": 1000}, {"sleep": 1}, {"context": 2000}, {"sleep": 60}])
        p = subprocess.Popen([sys.executable, "-m", "board.cli", "start", t, "--here"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(p.wait); self.addCleanup(p.kill)
        wait_for(lambda: (locks.holder(locks.task(t)) or {}).get("what") == "running")
        usage.record(self.store, usage.reading(info(0.995)))                    # another session's reading
        p.wait(20)
        self.assertEqual(self.store.one("SELECT ended_as FROM runs WHERE task_id = %s", t)["ended_as"], "usage")

    def test_needs_you_says_the_stop_holds_and_until_when(self):
        """spec: runner 9.7"""
        usage.record(self.store, usage.reading(info(0.995)))
        said = [i["why"] for i in page.needs_you(self.store)["items"] if i["what"] == "board"]
        self.assertTrue(any(w.startswith("The usage stop holds until ") and "Raise usage_stop in Settings" in w for w in said))
        self.under(); self.assertFalse([i for i in page.needs_you(self.store)["items"] if "usage stop" in i.get("why", "")])


class Resuming(UsageCase):
    def paused(self, title="Add the stun assertion"):
        """A task whose session the plan refused: its result says so, and what it cost until then."""
        t = self.task(title); out = self.run_task(t, [{"context": 1000}, {"result": {"is_error": True, "api_error": "usage_limit_reached", "api_error_status": 429}}])
        self.assertEqual(out["ended"], "usage"); self.under()
        return t, out

    def test_a_task_stopped_for_usage_resumes_its_own_session_told_only_to_carry_on(self):
        """spec: runner 9.5; line: messages.py RESUMED"""
        t, first = self.paused()
        again = self.run_task(t, [{"sh": DONE}, {"cost": 0.30}])                 # Claude Code says 0.72: the 0.42 it carried, and this run's
        fake = self.fake(again); argv = fake["argv"]
        self.assertEqual(argv[argv.index("--resume") + 1], first["run"]); self.assertNotIn("--session-id", argv)
        self.assertEqual(fake["stdin"], messages.RESUMED)
        self.assertIn("--append-system-prompt-file", argv); self.assertIn("--max-budget-usd", argv)     # the same settings
        row = self.run_row(again)
        self.assertEqual((again["ended"], row["session"], float(row["cost_usd"])), ("done", first["run"], 0.30))
        self.assertEqual(self.row(t)["status"], "closed")

    def test_with_its_conversation_gone_it_starts_a_fresh_session_in_the_same_workspace(self):
        """spec: runner 9.5"""
        from board import session
        t, first = self.paused()
        os.remove(session.transcript(os.path.join(self.workspaces, t), first["run"]))
        again = self.run_task(t, [{"sh": DONE}])
        argv = self.fake(again)["argv"]
        self.assertNotIn("--resume", argv); self.assertEqual(argv[argv.index("--session-id") + 1], again["run"])
        self.assertEqual(self.fake(again)["cwd"], os.path.join(self.workspaces, t))

    def test_the_page_shows_a_paused_task_with_a_resume_button_that_starts_it(self):
        """spec: runner 9.5"""
        t, _ = self.paused()
        self.assertEqual(page.task(self.store, t)["stage"], "Paused for usage")
        with open(os.path.join(ROOT, "board", "page.html")) as f: html = f.read()
        self.assertIn('if (t.stage === "Paused for usage") a.push(\'<button class="primary" data-cmd="start \' + t.id + \'">Resume</button>\');', html)


class OnThePage(PageCase):
    """The usage stop as George sees and drives it, in headless Chromium."""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from playwright.sync_api import sync_playwright
        cls.pw = sync_playwright().start(); cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop(); super().tearDownClass()

    def test_the_page_shows_the_usage_and_the_stop_and_a_paused_tasks_resume_button_resumes_its_session(self):
        """spec: runner 9.1, 9.5, 9.7"""
        resets = int(time.time()) + 3600
        t = self.task()
        self.steps([{"context": 1000}, {"refused": info(1.0, resets, "rejected")}, {"exit": 1}])
        first = runner.start(self.store, t); self.assertEqual(first["ended"], "usage")
        tab = self.browser.new_page(viewport={"width": 1280, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=needs&t=%s" % (self.port, t)); tab.wait_for_selector("#drawer.open h1")
        tab.wait_for_selector("#usage.warn")
        head = tab.inner_text("#usage")
        self.assertIn("usage seven_day 100%", head); self.assertIn("stop 99%", head); self.assertIn("stopped until", head)
        self.assertIn("The usage stop holds until", tab.inner_text("#main"))
        self.assertIn("Paused for usage", tab.inner_text("#drawer"))
        usage.record(self.store, usage.reading(info(0.05)))                     # the window has reset
        os.environ["BOARD_STARTS"] = "inline"; self.steps([{"sh": DONE}])
        tab.click("#drawer button:has-text('Resume')")
        again = wait_for(lambda: self.store.one("SELECT id, ended_as FROM runs WHERE task_id = %s AND id <> %s AND ended_as IS NOT NULL", t, first["run"]), 60)
        argv = self.fake({"run": again["id"]})["argv"]
        self.assertEqual(argv[argv.index("--resume") + 1], first["run"]); self.assertEqual(again["ended_as"], "done")


class AfterTheReset(QueueCase):
    def test_one_session_goes_first_and_the_rest_once_a_reading_shows_usage_under_the_stop(self):
        """spec: runner 9.6"""
        then = time.time() - 7200
        usage.record(self.store, usage.reading(info(0.99, int(then + 3600)), at=then))     # the stop, and its window has reset since
        self.assertTrue(usage.state(self.store)["trial"])
        a, b, c = self.task("A"), self.task("B"), self.task("C")
        for t in (a, b, c): tasks.enqueue(self.store, t)
        runner.dispatch(self.store); self.assertEqual(self.launched, [a])
        runner.dispatch(self.store); self.assertEqual(self.launched, [a])        # it runs: nothing else goes yet
        usage.record(self.store, usage.reading(info(0.02)))                      # its first reading, under the stop
        runner.dispatch(self.store); self.assertEqual(self.launched, [a, b, c])


class TheFindingsOfItsReview(UsageCase):
    def test_start_here_says_the_task_is_paused_for_usage(self):
        """spec: runner 9.4"""
        t = self.task(); self.steps([{"context": 1000}, {"refused": info(1.0, status="rejected")}, {"exit": 1}])
        code, out, _ = self.run_("start", t, "--here")
        self.assertEqual(code, 0); self.assertIn("%s ended: paused for usage" % t, out)

    def test_a_resumed_session_that_fails_otherwise_ends_badly_not_on_its_old_refusal(self):
        """spec: runner 9.2"""
        t = self.task(); out = self.run_task(t, [{"context": 1000}, {"quiet_refusal": info(1.0, status="rejected")}, {"exit": 1}])
        self.assertEqual(out["ended"], "usage"); self.under()
        again = self.run_task(t, [{"context": 1000}, {"exit": 1}])
        self.assertIn("--resume", self.fake(again)["argv"])
        self.assertEqual((again["ended"], self.row(t)["flag"].split(":")[0]), ("badly", "ended badly"))

    def test_a_bare_429_is_no_refusal_and_a_refusal_naming_no_window_keeps_the_reset_last_read(self):
        """spec: runner 9.2"""
        resets = int(time.time()) + 2 * 86400
        usage.record(self.store, usage.reading(info(0.5, resets)))
        t = self.task(); out = self.run_task(t, [{"context": 1000}, {"result": {"is_error": True, "api_error_status": 429}}])
        self.assertEqual(out["ended"], "badly"); self.assertIsNone(usage.state(self.store)["stopped"])
        t = self.task("Refused"); out = self.run_task(t, [{"context": 1000}, {"result": {"is_error": True, "api_error": "usage_limit_reached"}}])
        self.assertEqual(out["ended"], "usage"); self.assertEqual(usage.state(self.store)["until"], resets + usage.MARGIN)

    def test_a_reading_that_names_another_window_does_not_lift_the_stop(self):
        """spec: runner 9.1, 9.2"""
        usage.record(self.store, usage.reading(info(0.99)))
        usage.record(self.store, usage.reading({"status": "allowed", "rateLimitType": "five_hour", "utilization": 0.2, "resetsAt": int(time.time()) + 3600}))
        s = usage.state(self.store)
        self.assertIn("the seven_day window is at 99%", s["stopped"]); self.assertEqual(sorted(s["reading"]["windows"]), ["five_hour", "seven_day"])

    def test_the_same_reading_is_kept_once(self):
        """spec: runner 9.1"""
        r = info(0.42, int(time.time()) + 3600)
        for _ in range(3): usage.record(self.store, usage.reading(r))
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'usage.seen'")["n"], 1)

    def test_a_start_whose_workspace_was_being_made_when_the_stop_began_does_not_start(self):
        """spec: runner 9.3"""
        from unittest import mock
        from board import workspace
        real = workspace.prepare
        def slow(*a, **kw):
            made = real(*a, **kw); usage.record(self.store, usage.reading(info(0.995))); return made
        t = self.task()
        with mock.patch.object(workspace, "prepare", slow):
            with self.assertRaises(Refused) as e: self.run_task(t, [{"sh": DONE}])
        self.assertIn("the usage stop holds until", str(e.exception))
        row = self.row(t); self.assertEqual((row["status"], row["flag"]), ("open", None))

    def test_a_late_stop_signal_ends_no_board_process(self):
        """spec: runner 9.3"""
        import signal
        t = self.task(); self.run_task(t, [{"sh": DONE}])
        os.kill(os.getpid(), signal.SIGUSR1); time.sleep(0.2)                 # it arrives after the session is over
        self.assertEqual(self.row(t)["status"], "closed")


class ItsSecondReview(UsageCase):
    def test_a_refusal_naming_no_reset_waits_for_the_window_nearest_its_limit(self):
        """spec: runner 9.2"""
        soon, later = int(time.time()) + 7200, int(time.time()) + 5 * 86400
        usage.record(self.store, usage.reading({"status": "allowed", "unifiedWindows": {"five_hour": {"utilization": 0.97, "resetsAt": soon}, "seven_day": {"utilization": 0.4, "resetsAt": later}}}))
        usage.record(self.store, usage.reading({}, refused=True))
        self.assertEqual(usage.state(self.store)["until"], soon + usage.MARGIN)

    def test_a_conversation_ending_on_a_bare_429_is_no_refusal(self):
        """spec: runner 9.2"""
        t = self.task(); out = self.run_task(t, [{"context": 1000}, {"throttle_note": True}, {"exit": 1}])
        self.assertEqual(out["ended"], "badly"); self.assertIsNone(usage.latest(self.store))

    def test_a_window_read_before_its_reset_holds_nothing_once_a_newer_reading_comes(self):
        """spec: runner 9.6"""
        then = time.time() - 7200
        usage.record(self.store, usage.reading(info(0.99, int(then + 3600)), at=then))
        self.assertTrue(usage.state(self.store)["trial"])
        usage.record(self.store, usage.reading({"status": "allowed", "rateLimitType": "five_hour", "utilization": 0.1, "resetsAt": int(time.time()) + 3600}))
        s = usage.state(self.store); self.assertEqual((s["stopped"], s["trial"]), (None, False))

    def test_a_refusal_after_a_past_reset_holds_an_hour_and_each_refusal_is_kept(self):
        """spec: runner 9.2"""
        then = time.time() - 7200
        usage.record(self.store, usage.reading(info(0.3, int(then + 3600)), at=then))      # its reset is past
        usage.record(self.store, usage.reading({}, refused=True)); usage.record(self.store, usage.reading({}, refused=True))
        s = usage.state(self.store)
        self.assertTrue(s["stopped"].startswith("the plan refused")); self.assertGreater(s["until"], time.time() + 3000)
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'usage.seen'")["n"], 3)

    def test_a_store_out_of_reach_for_a_reading_leaves_the_session_running(self):
        """spec: runner 9.3"""
        from unittest import mock
        t = self.task()
        with mock.patch.object(usage, "record", side_effect=RuntimeError("the store is restarting")):
            out = self.run_task(t, [{"rate": info(0.3)}, {"sh": DONE}])
        self.assertEqual((out["ended"], self.row(t)["status"]), ("done", "closed"))

    def test_told_of_the_stop_after_its_claim_it_does_not_start_claude_and_a_late_signal_ends_nothing(self):
        """spec: runner 9.3, 9.4"""
        import signal
        from unittest import mock
        real = runner.open_run
        def claimed(*a, **kw):
            run = real(*a, **kw); usage.record(self.store, usage.reading(info(0.995))); return run
        t = self.task()
        with mock.patch.object(runner, "open_run", claimed): out = self.run_task(t, [{"sh": DONE}])
        self.assertEqual(out["ended"], "usage")
        self.assertFalse(os.path.exists(os.path.join(os.environ["BOARD_STATE"], "runs", out["run"], "fake.json")))     # never started
        os.kill(os.getpid(), signal.SIGUSR1); time.sleep(0.2)
        self.assertFalse(runner._usage_asked.is_set())

    def test_a_task_autopilot_started_resumes_after_a_usage_pause_as_autopilots_whatever_its_orders_now(self):
        """spec: runner 9.4; line: cli.py STILL"""
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "run"); t = self.task(page=page)
        out = self.run_task(t, [{"context": 1000}, {"rate": info(0.99)}, {"sleep": 30}], by="autopilot")
        self.assertEqual(out["ended"], "usage"); self.assertIsNone(self.row(t)["queued_at"])
        self.assertFalse(self.store.one("SELECT 1 AS x FROM events WHERE kind = 'queue.add' AND task_id = %s", t))     # nothing is written into the queue
        b = tasks.Board(self.store); self.assertEqual((b.queue(), b.starts_as(t)), ([t], "autopilot"))
        tasks.set_orders(self.store, page, "off")  # it was in flight already: it resumes, as autopilot's
        b = tasks.Board(self.store); self.assertEqual((b.queue(), b.starts_as(t)), ([t], "autopilot")); self.assertIn(t, b.in_flight())
        records.set_setting(self.store, "autopilot", "off")
        self.assertEqual(runner.queue_view(self.store)[0]["held"], "autopilot is off in settings")
        out = self.run_("unqueue", t)[1]
        self.assertIn("%s  still in the queue: paused for usage, it resumes as whoever started it; board flag holds it" % t, out)

    def test_needs_you_says_raise_the_stop_only_when_the_plan_did_not_refuse(self):
        """spec: runner 9.7"""
        usage.record(self.store, usage.reading(info(1.0, status="rejected")))
        said = [i["why"] for i in page.needs_you(self.store)["items"] if i["what"] == "board"]
        self.assertTrue(any(w.startswith("The usage stop holds until") for w in said)); self.assertFalse(any("Raise usage_stop" in w for w in said))


class ItsThirdReview(UsageCase):
    def test_a_resumed_session_that_ends_before_writing_anything_is_no_refusal(self):
        """spec: runner 9.2"""
        t = self.task(); out = self.run_task(t, [{"context": 1000}, {"quiet_refusal": info(1.0, status="rejected")}, {"exit": 1}])
        self.assertEqual(out["ended"], "usage"); self.under()
        seen = self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'usage.seen'")["n"]
        again = self.run_task(t, [{"exit_first": 1}])
        self.assertIn("--resume", self.fake(again)["argv"])
        self.assertEqual((again["ended"], self.row(t)["flag"].split(":")[0]), ("badly", "ended badly"))
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'usage.seen'")["n"], seen)
        self.assertIsNone(usage.state(self.store)["stopped"])

    def test_the_first_reading_after_the_reset_ends_the_trial_even_when_it_says_the_same_as_the_last(self):
        """spec: runner 9.6"""
        then = time.time() - 7200; far = int(time.time()) + 3 * 86400
        usage.record(self.store, usage.reading({"status": "allowed", "rateLimitType": "five_hour", "utilization": 0.99, "resetsAt": int(then + 3600)}, at=then - 60))
        week = {"status": "allowed", "unifiedWindows": {"seven_day": {"utilization": 0.5, "resetsAt": far}}}
        usage.record(self.store, usage.reading(week, at=then))                  # the stream names only the week
        self.assertTrue(usage.state(self.store)["trial"])
        usage.record(self.store, usage.reading(week))                           # the trial session's reading: the week as it was
        s = usage.state(self.store); self.assertEqual((s["stopped"], s["trial"]), (None, False))

    def test_a_start_told_of_the_stop_before_claude_starts_keeps_its_earlier_place_in_the_queue(self):
        """spec: runner 9.4"""
        from unittest import mock
        t = self.task(); tasks.enqueue(self.store, t)
        with self.store.change("test.place", t) as (cur, _): cur.execute("UPDATE tasks SET queued_at = queued_at - INTERVAL 5 HOUR WHERE id = %s", (t,))
        place = self.row(t)["queued_at"]
        real = runner.open_run
        def claimed(*a, **kw):
            run = real(*a, **kw); usage.record(self.store, usage.reading(info(0.995))); return run
        self.steps([{"sh": DONE}])
        with mock.patch.object(runner, "open_run", claimed): out = runner.start(self.store, t, queued=str(place))
        self.assertEqual(out["ended"], "usage"); self.assertEqual(self.row(t)["queued_at"], place)

    def test_a_store_out_of_reach_when_a_refused_session_ends_still_pauses_it_for_usage(self):
        """spec: runner 9.4"""
        from unittest import mock
        t = self.task()
        with mock.patch.object(usage, "record", side_effect=RuntimeError("the store is restarting")):
            out = self.run_task(t, [{"context": 1000}, {"refused": info(1.0, status="rejected")}, {"exit": 1}])
        self.assertEqual((out["ended"], self.row(t)["flag"]), ("usage", None))

    def test_after_the_reset_start_here_waits_for_the_session_that_goes_first(self):
        """spec: runner 9.6"""
        then = time.time() - 7200
        usage.record(self.store, usage.reading(info(0.99, int(then + 3600)), at=then))
        a, b = self.task("First"), self.task("Second")
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "4")
        self.background(a)
        code, _, err = self.run_("start", b, "--here")
        self.assertEqual(code, 1); self.assertIn("one session goes first: %s's, which runs now" % a, err)

    def test_after_the_reset_the_queue_and_board_start_say_the_rest_wait_for_the_session_that_goes_first(self):
        """spec: runner 9.6"""
        then = time.time() - 7200
        usage.record(self.store, usage.reading(info(0.99, int(then + 3600)), at=then))
        a, b = self.task("First"), self.task("Second")
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "4")
        self.background(a)
        code, out, err = self.run_("start", b)
        said = "one session goes first: %s's, which runs now" % a
        self.assertIn(said, out + err)
        self.assertIn(said, [q for q in runner.queue_view(self.store) if q["task"] == b][0]["held"])

    def test_a_session_the_stop_ends_keeps_what_it_cost_and_its_resumed_run_adds_only_its_own(self):
        """spec: runner 9.4, 9.5"""
        t = self.task(); out = self.run_task(t, [{"context": 1000}, {"cost": 0.25}, {"rate": info(0.99)}, {"sleep": 30}])
        self.assertEqual(out["ended"], "usage"); self.assertEqual(float(self.run_row(out)["cost_usd"]), 0.25)
        self.under()
        again = self.run_task(t, [{"sh": DONE}, {"cost": 0.10}])          # the interrupted run's 0.25 was not carried: Claude Code says 0.10
        self.assertEqual((again["ended"], float(self.run_row(again)["cost_usd"])), ("done", 0.10))

    def test_a_window_over_the_stop_naming_no_reset_holds_an_hour(self):
        """spec: runner 9.2"""
        usage.record(self.store, usage.reading({"status": "allowed", "unifiedWindows": {"seven_day": {"utilization": 1.0}}}))
        s = usage.state(self.store)
        self.assertIn("the seven_day window is at 100%", s["stopped"]); self.assertGreater(s["until"], time.time() + 3000)
