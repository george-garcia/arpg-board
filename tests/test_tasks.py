"""Making, placing, readying and ending tasks. Spec: docs/reference/specs/store.md, sections 3 to 6."""
import os

from board import tasks
from board.store import Refused
from tests.support import StoreCase


class Tasks(StoreCase):
    def root(self, title="Monsters D3b", owner="gameplay-engineering", **kw):
        return tasks.new(self.store, title, "Do the thing.", owner, **kw)

    def refused(self, fn, *a, **kw):
        with self.assertRaises(Refused) as r: fn(self.store, *a, **kw)
        return str(r.exception)

    def events(self): return self.store.one("SELECT COUNT(*) AS n FROM events")["n"]

    def test_the_owner_must_be_on_the_roster(self):
        """spec: store 3.1"""
        self.assertIn("not a role on the roster", self.refused(tasks.new, "A task", "Body.", "wizard"))
        t = self.root()
        self.assertIn("not a role", self.refused(tasks.file, "Found", "Body.", "wizard", from_task=t))
        self.assertIn("not a role", self.refused(tasks.set_owner, t, "wizard"))
        m = tasks.new(self.store, "Paint the rock", "Body.", "material-art")      # the roster's material-art role owns tasks
        self.assertEqual(tasks.get(self.store, m)["owner"], "material-art")
        tasks.set_owner(self.store, t, "material-art"); self.assertEqual(tasks.get(self.store, t)["owner"], "material-art")

    def test_a_root_gets_its_own_page(self):
        """spec: store 3.2"""
        t = tasks.get(self.store, self.root())
        page = tasks.get_page(self.store, t["page_id"])
        self.assertEqual((t["origin"], t["parent_id"], page["title"]), ("root", None, "Monsters D3b"))
        other = tasks.get(self.store, self.root("Another", page=page["id"]))
        self.assertEqual(other["page_id"], page["id"])

    def test_found_work_is_a_child_that_waits(self):
        """spec: store 3.3"""
        t = self.root()
        self.assertIn("which task is this from", self.refused(tasks.file, "Found", "Body.", "qa"))
        os.environ["BOARD_TASK"] = t                                  # inside a session the task is known
        f = tasks.get(self.store, tasks.file(self.store, "Add the stun assertion", "Body.", "qa"))
        self.assertEqual((f["parent_id"], f["origin"], f["owner"], f["page_id"]), (t, "found", "qa", None))
        self.assertEqual(self.store.all("SELECT waits_on FROM waits WHERE task_id = %s", f["id"]), [{"waits_on": t}])
        self.assertEqual(tasks.Board(self.store).not_ready(f["id"]), ["it waits on " + t])

    def test_a_split_keeps_the_owner_and_says_why(self):
        """spec: store 3.4"""
        t = self.root()
        self.assertIn("--why", self.refused(tasks.split, "The rest", "Body.", " ", "checked", from_task=t))
        self.assertIn("--checked", self.refused(tasks.split, "The rest", "Body.", "why", "", from_task=t))
        s = tasks.get(self.store, tasks.split(self.store, "The 22 mod rows", "Body.", "Context was filling.", "No sibling covers it.", from_task=t))
        self.assertEqual((s["origin"], s["owner"], s["parent_id"]), ("split", "gameplay-engineering", t))
        self.assertEqual(tasks.Board(self.store).not_ready(s["id"]), ["it waits on " + t])
        tasks.done(self.store, t, "Did the first half.")
        self.assertEqual(tasks.Board(self.store).not_ready(s["id"]), [])
        self.assertIn("is closed", self.refused(tasks.split, "More", "Body.", "why", "checked", from_task=t))

    def test_a_task_needs_a_title_and_a_body(self):
        """spec: store 3.5"""
        before = self.events()
        self.assertIn("title", self.refused(tasks.new, " ", "Body.", "qa"))
        self.assertIn("body", self.refused(tasks.new, "A title", None, "qa"))
        self.assertEqual(self.events(), before)

    def test_similar_open_tasks_are_shown(self):
        """spec: store 3.6"""
        a = self.root("Give hand-made areas a walk grid")
        self.root("Fix the freeze chance")
        like = tasks.similar(self.store, "Give the hand-made areas their walk grid")
        self.assertEqual([x["id"] for x in like], [a])
        tasks.done(self.store, a, "Done.")
        self.assertEqual(tasks.similar(self.store, "Give the hand-made areas their walk grid"), [])

    def test_moving_a_task_to_a_page_and_back(self):
        """spec: store 4.1"""
        t = self.root(); child = tasks.file(self.store, "Found", "Body.", "qa", from_task=t)
        grand = tasks.file(self.store, "Found under found", "Body.", "qa", from_task=child)
        home = tasks.get(self.store, t)["page_id"]; other = tasks.new_page(self.store, "Engine clean-up")
        b = tasks.Board(self.store)
        self.assertEqual((b.place_of(child), b.place_of(grand)), ((home, t), (home, child)))
        tasks.move(self.store, child, other)
        b = tasks.Board(self.store)
        self.assertEqual((b.place_of(child), b.place_of(grand)), ((other, None), (other, child)))
        self.assertEqual((b.roots(other), b.children.get(t)), ([child], None))
        self.assertEqual(tasks.get(self.store, child)["parent_id"], t)          # the link stays as history
        tasks.move(self.store, child, None)
        self.assertEqual(tasks.Board(self.store).place_of(child), (home, t))
        self.assertIn("root", self.refused(tasks.move, t, None))
        self.assertIn("was not moved", self.refused(tasks.move, child, None))
        self.assertIn("no page", self.refused(tasks.move, child, "p-zzzz"))

    def test_orders_and_priority_come_down_the_tree_then_the_page(self):
        """spec: store 4.2"""
        t = self.root(); child = tasks.file(self.store, "Found", "Body.", "qa", from_task=t)
        grand = tasks.file(self.store, "Deeper", "Body.", "qa", from_task=child)
        page = tasks.get(self.store, t)["page_id"]
        look = lambda x, f: tasks.Board(self.store).inherited(x, f)
        self.assertEqual((look(grand, "orders"), look(grand, "priority")), ("off", None))
        tasks.set_orders(self.store, page, "copy"); tasks.set_priority(self.store, page, 3)
        self.assertEqual((look(grand, "orders"), look(grand, "priority")), ("copy", 3))
        tasks.set_priority(self.store, child, 0); tasks.set_orders(self.store, t, "design")
        self.assertEqual((look(grand, "priority"), look(t, "priority"), look(grand, "orders")), (0, 3, "design"))
        tasks.set_priority(self.store, child, None)
        self.assertEqual(look(grand, "priority"), 3)
        other = tasks.new_page(self.store, "Another page")
        tasks.move(self.store, child, other)                                    # a moved task reads from its new page
        self.assertEqual((look(grand, "orders"), look(grand, "priority")), ("off", None))
        self.assertIn("0 (first) to 4", self.refused(tasks.set_priority, t, 5))
        self.assertIn("off, run, copy or design", self.refused(tasks.set_orders, t, "on"))

    def test_the_work_page(self):
        """spec: store 4.3"""
        t = self.root(); page = tasks.get(self.store, t)["page_id"]
        work = lambda: tasks.Board(self.store).work_page(t)
        self.assertIsNone(work())
        tasks.set_orders(self.store, page, "copy"); self.assertEqual(work(), "copy")
        tasks.set_work(self.store, t, "design"); self.assertEqual(work(), "design")
        tasks.set_orders(self.store, page, "off"); self.assertEqual(work(), "design")
        tasks.set_work(self.store, t, None); tasks.set_orders(self.store, page, "run"); self.assertIsNone(work())     # run names no kind of work

    def test_ready_only_when_nothing_holds_it(self):
        """spec: store 5.1"""
        t = self.root(); other = self.root("Other")
        ready = lambda: tasks.Board(self.store).not_ready(t)
        self.assertEqual(ready(), [])
        tasks.flag(self.store, t, "old wording"); self.assertEqual(ready(), ["it is flagged: old wording"])
        tasks.flag(self.store, t, None); tasks.add_wait(self.store, t, other); self.assertEqual(ready(), ["it waits on " + other])
        tasks.done(self.store, other, "Done."); self.assertEqual(ready(), [])
        tasks.defer(self.store, t); self.assertEqual(ready(), ["it is deferred"])
        tasks.undefer(self.store, t); self.assertEqual(ready(), [])
        tasks.done(self.store, t, "Done."); self.assertEqual(ready(), ["it is closed"])

    def test_priority_orders_the_ready_list_and_never_readies(self):
        """spec: store 5.2"""
        from board import cli
        import contextlib, io
        low = self.root("Low"); high = self.root("High"); held = self.root("Held"); blocker = self.root("Blocker")
        tasks.set_priority(self.store, low, 4); tasks.set_priority(self.store, high, 1); tasks.set_priority(self.store, held, 0)
        tasks.add_wait(self.store, held, blocker)
        out = io.StringIO()
        with contextlib.redirect_stdout(out): cli.c_ready(self.store, None)
        order = [l.split()[0] for l in out.getvalue().splitlines()]
        self.assertEqual(order, [high, low, blocker])                           # the P0 task waits, so it is not listed

    def test_a_stage_is_worked_out_never_stored(self):
        """spec: store 5.3"""
        cols = {c["Field"] for c in self.store.all("SHOW COLUMNS FROM tasks")}
        self.assertNotIn("stage", cols)
        t = self.root(); f = tasks.file(self.store, "Found", "Body.", "qa", from_task=t)
        stage = lambda x: tasks.Board(self.store).stage_of(x)
        self.assertEqual((stage(t), stage(f)), ("Ready", "Waiting: on " + t))
        tasks.defer(self.store, t); self.assertEqual(stage(t), "Waiting: deferred")
        tasks.undefer(self.store, t); tasks.done(self.store, t, "Done.")
        self.assertEqual((stage(t), stage(f)), ("Done", "Ready"))

    def test_done_needs_an_outcome_and_closes(self):
        """spec: store 6.1"""
        t = self.root()
        self.assertIn("outcome", self.refused(tasks.done, t, "  "))
        self.assertEqual(tasks.done(self.store, t, "Daemons are in."), "closed")
        row = tasks.get(self.store, t)
        self.assertEqual((row["status"], row["outcome"]), ("closed", "Daemons are in."))
        self.assertIsNotNone(row["closed_at"])
        self.assertIn("already closed", self.refused(tasks.done, t, "Again."))

    def test_inside_its_session_done_records_and_declares(self):
        """spec: store 6.3"""
        t = self.root()
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET status = 'running' WHERE id = %s", (t,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES ('run-1', %s, 'work', 'qa', 'george', NOW())", (t,))
        os.environ.update(BOARD_RUN="run-1", BOARD_TASK=t)
        self.assertEqual(tasks.done(self.store, None, "Daemons are in."), "recorded")
        row = tasks.get(self.store, t)
        self.assertEqual((row["status"], row["outcome"]), ("running", "Daemons are in."))
        self.assertEqual(self.store.one("SELECT declared FROM runs WHERE id = 'run-1'")["declared"], "done")
        self.assertEqual(self.store.one("SELECT actor FROM events ORDER BY id DESC LIMIT 1")["actor"], "run:run-1")
        tasks.split(self.store, "The rest", "Body.", "why", "checked")
        self.assertEqual(self.store.one("SELECT declared FROM runs WHERE id = 'run-1'")["declared"], "split")

    def test_waits_can_not_form_a_ring(self):
        """spec: store 6.4"""
        a = self.root("A"); b = self.root("B"); c = self.root("C")
        tasks.add_wait(self.store, a, b); tasks.add_wait(self.store, b, c)
        self.assertIn("ring", self.refused(tasks.add_wait, c, a))
        self.assertIn("itself", self.refused(tasks.add_wait, a, a))
        tasks.remove_wait(self.store, a, b); tasks.add_wait(self.store, c, a)

    def test_what_can_be_deferred_flagged_and_given_away(self):
        """spec: store 6.5"""
        t = self.root()
        tasks.set_owner(self.store, t, "qa"); self.assertEqual(tasks.get(self.store, t)["owner"], "qa")
        tasks.done(self.store, t, "Done.")
        self.assertIn("only an open task", self.refused(tasks.defer, t))
        self.assertIn("hasn't started", self.refused(tasks.flag, t, "why"))
        self.assertIn("can't change", self.refused(tasks.set_owner, t, "game-design"))
        self.assertIn("not deferred", self.refused(tasks.undefer, t))


