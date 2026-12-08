"""The prose gate, the messages agents are given, and the generated reference. Spec: docs/reference/specs/prose.md."""
import os, re, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "checks"))
import prose_gate                                                              # noqa: E402

from board import cli, messages                                                # noqa: E402
from tests.support import StoreCase                                            # noqa: E402


def tree(files: dict[str, str]) -> str:
    root = tempfile.mkdtemp(prefix="gate-")
    for path, text in files.items():
        full = os.path.join(root, path); os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f: f.write(text)
    return root


class Gate(unittest.TestCase):
    def test_this_repo_passes(self):
        """spec: prose 2.2, 2.3, 2.4, 2.5"""
        self.assertEqual(prose_gate.failures(ROOT), [])

    def test_a_skill_that_handles_tasks_fails(self):
        """spec: prose 3.1"""
        for line in ("When you finish, run board done with the outcome.", "File a follow-up task for anything you skip.",
                     "Close the bead when the tests pass.", "See t-4k2m for the earlier attempt.", "Use bd create for found work."):
            root = tree({"skills/qa/SKILL.md": "# QA\n\nMeasure before you judge.\n" + line + "\n"})
            self.assertEqual(len(prose_gate.task_wording(root)), 1, line)
        root = tree({"roster.toml": '[roles.qa]\nstatus = "active"\nidentity = "You are QA. Always run board file for bugs."\n'})
        self.assertIn("roster.toml, qa's identity", prose_gate.task_wording(root)[0])
        clean = tree({"skills/qa/SKILL.md": "# QA\n\nA split second matters. Assign a severity. File names use snake_case.\n"})
        self.assertEqual(prose_gate.failures(clean), [])

    def test_a_skill_that_cites_a_decision_fails(self):
        """spec: prose 3.3"""
        root = tree({"skills/qa/references/rules.md": "Numbers come from the client (D-803).\n"})
        self.assertEqual(prose_gate.decision_ids(root), ["3.3 skills/qa/references/rules.md:1 cites a decision as a rule: 'D-803'"])

    def test_a_long_agents_md_fails(self):
        """spec: prose 3.4"""
        self.assertEqual(prose_gate.agents_md(tree({"AGENTS.md": "line\n" * 79})), [])
        self.assertEqual(len(prose_gate.agents_md(tree({"AGENTS.md": "line\n" * 80}))), 1)

    def test_a_rule_no_test_names_fails(self):
        """spec: prose 3.5"""
        spec = "## 1. Rules\n\n- 1.1 A must hold.\n- 1.2 B must hold.\n\n## 2. Stated, not yet enforced\n\n- 2.1 C is meant.\n"
        root = tree({"docs/reference/specs/thing.md": spec, "docs/index.md": "(reference/specs/thing.md)",
                     "tests/test_thing.py": '"""spec: thing 1.1"""\n'})
        self.assertEqual(prose_gate.failures(root), ["3.5 thing rule 1.2 is named by no test"])
        self.assertEqual(prose_gate.spec_rules(root)[1], ["thing 2.1 C is meant."])

    def test_a_page_missing_from_the_index_fails(self):
        """spec: prose 3.6"""
        root = tree({"docs/guides/understanding-pages.md": "text", "docs/index.md": "- [Other](guides/other.md)"})
        self.assertEqual(prose_gate.unlisted_docs(root), ["3.6 docs/guides/understanding-pages.md is not listed in docs/index.md"])

    def test_every_command_a_message_names_exists(self):
        """spec: prose 2.2"""
        commands = set(next(a for a in cli.parser()._actions if a.dest == "command").choices)
        named = set()
        for name, text in vars(messages).items():
            if name.isupper() and isinstance(text, str): named |= set(re.findall(r"\bboard (\w+)", text))
        self.assertTrue(named and named <= commands, named - commands)
        self.assertEqual(messages.FOOTER.format(task="t-4k2m").splitlines()[0], "This session works task t-4k2m. End it in one of three ways:")

    def test_the_command_reference_is_fresh(self):
        """spec: prose 2.4"""
        with open(os.path.join(ROOT, "docs", "reference", "cli.md"), encoding="utf-8") as f:
            self.assertEqual(f.read(), cli.reference(), "run: bin/board docs > docs/reference/cli.md")

    def test_the_roster_is_sound(self):
        """spec: store 3.1"""
        from board import roster
        roles = roster.load()
        self.assertEqual(roster.problems(roles), [])
        self.assertEqual((roster.runs_as("vfx", roles), roster.runs_as("qa", roles), roster.runs_as("lighting", roles), roster.runs_as("audio", roles)),
                         ("engineering", "qa", "lighting", None))


class Kinds(StoreCase):
    def test_the_store_holds_the_ten_kinds_and_no_other(self):
        """spec: prose 2.7"""
        tables = sorted(list(r.values())[0] for r in self.store.all("SHOW TABLES"))
        self.assertEqual(tables, ["decisions", "events", "findings", "pages", "questions", "rules", "runs", "settings", "tasks", "waits"])
