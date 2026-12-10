#!/usr/bin/env python3
"""A stand-in for Claude Code in the tests. It prints the stream a headless session prints and carries out the
steps a test gives it (the file named by FAKE_CLAUDE_STEPS), so the runner is tested with no model and no cost.

A step is one of: {"context": N} a reply at that size ({"helper": true} marks it as a helper's; {"id": "..."} gives
its message an id, and replies with one id are parts of one message, as Claude Code streams them);
{"sh": "..."} a shell command run in the session's folder, as a Bash call and its result, in a process session of its
own as Claude Code runs each, with the settings' hooks run before it and, when it succeeds, after it (a refusal by the
first means it does not run); {"bg": "..."} the same
run in the background, as Claude Code runs one: its hook after it runs as it starts, and it carries on beside the
steps after it, which the session waits for before it ends; {"sleep": S}; {"exit": N} end with no result;
{"subtype": "..."} the result's subtype (success if not given); {"rate": {...}} a rate_limit_event carrying that
rate_limit_info; {"refused": {...}} a refusal for usage as Claude Code writes it, in the stream and the conversation,
carrying that rate_limit_info; {"quiet_refusal": {...}} the same written only to the conversation;
{"exit_first": N}, as the first step, ends with that code before writing anything;
{"throttle_note": true} a 429 the conversation ends on that is no refusal; {"result": {...}} more fields of the result; {"cost": N} what
this run has spent so far. The conversation is kept as Claude Code keeps it (CLAUDE_CONFIG_DIR/projects/<folder>/<session>.jsonl),
so a session can be resumed: --resume carries on the one named. As Claude Code's, the result's total_cost_usd is this run's
spend plus the total the conversation carried in (its last cost-state), and the run writes its own cost-state as it ends;
Ctrl-C (SIGINT) ends it with an error_during_execution result, and its cost-state leaves out what it spent, as an
interrupted request's is left out.
"""
import json, os, re, signal, subprocess, sys, time

if "BOARD_RUN_DIR" not in os.environ:              # not a task's session: a session George opened. Note how, and end
    with open(os.environ["FAKE_ARGV_FILE"], "w") as f: json.dump({"argv": sys.argv[1:], "cwd": os.getcwd()}, f)
    sys.exit(0)

with open(os.environ.get("FAKE_CLAUDE_STEPS") or os.environ["BOARD_FAKE_STEPS"]) as f: steps = json.load(f)
d = os.environ["BOARD_RUN_DIR"]; argv = sys.argv[1:]
with open(os.path.join(d, "fake.json"), "w") as f:
    json.dump({"argv": argv, "stdin": sys.stdin.read(), "cwd": os.getcwd(), "pid": os.getpid(),
               "env": {k: v for k, v in os.environ.items() if k.startswith(("BOARD_", "ARPG_", "CLAUDE_"))}}, f)
if steps and "exit_first" in steps[0]: sys.exit(steps[0]["exit_first"])     # it ends before it writes anything
sid = argv[argv.index("--resume") + 1] if "--resume" in argv else argv[argv.index("--session-id") + 1]
home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
convo = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(os.getcwd())), sid + ".jsonl")
os.makedirs(os.path.dirname(convo), exist_ok=True)
def keep(e):
    with open(convo, "a") as f: f.write(json.dumps(e) + "\n")
def emit(e): print(json.dumps(e), flush=True)
carried = 0.0
if os.path.exists(convo):
    for line in open(convo):
        e = json.loads(line)
        if e.get("type") == "cost-state": carried = e["totalCostUSD"]
def interrupted(signum, frame):
    keep({"type": "cost-state", "sessionId": sid, "totalCostUSD": carried})
    emit({"type": "result", "subtype": "error_during_execution", "is_error": True, "session_id": sid, "total_cost_usd": carried + cost})
    sys.exit(1)
emit({"type": "system", "subtype": "init", "session_id": sid, "model": "fake"})
keep({"type": "user", "sessionId": sid, "message": {"role": "user", "content": "first message"}})
subtype = "success"; extra = {}; cost = 0.42; calls = 0; background = []
hooks = {}
if "--settings" in argv:
    with open(argv[argv.index("--settings") + 1]) as f: hooks = json.load(f).get("hooks") or {}
