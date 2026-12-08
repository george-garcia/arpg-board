"""Questions to George. Spec: docs/reference/specs/questions.md."""
import os

from board import questions, tasks
from board.store import Refused
from tests.support import StoreCase

GOOD = """The problem. The hooked pull moves a monster toward the player, and the design says nothing about what happens
when a wall is in the way. The work on the hook stopped here because either answer changes how the pull is coded.
The choices.
- Stop at the wall: the monster slides to the wall and stays there. You would see hooked monsters pile up at corners.
- Cancel the pull: the hook does nothing if a wall is in the way. You would see some hooks fail with no movement.
Copied from PoE2 or not.
- PoE2: a pulled monster stops at the first blocker and keeps the rest of the pull's time as a short stun.
- Not checked: whether PoE2 shortens that stun by the distance left.
My recommendation. Stop at the wall, because it is what PoE2 does and it keeps the hook useful in corridors, where
most of our fights happen. The pile-up at corners is what players of the genre expect from a pull.
If you change your mind later. The pull's end step would be rewritten, about an hour of work, and one play test.
What waits. The hook's play test and the next monsters step both wait for this answer, nothing else does.
References: t-4k2m, Assets/Game/Core/Combat/Hook.cs"""
TITLE = "What should a hooked pull do when a wall is in the way?"


class Rules(StoreCase):
    def broken(self, title=TITLE, body=GOOD): return questions.broken_rules(title, body)

    def test_a_good_question_passes(self):
        """spec: questions 1.1, 1.2, 1.3, 1.5"""
        self.assertEqual(self.broken(), [])

    def test_the_title_is_one_plain_question(self):
        """spec: questions 1.1"""
        for bad in ("Hook pull and walls", "Stop? Or cancel?", "What about t-4k2m?", "Should Hook.cs stop?"):
            self.assertTrue(any(b.startswith("rule 1") for b in self.broken(title=bad)), bad)

    def test_the_sections_in_order_with_two_choices_and_tags(self):
        """spec: questions 1.2"""
        self.assertIn("rule 2: the section 'What waits' is missing", self.broken(body=GOOD.replace("What waits.", "Blocked:")))
        swapped = GOOD.replace("My recommendation.", "XX").replace("If you change your mind later.", "My recommendation.").replace("XX", "If you change your mind later.")
        self.assertTrue(any("out of order" in b for b in self.broken(body=swapped)))
        one = "\n".join(l for l in GOOD.splitlines() if not l.startswith("- Cancel"))
        self.assertTrue(any("at least two options" in b for b in self.broken(body=one + " " + "word " * 30)))
        untagged = GOOD.replace("- PoE2:", "- It").replace("- Not checked:", "- Unknown")
        self.assertTrue(any("must tag its facts" in b for b in self.broken(body=untagged)))

    def test_ids_paths_and_code_only_on_the_references_line(self):
        """spec: questions 1.3"""
        self.assertTrue(any(b.startswith("rule 3") for b in self.broken(body=GOOD.replace("the hook stopped", "t-4k2m stopped"))))
        self.assertTrue(any(b.startswith("rule 3") for b in self.broken(body=GOOD.replace("the pull is coded", "Hook.cs is coded"))))
        self.assertTrue(any("last line" in b for b in self.broken(body=GOOD + "\nOne more line.")))

    def test_neither_thin_nor_huge(self):
        """spec: questions 1.5"""
        thin = "\n".join(l for l in GOOD.splitlines() if not l.startswith(("most of", "when a wall", "References")))
        self.assertTrue(any("too thin" in b for b in self.broken(body="The problem. Short.\n" + thin[-300:])))
        self.assertTrue(any("too big" in b for b in self.broken(body=GOOD.replace("References:", "word " * 400 + "\nReferences:"))))


class Asking(StoreCase):
    def setUp(self):
        super().setUp(); self.t = tasks.new(self.store, "The hook", "Body.", "gameplay-engineering")

    def stage(self): return tasks.Board(self.store).stage_of(self.t)

    def test_a_question_that_breaks_the_rules_writes_nothing(self):
        """spec: questions 2.1; line: questions.py TEMPLATE"""
        before = self.store.one("SELECT COUNT(*) AS n FROM events")["n"]
        with self.assertRaises(Refused) as r: questions.ask(self.store, self.t, "Walls", "Too short.")
        for part in ("rule 1", "rule 2: the section 'The problem' is missing", "rule 5", "The template"):
            self.assertIn(part, str(r.exception))
        self.assertIn(questions.TEMPLATE, str(r.exception))
        self.assertEqual(self.store.all("SELECT id FROM questions"), [])
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events")["n"], before)
        self.assertEqual(self.stage(), "Ready")

    def test_asking_holds_the_task(self):
        """spec: questions 2.2; spec: store 6.2"""
        q1 = questions.ask(self.store, self.t, TITLE, GOOD)
        self.assertEqual((tasks.get(self.store, self.t)["status"], self.stage()), ("asking", "Asking"))
        with self.assertRaises(Refused): tasks.done(self.store, self.t, "Done.")          # nor may it be done
        q2 = questions.ask(self.store, self.t, "Should the stun be shortened by the distance left?", GOOD)
        questions.answer(self.store, q1, "Stop at the wall.")
        self.assertEqual(self.stage(), "Asking")                                          # one is still open
        questions.answer(self.store, q2, "No.")
        self.assertEqual(self.stage(), "Ready")

    def test_a_question_declares_how_its_session_ends(self):
        """spec: questions 2.2"""
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET status = 'running' WHERE id = %s", (self.t,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES ('run-1', %s, 'work', 'qa', 'autopilot', NOW())", (self.t,))
        os.environ.update(BOARD_RUN="run-1", BOARD_TASK=self.t)
        questions.ask(self.store, None, TITLE, GOOD)
        self.assertEqual(self.store.one("SELECT declared FROM runs")["declared"], "asking")
        self.assertEqual(self.store.one("SELECT asked_by FROM questions")["asked_by"], "run:run-1")

    def test_answering_stores_the_answer_and_starts_nothing(self):
        """spec: questions 2.3"""
        q = questions.ask(self.store, self.t, TITLE, GOOD)
        self.assertEqual(questions.answer(self.store, q, "Stop at the wall, as PoE2 does."), self.t)
        row = questions.of_task(self.store, self.t)[0]
        self.assertEqual((row["state"], row["answer"]), ("answered", "Stop at the wall, as PoE2 does."))
        self.assertEqual(tasks.get(self.store, self.t)["status"], "open")
        self.assertEqual(self.store.all("SELECT id FROM runs"), [])
        self.assertEqual(questions.open_ones(self.store), [])

    def test_an_answer_needs_text_and_comes_once(self):
        """spec: questions 2.4"""
        q = questions.ask(self.store, self.t, TITLE, GOOD)
        with self.assertRaises(Refused): questions.answer(self.store, q, " ")
        questions.answer(self.store, q, "Stop.")
        with self.assertRaises(Refused): questions.answer(self.store, q, "Cancel.")
        with self.assertRaises(Refused): questions.answer(self.store, "q-zzzz", "Hello.")
