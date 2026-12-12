"""The commands as George types them: what they print, and that a refusal exits 1 and writes nothing."""
import contextlib, io, os, re, tempfile, unittest

from board import cli, messages, tasks
from tests.support import StoreCase

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Commands(StoreCase):
    def run_(self, *argv, stdin=None):
        os.environ.update(BOARD_HOST=self.store.host, BOARD_PORT=str(self.store.port), BOARD_DB=self.store.database)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_a_task_from_making_to_done(self):
        """spec: store 6.1"""
        code, out, _ = self.run_("new", "--title", "Monsters D3b", "--owner", "gameplay-engineering", "--body", "Daemons and the 22 rows.")
        t = out.split()[0]; self.assertEqual(code, 0)
        code, out, _ = self.run_("file", "--from", t, "--owner", "qa", "--title", "Add the stun assertion", "--body", "In the combo test.")
        f = out.split()[0]; self.assertIn("filed under " + t, out)
        code, out, _ = self.run_("tree")
        self.assertIn("Monsters D3b  [Ready; gameplay-engineering]", out); self.assertIn("[Waiting: on %s; qa]" % t, out)
        code, out, _ = self.run_("show", f)
        self.assertIn("can't start: it waits on " + t, out); self.assertIn("under: " + t, out)
        code, out, _ = self.run_("done", t, "--outcome", "Daemons are in.")
        self.assertEqual((code, out.strip()), (0, "Closed."))
        code, out, _ = self.run_("ready")
        self.assertEqual(out.split()[0], f)
        code, out, _ = self.run_("tree")
        self.assertIn("[Done]", out)

    def test_an_old_id_works_wherever_a_task_is_named(self):
        """spec: store 8.1"""
        _, out, _ = self.run_("new", "--title", "Monsters D3b", "--owner", "qa", "--body", "Body."); t = out.split()[0]
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET source = 'rpg-59r, rpg-bka' WHERE id = %s", (t,))
        code, out, _ = self.run_("show", "rpg-59r"); self.assertEqual(code, 0); self.assertTrue(out.startswith(t))
        self.assertEqual(self.run_("flag", "rpg-bka", "check", "this")[0], 0)
        self.assertEqual(tasks.get(self.store, t)["flag"], "check this")
        self.assertEqual(self.run_("tree", "rpg-59r")[0], 0)
        self.assertEqual(self.run_("show", "rpg-nope")[0], 1)

    def test_a_refusal_exits_1_and_says_why(self):
        """spec: store 1.3"""
        code, out, err = self.run_("new", "--title", "A task", "--owner", "wizard", "--body", "Body.")
        self.assertEqual((code, out), (1, "")); self.assertIn("refused: 'wizard' is not a role on the roster", err)
        code, _, err = self.run_("done", "t-zzzz", "--outcome", "x")
        self.assertEqual(code, 1); self.assertIn("there is no task t-zzzz", err)

    def test_asking_and_answering(self):
        """spec: questions 2.3"""
        from unittest import mock
        from tests.test_questions import GOOD, TITLE
        _, out, _ = self.run_("new", "--title", "The hook", "--owner", "gameplay-engineering", "--body", "Body.")
        t = out.split()[0]
        code, _, err = self.run_("ask", t, "--title", "Walls", "--body", "Short.")
        self.assertEqual(code, 1); self.assertIn("breaks George's question rules", err)
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f: f.write(GOOD)
        self.addCleanup(os.unlink, f.name)
        with mock.patch.dict(os.environ, BOARD_ACTOR="run:run-1"): code, out, _ = self.run_("ask", t, "--title", TITLE, "--body-file", f.name)   # a session asks
        q = out.split()[0]; self.assertEqual(code, 0)
        _, out, _ = self.run_("questions"); self.assertIn(TITLE, out)
        with mock.patch.dict(os.environ, BOARD_STARTS="off"): code, out, _ = self.run_("answer", q, "--text", "Stop at the wall.")
        self.assertIn("Answered. %s is now: Ready. It is not queued: start it, or queue it, when you want it to go on." % t, out)   # no mark, orders off
        _, out, _ = self.run_("show", t); self.assertIn("George's answer: Stop at the wall.", out)
        _, out, _ = self.run_("ask", "--rules"); self.assertIn("The problem.", out)

    def test_needs_sets_a_filed_tasks_needs_and_none_clears_them(self):
        """spec: store 6.7"""
        _, out, _ = self.run_("new", "--title", "Editor trial", "--owner", "qa", "--body", "Body."); t = out.split()[0]
        code, out, _ = self.run_("needs", t, "editor", "saves"); self.assertEqual((code, out.strip()), (0, "%s now needs editor, saves." % t))
        self.assertIn("needs: editor, saves", self.run_("show", t)[1])
        self.assertEqual(self.run_("needs", t, "none", "editor")[0], 1)
        with self.assertRaises(SystemExit): self.run_("needs", t, "the-moon")
        code, out, _ = self.run_("needs", t, "none"); self.assertEqual((code, out.strip()), (0, "%s now needs nothing." % t))

    def test_arranging(self):
        """spec: store 4.1, 4.2"""
        _, out, _ = self.run_("new", "--title", "Root", "--owner", "qa", "--body", "Body."); t = out.split()[0]
        _, out, _ = self.run_("new", "--title", "Child", "--owner", "qa", "--body", "Body.", "--parent", t); c = out.split()[0]
        _, out, _ = self.run_("page", "new", "--title", "Engine clean-up"); p = out.strip()
        self.assertEqual(self.run_("move", c, "--page", p)[0], 0)
        self.assertEqual(self.run_("priority", p, "1")[0], 0)
        self.assertEqual(self.run_("orders", p, "copy")[0], 0)
        _, out, _ = self.run_("show", c)
        self.assertIn("orders: copy    priority line: P1    work page: copy", out); self.assertIn("moved from under " + t, out)
        self.assertEqual(self.run_("move", c, "--back")[0], 0)
        self.assertEqual(self.run_("move", c)[0], 1)
        self.assertEqual(self.run_("priority", c, "high")[0], 1)
        for cmd in (("defer", c), ("undefer", c), ("flag", c, "old", "wording"), ("unflag", c), ("owner", c, "game-design"),
                    ("wait", c, "--on", t), ("unwait", c, "--on", t), ("work", c, "design"), ("settings",), ("rules",), ("page", "list")):
            self.assertEqual(self.run_(*cmd)[0], 0, cmd)
        _, out, _ = self.run_("decide", "--title", "Copy first", "--words", "We copy PoE2."); self.assertEqual(out.strip(), "d-1")
        self.assertEqual(self.run_("rule", "add", "--text", "Copy before tuning.", "--decision", "d-1")[0], 0)
        self.assertEqual(self.run_("settings", "seats", "2")[1].strip(), "seats = 2")
        self.assertEqual(tasks.get(self.store, c)["owner"], "game-design")


class Reference(unittest.TestCase):
    def test_every_command_a_message_names_exists(self):
        commands = set(next(a for a in cli.parser()._actions if a.dest == "command").choices)
        named = set()
        for name, text in vars(messages).items():
            if name.isupper() and isinstance(text, str): named |= set(re.findall(r"\bboard (\w+)", text))
        self.assertTrue(named and named <= commands, named - commands)
        self.assertEqual(messages.FOOTER.format(task="t-4k2m").splitlines()[0], "This session works task t-4k2m. End it in one of three ways:")

    def test_the_command_reference_is_fresh(self):
        with open(os.path.join(ROOT, "docs", "reference", "cli.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), cli.reference(), "run: bin/board docs > docs/reference/cli.md")
