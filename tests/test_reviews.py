"""Checks, reviews and landing. Spec: docs/reference/specs/reviews.md. The reviewer and gh are stand-ins
(tests/fake_codex.py, tests/fake_gh.py)."""
import datetime, json, os, shlex, shutil, subprocess
from unittest import mock

from board import batch, context, landing, locks, messages, migrations, page, records, reviews, runner, tasks, workspace
from board.store import Refused
from tests.support import RunnerCase, sh

COMMIT = "echo work > work.txt && git add -A && git commit -qm work"
CHECK = "board check -- test -f work.txt"
DONE = "board done --outcome 'The assertion is in.'"
FIX = "echo fix >> work.txt && git add -A && git commit -qm fix && board check -- test -f work.txt"
CLEAN = {"summary": "It does what was asked.", "findings": [], "earlier": []}
CORE, UNITY = "Core rules (.NET)", "All suites (Unity EditMode and PlayMode)"
GREEN = [{"name": CORE, "conclusion": "SUCCESS"}, {"name": UNITY, "conclusion": "SUCCESS"}]
RED = [{"name": CORE, "conclusion": "SUCCESS"}, {"name": UNITY, "conclusion": "FAILURE", "detailsUrl": "https://github.com/x/y/actions/runs/777/job/1"}]


def finding(severity, title, file="Assets/Combo.cs", line=12):
    return {"severity": severity, "title": title, "detail": "Detail of " + title, "file": file, "line": line}


class ReviewCase(RunnerCase):
    def setUp(self):
        super().setUp()
        records.set_setting(self.store, "wip_limit", "20")         # these tests put many tasks in review at once; the limit is tested in test_queue
    def answers(self, *answers):
        with open(os.environ["FAKE_REVIEWS"], "w") as f: json.dump(list(answers), f)
        try: os.unlink(os.environ["FAKE_REVIEWS"] + ".asked")
        except OSError: pass

    def asked(self):
        with open(os.environ["FAKE_REVIEWS"] + ".asked") as f: return json.load(f)

    def pushed(self, title="Add the stun assertion", by="george", file="work.txt", text="work", **kw):
        t = self.task(title, **kw)
        if by == "autopilot":                                           # autopilot starts only what standing orders switch on, while it is on
            tasks.set_orders(self.store, t, "copy"); records.set_setting(self.store, "autopilot", "on")
        self.run_task(t, [{"sh": "echo %s > %s && git add -A && git commit -qm work" % (text, file)}, {"sh": "board check -- test -f " + file}, {"sh": DONE}], by=by)
        return t

    def reviewed(self, title, **kw):
        t = self.pushed(title, **kw); self.answers(CLEAN); reviews.review(self.store, t)
        return t

    def batch_pr(self, **change):
        """The board's own pull request for the batch in flight."""
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        pr = [p for p in prs.values() if p["branch"].startswith("batch/")][-1]
        if change:
            pr.update(change)
            with open(path, "w") as f: json.dump(prs, f)
        return pr

    def main(self): return sh(self.origin, "git rev-parse main")

    def pr(self, t, **change):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        pr = prs[self.row(t)["branch"]]
        if change:
            pr.update(change)
            with open(path, "w") as f: json.dump(prs, f)
        return pr

    def fixed(self, fix, outcome="Fixed.", **answers):
        """The board done that ends a fixing session, answering each finding it was sent: fixed, unless answers says
        otherwise (by finding id, the rest of the answer)."""
        sent = [f["id"] for f in self.store.all("SELECT id FROM findings WHERE fix_task_id = %s AND state = 'open' ORDER BY id", fix)]
        return "board done --outcome %s" % shlex.quote(outcome) + "".join(" --answer " + shlex.quote("%s %s" % (i, answers.get(i, "fixed"))) for i in sent)

    def later(self, t):
        """Take a task through a first review (a P1 and a P2) and its fix to a second review that resolves the P1, leaves
        the P2 open and finds a second P2. Returns the second review's result and the findings' ids by title."""
        self.answers({"summary": "s", "findings": [finding("P2", "An edge case"), finding("P1", "Wrong sign")], "earlier": []})
        first = reviews.review(self.store, t); ids = {f["text"].split(" (")[0]: f["id"] for f in self.findings(t)}
        self.run_task(first["fix_task"], [{"sh": FIX}, {"sh": self.fixed(first["fix_task"], "Sign fixed; the edge case is not worth it.",
                                                                         **{ids["An edge case"]: "does not apply: the edge case is not worth it"})}])
        self.answers({"summary": "s", "findings": [finding("P2", "A second edge case")],
                      "earlier": [{"id": ids["Wrong sign"], "state": "resolved", "note": "fixed"}, {"id": ids["An edge case"], "state": "open", "note": "still there"}]})
        second = reviews.review(self.store, t)
        ids.update({f["text"].split(" (")[0]: f["id"] for f in self.findings(t)})
        return second, ids

    def merged(self, t):
        """George merges a task's pull request at its branch's head."""
        self.pr(t, state="MERGED", headRefOid=sh(os.path.join(self.workspaces, t), "git rev-parse HEAD"))

    def split_pushed(self, title="Add the stun assertion"):
        """A task whose session did part of the work and split the rest off: (the task, the task split off)."""
        t = self.task(title)
        self.run_task(t, [{"sh": COMMIT}, {"sh": CHECK},
                          {"sh": "board split --title 'Assert the knockback too' --body 'The knockback half of the combo test.' "
                                 "--why 'The knockback needs its own fixture' --checked 'The stun half passes'"}])
        child = tasks.split_children(self.store, t)[0]["id"]
        self.assertEqual(self.row(t)["status"], "review")
        return t, child

    def stage(self, t): return tasks.Board(self.store).stage_of(t)
    def findings(self, t): return self.store.all("SELECT * FROM findings WHERE task_id = %s ORDER BY severity, id", t)


