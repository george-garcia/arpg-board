"""The lighting sort's migration (migration/lighting-sort/, task t-b3t7): its reconciliation against the sort, and its
import into a throwaway board, read back and exported as the game's rules pages. It touches no real board."""
import contextlib, importlib.util, io, os, subprocess, sys, tempfile, unittest

from board import cli, export, rules, tasks
from tests.support import StoreCase

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "migration", "lighting-sort")


def load():
    sys.path.insert(0, FOLDER)
    try:
        spec = importlib.util.spec_from_file_location("lighting_disposition", os.path.join(FOLDER, "disposition.py"))
        d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
        return d
    finally:
        sys.path.remove(FOLDER)


D = load()
R = D.R


class TheSortIsReconciled(StoreCase):
    def test_every_row_of_the_sort_is_parsed_and_every_rule_row_placed(self):
        rows, where, bad = D.place()
        self.assertEqual(bad, [])
        self.assertEqual((len(D.table_rows()), len(rows)), (1433, 493))
        region = [r for r in rows.values() if r["where"] == "GR2 region kinds"]       # its cell holds an escaped pipe
        self.assertEqual(len(region), 1); self.assertIn("1 / max(|s|, 1e-7)", region[0]["text"])
        judged = {r for r, row in rows.items() if row["enforced"] == "judged"}
        self.assertEqual(len(judged), 74)
        marked = {r for _c, _s, _t, _w, e, rs in R.RECORDS if e == R.J for r in rs}
        self.assertEqual(judged - marked, set())
        for r, row in rows.items():
            if row["state"] in ("part", "missing"):
                self.assertTrue(any(not w.startswith("pointer:") for w in where[r]) or r in {x for _t, rs in R.POINTERS for x in rs}, r)

    def test_a_dropped_row_or_a_row_left_to_a_partial_page_fails(self):
        real = D.cells
        try:
            D.cells = lambda line: [c.strip() for c in line.strip().strip("|").split("|")]   # the parser before review round 1
            self.assertIn("the sort has 493 rule rows; 492 were parsed", D.place()[2])
        finally:
            D.cells = real
        kept = R.RECORDS[:]
        try:
            R.RECORDS[:] = [x for x in R.RECORDS if x[0] not in ("ME10", "RD3a")]
            R.RECORDS[:] = [x[:5] + ([r for r in x[5] if r != "C162"],) if x[0] == "RD19b" else x for x in R.RECORDS]
            bad = D.place()[2]
            self.assertIn("B306 (part, measured) has no record and no pointer", bad)
            self.assertIn("A217 is judged but no record of it is marked judged", bad)
            self.assertIn("C162 (part, measured) has no record and no pointer", bad)     # "same: LT1 (RD19), without the one-point tolerance"
            R.RECORDS[:] = [x[:4] + ("zone:" if x[0] == "RD3a" else "judged in review",) + x[5:] for x in kept if x[0] in ("RD3a", "ME10")] + [
                x for x in kept if x[0] not in ("RD3a", "ME10")]
            bad = D.place()[2]
            self.assertIn("RD3a's enforcement 'zone:' is not one the board takes", bad)
            self.assertIn("ME10's enforcement 'judged in review' is not one the board takes", bad)
            self.assertIn("A217 is judged but no record of it is marked judged", bad)
        finally:
            R.RECORDS[:] = kept


    def test_a_same_row_points_only_when_its_page_is_shown_to_hold_all_of_it(self):
        """Review round 3 (f-wks3): no row falls to its page unread."""
        kept = R.HELD[:], R.RECORDS[:]
        try:
            R.HELD.remove("A214")
            self.assertIn("A214 (same, measured) has no record and no pointer, and its page is not shown to hold all of it (HELD)", D.place()[2])
            R.HELD.append("B306")
            self.assertTrue(any(b.startswith("B306 is held, but the sort found its page same for the interior column") for b in D.place()[2]))
            R.HELD[:] = kept[0] + ["C163"]
            self.assertTrue(any(b.startswith("C163 is held and also placed: record RD20a") for b in D.place()[2]))
        finally:
            R.HELD[:], R.RECORDS[:] = kept
        rows, where, _bad = D.place()
        self.assertEqual(where["B306"], ["record ME10"])                             # the four kinds' bands, not the Culverts' one
        me10 = next(t for c, _s, t, *_ in R.RECORDS if c == "ME10")
        for band in ("14-21", "10-15", "30-45", "12-17"): self.assertIn(band, me10)
        for r, row in rows.items():
            if any(w.startswith("pointer: ") for w in where[r]) and r not in {x for _t, rs in R.POINTERS for x in rs}:
                self.assertIn(r, R.HELD)

    def test_a_row_its_page_holds_only_in_part_goes_where_every_part_is_held(self):
        """Review round 4 (f-wks3): rows read again against their pages; the parts no page states are records."""
        rows, where, _bad = D.place()
        self.assertEqual(len(R.HELD), 88)
        for r in ("C504", "C186", "A11", "C16", "B382", "A3", "C28", "C229"): self.assertNotIn(r, R.HELD)
        self.assertEqual(where["A11"], ["record RG2e"]); self.assertEqual(where["C186"], ["record RG5l"])
        c504 = " ".join(where["C504"])
        for page in ("06-quality-settings.md", "08-lights.md", "filed: rendering_differences.md 4-D22"): self.assertIn(page, c504)
        rg1a = next(t for c, _s, t, *_ in R.RECORDS if c == "RG1a")
        self.assertNotIn("doesn't draw", rg1a)                                      # ours draws it now (4-D10)

    def test_a_same_row_that_names_what_its_page_lacks_holds_only_part(self):
        for game in ("same: Docs/ArtStandards.md LT7 (without the three floors)", "same: LT9 (check not written there)",
                     "same: DEC D-737 (2.51 m); not in AS §3", "same: 07-area-settings.md; ArtStandards silent",
                     "same: 01-frame.md retires URP SSR (but rendering-ledger R-567 keeps it)"):
            self.assertEqual(D.state(game), "part", game)
        self.assertEqual(D.state("same: Docs/ArtStandards.md LT6 (no rim or fill)"), "same")


