#!/usr/bin/env python3
"""A stand-in for the backup reviewer (agy) in the tests: prints the next answer from FAKE_REVIEWS as agy prints one."""
import json, os, sys

path = os.environ["FAKE_REVIEWS"]
with open(path) as f: answers = json.load(f)
with open(path + ".agy", "w") as f: json.dump(sys.argv[1:], f)
print(json.dumps({"status": "SUCCESS", "response": "text", "structured_output": answers[0], "num_turns": 1,
                  "usage": {"input_tokens": 20000, "output_tokens": 2000, "thinking_tokens": 1500, "cache_read_tokens": 10000, "total_tokens": 22000}}))
