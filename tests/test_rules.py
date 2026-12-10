"""Rule records: what a rule is, who changes it, how it reaches sessions, reviews and the game, and the check that
holds rules and tests together. Spec: docs/reference/specs/rules.md."""
import json, os

from board import export, landing, records, reviews, rulecheck, rules, tasks
from board.store import Refused
from tests.support import RunnerCase, sh

DONE = "board done --outcome 'The lamps are in.'"
LT18 = dict(text="A wall torch lights its foot at about 2.0 times the player's light", area="lighting", why="Read from PoE2's wall torch file.",
            code="LT18", section="Small flames and lamps", enforced="test:WallTorchesStayInTheirBand")


class RuleCase(RunnerCase):
    def setUp(self):
        super().setUp()                                     # the game's main holds LT18's test, naming the rule (rules 6.2)
        self.game_test("WallTorchTests.cs", "// rule: LT18\npublic void WallTorchesStayInTheirBand() { }\n")

    def game_test(self, name, text):
        """A test file on the game's main, where a rule put in force at once must find its test."""
        sh(self.game, "git pull -q --ff-only origin main")                                  # a batch may have landed meanwhile
        os.makedirs(os.path.join(self.game, "Assets", "Tests", "Lighting"), exist_ok=True)
        with open(os.path.join(self.game, "Assets", "Tests", "Lighting", name), "w") as f: f.write(text)
        sh(self.game, "git add -A && git commit -qm tests && git push -q origin main")

    def rule(self, **over): return rules.add(self.store, **dict(LT18, **over))
    def row(self, rid): return self.store.one("SELECT * FROM rules WHERE id = %s", rid)
    def answers(self, *a):
        with open(os.environ["FAKE_REVIEWS"], "w") as f: json.dump(list(a), f)


class WhatARuleIs(RuleCase):
    def test_a_rule_has_a_known_area_its_text_and_why_or_its_decision(self):
        """spec: rules 1.1"""
        rid = self.rule()
        r = self.row(rid)
        self.assertEqual((r["area"], r["code"], r["section"], r["status"], r["enforced_kind"], r["enforced_name"]),
                         ("lighting", "LT18", "Small flames and lamps", "in force", "test", "WallTorchesStayInTheirBand"))
        for bad, said in ((dict(area="lightning"), "is not a rule area"), (dict(why=None), "says why it holds"), (dict(text=" "), "text"),
                          (dict(code="lt-18"), "a rule's code is"), (dict(enforced="unit:x"), "test:<test name>"), (dict(enforced="test:"), "names it"),
                          (dict(applies_to="wizard"), "not a role")):
            with self.assertRaises(Refused) as e: self.rule(**dict(bad, code=bad.get("code", "LT19")))
            self.assertIn(said, str(e.exception), bad)
        d = records.decide(self.store, "Copy first", "We copy PoE2.")
        self.assertEqual(self.row(rules.add(self.store, "Copy PoE2 before tuning.", decision_id=d))["area"], "direction")
        self.assertEqual(self.row(self.rule(code="LT20", enforced="judged"))["enforced_name"], None)
        self.assertIn("direction", rules.areas()); self.assertIn("lighting", rules.areas())

    def test_an_areas_page_is_a_view_of_its_rules_in_sections(self):
        """spec: rules 1.2; line: export.py HEADER"""
        self.rule(); self.rule(code="LT02", section="The key", text="One key per zone: the area's sun.", enforced="judged")
        self.rule(area="direction", code=None, section=None, text="Copy PoE2 before tuning.", enforced=None)
        files = export.pages(self.store)
        self.assertEqual(sorted(files), ["Docs/Rules/README.md", "Docs/Rules/direction.md", "Docs/Rules/lighting.md"])
        page = files["Docs/Rules/lighting.md"]
        self.assertTrue(page.startswith(export.HEADER))
        self.assertLess(page.index("## Small flames and lamps"), page.index("## The key"))
        self.assertIn("**LT18.** A wall torch lights its foot at about 2.0 times the player's light", page)
        self.assertIn("Enforced by: test \x60WallTorchesStayInTheirBand\x60.", page); self.assertIn("Enforced by: judged in review.", page)
        self.assertIn("- [lighting](lighting.md): 2 rules", files["Docs/Rules/README.md"])


