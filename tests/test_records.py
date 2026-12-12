"""Decisions, rules, settings and import. Spec: docs/reference/specs/store.md, sections 7 and 8."""
import json, os, subprocess, tempfile, time

from board import importer, records, tasks
from board.store import Refused
from tests.support import RunnerCase, StoreCase


class Records(StoreCase):
    def test_decisions_are_numbered_in_order(self):
        """spec: store 7.2"""
        a = records.decide(self.store, "One", "First words.")
        b = records.decide(self.store, "Two", "Second words.", on="2026-12-01")
        self.assertEqual((a, b), ("d-1", "d-2"))
        with self.assertRaises(Refused): records.decide(self.store, "Three", " ")
        with self.assertRaises(Refused): records.decide(self.store, "Three", "Words.", on="7 Dec")

    def test_a_setting_takes_only_what_it_allows(self):
        """spec: store 7.3"""
        self.assertEqual(records.setting(self.store, "seats"), "3")
        records.set_setting(self.store, "seats", "1")
        self.assertEqual(records.setting(self.store, "seats"), "1")
        for name, value in (("seats", "0"), ("seats", "many"), ("reviewer", "gemini"), ("colour", "blue")):
            with self.assertRaises(Refused): records.set_setting(self.store, name, value)
        ev = self.store.one("SELECT details FROM events WHERE kind = 'setting.set'")
        self.assertEqual(json.loads(ev["details"]), {"name": "seats", "value": "1", "was": "3"})


class Import(StoreCase):
    def file(self, **over):
        task = lambda key, **kw: dict(dict(key=key, sources=[key], parent=None, origin="root", title="Task " + key, owner="qa",
                                           status="open", body="Body.", outcome=None, priority_line=None, waits=[], created="2026-11-22"), **kw)
        data = {"page": {"title": "PoE2 intakes", "source": "ar-root", "description": "George's words.", "decision": "The plan is in force."},
                "tasks": [task("ar-b", parent="ar-a", origin="split", status="open", flag="old wording", needs=["unity"], waits=["new-x"]),
                          task("ar-a", status="closed", outcome="Stage A done.", priority_line=2, sources=["ar-a", "rpg-1"]),
                          task("new-x", owner="producer")]}
        data.update(over)
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(data, f); f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_an_import_is_one_change_and_keeps_where_tasks_came_from(self):
        """spec: store 8.1"""
        r = importer.load(self.store, self.file())
        a, b = tasks.get(self.store, r["ids"]["ar-a"]), tasks.get(self.store, r["ids"]["ar-b"])
        self.assertEqual((a["status"], a["outcome"], a["source"], a["priority"]), ("closed", "Stage A done.", "ar-a, rpg-1", 2))
        self.assertEqual((b["parent_id"], b["origin"], b["flag"], b["needs_editor"]), (a["id"], "split", "old wording", 1))
        self.assertEqual((b["split_why"], b["split_checked"]), (importer.SPLIT_WHY, importer.SPLIT_CHECKED))
        board = tasks.Board(self.store)
        self.assertEqual(board.not_ready(b["id"]), ["it is flagged: old wording", "it waits on " + r["ids"]["new-x"]])
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'import'")["n"], 1)
        self.assertEqual(self.store.one("SELECT title, reason FROM decisions")["reason"], "The plan is in force.")
        self.assertEqual(tasks.get(self.store, "rpg-1")["id"], a["id"])               # an old id finds the task it became
        with self.assertRaises(Refused): tasks.get(self.store, "rpg-")
        with self.assertRaises(Refused) as again: importer.load(self.store, self.file())
        self.assertIn("already imported", str(again.exception))

    def test_an_import_with_an_unknown_owner_writes_nothing(self):
        """spec: store 8.2"""
        bad = self.file(tasks=[dict(key="ar-a", sources=["ar-a"], parent=None, origin="root", title="T", owner="wizard", status="open", waits=[])])
        with self.assertRaises(Refused): importer.load(self.store, bad)
        self.assertEqual(self.store.all("SELECT id FROM pages"), [])


