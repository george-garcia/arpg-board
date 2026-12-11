"""Schema changes for a store that already holds George's work. board/schema.sql is always the current schema;
each entry here brings a store made from an older one up by one number. Spec: docs/reference/specs/runner.md, 7.1."""
from __future__ import annotations

import json

import pymysql

from board.store import Store, now

class IF_COLUMN(str):
    """A statement that reads a column a later statement of its own migration drops: run again after that, it is
    skipped. Any other statement naming a column that is not there fails the migration."""


def _picks_kept_through_starts(cur) -> None:
    """The old claim took George's mark off a task as it started; now his mark stays until the task closes, so a pick
    he made with board queue goes on after an answer. Each task not closed, not his own and not a review's fix, with
    no mark, gets its mark back, at that record's time, when the last record of the queue naming it is his board
    queue; a board start, board unqueue or orders switched off since leaves it unmarked. Run again, it marks the same."""
    cur.execute("SELECT id FROM tasks WHERE queued_at IS NULL AND owner <> 'george' AND status <> 'closed' AND origin <> 'review'")
    unmarked = {r["id"] for r in cur.fetchall()}
    if not unmarked: return
    cur.execute("SELECT at, kind, task_id, details FROM events WHERE kind IN ('queue.add', 'queue.remove', 'orders.set') ORDER BY id")
    last: dict = {}
    for e in cur.fetchall():
        d = json.loads(e["details"] or "{}")
        if e["kind"] == "queue.add" and e["task_id"] is None:          # board queue on a page or a tree
            for i in d.get("tasks") or []: last[i] = e["at"] if d.get("by", "george") == "george" else None
        elif e["kind"] == "queue.add": last[e["task_id"]] = None       # board start, or the board putting it back itself
        else:                                                           # board unqueue, or orders switched off
            for i in d.get("tasks") or d.get("unqueued") or []: last[i] = None
    for i, at in sorted(last.items()):
        if at is not None and i in unmarked: cur.execute("UPDATE tasks SET queued_at = %s WHERE id = %s AND queued_at IS NULL", (at, i))