class Checks(ReviewCase):
    def test_a_check_runs_the_command_and_records_how_it_ended_and_on_which_commit(self):
        """spec: reviews 1.1"""
        t = self.task()
        out = self.run_task(t, [{"sh": COMMIT}, {"sh": "board check -- sh -c 'echo three tests ran; exit 3'"}, {"sh": CHECK}, {"sh": DONE}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [0, 3, 0, 0]); self.assertIn("three tests ran", log[1]["out"]); self.assertIn("FAILED (exit 3), and recorded", log[1]["out"])
        head = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        recorded = reviews.checks(self.store, [t])
        self.assertEqual([(c["command"], c["exit"], c["commit"]) for c in recorded], [("sh -c echo three tests ran; exit 3", 3, head), ("test -f work.txt", 0, head)])
        self.assertIn("three tests ran", recorded[0]["tail"])
        with self.assertRaises(Refused): tasks.check(self.store, ["true"], t)       # only inside the task's own session

    def test_work_with_commits_cant_be_called_done_without_a_passing_check_on_its_last_commit(self):
        """spec: reviews 1.2"""
        t = self.task()
        out = self.run_task(t, [{"sh": COMMIT}, {"sh": DONE}, {"sh": "board check -- false"}, {"sh": DONE}, {"sh": CHECK},
                                {"sh": "echo more >> work.txt && git add -A && git commit -qm more"}, {"sh": DONE},
                                {"sh": "board split --title Rest --body Rows. --why Size. --checked Tests."}, {"sh": CHECK}, {"sh": DONE}])
        self.assertEqual([l["code"] for l in self.shell_log(out)], [0, 1, 1, 1, 0, 0, 1, 1, 0, 0])      # a check on an older commit does not count
        self.assertIn("no passing check is recorded for the last commit", self.shell_log(out)[6]["out"])
        bare = self.task("Nothing to merge")                                         # no commits: nothing to check
        self.assertEqual(self.run_task(bare, [{"sh": DONE}])["ended"], "done")


    def test_work_whose_branch_no_longer_merges_with_main_cant_be_called_done(self):
        """spec: reviews 1.3"""
        sh(self.tmp, "git clone -q origin.git other"); other = os.path.join(self.tmp, "other")
        moved = "cd %s && git pull -q && echo %%s > %%s && git add -A && git commit -qm theirs && git push -q origin main" % other
        t = self.task()
        out = self.run_task(t, [{"sh": COMMIT}, {"sh": moved % ("elsewhere", "elsewhere.txt")}, {"sh": CHECK},
                                {"sh": moved % ("theirs", "work.txt")}, {"sh": DONE},          # main now changes the same file another way
                                {"sh": "git merge -q origin/main || (git checkout --ours work.txt && git add -A && git commit -qm 'Merge main')"},
                                {"sh": DONE}, {"sh": CHECK}, {"sh": DONE}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [0, 0, 0, 0, 1, 0, 1, 0, 0])
        self.assertIn("main has moved, and your branch no longer merges with it (work.txt)", log[4]["out"])
        self.assertIn("no passing check is recorded", log[6]["out"])                  # the merge is a new commit: it is checked again
        self.assertEqual(self.row(t)["status"], "review")
        easy = self.task("Main moved elsewhere only")                                 # main moving without a clash stops nothing
        self.assertEqual(self.run_task(easy, [{"sh": "echo mine > mine.txt && git add -A && git commit -qm mine"}, {"sh": moved % ("more", "more.txt")},
                                               {"sh": "board check -- test -f mine.txt"}, {"sh": DONE}])["ended"], "done")


class Reviews(ReviewCase):
    def test_pushed_work_is_reviewed_and_so_is_the_task_again_when_its_fix_round_ends(self):
        """spec: reviews 2.1"""
        os.environ["BOARD_REVIEWS"] = "inline"
        self.answers({"summary": "One defect.", "findings": [finding("P1", "The assertion never fails")], "earlier": []}, CLEAN)
        t = self.pushed()
        self.assertEqual(reviews.rounds(self.store, t), 1); self.assertEqual(self.asked()[0]["cwd"], os.path.join(self.workspaces, t))
        self.assertIn("-s read-only", " ".join(self.asked()[0]["argv"]))
        fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t)["id"]
        self.assertEqual(self.stage(t), "Fixes needed")
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, "The assertion now fails when the stun is removed.")}])
        self.assertEqual(reviews.rounds(self.store, t), 2)                           # the fix round's end started the second review
        r = self.store.one("SELECT role, started_by, ended_as FROM runs WHERE kind = 'review' ORDER BY started_at LIMIT 1")
        self.assertEqual((r["role"], r["started_by"], r["ended_as"]), ("codex", "george", "done"))
        self.assertFalse(locks.live(t))

    def test_the_reviewer_is_given_the_task_the_checks_and_what_is_still_open_and_a_bad_answer_changes_nothing(self):
        """spec: reviews 2.2; line: reviews.py ASK, SCALE, EARLIER, ANSWERS, AGAIN, CHECK"""
        t = self.pushed()
        self.answers("I looked and it seems fine.", {"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []},
                     {"summary": "s", "findings": [{"severity": "high", "title": "x"}], "earlier": []})
        out = reviews.review(self.store, t)
        self.assertEqual(out["failed"], "the reviewer's answer is not JSON"); self.assertEqual(self.findings(t), [])
        self.assertEqual((self.row(t)["status"], self.stage(t)), ("review", "Review failed")); self.assertEqual(reviews.rounds(self.store, t), 0)
        said = self.asked()[0]["prompt"]
        for part in ("Task %s: Add the stun assertion" % t, "In the combo test.", "The assertion is in.", "- passed: test -f work.txt (at commit ",
                     "- P0, blocker.", "git diff origin/main...HEAD", "skills/qa/references/review-method.md"):
            self.assertIn(part, said)
        self.assertIn("A defect that only an input built to defeat it can reach is P3, unless the change guards against someone hostile", said)
        self.assertNotIn("Findings from the earlier review", said)
        first = reviews.review(self.store, t); fix = first["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, "Flipped the sign back.")}])
        self.assertIn("a severity of P0 to P3", reviews.review(self.store, t)["failed"])
        again = self.asked()[2]["prompt"]; f = self.findings(t)[0]
        self.assertIn("%s (P1): Wrong sign (Assets/Combo.cs:12)" % f["id"], again); self.assertIn("- Flipped the sign back.", again)
        self.assertIn(reviews.AGAIN, again); self.assertIn("- passed: test -f work.txt", again)
        self.assertIn(reviews.ANSWERS.format(list="- Flipped the sign back."), again)

    def test_findings_are_stored_with_their_grade(self):
        """spec: reviews 2.3"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P3", "A clearer name"), finding("P0", "Saves are lost", "Assets/Save.cs", 0)], "earlier": []})
        reviews.review(self.store, t)
        got = [(f["severity"], f["state"], f["text"].split("\n")[0]) for f in self.findings(t)]
        self.assertEqual(got, [("P0", "open", "Saves are lost (Assets/Save.cs)"), ("P3", "open", "A clearer name (Assets/Combo.cs:12)")])
        self.assertEqual([f["id"][:2] for f in self.findings(t)], ["f-", "f-"]); self.assertIn("Detail of Saves are lost", self.findings(t)[0]["text"])

    def test_a_first_review_sends_back_everything_at_p0_to_p2_as_one_fix_task(self):
        """spec: reviews 2.4"""
        t = self.pushed(needs=["batch-unity"])
        self.answers({"summary": "s", "findings": [finding("P2", "An edge case"), finding("P1", "Wrong sign"), finding("P3", "A name")], "earlier": []})
        out = reviews.review(self.store, t)
        fixes = self.store.all("SELECT * FROM tasks WHERE parent_id = %s", t); self.assertEqual(len(fixes), 1); fix = fixes[0]
        self.assertEqual((fix["id"], fix["origin"], fix["owner"], fix["status"], fix["needs_batch_unity"], fix["repo"]), (out["fix_task"], "review", "qa", "open", 1, "game"))
        self.assertEqual(fix["title"], "Fix review round 1 of: Add the stun assertion")
        self.assertIn("Wrong sign", fix["body"]); self.assertIn("An edge case", fix["body"]); self.assertNotIn("A name", fix["body"])
        self.assertEqual(tasks.Board(self.store).not_ready(fix["id"]), [])            # it does not wait: it works on the same branch
        self.assertEqual(sorted(f["severity"] for f in self.findings(t) if f["fix_task_id"] == fix["id"]), ["P1", "P2"])
        done = self.run_task(fix["id"], [{"sh": FIX}, {"sh": self.fixed(fix["id"])}])
        self.assertEqual(self.fake(done)["cwd"], os.path.join(self.workspaces, t)); self.assertEqual(self.row(fix["id"])["status"], "review")
        self.assertEqual(self.stage(fix["id"]), "Fixed; lands with " + t)

    def test_a_later_review_sends_back_only_p0_and_p1_and_leaves_a_p2_open_on_its_task_for_later_rounds(self):
        """spec: reviews 2.5, 2.2, 2.6"""
        t = self.pushed()
        second, ids = self.later(t)
        self.assertEqual((second["round"], second["fix_task"], second["follow_up"], second["sends_back"]), (2, None, None, []))
        self.assertEqual(self.store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t), [])      # no follow-up while the review is under way
        self.assertEqual(sorted((f["severity"], f["state"]) for f in self.findings(t)), [("P1", "fixed"), ("P2", "open"), ("P2", "open")])
        self.assertEqual(reviews.holding(self.store, t), []); self.assertEqual(self.stage(t), "Waiting for the next batch")
        self.answers({"summary": "s", "findings": [],
                      "earlier": [{"id": ids["An edge case"], "state": "resolved", "note": "gone"}, {"id": ids["A second edge case"], "state": "open", "note": "still"}]})
        third = reviews.review(self.store, t)
        given = self.asked()[-1]["prompt"]
        for title in ("An edge case", "A second edge case"): self.assertIn("- %s (P2): %s" % (ids[title], title), given)     # every later round reads them again
        self.assertNotIn(ids["Wrong sign"], given)
        self.assertEqual((third["fix_task"], third["follow_up"]), (None, None))
        self.assertEqual({f["id"]: f["state"] for f in self.findings(t) if f["severity"] == "P2"}, {ids["An edge case"]: "fixed", ids["A second edge case"]: "open"})
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": ids["A second edge case"], "state": "resolved", "note": "gone too"}]})
        reviews.review(self.store, t)
        self.merged(t)
        self.assertEqual(landing.land(self.store)[:1], ["%s: pull request 1 is merged; the task is closed" % t])
        self.assertEqual(self.store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t), [])      # all resolved: the merge files none

    def test_a_p2_a_later_review_left_open_goes_at_the_merge_to_its_one_follow_up(self):
        """spec: reviews 2.5, 3.13"""
        t = self.pushed()
        second, ids = self.later(t)
        self.assertIsNone(second["follow_up"])
        self.merged(t)
        did = landing.land(self.store)
        follow = self.store.all("SELECT * FROM tasks WHERE parent_id = %s AND origin = 'found'", t)
        self.assertEqual(len(follow), 1); follow = follow[0]
        self.assertIn("%s: findings were still open when pull request 1 merged; they are filed as %s" % (t, follow["id"]), did)
        self.assertIn("An edge case", follow["body"]); self.assertIn("A second edge case", follow["body"]); self.assertNotIn("Wrong sign", follow["body"])
        self.assertEqual({f["id"]: (f["state"], f["fix_task_id"]) for f in self.findings(t) if f["severity"] == "P2"},
                         {ids["An edge case"]: ("accepted", follow["id"]), ids["A second edge case"]: ("accepted", follow["id"])})

    def test_a_finding_the_reviewer_reports_resolved_is_fixed_and_one_still_open_goes_back_again(self):
        """spec: reviews 2.6"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P0", "Saves are lost")], "earlier": []})
        first = reviews.review(self.store, t); ids = {f["severity"]: f["id"] for f in self.findings(t)}
        self.run_task(first["fix_task"], [{"sh": FIX}, {"sh": self.fixed(first["fix_task"])}])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": ids["P0"], "state": "resolved", "note": "ok"}, {"id": ids["P1"], "state": "open", "note": "no"},
                                                                    {"id": "f-zzzz", "state": "resolved", "note": "not one of ours"}]})
        second = reviews.review(self.store, t)
        self.assertEqual({f["severity"]: f["state"] for f in self.findings(t)}, {"P0": "fixed", "P1": "open"})
        self.assertEqual(second["sends_back"], [ids["P1"]]); self.assertEqual(tasks.get(self.store, second["fix_task"])["title"], "Fix review round 2 of: Add the stun assertion")

    def test_after_the_rounds_in_settings_no_more_fix_tasks_are_filed(self):
        """spec: reviews 2.7"""
        records.set_setting(self.store, "review_rounds", "2")
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        first = reviews.review(self.store, t); fid = self.findings(t)[0]["id"]
        self.run_task(first["fix_task"], [{"sh": FIX}, {"sh": self.fixed(first["fix_task"], "Tried.")}])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": fid, "state": "open", "note": "still wrong"}]})
        second = reviews.review(self.store, t)
        self.assertEqual((second["stuck"], second["fix_task"]), (True, None))
        self.assertEqual(len(self.store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t)), 1)
        self.assertEqual(self.stage(t), "Review stuck after 2 rounds"); self.assertEqual(self.row(t)["status"], "review")

    def test_one_session_or_review_at_a_time_works_in_a_branchs_folder(self):
        """spec: reviews 2.9"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        reviewing = locks.take(locks.task(t), task=t, what="review")              # the task is being reviewed again, say
        with self.assertRaises(Refused) as r: self.run_task(fix, [{"sh": DONE}])
        self.assertIn("%s's branch is in use" % t, str(r.exception)); self.assertEqual(self.row(fix)["status"], "open")
        reviewing.release()
        self.steps([{"sleep": 0}]); held = runner.take_locks(self.store, tasks.get(self.store, fix), t)
        with self.assertRaises(Refused): reviews.review(self.store, t)             # and a review can't start while its fix is being made
        for l in held: l.release()

    def test_the_backup_reviewer_is_used_when_the_setting_names_it(self):
        """spec: reviews 2.1"""
        from tests.support import HERE
        os.environ["BOARD_NEON"] = os.path.join(HERE, "fake_agy.py"); records.set_setting(self.store, "reviewer", "neon")
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        out = reviews.review(self.store, t)
        self.assertEqual((out["new"], self.store.one("SELECT role FROM runs WHERE kind = 'review'")["role"]), (1, "neon"))
        with open(os.environ["FAKE_REVIEWS"] + ".agy") as f: argv = json.load(f)
        self.assertEqual(argv[:2], ["--mode", "plan"]); self.assertTrue(argv[-1].startswith("--print=You are reviewing one pull request"))

    def test_a_reviews_cost_is_its_reviewers_tokens_at_its_list_prices(self):
        """spec: reviews 2.18"""
        from tests.support import HERE
        t = self.pushed(); self.answers({"summary": "s", "findings": [], "earlier": []})
        out = reviews.review(self.store, t)                    # codex: 40,000 fresh and 60,000 cached in, 5,000 out, at 2, 0.10 and 10
        cost = lambda: [float(r["cost_usd"]) for r in self.store.all("SELECT cost_usd FROM runs WHERE kind = 'review' ORDER BY started_at, id")]
        self.assertAlmostEqual(out["cost"], 0.136); self.assertEqual(cost(), [0.136])
        self.assertIn("--json", self.asked()[0]["argv"])
        t2 = self.pushed("Add the freeze assertion"); records.set_setting(self.store, "codex_prices", "1 0 1"); self.answers("not json")
        failed = reviews.review(self.store, t2)                 # a failed review cost what it read all the same
        self.assertEqual((bool(failed.get("failed")), failed["cost"]), (True, 0.045))
        self.assertEqual(float(self.store.one("SELECT cost_usd FROM runs WHERE task_id = %s AND kind = 'review'", t2)["cost_usd"]), 0.045)
        os.environ["BOARD_NEON"] = os.path.join(HERE, "fake_agy.py"); records.set_setting(self.store, "reviewer", "neon")
        try:
            t3 = self.pushed("Add the chill assertion"); self.answers({"summary": "s", "findings": [], "earlier": []})
            self.assertAlmostEqual(reviews.review(self.store, t3)["cost"], 0.0915)     # agy's 20,000 in are fresh, its 10,000 cached beside them, 2,000 out, at 3, 0.15 and 15
        finally: os.environ.pop("BOARD_NEON")
        self.assertIsNone(reviews.cost(self.store, "codex", None))
        with self.assertRaises(Refused): records.set_setting(self.store, "neon_prices", "3 15")

    def test_a_review_that_timed_out_costs_the_tokens_it_reported_before_it_was_stopped(self):
        """spec: reviews 2.18"""
        import subprocess
        from unittest import mock
        said = b'{"type": "turn.started"}\n{"type": "turn.completed", "usage": {"input_tokens": 100000, "cached_input_tokens": 60000, "output_tokens": 5000}}\n'
        t = self.pushed(); real = subprocess.run
        def run(cmd, *a, **k):
            if k.get("timeout") == 1800: raise subprocess.TimeoutExpired(cmd, 1800, output=said)
            return real(cmd, *a, **k)
        with mock.patch("board.reviews.subprocess.run", side_effect=run): out = reviews.review(self.store, t)
        self.assertTrue(out.get("failed")); self.assertAlmostEqual(out["cost"], 0.136)
        self.assertAlmostEqual(float(self.store.one("SELECT cost_usd FROM runs WHERE task_id = %s AND kind = 'review'", t)["cost_usd"]), 0.136)

    def test_the_review_is_posted_on_the_pull_request(self):
        """spec: reviews 2.8"""
        t = self.pushed()
        self.answers({"summary": "One defect.", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        out = reviews.review(self.store, t)
        said = self.pr(t)["comments"][0]
        self.assertIn("**Review round 1** (codex)", said); self.assertIn("One defect.", said); self.assertIn("- **P1** Wrong sign (Assets/Combo.cs:12)", said)
        self.assertIn("Sent back as task %s." % out["fix_task"], said)
        os.environ["FAKE_GH_FAIL"] = "1"                                         # GitHub away: the review still stands
        other = self.task("Another")
        with self.assertRaises(Refused): reviews.review(self.store, other)          # nothing pushed: nothing to review


class Answers(ReviewCase):
    def test_a_review_of_a_task_that_split_judges_only_what_was_not_split_off(self):
        """spec: reviews 2.11; line: reviews.py SPLIT, SPLIT_CHILD"""
        t, child = self.split_pushed()
        self.answers(CLEAN); reviews.review(self.store, t); said = self.asked()[0]["prompt"]
        self.assertIn(reviews.SPLIT.format(list=reviews.SPLIT_CHILD.format(
            id=child, title="Assert the knockback too", body="The knockback half of the combo test.", why="The knockback needs its own fixture")), said)
        self.assertIn("A part of the asked\nwork that one of them holds is not a finding here.", said)
        alone = self.pushed("Add the stagger assertion"); self.answers(CLEAN); reviews.review(self.store, alone)
        self.assertNotIn("## What was split off", self.asked()[0]["prompt"])

    def test_the_reviewer_judges_what_the_tasks_sessions_wrote_on_the_board(self):
        """spec: reviews 2.15; line: reviews.py RECORDS, RECORD_RULE, NOT_NAMED"""
        from board import questions
        from tests.test_questions import GOOD, TITLE
        t = self.task("Add the stun assertion")
        self.run_task(t, [{"sh": "echo work > work.txt && git add -A && git commit -qm work"},
                          {"sh": "board file --title 'Stun lasts a frame too long' --owner qa --body 'Seen in the combo test.'"},
                          {"sh": "board rule propose --area combat --code CB09 --text 'A stun lasts 0.4 s.' --why 'The combo needs it.'"},
                          {"sh": "board check -- test -f work.txt"}, {"sh": DONE}])
        found = self.store.one("SELECT id FROM tasks WHERE title = 'Stun lasts a frame too long'")["id"]
        tasks.new(self.store, "Made by George", "Not a session's.", "qa")                  # George's own: not given
        self.answers(CLEAN); reviews.review(self.store, t); said = self.asked()[0]["prompt"]
        self.assertIn(reviews.RECORDS.split("{prose}")[0], said)
        self.assertIn(reviews.RECORD_TASK.format(id=found, how="filed", repo=reviews.RECORD_REPO["game"], title="Stun lasts a frame too long", body="Seen in the combo test."), said)
        rule = self.store.one("SELECT id FROM rules WHERE code = 'CB09'")["id"]
        self.assertIn(reviews.RECORD_RULE.format(id=rule, area="combat", enforced=reviews.NOT_NAMED, text="A stun lasts 0.4 s.", why="The combo needs it."), said)
        self.assertNotIn("Made by George", said)
        asking = self.task("Ask first")                                                    # a question its session asked
        self.run_task(asking, [{"sh": "board ask --title %s --body %s" % (shlex.quote(TITLE), shlex.quote(GOOD))}])
        q = questions.of_task(self.store, asking)[0]
        self.assertIn(reviews.RECORD_QUESTION.format(id=q["id"], title=TITLE, body=GOOD.strip()), reviews.prompt(self.store, tasks.get(self.store, asking), True))
        alone = self.pushed("Add the stagger assertion"); self.answers(CLEAN); reviews.review(self.store, alone)
        self.assertNotIn("## What its sessions wrote on the board", self.asked()[0]["prompt"])

    PROSE = ("# Prose\n\nThe head.\n\n## 1. One home for each kind of statement\n\n| 1.8 | A piece of work | The task on the board |\n\n"
             "## 2. Rules\n\n- **2.7 Hand-written pages carry no ids from retired tools,** no decision numbers and no task ids.\n\n"
             "## 3. Not for the reviewer\n\nThe tail.\n")
    SECTIONS = PROSE[PROSE.index("## 1."):PROSE.index("## 3.")].strip()
    BRANCH = PROSE.replace("no decision numbers", "no decision numbers, nor any line of a retired page")     # the branch's own rule text
    BRANCH_SECTIONS = BRANCH[BRANCH.index("## 1."):BRANCH.index("## 3.")].strip()
    MARKED = "Done when each line of Docs/Rendering/Lighting.md is marked replaced, naming D-798."

    def game_prose(self, repo):
        with open(os.path.join(repo, "Docs", "Prose.md"), "w") as f: f.write(self.PROSE)
        sh(repo, "git add -A && git commit -qm prose && git push -q origin main")

    def filing(self, title, repo_flag="", change=COMMIT):
        return [{"sh": change}, {"sh": "board file --title %s --owner qa --body %s%s" % (shlex.quote(title), shlex.quote(self.MARKED), repo_flag)},
                {"sh": CHECK}, {"sh": DONE}]

    def filed(self, title):
        return self.store.one("SELECT id FROM tasks WHERE title = %s", title)["id"]

    def test_a_review_of_game_work_judges_it_and_its_filed_tasks_by_the_games_prose_page_which_outranks_the_task(self):
        """spec: reviews 2.19; spec: reviews 2.20; line: reviews.py ASK, RECORDS, PROSE_BOARD, PROSE_GAME, GAME_PROSE, GAME_PROSE_HERE, RECORD_TASK"""
        self.game_prose(self.game)                       # main has one rule text, the branch another: the branch's is the one judged by
        t = self.task("Rewrite the lighting page")
        reword = "printf %s > Docs/Prose.md && " % shlex.quote(self.BRANCH) + COMMIT
        self.run_task(t, self.filing("Mark the lighting lines", change=reword))
        filed = self.filed("Mark the lighting lines")
        self.answers(CLEAN); reviews.review(self.store, t); said = self.asked()[0]["prompt"]
        page = reviews.GAME_PROSE.format(page="Docs/Prose.md", where=reviews.GAME_PROSE_HERE, text=self.BRANCH_SECTIONS)
        self.assertIn(page, said); self.assertNotIn("The tail.", said); self.assertNotIn("The head.", said)
        self.assertNotIn(self.SECTIONS, said)            # main's text is not given in its place
        prose = reviews.PROSE_GAME.format(page=reviews.BOARD_PAGE, game="Docs/Prose.md")
        self.assertIn("judged\nagainst what was asked and against %s." % prose, said)
        self.assertIn("The prose rules outrank the wording of what was asked: a change that\nbreaks them is a finding even when its task asked for it.", said)
        records = reviews.RECORDS.format(prose=prose, list=reviews.RECORD_TASK.format(
            id=filed, how="filed", repo=reviews.RECORD_REPO["game"], title="Mark the lighting lines", body=self.MARKED))
        self.assertIn(records, said)                     # the filed task that asks for a decision number, beside the page's rule 2.7
        self.assertIn("a task whose words ask for what they forbid is a finding on that task", said)

    def test_a_game_branch_without_the_prose_page_is_judged_by_mains_and_without_either_it_is_not_reviewed(self):
        """spec: reviews 2.19; line: reviews.py GAME_PROSE_GONE"""
        self.game_prose(self.game)
        t = self.task("Move the prose page")
        self.run_task(t, self.filing("Mark the lighting lines", change="git rm -q Docs/Prose.md && " + COMMIT))
        self.answers(CLEAN); reviews.review(self.store, t); said = self.asked()[0]["prompt"]
        gone = reviews.GAME_PROSE_GONE.format(page="Docs/Prose.md")
        self.assertIn(reviews.GAME_PROSE.format(page="Docs/Prose.md", where=gone, text=self.SECTIONS), said)
        self.assertIn(reviews.PROSE_GAME.format(page=reviews.BOARD_PAGE, game="Docs/Prose.md"), said)   # the game's rules are still the measure
        # a branch that keeps section 1 but drops section 2 has lost the rules too: main's whole sections are given, not its half
        half = self.BRANCH[:self.BRANCH.index("## 2.")] + self.BRANCH[self.BRANCH.index("## 3."):]
        cut = self.task("Trim the prose page")
        self.run_task(cut, self.filing("Mark the shadow lines", change="printf %s > Docs/Prose.md && " % shlex.quote(half) + COMMIT))
        self.answers(CLEAN); reviews.review(self.store, cut); said = self.asked()[-1]["prompt"]
        self.assertIn(reviews.GAME_PROSE.format(page="Docs/Prose.md", where=gone, text=self.SECTIONS), said)
        self.assertNotIn("nor any line of a retired page", said); self.assertNotIn(reviews.GAME_PROSE_HERE + " has them", said)
        sh(self.game, "git rm -q Docs/Prose.md && git commit -qm gone && git push -q origin main")            # main has lost it too
        other = self.task("Lose it again")
        self.run_task(other, [{"sh": "echo other > other.txt && git add -A && git commit -qm other"}, {"sh": "board check -- test -f other.txt"}, {"sh": DONE}])
        self.answers(CLEAN)
        with self.assertRaisesRegex(Refused, "has no sections 1 and 2 on .* or at main"): reviews.review(self.store, other)
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'review.start' AND task_id = %s", other)["n"], 0)

    def test_a_review_of_board_work_is_given_the_games_prose_page_only_for_a_game_task_its_sessions_wrote(self):
        """spec: reviews 2.19; spec: reviews 2.20; line: reviews.py PROSE_BOARD, GAME_PROSE_MAIN, RECORD_TASK"""
        records.set_setting(self.store, "board_repo", self.game); self.game_prose(self.game)     # the board's checkout has the page: it is not the board's
        alone = self.pushed("Change the hooks", repo="board", file="a.txt")
        self.answers(CLEAN); reviews.review(self.store, alone); said = self.asked()[0]["prompt"]
        self.assertNotIn("## Where each kind of statement belongs in the game's repo", said); self.assertNotIn("Docs/Prose.md", said)
        self.assertIn("judged\nagainst what was asked and against %s." % reviews.PROSE_BOARD.format(page=reviews.BOARD_PAGE), said)
        self.assertIn("The prose rules outrank the wording of what was asked", said)
        board_task = self.task("File board work", repo="board")
        self.run_task(board_task, self.filing("Mark the hook lines"))                              # filed in the board's repo, as its task is
        self.answers(CLEAN); reviews.review(self.store, board_task); said = self.asked()[0]["prompt"]
        self.assertIn(reviews.RECORDS.format(prose=reviews.PROSE_BOARD.format(page=reviews.BOARD_PAGE), list="")[:-2], said)
        self.assertNotIn("Docs/Prose.md", said)
        # a game branch in flight carries other rule text: a board review reads the game's main, not it
        sh(self.game, "git checkout -q -b elsewhere && printf %s > Docs/Prose.md && git commit -qam elsewhere && git push -q origin elsewhere && git checkout -q main"
           % shlex.quote(self.BRANCH))
        both = self.task("File work in both repos", repo="board")
        self.run_task(both, [{"sh": COMMIT},
                             {"sh": "board file --title 'Mark the hook lines again' --owner qa --body %s" % shlex.quote(self.MARKED)},
                             {"sh": "board file --title 'Mark the lighting lines' --owner qa --body %s --repo game" % shlex.quote(self.MARKED)},
                             {"sh": CHECK}, {"sh": DONE}])
        self.answers(CLEAN); reviews.review(self.store, both); said = self.asked()[0]["prompt"]
        self.assertIn(reviews.GAME_PROSE.format(page="Docs/Prose.md", where=reviews.GAME_PROSE_MAIN, text=self.SECTIONS), said)
        self.assertNotIn(self.BRANCH_SECTIONS, said)
        prose = reviews.PROSE_GAME.format(page=reviews.BOARD_PAGE, game="Docs/Prose.md")
        self.assertIn(reviews.RECORDS.format(prose=prose, list="\n\n".join([          # each filed task says which repo, so which page, it answers to
            reviews.RECORD_TASK.format(id=self.filed("Mark the hook lines again"), how="filed", repo=reviews.RECORD_REPO["board"],
                                       title="Mark the hook lines again", body=self.MARKED),
            reviews.RECORD_TASK.format(id=self.filed("Mark the lighting lines"), how="filed", repo=reviews.RECORD_REPO["game"],
                                       title="Mark the lighting lines", body=self.MARKED)])), said)

    def test_a_fixing_session_answers_each_finding_by_its_id_before_it_is_done(self):
        """spec: reviews 2.12; line: messages.py ANSWER_FINDINGS, NO_SPLIT_CHILDREN"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P2", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; a, b = sorted(f["id"] for f in self.findings(t))
        out = self.run_task(fix, [{"sh": FIX}, {"sh": "board done --outcome Fixed."},
                                  {"sh": "board done --outcome Fixed. --answer '%s fixed' --answer '%s mended'" % (a, b)},
                                  {"sh": "board done --outcome Fixed. --answer '%s fixed' --answer 'f-zzzz fixed'" % a},
                                  {"sh": "board done --outcome Fixed. --answer '%s fixed' --answer '%s does not apply'" % (a, b)},
                                  {"sh": "board done --outcome Fixed. --answer '%s fixed' --answer '%s does not apply: the edge is unreachable'" % (a, b)}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [0, 1, 1, 1, 1, 0]); self.assertEqual(out["ended"], "done")
        self.assertIn("Not yet answered: %s, %s" % (a, b), log[1]["out"]); self.assertIn("is \"<id> fixed\"", log[2]["out"])
        self.assertIn("f-zzzz is not a finding %s was sent to fix" % fix, log[3]["out"]); self.assertIn("say why %s does not apply" % b, log[4]["out"])
        self.assertIn(messages.ANSWER_FINDINGS.format(ids="%s, %s" % (a, b), reviewed=t, children=messages.NO_SPLIT_CHILDREN), self.fake(out)["stdin"])
        got = {f["id"]: (f["state"], f["answer"], f["answer_note"]) for f in self.findings(t)}
        self.assertEqual(got, {a: ("open", "fixed", None), b: ("open", "not", "the edge is unreachable")})     # the author resolves nothing

    def test_a_fixing_session_that_splits_answers_each_finding_too(self):
        """spec: reviews 2.12"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P2", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; a, b = sorted(f["id"] for f in self.findings(t))
        split = "board split --title 'The edge case' --body 'Guard the edge.' --why 'Size.' --checked 'The sign test passes.'"
        out = self.run_task(fix, [{"sh": FIX}, {"sh": split}, {"sh": split + " --answer '%s fixed'" % a},
                                  {"sh": split + " --answer '%s fixed' --answer '%s does not apply: the edge is unreachable'" % (a, b)}])
        log = self.shell_log(out)
        self.assertEqual([l["code"] for l in log], [0, 1, 1, 0]); self.assertEqual(out["ended"], "split")
        self.assertIn("Not yet answered: %s, %s" % (a, b), log[1]["out"]); self.assertIn("Not yet answered: %s" % b, log[2]["out"])
        self.assertEqual(len(tasks.split_children(self.store, fix)), 1)              # a refused split files nothing
        got = {f["id"]: (f["state"], f["answer"], f["answer_note"]) for f in self.findings(t)}
        self.assertEqual(got, {a: ("open", "fixed", None), b: ("open", "not", "the edge is unreachable")})

    def test_a_finding_held_by_a_task_split_off_moves_to_it_and_one_held_by_any_other_task_is_refused(self):
        """spec: reviews 2.13; line: messages.py HELD_FINDINGS; line: reviews.py HELD"""
        t, child = self.split_pushed()
        other = self.task("Something else entirely")
        self.answers({"summary": "s", "findings": [finding("P1", "The knockback is not asserted"), finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        held, wrong = [f["id"] for f in self.findings(t) if "knockback" in f["text"]][0], [f["id"] for f in self.findings(t) if "sign" in f["text"]][0]
        found = self.store.one("SELECT id FROM tasks WHERE id = %s", other)["id"]
        out = self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, **{held: "held by " + found})}, {"sh": self.fixed(fix, **{held: "held by t-zzzz"})},
                                  {"sh": self.fixed(fix, **{held: "held by " + fix})}, {"sh": self.fixed(fix, **{held: "held by " + child})}])
        log = self.shell_log(out); self.assertEqual([l["code"] for l in log], [0, 1, 1, 1, 0])
        self.assertIn("%s is not a task split off from %s, so it can't hold %s; the tasks that can are: %s" % (found, t, held, child), log[1]["out"])
        self.assertIn("which is no task", log[2]["out"]); self.assertIn("%s is not a task split off from %s" % (fix, t), log[3]["out"])
        self.assertIn(messages.ANSWER_FINDINGS.format(ids="%s, %s" % tuple(sorted((held, wrong))), reviewed=t, children=child), self.fake(out)["stdin"])
        f = {f["id"]: f for f in self.findings(t)}
        self.assertEqual((f[held]["state"], f[held]["fix_task_id"], f[held]["answer"]), ("accepted", child, "held"))
        self.assertEqual([h["id"] for h in reviews.holding(self.store, t)], [wrong])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": wrong, "state": "resolved", "note": "ok"}]})
        reviews.review(self.store, t); self.assertNotIn(held, self.asked()[0]["prompt"])
        self.assertEqual(reviews.holding(self.store, t), []); self.assertEqual(self.stage(t), "Waiting for the next batch")
        taken = self.store.all("SELECT id, task_id, severity, text FROM findings WHERE id = %s", held)
        mine = tasks.get(self.store, child)                                             # what the task that holds it is given
        said = context.first_message(self.store, tasks.Board(self.store), mine, mine["owner"])
        self.assertIn(messages.HELD_FINDINGS.format(reviewed=t, list=context.finding_list(taken)), said)
        self.assertIn("%s (P1). The knockback is not asserted" % held, said)
        self.assertIn(reviews.HELD.format(reviewed=t, list=context.finding_list(taken)), reviews.prompt(self.store, mine, True))
        self.assertNotIn("## Findings this task took over", reviews.prompt(self.store, tasks.get(self.store, t), True))

    def test_a_fixing_session_stopped_after_it_answered_changes_no_finding_and_its_retry_is_sent_each_again(self):
        """spec: reviews 2.17"""
        for ending in ("done", "split"):
            with self.subTest(ending=ending): self.stopped_after(ending)

    def stopped_after(self, ending):
        """A fixing session ends with board done or board split, answering one finding held by a task split off, and is
        stopped before the runner reads its ending; George starts it again."""
        import sys, time
        t, child = self.split_pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "The knockback is not asserted"), finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        held = [f["id"] for f in self.findings(t) if "knockback" in f["text"]][0]
        before = {f["id"]: (f["state"], f["fix_task_id"], f["answer"]) for f in self.findings(t)}
        def ends():
            done = self.fixed(fix, **{held: "held by " + child})
            if ending == "done": return done
            return "board split --title 'The rest' --body 'The rest of it.' --why 'Cut here' --checked 'The sign'" + done[done.index(" --answer"):]
        self.assertIn("board " + ending, ends())
        self.steps([{"sh": FIX}, {"sh": ends()}, {"sleep": 60}])
        p = subprocess.Popen([sys.executable, "-m", "board.cli", "start", fix, "--here"], cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.addCleanup(p.wait); self.addCleanup(p.kill)
        end = time.time() + 30                                                        # wait until it has declared its ending, answers and all
        while not self.store.one("SELECT 1 AS x FROM runs WHERE task_id = %s AND declared = %s AND answers IS NOT NULL", fix, ending):
            self.assertLess(time.time(), end, "the session never declared " + ending); time.sleep(0.1)
        runner.stop(self.store, fix); p.wait(10)
        self.assertEqual(self.row(fix)["status"], "open")
        self.assertEqual({f["id"]: (f["state"], f["fix_task_id"], f["answer"]) for f in self.findings(t)}, before)    # nothing moved, nothing answered
        self.assertEqual(sorted(h["id"] for h in reviews.holding(self.store, t)), sorted(before))
        tasks.flag(self.store, fix, None)                                             # George clears the stop and starts it again
        out = self.run_task(fix, [{"sh": ends()}])                                    # the retry is sent, and answers, both again
        self.assertIn(messages.ANSWER_FINDINGS.format(ids=", ".join(sorted(before)), reviewed=t, children=child), self.fake(out)["stdin"])
        self.assertEqual(out["ended"], ending)
        f = {f["id"]: f for f in self.findings(t)}
        self.assertEqual((f[held]["state"], f[held]["fix_task_id"], f[held]["answer"]), ("accepted", child, "held"))

    def test_the_reviewer_reads_each_answer_beside_its_finding_and_judges_it(self):
        """spec: reviews 2.14, 2.6; line: reviews.py ANSWER_FIXED, ANSWER_NOT, NO_ANSWER"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P1", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; a, b = [f["id"] for f in self.findings(t) if "sign" in f["text"]][0], [f["id"] for f in self.findings(t) if "edge" in f["text"]][0]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, **{b: "does not apply: no input reaches it"})}])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": a, "state": "resolved", "note": "ok"}, {"id": b, "state": "open", "note": "it does"}]})
        second = reviews.review(self.store, t); said = self.asked()[0]["prompt"]
        self.assertIn("(Assets/Combo.cs:12)  Detail of Wrong sign\n  " + reviews.ANSWER_FIXED, said)
        self.assertIn("Detail of An edge case\n  " + reviews.ANSWER_NOT.format(note="no input reaches it"), said)
        self.assertEqual({f["id"]: f["state"] for f in self.findings(t)}, {a: "fixed", b: "open"})       # the reviewer judges, not the author
        self.assertIsNone({f["id"]: f for f in self.findings(t)}[b]["answer"])                    # sent back again: no answer until the next fix's
        tasks.done(self.store, second["fix_task"], "George closed it.")                       # outside a session, nothing need be answered
        self.answers(CLEAN); reviews.review(self.store, t)
        self.assertIn("Detail of An edge case\n  " + reviews.NO_ANSWER, self.asked()[0]["prompt"])

    def test_a_fixing_session_is_given_each_earlier_round_what_the_review_after_it_said_and_what_its_fix_said(self):
        """spec: reviews 2.16; line: messages.py EARLIER_ROUNDS, EARLIER_ROUND, NEXT_RESOLVED, NEXT_OPEN, FIX_SAID_NOTHING"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P1", "An edge case")], "earlier": []})
        first = reviews.review(self.store, t)["fix_task"]
        a = [f["id"] for f in self.findings(t) if "sign" in f["text"]][0]; b = [f["id"] for f in self.findings(t) if "edge" in f["text"]][0]
        out = self.run_task(first, [{"sh": FIX}, {"sh": self.fixed(first, "Sign flipped; edge guarded.")}])
        self.assertNotIn("sent work back before this round", self.fake(out)["stdin"])      # a first round's fix: none
        self.answers({"summary": "s", "findings": [finding("P1", "The guard skips zero")],
                      "earlier": [{"id": a, "state": "resolved", "note": "The sign is right now."}, {"id": b, "state": "open", "note": "A stun of 0 still gets through."}]})
        second = reviews.review(self.store, t)["fix_task"]
        out = self.run_task(second, [{"sh": FIX}, {"sh": self.fixed(second)}])
        said = self.fake(out)["stdin"]
        lines = {a: [messages.EARLIER_FINDING.format(id=a, severity="P1", title="Wrong sign (Assets/Combo.cs:12)"),
                     messages.NEXT_RESOLVED.format(note="The sign is right now.")],
                 b: [messages.EARLIER_FINDING.format(id=b, severity="P1", title="An edge case (Assets/Combo.cs:12)"),
                     messages.NEXT_OPEN.format(note="A stun of 0 still gets through.")]}
        round1 = messages.EARLIER_ROUND.format(round=1, fix=first, outcome="Sign flipped; edge guarded.",
                                               findings="\n".join(lines[a] + lines[b] if a < b else lines[b] + lines[a]))
        self.assertIn(messages.EARLIER_ROUNDS.format(reviewed=t, rounds=round1), said)
        with self.store.change("test.blank", second) as (cur, _): cur.execute("UPDATE tasks SET outcome = NULL WHERE id = %s", (second,))
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": b, "state": "open", "note": "Still."}, {"id": [f["id"] for f in self.findings(t) if "zero" in f["text"]][0], "state": "open", "note": "Still."}]})
        third = reviews.review(self.store, t)["fix_task"]
        given = context.first_message(self.store, tasks.Board(self.store), tasks.get(self.store, third), "qa")
        self.assertIn(round1, given); self.assertIn("Round 2, fixed in %s:" % second, given)
        self.assertIn("Its fix said: " + messages.FIX_SAID_NOTHING, given)
        self.assertNotIn("fixed in %s:" % third, given)

    def test_a_fixing_session_is_told_which_task_now_holds_an_earlier_finding_a_split_off_task_took(self):
        """spec: reviews 2.16; line: messages.py NOW_HELD"""
        t, child = self.split_pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "The knockback is not asserted"), finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        held = [f["id"] for f in self.findings(t) if "knockback" in f["text"]][0]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, **{held: "held by " + child})}])
        wrong = [f["id"] for f in self.findings(t) if "sign" in f["text"]][0]
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": wrong, "state": "open", "note": "Still wrong."}]})
        second = reviews.review(self.store, t)["fix_task"]
        given = context.first_message(self.store, tasks.Board(self.store), tasks.get(self.store, second), "qa")
        self.assertIn(messages.EARLIER_FINDING.format(id=held, severity="P1", title="The knockback is not asserted (Assets/Combo.cs:12)")
                      + "\n" + messages.NOW_HELD.format(task=child), given)
        self.assertIn(messages.NEXT_OPEN.format(note="Still wrong."), given)

    def test_a_review_that_read_past_the_merge_records_what_it_said_as_the_board_took_it(self):
        """spec: reviews 2.16, 3.13"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; fid = self.findings(t)[0]["id"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": fid, "state": "resolved", "note": "ok"}]})
        with mock.patch.object(reviews, "_merged", return_value={"state": "MERGED", "headRefOid": "0" * 40}), \
             mock.patch.object(workspace, "merged_in", return_value=False):
            reviews.review(self.store, t)
        e = json.loads(self.store.one("SELECT details FROM events WHERE kind = 'review.done' AND task_id = %s ORDER BY id DESC LIMIT 1", t)["details"])
        self.assertEqual(e["earlier"], [{"id": fid, "state": "open", "note": "ok"}])
        self.assertEqual(self.findings(t)[0]["state"], "open")


