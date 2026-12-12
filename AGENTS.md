# arpg-board

- George's own work board for the ARPG: a small orchestrator that keeps tasks, questions, decisions and rules in
  a Dolt database and runs one fresh Claude Code session per task.
- This page holds only how to build, test and find things here.

## 1. Where things live

| Path | What |
|---|---|
| `engdocs/design/board.md` | The design document. Read it before changing anything |
| `engdocs/design/adr/` | One decision record per design decision, numbered, never edited after acceptance |
| `docs/reference/specs/` | Normative specs. Every numbered rule is named by a test |
| `docs/` | How to use the board: runbooks, generated reference, specs. `docs/index.md` lists every page |
| `board/` | The code: `schema.sql`, the store, tasks, questions, records, the tree, import, the commands; the runner (`runner.py`, `locks.py`, `workspace.py`, `context.py`, `session.py`, `hooks.py`, and `usage.py`, the usage stop); reviews and landing (`reviews.py`, `landing.py`, `batch.py`, `update.py`, which brings the board's own checkout up to main); the page (`page.py`, `page.html`) and the context sizes of the sessions, as the page and the sizes command show them (`sizes.py`); rule records (`rules.py`, `export.py`, `rulecheck.py`); the PoE2 ledgers' entries (`ledgers.py`) and balance log entries (`balance.py`); what the board says to a session (`messages.py`) |
| `roster.toml`, `skills/` | The roles (and any board commands a role's sessions are given), and each built role's craft skill |
| `service/` | The systemd units: the store, its push to GitHub, the landing pass, the page; and `register_runner.sh`, which sets up CI's runner on this machine |
| `tests/` | One throwaway Dolt server per run, a fresh database per test. `fake_claude.py`, `fake_codex.py`, `fake_agy.py`, `fake_gh.py` and `fake_systemd.py` stand in for Claude Code, the reviewers, gh and systemd |
| `migration/` | Exports from the retired boards and the pages built from them |
| `spikes/` | Throwaway experiments from Phase 0 |
| `.github/workflows/board-tests.yml` | CI: the check "board tests": the unit tests on every pull request into main and every batch branch, with dolt pinned, on this machine's runner (label `board`) unless a repository variable sends it to GitHub's |

## 2. Build and test

- Once: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium`
  (the page's tests drive it in headless Chromium)
- The tests, which need `dolt` on the PATH: `.venv/bin/python -m unittest discover -s tests -t .`
- After changing a command: `bin/board docs > docs/reference/cli.md`
- A test that enforces a spec rule names it in its docstring, as `spec: store 3.4`.

## 3. Status

- Phases 1 (the store and its commands), 2 (the runner that starts sessions) and 2b (reviews and landing) are
  built. Phase 2c is standing orders and autopilot.