# (the number it brings the store to, what it is for, the statements; a DROP of something already gone, an ADD of
# something already there, or an IF_COLUMN statement whose column its migration already dropped, is skipped: a
# migration cut off partway, whose number was not written, runs again cleanly. A function is called with the
# migration's cursor, and must give the same store run again)
MIGRATIONS = [
    (2, "a run can end as stopped", [
        "ALTER TABLE runs DROP CONSTRAINT run_ended_as",
        "ALTER TABLE runs ADD CONSTRAINT run_ended_as CHECK (ended_as IS NULL OR ended_as IN "
        "('done', 'split', 'asking', 'badly', 'crashed', 'stopped'))",
    ]),
    (3, "a task says which repo it works in", [
        "ALTER TABLE tasks ADD COLUMN repo VARCHAR(8) NOT NULL DEFAULT 'game'",
        "ALTER TABLE tasks ADD CONSTRAINT task_repo CHECK (repo IN ('game', 'board'))",
    ]),
    (4, "a task names the things only one task may change at a time", [
        "ALTER TABLE tasks ADD COLUMN areas VARCHAR(100)",
    ]),
    (5, "a rule is a record with an area, why, how it is enforced and a status", [
        "ALTER TABLE rules DROP CONSTRAINT rule_retired",
        "ALTER TABLE rules DROP FOREIGN KEY rule_decision",
        "ALTER TABLE rules MODIFY decision_id VARCHAR(12)",
        "ALTER TABLE rules ADD COLUMN area VARCHAR(40) NOT NULL DEFAULT 'direction'",
        "ALTER TABLE rules ADD COLUMN code VARCHAR(20)",
        "ALTER TABLE rules ADD COLUMN section VARCHAR(120)",
        "ALTER TABLE rules ADD COLUMN why MEDIUMTEXT",
        "ALTER TABLE rules ADD COLUMN enforced_kind VARCHAR(8)",
        "ALTER TABLE rules ADD COLUMN enforced_name VARCHAR(200)",
        "ALTER TABLE rules ADD COLUMN status VARCHAR(10) NOT NULL DEFAULT 'in force'",
        "ALTER TABLE rules ADD COLUMN task_id VARCHAR(12)",
        "ALTER TABLE rules ADD COLUMN replaces VARCHAR(12)",
        "UPDATE rules SET status = 'retired' WHERE NOT active",
        "ALTER TABLE rules DROP COLUMN active",
        "ALTER TABLE rules ADD CONSTRAINT rule_reason CHECK (decision_id IS NOT NULL OR (why IS NOT NULL AND CHAR_LENGTH(TRIM(why)) > 0))",
        "ALTER TABLE rules ADD CONSTRAINT rule_status CHECK (status IN ('proposed', 'in force', 'retired', 'dropped'))",
        "ALTER TABLE rules ADD CONSTRAINT rule_ended CHECK ((status IN ('retired', 'dropped') AND retired_at IS NOT NULL) OR (status IN ('proposed', 'in force') AND retired_at IS NULL))",
        "ALTER TABLE rules ADD CONSTRAINT rule_enforced CHECK (enforced_kind IS NULL OR enforced_kind = 'judged' OR (enforced_kind IN ('test', 'zone') AND enforced_name IS NOT NULL))",
        "ALTER TABLE rules ADD CONSTRAINT rule_decision FOREIGN KEY (decision_id) REFERENCES decisions (id)",
        "ALTER TABLE rules ADD CONSTRAINT rule_task FOREIGN KEY (task_id) REFERENCES tasks (id)",
    ]),
    (6, "a fixing session answers each finding by its id", [
        "ALTER TABLE findings ADD COLUMN answer VARCHAR(8)",
        "ALTER TABLE findings ADD COLUMN answer_note MEDIUMTEXT",
        "ALTER TABLE findings ADD CONSTRAINT finding_answer CHECK (answer IS NULL OR answer IN ('fixed', 'not', 'held'))",
        "ALTER TABLE findings ADD CONSTRAINT answer_says_why CHECK (answer IS NULL OR answer = 'fixed' OR (answer_note IS NOT NULL AND CHAR_LENGTH(TRIM(answer_note)) > 0))",
    ]),
    (7, "a task waits in the queue for a seat", [
        "ALTER TABLE tasks ADD COLUMN queued_at DATETIME(6)",
        "ALTER TABLE tasks ADD COLUMN queued_by VARCHAR(10)",
        "ALTER TABLE tasks ADD COLUMN kept_out BOOLEAN NOT NULL DEFAULT FALSE",
        "ALTER TABLE tasks ADD CONSTRAINT task_queued_by CHECK ((queued_at IS NULL AND queued_by IS NULL) OR "
        "(queued_at IS NOT NULL AND queued_by IN ('george', 'autopilot')))",
        # the open fixes of tasks in review are in the queue already, at its head, as whoever started the task they fix
        # (subqueries, not UPDATE ... JOIN: Dolt fails a join update of tasks on a check constraint the row meets)
        "UPDATE tasks f SET f.queued_at = f.created_at, f.queued_by = COALESCE((SELECT p.started_by FROM tasks p WHERE p.id = f.parent_id), 'george') "
        "WHERE f.origin = 'review' AND f.status = 'open' AND f.queued_at IS NULL AND f.owner <> 'george' "
        "AND f.parent_id IN (SELECT p.id FROM tasks p WHERE p.status = 'review')",
    ]),
    (8, "a run can end stopped for usage, and resume its session", [
        "ALTER TABLE runs ADD COLUMN session VARCHAR(40)",
        "ALTER TABLE runs DROP CONSTRAINT run_ended_as",
        "ALTER TABLE runs ADD CONSTRAINT run_ended_as CHECK (ended_as IS NULL OR ended_as IN "
        "('done', 'split', 'asking', 'badly', 'crashed', 'stopped', 'usage'))",
    ]),
    (9, "a PoE2 ledger is records, one row per entry", [
        "CREATE TABLE IF NOT EXISTS ledger_entries (ledger VARCHAR(40) NOT NULL, place INT NOT NULL, name VARCHAR(40), about VARCHAR(40), "
        "kind VARCHAR(40), text MEDIUMTEXT NOT NULL, task_id VARCHAR(12), added_at DATETIME NOT NULL, PRIMARY KEY (ledger, place), "
        "CONSTRAINT entry_text CHECK (CHAR_LENGTH(TRIM(text)) > 0), "
        "CONSTRAINT entry_new CHECK (task_id IS NULL OR (kind IS NOT NULL AND ((name IS NULL AND about IS NOT NULL) OR (name IS NOT NULL AND about IS NULL)))), "
        "CONSTRAINT entry_task FOREIGN KEY (task_id) REFERENCES tasks (id))",
    ]),
    (10, "a balance log entry is a record", [
        "CREATE TABLE IF NOT EXISTS balance_entries (id VARCHAR(12) NOT NULL PRIMARY KEY, code VARCHAR(40) NOT NULL UNIQUE, "
        "slug VARCHAR(80) NOT NULL, title VARCHAR(300) NOT NULL, entry_date DATE NOT NULL, body MEDIUMTEXT NOT NULL, task_id VARCHAR(12), "
        "created_at DATETIME NOT NULL, published_at DATETIME, on_main VARCHAR(40), CONSTRAINT balance_title CHECK (CHAR_LENGTH(TRIM(title)) > 0), "
        "CONSTRAINT balance_body CHECK (CHAR_LENGTH(TRIM(body)) > 0), CONSTRAINT balance_task FOREIGN KEY (task_id) REFERENCES tasks (id))",
    ]),
    (11, "a fixing session's answers wait on its run until the runner accepts its ending", [
        "ALTER TABLE runs ADD COLUMN answers MEDIUMTEXT",
    ]),
    (12, "a run records how close it came to the context limits, its turns, what a split's handoff cost and its kind of task", [
        "ALTER TABLE runs ADD COLUMN task_kind VARCHAR(8)",
        "ALTER TABLE runs ADD COLUMN turns INT",
        "ALTER TABLE runs ADD COLUMN warn_limit INT",
        "ALTER TABLE runs ADD COLUMN stop_limit INT",
        "ALTER TABLE runs ADD COLUMN warn_turn INT",
        "ALTER TABLE runs ADD COLUMN commits_after_warn INT",
        "ALTER TABLE runs ADD COLUMN stop_turn INT",
        "ALTER TABLE runs ADD COLUMN refused INT",
        "ALTER TABLE runs ADD COLUMN handoff_tokens INT",
        "ALTER TABLE runs ADD CONSTRAINT run_task_kind CHECK (task_kind IS NULL OR task_kind IN ('new', 'fix', 'rest', 'follow'))",
        # the earlier work runs take their kind from their task's origin (a subquery: see 7)
        "UPDATE runs r SET r.task_kind = (SELECT CASE t.origin WHEN 'review' THEN 'fix' WHEN 'split' THEN 'rest' WHEN 'found' THEN 'follow' ELSE 'new' END "
        "FROM tasks t WHERE t.id = r.task_id) WHERE r.kind = 'work' AND r.task_kind IS NULL",
    ]),
    (13, "a session's rule waits for George to accept it", [
        "ALTER TABLE rules ADD COLUMN accepted_at DATETIME",
    ]),
    (14, "standing orders can be run; the queue is only George's mark, worked out live each pass", [
        "ALTER TABLE pages DROP CONSTRAINT page_orders",
        "ALTER TABLE pages ADD CONSTRAINT page_orders CHECK (orders IN ('off', 'run', 'copy', 'design'))",
        "ALTER TABLE tasks DROP CONSTRAINT task_orders",
        "ALTER TABLE tasks ADD CONSTRAINT task_orders CHECK (orders IS NULL OR orders IN ('off', 'run', 'copy', 'design'))",
        "ALTER TABLE tasks DROP CONSTRAINT task_queued_by",
        # what autopilot queued was standing orders' eligibility, worked out live now; and a fix starts as a fix whatever
        # its mark: only George's own marks stay. Run again after queued_by is gone, it is skipped
        IF_COLUMN("UPDATE tasks SET queued_at = NULL WHERE queued_by = 'autopilot' OR (origin = 'review' AND queued_by IS NOT NULL)"),
        # the board put an answered task, and one paused for usage, back as whoever started it: no pick of George's
        IF_COLUMN("UPDATE tasks SET queued_at = NULL WHERE queued_by IS NOT NULL AND id IN (SELECT r.task_id FROM runs r WHERE r.kind = 'work' "
                  "AND r.ended_as IN ('asking', 'usage') AND NOT EXISTS (SELECT 1 FROM runs l WHERE l.task_id = r.task_id AND l.kind = 'work' "
                  "AND l.started_at > r.started_at))"),
        _picks_kept_through_starts,
        "ALTER TABLE tasks DROP COLUMN queued_by",
        "ALTER TABLE tasks DROP COLUMN kept_out",
    ]),
    (15, "a question puts proposals to George, and his answer decides them", [
        "ALTER TABLE questions ADD COLUMN proposals VARCHAR(1000)",
    ]),
]
CURRENT = MIGRATIONS[-1][0]


