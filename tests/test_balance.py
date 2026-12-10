"""Balance log entries: what an entry is, who adds and rewrites one, and how the log reaches the game.
Spec: docs/reference/specs/balance.md."""
import contextlib, datetime, io, json, os, tempfile

from board import balance, cli, landing, reviews, tasks, workspace
from board.store import Refused
from tests.support import RunnerCase, sh

BODY = "Bug fix.\n\n| | |\n|---|---|\n| Field | `AilmentRules.FreezeBuildup` |\n| Old → new | twice → once |\n"
DONE = "board done --outcome 'The freeze counts once.'"
ADD = "board balance add --title 'The Freeze Chance stat counted once' --slug freeze-counted-once --body 'Bug fix: twice to once.'"


class BalanceCase(RunnerCase):
    def entry(self, code): return self.store.one("SELECT * FROM balance_entries WHERE code = %s", code)
    def batch_files(self, folder="Docs/BalanceLog"):
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")) as f: prs = json.load(f)
        b = [p for p in prs.values() if p["branch"].startswith("batch/")][-1]
        return b, sh(self.origin, "git ls-tree -r --name-only %s -- %s" % (b["branch"], folder)).split()
    def answers(self, *a):
        with open(os.environ["FAKE_REVIEWS"], "w") as f: json.dump(list(a), f)
        try: os.unlink(os.environ["FAKE_REVIEWS"] + ".asked")
        except OSError: pass
    def asked(self):
        with open(os.environ["FAKE_REVIEWS"] + ".asked") as f: return json.load(f)
    def checks(self, pr, conclusion="SUCCESS"):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        prs[pr["branch"]]["statusCheckRollup"] = [{"name": "Core rules (.NET)", "conclusion": "SUCCESS"}, {"name": "All suites (Unity EditMode and PlayMode)", "conclusion": conclusion}]
        with open(path, "w") as f: json.dump(prs, f)
    def green(self, pr): self.checks(pr)
    def on_main(self, path):
        return sh(self.origin, "git show main:" + path)
    def board(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err): code = cli.main(list(argv))
        return code, out.getvalue(), err.getvalue()
    def begin(self): balance.begin(self.store, workspace.game_main(self.store))
    def land_alone(self):
        """Land what George's records change by themselves, in their own batch."""
        did = landing.land(self.store); self.assertIn("alone", " ".join(did))
        self.green(self.batch_files()[0]); self.assertIn("landed", " ".join(landing.land(self.store)))


class WhatAnEntryIs(BalanceCase):
    def test_an_entry_has_a_title_a_body_a_slug_a_date_and_its_task(self):
        """spec: balance 1.1"""
        t = self.task("Count freeze once")
        code = balance.add(self.store, "The Freeze Chance stat counted once", BODY, "freeze-counted-once", t, datetime.date(2026, 12, 6))
        e = self.entry(code)
        self.assertEqual((e["title"], e["slug"], e["entry_date"], e["body"], e["task_id"]),
                         ("The Freeze Chance stat counted once", "freeze-counted-once", datetime.date(2026, 12, 6), BODY, t))
        for title, body, slug, said in ((" ", BODY, "a", "title"), ("Two\nlines", BODY, "a", "one line"), ("T", " ", "a", "body"),
                                        ("T", BODY, "Freeze Once", "slug"), ("T", BODY, "", "slug")):
            with self.assertRaises(Refused) as x: balance.add(self.store, title, body, slug, t)
            self.assertIn(said, str(x.exception))
        self.assertEqual(balance.add(self.store, "Today's", BODY, "x").startswith("BL-"), True)
        self.assertEqual(self.store.one("SELECT entry_date FROM balance_entries WHERE task_id IS NULL")["entry_date"], datetime.datetime.now(datetime.timezone.utc).date())

    def test_board_balance_add_takes_the_entrys_date(self):
        """spec: balance 1.1"""
        t = self.task("Bosses hit harder")
        code, out, err = self.board("balance", "add", "--title", "Boss damage", "--slug", "boss-damage", "--body", "Updated the multiplier", "--on", "2026-12-09", "--task", t)
        self.assertEqual(code, 0, err); self.assertIn("Added BL-" + t[2:], out)
        self.assertEqual(self.entry("BL-" + t[2:])["entry_date"], datetime.date(2026, 12, 9))
        code, _, err = self.board("balance", "add", "--title", "Boss damage", "--slug", "boss-damage", "--body", "b", "--on", "9 Dec 2026")
        self.assertEqual(code, 1); self.assertIn("a date is given as 2026-12-09", err)

    def test_an_entrys_code_is_its_tasks_id_and_a_number_after_the_first(self):
        """spec: balance 1.2"""
        t = self.task("Count freeze once")
        codes = [balance.add(self.store, "T", BODY, "x", t) for _ in range(3)]
        self.assertEqual(codes, ["BL-" + t[2:], "BL-%s-2" % t[2:], "BL-%s-3" % t[2:]])
        own = balance.add(self.store, "George's", BODY, "y")
        self.assertEqual(own, "BL-" + self.entry(own)["id"][2:])


