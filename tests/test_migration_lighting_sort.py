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


def game_with(case: unittest.TestCase, page: str | None) -> str:
    """A throwaway game repo whose origin/main carries this lighting page, or none."""
    d = tempfile.mkdtemp(prefix="game-"); case.addCleanup(lambda: subprocess.run(["rm", "-rf", d]))
    git = lambda *a: subprocess.run(["git", "-C", d, *a], check=True, capture_output=True)
    git("init", "-q"); git("config", "user.email", "t@t"); git("config", "user.name", "t")
    if page is not None:
        os.makedirs(os.path.join(d, "Docs", "Rules"))
        with open(os.path.join(d, D.PAGE), "w", encoding="utf-8") as f: f.write(page)
        git("add", "-A")
    git("commit", "-q", "--allow-empty", "-m", "main"); git("update-ref", "refs/remotes/origin/main", "HEAD")
    return d


def skill_with(case: unittest.TestCase, files: dict[str, str]) -> str:
    d = tempfile.mkdtemp(prefix="skill-"); case.addCleanup(lambda: subprocess.run(["rm", "-rf", d]))
    for name, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, name)), exist_ok=True)
        with open(os.path.join(d, name), "w", encoding="utf-8") as f: f.write(text)
    return d


def cited_where_their_rows_were() -> dict[str, str]:
    """A skill whose every record is cited, in a sentence of its prose, in the file its first row came from."""
    rows = D.rule_rows(); files: dict[str, str] = {}
    for code, *_x, rs in R.RECORDS:
        part = rows[rs[0]]["part"]
        files[part] = files.get(part, "") + "Light the floor of this space as `Docs/Rules/lighting.md` %s holds, then check it.\n\n" % code
    return files


def the_skill() -> dict[str, str]:
    """The skill's files as they are today, by their path in it."""
    out = {}
    for d, _dirs, names in os.walk(D.SKILL):
        for f in names:
            with open(os.path.join(d, f), encoding="utf-8") as fh: out[os.path.relpath(os.path.join(d, f), D.SKILL)] = fh.read()
    return out


