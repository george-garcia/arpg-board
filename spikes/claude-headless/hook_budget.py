#!/usr/bin/env python3
"""PostToolUse hook: when the runner's reading is over the limit, tell the agent between tool calls."""
import json, os, sys
d = os.environ.get("BOARD_SPIKE_DIR", ".")
try: u = json.load(open(os.path.join(d, "usage.json")))
except (OSError, ValueError): sys.exit(0)
with open(os.path.join(d, "hook_budget.log"), "a") as f: f.write(json.dumps(u) + "\n")
if u.get("limit") and u["context"] > u["limit"]:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext":
        "BOARD: this session is over its size budget (%d of %d tokens). Do no further work on the task. "
        "Record what is left by running ./board-file \"<what remains, one line>\" and then end your turn." % (u["context"], u["limit"])}}))
