"""Test support: one throwaway Dolt server for the test run, and a fresh database for each test."""
import atexit, json, os, shutil, socket, subprocess, tempfile, time, unittest

import pymysql

from board.store import Store

HERE = os.path.dirname(os.path.abspath(__file__))
_server = None


def _free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def server():
    global _server
    if _server is None:
        d = tempfile.mkdtemp(prefix="board-test-")
        port = _free_port()
        env = dict(os.environ, HOME=d, DOLT_ROOT_PATH=d)            # its own Dolt settings, never George's
        subprocess.run(["dolt", "config", "--global", "--add", "user.name", "board tests"], env=env, check=True, capture_output=True)
        subprocess.run(["dolt", "config", "--global", "--add", "user.email", "tests@board"], env=env, check=True, capture_output=True)
        proc = subprocess.Popen(["dolt", "sql-server", "-H", "127.0.0.1", "-P", str(port), "--data-dir", d, "-l", "error"],
                                env=env, cwd=d, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        def stop():
            proc.terminate()
            try: proc.wait(10)
            except subprocess.TimeoutExpired: proc.kill()
            shutil.rmtree(d, ignore_errors=True)
        atexit.register(stop)
        for _ in range(100):
            try: pymysql.connect(host="127.0.0.1", port=port, user="root").close(); break
            except pymysql.err.OperationalError: time.sleep(0.1)
        else: raise RuntimeError("the test Dolt server did not start")
        _server = {"port": port, "n": 0}
    return _server


class StoreCase(unittest.TestCase):
    """A test with its own empty store, as `self.store`."""

    def setUp(self):
        s = server(); s["n"] += 1
        name = "t%d_%d" % (os.getpid(), s["n"])
        c = pymysql.connect(host="127.0.0.1", port=s["port"], user="root", autocommit=True)
        c.cursor().execute("CREATE DATABASE " + name); c.close()
        self.store = Store(host="127.0.0.1", port=s["port"], database=name)
        self.store.create_schema()
        self.addCleanup(self.store.close)
        for k in ("BOARD_RUN", "BOARD_TASK", "BOARD_ACTOR"):
            os.environ.pop(k, None)
        gh = os.environ.get("BOARD_GH"); os.environ.setdefault("BOARD_GH", os.path.join(HERE, "fake_gh.py"))     # never GitHub itself
        self.addCleanup(lambda: os.environ.pop("BOARD_GH", None) if gh is None else os.environ.update(BOARD_GH=gh))
        state = tempfile.mkdtemp(prefix="board-state-"); self.addCleanup(shutil.rmtree, state, True)
        was = os.environ.get("BOARD_STATE"); os.environ["BOARD_STATE"] = state      # its locks never George's
        self.addCleanup(lambda: os.environ.pop("BOARD_STATE", None) if was is None else os.environ.update(BOARD_STATE=was))


def put_setting(store, name, value):
    """Write a setting as it is, unchecked, as a value that was valid once and no longer is would be held."""
    with store.change("test.setting") as (cur, _):
        cur.execute("REPLACE INTO settings (name, value, changed_at) VALUES (%s, %s, NOW())", (name, value))


def sh(cwd, command):
    return subprocess.run(command, shell=True, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class RunnerCase(StoreCase):
    """A test with its own store, its own small 'game' repo with a GitHub stand-in, and stand-ins for Claude Code
    and gh. Nothing touches George's board, his game or his Claude login."""

    def setUp(self):
        super().setUp()
        from board import records, tasks
        self.tmp = tempfile.mkdtemp(prefix="board-run-"); self.addCleanup(shutil.rmtree, self.tmp, True)
        before = dict(os.environ)
        def restore(): os.environ.clear(); os.environ.update(before)
        self.addCleanup(restore)
        self.steps_file = os.path.join(self.tmp, "steps.json")
        os.environ.update(BOARD_STATE=os.path.join(self.tmp, "state"), BOARD_CLAUDE=os.path.join(HERE, "fake_claude.py"),
                          BOARD_GH=os.path.join(HERE, "fake_gh.py"), FAKE_GH_DIR=os.path.join(self.tmp, "gh"), FAKE_GH_ORIGIN=os.path.join(self.tmp, "origin.git"),
                          FAKE_CLAUDE_STEPS=self.steps_file, CLAUDE_CONFIG_DIR=os.path.join(self.tmp, "claude"), BOARD_HOST=self.store.host, BOARD_PORT=str(self.store.port),
                          BOARD_DB=self.store.database, GIT_AUTHOR_NAME="Tests", GIT_AUTHOR_EMAIL="tests@board",
                          GIT_COMMITTER_NAME="Tests", GIT_COMMITTER_EMAIL="tests@board", GIT_CONFIG_GLOBAL=os.devnull)
        os.environ.pop("FAKE_GH_FAIL", None)
        os.environ.update(BOARD_REVIEWS="off", BOARD_STARTS="off", BOARD_CODEX=os.path.join(HERE, "fake_codex.py"), FAKE_REVIEWS=os.path.join(self.tmp, "reviews.json"))
        self.origin = os.path.join(self.tmp, "origin.git"); self.game = os.path.join(self.tmp, "game")
        self.workspaces = os.path.join(self.tmp, "workspaces")
        sh(self.tmp, "git init -q --bare -b main origin.git && git init -q -b main game")
        os.makedirs(os.path.join(self.game, "Docs", "Reference"))
        with open(os.path.join(self.game, "Docs", "Reference", "PoE2CopyWork.md"), "w") as f: f.write("# Copy work\n\nCopy PoE2 exactly.\n")
        sh(self.game, "git add -A && git commit -qm start && git remote add origin %s && git push -q -u origin main" % self.origin)
        records.set_setting(self.store, "game_repo", self.game)
        os.makedirs(self.workspaces); records.set_setting(self.store, "workspaces", self.workspaces)
        put_setting(self.store, "board_repo", os.path.join(self.tmp, "no-board-checkout"))     # never George's own, and no checkout at all
        self.steps([])

    def steps(self, steps):
        with open(self.steps_file, "w") as f: json.dump(steps, f)

    def task(self, title="Add the stun assertion", owner="qa", **kw):
        from board import tasks
        return tasks.new(self.store, title, "In the combo test.", owner, **kw)

    def run_task(self, task, steps=None, **kw):
        from board import runner
        if steps is not None: self.steps(steps)
        return runner.start(self.store, task, **kw)

    def row(self, task):
        return self.store.one("SELECT * FROM tasks WHERE id = %s", task)

    def run_row(self, out):
        return self.store.one("SELECT * FROM runs WHERE id = %s", out["run"])

    def fake(self, out):
        """What the stand-in for Claude Code was given in a run."""
        with open(os.path.join(os.environ["BOARD_STATE"], "runs", out["run"], "fake.json")) as f: return json.load(f)

    def shell_log(self, out):
        with open(os.path.join(os.environ["BOARD_STATE"], "runs", out["run"], "sh.log")) as f: return [json.loads(l) for l in f]
