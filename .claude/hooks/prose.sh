#!/usr/bin/env bash
# The prose hooks for every Claude session working in this repo: board task sessions, George's sessions with the
# producer, and anyone else. Claude Code runs them as a session starts (new, resumed, cleared, compacted or forked), so
# the session knows where each kind of statement goes before it writes. The board decides for the game as well as for
# itself, so its sessions are given the game's page too, from the board's own copy of the game at main. These hooks
# check nothing: git does, at every commit (checks/pre-commit), and CI does before a merge.
#   inject       SessionStart: sections 1 and 2 of this repo's prose page (docs/reference/specs/prose.md), from the file
#   inject-game  SessionStart: the game's own inject, run in the board's copy of the game. A hook of its own, so that
#                each stays under Claude Code's 10,000-character limit on what one hook puts into context
# The board's copy of the game is found from what the board wrote on this machine, and read under its lock shared, so
# the board never moves it while it is read. When it can't be found, the session is told so: it never loses the
# game's rules without being told.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
STATE="${BOARD_STATE:-$HOME/.local/state/arpg-board}"

game() {  # one mode of the game's own prose hook, run in the board's copy of the game
  local folder hook
  folder=$(head -n 1 "$STATE/game-main" 2>/dev/null)
  hook="$folder/.claude/hooks/prose.sh"
  if [ -z "$folder" ] || [ ! -x "$hook" ]; then
    echo "The game's prose page can't be given: the board's copy of the game (${folder:-not made yet}) has no .claude/hooks/prose.sh. The board makes it and brings it up to main on every landing pass (board land)."
    return 1
  fi
  mkdir -p "$STATE/locks"
  flock -s -w 120 "$STATE/locks/game-main.lock" "$hook" "$1" 2>&1
}

case "${1:-}" in
  inject)
    echo "== This repo's prose page, sections 1 and 2 (live from docs/reference/specs/prose.md) =="
    awk '/^## 1\./{on=1} /^## 3\./{on=0} on' "$ROOT/docs/reference/specs/prose.md"
    ;;
  inject-game)
    if out=$(game inject); then echo "$out"
    else echo "$out"; echo "Until it can, the game's prose rules are not in this session."; fi
    ;;
  *) echo "usage: prose.sh inject|inject-game" >&2; exit 1 ;;
esac
