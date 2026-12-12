"""The store's own rules: what the database refuses, whoever asks. Spec: docs/reference/specs/store.md."""
import unittest

import pymysql

from board.store import Refused
from tests.support import StoreCase


class Schema(StoreCase):
    def page(self, cur):
        cur.execute("INSERT INTO pages (id, title, created_at) VALUES ('p-test', 'A page', NOW())")

    def task(self, cur, **over):
        row = dict(id="t-aaaa", parent_id=None, origin="root", page_id="p-test", title="A task", body="", owner="qa",
                   created_by="george")
        row.update(over)
        cols = ", ".join(row)
        cur.execute("INSERT INTO tasks (%s, created_at) VALUES (%s, NOW())" % (cols, ", ".join(["%s"] * len(row))), list(row.values()))

    def refused(self, **over):
        with self.assertRaises(Refused):
            with self.store.change("test") as (cur, _):
                self.page(cur); self.task(cur, **over)

    def test_a_change_is_logged_and_committed(self):
        """spec: store 1.2"""
        with self.store.change("test", "t-aaaa", note="hello") as (cur, _):
            self.page(cur); self.task(cur)
        ev = self.store.one("SELECT actor, kind, task_id FROM events")
        self.assertEqual((ev["actor"], ev["kind"], ev["task_id"]), ("george", "test", "t-aaaa"))
        log = self.store.one("SELECT message, committer FROM dolt_log ORDER BY date DESC LIMIT 1")
        self.assertEqual(log["message"], "test t-aaaa")

    def test_a_refused_change_writes_nothing(self):
        """spec: store 1.3"""
        self.refused(status="closed")
        self.assertEqual(self.store.all("SELECT id FROM pages"), [])
        self.assertEqual(self.store.all("SELECT id FROM events"), [])

    def test_closed_needs_an_outcome(self):
        """spec: store 2.1"""
        self.refused(status="closed"); self.refused(status="closed", outcome="  ")

    def test_a_task_needs_an_owner_and_a_title(self):
        """spec: store 2.2"""
        self.refused(owner=" "); self.refused(title="")

    def test_a_root_has_a_page_and_no_parent(self):
        """spec: store 2.3"""
        self.refused(page_id=None); self.refused(origin="found")

    def test_a_split_says_why_and_what_was_checked(self):
        """spec: store 2.4"""
        with self.store.change("test") as (cur, _):
            self.page(cur); self.task(cur)
        for missing in ("split_why", "split_checked"):
            row = dict(split_why="too big", split_checked="nothing else filed")
            row[missing] = None
            with self.assertRaises(Refused):
                with self.store.change("test") as (cur, _):
                    self.task(cur, id="t-bbbb", parent_id="t-aaaa", origin="split", page_id=None, **row)

    def test_only_the_known_values(self):
        """spec: store 2.5"""
        self.refused(status="pushing"); self.refused(origin="stage"); self.refused(priority=7); self.refused(orders="on")

    def test_an_answered_question_has_its_answer(self):
        """spec: store 2.6"""
        with self.store.change("test") as (cur, _):
            self.page(cur); self.task(cur)
        with self.assertRaises(Refused):
            with self.store.change("test") as (cur, _):
                cur.execute("INSERT INTO questions (id, task_id, title, body, state, asked_by, asked_at) "
                            "VALUES ('q-aaaa', 't-aaaa', 'Which?', 'body', 'answered', 'george', NOW())")


class Roster(unittest.TestCase):
    def test_the_roster_is_sound(self):
        """spec: store 3.1"""
        from board import roster
        roles = roster.load()
        self.assertEqual(roster.problems(roles), [])
        self.assertEqual((roster.runs_as("vfx", roles), roster.runs_as("qa", roles), roster.runs_as("lighting", roles), roster.runs_as("audio", roles)),
                         ("engineering", "qa", "lighting", None))
        mat = roles["material-art"]
        self.assertEqual((mat["status"], mat["skills"], mat["rules"], roster.runs_as("material-art", roles)), ("built", ["skills/material-art/SKILL.md"], ["materials"], "material-art"))
        self.assertEqual(roster.problems({"x": {"status": "built", "identity": "A role."}}),
                         ["x: a built role names its skill files, or none (skills = []) until its skill is written"])
        self.assertEqual(roster.problems({"x": {"status": "built", "identity": "A role.", "skills": ""}}),
                         ["x: a built role names its skill files, or none (skills = []) until its skill is written"])


class Kinds(StoreCase):
    def test_the_store_holds_the_twelve_kinds_and_no_other(self):
        tables = sorted(list(r.values())[0] for r in self.store.all("SHOW TABLES"))
        self.assertEqual(tables, ["balance_entries", "decisions", "events", "findings", "ledger_entries", "pages", "questions", "rules", "runs", "settings", "tasks", "waits"])