def hook(event, command, call):
    """Run the settings' hooks for one event of a Bash call, as Claude Code does; what the PreToolUse ones decide."""
    out = {}
    for m in hooks.get(event, []):
        if m.get("matcher") not in (None, "*", "Bash"): continue
        for h in m.get("hooks", []):
            p = subprocess.run(h["command"], shell=True, capture_output=True, text=True, input=json.dumps(
                {"hook_event_name": event, "tool_name": "Bash", "tool_input": {"command": command}, "tool_use_id": call, "cwd": os.getcwd()}))
            try: out.update(json.loads(p.stdout).get("hookSpecificOutput") or {})
            except ValueError: pass
    return out
signal.signal(signal.SIGINT, interrupted)
for s in steps:
    if "context" in s:
        emit({"type": "assistant", "parent_tool_use_id": "toolu_helper" if s.get("helper") else None,
              "message": dict({"content": [{"type": "text", "text": "Working."}], "usage": {"input_tokens": 10, "cache_read_input_tokens": s["context"] - 10}},
                              **({"id": s["id"]} if "id" in s else {}))})
        keep({"type": "assistant", "sessionId": sid, "message": {"content": [{"type": "text", "text": "Working."}]}})
    if "sh" in s:
        calls += 1
        emit({"type": "assistant", "parent_tool_use_id": None, "message": {"content": [{"type": "tool_use", "id": "toolu_%d" % calls, "name": "Bash", "input": {"command": s["sh"]}}]}})
        said = hook("PreToolUse", s["sh"], "toolu_%d" % calls)
        if said.get("permissionDecision") == "deny":         # refused: it does not run, and no hook sees it end
            r = subprocess.CompletedProcess(s["sh"], None, "", said.get("permissionDecisionReason", ""))
        else:
            r = subprocess.run(s["sh"], shell=True, capture_output=True, text=True, start_new_session=True)
            if r.returncode == 0: hook("PostToolUse", s["sh"], "toolu_%d" % calls)     # a call that failed: PostToolUseFailure, which the board does not hook
        emit({"type": "user", "parent_tool_use_id": None, "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "toolu_%d" % calls, "content": (r.stdout + r.stderr)[-2000:], "is_error": r.returncode != 0}]}})
        with open(os.path.join(d, "sh.log"), "a") as f: f.write(json.dumps({"sh": s["sh"], "code": r.returncode, "out": r.stdout + r.stderr}) + "\n")
    if "bg" in s:
        calls += 1; call = "toolu_%d" % calls
        emit({"type": "assistant", "parent_tool_use_id": None, "message": {"content": [{"type": "tool_use", "id": call, "name": "Bash", "input": {"command": s["bg"], "run_in_background": True}}]}})
        if hook("PreToolUse", s["bg"], call).get("permissionDecision") != "deny":
            background.append(subprocess.Popen(s["bg"], shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True))
            hook("PostToolUse", s["bg"], call)
        emit({"type": "user", "parent_tool_use_id": None, "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": call, "content": "Running in the background.", "is_error": False}]}})
    if "rate" in s: emit({"type": "rate_limit_event", "rate_limit_info": s["rate"], "session_id": sid})
    for k in ("refused", "quiet_refusal"):
        if k in s:
            limit = {"type": "assistant", "sessionId": sid, "isApiErrorMessage": True, "error": "rate_limit", "apiErrorStatus": 429,
                     "apiError": "usage_limit_reached", "apiErrorParams": {"rate_limit_info": s[k]},
                     "message": {"model": "<synthetic>", "content": [{"type": "text", "text": "You've hit your limit"}]}}
            keep(limit)
            if k == "refused":
                emit({"type": "rate_limit_event", "rate_limit_info": s[k], "session_id": sid})
                emit(dict(limit, parent_tool_use_id=None))
    if s.get("throttle_note"):
        keep({"type": "assistant", "sessionId": sid, "isApiErrorMessage": True, "error": "rate_limit", "apiErrorStatus": 429,
              "message": {"model": "<synthetic>", "content": [{"type": "text", "text": "API Error: Rate limit reached"}]}})
    if "sleep" in s: time.sleep(s["sleep"])
    if "exit" in s: sys.exit(s["exit"])
    subtype = s.get("subtype", subtype); extra.update(s.get("result", {})); cost = s.get("cost", cost)
for b in background: b.wait()
signal.signal(signal.SIGINT, signal.SIG_IGN)
keep({"type": "cost-state", "sessionId": sid, "totalCostUSD": carried + cost})
emit(dict({"type": "result", "subtype": subtype, "session_id": sid, "num_turns": len(steps), "total_cost_usd": carried + cost}, **extra))
