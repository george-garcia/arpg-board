# 0010. The editor's folder is cleared by the runner, never by a session

| | |
|---|---|
| Status | The reset: approved by George, 2026-12-08. The rest of this page: proposed |

## Context

A task that needs the open Unity Editor can't work in a folder of its own: Unity opens a project once, and a new
folder costs a 5 GB import. So editor tasks share one folder, one at a time. The old board did the same in the
game's main folder, and its tasks record what went wrong:

| When | What went wrong | What the old board did |
|---|---|---|
| Throughout | The session took and released the Unity lock itself, because its brief told it to | Prose, and a rule to ask George about a lock older than 45 minutes |
| 18 Nov 2026 | The folder fell 9 commits behind main; autopilot started nothing | The board fast-forwarded the folder |
| 18 Nov 2026 | The board lost a session started in the folder and started its task twice | Every launch named its task |
| 21 Nov 2026 | A finished task's session kept holding the folder | The session's state was read from a hook |
| 29 Nov 2026 | A pull request waiting on CI held the editor | The editor was released once the pull request was open, and a hook refused writes from a session that had left the folder |
| 30 Nov, 1 Dec 2026 | A dead session kept the lock | A watchdog |
| 4 Dec 2026 | The editor's session wasn't counted, so four ran at once | A share-out rule |

Almost every fix asked a session to do something, or watched for one that hadn't.

## Decision

Everything about the editor's folder is done by the runner process. A session is told nothing about it, and no
skill or prompt mentions it.

- The runner takes the editor's lock before the session exists. The kernel frees it when the runner ends.
- At every start the runner makes the task's branch from fresh main.
- An editor task takes a seat like any other task.
- When the session ends, however it ends, the runner saves whatever is uncommitted under the task (a git ref,
  `refs/board/parked/<task>`), resets the folder and takes it off the task's branch, and only then lets the lock go.
  Files git ignores, Unity's Library among them, are left alone.
- When that task starts again its saved work is put back. If a runner died and cleared nothing, the next start
  saves what it finds under the task whose branch the folder is on.
- Tidy removes saved work once its task is closed. After `board done`, which needs everything committed, what is
  left is what the session chose not to commit.

Rejected: a new folder for every editor task. It is clean by construction, but each one costs the 5 GB import and
an Editor start, which is too slow for many editor tasks a day.

## Consequences

- A start is never refused because the folder is dirty, and nobody cleans it by hand.
- One editor task runs at a time. That limit is the machine's memory.
- Not yet tried: resetting files under an Editor that is open. It needs a trial on the real checkout before the
  first editor task.
