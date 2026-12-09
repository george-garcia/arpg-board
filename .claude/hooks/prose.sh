#!/usr/bin/env bash
# The prose hooks for every Claude session working in this repo: board task sessions, George's sessions with the
# producer, and anyone else. Claude Code runs this script itself; a session cannot skip it. The board decides for the
# game as well as for itself, so its sessions also get the game's prose hooks, run from the board's own copy of the
# game at main. Modes:
#   inject       SessionStart: sections 1 and 2 of this repo's prose page (docs/reference/specs/prose.md), from the file
#   inject-game  SessionStart: the game's own inject, from the board's copy of the game. A hook of its own, so that each
#                stays under Claude Code's 10,000-character limit on what one hook puts into context
#   check        this repo's prose check alone; prints what fails and exits non-zero when anything does
#   gate         PostToolUse: this repo's check and the game's; a failure blocks (exit 2) and goes back to the session
#   stop         Stop: the same checks; a failure blocks the end of the turn once, then is shown as a message
# The board's copy of the game is found from what the board wrote on this machine, and read under its lock shared, so
# the board never moves it in the middle of a check. When it can't be found the game's half fails, loudly: a session
# never loses half its rules without being told.
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
STATE="${BOARD_STATE:-$HOME/.local/state/arpg-board}"

check() {  # this repo's prose check; prints what fails and returns non-zero when anything does
  (cd "$ROOT" && python3 checks/prose_gate.py) 2>&1
}

game() {  # one mode of the game's own prose hook, run in the board's copy of the game
  local folder hook
  folder=$(head -n 1 "$STATE/game-main" 2>/dev/null)
  hook="$folder/.claude/hooks/prose.sh"
  if [ -z "$folder" ] || [ ! -x "$hook" ]; then
    echo "The game's prose hooks can't run: the board's copy of the game (${folder:-not made yet}) has no .claude/hooks/prose.sh. The board makes it and brings it up to main on every landing pass (board land)."
    return 1
  fi
  mkdir -p "$STATE/locks"
  flock -s -w 120 "$STATE/locks/game-main.lock" "$hook" "$1" 2>&1
}

game_check() {  # the game's check on the board's copy. The copy changes only when it moves to a new commit of main, so a
                # pass is kept for that commit and not worked out again; a failure is always run again
  local folder head out pass="$STATE/game-main.passed"
  folder=$(head -n 1 "$STATE/game-main" 2>/dev/null)
  head=$(git -C "${folder:-/nonexistent}" rev-parse HEAD 2>/dev/null)
  if [ -n "$head" ] && [ "$(cat "$pass" 2>/dev/null)" = "$head" ]; then return 0; fi
  out=$(game check) || { echo "$out"; return 1; }
  if [ -n "$head" ]; then echo "$head" > "$pass.$$" && mv -f "$pass.$$" "$pass"; fi
}

both() {  # this repo's check, then the game's; prints what fails and returns non-zero when anything does
  local out bad=0
  out=$(check) || { echo "This repo's prose check fails:"; echo "$out"; bad=1; }
  out=$(game_check) || { echo "The game's prose check fails, on the board's copy of the game at main:"; echo "$out"; bad=1; }
  return $bad
}

case "${1:-}" in
  inject)
    echo "== This repo's prose page, sections 1 and 2 (live from docs/reference/specs/prose.md) =="
    awk '/^## 1\./{on=1} /^## 3\./{on=0} on' "$ROOT/docs/reference/specs/prose.md"
    ;;
  inject-game)
    if out=$(game inject); then echo "$out"
    else echo "$out"; echo "Until it can, the game's prose rules are not in this session, and every edit is blocked."; fi
    ;;
  check)
    if ! out=$(check); then echo "$out"; exit 1; fi
    ;;
  gate)
    cat > /dev/null
    if ! out=$(both); then echo "The prose check fails:" >&2; echo "$out" >&2; exit 2; fi
    ;;
  stop)
    input=$(cat)
    if ! out=$(both); then
      if [ "$(printf '%s' "$input" | jq -r '.stop_hook_active // false')" = "true" ]; then
        jq -n --arg m "The prose check still fails at the end of the turn: $out" '{systemMessage: $m}'; exit 0
      fi
      echo "The prose check fails; fix it before ending the turn:" >&2; echo "$out" >&2; exit 2
    fi
    ;;
  *) echo "usage: prose.sh inject|inject-game|check|gate|stop" >&2; exit 1 ;;
esac
