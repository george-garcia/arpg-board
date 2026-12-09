"""The prose hooks every Claude session in this repo runs as it starts (.claude/hooks/prose.sh, registered in
.claude/settings.json), and the pre-commit check git runs at every commit (checks/pre-commit). The board decides for the
game too, so its sessions are also given the game's page, from the board's copy of the game at main (runner 2.8); here
a small stand-in plays the game's hook."""
from __future__ import annotations

import json, os, shutil, stat, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 10000              # Claude Code keeps at most this many characters of what one hook puts into context

GAME_HOOK = """#!/usr/bin/env bash
[ "$1" = inject ] && echo "== The game's prose page, sections 1 and 2 =="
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
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f: self.settings = json.load(f)

    def run_(self, mode: str, root: str = ROOT, project: str | None = None) -> subprocess.CompletedProcess:
        env = dict(os.environ, BOARD_STATE=self.state, CLAUDE_PROJECT_DIR=project or root)
        return subprocess.run([os.path.join(root, ".claude", "hooks", "prose.sh"), mode], input="{}", capture_output=True, text=True, env=env)

    def copy(self, broken: bool) -> str:
        copy = os.path.join(self.tmp, "repo")
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
        if broken:
            with open(os.path.join(copy, "AGENTS.md"), "a", encoding="utf-8") as f: f.write("\n" * 90)
        return copy

    def test_the_hooks_only_say_the_rules_at_the_start_of_every_session(self):
        hooks = self.settings["hooks"]
        self.assertEqual(list(hooks), ["SessionStart"])                  # git and CI check; the hooks only say
        self.assertNotIn("matcher", hooks["SessionStart"][0])            # every start: new, resumed, cleared, compacted, forked
        commands = [h["command"] for entry in hooks["SessionStart"] for h in entry["hooks"]]
        self.assertEqual(commands, ['"$CLAUDE_PROJECT_DIR"/.claude/hooks/prose.sh inject', '"$CLAUDE_PROJECT_DIR"/.claude/hooks/prose.sh inject-game'])

    def test_a_session_starts_with_sections_1_and_2_of_both_prose_pages_each_under_claude_codes_limit(self):
        own = self.run_("inject")
        self.assertEqual(own.returncode, 0, own.stderr)
        self.assertIn("## 1. ", own.stdout); self.assertIn("## 2. ", own.stdout); self.assertNotIn("\n## 3. ", own.stdout)
        self.assertLess(len(own.stdout), LIMIT)                          # past it Claude Code keeps a preview, and the rest is lost
        game = self.run_("inject-game")
        self.assertEqual((game.returncode, game.stdout.strip()), (0, "== The game's prose page, sections 1 and 2 =="))

    def test_the_hook_reads_the_repo_it_sits_in_wherever_the_session_started(self):
        copy = self.copy(broken=False)
        with open(os.path.join(copy, "docs", "reference", "specs", "prose.md"), "a", encoding="utf-8") as f: pass
        page = os.path.join(copy, "docs", "reference", "specs", "prose.md")
        with open(page, encoding="utf-8") as f: text = f.read()
        with open(page, "w", encoding="utf-8") as f: f.write(text.replace("## 2. Rules", "## 2. Rules\n\nOnly in the copy."))
        self.assertIn("Only in the copy.", self.run_("inject", copy, project=ROOT).stdout)

    def test_without_the_boards_copy_of_the_game_the_session_is_told(self):
        os.remove(os.path.join(self.state, "game-main"))
        start = self.run_("inject-game")
        self.assertEqual(start.returncode, 0)
        self.assertIn("The game's prose page can't be given", start.stdout); self.assertIn("the game's prose rules are not in this session", start.stdout)

    def test_the_hooks_look_for_the_boards_copy_where_the_board_writes_it_down(self):
        home = os.path.join(self.tmp, "home")
        env = dict(os.environ, HOME=home); env.pop("BOARD_STATE", None)
        where = subprocess.run([sys.executable, "-c", "from board import locks; print(locks.state_dir())"], cwd=ROOT, env=env,
                               capture_output=True, text=True, check=True).stdout.strip()
        with open(os.path.join(where, "game-main"), "w") as f: f.write(self.game + "\n")       # as workspace.game_main writes it
        out = subprocess.run([os.path.join(ROOT, ".claude", "hooks", "prose.sh"), "inject-game"], input="{}", capture_output=True, text=True,
                             env=dict(env, CLAUDE_PROJECT_DIR=ROOT))
        self.assertEqual(out.stdout.strip(), "== The game's prose page, sections 1 and 2 ==")

    def test_git_refuses_a_commit_while_the_prose_gate_fails_and_a_session_may_not_skip_it(self):
        clean = subprocess.run([os.path.join(ROOT, "checks", "pre-commit")], capture_output=True, text=True, cwd="/")
        self.assertEqual(clean.returncode, 0, clean.stderr)
        copy = self.copy(broken=True)
        refused = subprocess.run([os.path.join(copy, "checks", "pre-commit")], capture_output=True, text=True, cwd="/")
        self.assertEqual(refused.returncode, 1); self.assertIn("git refuses this commit", refused.stderr)
        deny = self.settings["permissions"]["deny"]
        for way in ("git commit*--no-verify*", "git -C * commit*--no-verify*", "git commit* -n*", "git -C * commit* -n*", "git -c *", "git -C * -c *"):
            self.assertIn("Bash(%s)" % way, deny)


if __name__ == "__main__":
    unittest.main()