class TheTaskIsFinishedOnlyWhenTheSkillAndTheGameAreChanged(unittest.TestCase):
    """Review round 4 (f-7a6k): drafting and placing is not t-b3t7's "Done when"; --finished holds it open until the skill
    cites every record and the game's main carries the lighting page."""

    def game(self, page: str | None) -> str:
        d = tempfile.mkdtemp(prefix="game-"); self.addCleanup(lambda: subprocess.run(["rm", "-rf", d]))
        git = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)
        git("init", "-q"); git("config", "user.email", "t@t"); git("config", "user.name", "t")
        if page is not None:
            os.makedirs(os.path.join(d, "Docs", "Rules"))
            with open(os.path.join(d, D.PAGE), "w", encoding="utf-8") as f: f.write(page)
            git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "main"); git("update-ref", "refs/remotes/origin/main", "HEAD")
        return d

    def skill(self, text: str) -> str:
        d = tempfile.mkdtemp(prefix="skill-"); self.addCleanup(lambda: subprocess.run(["rm", "-rf", d]))
        with open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8") as f: f.write(text)
        return d

    def test_it_is_not_finished_until_both_hold_and_is_once_they_do(self):
        """Minor point f-zccn: the unfinished case reads a fixed skill, never the checked-in one, which changes as the
        skill comes to cite the records."""
        part = self.skill("(%s) and %sb, not a citation" % (R.RECORDS[0][0], R.RECORDS[1][0]))
        left = D.finished(skill=part, game=self.game(None))
        self.assertEqual(len(left), 2)
        self.assertTrue(left[0].startswith("the skill cites 1 of %d records by code" % len(R.RECORDS)), left[0])
        self.assertIn("has no Docs/Rules/lighting.md", left[1])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(D.main(["--finished", "--skill", part, "--game", self.game(None)]), 1)
        self.assertIn("not finished: the skill cites 1 of", out.getvalue()); self.assertNotIn("ok:", out.getvalue())
        skill = self.skill(" ".join("(%s)" % c for c, *_ in R.RECORDS))
        page = "".join("**%s.** %s\n" % (c, t) for c, _s, t, *_ in R.RECORDS)
        self.assertEqual(D.finished(skill=skill, game=self.game(page)), [])
        short = D.finished(skill=skill, game=self.game(page.replace("**ME10.**", "**ME10**")))
        self.assertEqual(short, ["the game's Docs/Rules/lighting.md lacks 1 of %d records, the first: ME10" % len(R.RECORDS)])


