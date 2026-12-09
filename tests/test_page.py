"""The board's page: what it shows and what its buttons do. Spec: docs/reference/specs/page.md."""
import http.client, json, os, threading

from board import page, questions, records, reviews, tasks
from tests.support import RunnerCase
from tests.test_questions import GOOD, TITLE


class PageCase(RunnerCase):
    def setUp(self):
        super().setUp()
        self.httpd = page.serve(0); self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.addCleanup(self.httpd.server_close); self.addCleanup(self.httpd.shutdown)

    def call(self, method, path, body=None, headers=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=60)
        h = {"Host": "127.0.0.1:%d" % self.port}; h.update(headers or {})
        c.request(method, path, body=json.dumps(body) if body is not None else None, headers=h)
        r = c.getresponse(); data = r.read(); c.close()
        return r.status, (json.loads(data) if r.getheader("Content-Type", "").startswith("application/json") else data.decode())

    def do(self, *argv): return self.call("POST", "/api/do", {"argv": list(argv)}, {"X-Board": "1", "Content-Type": "application/json"})


class Safety(PageCase):
    def test_the_page_is_on_this_machine_only_and_answers_only_to_itself(self):
        """spec: page 1.1"""
        self.assertEqual(self.httpd.server_address[0], "127.0.0.1")
        code, html = self.call("GET", "/"); self.assertEqual(code, 200); self.assertIn("<title>arpg-board</title>", html)
        self.assertEqual(self.call("GET", "/api/pages", headers={"Host": "evil.example:%d" % self.port})[0], 403)     # a name that only points here
        t = self.task()
        self.assertEqual(self.call("POST", "/api/do", {"argv": ["flag", t, "x"]})[0], 403)                              # no header: another site's form
        self.assertEqual(self.call("POST", "/api/do", {"argv": ["flag", t, "x"]}, {"X-Board": "1", "Origin": "https://evil.example"})[0], 403)
        self.assertIsNone(tasks.get(self.store, t)["flag"])

    def test_a_button_runs_a_board_command_as_george_and_shows_what_it_printed(self):
        """spec: page 2.1"""
        t = self.task()
        code, out = self.do("flag", t, "check", "the", "spec")
        self.assertEqual((code, out["code"], out["argv"]), (200, 0, ["flag", t, "check", "the", "spec"]))
        self.assertIn("Flagged", out["out"]); self.assertEqual(tasks.get(self.store, t)["flag"], "check the spec")
        ev = self.store.one("SELECT actor FROM events WHERE kind = 'task.flag'"); self.assertEqual(ev["actor"], "george")
        code, out = self.do("owner", t, "wizard")                                     # a refusal comes back as the command printed it
        self.assertEqual((code, out["code"]), (200, 1)); self.assertIn("'wizard' is not a role on the roster", out["err"])

    def test_the_page_runs_only_the_commands_it_lists_and_never_holds_a_session(self):
        """spec: page 2.2"""
        t = self.task()
        for argv in (["decide", "--title", "x", "--words", "y"], ["migrate"], ["start", t, "--here"], ["start", t, "--by", "autopilot"], ["import", "/etc/passwd"]):
            code, out = self.do(*argv); self.assertEqual(code, 400, argv)
        self.assertEqual(self.store.all("SELECT id FROM runs"), []); self.assertEqual(self.store.all("SELECT id FROM decisions"), [])
        self.assertEqual(self.call("POST", "/api/do", "not a command", {"X-Board": "1"})[0], 400)


