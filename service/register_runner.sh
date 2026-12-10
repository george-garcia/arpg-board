#!/usr/bin/env bash
# The board's CI runner on this machine: GitHub's Actions runner, registered with george-garcia/arpg-board under the
# label `board`, which .github/workflows/board-tests.yml asks for unless the repository variable BOARD_ON_GITHUB is
# true. The account's hosted minutes ran out on 10 Dec 2026 and every "board tests" job was refused before it began.
#
#   bash service/register_runner.sh                 # once: desktop-board, in ~/actions-runner-board
#   bash service/register_runner.sh desktop-board2  # a second runner beside it, in a folder and service of its own
#
# The job uses what this machine already has for the board's own tests (AGENTS.md 2.1, 2.2): python3 (3.14), dolt on
# the PATH at the version the workflow pins, bubblewrap, socat and Playwright's Chromium in ~/.cache/ms-playwright. No
# sudo: the runner in ~/actions-runner-<name>, a systemd user service github-runner-<name> keeps it running. The
# registration token goes from gh straight to the runner's config and is never printed. Safe to run again.
set -euo pipefail

REPO_SLUG="george-garcia/arpg-board"
NAME="${1:-desktop-board}"
LABELS="board"
RUNNER_VERSION="2.338.2"   # pinned (actions/runner releases); a newer one updates itself once registered
SUFFIX="${NAME#desktop-}"
RUNNER_DIR="$HOME/actions-runner-$SUFFIX"
SERVICE="github-runner-$SUFFIX"
UNIT="$HOME/.config/systemd/user/$SERVICE.service"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

say() { printf '\n== %s\n' "$*"; }

say "The runner $RUNNER_VERSION in $RUNNER_DIR"
mkdir -p "$RUNNER_DIR"
if [ ! -x "$RUNNER_DIR/config.sh" ]; then
  tarball="actions-runner-linux-x64-$RUNNER_VERSION.tar.gz"
  curl -fsSL "https://github.com/actions/runner/releases/download/v$RUNNER_VERSION/$tarball" -o "$TMP/$tarball"
  want="$(curl -fsSL "https://api.github.com/repos/actions/runner/releases/tags/v$RUNNER_VERSION" |
    python3 -c "import json,sys; print(next(a.get('digest','') for a in json.load(sys.stdin)['assets'] if a['name']=='$tarball'))")"
  if [ -n "$want" ]; then echo "${want#sha256:}  $TMP/$tarball" | sha256sum -c -; fi
  tar -xzf "$TMP/$tarball" -C "$RUNNER_DIR"
fi

export PATH="$HOME/.local/bin:$PATH"   # dolt
for tool in python3 dolt bwrap socat git; do command -v "$tool" >/dev/null || { echo "missing on this machine: $tool" >&2; exit 1; }; done

say "Registering $NAME ($LABELS) with $REPO_SLUG"
if [ -f "$RUNNER_DIR/.runner" ]; then
  echo "already registered"
else
  token="$(gh api -X POST "repos/$REPO_SLUG/actions/runners/registration-token" --jq .token)"
  (cd "$RUNNER_DIR" && ./config.sh --unattended --url "https://github.com/$REPO_SLUG" --token "$token" \
    --name "$NAME" --labels "$LABELS" --work _work --replace)
  unset token
fi

say "The service: systemd --user $SERVICE"
mkdir -p "$(dirname "$UNIT")" "$RUNNER_DIR/_tmp"
cat > "$UNIT" <<EOF
[Unit]
Description=GitHub Actions runner $NAME ($REPO_SLUG; service/register_runner.sh)
After=network-online.target

[Service]
WorkingDirectory=$RUNNER_DIR
# run.sh reads neither .path nor .env: the job's PATH is set here, or it gets systemd's and finds no dolt.
Environment="PATH=$PATH"
# A temp folder of its own, never the desktop's /tmp the sessions use.
Environment="TMPDIR=$RUNNER_DIR/_tmp"
ExecStart=$RUNNER_DIR/run.sh
Restart=always
RestartSec=10
KillMode=control-group
KillSignal=SIGINT
TimeoutStopSec=5min
# A job slows, then is killed alone, before it can starve the sessions and Unity beside it.
MemoryAccounting=yes
MemoryHigh=5G
MemoryMax=6G
MemorySwapMax=2G

[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable "$SERVICE.service"
systemctl --user restart "$SERVICE.service"
sleep 5
systemctl --user --no-pager status "$SERVICE.service" | head -5
gh api "repos/$REPO_SLUG/actions/runners" --jq ".runners[] | select(.name == \"$NAME\") | [.name, .os, .status, ([.labels[].name] | join(\",\"))] | @tsv"
