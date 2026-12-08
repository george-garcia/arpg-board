"""Checks, reviews and landing. Spec: docs/reference/specs/reviews.md. The reviewer and gh are stand-ins
(tests/fake_codex.py, tests/fake_gh.py)."""
import json, os

from board import landing, locks, records, reviews, runner, tasks, workspace
from board.store import Refused
from tests.support import RunnerCase, sh

COMMIT = "echo work > work.txt && git add -A && git commit -qm work"
CHECK = "board check -- test -f work.txt"
DONE = "board done --outcome 'The assertion is in.'"
FIX = "echo fix >> work.txt && git add -A && git commit -qm fix && board check -- test -f work.txt"
CLEAN = {"summary": "It does what was asked.", "findings": [], "earlier": []}


def finding(severity, title, file="Assets/Combo.cs", line=12):
    return {"severity": severity, "title": title, "detail": "Detail of " + title, "file": file, "line": line}


class ReviewCase(RunnerCase):
    def answers(self, *answers):
        with open(os.environ["FAKE_REVIEWS"], "w") as f: json.dump(list(answers), f)
        try: os.unlink(os.environ["FAKE_REVIEWS"] + ".asked")
        except OSError: pass

    def asked(self):
        with open(os.environ["FAKE_REVIEWS"] + ".asked") as f: return json.load(f)

    def pushed(self, title="Add the stun assertion", by="george", **kw):
        t = self.task(title, **kw); self.run_task(t, [{"sh": COMMIT}, {"sh": CHECK}, {"sh": DONE}], by=by)
        return t

    def pr(self, t, **change):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        pr = prs[self.row(t)["branch"]]
        if change:
            pr.update(change)
            with open(path, "w") as f: json.dump(prs, f)
        return pr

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
        self.run_task(fix, [{"sh": FIX}, {"sh": "board done --outcome 'The assertion now fails when the stun is removed.'"}])
        self.assertEqual(reviews.rounds(self.store, t), 2)                           # the fix round's end started the second review
        r = self.store.one("SELECT role, started_by, ended_as FROM runs WHERE kind = 'review' ORDER BY started_at LIMIT 1")
        self.assertEqual((r["role"], r["started_by"], r["ended_as"]), ("codex", "george", "done"))
        self.assertFalse(locks.live(t))

    def test_the_reviewer_is_given_the_task_the_checks_and_what_is_still_open_and_a_bad_answer_changes_nothing(self):
        """spec: reviews 2.2"""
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
        self.assertNotIn("Findings from the earlier review", said)
        first = reviews.review(self.store, t); fix = first["fix_task"]
        self.run_task(fix, [{"sh": FIX}, {"sh": "board done --outcome 'Flipped the sign back.'"}])
        self.assertIn("a severity of P0 to P3", reviews.review(self.store, t)["failed"])
        again = self.asked()[2]["prompt"]; f = self.findings(t)[0]
        self.assertIn("%s (P1): Wrong sign (Assets/Combo.cs:12)" % f["id"], again); self.assertIn("- Flipped the sign back.", again)
        self.assertIn("This is a review after fixes.", again); self.assertIn("- passed: test -f work.txt", again)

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
        done = self.run_task(fix["id"], [{"sh": FIX}, {"sh": "board done --outcome Fixed."}])
        self.assertEqual(self.fake(done)["cwd"], os.path.join(self.workspaces, t)); self.assertEqual(self.row(fix["id"])["status"], "review")
        self.assertEqual(self.stage(fix["id"]), "Fixed; lands with " + t)

    def test_a_later_review_sends_back_only_p0_and_p1_and_files_what_is_minor_as_one_follow_up(self):
        """spec: reviews 2.5"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P2", "An edge case"), finding("P1", "Wrong sign")], "earlier": []})
        first = reviews.review(self.store, t); ids = {f["severity"]: f["id"] for f in self.findings(t)}
        self.run_task(first["fix_task"], [{"sh": FIX}, {"sh": "board done --outcome 'Sign fixed; the edge case is not worth it.'"}])
        self.answers({"summary": "s", "findings": [finding("P2", "A second edge case")],
                      "earlier": [{"id": ids["P1"], "state": "resolved", "note": "fixed"}, {"id": ids["P2"], "state": "open", "note": "still there"}]})
        second = reviews.review(self.store, t)
        self.assertEqual((second["round"], second["fix_task"], second["sends_back"]), (2, None, []))
        follow = tasks.get(self.store, second["follow_up"])
        self.assertEqual((follow["origin"], follow["parent_id"], follow["owner"]), ("found", t, "qa"))
        self.assertIn("An edge case", follow["body"]); self.assertIn("A second edge case", follow["body"])
        self.assertEqual(tasks.Board(self.store).not_ready(follow["id"]), ["it waits on " + t])
        self.assertEqual(sorted((f["severity"], f["state"]) for f in self.findings(t)), [("P1", "fixed"), ("P2", "accepted"), ("P2", "accepted")])
        self.assertEqual(reviews.holding(self.store, t), []); self.assertEqual(self.stage(t), "Waiting for your merge")

    def test_a_finding_the_reviewer_reports_resolved_is_fixed_and_one_still_open_goes_back_again(self):
        """spec: reviews 2.6"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P1", "Wrong sign"), finding("P0", "Saves are lost")], "earlier": []})
        first = reviews.review(self.store, t); ids = {f["severity"]: f["id"] for f in self.findings(t)}
        self.run_task(first["fix_task"], [{"sh": FIX}, {"sh": "board done --outcome Fixed."}])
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
        self.run_task(first["fix_task"], [{"sh": FIX}, {"sh": "board done --outcome Tried."}])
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


