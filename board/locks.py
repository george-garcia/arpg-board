"""Seats and locks. Each is a kernel file lock held by the runner that owns it, so it is free the moment that process
ends, however it ends. Nothing has to check in, and nothing can be left taken. Spec: docs/reference/specs/runner.md, 1."""
from __future__ import annotations

import fcntl, json, os, time


def state_dir(*parts: str) -> str:
    """The board's folder for what is true only on this machine: locks, and each run's files."""
    d = os.path.join(os.environ.get("BOARD_STATE") or os.path.join(os.path.expanduser("~"), ".local", "state", "arpg-board"), *parts)
    os.makedirs(d, exist_ok=True)
    return d


def _path(name: str) -> str:
    return os.path.join(state_dir("locks"), name + ".lock")


class Lock:
    def __init__(self, name: str, fd: int):
        self.name, self.fd = name, fd

    def say(self, **note) -> None:
        """Write who holds this, for board status to show."""
        text = json.dumps(dict(note, pid=os.getpid())).encode()
        os.ftruncate(self.fd, 0); os.pwrite(self.fd, text, 0)

    def release(self) -> None:
        if self.fd is not None:
            os.close(self.fd); self.fd = None


def take(name: str, **note) -> Lock | None:
    """Take a lock without waiting. None when another process holds it."""
    for attempt in range(3):                       # a reader of holder() holds it for an instant; don't mistake that for taken
        fd = os.open(_path(name), os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd); time.sleep(0.05); continue
        lock = Lock(name, fd); lock.say(**note)
        return lock
    return None


def hold(name: str, wait: float, **note) -> Lock | None:
    """Take a lock alone, waiting up to wait seconds while others hold it, shared or alone. None when it is still held."""
    end = time.monotonic() + wait
    while True:
        lock = take(name, **note)
        if lock or time.monotonic() >= end: return lock
        time.sleep(0.2)


def share(name: str, wait: float = 0) -> Lock | None:
    """Take a lock shared with others who share it, waiting up to wait seconds while one holds it alone. None when
    it is still held alone. A shared holder writes no note: there may be many."""
    end = time.monotonic() + wait
    fd = os.open(_path(name), os.O_RDWR | os.O_CREAT, 0o644)
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
            return Lock(name, fd)
        except OSError:
            if time.monotonic() >= end: os.close(fd); return None
            time.sleep(0.2)


def holder(name: str) -> dict | None:
    """What the holder of a lock wrote, or None when nobody holds it."""
    try: fd = os.open(_path(name), os.O_RDONLY)
    except OSError: return None
    try:
        fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB); fcntl.flock(fd, fcntl.LOCK_UN)
        return None
    except OSError:
        try: return json.loads(os.pread(fd, 2000, 0).decode() or "{}")
        except ValueError: return {}
    finally:
        os.close(fd)


def task(task_id: str) -> str: return "task-" + task_id
def seat(n: int) -> str: return "seat-%d" % n
EDITOR, BATCH_UNITY = "editor", "batch-unity"
GAME_MAIN = "game-main"     # the board's copy of the game: moved holding it alone, read by the prose hooks sharing it
# The board's own checkout: every session and review shares it for as long as it runs, and the update of the checkout
# (board/update.py) holds it alone, so the code never moves under one and none starts while it moves.
CODE, CODE_WAIT = "board-code", 120         # the seconds a start or a review waits while the checkout moves
DISPATCH = "board-dispatch"                 # held by the one pass that starts tasks from the queue
ADMIT = "board-admit"                       # held by the one start that claims its task, so the limit is counted by one
UPDATE = "board-update"                     # held by the one landing pass that reads and writes the update's state


def take_seat(seats: int, **note) -> Lock | None:
    for n in range(1, seats + 1):
        lock = take(seat(n), seat=n, **note)
        if lock: return lock
    return None


def live(task_id: str) -> bool:
    """Is a runner alive for this task right now?"""
    return holder(task(task_id)) is not None