class Loops(ReviewCase):
    def test_a_fix_task_starts_on_its_own_while_a_seat_is_free_and_the_follow_up_of_a_merge_does_not(self):
        """spec: reviews 2.10; spec: runner 1.6"""
        os.environ["BOARD_STARTS"] = "inline"
        try:
            t = self.pushed(by="autopilot")
            tasks.set_orders(self.store, t, "off")                                         # a fix starts with the tree switched off: runner 1.6
            self.answers({"summary": "s", "findings": [finding("P2", "An edge case")], "earlier": []})
            seats = [locks.take(locks.seat(n), task="t-zzzz") for n in (1, 2, 3)]          # every seat taken: it waits
            try: fix = reviews.review(self.store, t)["fix_task"]; self.assertEqual(runner.started(runner.dispatch(self.store)), [])
            finally:
                for s in seats: s.release()
            self.steps([{"sh": FIX}, {"sh": self.fixed(fix)}])
            self.assertEqual(runner.started(runner.dispatch(self.store)), ["%s started on its own: it fixes what was sent back on %s" % (fix, t)])
            run = self.store.one("SELECT started_by FROM runs WHERE task_id = %s", fix)
            self.assertEqual((self.row(fix)["status"], run["started_by"]), ("review", "autopilot"))     # as by whoever started the task
            self.answers({"summary": "s", "findings": [], "earlier": [{"id": self.findings(t)[0]["id"], "state": "open"}]})
            self.assertIsNone(reviews.review(self.store, t)["follow_up"])                      # round 2: the P2 left stays open on the task
            records.set_setting(self.store, "seats", "3"); os.environ["BOARD_STARTS"] = "off"
            self.answers({"summary": "s", "findings": [finding("P1", "A crash")], "earlier": []})
            again = reviews.review(self.store, t)["fix_task"]
            self.assertEqual(runner.started(runner.dispatch(self.store)), []); self.assertEqual(self.row(again)["status"], "open")    # switched off: nothing starts
            os.environ["BOARD_STARTS"] = "inline"; self.pr(t, state="MERGED"); landing.land(self.store)
            follow = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)["id"]   # the merge's follow-up takes the P2 left
            self.assertEqual(runner.started(runner.dispatch(self.store)), []); self.assertEqual(self.row(follow)["status"], "open")   # it waits for a start
        finally:
            os.environ["BOARD_STARTS"] = "off"