class WhoAddsOne(BalanceCase):
    def test_a_session_adds_and_rewrites_its_own_tasks_entries_until_it_closes(self):
        """spec: balance 2.1"""
        other = self.task("Another"); theirs = balance.add(self.store, "Theirs", BODY, "theirs", other)
        george = balance.add(self.store, "George's", BODY, "georges")
        t = self.task("Count freeze once")
        mine = "BL-" + t[2:]
        out = self.run_task(t, [{"sh": ADD}, {"sh": "board balance rewrite %s --title 'The Freeze Chance stat, once'" % mine},
                                {"sh": "board balance add --task %s --title 'X' --slug x --body b" % other},
                                {"sh": "board balance rewrite %s --body 'mine now'" % theirs}, {"sh": "board balance rewrite %s --body 'mine now'" % george},
                                {"sh": "board balance import --folder /tmp"}, {"sh": DONE}])
        e = self.entry(mine)
        self.assertEqual((e["task_id"], e["title"], e["body"]), (t, "The Freeze Chance stat, once", "Bug fix: twice to once.\n"))
        log = json.dumps(self.shell_log(out))
        self.assertIn("can't add an entry for another task", log); self.assertIn("belongs to %s" % other, log); self.assertIn("belongs to George", log)
        self.assertIn("is George's", log)
        self.assertEqual(self.entry(theirs)["body"], BODY.strip() + "\n")
        self.assertEqual(tasks.get(self.store, t)["status"], "closed")
        with self.assertRaises(Refused) as x: balance.rewrite(self.store, mine, title="Later", by_task=t)
        self.assertIn("has landed", str(x.exception))
        balance.rewrite(self.store, mine, title="George's word"); balance.rewrite(self.store, theirs, body="George's body")
        self.assertEqual((self.entry(mine)["title"], self.entry(theirs)["body"]), ("George's word", "George's body\n"))

    def test_a_review_fix_corrects_the_entry_of_the_branch_it_fixes_and_the_reviewer_reads_it(self):
        """spec: balance 2.1; spec: reviews 2.15; line: reviews.py RECORD_ENTRY"""
        other = self.task("Another"); theirs = balance.add(self.store, "Theirs", BODY, "theirs", other)
        t = self.task("Count freeze once"); mine = "BL-" + t[2:]
        self.run_task(t, [{"sh": ADD}, {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [{"severity": "P1", "title": "The entry says twice to once; it was thrice", "detail": "d", "file": mine, "line": 0}], "earlier": []})
        reviews.review(self.store, t)
        e = self.entry(mine)
        self.assertIn(reviews.RECORD_ENTRY.format(code=mine, id=e["id"], file=balance.name(e), text=balance.text(e).strip()), self.asked()[-1]["prompt"])
        fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t)["id"]
        out = self.run_task(fix, [{"sh": "board balance rewrite %s --body 'Bug fix: thrice to once.'" % mine},
                                  {"sh": "board balance rewrite %s --body 'not mine'" % theirs},
                                  {"sh": "echo y >> x.txt && git add -A && git commit -qm fix && board check -- true"},
                                  {"sh": "board done --outcome 'The entry says thrice.' --answer '%s fixed'" % self.store.one("SELECT id FROM findings WHERE task_id = %s", t)["id"]}])
        self.assertEqual(self.entry(mine)["body"], "Bug fix: thrice to once.\n")
        self.assertIn("belongs to %s" % other, json.dumps(self.shell_log(out)))

    def test_george_begins_the_log_empty_only_where_the_game_has_none(self):
        """spec: balance 2.3"""
        self.assertFalse(balance.begun(self.store))
        code, out, err = self.board("balance", "begin"); self.assertEqual(code, 0, err)
        self.assertTrue(balance.begun(self.store)); self.assertEqual(balance.files(self.store)["Docs/BalanceLog/README.md"].startswith(balance.HEADER), True)
        code, _, err = self.board("balance", "begin"); self.assertIn("writes the balance log already", err)

    def test_george_brings_a_folder_of_entries_in_as_written(self):
        """spec: balance 2.2"""
        text = "# BL-rpg-ned: The Freeze Chance stat counted once in freeze buildup (6 Dec 2026)\n\n" + BODY
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "BL-rpg-ned-freeze-chance-counted-once.md"), "w") as f: f.write(text)
            with open(os.path.join(d, "README.md"), "w") as f: f.write("# Balance log entries\n")
            self.assertEqual(balance.load_folder(self.store, d), ["BL-rpg-ned"])
            with self.assertRaises(Refused) as x: balance.load_folder(self.store, d)
            self.assertIn("every entry of %s is in the store already" % d, str(x.exception))
            with open(os.path.join(d, "BL-late-came-by-hand.md"), "w") as f: f.write("# BL-late: Came by hand (7 Dec 2026)\n\nx\n")
            self.assertEqual(balance.load_folder(self.store, d), ["BL-late"])                            # again: only what is new
            os.rename(os.path.join(d, "BL-late-came-by-hand.md"), os.path.join(d, "BL-late-renamed.md"))
            with self.assertRaises(Refused) as x: balance.load_folder(self.store, d)
            self.assertIn("BL-late is in the store already, as BL-late-came-by-hand.md", str(x.exception))
            os.unlink(os.path.join(d, "BL-late-renamed.md"))
            with open(os.path.join(d, "BL-x-wrong.md"), "w") as f: f.write("# Not a heading\n\nbody\n")
            with self.assertRaises(Refused): balance.load_folder(self.store, d)
        files = balance.files(self.store)
        self.assertEqual(files["Docs/BalanceLog/BL-rpg-ned-freeze-chance-counted-once.md"], text)        # the same file again


    def test_two_entries_are_never_written_as_one_file(self):
        """spec: balance 1.3"""
        t = self.task("Two-handed axes")
        first = balance.add(self.store, "Two-handed axes", BODY, "2-handed-axes", t)
        with self.assertRaises(Refused) as x: balance.add(self.store, "Handed axes", BODY, "handed-axes", t)
        self.assertIn("would be written as BL-%s-2-handed-axes.md, the file of %s already" % (t[2:], first), str(x.exception))
        with tempfile.TemporaryDirectory() as d:                                                     # nor brought in from a folder
            with open(os.path.join(d, "BL-%s-2-handed-axes.md" % t[2:]), "w") as f: f.write("# BL-%s-2: Handed axes (6 Dec 2026)\n\nx\n" % t[2:])
            with self.assertRaises(Refused) as x: balance.load_folder(self.store, d)
            self.assertIn("the file of %s already" % first, str(x.exception))
        second = balance.add(self.store, "Handed axes", BODY, "axes-again", t)
        self.assertEqual(second, "BL-%s-2" % t[2:])
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM balance_entries")["n"], 2)


