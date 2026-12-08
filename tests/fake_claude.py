#!/usr/bin/env python3
"""A stand-in for Claude Code in the tests. It prints the stream a headless session prints and carries out the
steps a test gives it (the file named by FAKE_CLAUDE_STEPS), so the runner is tested with no model and no cost.

A step is one of: {"context": N} a reply at that size ({"helper": true} marks it as a helper's);
{"sh": "..."} a shell command run in the session's folder; {"sleep": S}; {"exit": N} end with no result;
{"subtype": "..."} the result's subtype (success if not given).
"""
import json, os, subprocess, sys, time

if "BOARD_RUN_DIR" not in os.environ:              # not a task's session: a session George opened. Note how, and end
    with open(os.environ["FAKE_ARGV_FILE"], "w") as f: json.dump({"argv": sys.argv[1:], "cwd": os.getcwd()}, f)
    sys.exit(0)

with open(os.environ.get("FAKE_CLAUDE_STEPS") or os.environ["BOARD_FAKE_STEPS"]) as f: steps = json.load(f)
d = os.environ["BOARD_RUN_DIR"]; argv = sys.argv[1:]
with open(os.path.join(d, "fake.json"), "w") as f:
    json.dump({"argv": argv, "stdin": sys.stdin.read(), "cwd": os.getcwd(), "pid": os.getpid(),
               "env": {k: v for k, v in os.environ.items() if k.startswith(("BOARD_", "ARPG_", "CLAUDE_"))}}, f)
sid = argv[argv.index("--session-id") + 1]
def emit(e): print(json.dumps(e), flush=True)
emit({"type": "system", "subtype": "init", "session_id": sid, "model": "fake"})
subtype = "success"
for s in steps:
    if "context" in s:
        emit({"type": "assistant", "parent_tool_use_id": "toolu_helper" if s.get("helper") else None,
              "message": {"content": [{"type": "text", "text": "Working."}], "usage": {"input_tokens": 10, "cache_read_input_tokens": s["context"] - 10}}})
    if "sh" in s:
        emit({"type": "assistant", "parent_tool_use_id": None, "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": s["sh"]}}]}})
        r = subprocess.run(s["sh"], shell=True, capture_output=True, text=True)
        with open(os.path.join(d, "sh.log"), "a") as f: f.write(json.dumps({"sh": s["sh"], "code": r.returncode, "out": r.stdout + r.stderr}) + "\n")
    if "sleep" in s: time.sleep(s["sleep"])
    if "exit" in s: sys.exit(s["exit"])
    subtype = s.get("subtype", subtype)
emit({"type": "result", "subtype": subtype, "session_id": sid, "num_turns": len(steps), "total_cost_usd": 0.42})
