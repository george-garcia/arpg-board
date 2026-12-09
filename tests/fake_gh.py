#!/usr/bin/env python3
"""A stand-in for gh in the tests: pull requests kept in a file under FAKE_GH_DIR. FAKE_GH_FAIL makes it fail.
A test changes a pull request by editing that file (state, checks, files, mergeStateStatus, mergeable). Actions runs
are kept in prs.json.runs: a rerun starts the run's next attempt, in progress until a test marks it completed; a run
with "refuse" set refuses to be rerun."""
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
def from_git(pr):
    """What the 'GitHub' repo itself says about a pull request: merged once its head is in main."""
    import subprocess
    origin = os.environ.get("FAKE_GH_ORIGIN")
    if not origin or "state" in pr: return {}
    head = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "refs/heads/" + pr["branch"]], cwd=origin, capture_output=True, text=True).stdout.strip() or pr.get("head", "")
    merged = head and subprocess.run(["git", "merge-base", "--is-ancestor", head, "main"], cwd=origin, capture_output=True).returncode == 0
    return {"state": "MERGED" if merged else "OPEN", "headRefOid": head}
if a[:2] == ["pr", "view"]:
    pr = find(a[2]); fields = a[a.index("--json") + 1].split(","); live = from_git(pr)
    if live.get("headRefOid"): pr["head"] = live["headRefOid"]; save()
    print(json.dumps({f: pr.get(f, live.get(f, DEFAULTS.get(f))) for f in fields}))
elif a[:2] == ["pr", "create"]:
    branch = a[a.index("--head") + 1]; n = len(prs) + 1
    prs[branch] = {"number": n, "branch": branch, "title": a[a.index("--title") + 1], "body": a[a.index("--body") + 1], "comments": [], "did": []}
    save(); print("https://github.com/george-garcia/ARPG/pull/%d" % n)
elif a[:2] == ["pr", "comment"]:
    find(a[2])["comments"].append(a[a.index("--body") + 1]); save()
elif a[:2] == ["pr", "merge"]:
    pr = find(a[2]); pr["state"] = "MERGED"; pr["did"].append("merge"); save()
elif a[:2] in (["run", "rerun"], ["run", "view"]):
    try:
        with open(path + ".runs") as f: runs = json.load(f)
    except OSError: runs = {}
    run = runs.setdefault(a[2], {"attempt": 1, "status": "completed", "conclusion": "failure"})
    if a[1] == "view": print(json.dumps({f: run.get(f) for f in a[a.index("--json") + 1].split(",")})); sys.exit()
    if run.get("refuse"): sys.exit("run %s cannot be rerun: %s" % (a[2], run["refuse"]))
    if run["status"] != "completed": sys.exit("run %s cannot be rerun; it is still in progress" % a[2])
    run.update(attempt=run["attempt"] + 1, status="in_progress", conclusion=None)
    with open(path + ".runs", "w") as f: json.dump(runs, f)
    with open(path + ".reruns", "a") as f: f.write(a[2] + "\n")
elif a[:2] == ["pr", "update-branch"]:
    pr = find(a[2]); pr["mergeStateStatus"] = "CLEAN"; pr["did"].append("update-branch"); save()
else:
    sys.exit("fake gh does not know: " + " ".join(a))
