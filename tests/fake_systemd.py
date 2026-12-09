#!/usr/bin/env python3
"""A stand-in for systemd-run and systemctl in the tests, by the name FAKE_SYSTEMD_AS gives, so a runner the board starts
in the background is a real process. systemd-run --user --unit <unit> ... <command> starts the command in its own
process group, with this environment and the --setenv ones, and notes its process under FAKE_SYSTEMD_DIR;
systemctl --user is-active --quiet <unit> says whether it is still running."""
import os, subprocess, sys

d = os.environ["FAKE_SYSTEMD_DIR"]; os.makedirs(d, exist_ok=True)
me = os.environ.pop("FAKE_SYSTEMD_AS"); a = sys.argv[1:]

if me == "systemctl":
    unit = a[-1]
    try:
        with open(os.path.join(d, unit)) as f: pid = int(f.read())
        os.kill(pid, 0)
        with open("/proc/%d/stat" % pid) as f: alive = f.read().split()[2] != "Z"
    except (OSError, ValueError): alive = False
    sys.exit(0 if alive else 3)

env = dict(os.environ); cwd = None; unit = None; i = 0
while i < len(a) and a[i].startswith("-"):
    o = a[i]
    if o in ("--unit", "--working-directory", "-p"):
        if o == "--unit": unit = a[i + 1]
        if o == "--working-directory": cwd = a[i + 1]
        i += 2; continue
    if o.startswith("--setenv="): k, _, v = o[9:].partition("="); env[k] = v
    i += 1
p = subprocess.Popen(a[i:], cwd=cwd, env=env, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=open(os.path.join(d, unit + ".log"), "w"))
with open(os.path.join(d, unit), "w") as f: f.write(str(p.pid))
