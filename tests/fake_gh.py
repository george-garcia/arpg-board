#!/usr/bin/env python3
"""A stand-in for gh in the tests: pull requests kept in a file under FAKE_GH_DIR. FAKE_GH_FAIL makes it fail.
A test changes a pull request by editing that file (state, checks, files, mergeStateStatus, mergeable). The checks
reported on main's last commit are the names in main-checks.json beside it. FAKE_GH_SLEEP makes each call that slow,
and FAKE_GH_CALLS names a file each call is written to."""
import json, os, sys

a = sys.argv[1:]; path = os.path.join(os.environ.get("FAKE_GH_DIR") or os.path.join(os.environ["BOARD_STATE"], "gh"), "prs.json")
if os.environ.get("FAKE_GH_CALLS"):              # each call, where it ran and what it was, one line each
    with open(os.environ["FAKE_GH_CALLS"], "a") as f: f.write(os.getcwd() + " " + " ".join(a[:2]) + "\n")
if os.environ.get("FAKE_GH_SLEEP"):              # a slow GitHub: each call takes this many seconds
    import time; time.sleep(float(os.environ["FAKE_GH_SLEEP"]))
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
elif a[:2] == ["run", "rerun"]:
    with open(path + ".reruns", "a") as f: f.write(a[2] + "\n")
elif a[:2] == ["run", "view"]:                     # a job's log: FAKE_GH_DIR/logs.json by job id, or a line saying which
    try:
        with open(os.path.join(os.path.dirname(path), "logs.json")) as f: logs = json.load(f)
    except OSError: logs = {}
    job = a[a.index("--job") + 1]
    print(logs.get(job, "the log of job %s" % job))
elif a[:2] == ["pr", "list"]:                     # the pull requests, with what they asked for
    fields = a[a.index("--json") + 1].split(",")
    print(json.dumps([{f: p.get(f, DEFAULTS.get(f)) for f in fields} for p in prs.values()]))
elif a[:1] == ["api"] and "/commits" in a[1]:      # main's last commit and its check runs: FAKE_GH_DIR/main-checks.json, their names
    try:
        with open(os.path.join(os.path.dirname(path), "main-checks.json")) as f: names = json.load(f)
    except OSError: names = []
    print(json.dumps({"check_runs": [{"name": n} for n in names]} if "/check-runs" in a[1] else [{"sha": "c0ffee"}]))
elif a[:2] == ["pr", "update-branch"]:
    pr = find(a[2]); pr["mergeStateStatus"] = "CLEAN"; pr["did"].append("update-branch"); save()
else:
    sys.exit("fake gh does not know: " + " ".join(a))