class Landing(ReviewCase):
    def test_a_merged_pull_request_closes_its_task_and_its_fix_tasks_and_the_workspace_goes(self):
        """spec: reviews 3.1"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P2", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.assertEqual(landing.land(self.store), [])
        head = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED", headRefOid=head)                                # George merges it, the fix not yet made
        did = landing.land(self.store); follow = self.findings(t)[0]["fix_task_id"]
        self.assertEqual(did, ["%s: pull request 1 is merged; the task is closed" % t,
                               "%s: findings were still open when pull request 1 merged; they are filed as %s" % (t, follow),
                               "removed the workspace " + os.path.join(self.workspaces, t)])
        row, f = self.row(t), self.row(fix)
        self.assertEqual((row["status"], row["outcome"]), ("closed", "The assertion is in.")); self.assertIsNotNone(row["closed_at"])
        self.assertEqual((f["status"], f["outcome"]), ("closed", "Not done: pull request 1 was merged before this fix was finished; its findings are in %s." % follow))
        self.assertFalse(os.path.exists(os.path.join(self.workspaces, t))); self.assertEqual(landing.land(self.store), [])

    def test_a_fix_pushed_after_its_pull_request_merged_closes_as_not_done(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        merged = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED", headRefOid=merged)                               # George merges it by hand first
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])                  # then the fix commits and pushes
        tip = sh(self.origin, "git rev-parse refs/heads/" + self.row(t)["branch"])
        self.assertNotEqual(tip, merged); self.assertEqual(self.row(fix)["status"], "review")
        did = landing.land(self.store)
        follow = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)["id"]
        self.assertIn("%s: findings were still open when pull request 1 merged; they are filed as %s" % (t, follow), did)
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.NOT_DONE))
        self.assertIn("merged without this fix's commit " + tip[:10], f["outcome"]); self.assertIn(follow, f["outcome"])
        self.assertEqual((self.stage(fix), self.stage(t)), ("Closed, not done", "Done"))

    def test_a_fix_pushed_before_its_pull_request_merged_closes_as_merged(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, outcome="The sign is right.")}])
        tip = sh(self.origin, "git rev-parse refs/heads/" + self.row(t)["branch"])
        self.pr(t, state="MERGED", headRefOid=tip)                                  # the merge took the fix
        landing.land(self.store)
        f = self.row(fix)
        self.assertEqual((f["status"], f["outcome"]), ("closed", "The sign is right."))
        self.assertNotEqual(self.stage(fix), "Closed, not done")

    def test_with_one_fix_merged_and_a_second_pushed_after_the_merge_only_the_second_closes_as_not_done(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        first = reviews.review(self.store, t)["fix_task"]; p1 = self.findings(t)[0]["id"]
        self.run_task(first, [{"sh": FIX}, {"sh": self.fixed(first, outcome="The sign is right.")}])
        self.answers({"summary": "s", "findings": [finding("P1", "Off by one")], "earlier": [{"id": p1, "state": "resolved", "note": "fixed"}]})
        second = reviews.review(self.store, t)["fix_task"]
        branch = self.row(t)["branch"]; merged = sh(self.origin, "git rev-parse refs/heads/" + branch)
        self.pr(t, state="MERGED", headRefOid=merged)                               # George merges at the first fix's head
        self.run_task(second, [{"sh": FIX}, {"sh": self.fixed(second)}])
        late = sh(self.origin, "git rev-parse refs/heads/" + branch)                # the second round pushes after the merge
        self.assertNotEqual(late, merged)
        self.assertEqual((self.row(first)["status"], self.row(second)["status"]), ("review", "review"))
        landing.land(self.store)
        a, b = self.row(first), self.row(second)
        self.assertEqual((a["status"], a["outcome"]), ("closed", "The sign is right."))
        self.assertEqual(b["status"], "closed"); self.assertTrue(b["outcome"].startswith(landing.NOT_DONE), b["outcome"])
        self.assertIn("merged without this fix's commit " + late[:10], b["outcome"])
        self.assertEqual((self.stage(first), self.stage(second), self.stage(t)), ("Done", "Closed, not done", "Done"))

    def fix_after_a_headless_merge(self, pull_ref: bool):
        """A pull request merged at a head GitHub does not say, a fix pushed after it, and the branch gone from GitHub;
        pull_ref: GitHub keeps the merged head on the pull request's ref. Returns the fix and the commit it pushed."""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        merged = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED")                                                  # merged by hand at a head GitHub does not say
        if pull_ref: sh(self.origin, "git update-ref refs/pull/1/head " + merged)
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])                  # then the fix pushes
        branch = self.row(t)["branch"]; pushed = sh(self.origin, "git rev-parse refs/heads/" + branch)
        self.assertNotEqual(pushed, merged)
        sh(self.origin, "git update-ref -d refs/heads/" + branch)                   # and the branch is gone from GitHub
        landing.land(self.store)
        return fix, pushed

    def test_a_fix_pushed_after_a_merge_whose_head_only_the_pull_request_s_ref_keeps_closes_as_not_done(self):
        """spec: reviews 3.13"""
        fix, pushed = self.fix_after_a_headless_merge(pull_ref=True)
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.NOT_DONE), f["outcome"])
        self.assertIn("merged without this fix's commit " + pushed[:10], f["outcome"])
        self.assertEqual(self.stage(fix), "Closed, not done")

    def test_a_fix_after_a_merge_whose_head_can_t_be_had_closes_as_not_known(self):
        """spec: reviews 3.13"""
        fix, pushed = self.fix_after_a_headless_merge(pull_ref=False)               # a squash leaves main no ancestry to go by
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.UNKNOWN), f["outcome"])
        self.assertIn("GitHub does not say what it merged, and main does not hold this fix's commit " + pushed[:10], f["outcome"])
        self.assertEqual(self.stage(fix), "Closed, not known if done")

    def test_a_review_of_a_fix_pushed_after_the_merge_resolves_nothing_and_its_finding_goes_to_the_follow_up(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; p1 = self.findings(t)[0]["id"]
        merged = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED", headRefOid=merged)                               # George merges with the P1 open
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])                  # the fix pushes after the merge
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": p1, "state": "resolved", "note": "ok"}]})
        out = reviews.review(self.store, t)                                         # its re-review runs before landing
        self.assertIsNone(out["fix_task"]); self.assertEqual(self.findings(t)[0]["state"], "open")     # read past the merge: not resolved
        landing.land(self.store)
        follow = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)["id"]
        self.assertEqual([(f["id"], f["state"], f["fix_task_id"]) for f in self.findings(t)], [(p1, "accepted", follow)])
        self.assertTrue(self.row(fix)["outcome"].startswith(landing.NOT_DONE))

    def legacy_fix(self, t):
        """A fix pushed and waiting for its review whose run.end, from before the board kept it, names no commit.
        Returns the fix and the commit it pushed."""
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, outcome="The sign is right.")}])
        e = self.store.one("SELECT id, details FROM events WHERE kind = 'run.end' AND task_id = %s ORDER BY id DESC LIMIT 1", fix)
        details = json.loads(e["details"]); pushed = details.pop("commit")
        with self.store.change("test.forget", fix) as (cur, _): cur.execute("UPDATE events SET details = %s WHERE id = %s", (json.dumps(details), e["id"]))
        self.ended(fix, self.moved(t) + 1)                                          # its session ended a second after its push
        self.assertEqual(self.row(fix)["status"], "review")
        return fix, pushed

    def moved(self, t) -> int:
        """When the task's branch last moved in the board's checkout, as its reflog says, in whole seconds."""
        return int(sh(workspace.repo_of(self.store, self.row(t)), "git log -g -1 --date=unix --format=%gd refs/heads/" + self.row(t)["branch"]).split("@{")[1].rstrip("}"))

    def ended(self, fix, second: int):
        with self.store.change("test.ended", fix) as (cur, _):
            cur.execute("UPDATE runs SET ended_at = %s WHERE task_id = %s AND kind = 'work'",
                        (datetime.datetime.fromtimestamp(second, datetime.timezone.utc).replace(tzinfo=None), fix))

    def elsewhere(self, of, *refs):
        """A commit on top of another, made in a checkout of GitHub's other than the board's and pushed to refs there.
        Returns it."""
        other = os.path.join(self.tmp, "elsewhere")
        if not os.path.exists(other): sh(self.tmp, "git clone -q %s elsewhere" % self.origin)
        sh(other, "git fetch -q origin %s && git checkout -q --detach %s && echo more >> work.txt && git add -A && git commit -qm more" % (of, of))
        for ref in refs: sh(other, "git push -q origin HEAD:" + ref)
        return sh(other, "git rev-parse HEAD")

    def test_a_fix_whose_commit_was_not_kept_is_found_from_the_branch_s_history_when_its_branch_is_gone(self):
        """spec: reviews 3.13"""
        t = self.pushed(); fix, pushed = self.legacy_fix(t)
        repo = workspace.repo_of(self.store, self.row(t))
        head = self.elsewhere(pushed, "refs/pull/1/head")                           # the pull request's head moved on past the fix, elsewhere
        self.assertNotEqual(subprocess.run(["git", "cat-file", "-e", head], cwd=repo, capture_output=True).returncode, 0)
        self.pr(t, state="MERGED")                                                  # squash-merged there, with the fix in it, at a head GitHub does not say
        sh(self.origin, "git update-ref -d refs/heads/" + self.row(t)["branch"])    # and the branch deleted: only the pull request's ref holds what merged
        landing.land(self.store)
        self.assertEqual((self.row(fix)["status"], self.row(fix)["outcome"]), ("closed", "The sign is right."))
        self.assertEqual(self.stage(fix), "Done")

    def test_a_fix_whose_commit_was_not_kept_is_found_in_a_merged_head_github_names_but_no_ref_holds(self):
        """spec: reviews 3.13"""
        t = self.pushed(); fix, pushed = self.legacy_fix(t)
        repo = workspace.repo_of(self.store, self.row(t))
        head = self.elsewhere(pushed, "refs/kept/elsewhere")                        # a head past the fix, on no ref a fetch brings
        self.assertNotEqual(subprocess.run(["git", "cat-file", "-e", head], cwd=repo, capture_output=True).returncode, 0)
        self.pr(t, state="MERGED", headRefOid=head)                                 # squash-merged at it; GitHub names it
        sh(self.origin, "git update-ref -d refs/heads/" + self.row(t)["branch"])
        landing.land(self.store)
        self.assertEqual((self.row(fix)["status"], self.row(fix)["outcome"]), ("closed", "The sign is right."))

    def test_a_fix_whose_commit_was_not_kept_and_whose_branch_moved_in_the_second_its_session_ended_closes_as_not_known(self):
        """spec: reviews 3.13"""
        t = self.pushed(); fix, pushed = self.legacy_fix(t)
        folder = os.path.join(self.workspaces, t)
        sh(folder, "echo later >> work.txt && git commit -qam later")              # the board's branch moves on, not pushed
        later = sh(folder, "git rev-parse HEAD")
        self.ended(fix, self.moved(t))                                              # in the second the session's end was kept in
        self.pr(t, state="MERGED", headRefOid=pushed)                               # squash-merged with the fix in it
        landing.land(self.store)
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.UNKNOWN), f["outcome"])
        self.assertNotIn(later[:10], f["outcome"]); self.assertEqual(self.stage(fix), "Closed, not known if done")

    def test_a_fix_whose_commit_can_t_be_told_closes_as_not_known_never_as_not_done(self):
        """spec: reviews 3.13; line: landing.py UNKNOWN"""
        t = self.pushed(); fix, pushed = self.legacy_fix(t)
        self.pr(t, state="MERGED", headRefOid=pushed)                               # squash-merged with the fix in it
        branch = self.row(t)["branch"]
        sh(workspace.repo_of(self.store, self.row(t)), "git reflog expire --expire=now refs/heads/" + branch)   # nothing says what it pushed
        later = self.elsewhere(pushed, "refs/heads/" + branch)                      # and the branch, kept, has moved on since
        landing.land(self.store)
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.UNKNOWN), f["outcome"])
        self.assertIn("the commit it pushed was not kept", f["outcome"]); self.assertNotIn(later[:10], f["outcome"])
        self.assertEqual(self.stage(fix), "Closed, not known if done"); self.assertEqual(page.kind(self.stage(fix)), "waiting")

    def test_the_comment_of_a_review_read_past_the_merge_says_what_the_board_took(self):
        """spec: reviews 2.8, 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; p1 = self.findings(t)[0]["id"]
        merged = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED", headRefOid=merged)
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": p1, "state": "resolved", "note": "ok"}]})
        reviews.review(self.store, t)
        said = self.pr(t)["comments"][-1]
        self.assertIn("- earlier finding %s: open. The reviewer read it as resolved, at a commit the merge did not take." % p1, said)
        self.assertIn("is not in what pull request 1 merged, so it resolves nothing.", said)
        self.assertIn("The findings still open go to one follow-up task as the task closes.", said)
        self.assertNotIn("Nothing holds this pull request.", said); self.assertNotIn(": resolved.", said)

    def test_a_review_whose_pull_request_merged_at_a_head_it_has_not_fetched_fetches_it_before_it_decides(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; p1 = self.findings(t)[0]["id"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        read = sh(self.origin, "git rev-parse refs/heads/" + self.row(t)["branch"])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": p1, "state": "resolved", "note": "ok"}]})
        real = reviews.ask
        def pushed_meanwhile(*a):                  # while it reads, a later commit is pushed elsewhere and merged
            head = self.elsewhere(read, "refs/heads/" + self.row(t)["branch"], "refs/pull/1/head")
            self.pr(t, state="MERGED", headRefOid=head); return real(*a)
        with mock.patch.object(reviews, "ask", pushed_meanwhile): reviews.review(self.store, t)
        self.assertEqual(self.findings(t)[0]["state"], "fixed")
        said = self.pr(t)["comments"][-1]
        self.assertIn("- earlier finding %s: resolved." % p1, said); self.assertNotIn("resolves nothing", said)

    def test_a_review_that_can_t_tell_whether_what_it_read_merged_says_so_and_resolves_nothing(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; p1 = self.findings(t)[0]["id"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.pr(t, state="MERGED", headRefOid="1" * 40)                             # a head nowhere to be fetched
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": p1, "state": "resolved", "note": "ok"}]})
        reviews.review(self.store, t)
        self.assertEqual(self.findings(t)[0]["state"], "open")
        said = self.pr(t)["comments"][-1]
        self.assertIn("- earlier finding %s: open. The reviewer read it as resolved, at a commit not shown to be in what merged." % p1, said)
        self.assertIn("is in what pull request 1 merged can't be told from here, so it resolves nothing.", said)
        self.assertNotIn("the merge did not take", said); self.assertNotIn("is not in what pull request", said)

    def test_a_finding_resolved_past_the_merge_while_github_was_away_is_open_again_when_the_task_closes(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; p1 = self.findings(t)[0]["id"]
        merged = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED", headRefOid=merged)
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": p1, "state": "resolved", "note": "ok"}]})
        os.environ["FAKE_GH_FAIL"] = "1"                                            # the review can't ask whether it merged
        try: reviews.review(self.store, t)
        finally: del os.environ["FAKE_GH_FAIL"]
        self.assertEqual(self.findings(t)[0]["state"], "fixed")
        landing.land(self.store)                                                    # landing checks what the review read against what merged
        follow = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)["id"]
        self.assertEqual([(f["id"], f["state"], f["fix_task_id"]) for f in self.findings(t)], [(p1, "accepted", follow)])
        e = self.store.one("SELECT details FROM events WHERE kind = 'task.landed' AND task_id = %s", t)
        self.assertEqual(json.loads(e["details"])["reopened"], [p1])

    def test_a_pull_request_merged_with_findings_open_leaves_each_in_one_follow_up_and_a_second_pass_files_nothing(self):
        """spec: reviews 3.13; line: landing.py NOT_DONE"""
        t = self.pushed(); tasks.set_priority(self.store, t, 1)
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P3", "A nicer name")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]; open_ = sorted(f["id"] for f in self.findings(t))
        self.run_task(fix, [{"sh": "board ask --title 'Which sign?' --body 'Up or down.'"}])       # the fix stops to ask
        self.pr(t, state="MERGED")                                                                # George merges it by hand
        did = landing.land(self.store)
        follow = [c for c in self.store.all("SELECT * FROM tasks WHERE parent_id = %s AND origin = 'found'", t)]
        self.assertEqual(len(follow), 1); follow = follow[0]
        self.assertIn("%s: findings were still open when pull request 1 merged; they are filed as %s" % (t, follow["id"]), did)
        self.assertEqual((follow["owner"], follow["repo"], follow["status"]), ("qa", self.row(t)["repo"], "open"))
        self.assertEqual(tasks.Board(self.store).inherited(follow["id"], "priority"), 1)
        for f in self.findings(t):
            self.assertIn("%s (%s). %s" % (f["id"], f["severity"], f["text"]), follow["body"])
            self.assertEqual((f["state"], f["fix_task_id"]), ("accepted", follow["id"]))
        self.assertEqual(sorted(f["id"] for f in self.findings(t)), open_)
        self.assertEqual(self.store.all("SELECT id FROM findings WHERE task_id = %s AND state = 'open'", t), [])
        self.assertEqual((self.row(t)["status"], self.row(fix)["status"]), ("closed", "closed"))
        self.assertTrue(self.row(fix)["outcome"].startswith(landing.NOT_DONE))                     # the unfinished fix is not shown as done work
        self.assertEqual((self.stage(fix), self.stage(t)), ("Closed, not done", "Done"))
        self.assertEqual(page.kind(self.stage(fix)), "waiting")
        e = self.store.one("SELECT details FROM events WHERE kind = 'task.landed' AND task_id = %s", t)
        self.assertEqual(json.loads(e["details"])["follow_up"], follow["id"])
        self.assertEqual(landing.land(self.store), [])
        self.assertEqual(len(self.store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)), 1)

    def test_a_pull_request_merged_while_its_review_reads_it_closes_only_once_the_review_has_recorded_its_findings(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        real, passes = reviews.ask, []
        def merged_meanwhile(*a):                                                                 # George merges while the reviewer reads
            self.pr(t, state="MERGED"); passes.append(landing.land(self.store))
            return real(*a)
        with mock.patch.object(reviews, "ask", merged_meanwhile): out = reviews.review(self.store, t)
        self.assertIn("%s: pull request 1 is merged; the task closes once review on it ends" % t, passes[0])
        self.assertEqual(self.row(t)["status"], "review")
        did = landing.land(self.store)
        follow = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)["id"]
        self.assertIn("%s: findings were still open when pull request 1 merged; they are filed as %s" % (t, follow), did)
        self.assertEqual([(f["state"], f["fix_task_id"]) for f in self.findings(t)], [("accepted", follow)])
        self.assertIsNone(out["fix_task"])                                                        # merged: nothing goes back on its branch
        self.assertEqual(self.row(t)["status"], "closed")

    def test_a_review_of_a_task_closed_while_it_read_leaves_its_findings_in_a_follow_up(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        real = reviews.ask
        def closed_meanwhile(*a):
            with self.store.change("task.closed", t) as (cur, _): cur.execute("UPDATE tasks SET status = 'closed' WHERE id = %s", (t,))
            return real(*a)
        with mock.patch.object(reviews, "ask", closed_meanwhile): out = reviews.review(self.store, t)
        self.assertIsNone(out["fix_task"]); self.assertIsNotNone(out["follow_up"])
        self.assertEqual([(f["state"], f["fix_task_id"]) for f in self.findings(t)], [("accepted", out["follow_up"])])
        self.assertEqual(self.store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t), [])

    def test_a_task_closed_by_hand_while_its_open_pull_request_is_read_is_not_said_to_have_merged(self):
        """spec: reviews 3.13"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        real = reviews.ask
        def done_meanwhile(*a):
            tasks.done(self.store, t, "George closed it."); return real(*a)
        with mock.patch.dict(os.environ, {"BOARD_RUN": "", "BOARD_TASK": ""}), mock.patch.object(reviews, "ask", done_meanwhile):
            out = reviews.review(self.store, t)
        self.assertEqual(self.pr(t).get("state", "OPEN"), "OPEN")                     # the fake says OPEN unless told
        follow = self.row(out["follow_up"])
        self.assertNotIn("was merged", follow["body"]); self.assertTrue(follow["title"].startswith("Findings left open when this closed: "))
        self.assertIn("%s was closed while its pull request 1 was in review, and GitHub did not show it merged" % t, follow["body"])
        self.assertEqual([(f["state"], f["fix_task_id"]) for f in self.findings(t)], [("accepted", follow["id"])])
        self.assertIn("The task was closed with findings still open; they are filed as task %s." % follow["id"], self.pr(t)["comments"][-1])

    def test_a_finding_a_split_off_task_holds_stays_there_when_the_pull_request_merges_and_a_p2_left_open_goes_to_the_follow_up(self):
        """spec: reviews 3.13, 2.16"""
        t, child = self.split_pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "The knockback is not asserted"), finding("P2", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        held = [f["id"] for f in self.findings(t) if "knockback" in f["text"]][0]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix, **{held: "held by " + child})}])
        edge = [f["id"] for f in self.findings(t) if "edge" in f["text"]][0]
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": edge, "state": "open", "note": "still there"}]})
        self.assertIsNone(reviews.review(self.store, t)["follow_up"])
        self.assertEqual({f["id"]: (f["state"], f["fix_task_id"]) for f in self.findings(t)}, {held: ("accepted", child), edge: ("open", fix)})
        self.pr(t, state="MERGED")
        landing.land(self.store)
        follow = [r["id"] for r in self.store.all("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'found'", t)]
        self.assertEqual(len(follow), 1)
        self.assertEqual({f["id"]: (f["state"], f["fix_task_id"]) for f in self.findings(t)}, {held: ("accepted", child), edge: ("accepted", follow[0])})

    def test_a_pull_request_merged_with_no_finding_open_files_nothing(self):
        """spec: reviews 3.13"""
        t = self.reviewed("Add the stun assertion"); self.pr(t, state="MERGED")
        self.assertEqual(landing.land(self.store)[:1], ["%s: pull request 1 is merged; the task is closed" % t])
        self.assertEqual(self.store.all("SELECT id FROM tasks WHERE parent_id = %s", t), [])
        self.assertNotIn("follow_up", json.loads(self.store.one("SELECT details FROM events WHERE kind = 'task.landed' AND task_id = %s", t)["details"]))

    def test_a_pull_request_closed_without_merging_reopens_its_task_flagged(self):
        """spec: reviews 3.2"""
        t = self.pushed(); self.pr(t, state="CLOSED")
        self.assertIn("was closed without merging", landing.land(self.store)[0])
        self.assertEqual((self.row(t)["status"], self.row(t)["flag"]), ("open", "closed without merging: pull request 1 was closed"))
        self.assertTrue(os.path.exists(os.path.join(self.workspaces, t, "work.txt")))

    def test_a_pull_request_closed_without_merging_keeps_its_fix_in_review(self):
        """spec: reviews 3.2"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.assertEqual(self.row(fix)["status"], "review")
        self.pr(t, state="CLOSED")
        self.assertIn("was closed without merging", landing.land(self.store)[0])
        self.assertEqual(self.row(t)["status"], "open")
        self.assertEqual((self.row(fix)["status"], self.row(fix)["outcome"]), ("review", "Fixed."))     # the task may push it again

    def test_a_task_closed_by_board_done_closes_its_fixes_as_not_done(self):
        """spec: reviews 3.18"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P2", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.assertEqual(self.row(fix)["status"], "review")
        self.pr(t, state="CLOSED"); landing.land(self.store)
        tasks.done(self.store, t, "Dropped: the change is not wanted.")
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.NOT_DONE), f["outcome"])
        self.assertIn("%s was closed without its pull request, 1, being merged" % t, f["outcome"])
        self.assertEqual(self.stage(fix), "Closed, not done")

    def test_a_task_whose_session_ends_with_nothing_to_push_closes_its_fixes_as_not_done(self):
        """spec: reviews 3.18"""
        t = self.pushed(); self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": self.fixed(fix)}])
        self.assertEqual(self.row(fix)["status"], "review")
        self.pr(t, state="CLOSED"); landing.land(self.store)
        self.assertEqual(self.row(t)["status"], "open")
        tasks.flag(self.store, t, None)                                      # George looks, and lets it run again
        self.run_task(t, [{"sh": "git reset -q --hard origin/main"}, {"sh": "board done --outcome 'Dropped: the change is not wanted.'"}])
        self.assertEqual(self.row(t)["status"], "closed")                    # nothing to push: the runner closed it
        f = self.row(fix)
        self.assertEqual(f["status"], "closed"); self.assertTrue(f["outcome"].startswith(landing.NOT_DONE), f["outcome"])
        self.assertIn("%s was closed without its pull request, 1, being merged" % t, f["outcome"])
        self.assertEqual(self.stage(fix), "Closed, not done")

    def test_reviewed_pull_requests_land_together_as_one_commit_ci_tested(self):
        """spec: reviews 3.3"""
        a = self.reviewed("First", file="a.txt"); b = self.reviewed("Second", by="autopilot", file="b.txt"); c = self.pushed("Third", file="c.txt")
        self.answers({"summary": "s", "findings": [finding("P2", "An edge case")], "earlier": []})
        d = self.pushed("Fourth", file="d.txt"); reviews.review(self.store, d)                 # a finding holds this one
        before = self.main()
        did = landing.land(self.store)
        pr = self.batch_pr(); branch = pr["branch"]
        self.assertEqual(did, ["batch %s started with %s, %s (pull request 5); CI tests it once" % (branch, a, b)])     # not the unreviewed one, nor the held one
        self.assertEqual(sh(self.origin, "git log --format=%s main.." + branch).splitlines()[:2], ["Second (#2)", "First (#1)"])
        self.assertEqual(sh(self.origin, "git ls-tree --name-only %s" % branch).split(), [".gitignore", "Docs", "a.txt", "b.txt"] if ".gitignore" in sh(self.origin, "git ls-tree --name-only main") else ["Docs", "a.txt", "b.txt"])
        self.assertEqual((self.stage(a), self.stage(c)), ("Landing: in a batch CI is testing", "Waiting for its review"))
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.main(), before)      # GitHub lists no checks yet: that is not a pass
        self.batch_pr(statusCheckRollup=[{"name": CORE, "conclusion": "SUCCESS"}]); self.assertEqual(landing.land(self.store), [])     # one of the two it requires
        self.batch_pr(statusCheckRollup=[{"name": CORE, "conclusion": "SUCCESS"}, {"name": UNITY, "status": "IN_PROGRESS", "conclusion": ""}])
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.main(), before)      # CI still running: main does not move
        self.batch_pr(statusCheckRollup=GREEN)
        did = landing.land(self.store)
        self.assertEqual(did, ["batch %s landed: main is at the commit CI tested, with %s, %s" % (branch, a, b)])
        self.assertEqual(self.main(), sh(self.origin, "git rev-parse " + branch))                 # exactly the tested commit
        did = landing.land(self.store)                                                          # GitHub now shows both merged: their tasks close
        self.assertEqual(sorted(x for x in did if "is merged" in x), sorted("%s: pull request %d is merged; the task is closed" % (t, n) for t, n in ((a, 1), (b, 2))))
        self.assertEqual((self.row(a)["status"], self.row(b)["status"], self.row(c)["status"], self.row(d)["status"]), ("closed", "closed", "review", "review"))
        self.assertFalse(os.path.exists(os.path.join(self.workspaces, a)))
        records.set_setting(self.store, "batch", "off")                                         # switched off, the board lands nothing
        e = self.reviewed("Fifth", file="e.txt"); self.assertEqual([x for x in landing.land(self.store) if "batch" in x], [])
        self.assertEqual(self.stage(e), "Waiting for your merge")

    def test_a_batch_takes_a_pull_request_with_a_p2_a_later_review_left_open_and_its_stage_is_not_held(self):
        """spec: reviews 3.3, 2.5, 4.1"""
        t = self.pushed()
        self.later(t)
        self.assertEqual(len([f for f in self.findings(t) if f["severity"] == "P2" and f["state"] == "open"]), 2)
        self.assertEqual(self.stage(t), "Waiting for the next batch")
        did = landing.land(self.store); branch = self.batch_pr()["branch"]
        self.assertEqual(did, ["batch %s started with %s (pull request 2); CI tests it once" % (branch, t)])
        self.assertEqual(self.stage(t), "Landing: in a batch CI is testing")

    def test_changes_to_the_paths_only_george_merges_never_go_into_a_batch(self):
        """spec: reviews 3.4"""
        t = self.reviewed("Bump a package", by="autopilot")
        self.pr(t, files=[{"path": "Assets/Game/Core/Stun.cs"}, {"path": "Packages/manifest.json"}])
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.stage(t), "Waiting for your merge")
        self.assertEqual(landing.waits_for_george({"repo": "game"}, [{"path": "ProjectSettings/x.asset"}, {"path": ".github/workflows/ci.yml"}, {"path": "Docs/a.md"}]),
                         ["ProjectSettings/x.asset", ".github/workflows/ci.yml"])
        self.assertEqual(landing.waits_for_george({"repo": "board"}, [{"path": "board/hooks.py"}, {"path": "board/tree.py"}]), ["board/hooks.py"])
        self.pr(t, files=[{"path": "Assets/Game/Core/Stun.cs"}])
        self.assertIn("started with %s" % t, landing.land(self.store)[0])

    def test_a_pull_request_changing_a_sessions_hooks_or_the_settings_that_register_them_waits_for_george_in_both_repos(self):
        """spec: reviews 3.4"""
        records.set_setting(self.store, "board_repo", self.game)
        hooks = self.reviewed("Change the prose hook", by="autopilot", repo="board", file="a.txt")
        self.pr(hooks, files=[{"path": ".claude/hooks/prose.sh"}])
        settings = self.reviewed("Point the settings at the hook", by="autopilot", repo="board", file="b.txt")
        self.pr(settings, files=[{"path": ".claude/settings.json"}])     # the settings register the hooks: a change can switch them off
        self.assertEqual(landing.land(self.store), [])
        self.assertEqual((self.stage(hooks), self.stage(settings)), ("Waiting for your merge", "Waiting for your merge"))
        for repo in ("game", "board"):
            self.assertEqual(landing.waits_for_george({"repo": repo}, [{"path": ".claude/hooks/prose.sh"}, {"path": ".claude/settings.json"}, {"path": "Docs/a.md"}]),
                             [".claude/hooks/prose.sh", ".claude/settings.json"])
        changed = [{"path": p} for p in ("Tools/ci/check_prose.py", "Tools/ci/pre-commit", "Tools/ci/prose_lines.toml", "checks/prose_gate.py", "checks/pre-commit", "checks/lines.toml")]
        self.assertEqual(landing.waits_for_george({"repo": "game"}, changed), ["Tools/ci/check_prose.py", "Tools/ci/pre-commit"])      # the check itself:
        self.assertEqual(landing.waits_for_george({"repo": "board"}, changed), ["checks/prose_gate.py", "checks/pre-commit"])         # CI runs the branch's own
        other = self.reviewed("Change a page", by="autopilot", repo="board", file="c.txt")
        self.pr(other, files=[{"path": "Docs/a.md"}])
        did = landing.land(self.store)
        self.assertEqual(len(did), 1); self.assertIn("started with %s (pull request" % other, did[0])

    def test_a_pass_runs_every_two_minutes_on_a_timer(self):
        """spec: reviews 3.12"""
        units = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "service")
        with open(os.path.join(units, "arpg-board-land.timer")) as f: timer = f.read()
        with open(os.path.join(units, "arpg-board-land.service")) as f: service = f.read()
        self.assertIn("\nOnUnitActiveSec=2min\n", timer); self.assertRegex(service, r"\nExecStart=\S*/bin/board land\n")

    def test_a_batch_takes_the_highest_priority_first_and_leaves_out_what_will_not_merge(self):
        """spec: reviews 3.5"""
        records.set_setting(self.store, "batch_size", "2")
        a = self.reviewed("One way", file="shared.txt", text="ours"); b = self.reviewed("Another way", file="shared.txt", text="theirs")
        c = self.reviewed("Elsewhere", file="c.txt"); tasks.set_priority(self.store, c, 0)
        did = landing.land(self.store); branch = self.batch_pr()["branch"]
        self.assertEqual(did[0], "batch %s started with %s, %s (pull request 4); CI tests it once" % (branch, c, a))      # two at most, the P0 first
        self.assertEqual(batch.state(self.game)["batch"]["members"], [c, a])
        self.assertEqual([x for x in landing.land(self.store) if "batch" in x], [])                # one batch in flight at a time
        self.batch_pr(statusCheckRollup=GREEN)
        landing.land(self.store); landing.land(self.store)
        self.assertEqual((self.row(a)["status"], self.row(c)["status"], self.row(b)["status"]), ("closed", "closed", "review"))
        self.pr(b, mergeable="CONFLICTING")                                                     # b now clashes with main, as GitHub says too
        did = landing.land(self.store)
        self.assertIn("%s: its branch conflicts with main; a task to bring it up to date is filed" % b, did)
        self.assertEqual([x for x in did if "started with" in x], []); self.assertEqual(self.stage(b), "Fixes needed")
        fix = self.store.one("SELECT title, origin, owner FROM tasks WHERE parent_id = %s", b)
        self.assertEqual((fix["origin"], fix["owner"], fix["title"]), ("review", "qa", "Bring this branch up to date with main: Another way"))

    def test_a_batch_that_fails_is_run_again_then_halved_until_one_pull_request_fails_alone(self):
        """spec: reviews 3.7"""
        a = self.reviewed("First", file="a.txt"); b = self.reviewed("Second", file="b.txt")
        landing.land(self.store); first = self.batch_pr()["branch"]; before = self.main()
        bad = RED
        self.batch_pr(statusCheckRollup=bad)
        self.assertEqual(landing.land(self.store), ["batch %s failed CI (%s); it is run once more" % (first, UNITY)])
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "prs.json.reruns")) as f: self.assertEqual(f.read().split(), ["777"])
        did = landing.land(self.store)                                                          # failed again: split in two
        self.assertEqual(did[:2], ["batch %s is dropped and will be built again: it failed CI twice (%s)" % (first, UNITY),
                                   "its pull requests are tried again in two halves, to find the one that fails"])
        self.assertIn("started with %s (pull request 4)" % a, did[2]); self.assertEqual(self.main(), before)
        self.batch_pr(statusCheckRollup=GREEN)
        self.assertIn("landed", landing.land(self.store)[0])                                    # the first half was fine
        did = landing.land(self.store); self.assertIn("started with %s (pull request 5)" % b, " ".join(did))
        self.batch_pr(statusCheckRollup=bad); landing.land(self.store); did = landing.land(self.store)
        self.assertIn("%s fails CI by itself; a task to fix it is filed, and it is left out until its branch changes" % b, did)
        fix = self.store.one("SELECT id, title, body FROM tasks WHERE parent_id = %s", b)
        self.assertEqual(fix["title"], "CI fails with this change: Second"); self.assertIn(UNITY, fix["body"])
        self.assertIn("%s, the last 1 lines of its log:\n\n```\nthe log of job 1\n```" % UNITY, fix["body"])      # what the session can't read itself
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])              # set aside: no batch is built for it
        self.assertEqual((self.row(a)["status"], self.row(b)["status"], self.stage(b)), ("closed", "review", "Fixes needed"))
        self.run_task(fix["id"], [{"sh": "echo fixed >> b.txt && git add -A && git commit -qm fix && board check -- test -f b.txt"}, {"sh": "board done --outcome Fixed."}])
        self.answers(CLEAN); reviews.review(self.store, b)
        self.assertIn("started with %s" % b, " ".join(landing.land(self.store)))                 # its branch changed: it is tried again

    def test_a_pull_request_whose_own_checks_fail_goes_back_to_its_owner_once_for_each_commit(self):
        """spec: reviews 3.15"""
        t = self.reviewed("First", file="a.txt"); self.pr(t, statusCheckRollup=RED)
        did = landing.land(self.store)
        self.assertIn("%s: CI fails on pull request %s (%s); a task to fix it is filed" % (t, self.row(t)["pull_request"], UNITY), did)
        self.assertFalse(any("started" in x for x in did))                                      # a pull request whose checks fail is not batched
        fix = self.store.one("SELECT id, title, body FROM tasks WHERE parent_id = %s AND origin = 'review'", t)
        self.assertEqual(fix["title"], "CI fails on this pull request: First"); self.assertIn("the log of job 1", fix["body"])
        self.assertEqual(self.stage(t), "Fixes needed")
        landing.land(self.store)
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM tasks WHERE parent_id = %s", t)["n"], 1)      # once: its fix is under way
        self.run_task(fix["id"], [{"sh": "echo fixed >> a.txt && git add -A && git commit -qm fix && board check -- test -f a.txt"}, {"sh": "board done --outcome Fixed."}])
        self.answers(CLEAN); reviews.review(self.store, t); self.pr(t, statusCheckRollup=GREEN)
        self.assertIn("started with %s" % t, " ".join(landing.land(self.store)))                # its checks pass: it is batched

    def test_a_pull_request_is_sent_back_for_failing_ci_only_so_often_then_it_waits_for_george(self):
        """spec: reviews 3.16"""
        t = self.reviewed("First", file="a.txt")
        for n in range(2):                                                                       # ci_fixes is 2
            self.pr(t, statusCheckRollup=RED); self.assertIn("a task to fix it is filed", " ".join(landing.land(self.store)))
            fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND status = 'open'", t)["id"]
            self.run_task(fix, [{"sh": "echo %d >> a.txt && git add -A && git commit -qm fix && board check -- test -f a.txt" % n}, {"sh": "board done --outcome Fixed."}])
            self.answers(CLEAN); reviews.review(self.store, t)
        self.pr(t, statusCheckRollup=RED)
        self.assertIn("%s: CI fails on pull request %s again; it has been sent back 2 times, so it waits for George" % (t, self.row(t)["pull_request"]), landing.land(self.store))
        self.assertEqual(landing.land(self.store), [])                                          # given up on once, not again
        self.assertEqual(self.stage(t), "CI failed")
        self.assertIn(("problem", t), [(i["what"], i.get("task_id")) for i in page.needs_you(self.store)["items"]])
        b = self.reviewed("Second", file="b.txt")                                                # alone in a batch: its fix changes nothing
        landing.land(self.store); self.batch_pr(statusCheckRollup=RED); landing.land(self.store); landing.land(self.store)
        fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND status = 'open'", b)["id"]
        self.run_task(fix, [{"sh": "board check -- test -f b.txt"}, {"sh": "board done --outcome 'It passes here; nothing to change.'"}])
        self.answers(CLEAN); reviews.review(self.store, b)
        self.assertEqual(self.stage(b), "CI failed in a batch")
        self.assertIn(("problem", b), [(i["what"], i.get("task_id")) for i in page.needs_you(self.store)["items"]])
        from board import rules
        rules.add(self.store, "Copy PoE2 first.", why="George.")                                # the rules pages alone fail CI
        self.assertIn("the rules pages alone", " ".join(landing.land(self.store)))
        self.batch_pr(statusCheckRollup=RED); landing.land(self.store); landing.land(self.store)
        self.assertIn("The rules pages fail CI on their own", " ".join(i.get("why", "") for i in page.needs_you(self.store)["items"]))

    def test_a_batch_carries_what_the_games_generators_write_with_the_rules_pages_in_one_commit(self):
        """spec: reviews 3.9"""
        from board import rules
        rules.add(self.store, "One sun per zone.", area="lighting", why="PoE2's area files.", code="LT09")
        landing.land(self.store); self.batch_pr(statusCheckRollup=GREEN); landing.land(self.store)       # the pages alone land first
        made = "ls *.txt > Docs/Made.md && echo \"$BOARD_BATCH_BASE\" > Docs/Base.md && echo stray > stray.tmp"
        records.set_setting(self.store, "game_generate", made)
        a = self.reviewed("First", file="a.txt"); b = self.reviewed("Second", file="b.txt")
        lt01 = rules.propose(self.store, a, "The zone reads with the GI off.", "lighting", why="The Low bundle has no GI.", code="LT01")
        with self.store.change("test.accepted") as (cur, _):     # accepted, waiting for its task's work (as one whose test is on its branch does)
            cur.execute("UPDATE rules SET accepted_at = NOW() WHERE id = %s", (lt01,))
        did = landing.land(self.store); pr = self.batch_pr(); branch = pr["branch"]
        self.assertEqual(did, ["batch %s started with %s, %s, the rules pages and what the generators wrote (pull request %d); CI tests it once" % (branch, a, b, pr["number"])])
        log = sh(self.origin, "git log --first-parent --format=%s main.." + branch).splitlines()
        self.assertEqual(log, ["Generated by the board: what %s writes and the rules pages, from its rule records" % made, "Second (#3)", "First (#2)"])
        self.assertEqual(sorted(sh(self.origin, "git show --name-only --format= " + branch).split()),
                         ["Docs/Base.md", "Docs/Made.md", "Docs/Rules/README.md", "Docs/Rules/lighting.md", "stray.tmp"])
        self.assertEqual(sh(self.origin, "git show %s:Docs/Made.md" % branch).split(), ["a.txt", "b.txt"])
        self.assertEqual(sh(self.origin, "git show %s:Docs/Base.md" % branch).strip(), sh(self.origin, "git rev-parse %s^" % branch))      # run on the merged result
        self.assertIn("- What %s writes, run on the merged result" % made, pr["body"])
        self.assertIsNone(locks.holder(locks.BATCH_UNITY))
        self.batch_pr(statusCheckRollup=GREEN); self.assertIn("landed", landing.land(self.store)[0])
        c = self.reviewed("Third", file="c.txt"); landing.land(self.store)                                   # the checkout is kept, and cleaned between batches
        self.assertEqual(sh(self.origin, "git show %s:Docs/Made.md" % self.batch_pr()["branch"]).split(), ["a.txt", "b.txt", "c.txt"])
        self.assertTrue(os.path.isdir(os.path.join(self.workspaces, batch.GENERATED)))

    def test_a_batch_waits_while_batch_unity_is_taken(self):
        """spec: reviews 3.10"""
        records.set_setting(self.store, "game_generate", "ls *.txt > Docs/Made.md")
        a = self.reviewed("First", file="a.txt")
        held = locks.take(locks.BATCH_UNITY, task="t-zzzz")
        try:
            self.assertEqual(landing.land(self.store), ["the batch waits for batch Unity, which its generators need: batch Unity is held by t-zzzz"])
        finally:
            held.release()
        self.assertIn("started with %s and what the generators wrote" % a, landing.land(self.store)[0])

    def test_a_batch_its_generators_fail_on_is_halved_until_one_pull_request_fails_alone(self):
        """spec: reviews 3.11"""
        records.set_setting(self.store, "game_generate", "test ! -f b.txt && ls *.txt > Docs/Made.md")
        a = self.reviewed("First", file="a.txt"); b = self.reviewed("Second", file="b.txt"); before = self.main()
        did = landing.land(self.store)
        self.assertEqual(len(did), 1); self.assertIn("the generators fail on a batch of %s, %s (" % (a, b), did[0]); self.assertIn("tried again in two halves", did[0])
        self.assertIn("started with %s and what the generators wrote" % a, landing.land(self.store)[0])
        self.batch_pr(statusCheckRollup=GREEN); self.assertIn("landed", landing.land(self.store)[0])
        did = landing.land(self.store)
        self.assertIn("%s makes the generators fail by itself; a task to fix it is filed, and it is left out until its branch changes" % b, did)
        fix = self.store.one("SELECT title, body, owner FROM tasks WHERE parent_id = %s", b)
        self.assertEqual(fix["title"], "The batch's generators fail with this change: Second"); self.assertIn("test ! -f b.txt", fix["body"])
        self.assertEqual([x for x in landing.land(self.store) if "started" in x or "generators" in x], [])     # set aside until its branch changes
        self.assertNotEqual(self.main(), before)

    def test_a_batch_is_dropped_and_built_again_when_main_or_a_member_moves_under_it(self):
        """spec: reviews 3.8"""
        a = self.reviewed("First", file="a.txt"); b = self.reviewed("Second", file="b.txt")
        landing.land(self.store); first = self.batch_pr()["branch"]
        sh(self.tmp, "git clone -q origin.git other && cd other && echo by-hand > hand.txt && git add -A && git commit -qm 'George merges something by hand' && git push -q origin main")
        did = landing.land(self.store)
        self.assertEqual(did[0], "batch %s is dropped and will be built again: main moved under it" % first)
        second = self.batch_pr()["branch"]; self.assertNotEqual(first, second); self.assertIn("started with %s, %s" % (a, b), did[1])
        self.assertEqual(sh(self.origin, "git branch --list '%s'" % first), "")                    # the old batch branch is gone
        with self.store.change("test") as (cur, _):                                             # a member's work changes: say, a late fix is pushed
            cur.execute("INSERT INTO tasks (id, parent_id, origin, title, body, owner, created_by, created_at) VALUES ('t-late', %s, 'review', 'A late fix', 'Body.', 'qa', 'test', NOW())", (b,))
        self.run_task("t-late", [{"sh": "echo late >> b.txt && git add -A && git commit -qm late && board check -- test -f b.txt"}, {"sh": "board done --outcome Fixed."}])
        did = landing.land(self.store)
        self.assertEqual(did[0], "batch %s is dropped and will be built again: %s changed or closed" % (second, b))
        self.assertIn("started with %s (pull request" % a, did[1])                               # b waits for its review again; a goes on alone

    def test_two_open_branches_that_will_clash_are_named_before_either_lands(self):
        """spec: reviews 3.6"""
        def push(title, text):
            t = self.task(title); self.run_task(t, [{"sh": "echo %s > shared.txt && git add -A && git commit -qm x" % text}, {"sh": "board check -- test -f shared.txt"}, {"sh": DONE}])
            return t
        a = push("One way", "ours"); b = push("Another way", "theirs"); c = self.pushed("Elsewhere")
        did = landing.land(self.store); first, second = sorted([a, b])
        self.assertEqual([d for d in did if "clash" in d],
                         ["%s and %s will clash when both land (shared.txt). The first to land wins; the other gets a task to bring it up to date" % (first, second)])
        self.assertEqual(landing.seen(a)["clashes"], {b: ["shared.txt"]}); self.assertEqual(landing.seen(c)["clashes"], {})
        self.assertEqual([d for d in landing.land(self.store) if "clash" in d], [])    # said once


