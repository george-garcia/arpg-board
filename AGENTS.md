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
| `docs/reference/specs/` | Normative specs. Every rule names the test that enforces it |
| `docs/` | How to use the board: tutorials, guides, runbooks, generated reference |
| `spikes/` | Throwaway experiments from Phase 0, each with its result written into an ADR |
| `migration/` | Exports from the retired Gas City store, to import at cut-over |

## Status

Phase 0 (design and spikes). The spikes are done and the design document waits for George's review. There is no
board code yet.
