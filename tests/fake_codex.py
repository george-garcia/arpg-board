#!/usr/bin/env python3
"""A stand-in for the reviewer (codex exec) in the tests. FAKE_REVIEWS names a JSON file holding a list of answers;
each call takes the next one and writes it where -o says. An answer that is a string is written as it is (a
reviewer that did not keep to the form). What it was asked is kept beside the answers file. With --json it prints
its events as codex does, one a line, with the turn's usage, USAGE."""
import json, os, sys

USAGE = {"input_tokens": 100000, "cached_input_tokens": 60000, "cache_write_input_tokens": 0, "output_tokens": 5000, "reasoning_output_tokens": 2000}

a = sys.argv[1:]; path = os.environ["FAKE_REVIEWS"]
if "--json" in a:
    print(json.dumps({"type": "thread.started", "thread_id": "t"})); print(json.dumps({"type": "turn.started"}))
    print(json.dumps({"type": "turn.completed", "usage": USAGE}), flush=True)
with open(path) as f: answers = json.load(f)
asked = path + ".asked"
try:
    with open(asked) as f: log = json.load(f)
except OSError: log = []
log.append({"argv": a, "prompt": a[-1], "cwd": a[a.index("-C") + 1] if "-C" in a else os.getcwd()})
with open(asked, "w") as f: json.dump(log, f)
if len(log) > len(answers): sys.exit("the stand-in reviewer has no more answers")
answer = answers[len(log) - 1]
with open(a[a.index("-o") + 1], "w") as f: f.write(answer if isinstance(answer, str) else json.dumps(answer))
