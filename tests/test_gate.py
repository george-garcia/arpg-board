"""The prose gate, the messages agents are given, and the generated reference. Spec: docs/reference/specs/prose.md."""
import os, re, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "checks"))
import prose_gate                                                              # noqa: E402

from board import cli, messages                                                # noqa: E402
from tests.support import StoreCase                                            # noqa: E402


NAMES, LINE = '"""spec' + ':', '"""line' + ':'             # split, so the gate does not read these as this file's own marks


def tree(files: dict[str, str]) -> str:
    root = tempfile.mkdtemp(prefix="gate-")
    for path, text in files.items():
        full = os.path.join(root, path); os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f: f.write(text)
    return root


class Gate(unittest.TestCase):
    def test_this_repo_passes(self):
        """spec: prose 2.2, 2.3, 2.4, 2.5, 2.8, 2.9, 2.10, 2.11; line: AGENTS.md 2.3"""
        self.assertEqual(prose_gate.failures(ROOT), [])
        held = prose_gate.held_by(ROOT)
        self.assertEqual([lid for lid, by in held.items() if not by], [])
        for lid in ("prose 2.8", "AGENTS.md 1.5", "roster.toml qa", "messages.py FOOTER", "reviews.py ASK", "questions.py TEMPLATE"):
            self.assertIn(lid, held)

    def test_a_skill_that_handles_tasks_fails(self):
        """spec: prose 3.1, 1.4"""
        for line in ("When you finish, run board done with the outcome.", "File a follow-up task for anything you skip.",
                     "Close the bead when the tests pass.", "See t-4k2m for the earlier attempt.", "Use bd create for found work."):
            root = tree({"skills/qa/SKILL.md": "# QA\n\nMeasure before you judge.\n" + line + "\n"})
            self.assertEqual(len(prose_gate.task_wording(root)), 1, line)
        root = tree({"roster.toml": '[roles.qa]\nstatus = "active"\nidentity = "You are QA. Always run board file for bugs."\n'})
        self.assertIn("roster.toml, qa's identity", prose_gate.task_wording(root)[0])
        clean = tree({"skills/qa/SKILL.md": "# QA\n\nA split second matters. Assign a severity. File names use snake_case.\n"})
        self.assertEqual(prose_gate.task_wording(clean) + prose_gate.decision_ids(clean), [])

    def test_a_skill_that_cites_a_decision_fails(self):
        """spec: prose 3.3, 1.7"""
        root = tree({"skills/qa/references/rules.md": "Numbers come from the client (D-803).\n"})
        self.assertEqual(prose_gate.decision_ids(root), ["3.3 skills/qa/references/rules.md:1 cites a decision as a rule: 'D-803'"])

    def test_a_long_agents_md_fails(self):
        """spec: prose 3.4"""
        self.assertEqual(prose_gate.agents_md(tree({"AGENTS.md": "line\n" * 79})), [])
        self.assertEqual(len(prose_gate.agents_md(tree({"AGENTS.md": "line\n" * 80}))), 1)

    def test_a_rule_no_test_names_fails(self):
        """spec: prose 3.5"""
        spec = "## 1. Rules\n\n- 1.1 A must hold.\n- 1.2 B must hold.\n\n## 2. Table\n\n| 2.1 | C | holds |\n"
        root = tree({"docs/reference/specs/thing.md": spec, "docs/index.md": "(reference/specs/thing.md)",
                     "tests/test_thing.py": NAMES + " thing 1.1\n    # also" + NAMES + " thing 2.1\n"})
        self.assertEqual(prose_gate.failures(root), ["3.5 thing rule 1.2 is named by no test"])
        self.assertEqual(prose_gate.spec_rules(root), {"thing": ["1.1", "1.2", "2.1"]})

    def test_a_line_held_by_nothing_fails(self):
        """spec: prose 3.7, 2.8"""
        files = {"board/messages.py": 'NOTE = "BOARD: the session is over."\nKEY = "budget"\n',
                 "roster.toml": '[roles.qa]\nidentity = "You are QA."\n',
                 "AGENTS.md": "# x\n\n- 0.1 How to build.\n  The rest of it.\n\n| § | Path | What |\n|---|---|---|\n| 1.1 | `board/` | Code |\nNo id here.\n"}
        root = tree(files)
        self.assertEqual(prose_gate.unheld(root), ["3.7 AGENTS.md 0.1 (AGENTS.md) is held by no test, check or judgement",
                                                   "3.7 AGENTS.md 1.1 (AGENTS.md) is held by no test, check or judgement",
                                                   "3.7 messages.py NOTE (board/messages.py) is held by no test, check or judgement",
                                                   "3.7 roster.toml qa (roster.toml) is held by no test, check or judgement",
                                                   "3.7 AGENTS.md:9 carries no id: 'No id here.'"])
        files["AGENTS.md"] = files["AGENTS.md"].replace("No id here.\n", "")
        files["tests/test_x.py"] = "def test_note():\n    " + LINE + " messages.py NOTE\n    " + LINE + " roster.toml qa\n"
        files["checks/lines.toml"] = '"AGENTS.md 0.1" = "judged"\n"AGENTS.md 1.1" = ["check prose 3.10", "judged"]\n'
        files["docs/reference/specs/prose.md"] = "- 3.10 a path.\n"
        root = tree(files)
        self.assertEqual(prose_gate.unheld(root), ["3.5 prose rule 3.10 is named by no test"])
        self.assertEqual(prose_gate.held_by(root)["messages.py NOTE"], ["tests/test_x.py test_note"])
        self.assertEqual(prose_gate.held_by(root)["AGENTS.md 1.1"], ["check prose 3.10", "judged"])

    def test_a_test_or_a_mapping_that_names_a_missing_line_fails(self):
        """spec: prose 3.7, 2.8"""
        root = tree({"docs/reference/specs/thing.md": "- 1.1 A must hold.\n- 1.1 B must hold.\n",
                     "tests/test_thing.py": "def test_a():\n    " + NAMES + " thing 1.1, 1.3\n    " + LINE + " messages.py GONE\n",
                     "checks/lines.toml": '"messages.py LOST" = "judged"\n"thing 1.1" = "judged"\n',
                     "board/messages.py": 'NOTE = "BOARD: the session is over."\nMORE = "BOARD: and so is this one."\n'})
        (root2 := tree({"checks/lines.toml": '"messages.py NOTE" = "check prose 9.9"\n"messages.py MORE" = "obvious"\n',
                        "board/messages.py": 'NOTE = "BOARD: the session is over."\nMORE = "BOARD: and so is this one."\n'}))
        self.assertEqual(prose_gate.unheld(root), [
            "3.7 messages.py MORE (board/messages.py) is held by no test, check or judgement",
            "3.7 messages.py NOTE (board/messages.py) is held by no test, check or judgement",
            "3.7 thing numbers two lines 1.1",
            "3.7 tests/test_thing.py test_a names messages.py GONE, which is no line",
            "3.7 tests/test_thing.py test_a names thing 1.3, which is no line",
            "3.7 checks/lines.toml maps messages.py LOST, which is no line",
            "3.7 checks/lines.toml maps spec rule thing 1.1; a spec rule is held by a test"])
        self.assertEqual(prose_gate.unheld(root2), [
            "3.7 checks/lines.toml maps messages.py MORE to 'obvious'; a line is held by 'judged' or 'check prose N.N'",
            "3.7 checks/lines.toml holds messages.py NOTE by prose 9.9, which is no rule"])

    def test_a_section_of_rules_not_yet_enforced_fails(self):
        """spec: prose 3.8, 2.9"""
        root = tree({"docs/reference/specs/thing.md": "## 1. Rules\n\n- 1.1 A.\n\n## 2. Stated, not yet enforced\n\n- 2.1 B is meant.\n"})
        self.assertEqual(prose_gate.unenforced_sections(root),
                         ["3.8 docs/reference/specs/thing.md:5 is a section of rules not yet enforced: give each its test, or move it to its task"])
        self.assertEqual(prose_gate.unenforced_sections(tree({"docs/reference/specs/thing.md": "## 1. Rules\n\n- 1.1 A.\n"})), [])

    def test_text_handed_to_an_agent_with_no_home_in_section_one_fails(self):
        """spec: prose 3.9, 2.10, 1.1, 1.2, 1.8, 1.9, 1.10"""
        homes = ("## 1. Homes\n\n| § | Kind | Home | Not in |\n|---|---|---|---|\n| 1.1 | Who | `roster.toml` | x |\n"
                 "| 1.2 | Craft | `skills/` | x |\n| 1.8 | Build | `AGENTS.md` | x |\n| 1.9 | Board | `board/messages.py` | x |\n"
                 "\n## 2. Rules\n\n- 2.1 `board/runner.py` named here is no home.\n")
        files = {"docs/reference/specs/prose.md": homes, "skills/qa/SKILL.md": "# QA\n", "AGENTS.md": "# x\n",
                 "roster.toml": '[roles.qa]\nidentity = "You are QA."\n',
                 "board/messages.py": 'NOTE = "BOARD: the session is over."\n',
                 "board/runner.py": 'SAY = "The run is over now."\nPATH = "runs/state dir"\nQ = "SELECT id FROM runs WHERE x = 1"\n',
                 "board/context.py": 'def prompt(t):\n    """Builds the prompt for a session."""\n    if not t: raise ValueError("there is no task here")\n'
                                     '    return "# Task %s\\n\\nThe task waits for George." % t\n'}
        self.assertEqual(prose_gate.unhomed(tree(files)), [
            "3.9 board/runner.py hands text to an agent and no row of prose section 1 names it",
            "3.9 board/context.py:4 writes prose inline in prompt(); name it in a place section 1 names: '# Task %s\\n\\nThe task waits for George.'"])
        files["docs/reference/specs/prose.md"] = homes.replace("| 1.8 | Build | `AGENTS.md` | x |\n", "") .replace("`board/messages.py`", "`board/messages.py`, `board/runner.py`")
        files["board/context.py"] = 'from board import messages\ndef prompt(t):\n    return messages.NOTE % t\n'
        self.assertEqual(prose_gate.unhomed(tree(files)), ["3.9 AGENTS.md hands text to an agent and no row of prose section 1 names it"])
        self.assertEqual(prose_gate.homes(ROOT)["1.10"], {"board/reviews.py"})

    def test_a_path_agents_md_names_must_exist(self):
        """spec: prose 3.10, 2.11"""
        agents = "| § | Path | What |\n|---|---|---|\n| 1.1 | `board/` | The code: `store.py`, `gone.py` |\n| 1.2 | `docs/index.md` | Every page |\n"
        root = tree({"AGENTS.md": agents, "board/store.py": "", "docs/index.md": ""})
        self.assertEqual(prose_gate.missing_paths(root), ["3.10 AGENTS.md:3 names gone.py, which does not exist"])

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
        """spec: prose 2.4; line: AGENTS.md 2.4"""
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
