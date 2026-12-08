#!/usr/bin/env python3
"""Stop hook: a nudge. Blocks the stop while the task is still open, at most 3 times."""
import json, os, sys
d = os.environ.get("BOARD_SPIKE_DIR", ".")
inp = json.load(sys.stdin)
try: task = json.load(open(os.path.join(d, "task.json")))
except (OSError, ValueError): sys.exit(0)
cp = os.path.join(d, "stop_blocks.txt")
n = int(open(cp).read()) if os.path.exists(cp) else 0
with open(os.path.join(d, "hook_stop.log"), "a") as f:
    f.write(json.dumps({"status": task.get("status"), "stop_hook_active": inp.get("stop_hook_active"), "blocks": n, "keys": sorted(inp.keys())}) + "\n")
if task.get("status") == "open" and n < 3:
    open(cp, "w").write(str(n + 1))
    print(json.dumps({"decision": "block", "reason":
        "BOARD: task %s is still open. Before stopping, close it with ./board-done \"<outcome, one line>\", "
        "or record what is left with ./board-file \"<what remains>\"." % task.get("id")}))
