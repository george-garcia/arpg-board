#!/usr/bin/env python3
"""A stand-in for gh in the tests: pull requests kept in a file under FAKE_GH_DIR. FAKE_GH_FAIL makes it fail."""
import json, os, sys

a = sys.argv[1:]; path = os.path.join(os.environ.get("FAKE_GH_DIR") or os.path.join(os.environ["BOARD_STATE"], "gh"), "prs.json")
if os.environ.get("FAKE_GH_FAIL"): sys.exit("gh: could not reach GitHub")
try:
    with open(path) as f: prs = json.load(f)
except OSError: prs = {}
def save():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: json.dump(prs, f)
if a[:2] == ["pr", "view"]:
    pr = next((p for p in prs.values() if a[2] in (p["branch"], str(p["number"]))), None)
    if not pr: sys.exit("no pull requests found for branch " + a[2])
    print("%s %s" % (pr.get("state", "OPEN"), pr.get("head", "")) if "state,headRefOid" in a else pr["number"])
elif a[:2] == ["pr", "create"]:
    branch = a[a.index("--head") + 1]; n = len(prs) + 1
    prs[branch] = {"number": n, "branch": branch, "title": a[a.index("--title") + 1], "body": a[a.index("--body") + 1]}
    save(); print("https://github.com/george-garcia/ARPG/pull/%d" % n)
else:
    sys.exit("fake gh does not know: " + " ".join(a))