class Landing(ReviewCase):
    def test_a_merged_pull_request_closes_its_task_and_its_fix_tasks_and_the_workspace_goes(self):
        """spec: reviews 3.1"""
        t = self.pushed()
        self.answers({"summary": "s", "findings": [finding("P2", "An edge case")], "earlier": []})
        fix = reviews.review(self.store, t)["fix_task"]
        self.assertEqual(landing.land(self.store), [])
        head = sh(os.path.join(self.workspaces, t), "git rev-parse HEAD")
        self.pr(t, state="MERGED", headRefOid=head)                                # George merges it, the fix not yet made
        self.assertEqual(landing.land(self.store), ["%s: pull request 1 is merged; the task is closed" % t, "removed the workspace " + os.path.join(self.workspaces, t)])
        row, f = self.row(t), self.row(fix)
        self.assertEqual((row["status"], row["outcome"]), ("closed", "The assertion is in.")); self.assertIsNotNone(row["closed_at"])
        self.assertEqual((f["status"], f["outcome"]), ("closed", "Its pull request, 1, was merged."))
        self.assertFalse(os.path.exists(os.path.join(self.workspaces, t))); self.assertEqual(landing.land(self.store), [])

    def test_a_pull_request_closed_without_merging_reopens_its_task_flagged(self):
        """spec: reviews 3.2"""
        t = self.pushed(); self.pr(t, state="CLOSED")
        self.assertIn("was closed without merging", landing.land(self.store)[0])
        self.assertEqual((self.row(t)["status"], self.row(t)["flag"]), ("open", "closed without merging: pull request 1 was closed"))
        self.assertTrue(os.path.exists(os.path.join(self.workspaces, t, "work.txt")))

    def test_only_what_autopilot_started_is_merged_by_the_board_and_only_when_clean_and_green(self):
        """spec: reviews 3.3"""
        mine = self.pushed("George's task"); auto = self.pushed("Autopilot's task", by="autopilot")
        self.answers(CLEAN, {"summary": "s", "findings": [finding("P2", "An edge case")], "earlier": []}, CLEAN)
        reviews.review(self.store, mine)
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.pr(auto)["did"], [])            # not reviewed yet
        fix = reviews.review(self.store, auto)["fix_task"]
        self.assertEqual(landing.land(self.store), [])                                # a finding holds it
        self.run_task(fix, [{"sh": FIX}, {"sh": "board done --outcome Fixed."}], by="autopilot")
        fid = self.findings(auto)[0]["id"]
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": fid, "state": "resolved", "note": "ok"}]})
        reviews.review(self.store, auto)
        self.pr(auto, statusCheckRollup=[{"name": "Core rules (.NET)", "status": "IN_PROGRESS", "conclusion": ""}])
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.stage(auto), "Waiting for CI")
        self.pr(auto, statusCheckRollup=[{"name": "Core rules (.NET)", "conclusion": "FAILURE"}])
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.stage(auto), "CI failed")
        self.pr(auto, statusCheckRollup=[{"name": "Core rules (.NET)", "conclusion": "SUCCESS"}, {"name": "All suites", "conclusion": "SKIPPED"}])
        self.assertEqual(self.stage(mine), "Waiting for your merge")
        self.assertEqual(landing.land(self.store), ["%s: merged pull request 2: its review is clean and CI is green" % auto])
        self.assertEqual((self.pr(auto)["did"], self.pr(mine)["did"]), (["merge"], []))                       # George's is never merged by the board
        self.assertIn("is merged; the task is closed", landing.land(self.store)[0]); self.assertEqual(self.row(auto)["status"], "closed")
        bare = self.task("Closes with nothing to merge"); self.run_task(bare, [{"sh": "echo scratch > notes.txt"}, {"sh": "rm notes.txt"}, {"sh": DONE}])
        self.assertTrue(os.path.isdir(os.path.join(self.workspaces, bare)))        # closed by its own session, with no pull request:
        self.assertEqual(landing.land(self.store), ["removed the workspace " + os.path.join(self.workspaces, bare)])     # the next pass takes its folder too
        self.assertEqual(self.row(mine)["status"], "review")

    def test_changes_to_the_paths_only_george_merges_are_never_merged_by_the_board(self):
        """spec: reviews 3.4"""
        auto = self.pushed("Bump a package", by="autopilot"); self.answers(CLEAN); reviews.review(self.store, auto)
        self.pr(auto, files=[{"path": "Assets/Game/Core/Stun.cs"}, {"path": "Packages/manifest.json"}])
        self.assertEqual(landing.land(self.store), []); self.assertEqual(self.pr(auto)["did"], [])
        self.assertEqual(self.stage(auto), "Waiting for your merge")
        self.assertEqual(landing.waits_for_george({"repo": "game"}, [{"path": "ProjectSettings/x.asset"}, {"path": ".github/workflows/ci.yml"}, {"path": "Docs/a.md"}]),
                         ["ProjectSettings/x.asset", ".github/workflows/ci.yml"])
        self.assertEqual(landing.waits_for_george({"repo": "board"}, [{"path": "board/hooks.py"}, {"path": "board/tree.py"}]), ["board/hooks.py"])
        self.pr(auto, files=[{"path": "Assets/Game/Core/Stun.cs"}])
        self.assertIn("merged pull request 1", landing.land(self.store)[0])

    def test_a_branch_behind_main_is_brought_up_to_date_first_one_at_a_time_and_a_conflict_goes_back_as_a_task(self):
        """spec: reviews 3.5"""
        a = self.pushed("First", by="autopilot"); b = self.pushed("Second", by="autopilot"); c = self.pushed("Third", by="autopilot")
        self.answers(CLEAN, CLEAN, CLEAN)
        for t in (a, b, c): reviews.review(self.store, t)
        tasks.set_priority(self.store, b, 0)
        self.pr(a, mergeStateStatus="BEHIND"); self.pr(c, mergeable="CONFLICTING")
        self.assertEqual([self.row(t)["pull_request"] for t in (a, b, c)], [1, 2, 3])     # tasks made in the same second go in the order their work was pushed
        did = landing.land(self.store)                                               # one merge or update in the repo each pass, highest priority first
        self.assertEqual(did, ["%s: merged pull request 2: its review is clean and CI is green" % b,
                               "%s: its branch conflicts with main; a task to bring it up to date is filed" % c])
        fix = self.store.one("SELECT title, origin, owner FROM tasks WHERE parent_id = %s", c)
        self.assertEqual((fix["origin"], fix["owner"], fix["title"]), ("review", "qa", "Bring this branch up to date with main: Third"))
        self.assertEqual(self.stage(c), "Fixes needed")
        did = landing.land(self.store)
        self.assertIn("%s: pull request 2 is merged" % b, did[0]); self.assertIn("%s: its branch was behind main" % a, did[1])
        self.assertEqual(self.pr(a)["did"], ["update-branch"]); self.assertNotIn(c, " ".join(did))    # c waits for its task; no second one is filed
        did = landing.land(self.store)
        self.assertEqual(did, ["%s: merged pull request 1: its review is clean and CI is green" % a])
        self.assertEqual(len(self.store.all("SELECT id FROM tasks WHERE parent_id = %s", c)), 1)
        mine = self.pushed("George's own"); self.pr(mine, mergeable="CONFLICTING")    # one George started gets the same task, and is still never merged
        self.assertIn("%s: its branch conflicts with main; a task to bring it up to date is filed" % mine, landing.land(self.store))
        fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s", mine)["id"]
        self.pr(mine, mergeable="MERGEABLE")
        done = self.run_task(fix, [{"sh": FIX}, {"sh": "board done --outcome 'Merged main in; the checks pass.'"}])
        self.assertEqual(self.fake(done)["cwd"], os.path.join(self.workspaces, mine))   # a new session, in the same folder, on the same branch
        self.assertEqual((self.row(mine)["status"], self.pr(mine)["did"]), ("review", []))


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
        self.assertEqual(self.stage(t), "Waiting for your merge")                    # nothing seen of CI yet, and George started it
        auto = self.pushed("Autopilot's", by="autopilot"); self.answers(CLEAN); reviews.review(self.store, auto)
        self.assertEqual(self.stage(auto), "Landing")
