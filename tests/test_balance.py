"""Balance log entries: what an entry is, who adds and rewrites one, and how the log reaches the game.
Spec: docs/reference/specs/balance.md."""
import datetime, json, os, tempfile

from board import balance, landing, reviews, tasks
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
    def green(self, pr):
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json")
        with open(path) as f: prs = json.load(f)
        prs[pr["branch"]]["statusCheckRollup"] = [{"name": "Core rules (.NET)", "conclusion": "SUCCESS"}, {"name": "All suites (Unity EditMode and PlayMode)", "conclusion": "SUCCESS"}]
        with open(path, "w") as f: json.dump(prs, f)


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

    def test_george_brings_a_folder_of_entries_in_as_written(self):
        """spec: balance 2.2"""
        text = "# BL-rpg-ned: The Freeze Chance stat counted once in freeze buildup (6 Dec 2026)\n\n" + BODY
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "BL-rpg-ned-freeze-chance-counted-once.md"), "w") as f: f.write(text)
            with open(os.path.join(d, "README.md"), "w") as f: f.write("# Balance log entries\n")
            self.assertEqual(balance.load_folder(self.store, d), ["BL-rpg-ned"])
            with self.assertRaises(Refused) as x: balance.load_folder(self.store, d)
            self.assertIn("in the store already", str(x.exception))
            with open(os.path.join(d, "BL-x-wrong.md"), "w") as f: f.write("# Not a heading\n\nbody\n")
            with self.assertRaises(Refused): balance.load_folder(self.store, d)
        files = balance.files(self.store)
        self.assertEqual(files["Docs/BalanceLog/BL-rpg-ned-freeze-chance-counted-once.md"], text)        # the same file again


class InTheGame(BalanceCase):
    def test_a_batch_writes_the_log_with_its_own_tasks_entries_and_not_another_tasks_yet(self):
        """spec: balance 3.1; line: balance.py HEADER"""
        george = balance.add(self.store, "Bosses hit harder", BODY, "bosses-hit-harder", on=datetime.date(2026, 12, 5))
        waiting = self.task("Not reviewed yet"); balance.add(self.store, "Not yet", BODY, "not-yet", waiting)
        t = self.task("Count freeze once")
        self.run_task(t, [{"sh": ADD}, {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": DONE}])
        self.answers({"summary": "s", "findings": [], "earlier": []}); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertTrue(any("started with %s and the balance log" % t in x for x in did), did)
        pr, files = self.batch_files()
        mine = "Docs/BalanceLog/BL-%s-freeze-counted-once.md" % t[2:]
        self.assertEqual(sorted(files), sorted(["Docs/BalanceLog/%s-bosses-hit-harder.md" % george, mine, "Docs/BalanceLog/README.md"]))
        page = sh(self.origin, "git show %s:%s" % (pr["branch"], mine))
        self.assertEqual(page, "# BL-%s: The Freeze Chance stat counted once (%s)\n\nBug fix: twice to once." % (t[2:], balance.day(datetime.datetime.now(datetime.timezone.utc).date())))
        index = sh(self.origin, "git show %s:Docs/BalanceLog/README.md" % pr["branch"])
        self.assertTrue(index.startswith(balance.HEADER))
        self.assertLess(index.index("BL-" + t[2:]), index.index(george))                                    # newest first
        self.assertEqual(sh(self.origin, "git log -1 --format=%s " + pr["branch"]), "Generated by the board: the balance log, from its entries")

    def test_the_log_reaches_the_game_alone_when_no_pull_request_waits(self):
        """spec: balance 3.2"""
        balance.add(self.store, "Bosses hit harder", BODY, "bosses-hit-harder")
        did = landing.land(self.store)
        self.assertIn("started with the balance log alone", " ".join(did))
        pr, files = self.batch_files(); self.assertEqual(pr["title"], "The balance log, from the board's entries"); self.assertEqual(len(files), 2)
        self.green(pr)
        self.assertIn("landed", landing.land(self.store)[0])
        self.assertIn("Docs/BalanceLog/README.md", sh(self.origin, "git ls-tree -r --name-only main"))
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])                         # nothing changed: no batch

    def test_a_store_with_no_entry_leaves_the_folder_as_it_is(self):
        """spec: balance 3.3"""
        sh(self.game, "git pull -q --ff-only origin main")
        os.makedirs(os.path.join(self.game, "Docs", "BalanceLog"), exist_ok=True)
        with open(os.path.join(self.game, "Docs", "BalanceLog", "BL-old-entry.md"), "w") as f: f.write("# BL-old: Old (1 Dec 2026)\n\nx\n")
        sh(self.game, "git add -A && git commit -qm log && git push -q origin main")
        self.assertIsNone(balance.files(self.store))
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])
        self.assertIn("Docs/BalanceLog/BL-old-entry.md", sh(self.origin, "git ls-tree -r --name-only main"))
