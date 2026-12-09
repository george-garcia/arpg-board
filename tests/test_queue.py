"""The queue: seats, the work-in-progress limit, and the one pass that starts tasks from the queue.
Spec: docs/reference/specs/runner.md, section 8. Each start goes to a stand-in background runner that holds its
task's lock and a seat until the test lets it go, as a real one holds them until its session ends."""
import contextlib, io, os

from board import cli, locks, records, runner, tasks
from board.store import Refused
from tests.support import RunnerCase


class QueueCase(RunnerCase):
    def setUp(self):
        super().setUp()
        os.environ.pop("BOARD_STARTS", None)       # as George and the timer run it: each start goes to the background
        self.launched, self.held = [], {}
        def launch(tid, by):
            seats = int(records.setting(self.store, "seats"))
            self.launched.append(tid); self.held[tid] = [locks.take(locks.task(tid), task=tid), locks.take_seat(seats, task=tid)]
            with self.store.change("test.claim", tid) as (cur, _):       # what the runner's claim does
                cur.execute("UPDATE tasks SET status = 'running', started_by = %s, queued_at = NULL, queued_by = NULL WHERE id = %s", (by, tid))
            return ["making the workspace", "started %s" % tid]
        real = runner.launch; runner.launch = launch; self.addCleanup(setattr, runner, "launch", real)
        self.addCleanup(lambda: [l.release() for ls in self.held.values() for l in ls if l])

    def ends(self, tid, status="review"):
        """Its runner ends: the seat is free, and the task is where its session left it."""
        for l in self.held.pop(tid): l.release()
        with self.store.change("test.end", tid) as (cur, _):
            cur.execute("UPDATE tasks SET status = %s, outcome = 'Done.', closed_at = IF(%s = 'closed', NOW(), NULL) WHERE id = %s", (status, status, tid))

    def run_(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def queue(self): return tasks.Board(self.store).queue()

    def fix_of(self, tid, fid="t-fixx"):
        with self.store.change("test.fix", None) as (cur, _):
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) "
                        "VALUES (%s, %s, 'review', 'Fix review round 1', 'Body.', 'qa', 'test', NOW())", (fid, tid))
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
    def test_board_queue_queues_a_pages_ready_tasks_by_priority_skipping_georges_and_unqueue_takes_them_out(self):
        """spec: runner 8.4"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        page = tasks.new_page(self.store, "Combat")
        low = self.task("P3", page=page); top = self.task("P0", page=page); none = self.task("No line", page=page)
        mine = self.task("George's", owner="george", page=page); flagged = self.task("Flagged", page=page)
        child = tasks.file(self.store, "Found under P0", "Body.", "qa", from_task=top)         # waits on its parent: not ready
        tasks.set_priority(self.store, low, 3); tasks.set_priority(self.store, top, 0); tasks.set_priority(self.store, mine, 0)
        tasks.flag(self.store, flagged, "old wording"); other = self.task("Off the page")
        code, out, _ = self.run_("queue", page)
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["%s  queued, 1 of 3" % top, "%s  queued, 2 of 3" % low, "%s  queued, 3 of 3" % none])
        self.assertEqual(self.queue(), [top, low, none])
        self.assertNotIn(mine, self.queue()); self.assertNotIn(child, self.queue()); self.assertNotIn(other, self.queue())
        self.assertIn("Nothing more to queue", self.run_("queue", page)[1])        # queued already: each keeps its place
        self.assertEqual(self.run_("unqueue", top)[1].strip(), "%s  out of the queue" % top)       # a task's tree
        self.assertEqual(self.queue(), [low, none])
        self.assertEqual(self.run_("queue", top)[1].strip(), "%s  queued, 1 of 3" % top)
        out = self.run_("unqueue", page)[1]
        self.assertEqual(sorted(l.split()[0] for l in out.splitlines()), sorted([top, low, none])); self.assertEqual(self.queue(), [])
        self.assertIn("Nothing of %s is queued" % page, self.run_("unqueue", page)[1])
        self.assertEqual(self.launched, [])

    def test_a_page_with_orders_on_keeps_its_ready_tasks_queued_and_switched_off_they_leave(self):
        """spec: runner 8.5, 8.6"""
        records.set_setting(self.store, "seats", "1"); seat = locks.take_seat(1, task="t-else"); self.addCleanup(seat.release)
        records.set_setting(self.store, "autopilot", "on")
        page = tasks.new_page(self.store, "Combat")
        a = self.task("First", page=page); b = self.task("Second", page=page); late = self.task("Flagged for now", page=page)
        tasks.set_priority(self.store, a, 1); tasks.set_priority(self.store, b, 2); tasks.set_priority(self.store, late, 3)
        tasks.flag(self.store, late, "old wording"); mine = self.task("George's", owner="george", page=page)
        tasks.set_orders(self.store, page, "copy")                                  # its ready tasks join at once
        self.assertEqual(self.queue(), [a, b])
        self.assertEqual(tasks.get(self.store, a)["queued_by"], "autopilot")
        tasks.flag(self.store, late, None)                                          # it becomes ready while the others still wait
        self.assertEqual(runner.dispatch(self.store), [])                           # no seat: nothing starts, but it joins on this pass
        self.assertEqual(self.queue(), [a, b, late]); self.assertNotIn(mine, self.queue())
        self.run_("start", b)                                                       # George's start of one keeps its place, as his
        self.assertEqual(tasks.get(self.store, b)["queued_by"], "george")
        records.set_setting(self.store, "autopilot", "off"); seat.release()
        self.assertIn("passed over: autopilot is off in settings", self.run_("status")[1])
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started from the queue: Second" % b])     # George's goes on
        records.set_setting(self.store, "autopilot", "on"); self.ends(b, "closed")
        self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started by autopilot: First" % a])
        self.assertEqual(self.queue(), [late])
        tasks.set_orders(self.store, page, "off")                                   # switched off: its tasks leave the queue
        self.assertEqual(self.queue(), []); self.assertEqual(tasks.get(self.store, a)["status"], "running")    # one running carries on
        self.ends(a, "closed"); self.assertEqual(runner.dispatch(self.store), [])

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
