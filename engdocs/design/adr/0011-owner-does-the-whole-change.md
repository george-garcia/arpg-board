# 0011. A task's owner does the whole change; a role can be given board commands

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

The old board fenced each role into its own files: write paths in the roster, a path audit, guard hooks, and a
producer that was told never to change another role's task or files. One change then became one task for every role
whose files it touched. The old board holds 8 tasks titled "Clear the old board's leftovers out of <role>'s skill",
one for each skill, and 123 skill-update tasks.

George, 8 Dec 2026: "It culminated into many tickets for a task that changed not that many lines", and the producer
"should be able to change owners, they are the best working knowledge of the studio itself".

## Decision

1. **A task's owner is the role that does the whole change, not the role whose files it touches.** The board does
   not check which role edits which file. A change that follows a rule already written is one task, however many
   roles' files it touches. A change that needs another craft's judgement is work for that craft, filed from the
   session that met it.
2. **Whose decision something is stays in each skill**, as craft knowledge ("this craft decides where a number lives
   in code, never its value"). How work is cut and routed is the producer's craft, in its skill.
3. **The roster can give a role's sessions board commands** beyond the four every session has. The producer has
   `new`, `wait`, `unwait`, `move`, `owner` and `rewrite`. Only those six can be given. Answering questions,
   decisions, rules, settings, priority, standing orders, defer, start and stop are George's, and code refuses to
   give them to any role.
4. **`board rewrite`** rewords a task that hasn't started. What it said before is kept in the store and shown by
   `board show --before`. A flag for old wording is cleared by the rewrite; nothing waits on George.
5. **A task says which repo it works in**: the game's, or the board's own. The skills live in the board's repo, so
   a skill update is a task there.
6. **`board as <role>`** opens an ordinary session of George's own with a role's skill in context and no task.

## Consequences

- One small change across nine skills is one task and one pull request.
- A session can make another role's decision by itself. What stands against it: the craft line in its skill, the
  review of every pull request, and George's merge.
- A wrong owner or a bad rewording is cheap to undo: every change is logged with who made it and what was there
  before, and neither can be done once a task has started.