class SettingKinds(RunnerCase):
    """Each kind of setting: a good value is saved, a wrong one is refused with what the setting takes, and nothing
    is written. Spec: docs/reference/specs/store.md, 7."""

    def changes(self): return self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'setting.set'")["n"]

    def refused(self, name, value, *words):
        was, changes = records.setting(self.store, name), self.changes()
        with self.assertRaises(Refused) as e: records.set_setting(self.store, name, value)
        for w in words: self.assertIn(w, str(e.exception), (name, value))
        self.assertEqual((records.setting(self.store, name), self.changes()), (was, changes), (name, value))     # nothing written
        return str(e.exception)

    def saved(self, name, value, kept=None):
        records.set_setting(self.store, name, value); self.assertEqual(records.setting(self.store, name), kept or value)

    def test_a_choice_takes_only_its_choices(self):
        """spec: store 7.4, 7.5"""
        self.saved("reviewer", "neon"); self.saved("autopilot", "on"); self.saved("batch_takes", "autopilot"); self.saved("sandbox_sockets", "blocked")
        self.refused("reviewer", "gemini", "It takes one of: codex, neon.")
        self.refused("autopilot", "yes", "one of: on, off"); self.refused("batch", "On", "one of: on, off")
        self.refused("sandbox", "maybe", "one of: on, off"); self.refused("batch_takes", "mine", "one of: all, autopilot")
        self.refused("effort", "huge", "one of: low, medium, high, xhigh, max")

    def test_a_number_takes_its_range_and_its_one_word(self):
        """spec: store 7.4, 7.5"""
        self.saved("seats", "8"); self.saved("wip_limit", "seats"); self.saved("wip_limit", "20"); self.saved("ci_fixes", "0")
        self.saved("day_spend_cap", "0.80"); self.saved("day_spend_cap", "none"); self.saved("usage_stop", "none"); self.saved("usage_stop", "100")
        self.saved("task_spend_cap", "7.5"); self.saved("max_turns", "5"); self.saved("stalled_minutes", "1"); self.saved("helper_sessions", "0")
        for v in ("9", "0", "two", "-1", "1.5", " 3", ""): self.refused("seats", v, "It takes a whole number from 1 to 8.")
        self.refused("wip_limit", "21", "a whole number from 1 to 20, or seats"); self.refused("wip_limit", "none", "or seats")
        self.refused("day_spend_cap", "0", "a number above 0, or none"); self.refused("day_spend_cap", "seats", "or none")
        self.refused("usage_stop", "101", "from 1 to 100, or none"); self.refused("task_spend_cap", "0", "a number above 0.")
        self.refused("task_spend_cap", "1e3", "not a number"); self.refused("max_turns", "4", "a whole number, 5 or more")
        self.refused("review_rounds", "21", "from 1 to 20"); self.refused("ci_fixes", "11", "from 0 to 10")
        self.refused("batch_size", "13", "from 1 to 12"); self.refused("helper_sessions", "21", "from 0 to 20")
        self.refused("stalled_minutes", "0", "1 or more"); self.refused("context_warn", "19999", "20000 or more")

    def test_context_stop_stays_above_context_warn(self):
        """spec: store 7.5"""
        self.saved("context_warn", "180000"); self.saved("context_stop", "190000")
        self.refused("context_stop", "180000", "context_stop must stay above context_warn")
        self.refused("context_warn", "195000", "context_stop must stay above context_warn")

    def test_prices_are_three_numbers_kept_with_one_space_between(self):
        """spec: store 7.4, 7.5"""
        self.saved("codex_prices", "1  0.5   4", "1 0.5 4"); self.saved("neon_prices", "0 0 0")
        for v in ("3 15", "1 -1 2", "a b c", "1 2 3 4", "1,2,3"): self.refused("neon_prices", v, "It takes three numbers, 0 or more")

    def test_a_model_is_one_of_its_engines_and_a_roles_own_may_be_inherit(self):
        """spec: store 7.4, 7.5"""
        self.saved("model", "claude-haiku-5-5"); self.saved("model.qa", "claude-fable-5-2"); self.saved("effort.qa", "xhigh")
        msg = self.refused("model", "sonnet", "one of claude's models")
        for m in records.MODELS["claude"]: self.assertIn(m, msg)
        self.refused("model.qa", "claude-opus", "claude-opus-5-5", "or inherit"); self.refused("effort.lighting", "very", "xhigh, max, or inherit")
        records.set_setting(self.store, "model.qa", "inherit"); self.assertEqual(records.setting(self.store, "model.qa"), "claude-haiku-5-5")
        records.set_setting(self.store, "effort.lighting", "inherit"); self.assertEqual(records.setting(self.store, "effort.lighting"), "high")
        lighting = records.role_view(self.store, "lighting")      # inherit is what George picked, and gives the role's default
        self.assertEqual((lighting["effort_pick"], lighting["effort"], lighting["effort_inherit"], lighting["effort_inherit_default"]), ("inherit", "high", "high", True))
        self.saved("effort.lighting", "low"); self.assertEqual(records.role_view(self.store, "lighting")["effort_pick"], "low")
        qa = records.role_view(self.store, "qa"); self.assertEqual((qa["model_pick"], qa["model_inherit"], qa["model_inherit_default"]), ("inherit", "claude-haiku-5-5", False))

    def test_checks_are_those_github_has_reported_and_stay_as_set_when_it_cant_be_read(self):
        """spec: store 7.6"""
        from board import locks
        gh = os.environ["FAKE_GH_DIR"]; os.makedirs(gh, exist_ok=True)
        with open(os.path.join(gh, "prs.json"), "w") as f:
            json.dump({"task/a": {"number": 1, "branch": "task/a", "statusCheckRollup": [{"name": "Core rules (.NET)", "conclusion": "SUCCESS"},
                                                                                        {"context": "legacy/ci", "state": "SUCCESS"}]}}, f)
        with open(os.path.join(gh, "main-checks.json"), "w") as f: json.dump(["Unity EditMode", "Unity PlayMode", "Unity ${{ inputs.platform }}"], f)
        self.saved("game_checks", "Unity PlayMode,Core rules (.NET) ,  legacy/ci", "Unity PlayMode, Core rules (.NET), legacy/ci")
        self.saved("game_checks", "none"); self.saved("board_repo", self.game); self.saved("board_checks", "Unity EditMode")
        msg = self.refused("game_checks", "Core rulez, Unity PlayMode", "GitHub has reported no such check on the game's repo: Core rulez", "It takes none, or checks")
        for name in ("Core rules (.NET)", "legacy/ci", "Unity EditMode", "Unity PlayMode"): self.assertIn(name, msg)
        self.assertNotIn("inputs.platform", msg)                # a name GitHub left unexpanded is no check
        self.refused("game_checks", " , ", "It takes none")
        os.environ["FAKE_GH_FAIL"] = "1"                         # GitHub away: the names read a moment ago are kept for some minutes
        self.saved("game_checks", "Unity EditMode, Unity PlayMode")
        os.remove(os.path.join(locks.state_dir(), "check-names.json"))       # and once they are gone, only the ones set now are allowed
        self.saved("game_checks", "Unity PlayMode")
        msg = self.refused("game_checks", "Core rules (.NET)", "not among the checks set now: Core rules (.NET)", "could not be read")
        self.assertEqual(records.check_names(self.store, "game_repo")[0], [])

    def test_a_folder_exists_and_a_checkout_is_a_git_checkout(self):
        """spec: store 7.7"""
        plain = os.path.join(self.tmp, "plain"); os.makedirs(plain)
        self.refused("game_repo", plain, "is not a git checkout", "It takes a git checkout that exists, as /path or ~/path.")
        self.refused("board_repo", os.path.join(self.tmp, "nowhere"), "there is no folder")
        self.refused("workspaces", "relative/folder", "a folder is given as /path or ~/path")
        self.refused("editor_checkout", plain, "is not a git checkout", "or none")
        self.saved("workspaces", plain); self.saved("editor_checkout", "none"); self.saved("board_repo", self.game)
        os.environ["HOME"] = self.tmp                            # George's ~ form is kept as he gave it
        self.saved("game_repo", "~/game"); self.assertEqual(records.path_setting(self.store, "game_repo"), self.game)
        self.refused("workspaces", "~/nowhere", "there is no folder %s" % os.path.join(self.tmp, "nowhere"))

    def test_a_game_page_is_a_file_the_game_has_at_main(self):
        """spec: store 7.7"""
        self.saved("copy_page", "Docs/Reference/PoE2CopyWork.md")
        with open(os.path.join(self.game, "Docs", "Reference", "Draft.md"), "w") as f: f.write("# Not committed\n")
        self.refused("design_page", "Docs/Reference/Draft.md", "the game repo has no file Docs/Reference/Draft.md at main")
        self.refused("design_page", "Docs/Reference/Missing.md", "has no file"); self.refused("design_page", "Docs/Reference", "has no file")
        for v in ("/etc/passwd", "../x.md", "~/x.md", ""): self.refused("copy_page", v, "by its path inside the game repo")

    def test_a_command_starts_with_a_program_on_the_path_or_a_file_in_the_game(self):
        """spec: store 7.7"""
        self.saved("game_generate", "ls *.txt > Docs/Made.md"); self.saved("game_generate", "none")
        os.makedirs(os.path.join(self.game, "Tools")); open(os.path.join(self.game, "Tools", "gen.sh"), "w").close()
        self.refused("game_generate", "Tools/gen.sh --all", "Tools/gen.sh, is a file in the game checkout that can't be run", "start it with bash Tools/gen.sh")
        os.chmod(os.path.join(self.game, "Tools", "gen.sh"), 0o755); self.saved("game_generate", "Tools/gen.sh --all")
        os.environ["HOME"] = self.tmp; os.makedirs(os.path.join(self.tmp, "Unity"))   # an editor under George's home, given as ~/
        unity = os.path.join(self.tmp, "Unity", "Unity"); open(unity, "w").close()
        self.refused("game_generate", "~/Unity/Unity -batchmode", "~/Unity/Unity, is a file that can't be run")
        os.chmod(unity, 0o755); self.saved("game_generate", "~/Unity/Unity -batchmode -quit -executeMethod Gen.Run")
        self.refused("game_generate", "~/Unity/Nope -batchmode", "its first word, ~/Unity/Nope, is not")
        for v in ("$UNITY -batchmode -quit", '"$HOME/Unity/Unity" -batchmode', "$(which unity) -quit"):
            self.saved("game_generate", v)               # a variable is expanded only when the batch runs it: taken as it is
        self.refused("game_generate", "lss -la", "its first word, lss, is not a shell builtin, a program on the PATH nor a file in the game checkout")
        for v in ("cd Tools && ./gen.sh", "FOO=1 BAR='a b' Tools/gen.sh", "(cd Tools; ./gen.sh)", "if true; then ls; fi", "export X=1; ls"):
            self.saved("game_generate", v)               # builtins, keywords and NAME=value come first in ordinary commands
        self.refused("game_generate", "FOO=1 lss", "its first word, lss"); self.refused("game_generate", "ls &&", "bash can't read it")
        self.refused("game_generate", "Tools/nope.sh", "Tools/nope.sh"); self.refused("game_generate", "echo 'open", "quotes are not closed")
        self.refused("ledgers", "rendering", "name:letters")

    def test_a_value_held_that_its_kind_no_longer_takes_is_used_and_marked(self):
        """spec: store 7.8, 7.9"""
        import contextlib, io
        from board import cli
        from tests.support import put_setting
        put_setting(self.store, "model", "claude-opus-4"); put_setting(self.store, "effort.qa", "huge")
        self.assertEqual((records.setting(self.store, "model"), records.setting(self.store, "effort.qa")), ("claude-opus-4", "huge"))     # still used
        self.assertIn("claude-opus-5-5", records.not_valid(self.store, "model")); self.assertIsNone(records.not_valid(self.store, "seats"))
        self.assertIsNone(records.not_valid(self.store, "model.qa"))
        def board(*argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
            return code, out.getvalue(), err.getvalue()
        code, out, _ = board("settings")
        self.assertEqual(code, 0)
        self.assertIn("number: it takes a whole number from 1 to 8.", out); self.assertIn("folder: it takes a git checkout that exists", out)
        self.assertIn("NOT VALID, and used as it is until it is changed: 'claude-opus-4' is not a value model can take", out)
        self.assertIn("NOT VALID, and used as it is until it is changed: 'huge' is not a value effort.qa can take", out)
        code, out, _ = board("settings", "reviewer")
        self.assertEqual(out, "reviewer = codex\nIt is choice. It takes one of: codex, neon.\n")
        code, out, _ = board("settings", "model")
        self.assertIn("It is model. It takes one of claude's models", out); self.assertIn("NOT VALID", out)
        code, out, err = board("settings", "seats", "0")
        self.assertEqual((code, records.setting(self.store, "seats")), (1, "3")); self.assertIn("It takes a whole number from 1 to 8.", err)
        code, out, _ = board("settings", "seats", "")
        self.assertEqual((code, records.setting(self.store, "seats")), (1, "3"))

    def test_a_slow_github_holds_up_board_settings_only_some_seconds(self):
        """spec: store 7.6"""
        import contextlib, io
        from unittest import mock
        from board import cli
        gh = os.environ["FAKE_GH_DIR"]; os.makedirs(gh, exist_ok=True)
        with open(os.path.join(gh, "main-checks.json"), "w") as f: json.dump(["Unity EditMode"], f)
        board_repo = os.path.join(self.tmp, "board-repo"); os.makedirs(board_repo); subprocess.run(["git", "init", "-q", board_repo], check=True)
        self.saved("board_repo", board_repo)
        calls = os.path.join(self.tmp, "gh-calls")
        os.environ.update(FAKE_GH_SLEEP="1", FAKE_GH_CALLS=calls)
        self.addCleanup(os.environ.pop, "FAKE_GH_SLEEP", None); self.addCleanup(os.environ.pop, "FAKE_GH_CALLS", None)
        def board(*argv):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
            return code, out.getvalue(), err.getvalue()
        with mock.patch.object(records, "CHECKS_WAIT", 0.5):
            began = time.monotonic(); code, out, _ = board("settings")
            self.assertLess(time.monotonic() - began, 2.5)          # each repo's read takes three calls of a second each
            self.assertEqual(code, 0); self.assertIn("still being read", out)
            code, _, err = board("settings", "game_checks", "Unity EditMode")    # not yet read: only the checks set now
            self.assertEqual(code, 1); self.assertIn("not among the checks set now: Unity EditMode", err)
        for repo in (self.game, board_repo): records.checks_at(repo)          # the reads under way end
        with open(calls) as f: started = [l.split()[0] for l in f if " pr list" in l]
        self.assertEqual(sorted(started), sorted([self.game, board_repo]))      # both repos read at once, each once
        code, out, _ = board("settings", "game_checks", "Unity EditMode")
        self.assertEqual((code, records.setting(self.store, "game_checks")), (0, "Unity EditMode"))
