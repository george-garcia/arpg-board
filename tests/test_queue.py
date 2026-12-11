"""The queue: seats, the work-in-progress limit, and the one pass that starts tasks from the queue.
Spec: docs/reference/specs/runner.md, section 8. Each start goes to a stand-in background runner that holds its
task's lock and a seat until the test lets it go, as a real one holds them until its session ends."""
import contextlib, io, os, shutil, signal, sys, threading, time
from unittest import mock

from board import cli, locks, questions, records, runner, tasks
from board.store import Refused, Store
from tests.support import RunnerCase
from tests.test_questions import GOOD, TITLE


class QueueCase(RunnerCase):
    def setUp(self):
        super().setUp()
        os.environ.pop("BOARD_STARTS", None)       # as George and the timer run it: each start goes to the background
        self.launched, self.held = [], {}
        def launch(tid, by, queued=None, orders=False):
            seats = int(records.setting(self.store, "seats"))
            self.launched.append(tid); self.held[tid] = [locks.take(locks.task(tid), task=tid), locks.take_seat(seats, task=tid)]
            self.preparing(tid)                    # while its workspace is made
            with self.store.change("test.claim", tid) as (cur, _):       # what the runner's claim does: only while it holds its place
                cur.execute("UPDATE tasks SET status = 'running', started_by = %s "          # George's mark stays on it
                            "WHERE id = %s AND status = 'open' AND (%s IS NULL OR queued_at = %s)", (by, tid, queued, queued))
                claimed = cur.rowcount == 1
                if claimed: tasks.claimed(cur, tid)
                if claimed: cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES (%s, %s, 'work', 'qa', %s, NOW())",
                                        ("run-%s-%d" % (tid, len(self.launched)), tid, by))
            if not claimed:
                for l in self.held.pop(tid): l.release()
                return ["making the workspace", "refused: %s was taken out of the queue while its workspace was made: it does not start" % tid], None
            return ["making the workspace", "started %s" % tid], None
        self.preparing = lambda tid: None
        real = runner.launch; runner.launch = launch; self.addCleanup(setattr, runner, "launch", real)
        self.addCleanup(lambda: [l.release() for ls in self.held.values() for l in ls if l])

    def ends(self, tid, status="review", ended=None):
        """Its runner ends: the seat is free, its run is over (ended as ended), and the task is where its session left
        it (status None: where it is already)."""
        for l in self.held.pop(tid): l.release()
        with self.store.change("test.end", tid) as (cur, _):
            cur.execute("UPDATE runs SET ended_at = NOW(), ended_as = %s WHERE task_id = %s AND ended_at IS NULL", (ended, tid))
            if status is not None: cur.execute("UPDATE tasks SET status = %s, outcome = 'Done.', closed_at = IF(%s = 'closed', NOW(), NULL) WHERE id = %s", (status, status, tid))

    def run_(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def queue(self): return tasks.Board(self.store).queue()

    def fix_of(self, tid, fid="t-fixx"):
        with self.store.change("test.fix", None) as (cur, _):
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) "
                        "VALUES (%s, %s, 'review', 'Fix review round 1', 'Body.', 'qa', 'test', NOW())", (fid, tid))
            tasks.inherit_mark(cur, fid, tid)     # as a review files it
        return fid