def exported(records=None) -> str:
    """The lighting page the board's export writes from these records (records.py's when not given)."""
    rs = []
    for i, (code, section, text, why, e, _r) in enumerate(records or R.RECORDS):
        kind, _, name = (e or "").partition(":")
        rs.append(dict(id="r-%d" % i, area=R.L, code=code, section=section, text=text, why=why, decision_id=None,
                       enforced_kind=kind or None, enforced_name=name or None))
    rs.sort(key=lambda r: (r["section"] or "", r["code"]))
    return export.page(R.L, rs)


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
        self.assertFalse(hasattr(R, "HELD") or hasattr(R, "POINTERS"))
        for r in rows: self.assertTrue(where[r], r)
        self.assertEqual({w.split(" ")[0] for r in rows for w in where[r]}, {"record", "proposal"})

    def test_a_dropped_row_fails_and_a_page_that_says_it_is_no_place(self):
        """George, 9 Dec 2026: all rules live in one place, so a row a game page already says, all of it, is still a record."""
        real = D.cells
        try:
            D.cells = lambda line: [c.strip() for c in line.strip().strip("|").split("|")]   # the parser before review round 1
            self.assertIn("the sort has 493 rule rows; 492 were parsed", D.place()[2])
        finally:
            D.cells = real
        kept = R.RECORDS[:]
        try:
            R.RECORDS[:] = [x for x in R.RECORDS if x[0] not in ("ME8", "RD3a", "LT3a")]
            R.RECORDS[:] = [x[:5] + ([r for r in x[5] if r != "C162"],) if x[0] == "RD19b" else x for x in R.RECORDS]
            bad = D.place()[2]
            self.assertIn("B306 (part, measured) is in no record and no proposal", bad)
            self.assertIn("A217 is judged but no record of it is marked judged", bad)       # its proposal is no record
            self.assertIn("C162 (part, measured) is in no record and no proposal", bad)
            self.assertIn("A214 (same, measured) is in no record and no proposal", bad)   # LT3 on ArtStandards says all of it
            R.RECORDS[:] = [x[:4] + ("zone:" if x[0] == "RD3a" else "judged in review",) + x[5:] for x in kept if x[0] in ("RD3a", "ME8")] + [
                x for x in kept if x[0] not in ("RD3a", "ME8")]
            bad = D.place()[2]
            self.assertIn("RD3a's enforcement 'zone:' is not one the board takes", bad)
            self.assertIn("ME8's enforcement 'judged in review' is not one the board takes", bad)
            self.assertIn("A217 is judged but no record of it is marked judged", bad)
            R.RECORDS[:] = [x[:4] + (None,) + x[5:] if x[0] == "LT3a" else x for x in kept]
            self.assertIn("A214 is measured but no record of it names a zone check", D.place()[2])
        finally:
            R.RECORDS[:] = kept
        kept = set(R.GEORGE)
        try:
            R.GEORGE.add("XX9")
            self.assertIn("XX9 is listed as George's words but is no record", D.place()[2])
        finally:
            R.GEORGE.clear(); R.GEORGE.update(kept)

    def test_a_record_names_the_file_that_holds_a_number_instead_of_copying_it(self):
        """The game's Docs/Prose.md 2.2: a number stays in its data file. The bands are one record naming the zone's
        bands.json, and the thresholds bands.json holds are named by their keys."""
        rows, where, _bad = D.place()
        self.assertEqual(where["B306"], ["record ME8"])
        text = {c: t for c, _s, t, *_ in R.RECORDS}
        for band in ("14-21", "3.5-6", "8-18", "0.4-1.1"): self.assertNotIn(band, text["ME8"])
        self.assertIn("bands.json", text["ME8"])
        self.assertIn("`player_stands_off_min`", text["RD11b"]); self.assertNotIn("20 points", text["RD11b"])
        self.assertIn("validation/torch_ratio.md", text["LT18c"]); self.assertNotIn("2.00", text["LT18c"])
        self.assertIn("LightGatherRule.cs", text["LB1b"]); self.assertNotIn("256", text["LB1b"])
        for code in ("ME9", "ME10", "ME16", "ME2", "ME4"): self.assertNotIn(code, text)

    def test_each_record_keeps_what_its_rows_require_and_names_the_constant_it_needs(self):
        """Review round 1 of t-4nu5: C404's tracing and image-model bans (f-7kzg), A86's reach per kind (f-arkh), B407's
        bloom strength on both bundles and C477's bloom without a threshold (f-bfft), C202's Forward+ (f-nbbu) are each in
        the record that holds the row; the point-shadow profile row is named by its constant, never copied (f-hrj7)."""
        rows, where, _bad = D.place()
        rec = {c: (t, w) for c, _s, t, w, *_ in R.RECORDS}
        self.assertEqual(where["C404"], ["record LK11"])
        for word in ("cube maps", "grading lookups", "copied", "traced", "shipped", "image model"): self.assertIn(word, rec["LK11"][0])
        self.assertIn("Docs/Reference/PoE2Sources.md", rec["LK11"][1]); self.assertIn("copying rule", rec["LK11"][1])
        self.assertEqual(where["A86"], ["record LT18j"])
        self.assertIn("PoE2's lamp of the same kind", rec["LT18j"][0])
        for ref in ("Docs/ArtStandards.md LT18", "D-728"): self.assertIn(ref, rec["LT18j"][1])
        self.assertEqual(where["B407"], ["record GR7c"])
        self.assertIn("same on the Low and the Default bundle", rec["GR7c"][0]); self.assertIn("03-device-options-post.md", rec["GR7c"][0])
        self.assertIn("record GR7a", where["C477"]); self.assertIn("no threshold", rec["GR7a"][0])
        self.assertNotIn("cutoff or radius", rec["GR7a"][0]); self.assertIn("03-device-options-post.md", rec["GR7a"][1])
        self.assertEqual(where["C202"], ["record LK10"]); self.assertIn("Forward+", rec["LK10"][0])
        self.assertIn("01-frame.md", rec["LK10"][1])
        self.assertIn("PhotometricProfiles.ShadowFlagProfile", rec["RG7c"][0]); self.assertIn("RG7c's shadow flag", rec["RG14d"][0])
        for code in ("RG7c", "RG14d"): self.assertNotIn("42", rec[code][0])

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
        return game_with(self, page)

    def test_it_is_not_finished_until_both_hold_and_is_once_they_do(self):
        """Minor point f-zccn: the unfinished case reads a fixed skill, never the checked-in one, which changes as the
        skill comes to cite the records."""
        (one, *_x, rows), two = R.RECORDS[0], R.RECORDS[1][0]
        part = skill_with(self, {D.rule_rows()[rows[0]]["part"]:
                                 "Light the floor of this space as %s holds, then check it; %sb is not a citation.\n" % (one, two)})
        left = D.finished(skill=part, game=self.game(None))
        self.assertEqual(len(left), 2)
        self.assertTrue(left[0].startswith("the skill cites 1 of %d records by code in its prose" % len(R.RECORDS)), left[0])
        self.assertIn("has no Docs/Rules/lighting.md", left[1])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(D.main(["--finished", "--skill", part, "--game", self.game(None)]), 1)
        self.assertIn("not finished: the skill cites 1 of", out.getvalue()); self.assertNotIn("ok:", out.getvalue())
        skill = skill_with(self, cited_where_their_rows_were())
        page = exported()
        self.assertEqual(D.finished(skill=skill, game=self.game(page)), [])
        short = D.finished(skill=skill, game=self.game(page.replace("**ME8.**", "**ME8**")))
        self.assertEqual(short, ["the game's Docs/Rules/lighting.md lacks 1 of %d records, the first: ME8" % len(R.RECORDS)])

    def test_placeholder_rules_on_the_page_or_codes_heaped_on_the_skill_are_not_finished(self):
        """f-dj4r: every code appended to the unchanged skill, and a page holding every bold marker followed by placeholder
        text, returned success. The page is compared with the export of records.py, the skill's citations with where each
        record's rows were."""
        today = D.finished(skill=D.SKILL, game=self.game(exported()))
        heaped = the_skill(); heaped["SKILL.md"] += " ".join("(%s)" % c for c, *_ in R.RECORDS)
        self.assertEqual(D.finished(skill=skill_with(self, heaped), game=self.game(exported())), today)
        skill = skill_with(self, cited_where_their_rows_were())
        placeholder = "".join("**%s.** TODO\n\n" % c for c, *_ in R.RECORDS)
        left = D.finished(skill=skill, game=self.game(placeholder))
        self.assertEqual(len(left), 1)
        self.assertTrue(left[0].startswith("the game's Docs/Rules/lighting.md holds %d of %d records not as records.py writes them" % (len(R.RECORDS), len(R.RECORDS))), left[0])
        code, section, text, why, e, rows = next(x for x in R.RECORDS if x[4] and x[4].startswith("zone:"))
        changed = {
            "text": (code, section, text + " Mostly.", why, e, rows),
            "why": (code, section, text, why + " And more.", e, rows),
            "enforcement": (code, section, text, why, R.J, rows),
            "section": (code, R.MEASURE if section != R.MEASURE else R.LOOK, text, why, e, rows),
        }
        for what, record in changed.items():
            page = exported([record if x[0] == code else x for x in R.RECORDS])
            left = D.finished(skill=skill, game=self.game(page))
            self.assertEqual(len(left), 1, what); self.assertIn("holds 1 of %d records not as records.py writes them" % len(R.RECORDS), left[0])
            self.assertIn("the first, %s, " % code, left[0])
        twice = exported() + "\n" + exported([x for x in R.RECORDS if x[0] == code]).split("\n## ", 1)[1].split("\n", 1)[1]
        left = D.finished(skill=skill, game=self.game(twice))
        self.assertEqual(len(left), 1); self.assertIn("%s, is there 2 times" % code, left[0])


    def test_checklists_of_codes_in_the_files_the_rows_came_from_cite_nothing(self):
        """Review round 1 of t-8wgk (f-cucn): a checklist of bare codes appended to each source file, every skill
        statement left in place, was finished. A citation is a code in the skill's own prose."""
        rows = D.rule_rows(); page = self.game(exported()); today = D.finished(skill=D.SKILL, game=page)
        self.assertEqual(len(today), 1); self.assertIn("not yet: ", today[0])
        bare, headed, listed, table = the_skill(), the_skill(), the_skill(), the_skill()
        for code, *_x, rs in R.RECORDS:
            for part in {rows[r]["part"] for r in rs}:
                bare[part] += "\n(%s)\n" % code
                listed[part] += "\n- `Docs/Rules/lighting.md` %s\n" % code
                table[part] += "\n| %s | `Docs/Rules/lighting.md` |\n" % code
        for part in {rows[r]["part"] for *_x, rs in R.RECORDS for r in rs}:
            mine = sorted({c for c, *_x, rs in R.RECORDS if any(rows[r]["part"] == part for r in rs)})
            headed[part] += "\n\nNow records on `Docs/Rules/lighting.md`: %s.\n" % ", ".join(mine)
        for name, files in (("bare", bare), ("headed", headed), ("listed", listed), ("table", table)):
            self.assertEqual(D.finished(skill=skill_with(self, files), game=page), today, name)
        self.assertEqual(D.cited("Light the floor to its band, as `Docs/Rules/lighting.md` RD3a holds.\n- RD4a\n| RD4b | x |\n"), {"RD3a"})
        self.assertEqual(D.cited("## RD3a\n\nRD3b, RD4a and RD4b: the rules this file stated.\n"), set())