class Areas(StoreCase):
    def test_a_part_only_one_task_may_change_is_held_from_start_until_merge(self):
        """spec: store 3.8; line: tasks.py AREAS"""
        a = tasks.new(self.store, "Add the charm slot to saves", "Body.", "qa", needs=["saves", "batch-unity"])
        b = tasks.new(self.store, "Save the stash tabs", "Body.", "qa", needs=["saves"])
        c = tasks.new(self.store, "Bump a package", "Body.", "qa", needs=["packages"])
        self.assertEqual((tasks.get(self.store, a)["areas"], tasks.needs_of(tasks.get(self.store, a))), ("saves", ["batch-unity", "saves"]))
        ready = lambda t: tasks.Board(self.store, live=lambda _: True).not_ready(t)
        self.assertEqual((ready(a), ready(b)), ([], []))                              # nobody has started: either may go first
        for status in ("running", "review"):
            with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = %s WHERE id = %s", (status, a))
            self.assertEqual(ready(b), ["it changes the save format, which %s holds until its pull request is merged" % a])
            self.assertEqual(ready(c), [])                                           # another part is free
        with self.store.change("test") as (cur, _):
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, areas, created_by, created_at) "
                        "VALUES ('t-fix1', %s, 'review', 'Fix review round 1', 'Findings.', 'qa', 'saves', 'test', NOW())", (a,))
        self.assertEqual(ready("t-fix1"), [])                                        # its own fix works on the same branch
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = 'closed', outcome = 'In.' WHERE id = %s", (a,))
        self.assertEqual(ready(b), [])
        with self.assertRaises(Refused): tasks.new(self.store, "A wish", "Body.", "qa", needs=["the moon"])