class TheQueue(QueueCase):
    def test_five_tasks_started_with_two_seats_run_two_and_queue_three_in_order(self):
        """spec: runner 8.3, 1.2"""
        records.set_setting(self.store, "seats", "2")
        five = [self.task("Task %d" % n) for n in range(1, 6)]
        said = [self.run_("start", t) for t in five]
        self.assertEqual([c for c, _, _ in said], [0] * 5)
        self.assertEqual(self.launched, five[:2])
        self.assertIn("started %s" % five[0], said[0][1]); self.assertIn("started %s" % five[1], said[1][1])
        for n, t in enumerate(five[2:], 1):
            self.assertIn("%s is queued, %d of %d: no seat is free: all 2 are taken" % (t, n, n), said[n + 1][1])
        self.assertEqual(self.queue(), five[2:])
        self.ends(five[0], "closed")               # its runner ends with nothing to merge: a seat and a place in flight are free
        self.assertEqual(self.run_("autopilot")[1].splitlines()[-1], "%s started from the queue: Task 3" % five[2])   # autopilot off: George's go on
        self.assertEqual(self.queue(), five[3:]); self.assertEqual(tasks.get(self.store, five[2])["started_by"], "george")

    def test_a_fix_of_a_task_in_flight_starts_before_any_queued_new_task(self):
        """spec: runner 8.2; spec: reviews 2.10"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        first = self.task("Reviewed"); new = self.task("New work"); tasks.set_priority(self.store, new, 0)
        self.run_("start", first); self.assertEqual(self.run_("start", new)[0], 0)        # the one seat is taken: it queues
        self.assertEqual(self.queue(), [new])
        self.ends(first)                           # in review, and the review sends it back
        fix = self.fix_of(first)
        self.assertEqual(self.queue(), [fix, new])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        self.assertEqual(self.launched, [first, fix]); self.assertEqual(self.queue(), [new])

    def test_with_the_work_in_progress_limit_reached_nothing_new_starts_though_a_seat_is_free(self):
        """spec: runner 8.1"""
        records.set_setting(self.store, "wip_limit", "1"); self.assertEqual(runner.wip_limit(self.store), 1)
        first = self.task("In flight"); later = self.task("Later")
        self.run_("start", first); self.ends(first)                                 # in review: no seat, but in flight
        code, out, _ = self.run_("start", later)
        self.assertEqual(code, 0); self.assertIn("%s is queued, 1 of 1: the work-in-progress limit is reached: 1 of 1 tasks are in flight" % later, out)
        self.assertEqual(runner.dispatch(self.store), []); self.assertEqual(self.launched, [first])
        fix = self.fix_of(first)                                                     # a fix is part of its task's flight
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        self.assertEqual(self.queue(), [later])
        self.ends(fix, "closed")                                                     # the fix is done, and its task's pull request lands
        with self.store.change("test.merged", first) as (cur, _): cur.execute("UPDATE tasks SET status = 'closed', closed_at = NOW() WHERE id = %s", (first,))
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Later" % later])
        records.set_setting(self.store, "seats", "2")
        self.assertEqual(runner.wip_limit(self.store), 1); records.set_setting(self.store, "wip_limit", "seats")
        self.assertEqual(runner.wip_limit(self.store), 2)                            # by default, as many as there are seats

    def test_a_board_start_that_waits_loses_its_mark_when_a_later_pass_starts_it_and_board_queue_meanwhile_keeps_it(self):
        """spec: runner 8.3"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else")
        a = self.task("Started by hand"); b = self.task("Then queued")
        self.run_("start", a); self.run_("start", b)                               # no seat: both wait, marked
        self.assertIsNotNone(tasks.get(self.store, a)["queued_at"])
        self.assertEqual(self.run_("queue", b)[1].splitlines(), ["%s  queued, 2 of 2" % b])   # George queues it while it waits: his now
        seat.release()
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Started by hand" % a])
        self.assertIsNone(tasks.get(self.store, a)["queued_at"])                  # its claim took the start's mark off
        self.ends(a, "closed")
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Then queued" % b])
        self.assertIsNotNone(tasks.get(self.store, b)["queued_at"])               # his pick: the mark stays

    def test_board_start_as_autopilot_is_refused_outside_the_runner(self):
        """spec: runner 8.3"""
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "run"); records.set_setting(self.store, "seats", "1")
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release); t = self.task(page=page)
        code, _, err = self.run_("start", t, "--by", "autopilot")
        self.assertEqual(code, 1); self.assertIn("only a pass of the queue starts a task as autopilot", err)
        self.assertIsNone(tasks.get(self.store, t)["queued_at"])

    def test_a_p0_starts_over_the_work_in_progress_limit_with_a_seat_free_and_a_second_p0_does_not(self):
        """spec: runner 8.1"""
        records.set_setting(self.store, "seats", "3"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("In review"); self.run_("start", first); self.ends(first)              # 1 of 1 in flight
        plain = self.task("Plain"); self.assertIn("%s is queued, 1 of 1: the work-in-progress limit is reached" % plain, self.run_("start", plain)[1])
        urgent = self.task("Urgent"); tasks.set_priority(self.store, urgent, 0)
        with mock.patch.dict(os.environ, {"BOARD_STARTS": "off"}):               # held by something else: not said to wait on the limit
            self.assertIn("%s is queued, 1 of 2: starts are off here (BOARD_STARTS=off)" % urgent, self.run_("start", urgent)[1])
        self.assertIn("started %s" % urgent, self.run_("start", urgent)[1])                       # expedite: over the limit, a seat free
        second = self.task("Second P0"); tasks.set_priority(self.store, second, 0)
        self.assertIn("%s is queued, 1 of 2: the work-in-progress limit is reached: 2 of 1 tasks are in flight" % second, self.run_("start", second)[1])
        code, _, err = self.run_("start", second, "--here")
        self.assertEqual(code, 1); self.assertIn("the work-in-progress limit is reached: 2 of 1 tasks are in flight", err)
        self.assertEqual(runner.dispatch(self.store), []); self.assertEqual(self.launched, [first, urgent])
        self.ends(urgent, "closed")                # the P0 over the limit is done: the next may go over it
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Second P0" % second])
        self.assertEqual(self.queue(), [plain])

    def test_a_p0_does_not_go_over_a_limit_already_passed_when_it_was_lowered(self):
        """spec: runner 8.1"""
        records.set_setting(self.store, "seats", "5"); records.set_setting(self.store, "wip_limit", "3")
        flying = [self.task("Work %d" % n) for n in range(3)]
        for t in flying: self.run_("start", t)
        records.set_setting(self.store, "wip_limit", "2")                          # 3 in flight, one over already
        urgent = self.task("Urgent"); tasks.set_priority(self.store, urgent, 0)
        self.assertIn("%s is queued, 1 of 1: the work-in-progress limit is reached: 3 of 2 tasks are in flight" % urgent, self.run_("start", urgent)[1])
        self.ends(flying[0], "closed")             # 2 of 2: nothing is over it now, so the P0 may go over by one
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Urgent" % urgent])

    def test_a_queued_task_whose_lock_is_busy_is_passed_over_and_the_next_one_starts(self):
        """spec: runner 8.2, 8.7"""
        editor = locks.take(locks.EDITOR, task="t-else"); self.addCleanup(editor.release)
        lit = self.task("Light the culverts", needs=["editor"]); tasks.set_priority(self.store, lit, 0)
        plain = self.task("Needs nothing"); tasks.set_priority(self.store, plain, 2)
        busy = locks.take_seat(3, task="t-else"); busy2 = locks.take_seat(3, task="t-else"); busy3 = locks.take_seat(3, task="t-else")
        for t in (lit, plain): self.run_("start", t)                                 # every seat taken: both queue
        self.assertEqual(self.queue(), [lit, plain])
        for l in (busy, busy2, busy3): l.release()
        status = self.run_("status")[1]
        self.assertIn("Queue: 2, in the order they start", status)
        self.assertIn("  1  %s  Light the culverts  (P0; queued by george)  passed over: the Unity Editor is held by t-else" % lit, status)
        self.assertIn("  2  %s  Needs nothing  (P2; queued by george)\n" % plain, status)
        from board import page
        shown = page.status(self.store)                                             # the page shows the same queue
        self.assertEqual([(q["task"], q["kind"], q["held"]) for q in shown["queue"]],
                         [(lit, "george", "the Unity Editor is held by t-else"), (plain, "george", None)])
        self.assertEqual((shown["in_flight"], shown["wip_limit"]), (0, 3))
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Needs nothing" % plain])
        self.assertEqual(self.queue(), [lit])
        editor.release()
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Light the culverts" % lit])

    def test_a_task_owned_by_george_is_never_queued(self):
        """spec: runner 8.4"""
        mine = self.task("George's own", owner="george")
        code, _, err = self.run_("queue", mine)
        self.assertEqual(code, 1); self.assertIn("%s is George's own to do: it is never queued" % mine, err)
        with self.assertRaises(Refused): tasks.enqueue(self.store, mine)
        self.assertEqual(self.queue(), [])


class QueueingAPage(QueueCase):
    def test_board_queue_marks_a_pages_open_tasks_ready_or_not_skipping_georges_and_unqueue_takes_the_marks_off(self):
        """spec: runner 8.4, 8.7"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        page = tasks.new_page(self.store, "Combat")
        low = self.task("P3", page=page); top = self.task("P0", page=page); none = self.task("No line", page=page)
        mine = self.task("George's", owner="george", page=page); flagged = self.task("Flagged", page=page)
        child = tasks.file(self.store, "Found under P0", "Body.", "qa", from_task=top)         # waits on its parent: not ready
        tasks.set_priority(self.store, low, 3); tasks.set_priority(self.store, top, 0); tasks.set_priority(self.store, mine, 0)
        tasks.flag(self.store, flagged, "old wording"); other = self.task("Off the page"); tasks.set_priority(self.store, child, 1); tasks.set_priority(self.store, flagged, 4)
        code, out, _ = self.run_("queue", page)
        self.assertEqual(code, 0)                  # ready or not: each waits in the queue until it can start
        self.assertEqual(out.splitlines(), ["%s  queued, %d of 5" % (t, n) for n, t in enumerate([top, child, low, flagged, none], 1)])
        self.assertEqual(self.queue(), [top, child, low, flagged, none])
        self.assertNotIn(mine, self.queue()); self.assertNotIn(other, self.queue())
        status = self.run_("status")[1]
        self.assertIn("  2  %s  Found under P0  (P1; queued by george)  passed over: it waits on %s" % (child, top), status)
        self.assertIn("  4  %s  Flagged  (P4; queued by george)  passed over: it is flagged: old wording" % flagged, status)
        self.assertIn("Nothing more to queue", self.run_("queue", page)[1])        # queued already: each keeps its place
        self.assertEqual(self.run_("unqueue", top)[1].splitlines(), ["%s  out of the queue" % top, "%s  out of the queue" % child])   # a task's tree
        self.assertEqual(self.queue(), [low, flagged, none])
        self.assertEqual(self.run_("queue", top)[1].splitlines(), ["%s  queued, 1 of 5" % top, "%s  queued, 2 of 5" % child])
        out = self.run_("unqueue", page)[1]
        self.assertEqual(sorted(l.split()[0] for l in out.splitlines()), sorted([top, child, low, none, flagged])); self.assertEqual(self.queue(), [])
        self.assertIn("Nothing of %s is queued" % page, self.run_("unqueue", page)[1])
        self.assertEqual(self.launched, [])

    def test_unqueue_names_what_standing_orders_still_start_and_says_a_running_task_lost_its_mark(self):
        """spec: runner 8.4; line: cli.py STILL"""
        records.set_setting(self.store, "seats", "2")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "run")
        running = self.task("Running", page=page); done = self.task("Done", page=page); ready = self.task("Ready", page=page)
        for n, t in enumerate((running, done, ready), 1): tasks.set_priority(self.store, t, n)
        tasks.queue(self.store, page); runner.dispatch(self.store)                 # autopilot off: George's picks start
        self.assertEqual(self.launched, [running, done]); self.ends(done, "closed")
        self.assertIn("queue: marked by George; if it asks, it goes back in once you answer", self.run_("show", running)[1])
        seat = locks.take_seat(2, task="t-else"); self.addCleanup(seat.release)
        self.assertEqual(self.run_("unqueue", page)[1].splitlines(), [
            "%s  mark taken off: Running now; after an answer it waits for you" % running,
            "%s  still in the queue: standing orders run let it start; board orders off, or board flag, holds it" % ready])
        self.assertEqual(self.queue(), [ready])                                   # its orders keep it in: it was never only George's pick
        self.assertIsNotNone(tasks.get(self.store, done)["queued_at"])            # a closed task's mark is left as it is, unnamed
        self.assertEqual(self.run_("unqueue", page)[1].strip(), "Nothing of %s is queued." % page)

    def test_a_task_george_started_and_stopped_that_its_orders_start_again_starts_as_his(self):
        """spec: runner 8.2"""
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); t = self.task("By hand", page=page)
        self.assertIn("started %s" % t, self.run_("start", t)[1])
        self.ends(t, "open", ended="stopped"); tasks.flag(self.store, t, "stopped")     # as board stop leaves it
        tasks.set_orders(self.store, page, "run"); tasks.flag(self.store, t, None)
        b = tasks.Board(self.store); self.assertEqual((b.queued_as(t), b.starts_as(t)), ("orders", "george"))   # never autopilot's to merge
        never = self.task("Never started", page=page); self.assertEqual(tasks.Board(self.store).starts_as(never), "autopilot")
        runner.dispatch(self.store)
        self.assertEqual(self.store.one("SELECT started_by FROM runs WHERE task_id = %s ORDER BY started_at DESC, id DESC LIMIT 1", t)["started_by"], "george")

    def test_a_queued_task_that_is_not_ready_starts_once_its_wait_clears(self):
        """spec: runner 8.4, 8.6"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "3")
        first = self.task("First"); later = tasks.file(self.store, "Found under it", "Body.", "qa", from_task=first)
        self.run_("start", first)
        self.assertEqual(self.run_("queue", later)[1].splitlines(), ["%s  queued, 1 of 1" % later])     # it waits on first
        self.assertEqual(runner.dispatch(self.store), []); self.assertEqual(self.launched, [first])
        self.ends(first, "closed")                 # its wait clears: nobody acts, and the next pass starts it
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Found under it" % later])
        self.assertEqual(tasks.get(self.store, later)["started_by"], "george"); self.assertEqual(self.launched, [first, later])

    def test_a_splits_rest_and_a_reviews_fix_carry_georges_mark_and_filed_work_does_not(self):
        """spec: runner 8.4"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        a = self.task("Queued"); b = self.task("Not queued"); c = self.task("Waited for its start"); tasks.enqueue(self.store, a)
        tasks.enqueue(self.store, c, once=True)    # as board start marks it while it waits
        with self.store.change("test.running", None) as (cur, _):
            cur.execute("UPDATE tasks SET status = 'running', started_by = 'george' WHERE id IN (%s, %s, %s)", (a, b, c))
        rest = tasks.split(self.store, "The rest", "Body.", "Too big.", "Read it.", from_task=a)
        found = tasks.file(self.store, "Found", "Body.", "qa", from_task=a)
        other = tasks.split(self.store, "Its rest", "Body.", "Too big.", "Read it.", from_task=b)
        self.assertIsNone(tasks.get(self.store, tasks.split(self.store, "Its own rest", "Body.", "Too big.", "Read it.", from_task=c))["queued_at"])
        mark = tasks.get(self.store, a)["queued_at"]
        self.assertEqual([tasks.get(self.store, t)["queued_at"] for t in (rest, found, other)], [mark, None, None])
        with self.store.change("test.review", a) as (cur, _): cur.execute("UPDATE tasks SET status = 'review' WHERE id = %s", (a,))
        self.assertEqual(tasks.get(self.store, self.fix_of(a))["queued_at"], mark)
    def test_a_task_that_becomes_ready_later_on_a_run_page_starts_with_nobody_acting(self):
        """spec: runner 1.6, 8.5, 8.6"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3"); records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Board engineering")
        first = self.task("First", page=page); later = tasks.file(self.store, "Found later", "Body.", "qa", from_task=first)
        mine = self.task("George's", owner="george", page=page)
        out = self.run_("orders", page, "run")[1]                                  # switched on: its pass starts what is ready
        self.assertIn("%s started by autopilot: First" % first, out)
        self.assertEqual(tasks.get(self.store, first)["started_by"], "autopilot"); self.assertEqual(self.queue(), [])
        self.ends(first, "closed")                 # its wait clears; nobody queues it
        self.assertEqual(self.queue(), [later]); self.assertIn("(none; standing orders run)", self.run_("status")[1])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started by autopilot: Found later" % later])   # the timer's pass
        self.assertIsNone(tasks.get(self.store, later)["queued_at"]); self.assertEqual(self.launched, [first, later])
        self.assertNotIn(mine, self.queue())

    def test_switching_orders_off_keeps_georges_picks_and_the_autopilot_setting_holds_only_what_orders_start(self):
        """spec: runner 1.7, 8.2, 8.5, 8.7; line: cli.py WHY_QUEUED"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else")
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat")
        b = self.task("Orders only", page=page); a = self.task("Queued by George", page=page)
        tasks.set_orders(self.store, page, "copy"); self.run_("queue", a)
        self.assertEqual(self.queue(), [a, b])     # within a line, George's picks before what orders start, though b is older
        records.set_setting(self.store, "autopilot", "off")
        status = self.run_("status")[1]
        self.assertIn("  1  %s  Queued by George  (none; queued by george)\n" % a, status)
        self.assertIn("  2  %s  Orders only  (none; standing orders copy)  passed over: autopilot is off in settings" % b, status)
        tasks.set_orders(self.store, page, "off")
        self.assertEqual(self.queue(), [a])        # his pick stays; what the orders let start leaves
        seat.release()
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Queued by George" % a])   # autopilot off: his go on
        self.assertEqual(tasks.get(self.store, a)["started_by"], "george")
        self.ends(a, "closed"); tasks.set_orders(self.store, page, "copy")
        self.assertEqual(runner.dispatch(self.store), [])                         # autopilot off: what orders start waits
        records.set_setting(self.store, "autopilot", "on")
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started by autopilot: Orders only" % b])

    def test_a_priority_change_reorders_the_queue_on_the_next_pass(self):
        """spec: runner 8.2"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3"); seat = locks.take_seat(1, task="t-else")
        page = tasks.new_page(self.store, "Combat")
        old = self.task("Older", page=page); new = self.task("Newer", page=page)
        tasks.enqueue(self.store, old); tasks.enqueue(self.store, new)          # marked in this order: made in the same second, they tie
        self.assertEqual(self.queue(), [old, new])
        tasks.set_priority(self.store, new, 1)     # nothing is stored for the queue: the next pass reads the new line
        self.assertEqual(self.queue(), [new, old])
        seat.release(); self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Newer" % new])
    def test_the_landing_pass_and_board_queue_start_from_the_queue_too(self):
        """spec: runner 8.6"""
        from board import landing
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else")
        a = self.task("First"); b = self.task("Second"); tasks.set_priority(self.store, b, 4)
        self.run_("start", a); self.assertEqual(self.queue(), [a]); seat.release()
        self.assertIn("%s started from the queue: First" % a, landing.land(self.store))        # a pass that frees a seat starts the next
        self.ends(a, "closed")
        out = self.run_("queue", b)[1]
        self.assertEqual(out.splitlines(), ["%s  queued, 1 of 1" % b, "%s started from the queue: Second" % b])
        self.assertEqual(self.launched, [a, b])