class Showing(PageCase):
    def test_a_pages_tree_shows_every_task_where_it_sits_with_its_stage(self):
        """spec: page 3.1"""
        root = self.task("Monsters D3b"); child = tasks.file(self.store, "The 22 mod rows", "Body.", "qa", from_task=root)
        other = tasks.new_page(self.store, "Engine clean-up"); moved = tasks.file(self.store, "Walk grid", "Body.", "level-design", from_task=root); tasks.move(self.store, moved, other)
        tasks.set_priority(self.store, root, 1)
        page_id = tasks.get(self.store, root)["page_id"]
        code, d = self.call("GET", "/api/tree?page=" + page_id); self.assertEqual(code, 200)
        r = d["roots"][0]
        self.assertEqual((r["id"], r["stage"], r["kind"], r["priority"], r["own_priority"]), (root, "Ready", "ready", 1, 1))
        self.assertEqual([(c["id"], c["stage"], c["kind"], c["priority"], c["own_priority"]) for c in r["children"]], [(child, "Waiting: on " + root, "waiting", 1, None)])
        self.assertEqual(self.call("GET", "/api/tree?page=" + other)[1]["roots"][0]["id"], moved)                    # a moved task is a root of its new page
        listed = {p["id"]: p for p in self.call("GET", "/api/pages")[1]["pages"]}
        self.assertEqual((listed[page_id]["tasks"], listed[page_id]["open"], listed[other]["tasks"]), (2, 2, 1))
        tasks.done(self.store, child, "Rows in."); tasks.done(self.store, root, "In.")
        self.assertTrue(self.call("GET", "/api/tree?finished=1&page=" + page_id)[1]["roots"][0]["all_done"])
        self.assertEqual(self.call("GET", "/api/tree?page=p-none")[0], 400)

    def test_finished_work_is_hidden_until_asked_for(self):
        """spec: page 3.7"""
        new = lambda title, parent: tasks.new(self.store, title, "Body.", "qa", parent=parent)
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        leaf = new("A finished leaf", root); mid = new("Finished with a finished child", root); low = new("Its child", mid)
        open_ = new("Still open", root); closed = new("Finished over open work", root); under = new("Open under it", closed)
        lone = tasks.new(self.store, "A finished root", "Body.", "qa", page=page_id)
        top = tasks.new(self.store, "A finished tree", "Body.", "qa", page=page_id); bottom = new("Its leaf", top)
        for t in (leaf, low, mid, closed, lone, bottom, top): tasks.done(self.store, t, "In.")
        get = lambda q="": self.call("GET", "/api/tree?page=" + page_id + q)[1]
        ids = lambda n: {c["id"] for c in n["children"]}; kid = lambda n, i: {c["id"]: c for c in n["children"]}[i]
        d = get(); r = d["roots"][0]
        self.assertEqual([x["id"] for x in d["roots"]], [root])                       # a tree whose every task is closed is left out
        self.assertEqual(d["finished"], {"trees": 2, "tasks": 3})
        self.assertEqual((ids(r), r["finished"]), ({open_, closed}, 3))               # a finished leaf and a finished subtree fold, as +3
        self.assertEqual(ids(kid(r, closed)), {under})                              # a finished task over open work shows
        d = get("&finished=1"); r = {x["id"]: x for x in d["roots"]}[root]
        self.assertEqual({x["id"] for x in d["roots"]}, {root, lone, top}); self.assertEqual(d["finished"], {"trees": 0, "tasks": 0})
        self.assertEqual((ids(r), r["finished"]), ({leaf, mid, open_, closed}, 0)); self.assertEqual(ids(kid(r, mid)), {low})
        r = get("&unfold=" + root)["roots"][0]                                           # one fold opened: every task it counted
        self.assertEqual(ids(r), {leaf, mid, open_, closed}); self.assertEqual((ids(kid(r, mid)), kid(r, mid)["finished"]), ({low}, 0))
        self.assertEqual(ids(kid(r, open_)), set())
        d = get("&unfold=" + page_id)
        self.assertEqual({x["id"] for x in d["roots"]}, {root, lone, top}); tree = {x["id"]: x for x in d["roots"]}[top]; self.assertEqual((ids(tree), tree["finished"]), ({bottom}, 0))
        self.assertEqual({x["id"]: x for x in d["roots"]}[root]["finished"], 3)          # opening the page's fold opens no task's

    def test_needs_you_lists_questions_problems_and_what_only_george_merges(self):
        """spec: page 3.2"""
        asked = self.task("The hook"); q = questions.ask(self.store, asked, TITLE, GOOD)
        bad = self.task("Ended badly"); self.run_task(bad, [{"context": 1000}])
        mine = self.task("Bump a package"); self.run_task(mine, [{"sh": "echo x > p.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": "board done --outcome Bumped."}])
        self.answers_clean(mine)
        import json as j
        path = os.path.join(os.environ["FAKE_GH_DIR"], "prs.json"); prs = j.load(open(path)); prs[self.row(mine)["branch"]]["files"] = [{"path": "Packages/manifest.json"}]; j.dump(prs, open(path, "w"))
        from board import landing; landing.land(self.store)
        items = self.call("GET", "/api/needs")[1]["items"]
        got = {(i["what"], i.get("task_id")) for i in items}
        self.assertEqual(got, {("question", asked), ("problem", bad), ("merge", mine)})
        self.assertEqual([i["title"] for i in items if i["what"] == "question"], [TITLE])
        code, out = self.do("answer", q, "--text", "Stop at the wall.")
        self.assertEqual(out["code"], 0); self.assertNotIn(("question", asked), {(i["what"], i.get("task_id")) for i in self.call("GET", "/api/needs")[1]["items"]})

    def answers_clean(self, t):
        with open(os.environ["FAKE_REVIEWS"], "w") as f: json.dump([{"summary": "s", "findings": [], "earlier": []}], f)
        reviews.review(self.store, t)

    def test_a_task_shows_its_body_findings_sessions_and_costs(self):
        """spec: page 3.3"""
        t = self.task(); self.run_task(t, [{"context": 30000}, {"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": "board done --outcome In."}])
        with open(os.environ["FAKE_REVIEWS"], "w") as f:
            json.dump([{"summary": "s", "findings": [{"severity": "P1", "title": "Wrong sign", "detail": "d", "file": "a.cs", "line": 2}], "earlier": []}], f)
        reviews.review(self.store, t)
        code, d = self.call("GET", "/api/task?id=" + t); self.assertEqual(code, 200)
        self.assertEqual((d["title"], d["stage"], d["kind"], d["pull_request"], d["outcome"]), ("Add the stun assertion", "Fixes needed", "attention", 1, "In."))
        self.assertEqual([(f["severity"], f["state"]) for f in d["findings"]], [("P1", "open")])
        work = [r for r in d["runs"] if r["kind"] == "work"][0]
        self.assertEqual((work["context_peak"], work["cost_usd"], work["log"]), (30000, 0.42, True))
        self.assertEqual([c["title"] for c in d["children"]], ["Fix review round 1 of: Add the stun assertion"])
        self.assertEqual(self.call("GET", "/api/costs")[1]["days"][0]["cost"], 0.42)

    def test_a_sessions_log_is_read_a_piece_at_a_time(self):
        """spec: page 3.4"""
        t = self.task(); out = self.run_task(t, [{"sh": "echo hello"}, {"sh": "board done --outcome Said."}])
        code, d = self.call("GET", "/api/log?run=%s&offset=0" % out["run"]); self.assertEqual(code, 200)
        self.assertIn("> Bash: echo hello", d["lines"]); self.assertFalse(d["alive"])
        again = self.call("GET", "/api/log?run=%s&offset=%d" % (out["run"], d["offset"]))[1]
        self.assertEqual(again["lines"], []); self.assertEqual(again["offset"], d["offset"])
        self.assertEqual(self.call("GET", "/api/log?run=../../etc/passwd")[0], 400)

    def test_the_rules_view_shows_each_areas_rules_and_the_proposals_to_accept(self):
        """spec: page 3.6"""
        from board import rules
        rules.add(self.store, "One key per zone.", area="lighting", why="PoE2's area files.", code="LT02", enforced="judged")
        t = self.task(owner="lighting"); p = rules.propose(self.store, t, "Candles stay under the player.", "lighting", why="w", code="LT30")
        d = self.call("GET", "/api/rules?area=lighting")[1]
        self.assertEqual([r["code"] for r in d["rules"]], ["LT02"]); self.assertEqual([r["id"] for r in d["proposals"]], [p])
        self.assertIn({"area": "lighting", "rules": 1}, d["areas"])
        self.assertEqual(self.do("rule", "accept", p)[1]["code"], 0)
        self.assertEqual(sorted(r["code"] for r in self.call("GET", "/api/rules?area=lighting")[1]["rules"]), ["LT02", "LT30"])
        self.assertIn("in force", [h["status"] for h in self.call("GET", "/api/rule?id=" + p)[1]["history"]])

    def test_settings_show_every_setting_and_each_roles_model(self):
        """spec: page 3.5"""
        d = self.call("GET", "/api/settings")[1]
        self.assertEqual({s["name"] for s in d["settings"]}, set(records.SETTINGS))
        self.assertIn({"name": "lighting", "model": "claude-opus-5-5", "model_own": False, "effort": "high", "effort_own": True}, d["roles"])
        self.assertEqual(self.do("settings", "seats", "2")[1]["code"], 0); self.assertEqual(records.setting(self.store, "seats"), "2")


