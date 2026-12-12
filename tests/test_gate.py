"""The prose gate, the messages agents are given, and the generated reference. Spec: docs/reference/specs/prose.md."""
import os, re, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "checks"))
import prose_gate                                                              # noqa: E402

from board import cli, messages, reviews                                       # noqa: E402
from tests.support import StoreCase                                            # noqa: E402


SPEC, LINE = "spec" + ":", "line" + ":"                    # split, so the gate does not read these as this file's own marks


def test_file(*tests: tuple[str, str]) -> str:
    """A test file whose tests, run by unittest, each name lines in their docstrings: (name, marks)."""
    return "import unittest\n\nclass T(unittest.TestCase):\n" + "".join('    def %s(self):\n        """%s"""\n\n' % t for t in tests)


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
        for lid in ("prose 2.8", "AGENTS.md 1.5", "roster.toml qa", "skill qa/SKILL.md", "skill qa/references/review-method.md",
                    "messages.py FOOTER", "reviews.py ASK", "questions.py TEMPLATE"):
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

    def test_a_review_prompt_that_handles_tasks_or_cites_a_decision_fails(self):
        """spec: prose 3.1, 3.3, 1.10"""
        prompt = ('ASK = "You are reviewing one pull request.\\nWhen it is clean, run board done for the author."\n'
                  'SCALE = "- P1, major. As in t-4k2m, a missing check is P1 (D-803)."\n'
                  'def prompt(task):\n    """The review prompt."""\n    return ASK + SCALE\n')
        root = tree({"board/reviews.py": prompt})
        self.assertEqual(prose_gate.task_wording(root), ["3.1 board/reviews.py ASK:2 has a board command: 'board done'",
                                                         "3.1 board/reviews.py SCALE:1 has a task id: 't-4k2m'"])
        self.assertEqual(prose_gate.decision_ids(root), ["3.3 board/reviews.py SCALE:1 cites a decision as a rule: 'D-803'"])
        for command in ("check", "review", "rules"):                          # every command the CLI registers, not a list kept by hand
            root = tree({"board/reviews.py": 'ASK = "You are reviewing one pull request.\\nRun board %s before returning."\n' % command})
            self.assertEqual(prose_gate.task_wording(root), ["3.1 board/reviews.py ASK:2 has a board command: 'board %s'" % command])
        self.assertIn("migrate", prose_gate.board_commands())
        clean = tree({"board/reviews.py": 'ASK = "You are reviewing one pull request. Task {id}: {title}"\n'})
        self.assertEqual(prose_gate.task_wording(clean) + prose_gate.decision_ids(clean), [])
        self.assertIn(("board/reviews.py SCALE", reviews.SCALE), prose_gate.prose_files(ROOT))

    def test_a_long_agents_md_fails(self):
        """spec: prose 3.4"""
        self.assertEqual(prose_gate.agents_md(tree({"AGENTS.md": "line\n" * 79})), [])
        self.assertEqual(len(prose_gate.agents_md(tree({"AGENTS.md": "line\n" * 80}))), 1)

    def test_a_rule_no_test_names_fails(self):
        """spec: prose 3.5"""
        spec = "## 1. Rules\n\n- 1.1 A must hold.\n- 1.2 B must hold.\n\n## 2. Table\n\n| 2.1 | C | holds |\n"
        root = tree({"docs/reference/specs/thing.md": spec, "docs/index.md": "(reference/specs/thing.md)",
                     "tests/test_thing.py": test_file(("test_a", SPEC + " thing 1.1"), ("test_b", "The table.\n\n    " + SPEC + " thing\n    2.1"))})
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
        files["tests/test_x.py"] = test_file(("test_note", LINE + " messages.py NOTE; " + LINE + " roster.toml qa"))
        files["checks/lines.toml"] = '"AGENTS.md 0.1" = "judged"\n"AGENTS.md 1.1" = ["check prose 3.10", "judged"]\n'
        files["docs/reference/specs/prose.md"] = "## 3. The gate\n\n- 3.10 a path.\n"
        root = tree(files)
        self.assertEqual(prose_gate.unheld(root), ["3.5 prose rule 3.10 is named by no test"])
        self.assertEqual(prose_gate.held_by(root)["messages.py NOTE"], ["tests/test_x.py test_note"])
        self.assertEqual(prose_gate.held_by(root)["AGENTS.md 1.1"], ["check prose 3.10", "judged"])
        for after in ("\n  Review all animations twice.\n", "# y\n  Review all animations twice.\n",
                      "\n\tReview all animations twice.\n"):                 # an indented paragraph of its own
            files["AGENTS.md"] = "- 0.1 How to build.\n  The rest of it.\n" + after
            self.assertEqual(prose_gate.agents_lines(tree(files)),
                             (["0.1"], ["3.7 AGENTS.md:4 carries no id: %r" % after.split("\n")[-2]]))

    def test_a_table_of_words_is_a_line_and_a_table_of_names_is_none(self):
        """spec: prose 3.7, 2.8"""
        files = {"board/questions.py": 'SECTIONS = ["The problem", "The choices"]\nSTANDING = {"waiting": "waiting for George", "gone": {"x": "dropped by its task"}}\n'
                                       'KEYS = ("editor", "batch-unity")\nSAYS = "Ask George."\n'}
        self.assertEqual(prose_gate.text_constants(tree(files))["board/questions.py"],
                         {"SECTIONS": "The problem / The choices", "STANDING": "waiting for George / dropped by its task", "SAYS": "Ask George."})
        self.assertEqual(sorted(f for f in prose_gate.unheld(tree(files)) if "questions.py" in f),
                         ["3.7 questions.py SAYS (board/questions.py) is held by no test, check or judgement",
                          "3.7 questions.py SECTIONS (board/questions.py) is held by no test, check or judgement",
                          "3.7 questions.py STANDING (board/questions.py) is held by no test, check or judgement"])

    def test_a_test_or_a_mapping_that_names_a_missing_line_fails(self):
        """spec: prose 3.7, 2.8"""
        root = tree({"docs/reference/specs/thing.md": "- 1.1 A must hold.\n- 1.1 B must hold.\n",
                     "tests/test_thing.py": test_file(("test_a", SPEC + " thing 1.1, 1.3; " + LINE + " messages.py GONE")),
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
            "3.7 checks/lines.toml holds messages.py NOTE by prose 9.9, which is no check the gate runs (prose section 3)"])

    def test_a_line_held_by_a_rule_that_is_no_check_of_the_gate_fails(self):
        """spec: prose 3.7, 2.8"""
        prose = "## 2. Rules\n\n- 2.1 A rule.\n\n## 3. The gate\n\n- 3.1 a check (2.1);\n"
        files = {"docs/reference/specs/prose.md": prose, "tests/test_p.py": test_file(("test_p", SPEC + " prose 2.1, 3.1")),
                 "AGENTS.md": "- 0.1 Build it.\n", "checks/lines.toml": '"AGENTS.md 0.1" = "check prose 2.1"\n'}
        self.assertEqual(prose_gate.unheld(tree(files)),
                         ["3.7 checks/lines.toml holds AGENTS.md 0.1 by prose 2.1, which is no check the gate runs (prose section 3)"])
        files["checks/lines.toml"] = '"AGENTS.md 0.1" = "check prose 3.1"\n'
        self.assertEqual(prose_gate.unheld(tree(files)), [])
        self.assertEqual(prose_gate.gate_checks(prose_gate.ROOT), {"3.1", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9", "3.10"})
        files["docs/reference/specs/prose.md"] = prose + "- 3.99 a check stated and never written;\n"      # stated, not implemented
        files["tests/test_p.py"] = test_file(("test_p", SPEC + " prose 2.1, 3.1, 3.99"))
        files["checks/lines.toml"] = '"AGENTS.md 0.1" = "check prose 3.99"\n'
        self.assertEqual(prose_gate.unheld(tree(files)),
                         ["3.7 checks/lines.toml holds AGENTS.md 0.1 by prose 3.99, which is no check the gate runs (prose section 3)"])
        self.assertNotIn("3.99", prose_gate.gate_checks(tree(files)))

    def test_a_mapping_that_holds_a_line_by_nothing_fails(self):
        """spec: prose 3.7, 2.8"""
        root = tree({"AGENTS.md": "- 0.1 How to build.\n", "checks/lines.toml": '"AGENTS.md 0.1" = []\n'})
        self.assertEqual(prose_gate.unheld(root), ["3.7 checks/lines.toml maps AGENTS.md 0.1 to nothing; a line is held by at least one holder"])
        self.assertEqual(prose_gate.held_by(root)["AGENTS.md 0.1"], [])

    def test_a_mark_outside_a_test_or_malformed_holds_nothing_and_fails(self):
        """spec: prose 3.7, 2.8"""
        spec = {"docs/reference/specs/sample.md": "- 1.1 A must hold.\n"}
        root = tree(spec | {"tests/test_a.py": "IGNORED = %r\n" % (SPEC + " sample 1.1")})
        self.assertEqual(prose_gate.unheld(root), ["3.5 sample rule 1.1 is named by no test",
                                                   "3.7 tests/test_a.py:1 names a line outside a test's docstring, which holds nothing: 'SPEC sample 1.1'".replace("SPEC", SPEC)])
        misplaced = ('"""The tests. %s sample 1.1"""\n\ndef helper():\n    """%s sample 1.1"""\n\nclass T:\n'
                     '    def test_x(self):\n        pass  # %s sample 1.1\n' % (SPEC, SPEC, SPEC))
        self.assertEqual(prose_gate.unheld(tree(spec | {"tests/test_a.py": misplaced})), [
            "3.5 sample rule 1.1 is named by no test",
            "3.7 tests/test_a.py:1 names a line outside a test's docstring, which holds nothing: 'SPEC sample 1.1'".replace("SPEC", SPEC),
            "3.7 tests/test_a.py:4 names a line outside a test's docstring, which holds nothing: 'SPEC sample 1.1'".replace("SPEC", SPEC),
            "3.7 tests/test_a.py:8 names a line in a comment, which holds nothing: 'SPEC sample 1.1'".replace("SPEC", SPEC)])
        bad = tree(spec | {"tests/test_a.py": test_file(("test_x", SPEC + " sample 1.1; " + SPEC + " sample")), "tests/test_b.py": "def test_y(:\n"})
        self.assertEqual(prose_gate.unheld(bad), [
            "3.7 tests/test_a.py:4 test_x has a malformed mark 'SPEC sample'; write it as 'SPEC prose 2.8, 2.9' or 'LINE messages.py FOOTER'".replace("SPEC", SPEC).replace("LINE", LINE),
            "3.7 tests/test_b.py does not parse, so the lines its tests name cannot be read: invalid syntax"])
        self.assertEqual(prose_gate.named_by_tests(bad), {"sample 1.1": ["tests/test_a.py test_x"]})
        inclass = tree(spec | {"tests/test_a.py": "class T(Base):\n    def test_x(self):\n        \"\"\"%s sample 1.1\"\"\"\n" % SPEC,
                               "tests/support.py": "import unittest\nclass Base(unittest.TestCase):\n    pass\n"})
        self.assertEqual(prose_gate.unheld(inclass), [])

    def test_a_mark_on_a_test_unittest_does_not_run_holds_nothing_and_fails(self):
        """spec: prose 3.7, 2.8"""
        spec = {"docs/reference/specs/sample.md": "- 1.1 A must hold.\n"}
        for unrun in ("class T:\n    def test_a(self):\n        \"\"\"%s sample 1.1\"\"\"\n",             # an ordinary class
                      "def test_a():\n    \"\"\"%s sample 1.1\"\"\"\n",                                     # a bare function
                      "import unittest\nclass T(unittest.TestCase):\n    def check_a(self):\n        \"\"\"%s sample 1.1\"\"\"\n"):
            root = tree(spec | {"tests/test_a.py": unrun % SPEC})
            self.assertEqual(prose_gate.named_by_tests(root), {}, unrun)
            failures = prose_gate.unheld(root)
            self.assertEqual(failures[0], "3.5 sample rule 1.1 is named by no test")
            self.assertRegex(failures[1], r"^3\.7 tests/test_a\.py:\d+ names a line outside a test's docstring")

    def test_each_file_of_a_skill_is_a_line(self):
        """spec: prose 3.7, 2.8, 1.2"""
        files = {"skills/qa/SKILL.md": "# QA\n\nMeasure before you judge.\n", "skills/qa/references/odds.md": "Roll twice.\n",
                 "checks/lines.toml": '"skill qa/SKILL.md" = ["judged"]\n"skill qa/gone.md" = "judged"\n'}
        root = tree(files)
        self.assertEqual(prose_gate.lines(root), {"skill qa/SKILL.md": "skills/qa/SKILL.md", "skill qa/references/odds.md": "skills/qa/references/odds.md"})
        self.assertEqual(prose_gate.unheld(root), ["3.7 skill qa/references/odds.md (skills/qa/references/odds.md) is held by no test, check or judgement",
                                                   "3.7 checks/lines.toml maps skill qa/gone.md, which is no line"])
        self.assertEqual(prose_gate.held_by(root)["skill qa/SKILL.md"], ["judged"])

    def test_a_test_holds_a_skill_file_by_its_whole_id(self):
        """spec: prose 3.7, 2.8"""
        files = {"skills/qa/SKILL.md": "# QA\n", "skills/qa/references/odds.md": "Roll twice.\n",
                 "tests/test_a.py": "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n"
                                    "        \"\"\"%s skill qa/SKILL.md, qa/references/odds.md\"\"\"\n" % LINE}
        root = tree(files)
        self.assertEqual(prose_gate.named_by_tests(root), {"skill qa/SKILL.md": ["tests/test_a.py test_a"],
                                                           "skill qa/references/odds.md": ["tests/test_a.py test_a"]})
        self.assertEqual(prose_gate.unheld(root), [])
        files["tests/test_a.py"] = files["tests/test_a.py"].replace("qa/SKILL.md, qa/references/odds.md", "qa, qa/references")
        self.assertEqual(prose_gate.unheld(tree(files)), [
            "3.7 skill qa/SKILL.md (skills/qa/SKILL.md) is held by no test, check or judgement",
            "3.7 skill qa/references/odds.md (skills/qa/references/odds.md) is held by no test, check or judgement",
            "3.7 tests/test_a.py test_a names skill qa, which is no line",
            "3.7 tests/test_a.py test_a names skill qa/references, which is no line"])
        files["tests/test_a.py"] = files["tests/test_a.py"].replace("qa, qa/references", "qa/SKILL.md/, qa/references/odds.md")
        self.assertEqual(prose_gate.unheld(tree(files)), [
            "3.7 skill qa/SKILL.md (skills/qa/SKILL.md) is held by no test, check or judgement",
            "3.7 tests/test_a.py test_a names skill qa/SKILL.md/, which is no line"])
        files["tests/test_a.py"] = files["tests/test_a.py"].replace("qa/SKILL.md/, qa/references/odds.md", "qa/SKILL.md,qa/references/odds.md")
        self.assertEqual(prose_gate.unheld(tree(files)), [
            "3.7 skill qa/SKILL.md (skills/qa/SKILL.md) is held by no test, check or judgement",
            "3.7 skill qa/references/odds.md (skills/qa/references/odds.md) is held by no test, check or judgement",
            "3.7 tests/test_a.py test_a names skill qa/SKILL.md,qa/references/odds.md, which is no line"])
        files["tests/test_a.py"] = files["tests/test_a.py"].replace("qa/SKILL.md,qa/references/odds.md", "qa/SKILL.md, qa/references/QA+Notes.md.")
        files["skills/qa/references/QA+Notes.md"] = files.pop("skills/qa/references/odds.md")
        self.assertEqual(prose_gate.named_by_tests(tree(files)), {"skill qa/SKILL.md": ["tests/test_a.py test_a"],
                                                                  "skill qa/references/QA+Notes.md": ["tests/test_a.py test_a"]})
        self.assertEqual(prose_gate.unheld(tree(files)), [])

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
                 "\n## 2. Rules\n\n- 2.1 `board/speaker.py` named here is no home.\n")
        files = {"docs/reference/specs/prose.md": homes, "skills/qa/SKILL.md": "# QA\n", "AGENTS.md": "# x\n",
                 "roster.toml": '[roles.qa]\nidentity = "You are QA."\n',
                 "board/messages.py": 'NOTE = "BOARD: the session is over."\n',
                 "board/speaker.py": 'SAY = "The run is over now."\nPATH = "runs/state dir"\nQ = "SELECT id FROM runs WHERE x = 1"\n',
                 "board/context.py": 'def prompt(t):\n    """Builds the prompt for a session."""\n    if not t: raise ValueError("there is no task here")\n'
                                     '    return "# Task %s\\n\\nThe task waits for George." % t\n'}
        self.assertEqual(prose_gate.unhomed(tree(files)), [
            "3.9 board/context.py:4 writes words inline in prompt(); name them in a place section 1 names: '# Task %s\\n\\nThe task waits for George.'",
            "3.9 board/speaker.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output"])
        files["docs/reference/specs/prose.md"] = homes.replace("| 1.8 | Build | `AGENTS.md` | x |\n", "") .replace("`board/messages.py`", "`board/messages.py`, `board/speaker.py`")
        files["board/context.py"] = 'from board import messages\ndef prompt(t):\n    return messages.NOTE % t\n'
        self.assertEqual(prose_gate.unhomed(tree(files)), ["3.9 AGENTS.md hands text to an agent and no row of prose section 1 names it"])
        self.assertEqual(prose_gate.homes(ROOT)["1.10"], {"board/reviews.py"})

    def test_a_new_module_with_words_or_a_builder_writing_even_two_fails(self):
        """spec: prose 3.9, 2.10"""
        homes = "## 1. Homes\n\n| 1.9 | Board | `board/messages.py` | x |\n"
        files = {"docs/reference/specs/prose.md": homes, "board/messages.py": 'NOTE = "BOARD: the session is over."\n',
                 "board/new_prompt.py": 'def build(task):\n    """The prompt."""\n    return "Read the spec and do it: %s" % task\n',
                 "board/shout.py": 'def build():\n    return "Stop."\n',
                 "board/fstring.py": 'def build(task):\n    return f"Read {task} now"\n',
                 "board/joined.py": 'def build(task):\n    return "Read " + task + " now"\n',
                 "board/table.py": 'PROMPTS = {"start": "Read the task first."}\n',
                 "board/quiet.py": 'Q = "SELECT id FROM tasks"\ndef build(t):\n    return {"hookEventName": "PreToolUse", "x": "%s: %s" % (t, t)}\n',
                 "board/hooks.py": 'from board import messages\ndef deny(why):\n    return {"permissionDecision": "deny", "reason": why}\n'
                                   'def stop():\n    if 0: raise ValueError("no run is going")\n    return deny("Stop now.")\n'}
        self.assertEqual(prose_gate.unhomed(tree(files)), [
            "3.9 board/fstring.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output",
            "3.9 board/hooks.py:6 writes words inline in stop(); name them in a place section 1 names: 'Stop now.'",
            "3.9 board/joined.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output",
            "3.9 board/new_prompt.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output",
            "3.9 board/shout.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output",
            "3.9 board/table.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output"])
        files = {"docs/reference/specs/prose.md": homes, "board/session.py": 'def build(task):\n    return f"Read {task} now"\n'}
        self.assertEqual(prose_gate.unhomed(tree(files)), [
            "3.9 board/session.py:2 writes words inline in build(); name them in a place section 1 names: 'Read {} now'"])
        files = {"docs/reference/specs/prose.md": homes,                      # the words that go in where an f-string reads {}
                 "board/session.py": 'def build(task):\n    return f"{task or \'Read the spec first.\'}" + say("Then do it now.")\n'}
        self.assertEqual(prose_gate.unhomed(tree(files)), [
            "3.9 board/session.py:2 writes words inline in build(); name them in a place section 1 names: 'Then do it now.'",
            "3.9 board/session.py:2 writes words inline in build(); name them in a place section 1 names: 'Read the spec first.'"])
        self.assertEqual(prose_gate.unhomed(tree({"docs/reference/specs/prose.md": homes,
                                                  "board/new_prompt.py": 'def build(task):\n    return f"{task or \'Read the spec first.\'}"\n'})),
                         ["3.9 board/new_prompt.py hands text to an agent and no row of prose section 1 names it, nor the gate as a builder or a command's output"])
        files = {"docs/reference/specs/prose.md": homes,                      # a builder's table of prompts, out of any function
                 "board/session.py": 'PROMPTS = {"fallback": "Read the spec first."}\nRUN = ("board *", "bash Tools/ci/x.sh *")\n'
                                     'def build(task):\n    return PROMPTS["fallback"]\n'}
        self.assertEqual(prose_gate.unhomed(tree(files)), [
            "3.9 board/session.py:1 writes words outside a function; name them in a place section 1 names: 'Read the spec first.'"])
        for words, are in (("Stop now.", True), ("Stop.", True), ("BOARD: over", True), ("PreToolUse", False), ("%s: %s", False),
                           ("Bash(board --help)", False), ("SELECT id FROM tasks", False), ("- {result}: {command}", False)):
            self.assertEqual(prose_gate.has_words(words), are, words)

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
        mat = roles["material-art"]                                   # built before its skill: the materials intake writes it
        self.assertEqual((mat["status"], mat["skills"], mat["rules"], roster.runs_as("material-art", roles)), ("built", ["skills/material-art/SKILL.md"], ["materials"], "material-art"))
        self.assertEqual(roster.problems({"x": {"status": "built", "identity": "A role."}}),
                         ["x: a built role names its skill files, or none (skills = []) until its skill is written"])
        self.assertEqual(roster.problems({"x": {"status": "built", "identity": "A role.", "skills": ""}}),
                         ["x: a built role names its skill files, or none (skills = []) until its skill is written"])


class Kinds(StoreCase):
    def test_the_store_holds_the_twelve_kinds_and_no_other(self):
        """spec: prose 2.7"""
        tables = sorted(list(r.values())[0] for r in self.store.all("SHOW TABLES"))
        self.assertEqual(tables, ["balance_entries", "decisions", "events", "findings", "ledger_entries", "pages", "questions", "rules", "runs", "settings", "tasks", "waits"])