class WhatTheQueueHolds(QueueCase):
    def test_a_task_taken_out_of_the_queue_while_its_workspace_is_made_does_not_start(self):
        """spec: runner 8.3, 8.4"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else")
        t = self.task("Queued by George"); self.run_("start", t); self.assertEqual(self.queue(), [t]); seat.release()
        self.preparing = lambda tid: tasks.unqueue(self.store, tid)                # board unqueue, while the runner makes its workspace
        did = runner.dispatch(self.store)
        self.assertEqual(did, [{"task": t, "refused": "%s was taken out of the queue while its workspace was made: it does not start" % t}])
        self.assertEqual(tasks.get(self.store, t)["status"], "open")
        # the runner itself: it is told the task's place in the queue, and claims the task only while it holds it
        os.environ["BOARD_STARTS"] = "inline"; self.preparing = lambda tid: None
        from board import workspace
        real = workspace.prepare
        def prepare(store, board, task):
            out = real(store, board, task); tasks.unqueue(store, task["id"]); return out
        workspace.prepare = prepare; self.addCleanup(setattr, workspace, "prepare", real)
        tasks.enqueue(self.store, t)
        did = runner.dispatch(self.store)
        self.assertEqual(did, [{"task": t, "refused": "%s was taken out of the queue while its workspace was made: it does not start" % t}])
        self.assertEqual(tasks.get(self.store, t)["status"], "open"); self.assertFalse(locks.live(t))
        workspace.prepare = real
        code, _, err = self.run_("start", t, "--here", "--queued", "2026-01-01 00:00:00.000001")     # as the background runner is started
        self.assertEqual(code, 1); self.assertIn("was taken out of the queue while its workspace was made", err)
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM runs WHERE task_id = %s", t)["n"], 0)

    def test_the_work_in_progress_limit_holds_a_start_in_this_terminal_and_counts_a_task_waiting_for_its_push(self):
        """spec: runner 8.1"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("In review"); other = self.task("Other")
        self.run_("start", first); self.ends(first)
        code, _, err = self.run_("start", other, "--here")
        self.assertEqual(code, 1); self.assertIn("%s can't start: the work-in-progress limit is reached: 1 of 1 tasks are in flight" % other, err)
        with self.store.change("test.not_pushed", first) as (cur, _):              # its push failed: open, flagged, and still in flight
            cur.execute("UPDATE tasks SET status = 'open', flag = 'not pushed: the remote refused it' WHERE id = %s", (first,))
        self.assertEqual(tasks.Board(self.store).in_flight(), [first])
        code, out, _ = self.run_("start", other)
        self.assertIn("%s is queued, 1 of 1: the work-in-progress limit is reached: 1 of 1 tasks are in flight" % other, out)
        self.assertEqual(self.launched, [first])

    def test_a_task_whose_area_is_held_queues_and_starts_when_the_area_is_free(self):
        """spec: runner 8.2, 8.3"""
        records.set_setting(self.store, "wip_limit", "3")
        holder = self.task("Changes the catalog", needs=["catalog"]); self.run_("start", holder); self.ends(holder)
        other = self.task("Changes it too", needs=["catalog"])
        code, out, _ = self.run_("start", other)
        self.assertEqual(code, 0)
        self.assertIn("%s is queued, 1 of 1: it changes the content catalog, which %s holds until its pull request is merged" % (other, holder), out)
        with self.store.change("test.merged", holder) as (cur, _): cur.execute("UPDATE tasks SET status = 'closed', closed_at = NOW() WHERE id = %s", (holder,))
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Changes it too" % other])

    def test_a_review_fix_goes_on_with_its_loop_whatever_the_marks_and_a_flag_holds_it(self):
        """spec: runner 8.2, 8.4; spec: reviews 2.10; line: cli.py STILL"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        first = self.task("Reviewed"); self.run_("start", first); self.ends(first)
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        new = self.task("New work"); tasks.set_priority(self.store, new, 0); self.run_("start", new)
        fix = self.fix_of(first); self.assertEqual(self.queue(), [fix, new])
        out = self.run_("unqueue", fix)[1]         # no mark to take off: it is its task's review loop
        self.assertNotIn("Nothing of", out)        # it is still queued, and the command says so, and why
        self.assertIn("%s  still in the queue: a review's fix goes on with its task's review loop; board flag holds it" % fix, out)
        self.assertEqual(self.queue(), [fix, new])
        tasks.flag(self.store, fix, "not yet")     # a flag holds it
        seat.release()
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: New work" % new])
        self.assertEqual(tasks.get(self.store, fix)["status"], "open")
    def test_a_review_fix_given_to_george_leaves_the_queue(self):
        """spec: runner 8.4"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        first = self.task("Reviewed"); self.run_("start", first); self.ends(first)
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        fix = self.fix_of(first); self.assertEqual(self.queue(), [fix])
        tasks.set_owner(self.store, fix, "george")
        self.assertEqual(self.queue(), [])
        seat.release(); self.assertEqual(runner.dispatch(self.store), [])
        self.assertIsNone(tasks.get(self.store, fix)["queued_at"]); self.assertEqual(self.launched, [first])


