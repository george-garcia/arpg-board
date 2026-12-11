"""The old studio's decisions, D-001 to D-899, imported into the board's decision records (migration/old-decisions)."""
import contextlib, importlib.util, io, os

from board import cli, records
from board.store import Refused
from tests.support import RunnerCase

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("import_decisions", os.path.join(ROOT, "migration", "old-decisions", "import_decisions.py"))
imp = importlib.util.module_from_spec(spec); spec.loader.exec_module(imp)


class OldDecisions(RunnerCase):                   # RunnerCase points the board command at this test's own store
    def test_every_row_of_the_log_is_read_whole(self):
        rows = imp.rows()
        self.assertEqual((len(rows), rows[0]["id"], rows[-1]["id"]), (899, "D-001", "D-899"))
        self.assertEqual(len({r["id"] for r in rows}), 899)
        by = {r["id"]: r for r in rows}
        self.assertIn("Map side resumes", by["D-240"]["words"])                  # its words hold a '|', which it keeps
        self.assertTrue(by["D-240"]["supersedes"].startswith("D-152"))
        self.assertIsNone(by["D-311"]["supersedes"])                              # a row with no Supersedes cell
        self.assertTrue(all(len(imp.title_of(r["words"])) <= imp.TITLE_ROOM for r in rows))

    def test_the_import_keeps_each_number_says_where_it_came_from_and_writes_once(self):
        recs = [imp.record(r) for r in imp.rows()]
        self.assertEqual(imp.apply(self.store, recs), 899)
        d1 = self.store.one("SELECT * FROM decisions WHERE id = 'D-001'")
        self.assertEqual(str(d1["decided_on"]), "2026-10-01")
        self.assertIn("dates it to 2026-10 only", d1["reason"])
        self.assertIn("the old studio's decisions log", d1["source"])
        with self.assertRaises(Refused): imp.apply(self.store, recs[:3])           # never twice
        self.assertEqual(records.decide(self.store, "Next", "Words."), "d-900")     # the board's own go on after them
        out = io.StringIO()
        with contextlib.redirect_stdout(out): code = cli.main(["show", "D-240"])
        self.assertEqual(code, 0); self.assertIn("D-240", out.getvalue())
