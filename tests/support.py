"""Test support: one throwaway Dolt server for the test run, and a fresh database for each test."""
import atexit, os, shutil, socket, subprocess, tempfile, time, unittest

import pymysql

from board.store import Store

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