class TheImport(StoreCase):
    def setUp(self):
        super().setUp()
        before = dict(os.environ)
        def restore(): os.environ.clear(); os.environ.update(before)
        self.addCleanup(restore)
        os.environ.update(BOARD_HOST=self.store.host, BOARD_PORT=str(self.store.port), BOARD_DB=self.store.database)
        self.task = tasks.new(self.store, "Lighting's game rules become rule records", "From the sort.", "lighting")
        self.calls = []

    def run_board(self, args):
        """One board command, in this process against the throwaway store: (exit status, what it printed)."""
        self.calls.append(args[1:3])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out): code = cli.main(args[1:])
        return code, out.getvalue()

    def test_the_records_and_proposals_go_in_read_back_and_make_the_lighting_page(self):
        said = []
        done = D.apply(self.task, run=self.run_board, say=said.append)
        self.assertEqual(done, {"record added": len(R.RECORDS), "proposal made": len(R.PROPOSALS)})
        lit = rules.in_force(self.store, area="lighting")
        self.assertEqual(sorted(r["code"] for r in lit), sorted(c for c, *_ in R.RECORDS))
        self.assertEqual(len(rules.proposals(self.store, [self.task])), len(R.PROPOSALS))
        page = export.pages(self.store)["Docs/Rules/lighting.md"]
        for code, section, text, _w, e, _r in R.RECORDS:
            at = page.index("**%s.** %s" % (code, text))
            self.assertGreater(at, page.index("## " + section))
            how = page[at:].split("Enforced by: ", 1)[1].split("\n", 1)[0]
            self.assertEqual(how == "judged in review.", e == R.J, code)
        self.assertEqual(page.count("Enforced by: judged in review."), sum(1 for x in R.RECORDS if x[4] == R.J))
        landed = export.pages(self.store, extra=[self.task])                        # what the batch writes once the task lands
        for area, text, _w, _r in R.PROPOSALS: self.assertIn(text, landed["Docs/Rules/%s.md" % area])
        self.calls.clear()
        self.assertEqual(D.apply(self.task, run=self.run_board, say=said.append),
                         {"record kept": len(R.RECORDS), "proposal kept": len(R.PROPOSALS)})
        self.assertEqual([c[0] for c in self.calls], ["show"] + ["rules"] * 4)      # a second run writes nothing

    def test_it_refuses_without_a_task_and_stops_at_a_failed_command(self):
        os.environ.pop("BOARD_TASK", None)
        with self.assertRaises(D.Failed) as e: D.apply(None, run=self.run_board)
        self.assertIn("--from", str(e.exception)); self.assertEqual(self.calls, [])
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=lambda args: (1, "refused: no store"))
        self.assertIn("exit 1", str(e.exception))
        adds = []
        def fails_on_the_third_add(args):
            if args[1:3] == ["rule", "add"]:
                adds.append(args)
                if len(adds) == 3: return 1, "refused: something"
            return self.run_board(args)
        with self.assertRaises(D.Failed): D.apply(self.task, run=fails_on_the_third_add)
        self.assertEqual(len(rules.in_force(self.store, area="lighting")), 2)
        quiet = lambda args: (0, "") if args[1:3] == ["rule", "add"] else self.run_board(args)   # says ok, writes nothing
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=quiet)
        self.assertIn("don't read back as written", str(e.exception))
        with contextlib.redirect_stdout(io.StringIO()) as out: self.assertEqual(D.main(["--apply"]), 1)   # no task: nothing written
        self.assertIn("--from", out.getvalue())
        self.assertEqual(len(rules.in_force(self.store, area="lighting")), 2)

    def test_a_closed_or_unknown_task_writes_nothing(self):
        """Review round 3 (f-v5qa): the task is resolved and shown open before the first write."""
        closed = tasks.new(self.store, "Closed", "Done already.", "lighting"); tasks.done(self.store, closed, "Done.")
        for task in (closed, "t-nope", "rpg-nope"):
            self.calls.clear()
            with self.assertRaises(D.Failed): D.apply(task, run=self.run_board)
            self.assertEqual([c for c in self.calls if c[0] == "rule"], [], task)
            with contextlib.redirect_stdout(io.StringIO()) as out: self.assertEqual(D.main(["--apply", "--from", task], run=self.run_board), 1)
            self.assertNotIn("ok:", out.getvalue())
        self.assertEqual(rules.in_force(self.store, area="lighting"), []); self.assertEqual(rules.proposals(self.store), [])

    def test_an_old_id_gives_the_proposals_to_the_task_it_became(self):
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET source = 'rpg-l1t' WHERE id = %s", (self.task,))
        D.apply("rpg-l1t", run=self.run_board, say=lambda _: None)
        self.assertEqual(len(rules.proposals(self.store, [self.task])), len(R.PROPOSALS))
        self.assertEqual(D.apply("rpg-l1t", run=self.run_board, say=lambda _: None),
                         {"record kept": len(R.RECORDS), "proposal kept": len(R.PROPOSALS)})

    def test_a_refused_proposal_leaves_no_record_in_force(self):
        refuse = lambda args: (1, "refused: no") if args[1:3] == ["rule", "propose"] else self.run_board(args)
        with self.assertRaises(D.Failed): D.apply(self.task, run=refuse)
        self.assertEqual(rules.in_force(self.store, area="lighting"), [])

    def test_the_proposals_belong_to_the_task_board_rule_propose_gives_them(self):
        other = tasks.new(self.store, "Another task", "Elsewhere.", "lighting")
        os.environ.update(BOARD_RUN="a-session", BOARD_TASK=other)                  # inside other's session
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=self.run_board)
        self.assertIn("this session works %s" % other, str(e.exception)); self.assertEqual(self.calls, [])
        self.assertEqual(D.owner(None), other); self.assertEqual(D.owner(other), other)
        os.environ.pop("BOARD_RUN")                                                 # outside a session --from wins, as for the board
        self.assertEqual(D.owner(self.task), self.task)
        D.apply(self.task, run=self.run_board, say=lambda _: None)
        self.assertEqual(len(rules.proposals(self.store, [self.task])), len(R.PROPOSALS))
        self.assertEqual(rules.proposals(self.store, [other]), [])

    def test_a_failed_or_partial_import_writes_nothing_and_never_says_ok(self):
        path = os.path.join(FOLDER, "disposition.md")
        with open(path, encoding="utf-8") as f: before = f.read()
        quiet = lambda args: (0, "") if args[1:3] == ["rule", "add"] else self.run_board(args)
        for run in (lambda args: (1, "refused: no store"), quiet):
            with contextlib.redirect_stdout(io.StringIO()) as out: self.assertEqual(D.main(["--apply", "--from", self.task], run=run), 1)
            self.assertIn("failed:", out.getvalue()); self.assertNotIn("ok:", out.getvalue())
        with open(path, encoding="utf-8") as f: self.assertEqual(f.read(), before)
        with contextlib.redirect_stdout(io.StringIO()) as out: self.assertEqual(D.main(["--apply", "--from"]), 1)
        self.assertIn("--from needs a task", out.getvalue())
