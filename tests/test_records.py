"""Decisions, rules, settings and import. Spec: docs/reference/specs/store.md, sections 7 and 8."""
import json, os, tempfile

from board import importer, records, tasks
from board.store import Refused
from tests.support import StoreCase


class Records(StoreCase):
    def test_a_rule_names_its_decision(self):
        """spec: store 7.1"""
        with self.assertRaises(Refused) as r: records.add_rule(self.store, "Copy PoE2 first.", "d-9")
        self.assertIn("names the decision", str(r.exception))
        d = records.decide(self.store, "Copy first", "We copy PoE2 and tune later.", reason="It is the benchmark.")
        rule = records.add_rule(self.store, "Copy PoE2's numbers before tuning.", d)
        qa = records.add_rule(self.store, "Cite the client build.", d, "qa")
        self.assertEqual([r["id"] for r in records.rules_in_force(self.store, "game-design")], [rule])
        self.assertEqual(sorted(r["id"] for r in records.rules_in_force(self.store, "qa")), sorted([rule, qa]))
        with self.assertRaises(Refused): records.add_rule(self.store, "Text.", d, "wizard")

    def test_decisions_are_numbered_in_order(self):
        """spec: store 7.2"""
        a = records.decide(self.store, "One", "First words.")
        b = records.decide(self.store, "Two", "Second words.", on="2026-12-01")
        self.assertEqual((a, b), ("d-1", "d-2"))
        with self.assertRaises(Refused): records.decide(self.store, "Three", " ")
        with self.assertRaises(Refused): records.decide(self.store, "Three", "Words.", on="7 Dec")

    def test_a_setting_takes_only_what_it_allows(self):
        """spec: store 7.3"""
        self.assertEqual(records.setting(self.store, "seats"), "3")
        records.set_setting(self.store, "seats", "1")
        self.assertEqual(records.setting(self.store, "seats"), "1")
        for name, value in (("seats", "0"), ("seats", "many"), ("reviewer", "gemini"), ("colour", "blue")):
            with self.assertRaises(Refused): records.set_setting(self.store, name, value)
        ev = self.store.one("SELECT details FROM events WHERE kind = 'setting.set'")
        self.assertEqual(json.loads(ev["details"]), {"name": "seats", "value": "1", "was": "3"})

    def test_a_retired_rule_is_out_of_force(self):
        """spec: store 7.4"""
        d = records.decide(self.store, "One", "Words.")
        rule = records.add_rule(self.store, "A rule.", d)
        records.retire_rule(self.store, rule)
        self.assertEqual(records.rules_in_force(self.store), [])
        with self.assertRaises(Refused): records.retire_rule(self.store, rule)


class Import(StoreCase):
    def file(self, **over):
        task = lambda key, **kw: dict(dict(key=key, sources=[key], parent=None, origin="root", title="Task " + key, owner="qa",
                                           status="open", body="Body.", outcome=None, priority_line=None, waits=[], created="2026-11-22"), **kw)
        data = {"page": {"title": "PoE2 intakes", "source": "ar-root", "description": "George's words.", "decision": "The plan is in force."},
                "tasks": [task("ar-b", parent="ar-a", origin="split", status="open", flag="old wording", needs=["unity"], waits=["new-x"]),
                          task("ar-a", status="closed", outcome="Stage A done.", priority_line=2, sources=["ar-a", "rpg-1"]),
                          task("new-x", owner="producer")]}
        data.update(over)
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False); json.dump(data, f); f.close()
        self.addCleanup(os.unlink, f.name)
        return f.name

    def test_an_import_is_one_change_and_keeps_where_tasks_came_from(self):
        """spec: store 8.1"""
        r = importer.load(self.store, self.file())
        a, b = tasks.get(self.store, r["ids"]["ar-a"]), tasks.get(self.store, r["ids"]["ar-b"])
        self.assertEqual((a["status"], a["outcome"], a["source"], a["priority"]), ("closed", "Stage A done.", "ar-a, rpg-1", 2))
        self.assertEqual((b["parent_id"], b["origin"], b["flag"], b["needs_editor"]), (a["id"], "split", "old wording", 1))
        board = tasks.Board(self.store)
        self.assertEqual(board.not_ready(b["id"]), ["it is flagged: old wording", "it waits on " + r["ids"]["new-x"]])
        self.assertEqual(self.store.one("SELECT COUNT(*) AS n FROM events WHERE kind = 'import'")["n"], 1)
        self.assertEqual(self.store.one("SELECT title, reason FROM decisions")["reason"], "The plan is in force.")
        self.assertEqual(tasks.get(self.store, "rpg-1")["id"], a["id"])               # an old id finds the task it became
        with self.assertRaises(Refused): tasks.get(self.store, "rpg-")
        with self.assertRaises(Refused) as again: importer.load(self.store, self.file())
        self.assertIn("already imported", str(again.exception))

    def test_an_import_with_an_unknown_owner_writes_nothing(self):
        """spec: store 8.2"""
        bad = self.file(tasks=[dict(key="ar-a", sources=["ar-a"], parent=None, origin="root", title="T", owner="wizard", status="open", waits=[])])
        with self.assertRaises(Refused): importer.load(self.store, bad)
        self.assertEqual(self.store.all("SELECT id FROM pages"), [])
