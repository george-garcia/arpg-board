#!/usr/bin/env bash
# The prose hooks for every Claude session working in this repo, board task sessions and anyone else. Claude Code runs this script itself; a session
# cannot skip it. One script, three modes:
#   inject  UserPromptSubmit: sections 1 and 2 of this repo's prose page (docs/reference/specs/prose.md), read from the file itself, into context
#   gate    PostToolUse: run the prose check; a failure blocks (exit 2) and its output goes back to the session
#   stop    Stop: run the prose check; a failure blocks the end of the turn once, then is shown as a message
set -u
ROOT="${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel)}"

check() {  # the repo's prose check; prints what fails and returns non-zero when anything does
  (cd "$ROOT" && python3 checks/prose_gate.py) 2>&1
}

case "${1:-}" in
  inject)
    echo "== This repo's prose page, sections 1 and 2 (live from docs/reference/specs/prose.md) =="
    awk '/^## 1\./{on=1} /^## 3\./{on=0} on' "$ROOT/docs/reference/specs/prose.md"
    ;;
  gate)
    cat > /dev/null
    if ! out=$(check); then echo "The prose check fails:" >&2; echo "$out" >&2; exit 2; fi
    ;;
  stop)
    input=$(cat)
    if ! out=$(check); then
      if [ "$(printf '%s' "$input" | jq -r '.stop_hook_active // false')" = "true" ]; then
        jq -n --arg m "The prose check still fails at the end of the turn: $out" '{systemMessage: $m}'; exit 0
      fi
      echo "The prose check fails; fix it before ending the turn:" >&2; echo "$out" >&2; exit 2
    fi
    ;;
  *) echo "usage: prose.sh inject|gate|stop" >&2; exit 1 ;;
esac
