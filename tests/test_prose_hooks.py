"""The prose hooks every Claude session in this repo runs: .claude/hooks/prose.sh, registered in .claude/settings.json."""
from __future__ import annotations

import json, os, shutil, subprocess, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(ROOT, ".claude", "hooks", "prose.sh")


def run(mode: str, root: str, stdin: str = "{}") -> subprocess.CompletedProcess:
    return subprocess.run([HOOK, mode], input=stdin, capture_output=True, text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=root))


class ProseHooks(unittest.TestCase):
    def test_settings_register_the_three_hooks(self):
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f: hooks = json.load(f)["hooks"]
        for event, mode in (("UserPromptSubmit", "inject"), ("PostToolUse", "gate"), ("Stop", "stop")):
            commands = [h["command"] for entry in hooks[event] for h in entry["hooks"]]
            self.assertIn('"$CLAUDE_PROJECT_DIR"/.claude/hooks/prose.sh %s' % mode, commands, event)
        self.assertIn("Edit", hooks["PostToolUse"][0]["matcher"].split("|"))
        self.assertIn("Bash", hooks["PostToolUse"][0]["matcher"].split("|"))

    def test_every_prompt_gets_sections_1_and_2_of_the_prose_spec(self):
        out = run("inject", ROOT)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("## 1. ", out.stdout)
        self.assertIn("## 2. ", out.stdout)
        self.assertNotIn("\n## 3. ", out.stdout)

    def test_the_gate_passes_on_this_repo(self):
        for mode in ("gate", "stop"):
            out = run(mode, ROOT)
            self.assertEqual(out.returncode, 0, out.stderr)

    def test_a_failing_gate_blocks_an_edit_and_the_end_of_a_turn_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = os.path.join(tmp, "repo")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__"))
            with open(os.path.join(copy, "AGENTS.md"), "a", encoding="utf-8") as f: f.write("\n" * 90)
            edit = run("gate", copy)
            self.assertEqual(edit.returncode, 2)
            self.assertIn("The prose check fails", edit.stderr)
            first = run("stop", copy, json.dumps({"stop_hook_active": False}))
            self.assertEqual(first.returncode, 2)
            again = run("stop", copy, json.dumps({"stop_hook_active": True}))
            self.assertEqual(again.returncode, 0)
            self.assertIn("still fails", json.loads(again.stdout)["systemMessage"])


if __name__ == "__main__":
    unittest.main()
