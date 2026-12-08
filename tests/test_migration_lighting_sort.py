"""The lighting sort's migration (migration/lighting-sort/, task t-b3t7): its reconciliation against the sort, and its
import into a throwaway board, read back and exported as the game's rules pages. It touches no real board."""
import contextlib, importlib.util, io, os, sys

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
            bad = D.place()[2]
            self.assertIn("B306 (part, measured) has no record and no pointer", bad)
            self.assertIn("A217 is judged but no record of it is marked judged", bad)
        finally:
            R.RECORDS[:] = kept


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
        self.assertEqual([c[0] for c in self.calls], ["rules"] * 4)                 # a second run writes nothing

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
