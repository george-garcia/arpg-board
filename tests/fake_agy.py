#!/usr/bin/env python3
"""A stand-in for the backup reviewer (agy) in the tests: prints the next answer from FAKE_REVIEWS as agy prints one."""
import json, os, sys

path = os.environ["FAKE_REVIEWS"]
with open(path) as f: answers = json.load(f)
with open(path + ".agy", "w") as f: json.dump(sys.argv[1:], f)
print(json.dumps({"status": "SUCCESS", "response": "text", "structured_output": answers[0]}))