class WhatTheQueueHoldsStill(QueueCase):
    def reviewed_for_george(self, tid, george=True, ci="green"):
        """Its review of commit c0ffee ended clean, and the landing pass saw its pull request open at that commit,
        changing a path only George merges (george)."""
        from board import landing
        with self.store.change("review.done", tid, commit="c0ffee") as (cur, _):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as) "
                        "VALUES (%s, %s, 'review', 'codex', 'george', NOW(), NOW(), 'done')", ("review-" + tid, tid))
        landing._note(tid, state="OPEN", ci=ci, george=george, head="c0ffee", clashes={})

    def test_a_task_that_asked_holds_no_place_once_its_session_exits(self):
        """spec: runner 8.1, 5.3"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        a = self.task("Asks"); b = self.task("Waits")
        self.run_("start", a); self.assertEqual(self.launched, [a])
        questions.ask(self.store, a, TITLE, GOOD)                                  # its session asks; its runner holds a seat still
        self.assertEqual(tasks.Board(self.store).in_flight(), [a])
        code, out, _ = self.run_("start", b)
        self.assertIn("%s is queued, 1 of 1: the work-in-progress limit is reached: 1 of 1 tasks are in flight" % b, out)
        self.ends(a, None, ended="asking")                                         # its session exits as having asked: its place is free
        self.assertEqual(tasks.Board(self.store).in_flight(), [])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Waits" % b])
        self.assertEqual(tasks.get(self.store, a)["status"], "asking"); self.assertEqual(self.queue(), [])

    def test_an_answered_task_george_queued_goes_back_to_the_queue_at_its_head_after_the_fixes(self):
        """spec: runner 8.2, 8.5"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        first = self.task("Reviewed"); self.run_("start", first); self.ends(first)
        a = self.task("Asks"); tasks.set_priority(self.store, a, 4)
        self.assertIn("%s started from the queue: Asks" % a, self.run_("queue", a)[1])     # his pick: the mark stays on it
        q = questions.ask(self.store, a, TITLE, GOOD); self.ends(a, None, ended="asking")
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        urgent = self.task("Urgent"); tasks.set_priority(self.store, urgent, 0); self.run_("start", urgent)
        fix = self.fix_of(first); self.assertEqual(self.queue(), [fix, urgent])
        code, out, _ = self.run_("answer", q, "--text", "Stop at the wall.")
        self.assertIn("Answered. %s is back in the queue, at its head after any review fixes: 2 of 3." % a, out)
        self.assertEqual(self.queue(), [fix, a, urgent])                           # ahead of a P0, though it is a P4
        self.assertEqual(tasks.Board(self.store).starts_as(a), "george")
        self.assertIn("answered; queued by george", self.run_("status")[1])
        seat.release()
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        self.ends(fix, "closed")
        with self.store.change("test.merged", first) as (cur, _): cur.execute("UPDATE tasks SET status = 'closed', closed_at = NOW() WHERE id = %s", (first,))
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Asks" % a])
        self.ends(a, "closed")                     # closed: its mark leads nowhere
        self.assertEqual(self.queue(), [urgent])

    def test_an_answered_task_george_started_by_hand_waits_for_him_and_one_under_orders_that_are_on_starts(self):
        """spec: runner 8.3, 8.5, 8.6; spec: questions 2.3"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "3"); records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "run")
        b = self.task("Under orders", page=page); runner.dispatch(self.store); self.assertEqual(self.launched, [b])
        a = self.task("By hand"); self.assertIn("started %s" % a, self.run_("start", a)[1])
        self.assertIsNone(tasks.get(self.store, a)["queued_at"])                  # started at once: not one of his picks
        qa = questions.ask(self.store, a, TITLE, GOOD); self.ends(a, None, ended="asking")
        qb = questions.ask(self.store, b, TITLE, GOOD); self.ends(b, None, ended="asking")
        out = self.run_("answer", qa, "--text", "Stop at the wall.")[1]
        self.assertIn("Answered. %s is now: Ready. It is not queued: start it, or queue it, when you want it to go on." % a, out)
        self.assertEqual((self.queue(), self.launched), ([], [b, a]))
        self.assertEqual(runner.dispatch(self.store), []); self.assertEqual(tasks.Board(self.store).stage_of(a), "Ready")
        out = self.run_("answer", qb, "--text", "Yes.")[1]                         # the orders are on: its answer's pass starts it
        self.assertIn("%s started by autopilot: Under orders" % b, out); self.assertEqual(self.launched, [b, a, b])
    def test_an_answered_task_george_started_under_orders_that_are_on_starts_again_as_his_while_autopilot_is_on(self):
        """spec: runner 8.2, 8.5"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "3")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "run")
        a = self.task("By hand", page=page); self.assertIn("started %s" % a, self.run_("start", a)[1])     # autopilot off: George starts it
        q = questions.ask(self.store, a, TITLE, GOOD); self.ends(a, None, ended="asking")
        out = self.run_("answer", q, "--text", "Stop at the wall.")[1]
        self.assertIn("back in the queue, at its head after any review fixes: 1 of 1. Passed over now: autopilot is off in settings.", out)
        self.assertEqual((self.queue(), self.launched), ([a], [a]))               # back through its orders, which wait for autopilot
        self.assertIn("passed over: autopilot is off in settings", self.run_("status")[1])
        records.set_setting(self.store, "autopilot", "on")
        self.assertEqual(tasks.Board(self.store).starts_as(a), "george")          # as he started it: never autopilot's to merge
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: By hand" % a])
        self.assertEqual(tasks.get(self.store, a)["started_by"], "george")

    def test_an_answer_that_comes_while_its_session_runs_queues_it_once_the_session_exits(self):
        """spec: runner 8.1, 8.5"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        a = self.task("Asks"); b = self.task("Waits")
        self.run_("queue", a); q = questions.ask(self.store, a, TITLE, GOOD)
        questions.answer(self.store, q, "Stop at the wall.")                       # answered before its session exits: open, still in flight
        self.assertEqual(self.queue(), [])
        self.assertEqual(tasks.Board(self.store).in_flight(), [a])
        self.run_("start", b); self.assertEqual(self.launched, [a])
        self.ends(a, None, ended="asking")
        self.assertEqual(tasks.Board(self.store).in_flight(), [])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Asks" % a])     # answered: ahead of B
        self.assertEqual(self.launched, [a, a]); self.assertEqual(self.queue(), [b])
    def test_board_answer_runs_a_pass_that_starts_the_answered_task_when_a_place_is_free(self):
        """spec: runner 8.6; spec: questions 2.3"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "1")
        a = self.task("Asks"); self.run_("queue", a); q = questions.ask(self.store, a, TITLE, GOOD); self.ends(a, None, ended="asking")
        out = self.run_("answer", q, "--text", "Stop at the wall.")[1]
        self.assertIn("Answered. %s is back in the queue, at its head after any review fixes: 1 of 1." % a, out)
        self.assertIn("%s started from the queue: Asks" % a, out); self.assertEqual(self.launched, [a, a])
    def test_an_answered_task_george_took_out_or_set_aside_waits_until_he_puts_it_back(self):
        """spec: runner 8.4, 8.5"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        a = self.task("Asks"); self.run_("queue", a); q = questions.ask(self.store, a, TITLE, GOOD); self.ends(a, None, ended="asking")
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        questions.answer(self.store, q, "Stop at the wall."); self.assertEqual(self.queue(), [a])
        tasks.defer(self.store, a)                 # set aside: it stays marked, and waits
        self.assertIn("%s  Asks  (none; answered; queued by george)  passed over: it is deferred" % a, self.run_("status")[1])
        tasks.undefer(self.store, a); self.assertEqual(self.queue(), [a])
        self.run_("unqueue", a); self.assertEqual(self.queue(), [])                # its mark taken off: it waits for him
        seat.release(); self.assertEqual(runner.dispatch(self.store), []); self.assertEqual(self.queue(), [])
        self.assertIn("%s started from the queue" % a, self.run_("queue", a)[1])  # board queue puts it back
    def test_an_answered_task_autopilot_started_goes_back_only_while_its_orders_are_on(self):
        """spec: runner 8.5"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        a = self.task("Asks", page=page); runner.dispatch(self.store); self.assertEqual(self.launched, [a])
        q = questions.ask(self.store, a, TITLE, GOOD); self.ends(a, None, ended="asking")
        tasks.set_orders(self.store, page, "off")
        questions.answer(self.store, q, "Stop at the wall.")
        self.assertEqual(self.queue(), [])                                         # no mark, its orders off: it waits for George
        tasks.set_orders(self.store, page, "copy"); self.assertEqual(self.queue(), [a])
        self.assertEqual(tasks.Board(self.store).starts_as(a), "autopilot")
        tasks.set_orders(self.store, page, "off"); self.assertEqual(self.queue(), [])
    def test_a_child_holding_the_part_that_waits_goes_to_the_queue_once_answered_only_through_orders_or_a_mark(self):
        """spec: runner 8.5"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "3")
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        parent = self.task("Does the rest", page=page); runner.dispatch(self.store); self.assertEqual(self.launched, [parent])
        tasks.set_orders(self.store, page, "off")
        child = tasks.new(self.store, "The part that waits", "Body.", "qa", parent=parent)
        with mock.patch.dict(os.environ, {"BOARD_RUN": "run-parent"}): q = questions.ask(self.store, child, TITLE, GOOD)   # its parent's session asks
        self.ends(parent, "closed")
        questions.answer(self.store, q, "Stop at the wall.")
        self.assertEqual(self.queue(), [])                                         # the orders are off and nobody marked it
        tasks.set_orders(self.store, page, "copy"); self.assertEqual(self.queue(), [child])
        self.assertEqual(tasks.Board(self.store).starts_as(child), "autopilot")
        root = self.task("Asks first"); child2 = tasks.new(self.store, "Waits on George", "Body.", "qa", parent=root)
        with mock.patch.dict(os.environ, {"BOARD_RUN": "run-other"}): q2 = questions.ask(self.store, child2, TITLE, GOOD)
        questions.answer(self.store, q2, "Yes."); self.assertNotIn(child2, self.queue())
        tasks.enqueue(self.store, child2); self.assertEqual(tasks.Board(self.store).starts_as(child2), "george")
    def test_a_pull_request_waiting_only_for_georges_merge_holds_no_place_until_it_is_sent_back(self):
        """spec: runner 8.1"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("Changes a hook"); other = self.task("Other"); later = self.task("Later")
        self.run_("start", first); self.ends(first)
        self.assertIn("%s is queued, 1 of 1" % other, self.run_("start", other)[1])    # in review, waiting for it: in flight
        self.reviewed_for_george(first)
        b = tasks.Board(self.store)
        self.assertEqual((b.stage_of(first), b.in_flight()), ("Waiting for your merge", []))
        self.assertIn("0 of 2 seats taken; 0 of 1 tasks in flight; 1 waits for your merge and holds no place.", self.run_("status")[1])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Other" % other])
        self.ends(other, "closed")
        fix = self.fix_of(first)                                                   # sent back: a conflict with main, say
        self.assertEqual(tasks.Board(self.store).in_flight(), [first])            # its fix makes it count again
        self.run_("start", later)
        self.assertEqual(runner.dispatch(self.store), [])                         # the fix is already running; Later waits for a place
        self.assertEqual(self.launched, [first, other, fix]); self.assertEqual(self.queue(), [later])
        self.ends(fix, "review")                                                  # the fix pushed; the landing pass has not seen it yet
        with self.store.change("run.end", fix, ended="done", commit="f1x") as _: pass
        self.assertEqual(tasks.Board(self.store).in_flight(), [first])            # until its round is reviewed, it keeps its place
        self.assertEqual(runner.dispatch(self.store), [])
        with self.store.change("review.done", first, commit="c0ffee") as _: pass  # reviewed again, at the commit the landing pass saw
        self.assertEqual(tasks.Board(self.store).in_flight(), [])

    def test_a_pull_request_for_george_whose_own_checks_fail_keeps_its_place(self):
        """spec: runner 8.1"""
        from board import landing
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("Changes a hook"); self.run_("start", first); self.ends(first)
        self.reviewed_for_george(first); self.assertEqual(tasks.Board(self.store).in_flight(), [])
        landing._note(first, state="OPEN", ci="failed", george=True, head="c0ffee", clashes={})   # sent back past ci_fixes: stuck, not only his merge
        self.assertEqual(tasks.Board(self.store).in_flight(), [first])

    def test_a_pull_request_holds_its_place_until_the_landing_pass_has_seen_it_wait_for_george_at_the_reviewed_commit(self):
        """spec: runner 8.1"""
        from board import batch, landing, workspace
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("Changes a hook"); self.run_("start", first); self.ends(first)
        self.reviewed_for_george(first)
        def flying(): return tasks.Board(self.store).in_flight()
        with mock.patch.object(workspace, "git", side_effect=AssertionError("git read")), mock.patch.object(batch, "_head", side_effect=AssertionError("git read")):
            self.assertEqual(flying(), [])                                        # what is in flight is counted without git
        os.remove(os.path.join(locks.state_dir("prs"), first + ".json"))
        self.assertEqual(flying(), [first])                                       # nothing seen of it on this machine
        landing._note(first, state="OPEN", ci="green", george=True, clashes={})
        self.assertEqual(flying(), [first])                                       # seen, but not at which commit
        landing._note(first, state="OPEN", ci="green", george=True, head="b0b", clashes={})
        self.assertEqual(flying(), [first])                                       # its branch moved since its review
        records.set_setting(self.store, "batch", "off")
        landing._note(first, state="OPEN", ci="pending", george=False, head="c0ffee", clashes={})
        self.assertEqual(flying(), [first])                                       # no path of his: its checks not passed yet
        landing._note(first, state="OPEN", ci="green", george=False, head="c0ffee", clashes={})
        self.assertEqual(flying(), [])                                            # passed, and no batch takes it
        records.set_setting(self.store, "batch", "on"); self.assertEqual(flying(), [first])    # a batch takes it: the board moves it

    def test_a_question_george_asks_about_a_task_never_started_does_not_queue_it_once_answered(self):
        """spec: runner 8.4; spec: questions 2.3"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        a = self.task("Not started"); q = questions.ask(self.store, a, TITLE, GOOD)     # George asks, at his terminal
        out = self.run_("answer", q, "--text", "Yes.")[1]
        self.assertIn("Answered. %s is now: Ready. It is not queued: start it, or queue it" % a, out)
        self.assertEqual(self.queue(), []); self.assertEqual(self.launched, [])

    def test_a_fix_filed_while_a_pass_makes_a_workspace_takes_the_next_seat(self):
        """spec: runner 8.2"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "3")
        first = self.task("Reviewed"); self.run_("start", first); self.ends(first)
        held = [locks.take_seat(2, task="t-else"), locks.take_seat(2, task="t-else2")]
        a = self.task("A"); b = self.task("B"); self.run_("start", a); self.run_("start", b)
        self.assertEqual(self.queue(), [a, b])
        for l in held: l.release()
        fix = []
        def preparing(tid):                        # the review files its fix now; its own pass finds this one running and does nothing
            if tid == a: fix.append(self.fix_of(first)); self.assertEqual(runner.dispatch(self.store), [])
        self.preparing = preparing
        did = runner.started(runner.dispatch(self.store))
        self.assertEqual(did, ["%s started from the queue: A" % a, "%s started on its own: it fixes what was sent back on %s" % (fix[0], first)])
        self.assertEqual(self.queue(), [b])

    def test_a_fix_that_asked_and_was_answered_joins_the_queue_again(self):
        """spec: runner 8.2; spec: reviews 2.10"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        first = self.task("Reviewed", page=page); runner.dispatch(self.store); self.assertEqual(self.launched, [first]); self.ends(first)
        fix = self.fix_of(first)
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        q = questions.ask(self.store, fix, TITLE, GOOD); self.ends(fix, None)     # its session asks and exits
        self.assertEqual(self.queue(), [])
        questions.answer(self.store, q, "Stop at the wall.")
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        self.assertEqual(self.launched, [first, fix, fix])
        q = questions.ask(self.store, fix, TITLE, GOOD); self.ends(fix, None)
        tasks.set_orders(self.store, page, "off"); records.set_setting(self.store, "autopilot", "off")
        questions.answer(self.store, q, "Cancel the pull."); self.assertEqual(self.queue(), [fix])      # its loop goes on whatever the orders
        self.assertIn("%s  still in the queue: a review's fix" % fix, self.run_("unqueue", fix)[1])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        self.assertEqual(self.launched, [first, fix, fix, fix])
class WhatTheQueueHoldsAfterARunnerDies(QueueCase):
    def test_a_runner_that_died_through_its_question_holds_no_place_in_flight(self):
        """spec: runner 8.1, 6.2"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        a = self.task("Asks"); b = self.task("Waits")
        self.run_("start", a); q = questions.ask(self.store, a, TITLE, GOOD)
        self.run_("start", b); self.assertEqual(self.queue(), [b])                # its live runner holds A in flight
        for l in self.held.pop(a): l.release()                                    # its runner is killed before it ends its run
        questions.answer(self.store, q, "Stop at the wall.")
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Waits" % b])   # the timer's pass ends the dead run first
        t = tasks.get(self.store, a)
        self.assertEqual((t["status"], t["flag"]), ("open", "crashed: its session ended with nothing left running it"))
        self.assertEqual(self.store.one("SELECT ended_as FROM runs WHERE task_id = %s", a)["ended_as"], "crashed")
        self.assertEqual(tasks.Board(self.store).in_flight(), [b])

    def test_a_run_its_runner_ends_while_a_pass_looks_at_it_is_left_as_its_runner_ended_it(self):
        """spec: runner 6.2"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        a = self.task("Asks"); self.run_("start", a); questions.ask(self.store, a, TITLE, GOOD)
        run = self.store.one("SELECT id FROM runs WHERE task_id = %s", a)["id"]
        with self.store.change("test.declare", a) as (cur, _): cur.execute("UPDATE runs SET declared = 'asking' WHERE id = %s", (run,))
        real = self.store.all
        def read(sql, *args):                      # the pass reads the unfinished run; its runner then ends it as having asked and frees its lock
            rows = real(sql, *args)
            if "ended_at IS NULL" in sql and a in self.held:
                runner._end(self.store, run, a, "asking", None, None, {})
                for l in self.held.pop(a): l.release()
            return rows
        self.store.all = read; self.addCleanup(setattr, self.store, "all", real)
        self.assertEqual(runner.watch(self.store), [])
        t = tasks.get(self.store, a); self.assertEqual((t["status"], t["flag"]), ("asking", None))
        self.assertEqual(self.store.one("SELECT ended_as FROM runs WHERE id = %s", run)["ended_as"], "asking")
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'run.end' AND task_id = %s", a)["n"], 1)
        self.assertEqual(tasks.Board(self.store).in_flight(), [])            # it waits for its answer, holding no place

    def test_a_review_fix_waiting_when_its_pages_orders_are_switched_off_still_starts(self):
        """spec: runner 1.6, 8.5"""
        records.set_setting(self.store, "seats", "1"); records.set_setting(self.store, "wip_limit", "3")
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        first = self.task("Reviewed", page=page); runner.dispatch(self.store); self.ends(first)
        seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        fix = self.fix_of(first); self.assertEqual(self.queue(), [fix])           # every seat is taken: it waits
        tasks.set_orders(self.store, page, "off"); self.assertEqual(self.queue(), [fix])
        seat.release()
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, first)])
        self.assertEqual(self.launched, [first, fix])
class TheLimitWhileATaskIsClaimed(QueueCase):
    def claim(self, tid):
        """What a runner does between a pass's read of the board and its read of the locks: it takes its task's lock
        and a seat, claims the task, and says it is running."""
        self.held[tid] = [locks.take(locks.task(tid), task=tid, what="starting"), locks.take_seat(2, task=tid)]
        with self.store.change("test.claim", tid) as (cur, _):
            cur.execute("UPDATE tasks SET status = 'running', started_by = 'george' WHERE id = %s", (tid,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES (%s, %s, 'work', 'qa', 'george', NOW())", ("run-" + tid, tid))
        return self.held[tid][0]

    def test_a_task_claimed_after_the_pass_read_the_board_still_counts_against_the_limit(self):
        """spec: runner 8.8"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("First"); later = self.task("Later"); tasks.queue(self.store, first); tasks.queue(self.store, later)
        board = tasks.Board(self.store)            # the pass reads the board: first is queued, not in flight
        self.claim(first).say(task=first, what="running")
        self.assertIsNone(runner._next(self.store, board, 1, set()))      # first is in flight: later waits
        self.assertIsNone(runner._next(self.store, tasks.Board(self.store), 1, set()))

    def test_a_lock_whose_note_is_being_rewritten_still_counts_against_the_limit(self):
        """spec: runner 8.8"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("First"); later = self.task("Later"); tasks.queue(self.store, first); tasks.queue(self.store, later)
        board = tasks.Board(self.store)
        os.ftruncate(self.claim(first).fd, 0)      # say() empties the note before it writes the new one
        self.assertEqual(locks.holder(locks.task(first)), {})
        self.assertIsNone(runner._next(self.store, board, 1, set()))


class StartsInTheBackground(RunnerCase):
    """Real runners in the background: systemd-run and systemctl are stand-ins (tests/fake_systemd.py) that run
    board start --here as a process of its own, and git is a wrapper that holds a workspace's worktree add while the
    test says, so a slow workspace is made as slowly as the test wants."""
    def setUp(self):
        super().setUp()
        os.environ.pop("BOARD_STARTS", None)
        bin_ = os.path.join(self.tmp, "bin"); os.makedirs(bin_); self.hold = os.path.join(self.tmp, "hold"); os.makedirs(self.hold)
        fake = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_systemd.py")
        for name in ("systemd-run", "systemctl"):
            with open(os.path.join(bin_, name), "w") as f: f.write("#!/bin/sh\nFAKE_SYSTEMD_AS=%s exec %s %s \"$@\"\n" % (name, sys.executable, fake))
        with open(os.path.join(bin_, "git"), "w") as f: f.write(
            "#!/bin/sh\nif [ \"$1\" = worktree ] && [ \"$2\" = add ]; then for a in \"$@\"; do "
            "while [ -e \"%s/$(basename -- \"$a\")\" ]; do sleep 0.1; done; done; fi\nexec %s \"$@\"\n" % (self.hold, shutil.which("git")))
        for name in os.listdir(bin_): os.chmod(os.path.join(bin_, name), 0o755)
        self.units = os.path.join(self.tmp, "units")
        os.environ.update(PATH=bin_ + os.pathsep + os.environ["PATH"], FAKE_SYSTEMD_DIR=self.units)
        self.steps([{"sleep": 30}])                # each session holds its seat while the test looks
        def kill():
            for n in os.listdir(self.units) if os.path.isdir(self.units) else ():
                if n.endswith(".log"): continue
                with open(os.path.join(self.units, n)) as f: pid = int(f.read())
                try: os.killpg(pid, signal.SIGKILL)
                except OSError: pass
            for _ in range(100):                   # until every runner is gone, before the store is dropped
                if not any(locks.live(t["id"]) for t in self.store.all("SELECT id FROM tasks")): break
                time.sleep(0.1)
        self.addCleanup(kill)

    def held(self, *tids):
        for t in tids: open(os.path.join(self.hold, t), "w").close()

    def let_go(self, tid): os.remove(os.path.join(self.hold, tid))

    def said(self, tid):
        """What the latest runner of tid has said in its note."""
        starts = locks.state_dir("starts"); mine = sorted(n for n in os.listdir(starts) if n.startswith("board-run-%s-" % tid))
        return runner._said(os.path.join(starts, mine[-1])) if mine else []

    def kill(self, unit):
        with open(os.path.join(self.units, unit)) as f: os.killpg(int(f.read()), signal.SIGKILL)
        while runner._active(unit): time.sleep(0.1)

    def test_a_slow_workspace_does_not_hold_up_the_next_seat_and_a_start_still_making_one_is_not_said_started(self):
        """spec: runner 8.8"""
        records.set_setting(self.store, "seats", "2"); page = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, page, "copy")
        first = self.task("P0 work", page=page); second = self.task("P1 work", page=page)
        tasks.set_priority(self.store, first, 0); tasks.set_priority(self.store, second, 1)
        records.set_setting(self.store, "autopilot", "on"); self.held(first, second)
        did = []; t0 = time.time()
        p = threading.Thread(target=lambda: did.extend(runner.dispatch(self.store)), daemon=True); p.start(); p.join(60)
        said = runner.started(did); tried = {d["task"]: d["attempt"] for d in did}
        self.assertFalse(p.is_alive(), "the pass waited while a workspace was made")
        self.assertLess(time.time() - t0, 60)
        self.assertEqual(said, ["%s is making its workspace for autopilot: P0 work. It has not started yet: board status shows when it does" % first,
                                "%s is making its workspace for autopilot: P1 work. It has not started yet: board status shows when it does" % second])
        self.assertTrue(locks.live(first) and locks.live(second))                    # each runner holds its task and a seat
        self.assertEqual(runner.dispatch(self.store), [])                            # both seats are taken: nothing more is tried
        self.let_go(first)
        self.assertTrue(runner.confirm(tried[first], wait=60)[-1].startswith("started %s as qa" % first))
        self.assertEqual(tasks.get(self.store, first)["status"], "running")
        tasks.set_orders(self.store, second, "off")                                  # switched off while its workspace is made
        self.let_go(second)
        with self.assertRaises(Refused) as e: runner.confirm(tried[second], wait=60)
        self.assertIn("its standing orders were switched off while its workspace was made", str(e.exception))
        self.assertEqual(tasks.get(self.store, second)["status"], "open")

    def test_a_task_still_making_its_workspace_counts_against_the_work_in_progress_limit(self):
        """spec: runner 8.8"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "1")
        first = self.task("First"); later = self.task("Later"); self.held(first)
        tasks.queue(self.store, first); tasks.queue(self.store, later)
        did = runner.dispatch(self.store)
        self.assertEqual([(d["task"], d.get("pending")) for d in did], [(first, True)])     # later waits: first is as good as in flight
        self.assertEqual(self.queue(), [first, later])
        self.let_go(first); self.assertTrue(runner.confirm(did[0]["attempt"], wait=60)[-1].startswith("started %s" % first))
        self.assertEqual(runner.dispatch(self.store), []); self.assertEqual(self.queue(), [later])

    def test_board_start_waits_for_its_own_start_to_be_confirmed(self):
        """spec: runner 8.3, 8.8"""
        t = self.task(); self.held(t); said = []
        p = threading.Thread(target=lambda: said.append(QueueCase.run_(self, "start", t)), daemon=True); p.start()
        for _ in range(300):                       # until its runner holds its seat and is making its workspace
            if (locks.holder(locks.seat(1)) or {}).get("task") == t and self.said(t) == ["making the workspace"]: break
            time.sleep(0.1)
        self.assertEqual(self.said(t), ["making the workspace"])
        time.sleep(1); self.assertTrue(p.is_alive(), "board start returned before its start was confirmed")
        self.let_go(t); p.join(60); self.assertFalse(p.is_alive())
        code, out, _ = said[0]
        self.assertEqual(code, 0); self.assertIn("started %s as qa in seat 1" % t, out)
        self.assertEqual(tasks.get(self.store, t)["status"], "running")

    def test_a_runner_that_has_not_said_it_holds_a_seat_by_the_deadline_is_not_said_to_be_making_its_workspace(self):
        """spec: runner 8.8; line: runner.py UNSEATED"""
        records.set_setting(self.store, "seats", "2")
        first = self.task("First"); later = self.task("Later"); tasks.queue(self.store, first); tasks.queue(self.store, later)
        code = locks.take(locks.CODE); self.addCleanup(code.release)      # the checkout moves: a runner waits before it takes a seat
        wait = runner.LAUNCH_WAIT; runner.LAUNCH_WAIT = 1; self.addCleanup(setattr, runner, "LAUNCH_WAIT", wait)
        did = runner.dispatch(self.store)
        self.assertEqual([d["task"] for d in did], [first])                   # which seats are free is not known: the pass ends
        self.assertEqual(did[0]["lines"], [runner.UNSEATED])
        self.assertEqual(runner.started(did), ["%s's runner has not said within 1 seconds that it holds a seat, so it is not known to be "
                                               "making its workspace: board status shows whether it starts" % first])
        self.assertNotIn("making its workspace for", did[0]["said"])
        code.release()
        self.assertTrue(runner.confirm(did[0]["attempt"], wait=60)[-1].startswith("started %s" % first))

    def test_a_runner_that_ends_before_it_says_anything_is_reported_at_once_not_after_the_confirmation_deadline(self):
        """spec: runner 8.8"""
        first = self.task("First"); tasks.queue(self.store, first)
        code = locks.take(locks.CODE); self.addCleanup(code.release)      # its runner waits before it takes a seat, and says nothing
        wait = runner.LAUNCH_WAIT; runner.LAUNCH_WAIT = 1; self.addCleanup(setattr, runner, "LAUNCH_WAIT", wait)
        did = runner.dispatch(self.store)
        self.assertEqual(did[0]["lines"], [runner.UNSEATED])
        for n in os.listdir(self.units):           # its unit dies, having written no note
            if not n.endswith(".log"):
                with open(os.path.join(self.units, n)) as f: os.killpg(int(f.read()), signal.SIGKILL)
        t0 = time.time()
        with self.assertRaises(Refused) as e: runner.confirm(did[0]["attempt"], wait=60)
        self.assertLess(time.time() - t0, 30)
        self.assertIn("the runner of %s ended before the session started" % first, str(e.exception))
        self.assertIn("journalctl --user -u board-run-%s-" % first, str(e.exception))

    def test_a_retry_started_while_an_attempt_is_confirmed_is_not_read_as_that_attempt(self):
        """spec: runner 8.8"""
        first = self.task("First"); tasks.queue(self.store, first)
        code = locks.take(locks.CODE)              # attempt A's runner waits before it takes a seat, and says nothing
        wait = runner.LAUNCH_WAIT; runner.LAUNCH_WAIT = 1; self.addCleanup(setattr, runner, "LAUNCH_WAIT", wait)
        a = runner.dispatch(self.store)[0]["attempt"]
        self.kill(a.unit)                          # A ends having written nothing; first is still queued
        code.release(); self.held(first)           # another pass starts attempt B, which makes its workspace
        did = runner.dispatch(self.store)
        self.assertEqual([(d["task"], d.get("pending")) for d in did], [(first, True)])
        b = did[0]["attempt"]
        self.assertNotEqual((a.unit, a.note), (b.unit, b.note))
        self.assertEqual(runner._said(b.note), ["making the workspace"])
        with self.assertRaises(Refused) as e: runner.confirm(a, wait=60)     # A is reported as A: ended, with its own unit
        self.assertIn("the runner of %s ended before the session started. journalctl --user -u %s shows why" % (first, a.unit), str(e.exception))
        self.let_go(first)
        self.assertTrue(runner.confirm(b, wait=60)[-1].startswith("started %s" % first))

    def test_a_retry_that_says_it_started_during_an_attempts_last_look_is_not_that_attempts_start(self):
        """spec: runner 8.8"""
        first = self.task("First"); tasks.queue(self.store, first)
        code = locks.take(locks.CODE)
        wait = runner.LAUNCH_WAIT; runner.LAUNCH_WAIT = 1; self.addCleanup(setattr, runner, "LAUNCH_WAIT", wait)
        a = runner.dispatch(self.store)[0]["attempt"]
        self.kill(a.unit); code.release(); self.held(first)
        b = runner.dispatch(self.store)[0]["attempt"]
        self.let_go(first)
        for _ in range(600):                       # B says it started
            if runner._final(runner._said(b.note)): break
            time.sleep(0.1)
        self.assertTrue(runner._said(b.note)[-1].startswith("started %s" % first))
        with self.assertRaises(Refused) as e: runner.confirm(a, wait=60)     # B's start is not A's
        self.assertIn("journalctl --user -u %s" % a.unit, str(e.exception))
        self.assertNotEqual(a.unit, b.unit)

    def test_a_fix_being_made_is_part_of_its_tasks_flight_and_takes_no_place_of_its_own(self):
        """spec: runner 8.1, 8.8"""
        records.set_setting(self.store, "seats", "2"); records.set_setting(self.store, "wip_limit", "2")
        parent = self.task("In review")
        with self.store.change("test.review", parent) as (cur, _):
            cur.execute("UPDATE tasks SET status = 'review', started_by = 'george' WHERE id = %s", (parent,))
        fix = QueueCase.fix_of(self, parent); other = self.task("Other"); tasks.queue(self.store, other)
        self.held(parent, other)                   # the fix works in its task's folder
        did = runner.dispatch(self.store)
        self.assertEqual([(d["task"], d.get("pending")) for d in did], [(fix, True), (other, True)])
        self.assertEqual(sorted((locks.holder(locks.seat(n)) or {}).get("task") for n in (1, 2)), sorted([fix, other]))

    def queue(self): return tasks.Board(self.store).queue()
