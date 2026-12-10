"""Questions to George. Spec: docs/reference/specs/questions.md."""
import contextlib, io, os
from unittest import mock

from board import cli, context, messages, questions, rules, tasks
from board.store import Refused
from tests.support import StoreCase
from tests.test_rules import RuleCase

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
        self.assertEqual(questions.answer(self.store, q, "Stop at the wall, as PoE2 does.")["task"], self.t)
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


def naming(*ids):
    """The good question, its References line naming these rule records too."""
    return GOOD.replace("References: t-4k2m", "References: t-4k2m, " + ", ".join(ids))


class ProposalsPutToGeorge(RuleCase):
    """A question can put proposals to George, and his answer decides them, so that "accept them" never takes a second
    question (t-3wrh asked three times for one decision)."""

    def setUp(self):
        super().setUp(); self.t = self.task(owner="lighting")

    def propose(self, text, **kw): return rules.propose(self.store, self.t, text, "lighting", why="PoE2's lamps.", **kw)
    def status(self, rid): r = self.row(rid); return r["status"], r["accepted_at"] is not None
    def events(self): return self.store.one("SELECT COUNT(*) AS n FROM events")["n"]

    def test_a_question_puts_only_waiting_proposals_and_every_waiting_one_it_names(self):
        """spec: questions 1.6; line: messages.py PUT_IT_TO_GEORGE; line: questions.py PROPOSALS_RULE"""
        a = self.propose("Candles stay low."); b = self.propose("Lanterns sway."); c = self.propose("Braziers smoke.")
        lt18 = self.rule()                                               # in force: a References line may name it freely
        rules.accept(self.store, c)
        before = self.events()
        for props, body, said in (([a, "r-zzzz"], naming(a), "there is no rule r-zzzz"), ([c], naming(c), c + " is not waiting for George: it is in force"),
                                  ([a], naming(a, b, lt18), "the References line names %s, waiting for George" % b)):
            with self.assertRaises(Refused) as e: questions.ask(self.store, self.t, TITLE, body, props)
            self.assertIn("rule 6: " + said, str(e.exception))
        with self.assertRaises(Refused) as e: questions.ask(self.store, self.t, TITLE, GOOD, ["r-%04d" % n for n in range(200)])
        self.assertIn("too many for one question", str(e.exception))
        self.assertEqual((self.store.all("SELECT id FROM questions"), self.events()), ([], before))    # nothing written
        q = questions.ask(self.store, self.t, TITLE, naming(a, b, lt18), [a + ", " + b, a])    # given once each, or together
        self.assertEqual(self.store.one("SELECT proposals FROM questions WHERE id = %s", q)["proposals"], "%s %s" % (a, b))
        self.assertIsNone(self.store.one("SELECT proposals FROM questions WHERE id = %s", questions.ask(self.store, self.t, TITLE, GOOD))["proposals"])
        code, out, err = self.board("ask", self.t, "--title", TITLE, "--body", naming(b), "--proposal", b)
        self.assertEqual(code, 0, err)
        with mock.patch.dict(os.environ, {"BOARD_RUN": "run-x", "BOARD_TASK": self.t}):            # a session is pointed at the question
            code, out, err = self.board("rule", "accept", a)
        self.assertEqual(code, 1); self.assertIn(messages.PUT_IT_TO_GEORGE, err)
        self.assertIn("--proposal <rule>", messages.FOOTER)                                         # and its first message says how
        code, out, err = self.board("ask", "--rules"); self.assertIn(questions.PROPOSALS_RULE, out)  # as do the question rules

    def test_the_answer_accepts_refuses_or_leaves_each_waiting_proposal_or_writes_nothing(self):
        """spec: questions 2.5; spec: rules 2.3"""
        a = self.propose("Candles stay low."); b = self.propose("Lanterns sway."); c = self.propose("Braziers smoke.")
        self.game_test("LampTests.cs", "// rule: LT33\npublic void LampsCastNoShadow() { }\n")
        d = self.propose("Lamps cast no shadow.", code="LT33", enforced="test:LampsCastNoShadow")
        self.game_test("LampTests.cs", "public void LampsCastNoShadow() { }\n")                  # its test is in its task's work only
        q = questions.ask(self.store, self.t, TITLE, naming(a, b, c, d), [a, b, c, d])
        before = self.events()
        for kw, said in (({}, "accept, refuse or leave each"), ({"accept": [a, b, c]}, "puts %s to you" % d),
                         ({"accept": ["r-zzzz"]}, "r-zzzz is not a proposal %s puts to you" % q), ({"accept": [a], "refuse": [a]}, "given twice"),
                         ({"accept": ["all"], "refuse": ["all"]}, "'all' goes in one of")):
            with self.assertRaises(Refused) as e: questions.answer(self.store, q, "Yes.", **kw)
            self.assertIn(said, str(e.exception))
        self.assertEqual([self.status(r) for r in (a, b, c, d)], [("proposed", False)] * 4)
        self.assertEqual((self.store.one("SELECT state FROM questions WHERE id = %s", q)["state"], self.events()), ("open", before))
        rules.accept(self.store, c)                                      # George accepts one on the Rules page meanwhile
        got = questions.answer(self.store, q, "Accept the lamps, not the lanterns.", accept=[a, d, c], refuse=[b])
        self.assertEqual({k: got[k] for k in ("in force", "on landing", "refused", "left", "decided before")},
                         {"in force": [a], "on landing": [d], "refused": [b], "left": [], "decided before": [c]})
        self.assertEqual([self.status(r) for r in (a, b, c, d)], [("in force", True), ("dropped", False), ("in force", True), ("proposed", True)])
        self.assertEqual(tasks.get(self.store, self.t)["status"], "open")
        e, f = self.propose("Torches flicker."), self.propose("Torches gutter.")
        q2 = questions.ask(self.store, self.t, TITLE, naming(e, f), [e, f])
        code, out, err = self.board("answer", q2, "--text", "The flicker, yes.", "--accept", "all", "--leave", f)
        self.assertEqual(code, 0, err)
        self.assertIn("In force: " + e, out); self.assertIn("Left waiting for you: " + f, out)
        self.assertEqual((self.status(e), self.status(f)), (("in force", True), ("proposed", False)))
        x = self.propose("Embers drift."); rules.accept(self.store, x)                    # decided elsewhere after the answer read it
        wrote = []
        got = rules.decide(self.store, [], [x], "test.answer", self.t, lambda cur, d: wrote.append(1))
        self.assertEqual((got["refused"], got["decided before"], self.status(x), wrote), ([], [x], ("in force", True), [1]))
        u = self.task(owner="lighting")                                  # one that can't come into force: the answer writes nothing
        self.game_test("LampTests.cs", "// rule: LT40\npublic void LampsHum() { }\n")
        g = rules.propose(self.store, u, "Lamps hum.", "lighting", why="w", code="LT40", enforced="test:LampsHum"); h = self.propose("Lamps dim.")
        self.game_test("LampTests.cs", "public void LampsHum() { }\n"); tasks.done(self.store, u, "Nothing to merge.")
        q3 = questions.ask(self.store, self.t, TITLE, naming(g, h), [g, h])
        with self.assertRaises(Refused): questions.answer(self.store, q3, "Both.", accept=[g], refuse=[h])
        self.assertEqual((self.status(g), self.status(h), self.store.one("SELECT state FROM questions WHERE id = %s", q3)["state"]),
                         (("proposed", False), ("proposed", False), "open"))

    def test_a_question_shows_the_words_of_each_proposal_and_how_it_stands(self):
        """spec: questions 2.6; line: messages.py PUT_TO_GEORGE; line: questions.py STANDING_WAITING; line: questions.py STANDING_ON_LANDING"""
        old = self.rule()
        a = self.propose("Candles stay low."); b = self.propose("Wall torches light their foot at twice the player's light.", replaces=old)
        q = questions.ask(self.store, self.t, TITLE, naming(a, b), [a, b])
        code, out, err = self.board("show", q)
        self.assertEqual(code, 0, err)
        for words in ("Candles stay low.", "Wall torches light their foot at twice", "replaces %s: %s" % (old, rules.get(self.store, old)["text"]),
                      questions.STANDING["waiting"]):
            self.assertIn(words, out)
        questions.answer(self.store, q, "The candles only.", accept=[a], refuse=[b])
        text = context.task_text(self.store, tasks.Board(self.store), tasks.get(self.store, self.t), "lighting")
        self.assertIn(messages.PUT_TO_GEORGE, text)
        self.assertIn(messages.PUT_ONE.format(id=a, rule=rules.label(self.row(a)), standing=questions.STANDING["in force"]), text)
        self.assertIn(messages.PUT_ONE.format(id=b, rule=rules.label(self.row(b)), standing=questions.STANDING["dropped"]), text)
        self.assertEqual(questions.standing(dict(self.row(a), status="proposed")), questions.STANDING["on landing"])
        plain = questions.ask(self.store, self.t, TITLE, GOOD); questions.answer(self.store, plain, "Stop.")
        self.assertEqual(context.put_to_george(self.store, self.store.one("SELECT * FROM questions WHERE id = %s", plain)), "")