class WhoChangesARule(RuleCase):
    def test_georges_rule_is_in_force_at_once_and_retires_what_it_replaces(self):
        """spec: rules 2.1"""
        old = self.rule(text="A wall torch lights its foot at about the player's light")
        new = self.rule(replaces=old)
        self.assertEqual((self.row(old)["status"], self.row(new)["status"]), ("retired", "in force"))
        self.assertEqual([r["id"] for r in rules.in_force(self.store, area="lighting")], [new])
        newer = self.rule(text="2.0 times, read again")                               # the same code, no --replaces: the old one goes too
        self.assertEqual((self.row(new)["status"], self.row(newer)["status"]), ("retired", "in force"))
        with self.assertRaises(Refused): self.rule(replaces=old)                     # only a rule in force can be replaced

    def test_a_session_changes_its_own_areas_rules_at_once_and_proposes_anything_else(self):
        """spec: rules 2.2"""
        old = self.rule(text="A wall torch lights its foot at about the player's light")
        self.rule(area="combat", code="CB01", section=None, text="A hit rolls once.", enforced=None)
        t = self.task("Light the culverts", owner="lighting")
        out = self.run_task(t, [
            {"sh": "board rule add --area lighting --code LT18 --replaces %s --text 'About 2.0 times the player.' --why 'Client, read again.' --enforced judged" % old},
            {"sh": "board rule add --area lighting --code LT31 --text 'A brazier is a pool.' --why 'PoE2 braziers.'"},
            {"sh": "board rule retire LT31"},
            {"sh": "board rule add --area combat --text 'Mine.' --why 'Because.'"}, {"sh": "board rule retire CB01"},
            {"sh": "board rule add --text 'Copy less.' --why 'Because.'"},
            {"sh": "board rule propose --area combat --code CB02 --text 'A crit rolls once.' --why 'PoE2.'"},
            {"sh": "board rule accept --task " + t}, {"sh": DONE}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [0, 0, 0, 1, 1, 1, 0, 1, 0])
        self.assertIn("lighting's sessions change the rules of lighting directly; a combat rule is another role's. Use board rule propose", log[3]["out"])
        self.assertIn("a direction rule is George's", log[5]["out"]); self.assertIn("accepting a proposal is George's", log[7]["out"])
        live = {r["code"]: r for r in rules.in_force(self.store)}
        self.assertEqual((live["LT18"]["text"], live["LT18"]["task_id"]), ("About 2.0 times the player.", t))
        self.assertNotIn("LT31", live); self.assertEqual(self.row(old)["status"], "retired"); self.assertIn("CB01", live)
        self.assertEqual([(r["code"], r["task_id"]) for r in rules.proposals(self.store)], [("CB02", t)])
        ev = self.store.one("SELECT actor, task_id FROM events WHERE kind = 'rule.add' AND task_id = %s ORDER BY id LIMIT 1", t)
        self.assertEqual(ev["actor"], "run:" + out["run"])

    def test_george_accepts_one_proposal_or_all_of_a_tasks(self):
        """spec: rules 2.3"""
        t = self.task(); a = rules.propose(self.store, t, "One.", "lighting", why="w"); b = rules.propose(self.store, t, "Two.", "lighting", why="w")
        rules.accept(self.store, a); self.assertEqual((self.row(a)["status"], self.row(b)["status"]), ("in force", "proposed"))
        self.assertEqual(rules.accept(self.store, task_id=t), [b]); self.assertEqual(self.row(b)["status"], "in force")
        with self.assertRaises(Refused): rules.accept(self.store, task_id=t)          # nothing left to accept
        with self.assertRaises(Refused): rules.propose(self.store, tasks.done(self.store, t, "Done.") and t, "Three.", "lighting", why="w")

    def test_a_retired_rule_is_out_of_force_and_cant_be_retired_twice_and_its_history_is_kept(self):
        """spec: rules 2.4"""
        rid = self.rule()
        self.game_test("WallTorchTests.cs", "public void WallTorchesStayInTheirBand() { }\n")     # its test names it no more
        rules.retire(self.store, rid)
        self.assertEqual(rules.in_force(self.store), [])
        with self.assertRaises(Refused): rules.retire(self.store, rid)
        h = rules.history(self.store, rid)
        self.assertEqual([x["status"] for x in h][-1], "retired"); self.assertIn("in force", [x["status"] for x in h])


class WhenATaskLands(RuleCase):
    def pushed(self, t, propose=True):
        steps = []
        if propose: steps.append({"sh": "board rule propose --area lighting --code LT18 --text 'Read again: 2.0.' --why 'Client.' --enforced judged"})
        self.run_task(t, steps + [{"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])

    def prs(self, t, **change):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        prs[self.store.one("SELECT branch FROM tasks WHERE id = %s", t)["branch"]].update(change)
        with open(path, "w") as f: json.dump(prs, f)

    def test_a_tasks_proposals_come_into_force_when_its_pull_request_lands(self):
        """spec: rules 3.1"""
        old = self.rule(); t = self.task("Light the culverts", owner="lighting"); self.pushed(t)
        self.prs(t, state="MERGED"); landing.land(self.store)
        live = rules.in_force(self.store, area="lighting")
        self.assertEqual([(r["text"], r["task_id"]) for r in live], [("Read again: 2.0.", t)]); self.assertEqual(self.row(old)["status"], "retired")

    def test_a_pull_request_closed_unmerged_drops_its_proposals(self):
        """spec: rules 3.2"""
        t = self.task(owner="lighting"); self.pushed(t); self.prs(t, state="CLOSED"); landing.land(self.store)
        self.assertEqual(self.store.one("SELECT status FROM rules")["status"], "dropped"); self.assertEqual(rules.proposals(self.store), [])

    def test_a_task_that_ends_with_nothing_to_merge_leaves_its_proposals_for_george(self):
        """spec: rules 3.3"""
        t = self.task(owner="lighting")
        self.run_task(t, [{"sh": "board rule propose --area lighting --text 'A rule.' --why 'w'"}, {"sh": DONE}])
        self.assertEqual(tasks.get(self.store, t)["status"], "closed"); self.assertEqual(len(rules.proposals(self.store)), 1)


class InTheGame(RuleCase):
    def batch_files(self):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        b = [p for p in prs.values() if p["branch"].startswith("batch/")][-1]
        return b, sh(self.origin, "git ls-tree -r --name-only %s -- Docs/Rules" % b["branch"]).split()

    def green(self):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        [p for p in prs.values() if p["branch"].startswith("batch/")][-1]["statusCheckRollup"] = [{"name": "Core rules (.NET)", "conclusion": "SUCCESS"}, {"name": "All suites (Unity EditMode and PlayMode)", "conclusion": "SUCCESS"}]
        with open(path, "w") as f: json.dump(prs, f)

    def test_a_batch_carries_the_rules_pages_with_its_own_proposals(self):
        """spec: rules 4.1"""
        self.rule()
        landing.land(self.store); self.green()                     # George's own rule reaches main alone first (reviews 3.17)
        self.assertIn("landed", " ".join(landing.land(self.store)))
        t = self.task("Light the culverts", owner="lighting")
        self.run_task(t, [{"sh": "board rule propose --area lighting --code LT30 --text 'Candles stay under the player.' --why 'w' --enforced judged"},
                          {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in did), did)
        pr, files = self.batch_files()
        self.assertEqual(files, ["Docs/Rules/README.md", "Docs/Rules/lighting.md"])
        page = sh(self.origin, "git show %s:Docs/Rules/lighting.md" % pr["branch"])
        self.assertIn("**LT18.**", page); self.assertIn("**LT30.** Candles stay under the player.", page)       # in force, and its own proposal
        self.assertEqual(sh(self.origin, "git log -1 --format=%s " + pr["branch"]), "Generated by the board: the rules pages, from its rule records")
        self.assertEqual(rules.proposals(self.store)[0]["status"], "proposed")                                  # in force only once it lands

    def test_rules_reach_the_game_alone_when_no_pull_request_waits_and_a_page_with_no_rules_goes(self):
        """spec: rules 4.2"""
        rid = self.rule()
        did = landing.land(self.store)
        self.assertIn("started with the rules pages alone", " ".join(did))
        pr, files = self.batch_files(); self.assertIn("Docs/Rules/lighting.md", files)
        self.assertEqual(pr["title"], "The rules pages, from the board's rule records")
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")) as f: prs = json.load(f)
        prs[pr["branch"]]["statusCheckRollup"] = [{"name": "Core rules (.NET)", "conclusion": "SUCCESS"}, {"name": "All suites (Unity EditMode and PlayMode)", "conclusion": "SUCCESS"}]
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "prs.json"), "w") as f: json.dump(prs, f)
        self.assertIn("landed", landing.land(self.store)[0])
        self.assertIn("Docs/Rules/lighting.md", sh(self.origin, "git ls-tree -r --name-only main"))
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])                         # nothing changed: no batch
        self.game_test("WallTorchTests.cs", "public void WallTorchesStayInTheirBand() { }\n")
        rules.retire(self.store, rid); self.rule(area="direction", code=None, section=None, text="Copy PoE2 first.", enforced=None)
        landing.land(self.store); pr, files = self.batch_files()
        self.assertEqual(files, ["Docs/Rules/README.md", "Docs/Rules/direction.md"])                          # lighting's page is gone


class SessionsAndReviews(RuleCase):
    def test_a_sessions_first_message_holds_its_roles_rules_and_georges_direction(self):
        """spec: rules 5.1"""
        self.rule(); self.rule(area="direction", code=None, section=None, text="Copy PoE2 first.", enforced=None)
        self.rule(area="combat", code="CB01", section=None, text="A hit rolls once.", enforced=None)
        out = self.run_task(self.task("Light it", owner="lighting"), [{"sh": DONE}])
        said = self.fake(out)["stdin"]
        self.assertIn("lighting:\n- LT18. A wall torch lights its foot", said); self.assertIn("direction:\n- Copy PoE2 first.", said)
        self.assertNotIn("A hit rolls once", said)

    def test_the_reviewer_is_given_the_rules_and_the_tasks_own_proposals(self):
        """spec: rules 5.2; line: reviews.py KEEP"""
        self.rule(); t = self.task("Light it", owner="lighting")
        self.run_task(t, [{"sh": "board rule propose --area lighting --code LT30 --text 'Candles under the player.' --why 'w'"},
                          {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        with open(os.environ["FAKE_REVIEWS"] + ".asked") as f: said = json.load(f)[0]["prompt"]
        self.assertIn("## The rules this work must keep", said); self.assertIn("LT18.", said); self.assertIn("LT30. Candles under the player.", said)


class TheCheck(RuleCase):
    def test_a_rule_and_the_tests_it_names_are_held_together(self):
        """spec: rules 6.1"""
        self.game_test("LightTests.cs", "// rule: LT19\npublic void CandlesStayUnderThePlayer() { }\n// rule: LT20\npublic void LightsHaveNoShadowMap() { }\n")
        self.rule(); self.rule(code="LT19", enforced="test:CandlesStayUnderThePlayer"); self.rule(code="LT20", enforced="test:LightsHaveNoShadowMap")
        cs = os.path.join(self.game, "Assets", "Tests", "Lighting", "LightTests.cs")          # then the tests drift, as a later change may leave them
        with open(cs, "w") as f: f.write("public void LightsHaveNoShadowMap() { }\n// rule: LT99\n")
        with open(os.path.join(self.game, "Assets", "Tests", "Lighting", "OtherTests.cs"), "w") as f: f.write("// rule: LT20\npublic void SomethingElse() { }\n")
        problems = rulecheck.check(self.store, self.game)
        self.assertEqual(problems, ["LT19 says it is enforced by the test CandlesStayUnderThePlayer, which no test file in the repo defines",
                                    "LT20's test LightsHaveNoShadowMap exists but its file doesn't name the rule (rule: LT20)",
                                    "Assets/Tests/Lighting/LightTests.cs names rule LT99, which is not in force"])

    def test_a_rule_a_test_enforces_is_refused_until_the_test_holds_it_and_kept_while_a_test_names_it(self):
        """spec: rules 6.2"""
        for over, said in ((dict(code=None), "has a code (--code)"),
                           (dict(code="LT19", enforced="test:CandlesStayUnderThePlayer"), "no test file in the game's main defines the test CandlesStayUnderThePlayer"),
                           (dict(code="LT19"), "defines WallTorchesStayInTheirBand but doesn't name the rule: put rule: LT19 in it first")):
            with self.assertRaises(Refused) as e: self.rule(**over)
            self.assertIn(said, str(e.exception), over)
        self.game_test("CandleTests.cs", "public void CandlesStayUnderThePlayer() { }\n")        # on George's own checkout only: not enough
        os.makedirs(os.path.join(self.game, "Assets", "Tests", "Lighting"), exist_ok=True)
        with open(os.path.join(self.game, "Assets", "Tests", "Lighting", "CandleTests.cs"), "w") as f: f.write("// rule: LT19\npublic void CandlesStayUnderThePlayer() { }\n")
        with self.assertRaises(Refused): self.rule(code="LT19", enforced="test:CandlesStayUnderThePlayer")
        sh(self.game, "git add -A && git commit -qm marker && git push -q origin main")       # once it is on main, it holds
        lt19 = self.rule(code="LT19", enforced="test:CandlesStayUnderThePlayer")
        t = self.task("Light the candles", owner="lighting")                                 # a session's proposal: its own workspace
        out = self.run_task(t, [{"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                                {"sh": "printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                                {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"}])
        said = self.shell_log(out)
        self.assertEqual([said[0]["code"], said[2]["code"]], [1, 0]); self.assertIn("no test file in this session's workspace defines", said[0]["out"])
        with self.assertRaises(Refused) as e: rules.retire(self.store, lt19)                  # its test still names it
        self.assertIn("a test on the game's main still names rule LT19", str(e.exception))
        with self.assertRaises(Refused): self.rule(code="LT40", enforced="judged", replaces=lt19)     # nor replaced under another code
        self.game_test("CandleTests.cs", "public void CandlesStayUnderThePlayer() { }\n")
        rules.retire(self.store, lt19); self.assertEqual(self.row(lt19)["status"], "retired")