def _gone(e: Exception) -> bool:
    """A statement failed because a column it names is not there (MySQL's unknown column, Dolt's not found)."""
    return (e.args and e.args[0] == 1054) or any(s in str(e) for s in ("could not be found", "Unknown column", "does not have column"))


def version(store: Store) -> int:
    row = store.one("SELECT value FROM settings WHERE name = 'schema'")
    return int(row["value"]) if row else 1


def migrate(store: Store) -> list[int]:
    """Apply every migration the store has not had. Returns the numbers applied."""
    done = []
    for number, what, statements in MIGRATIONS:
        if number <= version(store): continue
        cur = store.conn.cursor()
        for sql in statements:
            if callable(sql): sql(cur); continue
            try: cur.execute(sql)
            except pymysql.err.MySQLError as e:
                if isinstance(sql, IF_COLUMN) and _gone(e): continue    # the column it reads was dropped by an earlier run of this one
                if not sql.lstrip().upper().startswith("ALTER TABLE"): raise
                if " DROP " not in sql.upper() and not (" ADD " in sql.upper() and ("already exists" in str(e) or "in use" in str(e))): raise
        cur.close(); store.conn.commit()
        with store.change("schema.migrate", number=number, what=what) as (cur, d):
            cur.execute("REPLACE INTO settings (name, value, changed_at) VALUES ('schema', %s, %s)", (str(number), now()))
        done.append(number)
    return done