class Stages(ReviewCase):
    def test_a_task_with_a_pull_request_shows_where_it_stands(self):
        """spec: reviews 4.1"""
        t = self.pushed(); self.assertEqual(self.stage(t), "Waiting for its review")
        mine = locks.take(locks.task(t), task=t, what="review"); self.assertEqual(self.stage(t), "Being reviewed"); mine.release()
        self.answers(CLEAN); reviews.review(self.store, t)
        self.assertEqual(self.stage(t), "Waiting for the next batch")               # reviewed and clean, whoever started it
        landing.land(self.store); self.assertEqual(self.stage(t), "Landing: in a batch CI is testing")
        records.set_setting(self.store, "batch_takes", "autopilot")                  # with batches only for autopilot's work, George's waits for him
        mine = self.reviewed("George's own", file="mine.txt"); self.assertEqual(self.stage(mine), "Waiting for your merge")


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = """#!/bin/sh
# Stands in for the board's bin/board: runs the board/landed.py of the checkout it is in.
PYTHONPATH=%s exec %s "$(dirname "$0")/../board/landed.py" "$@"
"""
# Each revision of the stand-in checkout carries its own migration code: the migrations it knows end at a schema of
# its own, so the store's schema says which revision's code migrated it. It says which revision ran, too.
LANDED = """import os, sys
from board import cli, migrations
VERSION, UPTO = %r, %d
with open(os.environ["BOARD_TEST_RAN"], "a") as f: print(VERSION, *sys.argv[1:], file=f)
if sys.argv[1:] == ["migrate"] and os.path.exists(os.environ.get("BOARD_TEST_MIGRATE_FAILS", "")): sys.exit("the migration broke")
migrations.MIGRATIONS[:] = [m for m in migrations.MIGRATIONS if m[0] <= UPTO]; migrations.CURRENT = UPTO
sys.exit(cli.main(sys.argv[1:]))
"""
V1, V2 = LANDED % ("v1", 5), LANDED % ("v2", 6)
# Stands in for systemctl --user: the page's unit is in the state its file says (active when there is none). A restart
# that is to fail leaves it failed; one that works starts a new process, which says it loaded the checkout's code. Each
# process is its own invocation.
SYSTEMCTL = """#!/bin/sh
if [ "$2" = show ]; then echo "ActiveState=$(cat %(state)s 2>/dev/null || echo active)"; echo "MainPID=$(cat %(pid)s)"; echo "InvocationID=inv-$(cat %(pid)s)"; exit 0; fi
echo "$*" >> %(log)s
if [ -f %(fails)s ]; then echo failed > %(state)s; echo "Job failed" >&2; exit 1; fi
echo $(( $(cat %(pid)s) + 1 )) > %(pid)s; echo active > %(state)s
printf '{"pid": %%s, "code": "%%s"}' "$(cat %(pid)s)" "$(git -C %(repo)s rev-parse HEAD)" > %(running)s
"""
PAGE = "arpg-board-page.service"


