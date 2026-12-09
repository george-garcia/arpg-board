"""The prose hooks every Claude session in this repo runs: .claude/hooks/prose.sh, registered in .claude/settings.json.
The board's sessions decide for the game too, so the script also runs the game's own hook, in the board's copy of the
game at main (runner 2.8); here a small stand-in plays the game's hook."""
from __future__ import annotations

import json, os, shutil, stat, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 10000              # Claude Code keeps at most this many characters of what one hook puts into context

GAME_HOOK = """#!/usr/bin/env bash
case "$1" in
  inject) echo "== The game's prose page, sections 1 and 2 ==" ;;
  check) if [ -f "$(dirname "$0")/fails" ]; then echo "Docs/Prose.md 9.9 names no test"; exit 1; fi ;;
esac
"""


class ProseHooks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="prose-hooks-"); self.addCleanup(shutil.rmtree, self.tmp, True)
        self.state = os.path.join(self.tmp, "state"); os.makedirs(self.state)
        self.game = os.path.join(self.tmp, "game-main")
        hook = os.path.join(self.game, ".claude", "hooks", "prose.sh")
        os.makedirs(os.path.dirname(hook))
        with open(hook, "w") as f: f.write(GAME_HOOK)
        os.chmod(hook, os.stat(hook).st_mode | stat.S_IXUSR)
        with open(os.path.join(self.state, "game-main"), "w") as f: f.write(self.game + "\n")

    def run_(self, mode: str, root: str = ROOT, stdin: str = "{}", project: str | None = None) -> subprocess.CompletedProcess:
        env = dict(os.environ, BOARD_STATE=self.state, CLAUDE_PROJECT_DIR=project or root)
        return subprocess.run([os.path.join(root, ".claude", "hooks", "prose.sh"), mode], input=stdin, capture_output=True, text=True, env=env)

    def test_settings_register_the_hooks_at_the_start_of_every_session_after_every_edit_and_before_a_turn_ends(self):
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f: hooks = json.load(f)["hooks"]
        self.assertNotIn("UserPromptSubmit", hooks)
        self.assertNotIn("matcher", hooks["SessionStart"][0])            # every start: new, resumed, cleared, compacted, forked
        for event, modes in (("SessionStart", ("inject", "inject-game")), ("PostToolUse", ("gate",)), ("Stop", ("stop",))):
            commands = [h["command"] for entry in hooks[event] for h in entry["hooks"]]
            for mode in modes: self.assertIn('"$CLAUDE_PROJECT_DIR"/.claude/hooks/prose.sh %s' % mode, commands, event)
        self.assertIn("Edit", hooks["PostToolUse"][0]["matcher"].split("|"))
        self.assertIn("Bash", hooks["PostToolUse"][0]["matcher"].split("|"))

    def test_a_session_starts_with_sections_1_and_2_of_both_prose_pages_each_under_claude_codes_limit(self):
        own = self.run_("inject")
        self.assertEqual(own.returncode, 0, own.stderr)
        self.assertIn("## 1. ", own.stdout); self.assertIn("## 2. ", own.stdout); self.assertNotIn("\n## 3. ", own.stdout)
        self.assertLess(len(own.stdout), LIMIT)                          # past it Claude Code keeps a preview, and the rest is lost
        game = self.run_("inject-game")
        self.assertEqual((game.returncode, game.stdout.strip()), (0, "== The game's prose page, sections 1 and 2 =="))

    def test_the_script_checks_the_repo_it_sits_in_wherever_the_session_started(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = os.path.join(tmp, "repo")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
            with open(os.path.join(copy, "AGENTS.md"), "a", encoding="utf-8") as f: f.write("\n" * 90)
            self.assertEqual(self.run_("gate", copy, project=ROOT).returncode, 2)       # the copy fails, though the session is here
            self.assertEqual(self.run_("gate", ROOT, project=copy).returncode, 0)

    def test_the_gate_passes_on_this_repo(self):
        for mode in ("gate", "stop"):
            out = self.run_(mode)
            self.assertEqual(out.returncode, 0, out.stderr)

    def test_a_failing_gate_blocks_an_edit_and_the_end_of_a_turn_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = os.path.join(tmp, "repo")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
            with open(os.path.join(copy, "AGENTS.md"), "a", encoding="utf-8") as f: f.write("\n" * 90)
            edit = self.run_("gate", copy)
            self.assertEqual(edit.returncode, 2)
            self.assertIn("This repo's prose check fails", edit.stderr)
            first = self.run_("stop", copy, json.dumps({"stop_hook_active": False}))
            self.assertEqual(first.returncode, 2)
            again = self.run_("stop", copy, json.dumps({"stop_hook_active": True}))
            self.assertEqual(again.returncode, 0)
            self.assertIn("still fails", json.loads(again.stdout)["systemMessage"])

    def test_the_games_check_failing_blocks_an_edit_here_too(self):
        open(os.path.join(self.game, ".claude", "hooks", "fails"), "w").close()
        out = self.run_("gate")
        self.assertEqual(out.returncode, 2)
        self.assertIn("The game's prose check fails", out.stderr); self.assertIn("Docs/Prose.md 9.9 names no test", out.stderr)
        self.assertNotIn("This repo's prose check fails", out.stderr)

    def test_the_games_check_runs_once_for_each_commit_of_main_the_copy_is_at(self):
        log = os.path.join(self.game, ".claude", "hooks", "ran")
        hook = os.path.join(self.game, ".claude", "hooks", "prose.sh")
        with open(hook) as f: script = f.read().split("\n", 1)
        with open(hook, "w") as f: f.write(script[0] + '\n[ "$1" = check ] && echo x >> "%s"\n' % log + script[1])
        git = lambda *a: subprocess.run(["git", "-C", self.game, *a], check=True, capture_output=True, env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull,
                                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t"))
        git("init", "-q"); git("add", "-A"); git("commit", "-qm", "main")
        for _ in range(3): self.assertEqual(self.run_("gate").returncode, 0)
        with open(log) as f: self.assertEqual(f.read().count("x"), 1)            # one commit: worked out once
        git("commit", "-q", "--allow-empty", "-m", "main moved")
        open(os.path.join(self.game, ".claude", "hooks", "fails"), "w").close()
        for _ in range(2): self.assertEqual(self.run_("gate").returncode, 2)     # a new commit runs it again, and a failure every time
        with open(log) as f: self.assertEqual(f.read().count("x"), 3)

    def test_without_the_boards_copy_of_the_game_the_games_half_fails_loudly(self):
        os.remove(os.path.join(self.state, "game-main"))
        start = self.run_("inject-game")
        self.assertEqual(start.returncode, 0); self.assertIn("The game's prose hooks can't run", start.stdout)
        self.assertIn("every edit is blocked", start.stdout)
        edit = self.run_("gate")
        self.assertEqual(edit.returncode, 2); self.assertIn("The game's prose hooks can't run", edit.stderr)

    def test_the_hooks_look_for_the_boards_copy_where_the_board_writes_it_down(self):
        home = os.path.join(self.tmp, "home")
        env = dict(os.environ, HOME=home); env.pop("BOARD_STATE", None)
        where = subprocess.run([sys.executable, "-c", "from board import locks; print(locks.state_dir())"], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=True).stdout.strip()
        with open(os.path.join(where, "game-main"), "w") as f: f.write(self.game + "\n")       # as workspace.game_main writes it
        out = subprocess.run([os.path.join(ROOT, ".claude", "hooks", "prose.sh"), "inject-game"], input="{}", capture_output=True, text=True,
                             env=dict(env, CLAUDE_PROJECT_DIR=ROOT))
        self.assertEqual(out.stdout.strip(), "== The game's prose page, sections 1 and 2 ==")

if __name__ == "__main__":
    unittest.main()
