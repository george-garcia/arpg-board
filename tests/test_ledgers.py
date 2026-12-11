"""The PoE2 ledgers as records: what an entry is, how a new one is named, and how the batch writes the ledgers' pages
into the game. Spec: docs/reference/specs/ledgers.md."""
import os, threading, time
from unittest import mock

from markdown_it import MarkdownIt

from board import batch, export, landing, ledgers, records, reviews, tasks, workspace
from board.store import Refused, Store
from tests.support import sh
from tests.test_reviews import CLEAN, GREEN, ReviewCase

PAGE = """# The rendering intake's ledger

Everything the intake finds. Lines keep their numbers.

## 1. From the inbox

| Line | Kind | What it became | From |
|---|---|---|---|
| R-001i | closed | The stage's way into the code | inbox, 22 Nov 2026 |
| R-002 | bug | Two \\| pipes in one cell | stage B |

### The frame reader (§2, §3)

- **R-120** **The colour pass tests EQUAL.** Buckets 7, 9 and 10
  draw in the colour pass with depth compare Equal.
- **R-121** **A colour pass's target set is picked from its first bucket.**

### 11a. Closed by D1

| Line | Closed |
|---|---|
| R-002 | fixed in D1 |

**Not assessed**: no look judged.
"""


class LedgerCase(ReviewCase):
    def setUp(self):
        super().setUp()
        records.set_setting(self.store, "ledgers", "rendering:R")
        self.on_main(PAGE)

    def on_main(self, text, ledger="rendering"):
        sh(self.game, "git pull -q --ff-only origin main")                                  # a batch may have landed meanwhile
        os.makedirs(os.path.join(self.game, ledgers.FOLDER), exist_ok=True)
        with open(os.path.join(self.game, ledgers.path(ledger)), "w") as f: f.write(text)
        sh(self.game, "git add -A && git commit -qm ledger && git push -q origin main")

    def batch_page(self, ledger="rendering"):
        return sh(self.origin, "git show %s:%s" % (self.batch_pr()["branch"], ledgers.path(ledger))) + "\n"

    def adding(self, title, text, file):
        """A task whose session adds one entry to the rendering ledger and commits a file, reviewed clean."""
        t = self.task(title, owner="technical-art")
        self.run_task(t, [{"sh": "board ledger add rendering --kind bug --text '%s'" % text},
                          {"sh": "echo x > %s && git add -A && git commit -qm work && board check -- test -f %s" % (file, file)},
                          {"sh": "board done --outcome 'Done.'"}])
        self.answers(CLEAN); reviews.review(self.store, t)
        return t

    def landed(self):
        self.batch_pr(statusCheckRollup=GREEN); self.assertIn("landed", landing.land(self.store)[0]); landing.land(self.store)