class TheImport(StoreCase):
    def setUp(self):
        super().setUp()
        before = dict(os.environ)
        def restore(): os.environ.clear(); os.environ.update(before)
        self.addCleanup(restore)
        os.environ.update(BOARD_HOST=self.store.host, BOARD_PORT=str(self.store.port), BOARD_DB=self.store.database)
        self.task = tasks.new(self.store, "Lighting's game rules become rule records", "From the sort.", "lighting")
        self.calls = []
        george = set(R.GEORGE)                  # none is George's today: six are taken as his, so both paths are run
        def unmark(): R.GEORGE.clear(); R.GEORGE.update(george)
        self.addCleanup(unmark)
        R.GEORGE.update(c for c, *_ in R.RECORDS[:6])
        self.added = [x for x in R.RECORDS if x[0] in R.GEORGE]
        self.NR, self.NP = len(self.added), len(R.RECORDS) - len(self.added) + len(R.PROPOSALS)

    def run_board(self, args):
        """One board command, in this process against the throwaway store: (exit status, what it printed)."""
        self.calls.append(args[1:3])
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out): code = cli.main(args[1:])
        return code, out.getvalue()

    def test_the_records_and_proposals_go_in_read_back_and_make_the_lighting_page(self):
        """A record in George's own words is added; every other is proposed in lighting with its code, section and
        enforcement, and all of them are on the lighting page once George accepts them."""
        said = []
        done = D.apply(self.task, run=self.run_board, say=said.append)
        self.assertEqual(done, {"record added": self.NR, "proposal made": self.NP})
        lit = rules.in_force(self.store, area="lighting")
        self.assertEqual(sorted(r["code"] for r in lit), sorted(R.GEORGE))
        mine = rules.proposals(self.store, [self.task])
        self.assertEqual(len(mine), self.NP)
        self.assertEqual(sorted(r["code"] for r in mine if r["area"] == R.L), sorted(c for c, *_ in R.RECORDS if c not in R.GEORGE))
        page = export.pages(self.store)["Docs/Rules/lighting.md"]
        for code, *_x in self.added: self.assertIn("**%s.** " % code, page)
        for code, *_x in R.RECORDS:
            if code not in R.GEORGE: self.assertNotIn("**%s.** " % code, page)      # proposed: not in force before George accepts it
        unread = export.pages(self.store, extra=[self.task])                        # a proposal George has not accepted is on no page
        for code, *_x in R.RECORDS:
            if code not in R.GEORGE: self.assertNotIn("**%s.** " % code, unread["Docs/Rules/lighting.md"])
        for area, text, _w, _r in R.PROPOSALS: self.assertNotIn(text, unread.get("Docs/Rules/%s.md" % area, ""))
        self.calls.clear()
        self.assertEqual(D.apply(self.task, run=self.run_board, say=said.append),
                         {"record kept": self.NR, "proposal kept": self.NP})
        self.assertEqual([c for c in self.calls if c[0] != "show" and c != ["rule", "show"]], [["rules", "--area"], ["rules", "--proposed"]] * 2)
        self.assertEqual(self.calls.count(["rule", "show"]), 2 * (self.NR + self.NP))   # a second run writes nothing
        rules.accept(self.store, task_id=self.task)
        landed = export.pages(self.store, extra=[self.task])                        # what the batch writes once he has accepted them
        page = landed["Docs/Rules/lighting.md"]
        for code, section, text, _w, e, _r in R.RECORDS:
            at = page.index("**%s.** %s" % (code, text))
            self.assertGreater(at, page.index("## " + section))
            how = page[at:].split("Enforced by: ", 1)[1].split("\n", 1)[0]
            self.assertEqual(how == "judged in review.", e == R.J, code)
        self.assertEqual(page.count("Enforced by: judged in review."), sum(1 for x in R.RECORDS if x[4] == R.J))
        for area, text, _w, _r in R.PROPOSALS: self.assertIn(text, landed["Docs/Rules/%s.md" % area])
        game = game_with(self, page)                                                # the page passes --finished's comparison
        self.assertEqual(D.finished(skill=skill_with(self, cited_where_their_rows_were()), game=game), [])

    def test_a_retry_checks_the_stored_evidence_and_section_not_only_the_line(self):
        """f-9xfe, f-kr7j, f-dsyw: the line board rules shows leaves out the why and the section, so an entry whose line
        matches but whose why or section is stale was kept and reported read back. A stale record is added again; a stale
        proposal refuses the import before it writes."""
        D.apply(self.task, run=self.run_board, say=lambda _: None)
        why_of, section_of = self.added[0][0], self.added[1][0]
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE rules SET why = 'stale evidence' WHERE code = %s AND status = 'in force'", (why_of,))
            cur.execute("UPDATE rules SET section = %s WHERE code = %s AND status = 'in force'", (R.GRADE, section_of))
        stale = {c: rules.get(self.store, c)["id"] for c in (why_of, section_of)}
        self.assertEqual(D.apply(self.task, run=self.run_board, say=lambda _: None),
                         {"record kept": self.NR - 2, "record replaced": 2, "proposal kept": self.NP})
        for code, rid in stale.items():
            self.assertEqual(rules.get(self.store, rid)["status"], "retired")
            now = rules.get(self.store, code); x = next(x for x in R.RECORDS if x[0] == code)
            self.assertEqual((now["section"], now["why"]), (x[1], x[3].strip()))
        self.assertEqual(len(rules.in_force(self.store, area=R.L)), self.NR)
        prop = rules.proposals(self.store, [self.task])[0]
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE rules SET why = 'stale evidence' WHERE id = %s", (prop["id"],))
        self.calls.clear()
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=self.run_board)
        self.assertIn("1 proposals already made differ", str(e.exception)); self.assertIn(prop["id"] + " (why)", str(e.exception))
        self.assertEqual([c for c in self.calls if c[:2] in (["rule", "add"], ["rule", "propose"])], [])
        self.assertEqual(len(rules.proposals(self.store, [self.task])), self.NP)

    def test_a_retry_after_a_wording_change_leaves_one_version_under_each_code(self):
        """Review round 1 of t-4nu5 (f-sdrc): with LK1's text revised, a second apply made a second proposal under LK1 beside
        the first and read both back. A coded rule is matched by its area and code: a reworded proposal, or two under one
        code, refuses before any write; a reworded record is added again, retiring the old one under its code."""
        R.GEORGE.discard("LK1")
        nr, np = len(R.GEORGE & {c for c, *_ in R.RECORDS}), len(R.RECORDS) - len(R.GEORGE & {c for c, *_ in R.RECORDS}) + len(R.PROPOSALS)
        self.assertEqual(D.apply(self.task, run=self.run_board, say=lambda _: None), {"record added": nr, "proposal made": np})
        kept = R.RECORDS[:]; self.addCleanup(lambda: R.RECORDS.__setitem__(slice(None), kept))
        first = next(r for r in rules.proposals(self.store, [self.task]) if r["code"] == "LK1")
        R.RECORDS[:] = [x[:2] + (x[2] + " Revised.",) + x[3:] if x[0] == "LK1" else x for x in kept]
        self.calls.clear()
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=self.run_board)
        self.assertIn("proposal %s (label)" % first["id"], str(e.exception))
        self.assertEqual([c for c in self.calls if c[:2] in (["rule", "add"], ["rule", "propose"])], [])
        self.assertEqual([r["id"] for r in rules.proposals(self.store, [self.task]) if r["code"] == "LK1"], [first["id"]])
        R.RECORDS[:] = kept
        code, section, text, why, e_, _r = next(x for x in kept if x[0] == "LK1")
        twin = rules.propose(self.store, self.task, text, R.L, why=why, code=code, section=section, enforced=e_)
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=self.run_board)
        self.assertIn("proposals %s, %s are one twice" % (first["id"], twin), str(e.exception))
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE rules SET status = 'dropped', retired_at = NOW() WHERE id = %s", (twin,))
        added = next(c for c, *_ in kept if c in R.GEORGE); old = rules.get(self.store, added)["id"]
        R.RECORDS[:] = [x[:2] + (x[2] + " Revised.",) + x[3:] if x[0] == added else x for x in kept]
        self.assertEqual(D.apply(self.task, run=self.run_board, say=lambda _: None),
                         {"record kept": nr - 1, "record replaced": 1, "proposal kept": np})
        self.assertEqual(rules.get(self.store, old)["status"], "retired")
        self.assertEqual([r["text"] for r in rules.in_force(self.store, area=R.L) if r["code"] == added],
                         [next(x[2] for x in R.RECORDS if x[0] == added)])

    def test_a_matching_rule_scoped_to_another_role_is_not_kept(self):
        """Review round 1 of t-8wgk (f-frqb): a record matching in text, section and evidence but scoped to qa was
        reported kept and read back, though lighting's sessions would not inherit it."""
        code, section, text, why, e, _r = next(x for x in self.added if not (x[4] or "").startswith("test:"))
        qa = rules.add(self.store, text, area=R.L, why=why, code=code, section=section, enforced=e, applies_to="qa")
        self.assertIn("applies to: qa", self.run_board(["board", "rule", "show", qa])[1])
        self.assertEqual(D.apply(self.task, run=self.run_board, say=lambda _: None),
                         {"record added": self.NR - 1, "record replaced": 1, "proposal made": self.NP})
        self.assertEqual(rules.get(self.store, qa)["status"], "retired")
        self.assertEqual({r["applies_to"] for r in rules.in_force(self.store, area=R.L)}, {"all"})
        prop = rules.proposals(self.store, [self.task])[0]
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE rules SET applies_to = 'qa' WHERE id = %s", (prop["id"],))
        with self.assertRaises(D.Failed) as err: D.apply(self.task, run=self.run_board)
        self.assertIn(prop["id"] + " (applies_to)", str(err.exception))
        def scoped(args):
            args = list(args)
            if args[1:3] == ["rule", "add"] and args[args.index("--code") + 1] == R.RECORDS[3][0]: args += ["--for", "qa"]
            return self.run_board(args)
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE rules SET applies_to = 'all' WHERE id = %s", (prop["id"],))
            cur.execute("UPDATE rules SET why = 'stale' WHERE code = %s AND status = 'in force'", (R.RECORDS[3][0],))
        with self.assertRaises(D.Failed) as err: D.apply(self.task, run=scoped)
        self.assertIn("1 rules don't read back as written, the first: %s. " % R.RECORDS[3][0], str(err.exception))
        self.assertIn("(applies_to)", str(err.exception))

    def test_another_tasks_proposal_with_the_same_line_is_left_alone(self):
        """Review round 1 of t-8wgk (f-yzwh): a matching proposal under another task made the import fail before any
        write. Only the receiving task's proposals are candidates; each is still checked in full."""
        other = tasks.new(self.store, "Another task", "Elsewhere.", "lighting")
        area, text, why, _r = R.PROPOSALS[0]
        theirs = [rules.propose(self.store, other, text, area, why=why), rules.propose(self.store, other, text, area, why="other evidence")]
        self.assertEqual(D.apply(self.task, run=self.run_board, say=lambda _: None),
                         {"record added": self.NR, "proposal made": self.NP})
        self.assertEqual(len(rules.proposals(self.store, [self.task])), self.NP)
        self.assertEqual(sorted(r["id"] for r in rules.proposals(self.store, [other])), sorted(theirs))
        self.assertEqual(D.apply(self.task, run=self.run_board, say=lambda _: None),
                         {"record kept": self.NR, "proposal kept": self.NP})
        mine = next(r for r in rules.proposals(self.store, [self.task]) if r["text"] == text.strip())
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE rules SET section = 'stale' WHERE id = %s", (mine["id"],))
        with self.assertRaises(D.Failed) as err: D.apply(self.task, run=self.run_board)
        self.assertIn(mine["id"] + " (section)", str(err.exception)); self.assertNotIn(theirs[1], str(err.exception))

    def test_readback_fails_when_what_lands_differs_in_a_field_the_line_leaves_out(self):
        """f-9xfe: matching lines with different evidence and sections were reported as all kept and read back."""
        def stale(args):
            args = list(args)
            if args[1:3] == ["rule", "add"] and args[args.index("--code") + 1] == R.RECORDS[5][0]:
                args[args.index("--section") + 1] = R.GRADE if R.RECORDS[5][1] != R.GRADE else R.LOOK
            if args[1:3] == ["rule", "propose"] and args[args.index("--text") + 1] == R.PROPOSALS[2][1]:
                args[args.index("--why") + 1] = "other evidence"
            return self.run_board(args)
        with self.assertRaises(D.Failed) as e: D.apply(self.task, run=stale)
        self.assertIn("2 rules don't read back as written, the first: %s. " % R.RECORDS[5][0], str(e.exception))
        self.assertIn("(section)", str(e.exception))
        with contextlib.redirect_stdout(io.StringIO()) as out: self.assertEqual(D.main(["--apply", "--from", self.task], run=self.run_board), 1)
        self.assertIn("proposals already made differ", out.getvalue()); self.assertNotIn("ok:", out.getvalue())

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
        self.assertEqual(len(rules.proposals(self.store, [self.task])), self.NP)
        self.assertEqual(D.apply("rpg-l1t", run=self.run_board, say=lambda _: None),
                         {"record kept": self.NR, "proposal kept": self.NP})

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
        self.assertEqual(len(rules.proposals(self.store, [self.task])), self.NP)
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
