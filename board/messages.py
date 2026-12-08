"""Every message the board's code puts in front of an agent inside a session.

A skill or prompt never tells an agent what to do with a task (docs/reference/specs/prose.md, rule 2.2). The few
words an agent needs about the board's commands come from here and nowhere else, and tests/test_messages.py checks
that every command named here exists.
"""

FOOTER = """\
This session works task {task}. End it in one of three ways:
- the work is finished and committed: board done --outcome "<what was done, in a sentence or two>"
- the rest is too much for this session: commit what is done, then board split --title "<the rest>" --body-file <file> --why "<why it is cut here>" --checked "<what you checked>"
- George must decide something first: board ask --title "<one question>?" --body-file <file>
Work you come across that is not this task: board file --owner <role> --title "<it>" --body-file <file>"""

OVER_BUDGET = """\
BOARD: this session is over its size budget ({context} of {limit} tokens). Do no further work on the task. Commit \
what is done, record the rest with board split, and end your turn."""

STOP_NUDGE = """\
BOARD: task {task} is still open. Before stopping, end it one of the three ways: board done, board split or board ask."""