class ReposAndRewording(StoreCase):
    def test_a_task_works_in_the_games_repo_unless_it_names_the_boards(self):
        """spec: store 3.7"""
        g = tasks.new(self.store, "A game task", "Body.", "qa"); b = tasks.new(self.store, "Tidy the qa skill", "Body.", "qa", repo="board")
        found = tasks.file(self.store, "Found beside it", "Body.", "qa", from_task=b)
        elsewhere = tasks.file(self.store, "Found in the game", "Body.", "qa", from_task=b, repo="game")
        rest = tasks.split(self.store, "The rest", "Body.", "Size.", "The gate passes.", from_task=b)
        self.assertEqual([tasks.get(self.store, t)["repo"] for t in (g, b, found, elsewhere, rest)], ["game", "board", "board", "game", "board"])
        with self.assertRaises(Refused): tasks.new(self.store, "Light it", "Body.", "qa", repo="board", needs=["editor"])
        with self.assertRaises(Refused): tasks.new(self.store, "Somewhere else", "Body.", "qa", repo="cloud")
        tasks.set_repo(self.store, g, "board"); self.assertEqual(tasks.get(self.store, g)["repo"], "board")
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET branch = 'task/x' WHERE id = %s", (g,))
        with self.assertRaises(Refused) as r: tasks.set_repo(self.store, g, "game")
        self.assertIn("already has work on branch task/x", str(r.exception))

    def test_a_filed_tasks_needs_are_set_and_cleared_until_it_starts(self):
        """spec: store 6.7"""
        t = tasks.new(self.store, "Try the Editor", "Body.", "qa")
        tasks.set_needs(self.store, t, ["editor", "saves"]); self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), ["editor", "saves"])
        tasks.set_needs(self.store, t, ["batch-unity", "catalog", "packages"])
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), ["batch-unity", "catalog", "packages"])
        ev = self.store.one("SELECT details FROM events WHERE kind = 'task.needs' ORDER BY id DESC LIMIT 1")
        self.assertIn('"was": ["editor", "saves"]', ev["details"])
        tasks.set_needs(self.store, t, []); self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), [])
        with self.assertRaises(Refused): tasks.set_needs(self.store, t, ["the moon"])
        tasks.defer(self.store, t); tasks.set_needs(self.store, t, ["editor"]); tasks.undefer(self.store, t)
        for status in ("running", "review", "closed"):
            with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = %s, outcome = %s WHERE id = %s", (status, "In." if status == "closed" else None, t))
            with self.assertRaises(Refused) as r: tasks.set_needs(self.store, t, [])
            self.assertIn("only a task that has never started", str(r.exception))
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), ["editor"])
        b = tasks.new(self.store, "Tidy the qa skill", "Body.", "qa", repo="board")
        for unity in ("editor", "batch-unity"):
            with self.assertRaises(Refused) as r: tasks.set_needs(self.store, b, [unity])
            self.assertIn("board's repo", str(r.exception))
        self.assertEqual(tasks.needs_of(tasks.get(self.store, b)), [])

    def test_a_task_open_again_after_a_run_keeps_its_needs(self):
        """spec: store 6.7"""
        t = tasks.new(self.store, "Try the Editor", "Body.", "qa")
        with self.store.change("test") as (cur, _):            # as a stopped, crashed or usage-paused run leaves it
            cur.execute("UPDATE tasks SET started_by = 'george', branch = %s WHERE id = %s", ("task/" + t, t))
        with self.assertRaises(Refused) as r: tasks.set_needs(self.store, t, ["editor"])
        self.assertIn("never started", str(r.exception)); self.assertIn("open again after a run on branch task/" + t, str(r.exception))
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), [])
        self.assertTrue(tasks.ever_started(self.store, tasks.get(self.store, t)))

    def test_a_retired_id_sets_the_needs_of_the_task_it_became(self):
        """spec: store 6.7, 8.1"""
        t = tasks.new(self.store, "Try the Editor", "Body.", "qa")
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET source = 'kj2s' WHERE id = %s", (t,))
        tasks.set_needs(self.store, "kj2s", ["editor"])
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), ["editor"])
        self.assertEqual(self.store.one("SELECT task_id FROM events WHERE kind = 'task.needs'")["task_id"], t)

    def test_needs_set_while_a_start_claims_the_task_are_refused(self):
        """spec: store 6.7"""
        import threading
        from board import locks
        t = tasks.new(self.store, "Try the Editor", "Body.", "qa")
        admit = locks.take(locks.ADMIT, task=t, what="admitting"); said = []     # a start is claiming it
        def edit():
            try: tasks.set_needs(self.store.__class__(host=self.store.host, port=self.store.port, database=self.store.database), t, ["editor"])
            except Refused as e: said.append(str(e))
        th = threading.Thread(target=edit, daemon=True); th.start(); th.join(1)
        self.assertTrue(th.is_alive(), "the edit waits for the claim")
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = 'running', started_by = 'george', branch = 'task/x' WHERE id = %s", (t,))
        admit.release(); th.join(30)
        self.assertEqual(len(said), 1); self.assertIn("only a task that has never started", said[0])
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), [])

    def test_a_move_to_the_boards_repo_waits_for_a_needs_edit_and_sees_it(self):
        """spec: store 6.7"""
        import threading
        from board import locks
        t = tasks.new(self.store, "Try the Editor", "Body.", "qa")
        admit = locks.take(locks.ADMIT, task=t, what="setting needs"); said = []     # a needs edit is under way
        def move():
            try: tasks.set_repo(self.store.__class__(host=self.store.host, port=self.store.port, database=self.store.database), t, "board")
            except Refused as e: said.append(str(e))
        th = threading.Thread(target=move, daemon=True); th.start(); th.join(1)
        self.assertTrue(th.is_alive(), "the move waits for the needs edit")
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET needs_editor = TRUE WHERE id = %s", (t,))
        admit.release(); th.join(30)
        self.assertEqual(len(said), 1); self.assertIn("needs Unity", said[0])
        row = tasks.get(self.store, t); self.assertEqual((row["repo"], tasks.needs_of(row)), ("game", ["editor"]))

    def test_a_task_that_hasnt_started_can_be_reworded_and_what_it_said_is_kept(self):
        """spec: store 6.6"""
        t = tasks.new(self.store, "Say George's answers on kj2s (D-840)", "P5 and P6 move from Proposed to applied.", "qa")
        self.assertIsNone(tasks.before(self.store, t))
        tasks.flag(self.store, t, "old wording")
        tasks.rewrite(self.store, t, "Environment art's files state the two answers George gave on the floor's wet look.",
                      title="Record George's two answers in environment art's files")
        row = tasks.get(self.store, t)
        self.assertEqual((row["title"], row["flag"]), ("Record George's two answers in environment art's files", None))
        self.assertTrue(row["body"].startswith("Environment art's files state"))
        was = tasks.before(self.store, t)
        self.assertEqual((was["title"], was["body"], was["by"]), ("Say George's answers on kj2s (D-840)", "P5 and P6 move from Proposed to applied.", "george"))
        with self.assertRaises(Refused) as r: tasks.rewrite(self.store, t, row["body"])
        self.assertIn("already says", str(r.exception))
        tasks.flag(self.store, t, "check the done-when with George")              # any other flag stays
        tasks.rewrite(self.store, t, "A clearer body."); self.assertEqual(tasks.get(self.store, t)["flag"], "check the done-when with George")
        tasks.flag(self.store, t, None)
        for status in ("running", "review", "closed"):
            with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = %s, outcome = 'x' WHERE id = %s", (status, t))
            with self.assertRaises(Refused): tasks.rewrite(self.store, t, "Too late.")
            with self.assertRaises(Refused): tasks.set_owner(self.store, t, "game-design")

