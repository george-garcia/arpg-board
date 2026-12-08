---
title: The store: running it, and fixing it
description: How the board's Dolt store runs on this machine, how it reaches GitHub, and what to do when it doesn't.
---

## What runs

| Piece | What it is | Where |
|---|---|---|
| The store | A Dolt SQL server on 127.0.0.1, port 3311, database `board` | Data in `~/dev/arpg-store`; service `arpg-board-store` |
| The push | `board sync`, every 10 minutes | Timer `arpg-board-sync`; goes to the private GitHub repo `arpg-store` |

The service files are in this repo's `service/` folder and are copied to `~/.config/systemd/user/`.

## Checks

```
systemctl --user status arpg-board-store        # is the store up?
systemctl --user list-timers arpg-board-sync    # when did it last push, and when is the next?
board sync                                       # push now
board tree                                       # read the board
```

## When a command says the store is not reachable

```
systemctl --user restart arpg-board-store
journalctl --user -u arpg-board-store -n 30
```

## Setting the store up on a fresh machine

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp service/arpg-board-* ~/.config/systemd/user/ && systemctl --user daemon-reload
systemctl --user enable --now arpg-board-store
board init
```

To bring the data back from GitHub in place of `board init`, clone it into the data folder before starting the
service: `dolt clone git+https://github.com/<owner>/arpg-store.git ~/dev/arpg-store/board`.

## History

Every command is one Dolt commit. `SELECT * FROM dolt_log` in the store lists them, and the `events` table says
who ran what on which task.