def contrast(fg, bg):
    """WCAG's contrast ratio of two rgb() colours."""
    def lum(c):
        def ch(v): v /= 255; return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        r, g, b = c; return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)
    a, b = sorted((lum(fg), lum(bg)), reverse=True); return (a + 0.05) / (b + 0.05)


class InTheBrowser(PageCase):
    """The page as George uses it, in headless Chromium through Playwright."""
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        from playwright.sync_api import sync_playwright
        cls.pw = sync_playwright().start(); cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close(); cls.pw.stop(); super().tearDownClass()

    def open(self, page_id, width=1280):
        tab = self.browser.new_page(viewport={"width": width, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=page:%s" % (self.port, page_id)); tab.wait_for_selector("#main [data-row]")
        return tab

    def inside(self, tab, sel, box):
        b = tab.locator(sel).bounding_box()
        return b["x"] >= box["x"] - 1 and b["y"] >= box["y"] - 1 and b["x"] + b["width"] <= box["x"] + box["width"] + 1 and b["y"] + b["height"] <= box["y"] + box["height"] + 1

    def test_folds_and_show_finished_change_the_drawn_graph(self):
        """spec: page 3.7"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        mid = tasks.new(self.store, "Finished", "Body.", "qa", parent=root); low = tasks.new(self.store, "Its child", "Body.", "qa", parent=mid)
        tasks.new(self.store, "Still open", "Body.", "qa", parent=root); lone = tasks.new(self.store, "A finished root", "Body.", "qa", page=page_id)
        for t in (low, mid, lone): tasks.done(self.store, t, "In.")
        tab = self.open(page_id); row = lambda t: tab.locator('[data-row="%s"]' % t)
        self.assertEqual((row(mid).count(), row(low).count(), row(lone).count()), (0, 0, 0))
        self.assertEqual(tab.locator('[data-unfold="%s"]' % root).inner_text(), "+2 finished")
        tab.click('[data-unfold="%s"]' % root); row(low).wait_for()                        # one click shows every task the fold counted
        self.assertEqual(row(mid).count(), 1); self.assertEqual(tab.locator('[data-unfold="%s"]' % mid).count(), 0)
        tab.click('[data-refold="%s"]' % root); row(low).wait_for(state="detached")
        tab.check("#showdone"); row(lone).wait_for(); self.assertEqual((row(mid).count(), row(low).count()), (1, 1))
        tab.uncheck("#showdone"); row(lone).wait_for(state="detached")

    def test_opening_a_fold_keeps_its_card_where_it_was(self):
        """spec: page 3.7"""
        root = self.task("A wide root"); page_id = tasks.get(self.store, root)["page_id"]
        tasks.new(self.store, "Still open", "Body.", "qa", parent=root)
        done = [tasks.new(self.store, "Done %d" % i, "Body.", "qa", parent=root) for i in range(24)]
        for t in done: tasks.done(self.store, t, "In.")
        tab = self.open(page_id, width=1000); view = tab.locator("#canvas").bounding_box(); card = '[data-row="%s"]' % root
        before = tab.locator(card).bounding_box(); self.assertTrue(self.inside(tab, card, view))
        tab.click('[data-unfold="%s"]' % root); tab.locator('[data-row="%s"]' % done[-1]).wait_for()
        self.assertEqual(tab.locator(card).bounding_box(), before); self.assertTrue(self.inside(tab, card, view))
        tab.click('[data-refold="%s"]' % root); tab.locator('[data-row="%s"]' % done[-1]).wait_for(state="detached")
        self.assertEqual(tab.locator(card).bounding_box(), before)

    def test_a_fold_opened_while_a_refresh_is_in_flight_is_not_lost(self):
        """spec: page 3.7"""
        root = self.task("A wide root"); page_id = tasks.get(self.store, root)["page_id"]
        tasks.new(self.store, "Still open", "Body.", "qa", parent=root)
        done = [tasks.new(self.store, "Done %d" % i, "Body.", "qa", parent=root) for i in range(24)]
        for t in done: tasks.done(self.store, t, "In.")
        tab = self.open(page_id, width=1000); view = tab.locator("#canvas").bounding_box(); card = '[data-row="%s"]' % root
        before = tab.locator(card).bounding_box()
        tab.evaluate("""() => { const f = window.fetch; window.held = [];           // hold the next tree response
            window.fetch = (u, o) => { const r = f(u, o); if (!String(u).startsWith("/api/tree") || window.fetch.done) return r;
                window.fetch.done = true; return new Promise(ok => window.held.push(() => ok(r))); }; refresh(false); }""")
        tab.wait_for_function("() => window.held.length === 1")
        tab.click('[data-unfold="%s"]' % root); tab.evaluate("window.held[0]()")
        tab.locator('[data-row="%s"]' % done[-1]).wait_for()
        self.assertEqual(tab.locator(card).bounding_box(), before); self.assertTrue(self.inside(tab, card, view))

    def test_hiding_finished_work_from_a_finished_card_keeps_the_rest_in_view(self):
        """spec: page 3.7"""
        root = self.task("A wide root"); page_id = tasks.get(self.store, root)["page_id"]
        still = tasks.new(self.store, "Still open", "Body.", "qa", parent=root)
        done = [tasks.new(self.store, "Done %d" % i, "Body.", "qa", parent=root) for i in range(24)]
        for t in done: tasks.done(self.store, t, "In.")
        tab = self.open(page_id, width=1000); view = tab.locator("#canvas").bounding_box()
        tab.check("#showdone"); tab.locator('[data-row="%s"]' % done[-1]).wait_for()
        far = max(done, key=lambda t: tab.evaluate("id => state.layout.pos[id].x", t))   # pan to centre the rightmost
        tab.evaluate("""id => { const cv = $("#canvas"), c = state.cams[state.arg], p = state.layout.pos[id];
            c.x = cv.clientWidth / 2 - (p.x + CARD_W / 2) * c.s; c.y = cv.clientHeight / 2 - (p.y + CARD_H / 2) * c.s; camera(); }""", far)
        self.assertTrue(self.inside(tab, '[data-row="%s"]' % far, view))
        tab.uncheck("#showdone"); tab.locator('[data-row="%s"]' % far).wait_for(state="detached")
        self.assertTrue(any(self.inside(tab, '[data-row="%s"]' % t, view) for t in (root, still)))

    def test_fit_shows_the_whole_forest_however_wide(self):
        """spec: page 3.1"""
        root = self.task("A wide root"); page_id = tasks.get(self.store, root)["page_id"]
        kids = [tasks.new(self.store, "Child %d" % i, "Body.", "qa", parent=root) for i in range(24)]
        tab = self.open(page_id, width=1000); view = tab.locator("#canvas").bounding_box()
        self.assertFalse(all(self.inside(tab, '[data-row="%s"]' % k, view) for k in kids))   # it opens readable, not as a blur
        tab.click('[data-zoom="fit"]')
        for t in [root] + kids: self.assertTrue(self.inside(tab, '[data-row="%s"]' % t, view), t)

    def test_the_keys_move_between_cards_and_open_one(self):
        """spec: page 3.3"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        child = tasks.new(self.store, "The 22 mod rows", "Body.", "qa", parent=root)
        tab = self.open(page_id); tab.focus('[data-row="%s"]' % root); tab.keyboard.press("ArrowDown")
        self.assertEqual(tab.evaluate("document.activeElement.dataset.row"), child)
        tab.keyboard.press("Enter"); tab.wait_for_selector("#drawer.open h1")
        self.assertEqual(tab.inner_text("#drawer h1"), "The 22 mod rows")

    def test_a_filtered_out_card_stays_readable_and_its_needs_are_whole(self):
        """spec: page 3.1"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        other = tasks.new(self.store, "Light the crypt", "Body.", "qa", parent=root, needs=("editor", "batch-unity", "packages"))
        tasks.done(self.store, tasks.new(self.store, "Done before", "Body.", "qa", parent=other), "In.")     # a fold shares the row
        tab = self.open(page_id); card = '[data-row="%s"]' % other
        tab.fill("#filter", "monsters"); tab.wait_for_selector(card + ".fade")
        rgb = lambda s: tuple(int(float(v)) for v in s[s.index("(") + 1:s.index(")")].split(",")[:3])
        fg, bg, op = tab.eval_on_selector(card + " .title", "e => [getComputedStyle(e).color, getComputedStyle(e.closest('[data-row]')).backgroundColor, getComputedStyle(e.closest('[data-row]')).opacity]")
        self.assertEqual(op, "1"); self.assertGreaterEqual(contrast(rgb(fg), rgb(bg)), 4.5)
        needs = tab.locator(card + " .needs"); self.assertEqual(needs.inner_text(), "needs editor, batch-unity, packages")
        self.assertLessEqual(tab.eval_on_selector(card + " .needs", "e => e.scrollWidth - e.clientWidth"), 0)
        self.assertTrue(self.inside(tab, card + " .needs", tab.locator(card).bounding_box()))

    def test_the_page_comes_back_after_a_failed_refresh(self):
        """spec: page 3.1"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        tab = self.open(page_id)
        tab.route("**/api/pages", lambda r: r.abort()); tab.evaluate("refresh(false)"); tab.wait_for_selector("text=The board is not reachable")
        tab.unroute("**/api/pages"); tab.evaluate("refresh(false)"); tab.wait_for_selector('[data-row="%s"]' % root)