class WhatAnEntryIs(LedgerCase):
    def test_a_ledger_is_imported_once_one_record_a_row_each_keeping_its_id_and_its_page_is_what_was_written(self):
        """spec: ledgers 1.1, 1.2, 2.1"""
        rows = ledgers.blocks(PAGE)
        self.assertEqual("".join(t for _, t in rows), PAGE)                                     # to the byte
        self.assertEqual([n for n, _ in rows if n], ["R-001i", "R-002", "R-120", "R-121", "R-002"])
        self.assertEqual(sum(1 for _, t in rows if t.startswith("|")), 7)                       # one record a row, heads included
        self.assertIn("  draw in the colour pass", dict((n, t) for n, t in rows if n)["R-120"])  # an item keeps what is indented under it
        self.assertEqual(ledgers.import_page(self.store, "rendering", PAGE), len(rows))
        page = export.ledger_page("rendering", "R", ledgers.entries(self.store, "rendering"))
        self.assertEqual(export.without_ledger_head(page), PAGE)
        with self.assertRaisesRegex(Refused, "records already"): ledgers.import_page(self.store, "rendering", PAGE)
        records.set_setting(self.store, "ledgers", "monsters:L")
        written = export.LEDGER_HEADER + "\n\n" + export.LEDGER_NAMING.format(ledger="monsters", letters="L") + "\n\n| L-01 | x |\n"
        self.assertEqual(ledgers.pages(self.store, lambda p: written), {ledgers.path("monsters"): written})      # a written page loses its head
        self.assertEqual(ledgers.entries(self.store, "monsters")[0]["text"], "| L-01 | x |\n")
        with self.assertRaisesRegex(Refused, "name:letters"): records.set_setting(self.store, "ledgers", "rendering")

    def test_a_new_entry_is_named_by_its_task_and_one_about_an_earlier_line_carries_that_lines_id(self):
        """spec: ledgers 2.2, 2.3"""
        a = self.task("Read the fog", owner="technical-art"); b = self.task("Read the water", owner="technical-art")
        self.assertEqual(ledgers.add(self.store, "rendering", "bug", "The fog's first entry.", a), "R-%s-1" % a[2:])
        self.assertEqual(ledgers.add(self.store, "rendering", "bug", "The water's first entry.", b), "R-%s-1" % b[2:])
        self.assertEqual(ledgers.add(self.store, "rendering", "read PoE2", "The fog's second.", a), "R-%s-2" % a[2:])
        self.assertEqual(ledgers.add(self.store, "rendering", "closed", "Fixed by the fog's part.", a, about="R-120"), "R-120")
        self.assertEqual(ledgers.add(self.store, "rendering", "closed", "And the water's.", b, about="R-%s-1" % a[2:]), "R-%s-1" % a[2:])
        for kw, said in ((dict(ledger="lighting"), "is not a ledger"), (dict(about="R-999"), "no line R-999"), (dict(kind=" "), "has a kind"),
                         (dict(text=" "), "text")):
            with self.assertRaisesRegex(Refused, said): ledgers.add(self.store, **dict(dict(ledger="rendering", kind="bug", text="t", task_id=a), **kw))
        tasks.done(self.store, b, "Read.")
        with self.assertRaisesRegex(Refused, "is closed"): ledgers.add(self.store, "rendering", "bug", "Late.", b)
        rows = [r for r in ledgers.entries(self.store, "rendering", extra=[a]) if r["task_id"]]
        self.assertEqual([(r["name"], r["about"]) for r in rows],
                         [("R-%s-1" % a[2:], None), ("R-%s-1" % b[2:], None), ("R-%s-2" % a[2:], None), (None, "R-120"), (None, "R-%s-1" % a[2:])])
        page = export.ledger_page("rendering", "R", ledgers.entries(self.store, "rendering", extra=[a]))
        self.assertIn("## Read the fog (`%s`)\n\n%s\n| R-%s-1 | bug | The fog's first entry. |\n" % (a, export.LEDGER_TABLE, a[2:]), page)
        self.assertIn("| R-120 | closed | Fixed by the fog's part. |\n", page)
        self.assertLess(page.index("Read the fog"), page.index("Read the water"))              # a task's entries together, by its first

    def test_a_row_that_names_several_lines_is_one_record_found_by_each(self):
        """spec: ledgers 2.1, 2.3"""
        page = ("| Line | Closed by |\n|---|---|\n| R-679, R-043 | the fog's part |\n| R-013i, R-663 and every part 7 line | the water |\n"
                "| R-640, R-638 (the water's half), R-543 | split |\n\n- **R-700, R-701** **Two at once.**\n")
        rows = ledgers.blocks(page)
        self.assertEqual([n for n, _ in rows], [None, None, "R-679", "R-013i", "R-640", "R-700"])              # one record a row
        self.assertEqual(ledgers.ids(rows[2][1]), ["R-679", "R-043"])
        ledgers.import_page(self.store, "rendering", page)
        self.assertEqual(ledgers.names(self.store, "rendering"),
                         {"R-679", "R-043", "R-013i", "R-663", "R-640", "R-638", "R-543", "R-700", "R-701"})
        t = self.task("Read the fog", owner="technical-art")
        for line in ("R-679", "R-043", "R-663", "R-701"):
            self.assertEqual(ledgers.add(self.store, "rendering", "closed", "Closed again.", t, about=line), line)
        written = export.ledger_page("rendering", "R", ledgers.entries(self.store, "rendering"))
        self.assertEqual(export.without_ledger_head(written), page)                              # its page as it was

    def test_a_page_the_board_wrote_is_imported_again_keeping_its_new_entries_names_in_full(self):
        """spec: ledgers 2.1, 2.3"""
        rows = [{"task_id": None, "text": PAGE}] + [dict(task_id="t-" + x, title="Read " + x, name="R-%s-1" % x, about=None, kind="bug", text="x")
                                                   for x in ("qcnn", "2abc")]
        written = export.ledger_page("rendering", "R", rows)
        self.assertEqual([ledgers.ids(t) for _, t in ledgers.blocks(written) if _ and "-1 " in t], [["R-qcnn-1"], ["R-2abc-1"]])
        ledgers.import_page(self.store, "rendering", written)
        self.assertTrue({"R-qcnn-1", "R-2abc-1", "R-001i", "R-120"} <= ledgers.names(self.store, "rendering"))
        self.assertNotIn("R-2abc", ledgers.names(self.store, "rendering"))
        t = self.task("Read the fog", owner="technical-art")
        for line in ("R-qcnn-1", "R-2abc-1"):
            self.assertEqual(ledgers.add(self.store, "rendering", "closed", "Closed.", t, about=line), line)

    def test_the_page_is_written_back_to_its_last_newline(self):
        """spec: ledgers 2.1"""
        t = {"task_id": "t-qcnn", "title": "Read the fog", "name": "R-qcnn-1", "about": None, "kind": "bug", "text": "x"}
        for end in ("", "\n", "\n\n\n"):
            text = PAGE.rstrip("\n") + end
            page = export.ledger_page("rendering", "R", [{"task_id": None, "text": text}])
            self.assertEqual(export.without_ledger_head(page), text)                          # no new entries: as it was
            page = export.ledger_page("rendering", "R", [{"task_id": None, "text": text}, t])
            self.assertTrue(export.without_ledger_head(page).startswith(text))
            self.assertRegex(page, r"judged\.\n\n+## Read the fog")                             # a blank line at least before the entries
            self.assertTrue(page.endswith("| R-qcnn-1 | bug | x |\n"))

    def test_an_add_that_needs_nothing_of_main_does_not_wait_on_the_games_checkout(self):
        """spec: ledgers 2.3, 2.4"""
        ledgers.import_page(self.store, "rendering", PAGE)
        t = self.task("Read the fog", owner="technical-art")
        def busy(store): raise Refused("the board's copy of the game is being read by a check that has not finished")
        with mock.patch.object(workspace, "game_main", busy):
            self.assertEqual(ledgers.add(self.store, "rendering", "bug", "Seen.", t), "R-%s-1" % t[2:])
            self.assertEqual(ledgers.add(self.store, "rendering", "closed", "Fixed.", t, about="R-120"), "R-120")
            with self.assertRaisesRegex(Refused, "being read by a check"):                    # a line it does not know: main is read
                ledgers.add(self.store, "rendering", "closed", "Fixed.", t, about="R-838")

    def test_an_add_waiting_on_the_games_checkout_for_a_line_keeps_no_other_add_waiting(self):
        """spec: ledgers 2.3, 2.4"""
        ledgers.import_page(self.store, "rendering", PAGE)
        self.on_main(PAGE + "- **R-838** **A line landed by hand.**\n")
        a, b = (self.task("Read the %s" % w, owner="technical-art") for w in ("fog", "water"))
        reading, checkout_free = threading.Event(), threading.Event()
        def held_checkout(store):                       # a game check holds the checkout until it is let go
            reading.set(); checkout_free.wait(10); return self.game
        went, failed = [], []
        def about():
            s = Store(self.store.host, self.store.port, self.store.database)
            try: went.append(ledgers.add(s, "rendering", "closed", "Fixed.", a, about="R-838"))
            except Exception as e: failed.append(e)
            finally: s.close()
        with mock.patch.object(workspace, "game_main", held_checkout), mock.patch.object(ledgers, "WAIT", 1):
            run = threading.Thread(target=about); run.start()
            self.assertTrue(reading.wait(10))
            time.sleep(0.2)
            try: self.assertEqual(ledgers.add(self.store, "rendering", "bug", "Seen meanwhile.", b), "R-%s-1" % b[2:])
            finally: checkout_free.set(); run.join()
        self.assertEqual((went, failed), (["R-838"], []))
        self.assertEqual([r["name"] or r["about"] for r in self.store.all(
            "SELECT name, about FROM ledger_entries WHERE task_id IS NOT NULL ORDER BY place")], ["R-%s-1" % b[2:], "R-838"])

    def test_adds_from_two_sessions_at_once_take_their_places_one_after_the_other(self):
        """spec: ledgers 2.4"""
        ledgers.import_page(self.store, "rendering", PAGE)
        ids = [self.task("Read the %s" % w, owner="technical-art") for w in ("fog", "water", "sky")]
        late = ledgers.now
        def slow():                                     # each add reads the last place, then waits before it writes its own
            time.sleep(0.4); return late()
        went, failed = [], []
        def add(t):
            s = Store(self.store.host, self.store.port, self.store.database)
            try: went.append(ledgers.add(s, "rendering", "bug", "Seen at once.", t))
            except Exception as e: failed.append(e)
            finally: s.close()
        with mock.patch.object(ledgers, "now", slow):
            runs = [threading.Thread(target=add, args=(t,)) for t in ids]
            for r in runs: r.start()
            for r in runs: r.join()
        self.assertEqual(failed, [])
        self.assertEqual(sorted(went), sorted("R-%s-1" % t[2:] for t in ids))
        places = [r["place"] for r in self.store.all("SELECT place FROM ledger_entries WHERE task_id IS NOT NULL ORDER BY place")]
        last = len(ledgers.blocks(PAGE))
        self.assertEqual(places, [last + 1, last + 2, last + 3])


