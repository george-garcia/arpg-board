# arpg-board

George's own work board for the ARPG: a small orchestrator that keeps tasks, questions, decisions and rules in a Dolt
database and runs one fresh Claude Code session per task.

This page holds only how to build, test and find things here. It holds no rules for tasks and no craft knowledge:
see `docs/reference/specs/prose.md` for what may be written where.

## Where things live

| Path | What |
|---|---|
| `engdocs/design/board.md` | The design document. Read it before changing anything |
| `engdocs/design/adr/` | One decision record per design decision, numbered, never edited after acceptance |
| `docs/reference/specs/` | Normative specs. Every numbered rule is named by a test |
| `docs/` | How to use the board: runbooks, generated reference, specs. `docs/index.md` lists every page |
| `board/` | The code: `schema.sql`, the store, tasks, questions, records, the tree, import, the commands; the runner (`runner.py`, `locks.py`, `workspace.py`, `context.py`, `session.py`, `hooks.py`); reviews and landing (`reviews.py`, `landing.py`, `batch.py`); the page (`page.py`, `page.html`); rule records (`rules.py`, `export.py`, `rulecheck.py`) |
| `checks/prose_gate.py` | Fails when prose does what only code may do |
| `roster.toml`, `skills/` | The roles (and any board commands a role's sessions are given), and each built role's craft skill |
| `service/` | The systemd units: the store, its push to GitHub, the landing pass, the page |
| `tests/` | One throwaway Dolt server per run, a fresh database per test. `fake_claude.py`, `fake_codex.py`, `fake_agy.py` and `fake_gh.py` stand in for Claude Code, the reviewers and gh |
| `migration/` | Exports from the retired boards and the pages built from them |
| `spikes/` | Throwaway experiments from Phase 0 |

## Build and test

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt     # once
.venv/bin/python -m unittest discover -s tests -t .                    # the tests; they need `dolt` on the PATH
python3 checks/prose_gate.py                                           # the prose gate (the tests run it too)
bin/board docs > docs/reference/cli.md                                 # after changing a command
```

A test that enforces a spec rule names it in its docstring, as `spec: store 3.4`.

## Status

Phases 1 (the store and its commands), 2 (the runner that starts sessions) and 2b (reviews and landing) are built. Phase 2c is standing orders and autopilot.
