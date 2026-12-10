"""Rule records: what a rule is, who changes it, how it reaches sessions, reviews and the game, and the check that
holds rules and tests together. Spec: docs/reference/specs/rules.md."""
import contextlib, io, json, os

from board import cli, export, landing, records, reviews, rulecheck, rules, tasks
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
    def board(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()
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

    def test_a_sessions_rule_in_any_area_is_a_proposal_until_george_accepts_it(self):
        """spec: rules 2.2"""
        old = self.rule(text="A wall torch lights its foot at about the player's light")
        self.rule(area="combat", code="CB01", section=None, text="A hit rolls once.", enforced=None)
        self.rule(code="LT31", text="A brazier is a pool.", enforced="judged")
        d = records.decide(self.store, "Torches", "Torches light their foot at twice the player.")
        t = self.task("Light the culverts", owner="lighting")
        out = self.run_task(t, [
            {"sh": "board rule add --area lighting --code LT18 --replaces %s --text 'About 2.0 times the player.' --why 'Client, read again.' --enforced judged" % old},
            {"sh": "board rule propose --area lighting --code LT18 --replaces %s --text 'About 2.0 times the player.' --why 'Client, read again.' --enforced judged" % old},
            {"sh": "board rule propose --area combat --code CB02 --text 'A crit rolls once.' --why 'PoE2.'"},
            {"sh": "board rule propose --text 'Copy less.' --decision %s" % d},
            {"sh": "board rule retire LT31"}, {"sh": "board rule retire CB01"},
            {"sh": "board rule accept --task " + t}, {"sh": "board rule refuse CB02"}, {"sh": DONE}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [1, 0, 0, 0, 0, 1, 1, 1, 0])
        self.assertIn("in force only once George accepts its words: board rule propose", log[0]["out"])
        self.assertIn("a combat rule is another role's", log[5]["out"])
        self.assertIn("accepting or refusing a proposal is George's", log[6]["out"]); self.assertIn("accepting or refusing a proposal is George's", log[7]["out"])
        live = {r["code"]: r for r in rules.in_force(self.store)}
        self.assertEqual(live["LT18"]["id"], old); self.assertNotIn("LT31", live); self.assertIn("CB01", live)   # its own area's retire is at once
        self.assertEqual(sorted((r["code"] or "", r["area"], r["task_id"], r["decision_id"]) for r in rules.proposals(self.store)),
                         [("", "direction", t, d), ("CB02", "combat", t, None), ("LT18", "lighting", t, None)])   # every area: a proposal
        ev = self.store.one("SELECT actor, task_id FROM events WHERE kind = 'rule.propose' AND task_id = %s ORDER BY id LIMIT 1", t)
        self.assertEqual(ev["actor"], "run:" + out["run"])

    def test_george_accepts_a_proposal_as_written_or_reworded_or_all_of_a_tasks_or_refuses_one(self):
        """spec: rules 2.3"""
        t = self.task(); a = rules.propose(self.store, t, "One.", "lighting", why="w"); b = rules.propose(self.store, t, "Two.", "lighting", why="w")
        c = rules.propose(self.store, t, "Three.", "lighting", why="w"); x = rules.propose(self.store, t, "Not this.", "lighting", why="w")
        rules.refuse(self.store, x); self.assertEqual(self.row(x)["status"], "dropped")
        with self.assertRaises(Refused): rules.accept(self.store, x)                                  # refused: gone for good
        self.assertEqual(rules.accept(self.store, a), {"in force": [a], "on landing": []})            # judged: in force at once, its task open or not
        self.assertEqual((self.row(a)["status"], self.row(b)["status"]), ("in force", "proposed"))
        with self.assertRaises(Refused): rules.accept(self.store, a)                                  # in force: no longer a proposal
        with self.assertRaises(Refused): rules.accept(self.store, task_id=t, text="Words.")            # rewording is one at a time
        self.assertEqual(rules.accept(self.store, b, text="Two, in George's words."), {"in force": [b], "on landing": []})
        self.assertEqual(rules.accept(self.store, task_id=t), {"in force": [c], "on landing": []})    # every one still waiting
        with self.assertRaises(Refused): rules.accept(self.store, task_id=t)                          # nothing left to accept
        self.assertEqual([(self.row(r)["status"], self.row(r)["text"]) for r in (a, b, c)],
                         [("in force", "One."), ("in force", "Two, in George's words."), ("in force", "Three.")])
        with self.store.change("test.closed_unmerged") as (cur, _): rules.dropped(self.store, cur, [t])   # its pull request closed unmerged
        self.assertEqual([self.row(r)["status"] for r in (a, b, c)], ["in force"] * 3)                    # what George accepted stays in force
        self.game_test("LampTests.cs", "// rule: LT33\npublic void LampsCastNoShadow() { }\n")
        v = self.task(); held = rules.propose(self.store, v, "Six.", "lighting", why="w", code="LT33", enforced="test:LampsCastNoShadow")
        self.game_test("LampTests.cs", "public void LampsCastNoShadow() { }\n")                     # its test is in its task's work, not on main
        self.assertEqual(rules.accept(self.store, held), {"in force": [], "on landing": [held]})       # so it waits for its task to land
        self.assertEqual(self.row(held)["status"], "proposed"); self.assertIsNotNone(self.row(held)["accepted_at"])
        with self.assertRaises(Refused) as e: rules.accept(self.store, held)
        self.assertIn("accepted already", str(e.exception))
        self.assertEqual(rules.accept(self.store, held, text="Six, reworded."), {"in force": [], "on landing": [held]})
        tasks.done(self.store, t, "Done.")
        with self.assertRaises(Refused): rules.propose(self.store, t, "Four.", "lighting", why="w")
        u = self.task(); late = rules.propose(self.store, u, "Five.", "lighting", why="w"); tasks.done(self.store, u, "Nothing to merge.")
        self.assertEqual(rules.accept(self.store, late, text="Five, reworded."), {"in force": [late], "on landing": []})   # its task closed: at once
        self.assertEqual((self.row(late)["status"], self.row(late)["text"]), ("in force", "Five, reworded."))
        self.assertIn("Five.", [h["text"] for h in rules.history(self.store, late)])                  # the words it was proposed in are kept

    def test_a_retired_rule_is_out_of_force_and_cant_be_retired_twice_and_its_history_is_kept(self):
        """spec: rules 2.4; line: rules.py STATUSES"""
        rid = self.rule()
        self.game_test("WallTorchTests.cs", "public void WallTorchesStayInTheirBand() { }\n")     # its test names it no more
        rules.retire(self.store, rid)
        self.assertEqual(rules.in_force(self.store), [])
        with self.assertRaises(Refused): rules.retire(self.store, rid)
        h = rules.history(self.store, rid)
        self.assertEqual([x["status"] for x in h][-1], "retired"); self.assertIn("in force", [x["status"] for x in h])
        self.assertEqual(rules.STATUSES, ("proposed", "in force", "retired", "dropped"))           # the statuses the store takes, and no other
        with self.assertRaises(Exception), self.store.change("test") as (cur, _): cur.execute("UPDATE rules SET status = 'gone' WHERE id = %s", (rid,))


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

    def test_a_tasks_accepted_proposals_come_into_force_when_its_pull_request_lands_and_the_rest_wait(self):
        """spec: rules 3.1"""
        old = self.rule(); t = self.task("Light the culverts", owner="lighting"); self.pushed(t)
        self.prs(t, state="MERGED"); landing.land(self.store)
        self.assertEqual(tasks.get(self.store, t)["status"], "closed")
        self.assertEqual([r["id"] for r in rules.in_force(self.store, area="lighting")], [old])            # landing is not acceptance
        p = rules.proposals(self.store, [t])[0]; self.assertEqual(p["status"], "proposed")
        self.assertEqual(rules.accept(self.store, p["id"], text="Read again: 2.0 times."), {"in force": [p["id"]], "on landing": []})
        live = rules.in_force(self.store, area="lighting")
        self.assertEqual([(r["text"], r["task_id"]) for r in live], [("Read again: 2.0 times.", t)]); self.assertEqual(self.row(old)["status"], "retired")
        u = self.task("Light the crypt", owner="lighting")
        self.run_task(u, [{"sh": "printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                          {"sh": "git add -A && git commit -qm lamps && board check -- true"}, {"sh": DONE}])
        q = rules.proposals(self.store, [u])[0]["id"]                                                       # its test is on its branch only
        self.assertEqual(rules.accept(self.store, q), {"in force": [], "on landing": [q]}); self.assertEqual(self.row(q)["status"], "proposed")
        self.by_hand(u); landing.land(self.store)
        self.assertEqual(self.row(q)["status"], "in force"); self.assertEqual(self.row(p["id"])["status"], "in force")

    def by_hand(self, t):
        """George merges the task's pull request himself: main moves to its branch, outside any batch."""
        sh(self.origin, "git update-ref refs/heads/main refs/heads/%s" % self.store.one("SELECT branch FROM tasks WHERE id = %s", t)["branch"])
        self.prs(t, state="MERGED")

    def test_a_pull_request_merged_by_hand_brings_in_only_the_rules_main_holds_and_the_rest_go_back_to_george(self):
        """spec: rules 3.1; line: rules.py BUSY"""
        from board import page
        u = self.task("Light the crypt", owner="lighting")
        self.run_task(u, [{"sh": "printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                          {"sh": "board rule propose --area lighting --code LT32 --text 'Lanterns sway.' --why w --enforced judged"},
                          {"sh": "git add -A && git commit -qm lamps && board check -- true"}, {"sh": DONE}])
        lt31, lt32 = [r["id"] for r in sorted(rules.proposals(self.store, [u]), key=lambda r: r["code"])]
        self.assertEqual(rules.accept(self.store, lt31), {"in force": [], "on landing": [lt31]})              # its test is on its branch only
        work = self.store.one("SELECT branch FROM tasks WHERE id = %s", u)["branch"]
        sh(self.origin, "git update-ref refs/heads/%s $(git commit-tree 'main^{tree}' -p %s -m unlamp)" % (work, work))   # the test is gone before the merge
        self.by_hand(u); landing.land(self.store)
        self.assertEqual(tasks.get(self.store, u)["status"], "closed")
        row = self.row(lt31); self.assertEqual((row["status"], row["accepted_at"]), ("proposed", None))        # not in force: George's again
        shown = {r["id"]: r for r in page.rules_view(self.store)["proposals"]}
        self.assertIn("no test file in the game's main defines the test LampsCastNoShadow", shown[lt31]["returned"])
        self.assertIsNone(shown[lt32]["returned"])
        with self.assertRaises(Refused): rules.accept(self.store, lt31)                                      # nor can it be, while main lacks it
        from board import locks
        v = self.task("Light the vault", owner="lighting")
        self.run_task(v, [{"sh": "printf '// rule: LT33\\npublic void VaultsStayDark() { }\\n' > Assets/Tests/Lighting/VaultTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT33 --text 'Vaults stay dark.' --why w --enforced test:VaultsStayDark"},
                          {"sh": "git add -A && git commit -qm vault && board check -- true"}, {"sh": DONE}])
        lt33 = rules.proposals(self.store, [v])[0]["id"]; rules.accept(self.store, lt33)
        self.by_hand(v); held = locks.take(rules.LOCK, what="refusing a rule"); was = rules.LOCK_WAIT
        try: rules.LOCK_WAIT = 0.1; landing.land(self.store)                                                 # it can't be checked: not brought in unseen
        finally: rules.LOCK_WAIT = was; held.release()
        self.assertEqual((self.row(lt33)["status"], self.row(lt33)["accepted_at"]), ("proposed", None))
        self.assertEqual({r["id"]: r for r in page.rules_view(self.store)["proposals"]}[lt33]["returned"], rules.BUSY)

    def test_a_review_fixs_proposal_goes_with_the_branch_only_if_its_work_went_in(self):
        """spec: rules 3.1; spec: rules 4.1"""
        t = self.task("Light the lamps", owner="lighting"); self.pushed(t, propose=False)
        first = {"summary": "s", "findings": [{"severity": "P1", "title": "Lamps", "detail": "d", "file": "x.txt", "line": 1}], "earlier": []}
        self.answers(first); reviews.review(self.store, t)
        fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t)["id"]
        finding = self.store.one("SELECT id FROM findings WHERE task_id = %s", t)["id"]
        self.run_task(fix, [{"sh": "mkdir -p Assets/Tests/Lighting && printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                            {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                            {"sh": "git add -A && git commit -qm lamps && board check -- true"},
                            {"sh": "board done --outcome Fixed. --answer '%s fixed'" % finding}])
        lt31 = rules.proposals(self.store, [fix])[0]["id"]; rules.accept(self.store, lt31)
        left = self.task("A fix the merge left out", owner="lighting")                                 # closed as not done, its test never on the branch
        bare = rules.propose(self.store, left, "Torches flicker.", "lighting", why="w", code="LT34", enforced="judged")
        self.game_test("TorchTests.cs", "// rule: LT35\npublic void TorchesSmoke() { }\n")       # its test was written, but never reached the branch
        sneak = rules.propose(self.store, left, "Torches smoke.", "lighting", why="w", code="LT35", enforced="test:TorchesSmoke")
        self.game_test("TorchTests.cs", "public void TorchesSmoke() { }\n")
        self.assertEqual(rules.accept(self.store, sneak)["on landing"], [sneak])                         # its test is in its work only: waits for it
        with self.store.change("test.closed_not_done") as (cur, _):
            cur.execute("UPDATE tasks SET origin = 'review', parent_id = %s, status = 'closed', outcome = %s WHERE id = %s", (t, landing.NOT_DONE + "never pushed.", left))
        self.answers(first, {"summary": "s", "findings": [], "earlier": [{"id": finding, "state": "resolved"}]}); reviews.review(self.store, t)
        did = landing.land(self.store)                                                                   # LT35 waits for George, but its test is on no branch
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in did), did)
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        b = [p for p in prs.values() if p["branch"].startswith("batch/")][-1]
        page = sh(self.origin, "git show %s:Docs/Rules/lighting.md" % b["branch"])
        self.assertIn("**LT31.** Lamps cast no shadow.", page); self.assertNotIn("LT35", page)          # the fix it carries, not the one left out
        prs[b["branch"]]["statusCheckRollup"] = [{"name": "Core rules (.NET)", "conclusion": "SUCCESS"}, {"name": "All suites (Unity EditMode and PlayMode)", "conclusion": "SUCCESS"}]
        with open(path, "w") as f: json.dump(prs, f)
        landing.land(self.store); landing.land(self.store)
        self.assertEqual(tasks.get(self.store, t)["status"], "closed")
        self.assertEqual([self.row(x)["status"] for x in (lt31, bare, sneak)], ["in force", "dropped", "dropped"])

    def test_a_pull_request_closed_unmerged_drops_its_proposals(self):
        """spec: rules 3.2"""
        t = self.task(owner="lighting"); self.pushed(t)
        kept = rules.propose(self.store, t, "Accepted while open.", "lighting", why="w", enforced="judged"); rules.accept(self.store, kept)
        self.prs(t, state="CLOSED"); landing.land(self.store)
        self.assertEqual(rules.proposals(self.store), []); self.assertEqual(self.store.one("SELECT status FROM rules WHERE code = 'LT18'")["status"], "dropped")
        self.assertEqual(self.row(kept)["status"], "in force")                                                    # George's acceptance put it in force: it stays

    def test_a_task_that_ends_with_nothing_to_merge_leaves_its_proposals_for_george(self):
        """spec: rules 3.3"""
        t = self.task(owner="lighting")
        self.run_task(t, [{"sh": "board rule propose --area lighting --text 'A rule.' --why 'w'"}, {"sh": DONE}])
        self.assertEqual(tasks.get(self.store, t)["status"], "closed"); self.assertEqual(len(rules.proposals(self.store)), 1)
        first = rules.proposals(self.store)[0]["id"]; self.assertEqual(rules.accept(self.store, first)["in force"], [first])     # George's, later: at once

        def waiting(code, test):                   # a proposal of an open task whose test is in its work, not on main, that George accepts
            u = self.task(owner="lighting")
            self.game_test(test + ".cs", "// rule: %s\npublic void %s() { }\n" % (code, test))
            p = rules.propose(self.store, u, "Lamps of %s." % code, "lighting", why="w", code=code, enforced="test:" + test)
            self.game_test(test + ".cs", "public void %s() { }\n" % test)
            self.assertEqual(rules.accept(self.store, p, text="Lamps of %s, reworded." % code)["on landing"], [p])
            return u, p
        u, p = waiting("LT40", "LampsGlow")
        self.game_test("LampsGlow.cs", "// rule: LT40\npublic void LampsGlow() { }\n")              # its test reached main some other way
        self.run_task(u, [{"sh": DONE}])                                                                       # the runner closes it: nothing to merge
        self.assertEqual((self.row(p)["status"], self.row(p)["text"]), ("in force", "Lamps of LT40, reworded."))
        u, p = waiting("LT41", "LampsHum"); tasks.done(self.store, u, "Nothing to merge.")                   # its test is on main no more
        self.assertEqual((self.row(p)["status"], self.row(p)["accepted_at"]), ("proposed", None))                # so it waits for George again
        with self.assertRaises(Refused) as e: rules.accept(self.store, p)
        self.assertIn("defines LampsHum but doesn't name the rule: put rule: LT41 in it first", str(e.exception))
        u, p = waiting("LT42", "LampsDim")                                                                    # George refuses it as the task closes
        self.game_test("LampsDim.cs", "// rule: LT42\npublic void LampsDim() { }\n")
        ready, was = rules._ready, rules.LOCK_WAIT
        def racing(store, r):
            ready(store, r)
            with self.assertRaises(Refused) as e: rules.refuse(self.store, p)        # his refusal waits while the task's rules come into force
            self.assertIn("the board is bringing rules into force", str(e.exception))
            with self.store.change("test.refused_meanwhile") as (cur, _):              # and had one slipped in, it stands
                cur.execute("UPDATE rules SET status = 'dropped', retired_at = NOW() WHERE id = %s", (p,))
        try:
            rules._ready, rules.LOCK_WAIT = racing, 0.1
            tasks.done(self.store, u, "Nothing to merge.")
        finally: rules._ready, rules.LOCK_WAIT = ready, was
        self.assertEqual(self.row(p)["status"], "dropped")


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

    def test_a_batch_carries_the_rules_pages_with_its_own_accepted_proposals_only(self):
        """spec: rules 4.1"""
        self.rule()
        landing.land(self.store); self.green()                     # George's own rule reaches main alone first (reviews 3.17)
        self.assertIn("landed", " ".join(landing.land(self.store)))
        t = self.task("Light the culverts", owner="lighting")
        self.run_task(t, [{"sh": "printf '// rule: LT30\\npublic void CandlesStayUnder() { }\\n' > Assets/Tests/Lighting/CandleTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT30 --text 'Candles stay under the player.' --why 'w' --enforced test:CandlesStayUnder"},
                          {"sh": "board rule propose --area lighting --code LT32 --text 'Lanterns sway.' --why 'w' --enforced judged"},
                          {"sh": "git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        lt30 = [r["id"] for r in rules.proposals(self.store) if r["code"] == "LT30"][0]
        self.assertEqual(rules.accept(self.store, lt30, text="Candles stay under the player's light.")["on landing"], [lt30])   # its test is on its branch
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in did), did)
        pr, files = self.batch_files()
        self.assertEqual(files, ["Docs/Rules/README.md", "Docs/Rules/lighting.md"])
        page = sh(self.origin, "git show %s:Docs/Rules/lighting.md" % pr["branch"])
        self.assertIn("**LT18.**", page); self.assertIn("**LT30.** Candles stay under the player's light.", page)   # in force, and its accepted proposal
        self.assertNotIn("LT32", page)                                                                          # not accepted: on no page
        self.assertEqual(sh(self.origin, "git log -1 --format=%s " + pr["branch"]), "Generated by the board: the rules pages, from its rule records")
        self.assertEqual(self.row(lt30)["status"], "proposed")                                                  # in force only once it lands

    def test_rules_reach_the_game_alone_when_no_pull_request_waits_and_a_page_with_no_rules_goes(self):
        """spec: rules 4.2; line: batch.py WROTE"""
        rid = self.rule()
        did = landing.land(self.store)
        self.assertIn("started with the rules pages alone", " ".join(did))
        pr, files = self.batch_files(); self.assertIn("Docs/Rules/lighting.md", files)
        self.assertEqual(pr["title"], "The rules pages, from the board's rule records")
        self.assertIn("- The rules pages under Docs/Rules/, written from the board's rule records", pr["body"])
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

    def test_a_pull_request_whose_test_enforces_a_rule_george_has_not_accepted_waits_out_of_batches(self):
        """spec: rules 4.3"""
        t = self.task("Light the lamps", owner="lighting")
        self.run_task(t, [{"sh": "printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                          {"sh": "git add -A && git commit -qm lamps && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertIn("%s is left out of this batch: a test on it enforces a rule George has not accepted yet (LT31)" % t, " ".join(did))
        self.assertFalse(any("started with %s" % t in x for x in did), did)
        rules.accept(self.store, rules.proposals(self.store, [t])[0]["id"])
        did = landing.land(self.store)
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in did), did)
        pr, _ = self.batch_files()
        self.assertIn("**LT31.** Lamps cast no shadow.", sh(self.origin, "git show %s:Docs/Rules/lighting.md" % pr["branch"]))

    def test_a_pull_request_waiting_for_george_takes_no_place_in_a_batch(self):
        """spec: rules 4.3"""
        records.set_setting(self.store, "batch_size", "1")
        t = self.task("Light the lamps", owner="lighting")                 # first in the queue, waiting for George
        self.run_task(t, [{"sh": "printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                          {"sh": "git add -A && git commit -qm lamps && board check -- true"}, {"sh": DONE}])
        u = self.task("Light the culverts", owner="lighting")
        self.run_task(u, [{"sh": "echo culverts > culverts.txt && git add -A && git commit -qm culverts && board check -- true"}, {"sh": DONE}])
        self.answers(*[{"summary": "s", "findings": [], "earlier": []}] * 2); reviews.review(self.store, t); reviews.review(self.store, u)
        did = landing.land(self.store)
        self.assertIn("%s is left out of this batch: a test on it enforces a rule George has not accepted yet (LT31)" % t, " ".join(did))
        self.assertTrue(any("started with %s" % u in x for x in did), did)                 # the one behind it goes on

    def test_a_refused_rules_marker_keeps_its_branch_out_and_its_owner_is_sent_to_take_it_out(self):
        """spec: rules 2.3; spec: rules 4.3"""
        t = self.task("Light the lamps", owner="lighting")
        self.run_task(t, [{"sh": "printf '// rule: LT31\\npublic void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs"},
                          {"sh": "board rule propose --area lighting --code LT31 --text 'Lamps cast no shadow.' --why w --enforced test:LampsCastNoShadow"},
                          {"sh": "git add -A && git commit -qm lamps && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        code, out, _ = self.board("rule", "refuse", rules.proposals(self.store, [t])[0]["id"])
        self.assertEqual(code, 0)
        self.assertIn("Refused. Its task %s has the test LampsCastNoShadow name it (rule: LT31): that pull request is left out of batches until the marker is taken out" % t, out)
        did = landing.land(self.store)
        self.assertIn("%s is left out of this batch: a test on it names LT31, on no rules page; a task to take the marker out is filed" % t, " ".join(did))
        self.assertFalse(any("started with %s" % t in x for x in did), did)
        fix = self.store.one("SELECT * FROM tasks WHERE parent_id = %s AND origin = 'review'", t)
        self.assertIn("rule: LT31 in Assets/Tests/Lighting/LampTests.cs (George refused it)", fix["body"])
        self.assertFalse(any("started with %s" % t in x for x in landing.land(self.store)))                  # set aside: its branch has not changed
        self.run_task(fix["id"], [{"sh": "printf 'public void LampsCastNoShadow() { }\\n' > Assets/Tests/Lighting/LampTests.cs && git add -A "
                                         "&& git commit -qm unmark && board check -- true"}, {"sh": "board done --outcome Unmarked."}])
        self.answers(*[{"summary": "s", "findings": [], "earlier": []}] * 2); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertTrue(any("started with %s" % t in x for x in did), did)

    def lamp_task(self, title, code, test, file):
        """A task whose branch adds the test that enforces the rule it proposes: accepted, it waits for the branch to land."""
        t = self.task(title, owner="lighting")
        self.run_task(t, [{"sh": "printf '// rule: %s\\npublic void %s() { }\\n' > Assets/Tests/Lighting/%s" % (code, test, file)},
                          {"sh": "board rule propose --area lighting --code %s --text 'Words of %s.' --why w --enforced test:%s" % (code, code, test)},
                          {"sh": "git add -A && git commit -qm lamps && board check -- true"}, {"sh": DONE}])
        r = rules.proposals(self.store, [t])[0]["id"]
        self.assertEqual(rules.accept(self.store, r)["on landing"], [r])
        self.answers(*[{"summary": "s", "findings": [], "earlier": []}] * 3); reviews.review(self.store, t)
        return t, r

    def test_a_batch_moves_main_only_with_the_rules_george_holds_now(self):
        """spec: rules 4.4"""
        from board import workspace
        t, lt30 = self.lamp_task("Light the culverts", "LT30", "CandlesStayUnder", "CandleTests.cs")
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in landing.land(self.store)))
        rules.accept(self.store, lt30, text="Candles stay under the player's light.")               # reworded while CI runs
        self.green(); did = landing.land(self.store)
        self.assertIn("is dropped and will be built again: the rules it carries changed since it was built", " ".join(did))
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in did), did)          # built again, with his words
        pr, _ = self.batch_files()
        self.assertIn("**LT30.** Candles stay under the player's light.", sh(self.origin, "git show %s:Docs/Rules/lighting.md" % pr["branch"]))
        git = workspace.git
        def no_fetch(repo, *args, **kw):           # GitHub takes the push, but main can't be read back after it
            if args == ("fetch", "--quiet", "origin", "main"): raise workspace.GitFailed("git fetch: the network went away")
            return git(repo, *args, **kw)
        self.green(); workspace.git = no_fetch
        try: self.assertIn("landed", " ".join(landing.land(self.store)))
        finally: workspace.git = git
        self.assertEqual((self.row(lt30)["status"], self.row(lt30)["text"]), ("in force", "Candles stay under the player's light."))  # as main moved
        with self.assertRaises(Refused): rules.refuse(self.store, lt30)                                 # on main: no longer a proposal
        self.assertIn("**LT30.** Candles stay under the player's light.", sh(self.origin, "git show main:Docs/Rules/lighting.md"))
        landing.land(self.store)
        u, lt36 = self.lamp_task("Light the crypt", "LT36", "CryptsStayDark", "CryptTests.cs")
        did = landing.land(self.store); self.assertTrue(any("started with %s and the rules pages" % u in x for x in did), did)
        rules.refuse(self.store, lt36); self.green()                                                   # refused while CI runs
        did = landing.land(self.store)
        self.assertIn("the rules it carries changed since it was built", " ".join(did))
        self.assertIn("%s is left out of this batch: a test on it names LT36, on no rules page" % u, " ".join(did))   # its marker goes first
        self.assertNotIn("LT36", sh(self.origin, "git show main:Docs/Rules/lighting.md"))
        from board import locks                                                                        # and an edit waits while a batch moves main
        held = locks.take(rules.LOCK, what="moving the game's main to a batch"); was = rules.LOCK_WAIT
        try:
            rules.LOCK_WAIT = 0.1
            with self.assertRaises(Refused) as e: rules.accept(self.store, task_id=self.task("Light the vault", owner="lighting"))
            self.assertIn("the board is bringing rules into force", str(e.exception))
        finally: rules.LOCK_WAIT = was; held.release()


    def test_a_batch_that_stops_after_moving_main_keeps_its_rules_as_main_has_them(self):
        """spec: rules 4.4"""
        from board import workspace
        t, lt30 = self.lamp_task("Light the culverts", "LT30", "CandlesStayUnder", "CandleTests.cs")
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in landing.land(self.store)))
        class Stopped(BaseException): pass
        git = workspace.git
        def stops(repo, *args, **kw):              # GitHub takes the push, and the pass stops before anything after it
            out = git(repo, *args, **kw)
            if args[:3] == ("push", "--quiet", "origin") and args[3].endswith(":refs/heads/main"): raise Stopped()
            return out
        self.green(); workspace.git = stops
        try:
            with self.assertRaises(Stopped): landing.land(self.store)
        finally: workspace.git = git
        self.assertIn("**LT30.** Words of LT30.", sh(self.origin, "git show main:Docs/Rules/lighting.md"))     # main has moved
        self.assertEqual(self.row(lt30)["status"], "proposed")                                             # and its rule is not in force yet
        for edit in (lambda: rules.refuse(self.store, lt30), lambda: rules.accept(self.store, lt30, text="Candles stay under the player's light.")):
            with self.assertRaises(Refused) as e: edit()                                                   # George's edit waits for the batch
            self.assertIn("on the rules pages of a batch moving the game's main", str(e.exception))
        landing.land(self.store)                                                                           # the next pass finds it landed
        self.assertEqual((self.row(lt30)["status"], self.row(lt30)["text"]), ("in force", "Words of LT30."))   # as main has it
        with self.assertRaises(Refused) as e: rules.refuse(self.store, lt30)
        self.assertIn("is in force, not proposed", str(e.exception))                                       # no longer held by the batch

    def test_a_push_that_moves_main_but_answers_with_an_error_keeps_george_s_edits_waiting(self):
        """spec: rules 4.4"""
        from board import workspace
        t, lt30 = self.lamp_task("Light the culverts", "LT30", "CandlesStayUnder", "CandleTests.cs")
        self.assertTrue(any("started with %s and the rules pages" % t in x for x in landing.land(self.store)))
        git = workspace.git; seen = {"fetch": "fails"}
        def errs(repo, *args, **kw):               # GitHub takes the push, but the answer is lost; main can't be read back at first
            if args[:3] == ("push", "--quiet", "origin") and args[3].endswith(":refs/heads/main"):
                git(repo, *args, **kw); raise workspace.GitFailed("git push: the connection was reset")
            if args == ("fetch", "--quiet", "origin", "main") and seen["fetch"] == "fails": raise workspace.GitFailed("git fetch: the network went away")
            return git(repo, *args, **kw)
        self.green(); workspace.git = errs
        try:
            did = landing.land(self.store)
            self.assertIn("main could not be read back", " ".join(did)); self.assertNotIn("dropped", " ".join(did))
            self.assertIn("**LT30.** Words of LT30.", sh(self.origin, "git show main:Docs/Rules/lighting.md"))   # main has moved
            self.assertEqual(self.row(lt30)["status"], "proposed")
            for edit in (lambda: rules.refuse(self.store, lt30), lambda: rules.accept(self.store, lt30, text="Candles stay under the player's light.")):
                with self.assertRaises(Refused) as e: edit()                                               # the batch still holds them
                self.assertIn("on the rules pages of a batch moving the game's main", str(e.exception))
        finally: workspace.git = git
        landing.land(self.store)                                                                           # main read: it landed
        self.assertEqual((self.row(lt30)["status"], self.row(lt30)["text"]), ("in force", "Words of LT30."))
        u, lt36 = self.lamp_task("Light the crypt", "LT36", "CryptsStayDark", "CryptTests.cs")
        self.assertTrue(any("started with %s and the rules pages" % u in x for x in landing.land(self.store)))
        seen["fetch"] = "works"
        self.green(); workspace.git = errs
        try: landing.land(self.store)              # the error comes back, main is read at once: it moved, so the batch lands
        finally: workspace.git = git
        self.assertEqual(self.row(lt36)["status"], "in force")
        self.assertIn("**LT36.** Words of LT36.", sh(self.origin, "git show main:Docs/Rules/lighting.md"))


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
