"""The one way into the store: a connection to the local Dolt server, and changes that are logged and committed.

Every change runs inside `Store.change`: one transaction, one event row saying who did what, one Dolt commit. A
command that must refuse raises `Refused` with the reason, and nothing is written.
"""
from __future__ import annotations

import contextlib, datetime, json, os, secrets

import pymysql
import pymysql.cursors

SCHEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
ALPHABET = "23456789abcdefghjkmnpqrstuvwxyz"       # no 0, 1, i, l or o: ids are read aloud and typed


class Refused(Exception):
    """A command refused. Its message is the reason, in plain words, for whoever ran it."""


def now() -> datetime.datetime:
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None, microsecond=0)


def actor() -> str:
    """Who is acting: a named script, the session of a run, or George at his terminal."""
    if os.environ.get("BOARD_ACTOR"): return os.environ["BOARD_ACTOR"]
    if os.environ.get("BOARD_RUN"): return "run:" + os.environ["BOARD_RUN"]
    return "george"


class Store:
    def __init__(self, host=None, port=None, database=None, user=None):
        self.host = host or os.environ.get("BOARD_HOST", "127.0.0.1")
        self.port = int(port or os.environ.get("BOARD_PORT", "3311"))
        self.database = database or os.environ.get("BOARD_DB", "board")
        self.user = user or os.environ.get("BOARD_USER", "root")
        self._conn = None

    @property
    def conn(self):
        if self._conn is None:
            try:
                self._conn = pymysql.connect(host=self.host, port=self.port, user=self.user, database=self.database,
                                             autocommit=False, cursorclass=pymysql.cursors.DictCursor, charset="utf8mb4")
            except pymysql.err.OperationalError as e:
                from board import messages
                raise Refused("the store is not reachable at %s:%d (%s). %s" % (self.host, self.port, e.args[-1],
                              messages.ALONE if os.environ.get("BOARD_RUN") else "Is the arpg-board-store service running?")) from e
        return self._conn

    def close(self):
        if self._conn is not None:
            self._conn.close(); self._conn = None

    # reading
    def all(self, sql, *args) -> list[dict]:
        with self.conn.cursor() as cur:
            cur.execute(sql, args); rows = list(cur.fetchall())
        self.conn.rollback()                       # end the read's transaction, so the next read sees new commits
        return rows

    def one(self, sql, *args) -> dict | None:
        rows = self.all(sql, *args)
        return rows[0] if rows else None

    # writing
    @contextlib.contextmanager
    def change(self, kind: str, task_id: str | None = None, **details):
        """One logged, committed change. Yields a cursor; `details` may be filled in by the caller before it ends."""
        cur = self.conn.cursor()
        try:
            cur.execute("START TRANSACTION")
            yield cur, details
            who = actor()
            cur.execute("INSERT INTO events (at, actor, kind, task_id, details) VALUES (NOW(3), %s, %s, %s, %s)",
                        (who, kind, details.get("task", task_id), json.dumps(details, default=str) if details else None))
            subject = "%s %s" % (kind, details.get("task", task_id) or "")
            cur.execute("CALL DOLT_COMMIT('-A', '-m', %s, '--author', %s)", (subject.strip(), "%s <%s@board>" % (who, who.replace(":", "-"))))
        except pymysql.err.OperationalError as e:
            self.conn.rollback()
            if "constraint" in str(e).lower():     # the database refused: say which rule
                raise Refused("the store refused this: %s" % e.args[-1]) from e
            raise
        except BaseException:
            self.conn.rollback(); raise
        finally:
            cur.close()

    def new_id(self, cur, prefix: str, table: str) -> str:
        for _ in range(50):
            i = prefix + "-" + "".join(secrets.choice(ALPHABET) for _ in range(4))
            cur.execute("SELECT 1 FROM %s WHERE id = %%s" % table, (i,))
            if not cur.fetchone(): return i
        raise RuntimeError("no free id for " + table)

    def create_schema(self):
        cur = self.conn.cursor()
        with open(SCHEMA) as f: text = f.read()
        for stmt in text.split(";\n"):
            body = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
            if body: cur.execute(body)
        cur.execute("CALL DOLT_COMMIT('-A', '-m', 'schema', '--author', 'board <board@board>')")
        cur.close()
