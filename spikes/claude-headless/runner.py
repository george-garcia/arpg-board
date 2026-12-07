#!/usr/bin/env python3
"""Spike runner: start one headless Claude Code session, follow its stream, record size and cost.

While the session runs, writes usage.json (context tokens now, the first reading, the limit) where the
budget hook reads it. After it exits, checks the task's state itself: the runner, not a hook, is the authority.
"""
import argparse, json, os, subprocess, sys, time

p = argparse.ArgumentParser()
p.add_argument("--dir", required=True)
p.add_argument("--prompt", required=True)
p.add_argument("--settings")
p.add_argument("--agent")
p.add_argument("--append-file")
p.add_argument("--model", default="sonnet")
p.add_argument("--permission-mode", default="acceptEdits")
p.add_argument("--allowed", nargs="*", default=[])
p.add_argument("--budget-delta", type=int, default=0, help="limit = first context reading + this many tokens")
p.add_argument("--max-turns", default="40")
p.add_argument("--extra", nargs=argparse.REMAINDER, default=[], help="passed to claude unchanged")
a = p.parse_args()

cmd = ["claude", "-p", a.prompt, "--output-format", "stream-json", "--verbose", "--model", a.model,
       "--permission-mode", a.permission_mode, "--max-turns", a.max_turns]
if a.settings: cmd += ["--settings", a.settings]
if a.agent: cmd += ["--agent", a.agent]
if a.append_file: cmd += ["--append-system-prompt-file", a.append_file]
if a.allowed: cmd += ["--allowedTools", *a.allowed]
cmd += a.extra

env = dict(os.environ, BOARD_SPIKE_DIR=a.dir)
t0 = time.time()
proc = subprocess.Popen(cmd, cwd=a.dir, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
first = None; peak = 0; tools = []; result = None; session = None; other = []
with open(os.path.join(a.dir, "stream.jsonl"), "w") as log:
    for line in proc.stdout:
        log.write(line)
        try: ev = json.loads(line)
        except ValueError:
            other.append(line.strip()[:200]); continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            session = ev.get("session_id")
        if ev.get("type") == "assistant":
            m = ev.get("message", {}); u = m.get("usage") or {}
            ctx = (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
            if ctx:
                if first is None: first = ctx
                peak = max(peak, ctx)
                limit = first + a.budget_delta if a.budget_delta else None
                with open(os.path.join(a.dir, "usage.json"), "w") as f:
                    json.dump({"context": ctx, "first": first, "limit": limit}, f)
            for b in m.get("content", []):
                if b.get("type") == "tool_use":
                    tools.append(b.get("name") + ":" + json.dumps(b.get("input"))[:90])
        if ev.get("type") == "result":
            result = ev
proc.wait()
task = None
tp = os.path.join(a.dir, "task.json")
if os.path.exists(tp): task = json.load(open(tp))
ended_properly = None if task is None else task.get("status") in ("closed", "split", "asking")
out = {"exit": proc.returncode, "seconds": round(time.time() - t0), "session_id": session,
       "subtype": (result or {}).get("subtype"), "turns": (result or {}).get("num_turns"),
       "cost_usd": (result or {}).get("total_cost_usd"), "usage": (result or {}).get("usage"),
       "context_first": first, "context_peak": peak, "tool_calls": tools,
       "final_text": ((result or {}).get("result") or "")[:600], "task": task,
       "runner_check_ended_properly": ended_properly, "non_json": other[:5]}
json.dump(out, open(os.path.join(a.dir, "summary.json"), "w"), indent=1)
print(json.dumps(out))
