#!/usr/bin/env python3
"""A stand-in for gh in the tests: pull requests kept in a file under FAKE_GH_DIR. FAKE_GH_FAIL makes it fail.
A test changes a pull request by editing that file (state, checks, files, mergeStateStatus, mergeable)."""
import json, os, sys

a = sys.argv[1:]; path = os.path.join(os.environ.get("FAKE_GH_DIR") or os.path.join(os.environ["BOARD_STATE"], "gh"), "prs.json")
if os.environ.get("FAKE_GH_FAIL"): sys.exit("gh: could not reach GitHub")
try:
    with open(path) as f: prs = json.load(f)
except OSError: prs = {}
def save():
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f: json.dump(prs, f)
def find(key):
    pr = next((p for p in prs.values() if key in (p["branch"], str(p["number"]))), None)
    if not pr: sys.exit("no pull requests found for " + key)
    return pr
DEFAULTS = {"state": "OPEN", "headRefOid": "", "mergeable": "MERGEABLE", "mergeStateStatus": "CLEAN", "statusCheckRollup": [], "files": []}
if a[:2] == ["pr", "view"]:
    pr = find(a[2]); fields = a[a.index("--json") + 1].split(",")
    print(json.dumps({f: pr.get(f, DEFAULTS.get(f)) for f in fields}))
elif a[:2] == ["pr", "create"]:
    branch = a[a.index("--head") + 1]; n = len(prs) + 1
    prs[branch] = {"number": n, "branch": branch, "title": a[a.index("--title") + 1], "body": a[a.index("--body") + 1], "comments": [], "did": []}
    save(); print("https://github.com/george-garcia/ARPG/pull/%d" % n)
elif a[:2] == ["pr", "comment"]:
    find(a[2])["comments"].append(a[a.index("--body") + 1]); save()
elif a[:2] == ["pr", "merge"]:
    pr = find(a[2]); pr["state"] = "MERGED"; pr["did"].append("merge"); save()
elif a[:2] == ["pr", "update-branch"]:
    pr = find(a[2]); pr["mergeStateStatus"] = "CLEAN"; pr["did"].append("update-branch"); save()
else:
    sys.exit("fake gh does not know: " + " ".join(a))
