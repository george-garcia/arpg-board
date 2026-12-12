"""The board's page: what it shows and what its buttons do. Spec: docs/reference/specs/page.md."""
import http.client, json, os, subprocess, threading, time
from unittest import mock

from board import landing, page, questions, records, reviews, store, tasks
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


    def fix_of(self, page_id, title="Fix the stun"):
        """A review's fix of a task in review, as a review files one."""
        r = self.task("Reviewed work", page=page_id); f = self.task(title, parent=r)
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET status = 'review', started_by = 'george' WHERE id = %s", (r,))
            cur.execute("UPDATE tasks SET origin = 'review' WHERE id = %s", (f,))
        return r, f

    def answers_clean(self, t):
        with open(os.environ["FAKE_REVIEWS"], "w") as f: json.dump([{"summary": "s", "findings": [], "earlier": []}], f)
        reviews.review(self.store, t)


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
        self.assertTrue(self.row(bad)["flag"].startswith(page.PROBLEM_FLAGS))                       # the flag the runner writes is one the page knows
        for stage in ("Crashed", "Review failed", "Review stuck", "CI failed: the checks failed"): self.assertEqual(page.kind(stage), "problem", stage)
        for flag in ("ended badly: x", "crashed: x", "stopped: x", "not pushed: x", "closed without merging: x"): self.assertEqual(page.kind("Ready", flag), "problem", flag)
        self.assertEqual(page.kind("Ready", "waiting on George: x"), "ready")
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
        self.assertAlmostEqual(self.call("GET", "/api/costs")[1]["days"][0]["cost"], 0.42 + 0.136)    # the session's and its review's

    def test_the_costs_take_in_the_reviews_by_day_by_role_or_reviewer_and_in_their_tasks_cost(self):
        """spec: page 3.11"""
        t = self.task(); self.run_task(t, [{"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": "board done --outcome In."}])
        self.answers_clean(t)                                   # the stand-in codex reports tokens that cost 0.136
        c = self.call("GET", "/api/costs")[1]
        day, task = c["days"][0], [x for x in c["tasks"] if x["task_id"] == t][0]
        for row in (day, task):
            self.assertEqual((row["sessions"], row["reviews"]), (1, 1))
            self.assertAlmostEqual(row["cost"], 0.556); self.assertAlmostEqual(row["review_cost"], 0.136)
        self.assertEqual({r["role"]: (r["sessions"], r["reviews"]) for r in c["roles"]}, {self.row(t)["owner"]: (1, 0), "codex": (0, 1)})
        self.assertAlmostEqual([r for r in c["roles"] if r["role"] == "codex"][0]["cost"], 0.136)

    def test_a_sessions_log_is_read_a_piece_at_a_time(self):
        """spec: page 3.4"""
        t = self.task(); out = self.run_task(t, [{"sh": "echo hello"}, {"sh": "board done --outcome Said."}])
        code, d = self.call("GET", "/api/log?run=%s&offset=0" % out["run"]); self.assertEqual(code, 200)
        self.assertIn("> Bash: echo hello", d["lines"]); self.assertFalse(d["alive"])
        again = self.call("GET", "/api/log?run=%s&offset=%d" % (out["run"], d["offset"]))[1]
        self.assertEqual(again["lines"], []); self.assertEqual(again["offset"], d["offset"])
        self.assertEqual(self.call("GET", "/api/log?run=../../etc/passwd")[0], 400)

    def test_the_rules_view_shows_each_areas_rules_and_the_proposals_waiting_for_george(self):
        """spec: page 3.6"""
        from board import records, rules
        rules.add(self.store, "One key per zone.", area="lighting", why="PoE2's area files.", code="LT02", enforced="judged")
        t = self.task(owner="lighting"); p = rules.propose(self.store, t, "Candles stay under the player.", "lighting", why="w", code="LT30", section="Small flames")
        d_ = records.decide(self.store, "Torches", "Torches light their foot at twice the player.")
        q = rules.propose(self.store, t, "A torch lights its foot at twice the player.", "lighting", decision_id=d_, code="LT31")
        d = self.call("GET", "/api/rules?area=lighting")[1]
        self.assertEqual([r["code"] for r in d["rules"]], ["LT02"]); self.assertEqual(sorted(r["id"] for r in d["proposals"]), sorted([p, q]))
        shown = {r["id"]: r for r in d["proposals"]}
        self.assertEqual((shown[p]["section"], shown[p]["why"], shown[p]["task_id"], shown[p]["decision"]), ("Small flames", "w", t, None))
        self.assertEqual((shown[q]["decision"]["id"], shown[q]["decision"]["words"]), (d_, "Torches light their foot at twice the player."))
        self.assertEqual(self.call("GET", "/api/rules?area=combat")[1]["proposals"], [])
        self.assertIn({"area": "lighting", "rules": 1}, d["areas"])
        self.assertIn("2 rules written by sessions wait for you on the Rules page", " ".join(i.get("why", "") for i in self.call("GET", "/api/needs")[1]["items"]))
        tasks.done(self.store, t, "Nothing to merge.")                                       # its task closed: accepting puts it in force
        self.assertEqual(self.do("rule", "accept", p, "--text", "Candles stay under the player's light.")[1]["code"], 0)
        self.assertEqual(self.do("rule", "refuse", q)[1]["code"], 0)
        live = self.call("GET", "/api/rules?area=lighting")[1]
        self.assertEqual(sorted((r["code"], r["text"]) for r in live["rules"]), [("LT02", "One key per zone."), ("LT30", "Candles stay under the player's light.")])
        self.assertEqual(live["proposals"], []); self.assertEqual(rules.get(self.store, q)["status"], "dropped")
        self.assertIn("in force", [h["status"] for h in self.call("GET", "/api/rule?id=" + p)[1]["history"]])

    def test_a_search_finds_a_task_on_any_page_finished_work_too(self):
        """spec: page 3.8"""
        new = lambda title, parent, body="Body.": tasks.new(self.store, title, body, "qa", parent=parent)
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        folded = new("Light the crypt walls", root); under = new("Crypt torch rows", folded)
        new("Still open", root, "The crypt needs a second pass on its fog.")
        other = tasks.new_page(self.store, "Engine clean-up"); moved = new("Walk grid for the crypt", root); tasks.move(self.store, moved, other)
        lone = tasks.new(self.store, "A finished crypt tree", "Body.", "qa", page=page_id); leaf = new("Its leaf", lone)
        for t in (under, folded, leaf, lone): tasks.done(self.store, t, "In.")
        find = lambda q: self.call("GET", "/api/search?q=" + q)[1]
        hits = lambda q: {h["id"]: h for h in find(q)["hits"]}
        d = find(folded); self.assertEqual(d["hits"][0]["id"], folded)                        # its id first
        self.assertEqual(find(folded.upper())["hits"][0]["id"], folded)
        h = hits("crypt")
        self.assertEqual(set(h), {folded, under, moved, lone} | {x for x in h if tasks.get(self.store, x)["title"] == "Still open"})
        self.assertEqual(h[moved]["page"]["id"], other); self.assertEqual(h[folded]["page"]["id"], page_id)
        self.assertEqual((h[moved]["reveal"], h[folded]["reveal"], h[under]["reveal"], h[lone]["reveal"]), ([], [root], [root], [page_id]))
        self.assertEqual((h[folded]["stage"], h[folded]["kind"]), ("Done", "done"))
        self.assertEqual(list(hits("crypt%20torch")), [under])                                  # every word, in any order
        self.assertEqual(hits("fog%20pass")[next(iter(hits("fog")))]["title"], "Still open")   # the words of its body
        self.assertEqual(find("nothing%20like%20it"), {"q": "nothing like it", "hits": [], "total": 0})
        self.assertEqual(find("")["hits"], [])

    def test_each_open_task_says_why_it_will_or_wont_start_by_itself(self):
        """spec: page 3.15"""
        records.set_setting(self.store, "autopilot", "on")
        pg = tasks.new_page(self.store, "Combat"); a = self.task("Plain", page=pg); q = self.task("Picked", page=pg); tasks.enqueue(self.store, q)
        mine = self.task("His own", owner="george", page=pg); b = self.task("Held tree", page=pg); c = self.task("Under it", parent=b); tasks.add_wait(self.store, c, b)
        r, f = self.fix_of(pg)
        start = lambda: {n["id"]: n["start"] for root in self.call("GET", "/api/tree?page=" + pg)[1]["roots"] for n in [root] + root["children"]}
        s = start()
        self.assertEqual(s[a], {"starts": False, "why": "not eligible: standing orders are off on page Combat; George starts it or queues it"})
        self.assertEqual(s[q], {"starts": True, "why": "George queued it"})
        self.assertEqual(s[mine], {"starts": False, "why": "it never starts by itself: it is George's own to do"})
        self.assertEqual(s[f], {"starts": True, "why": "it fixes %s: it starts with its review loop" % r})
        self.assertIsNone(s[r])                                                    # in review: not an open task
        tasks.set_orders(self.store, pg, "run"); tasks.set_orders(self.store, b, "off"); s = start()
        self.assertEqual(s[a], {"starts": True, "why": "it starts by standing orders run on page Combat"})
        self.assertEqual(s[b]["why"], "not eligible: standing orders are off on its own tree; George starts it or queues it")
        self.assertEqual(s[c]["why"], "not eligible: standing orders are off on %s's tree; George starts it or queues it; it waits on %s" % (b, b))
        tasks.set_orders(self.store, b, "copy"); s = start()
        self.assertEqual(s[c], {"starts": True, "why": "it starts by standing orders copy on %s's tree, once it is ready: it waits on %s" % (b, b)})
        records.set_setting(self.store, "autopilot", "off"); s = start()
        self.assertEqual(s[a], {"starts": False, "why": "it starts by standing orders run on page Combat, but autopilot is off in settings"})
        self.assertEqual(s[q]["starts"], True)                                    # George's picks start whatever the setting
        d = self.call("GET", "/api/task?id=" + c)[1]
        self.assertEqual((d["orders"], d["own_orders"], d["orders_from"], d["start"]["starts"]), ("copy", None, "on %s's tree" % b, False))

    def test_the_next_list_is_the_passs_own_order(self):
        """spec: page 3.16"""
        from board import runner
        records.set_setting(self.store, "autopilot", "on"); records.set_setting(self.store, "wip_limit", "5")
        pg = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, pg, "run")
        x = self.task("Later line", page=pg); tasks.set_priority(self.store, x, 2)
        z = self.task("Orders on P1", page=pg); tasks.set_priority(self.store, z, 1)
        y = self.task("Picked on P1", page=pg); tasks.set_priority(self.store, y, 1); tasks.enqueue(self.store, y)
        r, f = self.fix_of(pg)
        rows = self.call("GET", "/api/status")[1]["queue"]
        self.assertEqual([q["task"] for q in rows], [f, y, z, x])
        self.assertEqual([q["task"] for q in rows], tasks.Board(self.store).queue())
        self.assertEqual(runner._next(self.store, tasks.Board(self.store), 5, set()), rows[0]["task"])
        records.set_setting(self.store, "wip_limit", "1")                          # r is in flight: only its fix goes on
        held = {q["task"]: q["held"] or q["wip"] for q in self.call("GET", "/api/status")[1]["queue"]}
        self.assertEqual((held[f], held[y]), (None, "the work-in-progress limit is reached: 1 of 1 tasks are in flight"))
        self.assertEqual(runner._next(self.store, tasks.Board(self.store), 1, {f}), None)

    def test_a_task_no_role_can_work_says_so_and_next_passes_it_over(self):
        """spec: page 3.15, 3.16"""
        from board import runner
        records.set_setting(self.store, "autopilot", "on")
        pg = tasks.new_page(self.store, "Sound"); tasks.set_orders(self.store, pg, "run"); a = self.task("Mix the hits", owner="audio", page=pg)
        why = "nobody can work it yet: its owner is audio, which has no agent that can run (on the roster it is 'planned')"
        node = self.call("GET", "/api/tree?page=" + pg)[1]["roots"][0]
        self.assertEqual(node["start"], {"starts": False, "why": "it does not start: " + why})
        self.assertEqual(self.call("GET", "/api/task?id=" + a)[1]["start"], node["start"])
        row = self.call("GET", "/api/status")[1]["queue"][0]
        self.assertEqual((row["task"], row["held"], row["starts"]), (a, why, False))
        self.assertIsNone(runner._next(self.store, tasks.Board(self.store), 5, set()))      # the pass passes it over as well
        with self.assertRaises(store.Refused): runner.preflight(self.store, a, "autopilot", orders=True)

    def test_an_answered_task_whose_session_still_runs_does_not_say_it_starts(self):
        """spec: page 3.15"""
        records.set_setting(self.store, "autopilot", "on")
        pg = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, pg, "run"); a = self.task("Answered early", page=pg); tasks.enqueue(self.store, a)
        with self.store.change("test") as (cur, _):     # its question answered before its session exited: open, its run not ended
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES ('run-1', %s, 'work', 'qa', 'george', NOW())", (a,))
        self.assertEqual(self.call("GET", "/api/task?id=" + a)[1]["start"],
                         {"starts": False, "why": "not yet: its session is still running, and it starts again only once that session exits"})
        self.assertNotIn(a, [q["task"] for q in self.call("GET", "/api/status")[1]["queue"]])

    def test_a_task_autopilot_started_and_paused_for_usage_says_the_autopilot_stop_holds_it(self):
        """spec: page 3.15"""
        from board import runner
        records.set_setting(self.store, "autopilot", "on")
        pg = tasks.new_page(self.store, "Combat"); a = self.task("Paused", page=pg)
        with self.store.change("test") as (cur, _):     # autopilot started it, then its session was stopped for usage
            cur.execute("UPDATE tasks SET started_by = 'autopilot' WHERE id = %s", (a,))
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, ended_as) "
                        "VALUES ('run-1', %s, 'work', 'qa', 'autopilot', UTC_TIMESTAMP(), UTC_TIMESTAMP(), 'usage')", (a,))
        start = lambda: self.call("GET", "/api/task?id=" + a)[1]["start"]
        self.assertEqual(start(), {"starts": True, "why": "paused for usage: it resumes as autopilot"})
        records.set_setting(self.store, "autopilot", "off")
        self.assertEqual(start(), {"starts": False, "why": "paused for usage: it resumes as autopilot, but autopilot is off in settings"})
        self.assertIsNone(runner._next(self.store, tasks.Board(self.store), 5, set()))
        records.set_setting(self.store, "autopilot", "on"); records.set_setting(self.store, "day_spend_cap", "1")
        with self.store.change("test") as (cur, _):
            cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at, ended_at, cost_usd) "
                        "VALUES ('run-2', %s, 'review', 'qa', 'autopilot', UTC_TIMESTAMP(), UTC_TIMESTAMP(), 2)", (a,))   # the store keeps UTC
        self.assertEqual(start()["starts"], False); self.assertIn("the day's spend cap is reached", start()["why"])

    def test_next_shows_only_what_the_pass_has_room_for_as_starting(self):
        """spec: page 3.16"""
        from board import runner
        records.set_setting(self.store, "autopilot", "on"); records.set_setting(self.store, "wip_limit", "2")
        pg = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, pg, "run")
        r, f = self.fix_of(pg)                                                     # r is in flight: one place is left
        one = self.task("On P1", page=pg); tasks.set_priority(self.store, one, 1)
        two = self.task("On P2", page=pg); tasks.set_priority(self.store, two, 2)
        rows = {q["task"]: q for q in self.call("GET", "/api/status")[1]["queue"]}
        self.assertEqual([(rows[i]["starts"], rows[i]["held"] or rows[i]["wip"]) for i in (f, one, two)],
                         [(True, None), (True, None), (False, "the work-in-progress limit is reached: 2 of 2 tasks are in flight")])
        records.set_setting(self.store, "seats", "1")                              # one seat: the fix takes it
        rows = {q["task"]: q for q in self.call("GET", "/api/status")[1]["queue"]}
        self.assertEqual((rows[one]["starts"], rows[one]["seat"]), (False, "no seat is free: all 1 are taken, 1 by the starts before it"))

    def test_settings_show_every_setting_and_each_roles_model(self):
        """spec: page 3.5"""
        d = self.call("GET", "/api/settings")[1]
        self.assertEqual({s["name"] for s in d["settings"]}, set(records.SETTINGS))
        about = {s["name"]: s["about"] for s in d["settings"]}
        self.assertEqual((about["seats"], about["context_warn"]), ("sessions at once", "tokens of context at which a session is told to wrap up"))
        lighting = next(r for r in d["roles"] if r["name"] == "lighting")
        self.assertEqual({k: lighting[k] for k in ("model", "model_own", "effort", "effort_own", "model_pick", "effort_pick")},
                         {"model": "claude-opus-5-5", "model_own": False, "effort": "high", "effort_own": True, "model_pick": "inherit", "effort_pick": "inherit"})
        self.assertEqual((lighting["effort_inherit"], lighting["model_inherit"]), ("high", "claude-opus-5-5"))       # what inherit gives
        self.assertEqual(self.do("settings", "seats", "2")[1]["code"], 0); self.assertEqual(records.setting(self.store, "seats"), "2")

    def test_settings_come_with_their_kinds_and_what_each_takes(self):
        """spec: page 3.17, store 7.4"""
        os.makedirs(os.environ["FAKE_GH_DIR"], exist_ok=True)
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "main-checks.json"), "w") as f: json.dump(["Core rules (.NET)", "Unity EditMode"], f)
        d = {s["name"]: s for s in self.call("GET", "/api/settings")[1]["settings"]}
        self.assertEqual({n: s["kind"] for n, s in d.items()}, {n: k[2].name for n, k in records.SETTINGS.items()})
        self.assertEqual((d["seats"]["min"], d["seats"]["max"], d["seats"]["step"], d["seats"]["word"]), (1, 8, 1, None))
        self.assertEqual((d["wip_limit"]["word"], d["day_spend_cap"]["word"], d["day_spend_cap"]["step"], d["context_warn"]["max"]), ("seats", "none", "any", None))
        self.assertEqual((d["reviewer"]["choices"], d["model"]["choices"]), (["codex", "neon"], list(records.MODELS["claude"])))
        self.assertEqual((d["codex_prices"]["parts"], d["codex_prices"]["values"]), (["input", "cached input", "output"], ["2", "0.10", "10"]))
        self.assertEqual((d["game_checks"]["choices"], d["game_checks"]["unread"]), (["Core rules (.NET)", "Unity EditMode"], None))
        self.assertEqual(d["game_checks"]["set"], ["Core rules (.NET)", "All suites (Unity EditMode and PlayMode)"])
        self.assertIn("All suites (Unity EditMode and PlayMode)", d["game_checks"]["problem"])     # no longer reported: marked, and still used
        self.assertEqual(d["game_repo"]["choices"][0], self.game); self.assertEqual(d["editor_checkout"]["choices"][-1], "none")
        self.assertEqual(d["copy_page"]["choices"], ["Docs/Reference/PoE2CopyWork.md"])
        self.assertEqual(d["design_page"]["choices"][0], "Docs/Reference/PoE2DesignWork.md"); self.assertIn("has no file", d["design_page"]["problem"])
        self.assertIsNone(d["seats"]["problem"]); self.assertEqual(d["seats"]["takes"], "a whole number from 1 to 8")
        qa = next(r for r in self.call("GET", "/api/settings")[1]["roles"] if r["name"] == "qa")
        self.assertEqual((qa["model_choices"], qa["effort_choices"]), (["inherit", *records.MODELS["claude"]], ["inherit", *records.EFFORTS]))
        bare = os.path.join(self.tmp, "bare-game"); os.makedirs(bare); subprocess.run(["git", "init", "-q", bare], check=True)
        records.set_setting(self.store, "game_repo", bare)                        # its pages can't be listed: the page is typed
        d = {s["name"]: s for s in self.call("GET", "/api/settings")[1]["settings"]}
        self.assertEqual((d["copy_page"]["choices"], d["copy_page"]["typed"]), ([], True))

    def test_a_slow_github_does_not_hold_up_settings(self):
        """spec: page 3.17, store 7.6"""
        os.makedirs(os.environ["FAKE_GH_DIR"], exist_ok=True)
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "main-checks.json"), "w") as f: json.dump(["Unity EditMode"], f)
        calls = os.path.join(self.tmp, "gh-calls")
        os.environ.update(FAKE_GH_SLEEP="1", FAKE_GH_CALLS=calls)
        self.addCleanup(os.environ.pop, "FAKE_GH_SLEEP", None); self.addCleanup(os.environ.pop, "FAKE_GH_CALLS", None)
        with mock.patch.object(page, "CHECKS_WAIT", 0.3):
            began = time.monotonic(); d = {s["name"]: s for s in self.call("GET", "/api/settings")[1]["settings"]}
            self.assertLess(time.monotonic() - began, 2.5)                          # a read takes three calls of a second each
            again = {s["name"]: s for s in self.call("GET", "/api/settings")[1]["settings"]}
        for got in (d, again):
            self.assertIn("still being read", got["game_checks"]["unread"]); self.assertIsNone(got["game_checks"]["problem"])
            self.assertEqual(got["game_checks"]["choices"], ["Core rules (.NET)", "All suites (Unity EditMode and PlayMode)"])   # the checks set now
        self.assertEqual(records.checks_at(self.game), (["Unity EditMode"], None))  # waits for the read under way
        with open(calls) as f: lists = [l for l in f if l.startswith(self.game + " pr list")]
        self.assertEqual(len(lists), 1)                                             # one read of the game's repo, not one per caller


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

    def test_george_rewords_accepts_or_refuses_a_waiting_rule_on_the_rules_screen(self):
        """spec: page 3.6"""
        from board import rules
        t = self.task(owner="lighting"); p = rules.propose(self.store, t, "Candles stay low.", "lighting", why="PoE2's candles.", code="LT30", section="Small flames")
        q = rules.propose(self.store, t, "Lanterns sway.", "lighting", why="w", code="LT32"); tasks.done(self.store, t, "Nothing to merge.")
        tab = self.browser.new_page(viewport={"width": 1280, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=rules" % self.port); tab.wait_for_selector('#main [data-proposal="%s"]' % p)
        row = tab.locator('#main [data-proposal="%s"]' % p).inner_text()
        for words in ("Candles stay low.", "lighting", "Small flames", "PoE2's candles.", t): self.assertIn(words, row)
        tab.once("dialog", lambda dg: dg.accept("Candles stay under the player's light."))
        tab.locator('#main [data-reword="%s"]' % p).click()
        tab.wait_for_function("() => !document.querySelector('#main [data-proposal=\"%s\"]')" % p)
        self.assertEqual((rules.get(self.store, p)["status"], rules.get(self.store, p)["text"]), ("in force", "Candles stay under the player's light."))
        tab.locator('#main [data-proposal="%s"] [data-cmd="rule refuse %s"]' % (q, q)).click()
        tab.wait_for_function("() => !document.querySelector('#main [data-proposal=\"%s\"]')" % q)
        self.assertEqual(rules.get(self.store, q)["status"], "dropped")

    def test_george_decides_the_rules_a_question_puts_to_him_beside_his_answer(self):
        """spec: page 3.13"""
        from board import rules
        t = self.task(owner="lighting")
        old = rules.add(self.store, "Lanterns hang still.", "lighting", why="w")
        a = rules.propose(self.store, t, "Candles stay low.", "lighting", why="PoE2's candles."); b = rules.propose(self.store, t, "Lanterns sway.", "lighting", why="w", replaces=old)
        q = questions.ask(self.store, t, TITLE, GOOD.replace("References: t-4k2m", "References: t-4k2m, %s, %s" % (a, b)), [a, b])
        item = [i for i in self.call("GET", "/api/needs")[1]["items"] if i["what"] == "question"][0]
        self.assertEqual([(p["id"], p["waiting"], p["standing"]) for p in item["proposals"]], [(a, True, "waiting for George"), (b, True, "waiting for George")])
        self.assertEqual((item["proposals"][0]["why"], item["proposals"][1]["replaces"]["id"]), ("PoE2's candles.", old))
        tab = self.browser.new_page(viewport={"width": 1280, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=needs" % self.port); tab.wait_for_selector('#main [data-put="%s"]' % a)
        self.assertIn("Candles stay low.", tab.locator('#main [data-put="%s"]' % a).inner_text())
        self.assertIn("replaces %s: Lanterns hang still." % old, tab.locator('#main [data-put="%s"]' % b).inner_text())
        tab.fill("#ans-" + q, "The candles, not the lanterns.")
        tab.check('#main [data-put="%s"] input[value=accept]' % a)
        tab.locator('#main [data-answer="%s"]' % q).click()                  # one rule still without a choice: nothing is sent
        tab.wait_for_selector(".toast >> text=Choose accept, refuse or leave waiting for %s" % b)
        self.assertEqual(self.store.one("SELECT state FROM questions WHERE id = %s", q)["state"], "open")
        tab.check('#main [data-put="%s"] input[value=refuse]' % b)
        tab.locator('#main [data-answer="%s"]' % q).click()
        tab.wait_for_function("() => !document.querySelector('#main [data-answer=\"%s\"]')" % q)
        self.assertEqual((rules.get(self.store, a)["status"], rules.get(self.store, b)["status"]), ("in force", "dropped"))
        self.assertEqual(self.store.one("SELECT answer FROM questions WHERE id = %s", q)["answer"], "The candles, not the lanterns.")
        d = self.call("GET", "/api/task?id=" + t)[1]
        self.assertEqual([p["standing"] for p in d["questions"][0]["proposals"]], ["in force", "dropped"])
        tab.goto("http://127.0.0.1:%d/#v=page:%s&t=%s" % (self.port, tasks.get(self.store, t)["page_id"], t)); tab.reload(); tab.wait_for_selector("#drawer.open h1")
        self.assertIn("now: in force", tab.locator('#drawer [data-put="%s"]' % a).inner_text())
        self.assertEqual(tab.locator("#drawer [data-put] input").count(), 0)               # answered: nothing left to choose
        c = rules.propose(self.store, t, "Braziers smoke.", "lighting", why="w")
        q2 = questions.ask(self.store, t, TITLE, GOOD.replace("References: t-4k2m", "References: t-4k2m, " + c), [c])
        tab.reload(); tab.wait_for_selector('#drawer [data-put="%s"] input' % c)            # the same choice, in the task's drawer
        tab.fill("#drawer #ans-" + q2, "Leave the braziers for now.")
        tab.check('#drawer [data-put="%s"] input[value=leave]' % c)
        tab.locator('#drawer [data-answer="%s"]' % q2).click()
        tab.wait_for_function("() => !document.querySelector('#drawer [data-answer=\"%s\"]')" % q2)
        self.assertEqual((rules.get(self.store, c)["status"], self.store.one("SELECT state FROM questions WHERE id = %s", q2)["state"]), ("proposed", "answered"))

    def test_the_costs_screen_shows_a_tasks_review_and_its_cost_with_the_reviews(self):
        """spec: page 3.11"""
        t = self.task(); self.run_task(t, [{"sh": "echo x > x.txt && git add -A && git commit -qm x && board check -- true"}, {"sh": "board done --outcome In."}])
        self.answers_clean(t)                                   # the session cost 0.42, its review 0.136
        tab = self.browser.new_page(viewport={"width": 1280, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=costs" % self.port); tab.wait_for_selector("#main h1")
        row = tab.locator("#main tr", has=tab.locator('[data-task="%s"]' % t))
        cells = [c.strip() for c in row.first.locator("td").all_inner_texts()]
        self.assertEqual(cells[1:], ["1", "1", "$0.56", "$0.14"])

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

    def wide_tree(self, open_first):
        """A root with one open child and 24 finished ones, the open child drawn leftmost or rightmost of the row. Ids
        are given in the order the tasks are made, since a parent's children are drawn in the order of their ids: with
        random ids where the open card fell changed from run to run, and so whether the view had to be fitted afresh."""
        n = [0]
        def new_id(cur, prefix, table):
            while True:
                n[0] += 1; i = prefix + "-" + "".join(store.ALPHABET[n[0] // len(store.ALPHABET) ** k % len(store.ALPHABET)] for k in (3, 2, 1, 0))
                cur.execute("SELECT 1 FROM %s WHERE id = %%s" % table, (i,))
                if not cur.fetchone(): return i
        with mock.patch.object(self.store, "new_id", new_id):
            root = self.task("A wide root")
            new = lambda title: tasks.new(self.store, title, "Body.", "qa", parent=root)
            still = new("Still open") if open_first else None
            done = [new("Done %d" % i) for i in range(24)]
            still = still or new("Still open")
        for t in done: tasks.done(self.store, t, "In.")
        return tasks.get(self.store, root)["page_id"], root, still, done

    def show_finished(self, page_id, still, done, open_first):
        tab = self.open(page_id, width=1000)
        tab.check("#showdone"); tab.locator('[data-row="%s"]' % done[-1]).wait_for()
        xs = tab.evaluate("() => Object.fromEntries(Object.entries(state.layout.pos).map(([k, p]) => [k, p.x]))")
        self.assertEqual(xs[still], (min if open_first else max)(xs[t] for t in done + [still]))
        return tab, xs

    def test_hiding_finished_work_from_a_finished_card_keeps_the_rest_in_view(self):
        """spec: page 3.7"""
        for open_first in (True, False):
            with self.subTest(open_first=open_first):
                page_id, root, still, done = self.wide_tree(open_first)
                tab, xs = self.show_finished(page_id, still, done, open_first); view = tab.locator("#canvas").bounding_box()
                far = max(done, key=xs.get)   # pan to centre the rightmost finished card
                tab.evaluate("""id => { const cv = $("#canvas"), c = state.cams[state.arg], p = state.layout.pos[id];
                    c.x = cv.clientWidth / 2 - (p.x + CARD_W / 2) * c.s; c.y = cv.clientHeight / 2 - (p.y + CARD_H / 2) * c.s; camera(); }""", far)
                self.assertTrue(self.inside(tab, '[data-row="%s"]' % far, view))
                tab.uncheck("#showdone"); tab.locator('[data-row="%s"]' % far).wait_for(state="detached")
                self.assertTrue(any(self.inside(tab, '[data-row="%s"]' % t, view) for t in (root, still)))

    def test_a_card_half_out_of_view_never_holds_the_view_when_finished_work_is_hidden(self):
        """spec: page 3.7"""
        for open_first in (True, False):
            with self.subTest(open_first=open_first):
                page_id, root, still, done = self.wide_tree(open_first)
                tab, _ = self.show_finished(page_id, still, done, open_first); view = tab.locator("#canvas").bounding_box()
                tab.evaluate("""id => { const cv = $("#canvas"), c = state.cams[state.arg], p = state.layout.pos[id];   // the open card half off the left
                    c.x = -(p.x + CARD_W / 2) * c.s; c.y = cv.clientHeight / 2 - (p.y + CARD_H / 2) * c.s; camera(); }""", still)
                self.assertFalse(self.inside(tab, '[data-row="%s"]' % still, view))
                tab.uncheck("#showdone"); tab.locator('[data-row="%s"]' % done[-1]).wait_for(state="detached")
                self.assertTrue(any(self.inside(tab, '[data-row="%s"]' % t, view) for t in (root, still)))

    def test_a_task_closed_not_done_is_drawn_finished_as_the_fold_counts_it(self):
        """spec: page 3.7"""
        root = self.task("A reviewed task"); page_id = tasks.get(self.store, root)["page_id"]
        tasks.new(self.store, "Still open", "Body.", "qa", parent=root)
        fix = tasks.new(self.store, "A fix", "Body.", "qa", parent=root); tasks.done(self.store, fix, landing.NOT_DONE + "merged before it was finished.")
        with self.store.change("test.origin", fix) as (cur, _): cur.execute("UPDATE tasks SET origin = 'review' WHERE id = %s", (fix,))
        tab = self.open(page_id); self.assertEqual(tab.locator('[data-unfold="%s"]' % root).inner_text(), "+1 finished")
        tab.check("#showdone"); tab.locator('[data-row="%s"]' % fix).wait_for()
        self.assertIn("Closed, not done", tab.locator('[data-row="%s"]' % fix).inner_text())
        self.assertEqual(tab.evaluate("id => linkOf(state.layout.pos[id].n)", fix), "finished")

    def graph(self, tab):
        """The drawn graph in the stage's own units: each card's box, and each line's ends and class."""
        return tab.evaluate("""() => ({
            cards: Object.fromEntries([...document.querySelectorAll('#stage [data-row]')].map(e => [e.dataset.row, {x: e.offsetLeft, y: e.offsetTop, w: e.offsetWidth, h: e.offsetHeight}])),
            lines: [...document.querySelectorAll('#stage svg > path.ln')].map(p => { const v = p.getAttribute('d').match(/-?[\\d.]+/g).map(Number);
                const wait = p.classList.contains('wait');
                return {wait: wait, chain: !wait && p.hasAttribute('marker-end'), a: v.slice(0, 2), b: v.slice(-2)}; })})""")

    def branch_and_split(self):
        """A root with a two-line title, three needs, a fold and an open child; under it a branch whose task was split
        twice (the steps chain on one row, hung from the task they were split from), with a child of its own, and a second branch that waits on that child."""
        root = self.task("A root whose title is long enough to take two lines on its card"); page_id = tasks.get(self.store, root)["page_id"]
        tasks.set_needs(self.store, root, ["editor", "batch-unity", "saves"])
        new = lambda title, parent: tasks.new(self.store, title, "Body.", "qa", parent=parent)
        a = new("Branch", root); s1 = new("Its first step", a); s2 = new("Its second step", s1); c = new("Branch's child", a)
        b = new("Waits on the child", root); tasks.done(self.store, new("Finished", root), "In.")
        with self.store.change("test") as (cur, _):
            cur.execute("UPDATE tasks SET origin = 'split', split_why = 'Size.', split_checked = 'Tests.' WHERE id IN (%s, %s)", (s1, s2))
        tasks.add_wait(self.store, b, c)
        return page_id, root, a, s1, s2, c, b

    def test_the_graph_hangs_each_child_below_its_parent_and_a_splits_steps_in_one_chain(self):
        """spec: page 3.1"""
        page_id, root, a, s1, s2, c, b = self.branch_and_split()
        g = self.graph(self.open(page_id)); k = g["cards"]
        self.assertGreater(k[root]["h"], 116)                                   # the fixture's root is taller than a card's least height
        for parent, child in ((root, a), (root, b), (a, c), (a, s1)): self.assertGreater(k[child]["y"], k[parent]["y"] + k[parent]["h"])
        rows = {}                                                               # each row starts 72 px below the tallest card of the row above
        for r in k.values(): rows.setdefault(r["y"], []).append(r)
        tops = sorted(rows); self.assertEqual(len(tops), 3)
        for above, below in zip(tops, tops[1:]): self.assertAlmostEqual(below, above + max(r["h"] for r in rows[above]) + 72, delta=1)
        self.assertEqual(k[s1]["y"], k[s2]["y"]); self.assertGreater(k[s1]["y"], k[a]["y"] + k[a]["h"]); self.assertLess(k[s1]["x"], k[s2]["x"])
        near = lambda p, q: abs(p[0] - q[0]) <= 1 and abs(p[1] - q[1]) <= 1
        def at(pt, edge):                                                       # the card whose edge the point is on
            for t, r in k.items():
                if edge in ("top", "bottom") and near(pt, (r["x"] + r["w"] / 2, r["y"] + (r["h"] if edge == "bottom" else 0))): return t
                if edge in ("left", "right") and abs(pt[0] - (r["x"] + r["w"] if edge == "right" else r["x"] - 6)) <= 1 and r["y"] < pt[1] < r["y"] + r["h"]: return t
        tree = {(at(l["a"], "bottom"), at(l["b"], "top")) for l in g["lines"] if not l["chain"] and not l["wait"]}
        chain = {(at(l["a"], "right"), at(l["b"], "left")) for l in g["lines"] if l["chain"]}
        self.assertEqual(tree, {(root, a), (root, b), (a, c), (a, s1)})                  # every connector meets its two cards' edges
        self.assertEqual(chain, {(s1, s2)})
        self.assertFalse([l for l in g["lines"] if l["wait"]])        # waits are drawn only for the selected task

    def test_selecting_a_task_marks_what_it_waits_on_and_what_waits_on_it(self):
        """spec: page 3.1"""
        page_id, root, a, s1, s2, c, b = self.branch_and_split()
        tab = self.open(page_id); centre = lambda r: (r["x"] + r["w"] / 2, r["y"] + r["h"] / 2)
        for sel, other, mark, words in ((b, c, "waits-on", "it waits on this"), (c, b, "waited-by", "waits on it")):
            tab.evaluate("t => { location.hash = 'v=page:%s&t=' + t; }" % page_id, sel); tab.wait_for_selector('[data-row="%s"].sel' % sel)
            self.assertEqual(tab.locator("#stage ." + mark).evaluate_all("es => es.map(e => e.dataset.row)"), [other])
            self.assertEqual(tab.locator('#stage [data-row="%s"] .wmark' % other).inner_text(), words)
            g = self.graph(tab); waits = [l for l in g["lines"] if l["wait"]]
            self.assertEqual(len(waits), 1)                                     # drawn from the waiting task to the one it waits on
            for pt, want in ((waits[0]["a"], centre(g["cards"][b])), (waits[0]["b"], centre(g["cards"][c]))):
                self.assertAlmostEqual(pt[0], want[0], delta=1); self.assertAlmostEqual(pt[1], want[1], delta=1)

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

    def test_the_drawer_shows_a_tasks_needs_as_a_choice_that_runs_board_needs(self):
        """spec: page 3.10"""
        t = self.task("Editor trial"); page_id = tasks.get(self.store, t)["page_id"]
        tab = self.open(page_id); tab.click('[data-row="%s"]' % t); tab.wait_for_selector("#drawer.open h1")
        box = lambda n: '#drawer [data-needs="%s"][value="%s"]' % (t, n)
        self.assertEqual(tab.eval_on_selector_all("#drawer [data-needs]", "es => es.map(e => e.value)"), ["editor", "batch-unity", "catalog", "saves", "packages"])
        self.assertEqual(tab.eval_on_selector_all("#drawer .needset label", "es => es.map(e => e.title)"),       # each need says what it holds
                         ["the open Unity Editor", "a batch Unity run", "the content catalog", "the save format", "the package list"])
        tab.check(box("editor")); tab.wait_for_selector(box("editor") + ":checked", state="attached"); tab.wait_for_selector(".toast >> text=now needs editor.")
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), ["editor"])
        tab.check(box("saves")); tab.wait_for_selector(".toast >> text=now needs editor, saves.")
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), ["editor", "saves"])
        tab.uncheck(box("editor")); tab.uncheck(box("saves")); tab.wait_for_selector(".toast >> text=now needs nothing.")
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), [])
        with self.store.change("test") as (cur, _):          # open again after a run, as a stop leaves it
            cur.execute("UPDATE tasks SET started_by = 'george', branch = %s WHERE id = %s", ("task/" + t, t))
        tab.reload(); tab.wait_for_selector("#drawer.open h1")
        self.assertTrue(tab.eval_on_selector_all("#drawer [data-needs]", "es => es.every(e => e.disabled)"))
        with self.store.change("test") as (cur, _): cur.execute("UPDATE tasks SET status = 'running' WHERE id = %s", (t,))
        tab.reload(); tab.wait_for_selector("#drawer.open h1")
        self.assertTrue(tab.eval_on_selector_all("#drawer [data-needs]", "es => es.every(e => e.disabled)"))
        b = self.task("Tidy the qa skill", repo="board")
        tab.goto("http://127.0.0.1:%d/#v=page:%s&t=%s" % (self.port, tasks.get(self.store, b)["page_id"], b)); tab.reload(); tab.wait_for_selector("#drawer.open h1")
        off = tab.eval_on_selector_all('#drawer [data-needs="%s"]' % b, "es => es.filter(e => e.disabled).map(e => e.value)")
        self.assertEqual(off, ["editor", "batch-unity"])

    def test_quick_changes_to_a_tasks_needs_are_saved_in_order_and_the_last_choice_lands(self):
        """spec: page 3.10"""
        t = self.task("Editor trial"); tasks.set_needs(self.store, t, ["editor", "saves"]); page_id = tasks.get(self.store, t)["page_id"]
        tab = self.open(page_id); tab.click('[data-row="%s"]' % t); tab.wait_for_selector("#drawer.open h1")
        box = lambda n: '#drawer [data-needs="%s"][value="%s"]' % (t, n)
        sent, held = [], []
        def hold_first(route):                     # the first save is kept on its way, so a second sent beside it would land first
            argv = json.loads(route.request.post_data)["argv"]
            if argv[0] != "needs": return route.continue_()
            sent.append(argv[2:])
            if len(sent) == 1: held.append(route)
            else: route.continue_()
        tab.route("**/api/do", hold_first)
        tab.uncheck(box("editor")); tab.uncheck(box("saves"))
        tab.wait_for_timeout(500)
        self.assertEqual(sent, [["saves"]])        # the second choice waits for the first
        held[0].continue_(); tab.wait_for_selector(".toast >> text=now needs nothing.")
        self.assertEqual(sent, [["saves"], ["none"]])
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), [])
        self.assertEqual(tab.eval_on_selector_all("#drawer [data-needs]:checked", "es => es.length"), 0)

    def test_a_needs_choice_refused_because_the_task_started_shows_what_was_saved(self):
        """spec: page 3.10"""
        t = self.task("Editor trial"); page_id = tasks.get(self.store, t)["page_id"]
        tab = self.open(page_id); tab.click('[data-row="%s"]' % t); tab.wait_for_selector("#drawer.open h1")
        box = '#drawer [data-needs="%s"][value="editor"]' % t
        def start_first(route):                    # it starts from another terminal before the drawer's save lands
            if json.loads(route.request.post_data)["argv"][0] == "needs":
                with self.store.change("test") as (cur, _):
                    cur.execute("UPDATE tasks SET status = 'running', started_by = 'george', branch = %s WHERE id = %s", ("task/" + t, t))
            route.continue_()
        tab.route("**/api/do", start_first)
        tab.check(box); tab.wait_for_selector(".toast.bad >> text=only a task that has never started")
        tab.wait_for_selector(box + ":disabled", state="attached")
        self.assertEqual(tasks.needs_of(tasks.get(self.store, t)), [])
        self.assertFalse(tab.eval_on_selector(box, "e => e.checked"))
        tab.wait_for_timeout(1500)                 # and a poll after it keeps it so
        self.assertFalse(tab.eval_on_selector(box, "e => e.checked"))

    def test_a_search_goes_to_the_task_on_its_page_and_shows_it(self):
        """spec: page 3.8"""
        here = self.task("Monsters D3b"); page_id = tasks.get(self.store, here)["page_id"]
        other = tasks.new_page(self.store, "Engine clean-up"); top = tasks.new(self.store, "Engine work", "Body.", "qa", page=other)
        tasks.new(self.store, "Still open", "Body.", "qa", parent=top)
        wide = [tasks.new(self.store, "Wide %d" % i, "Body.", "qa", page=other) for i in range(12)]
        for t in wide: tasks.new(self.store, "Under " + t, "Body.", "qa", parent=t)
        found = tasks.new(self.store, "Bake the crypt navmesh", "Body.", "qa", parent=wide[-1]); tasks.done(self.store, found, "In.")
        tab = self.open(page_id, width=1400)
        tab.keyboard.press("/"); self.assertEqual(tab.evaluate("document.activeElement.id"), "search")
        tab.keyboard.type("crypt navmesh"); tab.wait_for_selector('#results [data-hit="0"]')
        self.assertIn("Engine clean-up", tab.inner_text("#results"))
        tab.keyboard.press("Enter"); tab.wait_for_selector("#drawer.open h1")
        self.assertEqual(tab.inner_text("#drawer h1"), "Bake the crypt navmesh")
        self.assertIn("page:" + other, tab.evaluate("decodeURIComponent(location.hash)"))
        card = '[data-row="%s"]' % found; tab.wait_for_selector(card)                        # its fold was opened
        view = tab.locator("#canvas").bounding_box(); drawer = tab.locator("#drawer").bounding_box()
        view = dict(view, width=drawer["x"] - view["x"])                                     # in the part the drawer leaves
        self.assertTrue(self.inside(tab, card, view))
        self.assertGreaterEqual(tab.evaluate("state.cams[state.arg].s"), 1)
        tab.keyboard.press("Control+k"); tab.keyboard.type("nothing like it"); tab.wait_for_selector("#results .say")
        self.assertIn("No task matches", tab.inner_text("#results"))

    def test_a_search_answer_that_comes_late_never_opens_the_list_over_the_page(self):
        """spec: page 3.8"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        tasks.new(self.store, "Bake the crypt navmesh", "Body.", "qa", parent=root)
        tab = self.open(page_id); results = lambda: tab.evaluate("$('#results').hidden")
        hold = """() => { const f = window.fetch; window.held = [];           // hold the next search's answer
            window.fetch = (u, o) => { const r = f(u, o); if (!String(u).startsWith("/api/search") || window.fetch.done) return r;
                window.fetch.done = true; return new Promise(ok => window.held.push(() => ok(r))); }; }"""
        tab.focus("#search"); tab.evaluate(hold); tab.keyboard.type("crypt")
        tab.wait_for_function("() => window.held.length === 1")
        tab.keyboard.press("Tab"); tab.evaluate("window.held[0]()")                          # left the box before it came
        tab.wait_for_function("() => finder.q === 'crypt'"); self.assertTrue(results())
        tab.focus("#search"); self.assertFalse(results())                                    # coming back shows it
        tab.evaluate("window.fetch.done = false"); tab.keyboard.type(" navmesh")
        tab.wait_for_function("() => window.held.length === 2")
        tab.click('#results [data-hit="0"]'); tab.wait_for_selector("#drawer.open h1")      # went to a result before it came
        tab.evaluate("window.held[1]()"); tab.wait_for_timeout(300)
        self.assertTrue(results()); self.assertEqual((tab.input_value("#search"), tab.evaluate("finder.q")), ("", ""))

    def test_control_k_in_the_search_box_selects_what_is_typed_for_a_new_search(self):
        """spec: page 3.8"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        tab = self.open(page_id); tab.keyboard.press("Control+k"); tab.keyboard.type("crypt")
        tab.keyboard.press("Control+k")
        self.assertEqual(tab.evaluate("[document.activeElement.id, $('#search').selectionStart, $('#search').selectionEnd]"), ["search", 0, 5])

    def test_the_filter_brings_a_single_tasks_match_into_view_with_the_trees(self):
        """spec: page 3.9"""
        root = self.task("A wide root"); page_id = tasks.get(self.store, root)["page_id"]
        kids = [tasks.new(self.store, "Step %d" % i, "Body.", "qa", parent=root) for i in range(30)]
        tasks.new(self.store, "The tree's crypt", "Body.", "qa", parent=kids[3])
        lone = tasks.new(self.store, "A single crypt", "Body.", "qa", page=page_id)
        tab = self.open(page_id, width=1000); card = '[data-row="%s"]' % lone
        self.assertFalse(self.inside(tab, card, {"x": 0, "y": 0, "width": 1000, "height": 900}))
        tab.fill("#filter", "crypt"); tab.wait_for_timeout(600)
        self.assertTrue(self.inside(tab, card, {"x": 0, "y": 0, "width": 1000, "height": 900}))

    def test_the_filter_brings_its_matches_into_view_and_says_when_none_does(self):
        """spec: page 3.9"""
        root = self.task("A wide root"); page_id = tasks.get(self.store, root)["page_id"]
        kids = [tasks.new(self.store, "Step %d" % i, "Body.", "qa", parent=root) for i in range(30)]
        with self.store.change("test.order") as (cur, _):                                     # drawn in the order they were made
            for i, k in enumerate(kids): cur.execute("UPDATE tasks SET created_at = TIMESTAMPADD(SECOND, %s, created_at) WHERE id = %s", (i, k))
        far = tasks.new(self.store, "The far crypt", "Body.", "qa", parent=kids[-1]); near = tasks.new(self.store, "The near crypt", "Body.", "qa", parent=kids[0])
        tab = self.open(page_id, width=1000); card = '[data-row="%s"]' % far
        seen = lambda sel: self.inside(tab, sel, tab.locator("#canvas").bounding_box())         # the view as it is now: a move may scroll it
        self.assertFalse(seen(card))
        tab.fill("#filter", "far crypt"); tab.wait_for_timeout(600); self.assertEqual(tab.inner_text("#hits"), "1 match")
        self.assertTrue(seen(card)); self.assertIn("hit", tab.get_attribute(card, "class"))
        tab.fill("#filter", "crypt"); tab.wait_for_timeout(600)                              # too far apart to show both readable: the first
        self.assertTrue(tab.inner_text("#hits").startswith("1 of 2")); self.assertTrue(seen('[data-row="%s"]' % near))
        tab.press("#filter", "Enter"); self.assertTrue(tab.inner_text("#hits").startswith("2 of 2"))
        self.assertIn(" at", tab.get_attribute(card, "class")); self.assertTrue(seen(card))
        tab.press("#filter", "Enter"); self.assertTrue(tab.inner_text("#hits").startswith("1 of 2")); self.assertTrue(seen('[data-row="%s"]' % near))
        tab.fill("#filter", "nothing like it"); tab.wait_for_selector("#hits.none")
        self.assertIn("No task on this page matches", tab.inner_text("#hits"))
        tab.click("[data-searchall]"); tab.wait_for_selector("#results .say")
        self.assertEqual(tab.input_value("#search"), "nothing like it")

    def test_the_page_comes_back_after_a_failed_refresh(self):
        """spec: page 3.1"""
        root = self.task("Monsters D3b"); page_id = tasks.get(self.store, root)["page_id"]
        tab = self.open(page_id)
        tab.route("**/api/pages", lambda r: r.abort()); tab.evaluate("refresh(false)"); tab.wait_for_selector("text=The board is not reachable")
        tab.unroute("**/api/pages"); tab.evaluate("refresh(false)"); tab.wait_for_selector('[data-row="%s"]' % root)

    def test_a_click_on_run_sets_a_pages_standing_orders_and_each_task_says_why_it_starts(self):
        """spec: page 3.14, 3.15"""
        records.set_setting(self.store, "autopilot", "on")
        pg = tasks.new_page(self.store, "Combat"); a = self.task("Plain", page=pg); q = self.task("Picked", page=pg); tasks.enqueue(self.store, q)
        tab = self.open(pg); sw = '#main [data-orders="%s"] button' % pg
        self.assertEqual(tab.eval_on_selector_all(sw, "es => es.map(e => e.textContent + ':' + e.getAttribute('aria-pressed'))"),
                         ["Off:true", "Run:false", "Copy:false", "Design:false"])
        self.assertIn("not eligible: standing orders are off on page Combat", tab.locator('[data-row="%s"] .start' % a).inner_text())
        tab.click(sw + "[value=run]"); tab.wait_for_selector(sw + "[value=run][aria-pressed=true]")
        self.assertEqual(tasks.get_page(self.store, pg)["orders"], "run")
        self.assertEqual(tab.eval_on_selector_all(sw + "[aria-pressed=true]", "es => es.length"), 1)
        self.assertEqual(tab.locator('[data-row="%s"] .start' % a).inner_text(), "\u21bbit starts by standing orders run on page Combat")
        self.assertEqual(tab.locator('[data-row="%s"] .start' % q).inner_text(), "\u21bbGeorge queued it")
        tab.click('[data-row="%s"]' % a); tab.wait_for_selector("#drawer.open h1")              # the task's panel: run, read from above
        dsw = '#drawer [data-orders="%s"]' % a
        self.assertEqual(tab.locator(dsw + " button[aria-pressed=true]").inner_text(), "Run \u2191")
        self.assertIn("inh", tab.locator(dsw + " button[aria-pressed=true]").get_attribute("class"))
        self.assertIn("from above: on page Combat", tab.locator(dsw).inner_text())
        self.assertEqual(tab.locator("#drawer #startwhy").inner_text(), "it starts by standing orders run on page Combat")
        tab.click(dsw + " button[value=off]"); tab.wait_for_selector(dsw + " button[value=off][aria-pressed=true]:not(.inh)")
        self.assertEqual(tasks.get(self.store, a)["orders"], "off")
        tab.wait_for_selector("#drawer #startwhy >> text=standing orders are off on its own tree")
        tab.click(dsw + " [data-cmd$=inherit]"); tab.wait_for_selector(dsw + " button[value=run].inh")
        self.assertIsNone(tasks.get(self.store, a)["orders"])

    def test_the_next_view_lists_tasks_in_the_order_the_pass_starts_them(self):
        """spec: page 3.16"""
        records.set_setting(self.store, "autopilot", "on"); records.set_setting(self.store, "wip_limit", "5")
        pg = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, pg, "run")
        x = self.task("Later line", page=pg); tasks.set_priority(self.store, x, 2)
        z = self.task("Orders on P1", page=pg); tasks.set_priority(self.store, z, 1)
        y = self.task("Picked on P1", page=pg); tasks.set_priority(self.store, y, 1); tasks.enqueue(self.store, y)
        r, f = self.fix_of(pg)
        tab = self.browser.new_page(viewport={"width": 1280, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=running" % self.port); tab.click('#nav [data-go="next"]'); tab.wait_for_selector("#next [data-next]")
        self.assertEqual(tab.eval_on_selector_all("#next [data-next]", "es => es.map(e => e.dataset.next)"), [f, y, z, x])
        self.assertEqual(tab.eval_on_selector_all("#next [data-next] td:nth-child(4)", "es => es.map(e => e.textContent)"),
                         ["fixes " + r, "George queued it", "standing orders run", "standing orders run"])

    def test_the_drawer_shows_the_whole_of_why_a_task_waits(self):
        """spec: page 3.15"""
        records.set_setting(self.store, "autopilot", "off")
        pg = tasks.new_page(self.store, "The long page of the combat work that holds every hit, stun, ailment, block and evasion check of the game, "
                            "each of its ledgers and readings, and the zone checks and the benches each of them is measured by"); tasks.set_orders(self.store, pg, "run")
        a = self.task("Plain", page=pg); tab = self.open(pg)
        tab.click('[data-row="%s"]' % a); tab.wait_for_selector("#drawer.open #startwhy")
        self.assertTrue(tab.locator("#drawer #startwhy").inner_text().endswith("but autopilot is off in settings"))
        self.assertTrue(tab.eval_on_selector("#drawer #startwhy", "e => e.scrollHeight <= e.clientHeight + 1 && e.clientHeight > 2 * parseFloat(getComputedStyle(e).lineHeight)"))

    def test_the_next_view_shows_as_starting_what_the_pass_then_starts(self):
        """spec: page 3.16"""
        from board import locks, runner
        records.set_setting(self.store, "autopilot", "on"); records.set_setting(self.store, "seats", "4"); records.set_setting(self.store, "wip_limit", "2")
        pg = tasks.new_page(self.store, "Combat"); tasks.set_orders(self.store, pg, "run")
        r, f = self.fix_of(pg)                                                     # r in review is in flight: the fix and one more go
        x = self.task("Later line", page=pg); tasks.set_priority(self.store, x, 2)
        z = self.task("Orders on P1", page=pg); tasks.set_priority(self.store, z, 1)
        y = self.task("Picked on P1", page=pg); tasks.set_priority(self.store, y, 1); tasks.enqueue(self.store, y)
        launched, held = [], []
        def launch(tid, by, queued=None, orders=False):                            # a runner that holds its seat and claims its task, as a real one does
            launched.append(tid); held.extend([locks.take(locks.task(tid), task=tid), locks.take_seat(4, task=tid)])
            with self.store.change("test.claim", tid) as (cur, _):
                cur.execute("UPDATE tasks SET status = 'running', started_by = %s WHERE id = %s", (by, tid))
                cur.execute("INSERT INTO runs (id, task_id, kind, role, started_by, started_at) VALUES (%s, %s, 'work', 'qa', %s, NOW())", ("run-" + tid, tid, by))
            return ["started %s" % tid], None
        self.addCleanup(lambda: [l.release() for l in held if l])
        tab = self.browser.new_page(viewport={"width": 1280, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=next" % self.port); tab.wait_for_selector("#next [data-next]")
        rows = tab.eval_on_selector_all("#next [data-next]", "es => es.map(e => [e.dataset.next, e.querySelector('td:last-child').textContent])")
        self.assertEqual([i for i, _ in rows], [f, y, z, x])
        with mock.patch.object(runner, "launch", launch), mock.patch.dict(os.environ, {"BOARD_STARTS": "unit"}):
            did = runner.dispatch(self.store)
        self.assertEqual([d["task"] for d in did], launched)
        self.assertEqual([i for i, over in rows if not over], launched)
        self.assertEqual(launched, [f, y])
        self.assertEqual(dict(rows)[z], "the work-in-progress limit is reached: 2 of 2 tasks are in flight")

    def test_the_costs_view_groups_the_sessions_sizes_by_role_and_kind_of_task(self):
        """spec: page 3.12"""
        t = self.task(); self.run_task(t, [{"context": 160000}, {"sh": "board done --outcome In."}])
        sizes = self.call("GET", "/api/costs")[1]["sizes"]
        self.assertEqual(([(g["name"], g["runs"], g["warned"]) for g in sizes["roles"]], [g["name"] for g in sizes["kinds"]]), ([("qa", 1, 1)], ["new work"]))
        tab = self.browser.new_page(); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=costs" % self.port); tab.wait_for_selector("text=Sizes by kind of task")
        text = tab.inner_text("#main").lower()                                  # headings are upper-cased by the style
        for words in ("context_warn 150,000", "sizes by role", "reached the warning", "new work", "160,000", "100%", "done 1"):
            self.assertIn(words, text)

    def test_the_settings_screen_offers_only_what_each_setting_takes(self):
        """spec: page 3.17, 3.5"""
        os.makedirs(os.environ["FAKE_GH_DIR"], exist_ok=True)
        with open(os.path.join(os.environ["FAKE_GH_DIR"], "main-checks.json"), "w") as f:
            json.dump(["Core rules (.NET)", "All suites (Unity EditMode and PlayMode)", "Unity EditMode"], f)
        tab = self.browser.new_page(viewport={"width": 1400, "height": 900}); self.addCleanup(tab.close)
        tab.goto("http://127.0.0.1:%d/#v=settings" % self.port); tab.wait_for_selector('#main [data-pick="reviewer"]')
        opts = lambda sel: tab.eval_on_selector_all(sel + " option", "es => es.map(e => e.value)")
        self.assertEqual(opts('select[data-pick="reviewer"]'), ["codex", "neon"])
        self.assertEqual(opts('select[data-pick="model"]'), list(records.MODELS["claude"]))
        self.assertEqual(opts('select[data-pick="effort"]'), list(records.EFFORTS))
        self.assertEqual(opts('select[data-pick="model.qa"]'), ["inherit", *records.MODELS["claude"]])
        self.assertEqual(tab.eval_on_selector('select[data-pick="effort.lighting"]', "e => e.value + ' ' + e.selectedOptions[0].text"), "inherit inherit (high, the role's default)")
        self.assertEqual(tab.eval_on_selector('select[data-pick="effort.qa"]', "e => e.selectedOptions[0].text"), "inherit (medium)")
        self.assertEqual(opts('select[data-pick="copy_page"]'), ["Docs/Reference/PoE2CopyWork.md"])
        self.assertEqual(opts('select[data-pick="game_repo"]')[0], self.game); self.assertEqual(opts('select[data-pick="editor_checkout"]')[-1], "none")
        seats = tab.locator('#main input[data-setting="seats"]')
        self.assertEqual((seats.get_attribute("type"), seats.get_attribute("min"), seats.get_attribute("max")), ("number", "1", "8"))
        self.assertTrue(tab.eval_on_selector('[data-word="wip_limit"]', "e => e.type === 'checkbox' && e.checked"))
        self.assertTrue(tab.eval_on_selector('input[data-setting="wip_limit"]', "e => e.type === 'number' && e.disabled"))
        self.assertEqual(tab.eval_on_selector_all('[data-price="codex_prices"]', "es => es.map(e => e.type + ' ' + e.value)"), ["number 2", "number 0.10", "number 10"])
        self.assertEqual(tab.eval_on_selector_all('[data-check="game_checks"]', "es => es.map(e => e.type + (e.checked ? ' on ' : ' off ') + e.value)"),
                         ["checkbox on All suites (Unity EditMode and PlayMode)", "checkbox on Core rules (.NET)", "checkbox off Unity EditMode"])
        typed = tab.eval_on_selector_all("#main input:not([type]), #main input[type=text], #main textarea", "es => es.filter(e => !e.closest('details.other')).map(e => e.dataset.setting)")
        self.assertEqual(sorted(typed), ["game_generate", "ledgers"])                     # only these are typed
        self.assertEqual(tab.eval_on_selector_all("details.other input", "es => es.map(e => e.dataset.setting)"), ["copy_page", "design_page"])   # a page outside the list
        def change(do, said):                         # a change, its toast, and the screen drawn again after it
            tab.eval_on_selector("#main h1", "e => e.dataset.old = '1'"); do()
            tab.wait_for_selector(".toast >> text=" + said); tab.wait_for_function("() => !document.querySelector('#main h1').dataset.old")
        change(lambda: tab.select_option('select[data-pick="reviewer"]', "neon"), "reviewer = neon")
        self.assertEqual(records.setting(self.store, "reviewer"), "neon")
        change(lambda: tab.select_option('select[data-pick="model.qa"]', "claude-sonnet-5-5"), "model.qa = claude-sonnet-5-5")
        tab.uncheck('[data-check="game_checks"][value="Core rules (.NET)"]'); tab.check('[data-check="game_checks"][value="Unity EditMode"]')
        change(lambda: tab.click('[data-save="game_checks"]'), "game_checks = All suites")
        self.assertEqual(records.setting(self.store, "game_checks"), "All suites (Unity EditMode and PlayMode), Unity EditMode")
        tab.fill('[data-price="neon_prices"] >> nth=2', "12.5"); change(lambda: tab.click('[data-save="neon_prices"]'), "neon_prices = 3 0.15 12.5")
        tab.uncheck('[data-word="wip_limit"]'); tab.fill('input[data-setting="wip_limit"]', "6"); change(lambda: tab.click('[data-save="wip_limit"]'), "wip_limit = 6")
        tab.fill('input[data-setting="seats"]', "99")       # refused: the board's words, and the value held stays
        change(lambda: tab.click('[data-save="seats"]'), "It takes a whole number from 1 to 8.")
        self.assertEqual(records.setting(self.store, "seats"), "3"); tab.wait_for_selector(".toast.bad >> text=It takes a whole number from 1 to 8.")
        tab.wait_for_function("() => document.querySelector('input[data-setting=\"seats\"]').value === '3'")
        from tests.support import put_setting
        put_setting(self.store, "model", "claude-opus-4"); tab.reload(); tab.wait_for_selector('#main [data-pick="model"]')
        self.assertEqual(tab.eval_on_selector('select[data-pick="model"]', "e => e.value"), "claude-opus-4")      # held, used, and marked not valid
        self.assertIn("Not valid: 'claude-opus-4' is not a value model can take", tab.locator('#main tr[data-row-setting="model"]').inner_text())