class InTheGame(LedgerCase):
    def test_two_tasks_that_each_add_an_entry_land_in_one_batch_with_no_clash(self):
        """spec: ledgers 2.2, 3.1"""
        a = self.adding("Read the fog", "The fog reads its height.", "a.txt")
        b = self.adding("Read the water", "The water reads its depth.", "b.txt")
        names = sorted(r["name"] for r in self.store.all("SELECT name FROM ledger_entries WHERE task_id IS NOT NULL"))
        self.assertEqual(names, sorted(["R-%s-1" % a[2:], "R-%s-1" % b[2:]]))                   # neither took "the next number"
        did = landing.land(self.store); self.assertIn("started with the ledgers alone", " ".join(did))      # the import's head goes first, alone (reviews 3.17)
        self.batch_pr(statusCheckRollup=GREEN); self.assertIn("landed", landing.land(self.store)[0])
        did = landing.land(self.store); pr = self.batch_pr()
        self.assertEqual(did, ["batch %s started with %s, %s and the ledgers (pull request %d); CI tests it once" % (pr["branch"], a, b, pr["number"])])
        self.assertEqual(sh(self.origin, "git log -1 --format=%s " + pr["branch"]), "Generated by the board: the ledgers, from their entries")
        page = self.batch_page()
        self.assertTrue(page.startswith(export.LEDGER_HEADER)); self.assertIn(PAGE, page)
        self.assertIn("| R-%s-1 | bug | The fog reads its height. |" % a[2:], page)
        self.assertIn("| R-%s-1 | bug | The water reads its depth. |" % b[2:], page)
        self.assertIn("- The PoE2 ledgers under Docs/Reference/PoE2/, written from the board's ledger entries", pr["body"])
        self.landed()
        self.assertEqual((self.row(a)["status"], self.row(b)["status"]), ("closed", "closed"))
        self.assertEqual(sh(self.origin, "git show main:" + ledgers.path("rendering")) + "\n", page)
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])           # nothing changed: no batch

    def test_a_tasks_entries_wait_for_it_and_a_ledger_reaches_the_game_alone_saying_how_an_entry_is_named(self):
        """spec: ledgers 3.1, 3.3; line: export.py LEDGER_HEADER, LEDGER_NAMING, LEDGER_TABLE; line: batch.py WROTE"""
        t = self.task("Read the fog", owner="technical-art")
        ledgers.add(self.store, "rendering", "bug", "Not yet.", t)
        did = landing.land(self.store)
        self.assertIn("started with the ledgers alone", " ".join(did))
        self.assertEqual(self.batch_pr()["title"], "The ledgers, from the board's ledger entries")
        page = self.batch_page()
        self.assertEqual(page, export.LEDGER_HEADER + "\n\n" + export.LEDGER_NAMING.format(ledger="rendering", letters="R") + "\n\n" + PAGE)
        shown = MarkdownIt("commonmark").render(page)                                           # as the page is read on GitHub
        for said in ("<code>board ledger add rendering --kind &lt;kind&gt; --text &lt;what&gt;</code>",
                     "names it <code>R-&lt;its task's id&gt;-&lt;n&gt;</code>", "<code>--about &lt;its id&gt;</code>"):
            self.assertIn(said, shown)                                                          # no placeholder taken for a tag
        self.assertNotIn("Not yet.", page)                                                     # its task has not landed
        self.landed()
        tasks.done(self.store, t, "Read; nothing to merge.")
        did = landing.land(self.store); self.assertIn("started with the ledgers alone", " ".join(did))
        self.assertIn("## Read the fog (`%s`)\n\n| Line | Kind | What |\n|---|---|---|\n| R-%s-1 | bug | Not yet. |\n" % (t, t[2:]), self.batch_page())

    def test_a_hand_written_row_that_lands_after_the_import_is_kept(self):
        """spec: ledgers 2.5"""
        t = self.task("Read the fog", owner="technical-art")
        ledgers.add(self.store, "rendering", "bug", "The fog reads its height.", t)            # imports main's page as it is now
        later = PAGE.replace("| R-002 | fixed in D1 |\n", "| R-002 | fixed in D1 |\n| R-831 | closed by an older batch |\n")
        self.on_main(later)                                                                      # a batch built before the import lands
        self.assertEqual(ledgers.add(self.store, "rendering", "closed", "Closed before the next batch.", t, about="R-831"), "R-831")
        tasks.done(self.store, t, "Read; nothing to merge.")
        did = landing.land(self.store); self.assertIn("started with the ledgers alone", " ".join(did))
        page = self.batch_page()
        self.assertIn(later, page)                                                               # the landed row is not written over
        self.assertIn("| R-%s-1 | bug | The fog reads its height. |" % t[2:], page)
        self.assertIn("| R-831 | closed | Closed before the next batch. |", page)
        self.assertEqual(self.store.all("SELECT name FROM ledger_entries WHERE task_id IS NOT NULL"), [{"name": "R-%s-1" % t[2:]}, {"name": None}])
        self.assertIn("R-831", ledgers.names(self.store, "rendering"))
        self.landed()
        self.assertEqual([x for x in landing.land(self.store) if "started" in x], [])           # the board's page is not hand-written: no change

    def test_a_pull_request_that_edits_a_ledger_by_hand_is_left_out_and_sent_back(self):
        """spec: ledgers 2.2, 3.2"""
        t = self.task("Add a line by hand", owner="technical-art")
        self.run_task(t, [{"sh": "echo '| R-003 | bug | by hand |' >> %s && git add -A && git commit -qm work && board check -- true" % ledgers.path("rendering")},
                          {"sh": "board done --outcome 'Done.'"}])
        self.answers(CLEAN); reviews.review(self.store, t)
        ok = self.adding("Read the fog", "The fog reads its height.", "a.txt")
        did = landing.land(self.store); self.assertIn("started with the ledgers alone", " ".join(did))      # the import's head goes first, alone (reviews 3.17)
        self.batch_pr(statusCheckRollup=GREEN); self.assertIn("landed", landing.land(self.store)[0])
        did = landing.land(self.store)
        self.assertIn("%s is left out of this batch: it edits %s by hand; a task to take that out is filed" % (t, ledgers.path("rendering")), did)
        self.assertIn("started with %s and the ledgers" % ok, " ".join(did))
        fix = self.store.one("SELECT title, body, owner FROM tasks WHERE parent_id = %s AND origin = 'review'", t)
        self.assertEqual((fix["title"], fix["owner"]), ("Take the hand edits out of the ledgers: Add a line by hand", "technical-art"))
        self.assertIn("board ledger add", fix["body"])
        self.assertEqual(self.stage(t), "Fixes needed")
        self.landed()
        fix_id = self.store.one("SELECT id FROM tasks WHERE parent_id = %s AND origin = 'review'", t)["id"]
        self.run_task(fix_id, [{"sh": "git checkout -q HEAD~1 -- %s && board ledger add rendering --kind bug --text 'by hand, now an entry' "
                                      "&& git commit -qam 'as an entry' && board check -- true" % ledgers.path("rendering")},
                               {"sh": "board done --outcome 'The row is an entry.'"}])
        mine = self.store.one("SELECT name, task_id FROM ledger_entries WHERE task_id IS NOT NULL AND text LIKE 'by hand%%'")
        self.assertEqual(mine, {"name": "R-%s-1" % t[2:], "task_id": t})                     # the entry is the pull request's that lands it
        self.answers(CLEAN); reviews.review(self.store, t)
        did = landing.land(self.store)
        self.assertIn("started with %s and the ledgers" % t, " ".join(did))
        self.assertIn("## Add a line by hand (`%s`)\n\n%s\n| R-%s-1 | bug | by hand, now an entry |\n" % (t, export.LEDGER_TABLE, t[2:]), self.batch_page())
        self.assertNotIn(fix_id, self.batch_page())
        self.landed()
        self.assertEqual(self.row(t)["status"], "closed")

    def test_a_ledger_renamed_within_its_folder_is_an_edit_by_hand(self):
        """spec: ledgers 3.2"""
        sh(self.game, "git checkout -qb renames && git mv %s %s && git commit -qm moved" % (ledgers.path("rendering"), ledgers.FOLDER + "rendering-ledger-old.md"))
        self.assertEqual(batch._ledgers_edited(self.store, self.game, "main", "renames"), [ledgers.path("rendering")])
