# arpg-board

A small, self-owned board for running coding agents on the ARPG.

- **Store:** our own schema on Dolt (versioned SQL), pushed to GitHub in the background.
- **Runner:** one fresh, headless Claude Code session per task, in its own workspace, as the agent for that task's craft.
- **Rules:** every behaviour is code (a command, a hook, a check). Prose explains; it never directs.

Start with `engdocs/design/board.md`.