class BoardUpdates(ReviewCase):
    def setUp(self):
        super().setUp()
        import sys
        from board import update
        self.ran = os.path.join(self.tmp, "ran.log"); self.restarts = os.path.join(self.tmp, "systemctl.log")
        self.page_state = os.path.join(self.tmp, "page.state"); self.restart_fails = os.path.join(self.tmp, "restart.fails")
        self.migrate_fails = os.path.join(self.tmp, "migrate.fails"); self.pid = os.path.join(self.tmp, "page.pid")
        self.running = update._running_path()
        fake = os.path.join(self.tmp, "systemctl")
        with open(fake, "w") as f: f.write(SYSTEMCTL % {k: shlex.quote(v) for k, v in dict(
            state=self.page_state, pid=self.pid, log=self.restarts, fails=self.restart_fails, repo=self.game, running=self.running).items()})
        os.chmod(fake, 0o755)
        os.environ.update(BOARD_TEST_RAN=self.ran, BOARD_SYSTEMCTL=fake, BOARD_TEST_MIGRATE_FAILS=self.migrate_fails)
        self.bin = BIN % (shlex.quote(ROOT), shlex.quote(sys.executable))
        records.set_setting(self.store, "board_repo", self.game); self.checkout(self.game)

    def checkout(self, folder):
        """Give a checkout the board's bin/board stand-in and the v1 board/landed.py, on main and pushed; the page runs
        its code, and the store is at v1's schema, as it was before t-a8er's schema 6."""
        os.makedirs(os.path.join(folder, "bin")); os.makedirs(os.path.join(folder, "board"))
        with open(os.path.join(folder, "bin", "board"), "w") as f: f.write(self.bin)
        with open(os.path.join(folder, "board", "landed.py"), "w") as f: f.write(V1)
        os.chmod(os.path.join(folder, "bin", "board"), 0o755)
        sh(folder, "git add -A && git commit -qm 'the board' && git push -q origin main")
        with open(self.pid, "w") as f: f.write("100\n")
        with open(self.running, "w") as f: json.dump({"pid": 100, "code": sh(folder, "git rev-parse HEAD")}, f)
        self.schema_5()

    def schema_5(self):
        cur = self.store.conn.cursor()
        for sql in ("ALTER TABLE findings DROP CONSTRAINT finding_answer", "ALTER TABLE findings DROP CONSTRAINT answer_says_why",
                    "ALTER TABLE findings DROP COLUMN answer", "ALTER TABLE findings DROP COLUMN answer_note",
                    "UPDATE settings SET value = '5' WHERE name = 'schema'"): cur.execute(sql)
        cur.close(); self.store.conn.commit()

    def said(self, did): return [x for x in did if "board's own checkout" in x or x.startswith(("board migrate", "restarted", "git fetch", PAGE))]
    def lines(self, path):
        try:
            with open(path) as f: return f.read().splitlines()
        except OSError: return []
    def ran_log(self): return self.lines(self.ran)
    def restarted(self): return self.lines(self.restarts)
    def head(self): return sh(self.game, "git rev-parse HEAD")
    def events(self):
        return [(e["kind"], json.loads(e["details"])) for e in self.store.all(
            "SELECT kind, details FROM events WHERE kind IN ('board.moved', 'board.migrated', 'board.restarted') ORDER BY id")]
    def problems(self):
        from board import page
        return [x["why"] for x in page.needs_you(self.store)["items"] if x["what"] == "board"]
    def moved(self, a, b): return ("board.moved", {"from": a[:12], "to": b[:12]})
    def migrated(self, code): return ("board.migrated", {"code": code[:12], "from": 5, "to": 6})
    def restart(self, a, b, pid=101): return ("board.restarted", {"unit": PAGE, "before": {"state": "active", "code": a[:12]},
                                                                  "after": {"state": "active", "code": b[:12], "invocation": "inv-%d" % pid}})

    def george_merges(self, path, text):
        """Main moves on GitHub without the board: George merges a pull request himself."""
        other = os.path.join(self.tmp, "george")
        if not os.path.exists(other): sh(self.tmp, "git clone -q origin.git george")
        sh(other, "git pull -q && mkdir -p %s && echo %s > %s && git add -A && git commit -qm merged && git push -q origin main"
           % (shlex.quote(os.path.dirname(path) or "."), shlex.quote(text), shlex.quote(path)))
        return sh(other, "git rev-parse HEAD")

    def test_a_landed_board_batch_brings_the_checkout_the_store_and_the_page_up_to_main_and_a_second_pass_changes_nothing(self):
        """spec: reviews 5.1, 5.4, 5.5, 5.6"""
        migrations.migrate(self.store)                                                            # the session and its review run on schema 6
        t = self.reviewed("Speak of findings by id", by="autopilot", repo="board", file="board/landed.py", text=shlex.quote(V2))
        self.pr(t, files=[{"path": "board/landed.py"}])
        landing.land(self.store); self.batch_pr(statusCheckRollup=GREEN)
        before = self.head(); self.schema_5()
        did = landing.land(self.store)
        self.assertIn("batch %s landed" % self.batch_pr()["branch"], did[0])
        new = self.main(); self.assertEqual(self.head(), new)                                     # the checkout is at the new main
        self.assertEqual(self.said(did), ["the board's own checkout moved from %s to %s" % (before[:8], new[:8]),
                                          "board migrate from %s brought the store from schema 5 to 6" % new[:8],
                                          "restarted %s: it ran %s; it runs %s now" % (PAGE, before[:8], new[:8])])
        self.assertEqual(self.ran_log()[-1], "v2 migrate"); self.assertEqual(migrations.version(self.store), 6)    # the new code migrated: v1's end at 5
        self.assertEqual(self.restarted(), ["--user restart " + PAGE])
        self.assertEqual(self.events(), [self.moved(before, new), self.migrated(new), self.restart(before, new)])
        self.assertEqual(self.said(landing.land(self.store)), [])                                 # caught up: a second pass changes nothing
        self.assertEqual((self.head(), migrations.version(self.store), self.restarted(), len(self.events()), self.problems()),
                         (new, 6, ["--user restart " + PAGE], 3, []))

    def test_a_checkout_that_is_not_plainly_on_main_is_not_moved_migrated_or_restarted_from_and_the_reason_is_shown_once(self):
        """spec: reviews 5.2"""
        start = self.head(); target = self.george_merges("board/landed.py", V2)
        for spoil, why, mend in (("echo mine >> board/landed.py", "it has uncommitted changes or untracked files (board/landed.py)", "git checkout -q -- board/landed.py"),
                                 ("echo mine > mine.txt", "it has uncommitted changes or untracked files (mine.txt)", "rm mine.txt"),
                                 ("git checkout -q -b mine", "it is on mine, not main", "git checkout -q main"),
                                 ("echo mine > mine.txt && git add mine.txt && git commit -qm mine", "it has 1 commit(s) of its own that are not on main", "git reset -q --hard HEAD~1")):
            sh(self.game, spoil); head = self.head(); status = sh(self.game, "git status --porcelain")
            self.assertEqual(self.said(landing.land(self.store)), ["the board's own checkout is not brought up to main: " + why], why)
            self.assertEqual(self.said(landing.land(self.store)), [], why)                       # said once
            self.assertEqual((self.head(), sh(self.game, "git status --porcelain")), (head, status))
            self.assertEqual(self.problems(), ["the board's own checkout is not brought up to main: " + why])
            sh(self.game, mend)
        self.assertEqual((self.ran_log(), self.restarted(), self.events()), ([], [], []))
        did = self.said(landing.land(self.store))                                                 # mended: it moves, and the problem is gone
        self.assertEqual(did[-1], "restarted %s: it ran %s; it runs %s now" % (PAGE, start[:8], target[:8]))
        self.assertEqual(self.head(), target); self.assertEqual(self.problems(), [])

    def test_a_checkout_git_cannot_read_is_not_moved_migrated_or_restarted_from_and_the_failure_is_shown(self):
        """spec: reviews 5.2 (f-ymaf, f-bsnz)"""
        start = self.head(); target = self.george_merges("board/landed.py", V2)
        real = shutil.which("git"); bin_dir = os.path.join(self.tmp, "gitbin"); os.makedirs(bin_dir)
        fails = os.path.join(self.tmp, "git.fails")                     # holds the git command that fails, printing only to stderr
        with open(os.path.join(bin_dir, "git"), "w") as f:
            f.write('#!/bin/sh\nif [ -f %s ]; then case "$*" in "$(cat %s)"*) echo "fatal: cannot read it" >&2; exit 128;; esac; fi\nexec %s "$@"\n'
                    % (shlex.quote(fails), shlex.quote(fails), shlex.quote(real)))
        os.chmod(os.path.join(bin_dir, "git"), 0o755)
        path = os.environ["PATH"]; os.environ["PATH"] = bin_dir + os.pathsep + path
        try:
            for command, said in (("status", "status"), ("rev-list", "rev-list"), ("rev-parse --verify --quiet HEAD", "rev-parse HEAD"),
                                  ("rev-parse --verify --quiet refs/remotes/origin/main", "rev-parse refs/remotes/origin/main")):
                with open(fails, "w") as f: f.write(command)
                why = "the board's own checkout is not brought up to main: git %s failed (fatal: cannot read it)" % said
                self.assertEqual(self.said(landing.land(self.store)), [why], command)
                self.assertEqual(self.head(), start); self.assertEqual(self.problems(), [why])
            with open(fails, "w") as f: f.write("fetch")                 # no origin/main at all: nothing says it has no commits of its own
            sh(self.game, "git update-ref -d refs/remotes/origin/main")
            landing.land(self.store); self.assertEqual(self.problems()[-1],
                             "the board's own checkout is not brought up to main: there is no origin/main to compare it with")
            self.assertEqual(self.head(), start)
            self.assertEqual((self.ran_log(), self.restarted(), self.events()), ([], [], []))
            os.remove(fails)                                            # git reads it again: it moves, and the problem is gone
            self.assertEqual(self.said(landing.land(self.store))[-1], "restarted %s: it ran %s; it runs %s now" % (PAGE, start[:8], target[:8]))
            self.assertEqual(self.problems(), [])
        finally:
            os.environ["PATH"] = path

    def test_a_checkout_moved_off_main_to_newer_code_is_neither_migrated_nor_reported_as_updated(self):
        """spec: reviews 5.2, 5.5 (f-5zzv)"""
        sh(self.game, "git checkout -q -b diagnose")                                               # George diagnoses on a branch
        with open(os.path.join(self.game, "board", "landed.py"), "w") as f: f.write(V2)            # whose code knows schema 6
        sh(self.game, "git commit -qam 'try the new migration'")
        self.george_merges("docs/a.md", "words")
        for _ in range(2): landing.land(self.store)
        self.assertEqual((self.ran_log(), migrations.version(self.store), self.restarted(), self.events()), ([], 5, [], []))
        sh(self.game, "git checkout -q main")                                                       # back on main, the store is main's to migrate
        landing.land(self.store)
        self.assertEqual(self.ran_log(), ["v1 migrate"]); self.assertEqual(migrations.version(self.store), 5)

    def test_the_page_is_restarted_only_when_it_runs_older_code_and_a_running_session_is_waited_for(self):
        """spec: reviews 5.3, 5.4"""
        start = self.head(); docs = self.george_merges("docs/a.md", "words")
        self.assertEqual(self.said(landing.land(self.store)), ["the board's own checkout moved from %s to %s" % (start[:8], docs[:8])])
        self.assertEqual(self.restarted(), [])                                                      # docs changed: the page's code did not
        t = self.task("A session that has asked")                                                   # its session asked and has not ended yet
        with self.store.change("test.asking", t) as (cur, _): cur.execute("UPDATE tasks SET status = 'asking' WHERE id = %s", (t,))
        held = runner.take_locks(self.store, tasks.get(self.store, t))
        code = self.george_merges("board/landed.py", V2)
        self.assertEqual(self.said(landing.land(self.store)), ["the board's own checkout waits for %s to end before it moves to main (%s)" % (t, code[:8])])
        self.assertEqual(self.said(landing.land(self.store)), []); self.assertEqual(self.head(), docs)
        self.assertEqual(self.problems(), [])                                                       # waiting is not a problem
        for lock in held: lock.release()
        lock = locks.take(locks.CODE)                                                               # while an update holds the code alone,
        wait, locks.CODE_WAIT = locks.CODE_WAIT, 0.3                                                # no session starts and no review begins
        try:
            with self.assertRaisesRegex(Refused, "being brought up to main"): runner.take_locks(self.store, tasks.get(self.store, t))
            self.assertIsNone(locks.holder(locks.task(t)))                                          # and it took nothing
        finally:
            locks.CODE_WAIT = wait; lock.release()
        self.assertEqual(self.said(landing.land(self.store))[-1], "restarted %s: it ran %s; it runs %s now" % (PAGE, start[:8], code[:8]))
        self.assertEqual(self.restarted(), ["--user restart " + PAGE])
        self.assertEqual(self.ran_log()[-1], "v2 migrate"); self.assertEqual(migrations.version(self.store), 6)

    def test_a_page_that_fails_to_start_on_new_code_is_restarted_each_pass_and_shown_as_a_problem_until_it_runs(self):
        """spec: reviews 5.4, 5.5"""
        start = self.head(); open(self.restart_fails, "w").close()
        code = self.george_merges("board/landed.py", V2)
        problem = "%s does not run the board's checkout (%s): it is failed (Job failed)" % (PAGE, code[:8])
        self.assertEqual(self.said(landing.land(self.store))[-2:], ["restarted %s: it ran %s" % (PAGE, start[:8]), problem])
        self.assertEqual(self.problems(), [problem])
        self.assertEqual(self.said(landing.land(self.store)), ["restarted %s: it had failed" % PAGE])   # tried again; the problem is said once
        self.assertEqual(self.problems(), [problem]); self.assertEqual(len(self.restarted()), 2)
        os.remove(self.restart_fails)
        self.assertEqual(self.said(landing.land(self.store)), ["restarted %s: it had failed; it runs %s now" % (PAGE, code[:8])])
        self.assertEqual(self.problems(), [])
        self.assertEqual([e for k, e in self.events() if k == "board.restarted"][-1],
                         {"unit": PAGE, "before": {"state": "failed", "code": None}, "after": {"state": "active", "code": code[:12], "invocation": "inv-101"}})

    def test_a_page_george_stopped_is_left_stopped_and_one_systemd_is_starting_is_left_to_it(self):
        """spec: reviews 5.4"""
        with open(self.page_state, "w") as f: f.write("inactive\n")
        self.george_merges("board/landed.py", V2)
        landing.land(self.store)
        self.assertEqual((self.restarted(), [k for k, _ in self.events()], self.problems()), ([], ["board.moved", "board.migrated"], []))
        with open(self.page_state, "w") as f: f.write("activating\n")                             # systemd is starting it again after a crash:
        landing.land(self.store)                                                                    # left to systemd, but shown until it runs
        self.assertEqual((self.restarted(), self.problems()), ([], ["%s does not run the board's checkout (%s): it is activating" % (PAGE, self.head()[:8])]))

    def test_the_page_says_which_code_it_loaded_and_none_when_its_code_has_uncommitted_changes(self):
        """spec: reviews 5.4"""
        from board import update
        update.announce(self.game)
        with open(self.running) as f: self.assertEqual(json.load(f), {"pid": os.getpid(), "code": self.head()})
        sh(self.game, "echo mine >> board/landed.py"); update.announce(self.game)
        with open(self.running) as f: self.assertEqual(json.load(f), {"pid": os.getpid(), "code": None})

    def test_a_pass_stopped_after_any_step_leaves_the_next_to_do_only_the_steps_still_owed(self):
        """spec: reviews 5.5, 5.6"""
        from board import update
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        everything = [self.moved(start, code), self.migrated(code), self.restart(start, code)]
        for n, name in enumerate(("_fast_forward", "_migrate", "_page")):
            with self.subTest(stopped_after=name):
                real = getattr(update, name)
                def stopped(*a, real=real):
                    real(*a); raise KeyboardInterrupt                                                # the pass ends the moment the step is done
                setattr(update, name, stopped)
                try:
                    with self.assertRaises(KeyboardInterrupt): update.step(self.store)
                finally:
                    setattr(update, name, real)
                self.assertEqual(self.events(), everything[:n + 1])
                update.step(self.store)
                self.assertEqual(self.events(), everything)                                         # the rest, and nothing twice
                self.assertEqual((self.head(), migrations.version(self.store), len(self.restarted()), self.problems()), (code, 6, 1, []))
                update.step(self.store); self.assertEqual(self.events(), everything)
                self.reset(start)                                                                   # back to before main moved

    def test_a_failed_migration_leaves_a_healthy_page_running_and_is_shown_until_it_works(self):
        """spec: reviews 5.4 (f-uyyp)"""
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        open(self.migrate_fails, "w").close()
        problem = "board migrate from %s failed, so %s is left on the code it runs (the migration broke)" % (code[:8], PAGE)
        for _ in range(2):                                                                          # each pass tries the migration again
            self.assertEqual(self.said(landing.land(self.store))[-1:], [problem] if _ == 0 else [])
            self.assertEqual((self.head(), migrations.version(self.store), self.restarted(), self.problems()), (code, 5, [], [problem]))
        with open(self.running) as f: self.assertEqual(json.load(f), {"pid": 100, "code": start})   # the page runs on, on its own code
        os.remove(self.migrate_fails)
        self.assertEqual(self.said(landing.land(self.store)), ["board migrate from %s brought the store from schema 5 to 6" % code[:8],
                                                               "restarted %s: it ran %s; it runs %s now" % (PAGE, start[:8], code[:8])])
        self.assertEqual(self.problems(), [])

    def test_a_pass_cut_off_between_an_action_and_its_event_leaves_the_next_to_write_the_event(self):
        """spec: reviews 5.6 (f-psfe)"""
        from board import update
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        everything = [self.moved(start, code), self.migrated(code), self.restart(start, code)]
        def merge(store, repo, head, target, problems): update._git(repo, "merge", "--ff-only", "--quiet", target)
        migrate = self.migrate_cut_before_its_event()
        def page(store, repo, head, problems): update._systemctl("restart", PAGE)
        for n, (name, action) in enumerate((("_fast_forward", merge), ("_migrate", migrate), ("_page", page))):
            with self.subTest(cut_after=name):
                real = getattr(update, name)
                def cut(*a, action=action):
                    action(*a); raise KeyboardInterrupt                                             # the action is done; its event is not
                setattr(update, name, cut)
                try:
                    with self.assertRaises(KeyboardInterrupt): update.step(self.store)
                finally:
                    setattr(update, name, real)
                self.assertEqual(self.events(), everything[:n])
                update.step(self.store)
                seen = [dict(e, seen=True) if i == n else e for i, (_, e) in enumerate(everything)]
                if n == 2: seen[2]["before"]["state"] = None                                        # the state it had before is not known
                self.assertEqual(self.events(), [(k, e) for (k, _), e in zip(everything, seen)])
                self.assertEqual((self.head(), migrations.version(self.store), len(self.restarted()), self.problems()), (code, 6, 1, []))
                update.step(self.store); self.assertEqual(len(self.events()), 3)                    # and nothing twice
                self.reset(start)

    def cut(self, name, action):
        """Run a pass that is cut off right after a step's action, before its event."""
        from board import update
        real = getattr(update, name)
        def cut(*a):
            action(*a); raise KeyboardInterrupt
        setattr(update, name, cut)
        try:
            with self.assertRaises(KeyboardInterrupt): update.step(self.store)
        finally:
            setattr(update, name, real)

    def migrate_cut_before_its_event(self):
        """The updater's own _migrate, cut off as it goes to write board.migrated: after its board migrate has
        committed the store's schema.migrate events, as whatever actor the updater gives them."""
        from board import update
        real = update._migrate
        def migrate(store, repo, head, problems):
            change = store.change
            def cut(kind, *a, **details):
                if kind == "board.migrated": raise KeyboardInterrupt
                return change(kind, *a, **details)
            store.change = cut
            try: return real(store, repo, head, problems)
            finally: del store.change
        return migrate

    def test_a_pass_cut_off_before_its_event_has_the_event_written_even_when_main_moves_again_before_the_next(self):
        """spec: reviews 5.6 (f-9gn6)"""
        from board import update
        start = self.head(); b = self.george_merges("board/landed.py", V2)
        def merge(store, repo, head, target, problems): update._git(repo, "merge", "--ff-only", "--quiet", target)
        migrate = self.migrate_cut_before_its_event()
        def page(store, repo, head, problems): update._systemctl("restart", PAGE)
        seen = lambda e: (e[0], dict(e[1], seen=True))
        for name, action in (("_fast_forward", merge), ("_migrate", migrate), ("_page", page)):
            with self.subTest(cut_after=name):
                self.cut(name, action)
                c = self.george_merges("board/more.py", name)                                       # main moves on before the next pass
                update.step(self.store)
                if name == "_fast_forward":
                    want = [seen(self.moved(start, b)), self.moved(b, c), ("board.migrated", {"code": c[:12], "from": 5, "to": 6}), self.restart(start, c)]
                elif name == "_migrate":
                    want = [self.moved(start, b), seen(self.migrated(b)), self.moved(b, c), self.restart(start, c)]
                else:
                    restarted = seen(self.restart(start, b)); restarted[1]["before"]["state"] = None
                    want = [self.moved(start, b), self.migrated(b), restarted, self.moved(b, c), self.restart(b, c, 102)]
                self.assertEqual(self.events(), want)
                self.assertEqual((self.head(), migrations.version(self.store), self.problems()), (c, 6, []))
                update.step(self.store); self.assertEqual(len(self.events()), len(want))
                self.reset(start); sh(self.origin, "git update-ref refs/heads/main %s" % b)             # main is at b again
                sh(os.path.join(self.tmp, "george"), "git reset -q --hard %s" % b)

    def test_a_first_migration_cut_off_before_its_event_in_a_store_that_never_had_an_update_has_the_event_written(self):
        """spec: reviews 5.6 (f-ej4e)"""
        from board import update
        sh(self.game, "echo %s > board/landed.py && git commit -qam v2 && git push -q origin main" % shlex.quote(V2))
        with open(self.running, "w") as f: json.dump({"pid": 100, "code": self.head()}, f)      # a fresh clone on main, its page on it
        code = self.head(); self.assertEqual(self.events(), [])                                     # a restored store: no board event
        migrations.migrate(self.store); self.schema_5()                                             # George migrated by hand once, long ago
        self.cut("_migrate", self.migrate_cut_before_its_event())
        self.assertEqual((migrations.version(self.store), self.events()), (6, []))
        update.step(self.store)
        self.assertEqual(self.events(), [("board.migrated", {"code": code[:12], "from": 5, "to": 6, "seen": True})])
        update.step(self.store); self.assertEqual(len(self.events()), 1)                            # and nothing twice

    def test_a_migration_an_older_updater_ran_and_was_cut_off_before_its_event_has_the_event_written(self):
        """spec: reviews 5.6 (f-pn2j)"""
        from board import update
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        def older(store, repo, head, problems):                                                    # the older updater's _migrate
            subprocess.run([os.path.join(repo, "bin", "board"), "migrate"], cwd=repo, capture_output=True,
                           env=dict(os.environ, BOARD_ACTOR=update.LEGACY_ACTOR))
        self.cut("_migrate", older)
        self.assertEqual((migrations.version(self.store), self.events()), (6, [self.moved(start, code)]))
        update.step(self.store)
        self.assertEqual(self.events()[:2], [self.moved(start, code), ("board.migrated", dict(self.migrated(code)[1], seen=True))])
        n = len(self.events()); update.step(self.store); self.assertEqual(len(self.events()), n)  # and nothing twice

    def test_a_migration_logged_as_the_landing_service_with_no_move_before_it_is_not_taken_for_the_update(self):
        """spec: reviews 5.6 (f-pn2j)"""
        from board import update
        sh(self.game, "echo %s > board/landed.py && git commit -qam v2 && git push -q origin main" % shlex.quote(V2))
        with open(self.running, "w") as f: json.dump({"pid": 100, "code": self.head()}, f)      # a fresh clone on main, its page on it
        self.assertEqual(self.events(), [])                                                         # a restored store: no board event
        subprocess.run([os.path.join(self.game, "bin", "board"), "migrate"], cwd=self.game, capture_output=True,
                       env=dict(os.environ, BOARD_ACTOR=update.LEGACY_ACTOR), check=True)
        self.assertEqual(migrations.version(self.store), 6)
        update.step(self.store); self.assertEqual(self.events(), [])

    def test_a_restart_of_a_failed_page_cut_off_before_its_event_has_the_event_written(self):
        """spec: reviews 5.6 (f-7ujc)"""
        from board import update
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        update.step(self.store)                                                                     # deployed, and its restart logged
        self.assertEqual(len(self.events()), 3)
        with open(self.page_state, "w") as f: f.write("failed\n")                                    # later the page fails
        self.cut("_page", lambda store, repo, head, problems: update._systemctl("restart", PAGE))
        update.step(self.store)
        self.assertEqual(self.events()[3:], [("board.restarted", {"unit": PAGE, "before": {"state": None, "code": None},
                                                                  "after": {"state": "active", "code": code[:12], "invocation": "inv-102"}, "seen": True})])
        update.step(self.store); self.assertEqual(len(self.events()), 4)                            # and nothing twice
        self.assertEqual((len(self.restarted()), self.problems()), (2, []))

    def test_a_store_newer_than_the_checkouts_code_is_shown_and_the_page_is_not_restarted(self):
        """spec: reviews 5.4; spec: runner 7.1 (f-us9w)"""
        migrations.migrate(self.store)                                                              # migrated by newer code; the checkout knows 5
        with open(self.page_state, "w") as f: f.write("failed\n")                                    # and the page needs restarting
        did = landing.land(self.store)
        problem = ("board migrate from %s failed, so %s is left on the code it runs (refused: the store is at schema %d, newer than this "
                   "code's 5: run the code that migrated it)" % (self.head()[:8], PAGE, migrations.CURRENT))
        self.assertEqual(self.said(did), [problem])
        self.assertEqual((self.restarted(), migrations.version(self.store), self.problems()), ([], migrations.CURRENT, [problem]))

    def reset(self, start):
        """The checkout, the store and the page as they were before main moved."""
        sh(self.game, "git reset -q --hard %s" % start); self.schema_5()
        with self.store.change("test.reset") as (cur, _): cur.execute("DELETE FROM events WHERE kind IN ('board.moved', 'board.migrated', 'board.restarted', 'schema.migrate')")
        with open(self.pid, "w") as f: f.write("100\n")
        with open(self.running, "w") as f: json.dump({"pid": 100, "code": start}, f)
        os.remove(self.restarts)

    def test_a_failed_fetch_still_lets_the_local_steps_run(self):
        """spec: reviews 5.5 (f-yqsx)"""
        from board import update
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        open(self.migrate_fails, "w").close()
        update.step(self.store)                                                                     # moved; the migration failed
        self.assertEqual((self.head(), migrations.version(self.store)), (code, 5))
        os.rename(self.origin, self.origin + ".away")                                               # GitHub is down
        os.remove(self.migrate_fails)
        did = update.step(self.store)
        self.assertIn("git fetch failed in the board's own checkout", did[-1])
        self.assertEqual(did[:2], ["board migrate from %s brought the store from schema 5 to 6" % code[:8],
                                   "restarted %s: it ran %s; it runs %s now" % (PAGE, start[:8], code[:8])])
        self.assertEqual(migrations.version(self.store), 6)
        self.assertEqual([p for p in self.problems() if not p.startswith("git fetch failed")], [])

    def test_no_file_or_row_holds_a_pending_update(self):
        """spec: reviews 5.5"""
        from board import update
        open(self.restart_fails, "w").close(); self.george_merges("board/landed.py", V2)
        landing.land(self.store)                                                                    # an update with a step still owed
        self.assertEqual(os.listdir(locks.state_dir("update")), ["status.json"])
        self.assertEqual(set(update.status()), {"problems", "waits"})
        self.assertEqual(self.store.all("SELECT name FROM settings WHERE name LIKE '%%update%%' OR name LIKE '%%pending%%'"), [])

    def test_a_pass_that_overlaps_another_leaves_the_update_to_it(self):
        """spec: reviews 5.7"""
        from board import update
        start = self.head(); code = self.george_merges("board/landed.py", V2)
        real, second = update._git, []
        def overlapped(repo, *args):                                                                # a manual pass starts while the timer's
            if args[0] == "merge": second.append(update.step(self.store))                           # is about to fast-forward
            return real(repo, *args)
        update._git = overlapped
        try: landing.land(self.store)
        finally: update._git = real
        self.assertEqual(second, [[]])                                                              # the second said nothing and did nothing
        self.assertEqual(self.events(), [self.moved(start, code), self.migrated(code), self.restart(start, code)])

    def test_a_failed_merge_is_said_even_when_head_then_cannot_be_read(self):
        """spec: reviews 5.2 (f-drsd)"""
        from board import update
        self.george_merges("board/landed.py", V2)
        real, merged = update._git, []
        def broken(repo, *args):                                                                    # merge and the HEAD read after it both fail
            if args[0] == "merge": merged.append(1); return subprocess.CompletedProcess(args, 1, "", "merge broke")
            if merged and args[0] == "rev-parse" and args[-1] == "HEAD^{commit}": return subprocess.CompletedProcess(args, 128, "", "head broke")
            return real(repo, *args)
        update._git = broken
        try: did = self.said(update.step(self.store))
        finally: update._git = real
        self.assertEqual(len(did), 2)
        self.assertIn("git merge --ff-only failed (merge broke)", did[0]); self.assertIn("head broke", did[1])
        self.assertEqual((self.events(), self.restarted()), ([], []))                               # nothing migrated or restarted from it

    def test_a_fast_forward_after_which_head_cannot_be_read_is_shown_and_nothing_is_migrated_or_restarted(self):
        """spec: reviews 5.2 (f-gqsq)"""
        from board import update
        start = self.head(); target = self.george_merges("board/landed.py", V2)
        real, merged = update._git, []
        def broken(repo, *args):                                                                    # the first HEAD read and the merge work; the read after it fails
            if args[0] == "merge": merged.append(1)
            elif merged and args[0] == "rev-parse" and args[-1] == "HEAD^{commit}": return subprocess.CompletedProcess(args, 128, "", "head broke")
            return real(repo, *args)
        update._git = broken
        try: did = self.said(update.step(self.store))
        finally: update._git = real
        self.assertEqual(merged, [1]); self.assertEqual(self.head(), target)                        # it did move
        self.assertEqual(did, ["the board's own checkout is not brought up to main: git rev-parse HEAD failed (head broke)"])
        self.assertEqual(self.problems(), did)
        self.assertEqual((self.ran_log(), self.restarted(), migrations.version(self.store)), ([], [], 5))   # nothing migrated or restarted from it
        self.assertEqual(self.events(), [])
        did = self.said(update.step(self.store))                                                    # git reads it again: the move is logged, and the rest done
        self.assertEqual(did[-1], "restarted %s: it ran %s; it runs %s now" % (PAGE, start[:8], target[:8]))
        self.assertEqual(self.events()[0], ("board.moved", {"from": start[:12], "to": target[:12], "seen": True}))
        self.assertEqual((migrations.version(self.store), self.problems()), (6, []))

    def test_a_fast_forward_does_not_overwrite_an_ignored_local_file(self):
        """spec: reviews 5.2"""
        sh(self.game, "echo local.env > .gitignore && git add .gitignore && git commit -qm ignore && git push -q origin main")
        sh(self.game, "echo secret > local.env")
        other = os.path.join(self.tmp, "george"); sh(self.tmp, "git clone -q origin.git george")
        sh(other, "echo theirs > local.env && git add -f local.env && git commit -qm tracked && git push -q origin main")
        did = self.said(landing.land(self.store))
        self.assertEqual(len(did), 1); self.assertIn("the board's own checkout is not brought up to main: git merge --ff-only failed", did[0])
        self.assertEqual(sh(self.game, "cat local.env").strip(), "secret")
