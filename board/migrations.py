"""Schema changes for a store that already holds George's work. board/schema.sql is always the current schema;
each entry here brings a store made from an older one up by one number. Spec: docs/reference/specs/runner.md, 7.1."""
from __future__ import annotations

import pymysql

from board.store import Store, now

# (the number it brings the store to, what it is for, the statements; a DROP of something already gone is skipped)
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
]
CURRENT = MIGRATIONS[-1][0]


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
            try: cur.execute(sql)
            except pymysql.err.MySQLError:
                if not sql.lstrip().upper().startswith("ALTER TABLE") or " DROP " not in sql.upper(): raise
        cur.close(); store.conn.commit()
        with store.change("schema.migrate", number=number, what=what) as (cur, d):
            cur.execute("REPLACE INTO settings (name, value, changed_at) VALUES ('schema', %s, %s)", (str(number), now()))
        done.append(number)
    return done