class InTheGame(BalanceCase):
    def test_a_session_adds_an_entry_and_its_batch_lands_it_on_the_games_main_without_another_tasks(self):
        """spec: balance 3.1; line: balance.py HEADER"""
        self.begin()
        george = balance.add(self.store, "Bosses hit harder", BODY, "bosses-hit-harder", on=datetime.date(2026, 12, 5))
        self.land_alone()                                                                                 # George's own go first, alone
        waiting = self.task("Not reviewed yet"); balance.add(self.store, "Not yet", BODY, "not-yet", waiting)
        t = self.task("Count freeze once")
        self.run_task(t, [{"sh": ADD}, {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertTrue(any("started with %s and the balance log" % t in x for x in did), did)
        pr, files = self.batch_files()
        mine = "Docs/BalanceLog/BL-%s-freeze-counted-once.md" % t[2:]
        self.assertEqual(sorted(files), sorted(["Docs/BalanceLog/%s-bosses-hit-harder.md" % george, mine, "Docs/BalanceLog/README.md"]))
        self.assertEqual(sh(self.origin, "git log -1 --format=%s " + pr["branch"]), "Generated by the board: the balance log, from its entries")
        self.green(pr); self.assertIn("landed", " ".join(landing.land(self.store)))
        landing.land(self.store)                                                                          # the merged pull request closes its task
        self.assertEqual(tasks.get(self.store, t)["status"], "closed")
        self.assertEqual(self.on_main(mine), "# BL-%s: The Freeze Chance stat counted once (%s)\n\nBug fix: twice to once." % (t[2:], balance.day(datetime.datetime.now(datetime.timezone.utc).date())))
        index = self.on_main("Docs/BalanceLog/README.md")
        self.assertTrue(index.startswith(balance.HEADER))
        self.assertLess(index.index("BL-" + t[2:]), index.index(george))                                    # newest first
        self.assertNotIn("not-yet", sh(self.origin, "git ls-tree -r --name-only main"))
        self.assertIsNotNone(self.entry("BL-" + t[2:])["published_at"])
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])                         # main has them all: no batch

    def test_the_log_reaches_the_game_alone_when_no_pull_request_waits(self):
        """spec: balance 3.2; line: batch.py WROTE"""
        self.begin(); balance.add(self.store, "Bosses hit harder", BODY, "bosses-hit-harder")
        did = landing.land(self.store)
        self.assertIn("started with the balance log alone", " ".join(did))
        pr, files = self.batch_files(); self.assertEqual(pr["title"], "The balance log, from the board's entries"); self.assertEqual(len(files), 2)
        self.assertIn("- The balance log under Docs/BalanceLog/, written from the board's balance log entries", pr["body"])
        self.assertEqual(sh(self.origin, "git log -1 --format=%s " + pr["branch"]), "Generated by the board: the balance log, from its entries")
        self.green(pr)
        self.assertIn("landed", landing.land(self.store)[0])
        self.assertIn("Docs/BalanceLog/README.md", sh(self.origin, "git ls-tree -r --name-only main"))
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])                         # nothing changed: no batch

    def test_the_folder_is_left_as_it_is_until_the_games_own_entries_are_imported(self):
        """spec: balance 2.3, 3.3, 3.4"""
        sh(self.game, "git pull -q --ff-only origin main")
        os.makedirs(os.path.join(self.game, "Docs", "BalanceLog"), exist_ok=True)
        old = "# BL-old: Old (1 Dec 2026)\n\nx\n"
        with open(os.path.join(self.game, "Docs", "BalanceLog", "BL-old-entry.md"), "w") as f: f.write(old)
        with open(os.path.join(self.game, "Docs", "BalanceLog", "README.md"), "w") as f: f.write("# The game's own index\n")
        sh(self.game, "git add -A && git commit -qm log && git push -q origin main")
        george = balance.add(self.store, "Bosses hit harder", BODY, "bosses-hit-harder")              # the first entry, before any import
        closed = self.task("Logged a records-only change"); balance.add(self.store, "Records only", BODY, "records-only", closed)
        tasks.done(self.store, closed, "Logged.")
        self.assertIsNone(balance.files(self.store))
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])
        self.assertEqual(self.on_main("Docs/BalanceLog/README.md"), "# The game's own index")
        code, _, err = self.board("balance", "begin")
        self.assertEqual(code, 1); self.assertIn("holds 1 entries (BL-old-entry.md", err)                 # it has a log: import it, not begin
        code, out, err = self.board("balance", "import", "--folder", os.path.join(workspace.game_main(self.store), "Docs", "BalanceLog"))
        self.assertEqual(code, 0, err)
        did = landing.land(self.store); self.assertIn("started with the balance log alone", " ".join(did))
        pr, files = self.batch_files()
        self.assertEqual(sorted(files), sorted(["Docs/BalanceLog/BL-old-entry.md", "Docs/BalanceLog/%s-bosses-hit-harder.md" % george,
                                                "Docs/BalanceLog/BL-%s-records-only.md" % closed[2:], "Docs/BalanceLog/README.md"]))
        self.assertEqual(sh(self.origin, "git show %s:Docs/BalanceLog/BL-old-entry.md" % pr["branch"]) + "\n", old)

    def test_a_review_fixs_entry_goes_with_the_branch_it_fixes_and_only_if_its_work_went_in(self):
        """spec: balance 3.4"""
        from board import landing as L
        self.begin(); self.land_alone()                                                                   # the log, begun empty: its index
        t = self.task("Count freeze once"); mine = "BL-" + t[2:]
        self.run_task(t, [{"sh": ADD}, {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [{"severity": "P1", "title": "Bleed too", "detail": "d", "file": "x.txt", "line": 1}], "earlier": []})
        reviews.review(self.store, t)
        fix = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t)["id"]
        finding = self.store.one("SELECT id FROM findings WHERE task_id = %s", t)["id"]
        self.run_task(fix, [{"sh": "board balance add --title 'Bleed counted once' --slug bleed-counted-once --body 'twice to once'"},
                            {"sh": "echo y >> x.txt && git add -A && git commit -qm fix && board check -- true"},
                            {"sh": "board done --outcome Fixed. --answer '%s fixed'" % finding}])
        unfinished = self.task("A fix the merge left out")
        with self.store.change("test.closed_not_done") as (cur, _):                                  # as landing closes a fix the merge left out
            cur.execute("UPDATE tasks SET origin = 'review', parent_id = %s, status = 'closed', outcome = %s WHERE id = %s", (t, L.NOT_DONE + "never pushed.", unfinished))
        left_out = balance.add(self.store, "Left out", BODY, "left-out", unfinished)
        dropped = self.task("A fix whose commit its branch no longer holds")                       # pushed, in review, then dropped from the branch
        side = sh(self.game, "git commit-tree HEAD^{tree} -p HEAD -m side")
        with self.store.change("run.end", dropped, commit=side) as (cur, _):
            cur.execute("UPDATE tasks SET origin = 'review', parent_id = %s, status = 'review' WHERE id = %s", (t, dropped))
        not_in = balance.add(self.store, "Not in the branch", BODY, "not-in-the-branch", dropped)
        working = self.task("A fix in review that pushed nothing the board kept")
        with self.store.change("test.working") as (cur, _):
            cur.execute("UPDATE tasks SET origin = 'review', parent_id = %s, status = 'review' WHERE id = %s", (t, working))
        still = balance.add(self.store, "Nothing kept", BODY, "nothing-kept", working)
        self.assertIsNone(self.entry("BL-" + fix[2:])["published_at"])                                     # its branch has not landed
        self.assertNotIn("bleed", " ".join(balance.files(self.store)))
        self.answers({"summary": "s", "findings": [], "earlier": [{"id": finding, "state": "resolved"}]}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertIn("started with %s and the balance log" % t, " ".join(did))
        pr, files = self.batch_files()
        self.assertIn("Docs/BalanceLog/BL-%s-bleed-counted-once.md" % fix[2:], files); self.assertIn("Docs/BalanceLog/%s-freeze-counted-once.md" % mine, files)
        for absent in (left_out, not_in, still): self.assertFalse([f for f in files if absent in f], absent)
        self.green(pr); landing.land(self.store); landing.land(self.store)
        self.assertEqual(tasks.get(self.store, t)["status"], "closed")
        self.assertIsNotNone(self.entry(mine)["published_at"]); self.assertIsNotNone(self.entry("BL-" + fix[2:])["published_at"])
        for absent in (left_out, not_in, still): self.assertIsNone(self.entry(absent)["published_at"], absent)    # the same as the batch wrote
        self.assertTrue(tasks.get(self.store, dropped)["outcome"].startswith(L.NOT_DONE))
        self.assertIn("Docs/BalanceLog/BL-%s-bleed-counted-once.md" % fix[2:], sh(self.origin, "git ls-tree -r --name-only main"))

    def test_entry_files_the_board_has_no_record_of_are_never_deleted_by_a_batch(self):
        """spec: balance 3.5"""
        self.begin(); self.land_alone()
        t = self.task("Logged by hand")
        self.run_task(t, [{"sh": "mkdir -p Docs/BalanceLog && printf '# BL-hand: By hand (1 Dec 2026)\\n\\nx\\n' > Docs/BalanceLog/BL-hand-by-hand.md "
                                 "&& git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)                                                                    # a pull request begun under the old way
        self.assertIn("%s is left out of this batch: it adds BL-hand-by-hand.md to Docs/BalanceLog/ by hand" % t, " ".join(did))
        self.assertEqual([x for x in did if "started" in x], [])
        fix = self.store.one("SELECT * FROM tasks WHERE parent_id = %s AND origin = 'review'", t)
        self.assertIn("BL-hand-by-hand.md", fix["body"])
        sh(self.game, "git checkout -q main && git pull -q --ff-only origin main")                       # one reaches main after the import
        with open(os.path.join(self.game, "Docs", "BalanceLog", "BL-late-came-late.md"), "w") as f: f.write("# BL-late: Came late (7 Dec 2026)\n\nx\n")
        sh(self.game, "git add -A && git commit -qm late && git push -q origin main")
        did = landing.land(self.store)
        self.assertIn("no batch is built for the game while its main's Docs/BalanceLog/ holds entries the board has no record of (BL-late-came-late.md)", " ".join(did))
        self.assertEqual([x for x in did if "started" in x], [])
        code, _, err = self.board("balance", "import", "--folder", os.path.join(workspace.game_main(self.store), "Docs", "BalanceLog"))
        self.assertEqual(code, 0, err)
        did = landing.land(self.store); self.assertIn("started with the balance log alone", " ".join(did))
        self.assertIn("Docs/BalanceLog/BL-late-came-late.md", self.batch_files()[1])


    def test_a_pull_request_that_edits_an_imported_entry_file_is_sent_back_not_overwritten(self):
        """spec: balance 3.6"""
        sh(self.game, "git pull -q --ff-only origin main")
        os.makedirs(os.path.join(self.game, "Docs", "BalanceLog"), exist_ok=True)
        old = "# BL-old: Old (1 Dec 2026)\n\nTwice to once.\n"
        with open(os.path.join(self.game, "Docs", "BalanceLog", "BL-old-entry.md"), "w") as f: f.write(old)
        sh(self.game, "git add -A && git commit -qm log && git push -q origin main")
        t = self.task("Correct the old entry")                                                         # in flight before the import
        self.run_task(t, [{"sh": "printf '# BL-old: Old (1 Dec 2026)\\n\\nThrice to once.\\n' > Docs/BalanceLog/BL-old-entry.md "
                                 "&& git add -A && git commit -qm correct && board check -- true"}, {"sh": DONE}])
        self.assertEqual(balance.load_folder(self.store, os.path.join(self.game, "Docs", "BalanceLog")), ["BL-old"])
        self.land_alone()                                                                                 # the board's index
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertIn("%s is left out of this batch: it changes BL-old-entry.md in Docs/BalanceLog/ by hand, which the batch would undo" % t, " ".join(did))
        self.assertEqual([x for x in did if "started" in x], [])
        fix = self.store.one("SELECT * FROM tasks WHERE parent_id = %s AND origin = 'review'", t)
        self.assertIn("changes or deletes BL-old-entry.md", fix["body"])
        self.assertEqual(self.on_main("Docs/BalanceLog/BL-old-entry.md") + "\n", old)                    # main is untouched
        self.assertEqual(self.entry("BL-old")["body"], "Twice to once.\n")
        sh(self.game, "git fetch -q origin && git checkout -q main && git pull -q --ff-only origin main "  # George merges it by hand
                      "&& git merge -q --no-ff -m 'Merge by hand' origin/%s && git push -q origin main" % tasks.get(self.store, t)["branch"])
        corrected = "# BL-old: Old (1 Dec 2026)\n\nThrice to once.\n"
        balance.add(self.store, "Since", BODY, "since")                                                  # a record change waiting: alone would carry it
        did = landing.land(self.store)
        self.assertIn("no batch is built for the game while its main's Docs/BalanceLog/ holds files changed or deleted by hand since the board wrote them (BL-old-entry.md)", " ".join(did))
        self.assertEqual([x for x in did if "started" in x], [])
        self.assertEqual(self.on_main("Docs/BalanceLog/BL-old-entry.md") + "\n", corrected)              # the correction stands
        code, out, err = self.board("balance", "import", "--folder", os.path.join(workspace.game_main(self.store), "Docs", "BalanceLog"))
        self.assertEqual(code, 0, err); self.assertIn("BL-old", out)
        self.assertEqual(self.entry("BL-old")["body"], "Thrice to once.\n")                            # the entry takes it
        self.land_alone()
        self.assertEqual(self.on_main("Docs/BalanceLog/BL-old-entry.md") + "\n", corrected)

    def test_a_file_changed_on_main_and_on_the_board_both_waits_for_george_to_say_which_stands(self):
        """spec: balance 3.7"""
        self.begin(); self.land_alone()
        one = balance.add(self.store, "One", "Twice to once.", "one"); two = balance.add(self.store, "Two", "Ten to five.", "two")
        self.land_alone()
        log = os.path.join(self.game, "Docs", "BalanceLog")
        sh(self.game, "git fetch -q origin && git checkout -q main && git pull -q --ff-only origin main")
        with open(os.path.join(log, "%s-one.md" % one), "w") as f: f.write("# %s: One (%s)\n\nThrice to once.\n" % (one, balance.day(self.entry(one)["entry_date"])))
        os.unlink(os.path.join(log, "%s-two.md" % two))
        sh(self.game, "git add -A && git commit -qm 'by hand' && git push -q origin main")
        balance.rewrite(self.store, one, body="Four times to once.")                                      # and on the board, after it landed
        did = landing.land(self.store)
        self.assertIn("(%s)" % ", ".join(sorted(["%s-one.md" % one, "%s-two.md" % two])), " ".join(did)); self.assertEqual([x for x in did if "started" in x], [])
        folder = os.path.join(workspace.game_main(self.store), "Docs", "BalanceLog")
        code, _, err = self.board("balance", "import", "--folder", folder)
        self.assertEqual(code, 1); self.assertIn("%s changed on the game's main and on the board both" % one, err)
        self.assertEqual(self.entry(one)["body"], "Four times to once.\n")
        code, out, err = self.board("balance", "import", "--folder", folder, "--overwrite", one, "--overwrite", two)
        self.assertEqual(code, 0, err)
        self.land_alone()                                                                                  # the board's entries stand
        self.assertIn("Four times to once.", self.on_main("Docs/BalanceLog/%s-one.md" % one))
        self.assertIn("Ten to five.", self.on_main("Docs/BalanceLog/%s-two.md" % two))
        sh(self.game, "git pull -q --ff-only origin main")
        with open(os.path.join(log, "%s-one.md" % one), "w") as f: f.write("# %s: One (%s)\n\nFive times to once.\n" % (one, balance.day(self.entry(one)["entry_date"])))
        sh(self.game, "git add -A && git commit -qm 'by hand again' && git push -q origin main")
        balance.rewrite(self.store, one, body="Six times to once.")
        workspace.game_main(self.store)                                                                    # brought up to main
        code, out, err = self.board("balance", "import", "--folder", folder, "--take", one)
        self.assertEqual(code, 0, err); self.assertEqual(self.entry(one)["body"], "Five times to once.\n")   # main's stands
        self.assertEqual([x for x in landing.land(self.store) if "no batch" in x], [])


class Isolated(BalanceCase):
    def test_a_log_that_fails_ci_alone_blames_no_pull_request(self):
        """spec: reviews 3.17"""
        self.begin()
        balance.add(self.store, "Bosses hit harder", BODY, "bosses-hit-harder")
        t = self.task("Count freeze once")
        self.run_task(t, [{"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store); self.assertIn("started with the balance log alone", " ".join(did))   # not with the pull request
        pr, _ = self.batch_files(); self.checks(pr, "FAILURE")
        landing.land(self.store); did = landing.land(self.store)
        self.assertIn("the balance log alone fail CI", " ".join(did))
        did = landing.land(self.store)
        self.assertIn("no batch of pull requests is built while the pages the board writes from its records (the balance log) fail CI alone", " ".join(did))
        self.assertEqual([x for x in did if "started" in x], [])
        self.assertIsNone(self.store.one("SELECT id FROM tasks WHERE parent_id = %s", t))                     # nobody is sent back for it
        balance.rewrite(self.store, "BL-" + self.store.one("SELECT id FROM balance_entries")["id"][2:], body="Fixed.")
        did = landing.land(self.store); self.assertIn("started with the balance log alone", " ".join(did))
        self.green(self.batch_files()[0]); landing.land(self.store)
        did = landing.land(self.store); self.assertIn("started with %s (pull request" % t, " ".join(did))
