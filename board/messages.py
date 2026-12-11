"""Every message the board's code puts in front of an agent inside a session.

A skill or prompt never tells an agent what to do with a task (docs/reference/specs/prose.md, rule 2.2). The few
words an agent needs about the board's commands come from here and nowhere else, and tests/test_gate.py checks
that every command named here exists.
"""

RESUMED = """\
This session was stopped when Claude's usage reached the board's usage stop, and the usage window has reset since. \
Carry on from where you stopped: the work so far is in this conversation and in this folder."""

FOOTER = """\
This session works task {task}. End it in one of three ways:
- the work is finished and committed: run your tests as board check -- <the test command>, then board done --outcome "<what was done, in a sentence or two>"
- the rest is too much for this session: commit what is done, then board split --title "<the rest>" --body-file <file> --why "<why it is cut here>" --checked "<what you checked>"
- George must decide something first: board ask --title "<one question>?" --body-file <file>, with --proposal <rule> for each rule proposal his answer is to accept or refuse
Work you come across that is not this task: board file --owner <role> --title "<it>" --body-file <file>
A change to a balance number or a maths page is logged as an entry of this task: board balance add --title "<what changed>" --slug <a-few-words> --body-file <file>, and board balance rewrite <code> to correct it. The batch that carries this task writes it into Docs/BalanceLog/.
The rules of the game: board rules lists them. A rule you write, in any area, is in force only once George accepts its words: board rule propose. In your own role's areas, board rule retire retires one at once."""

ANSWER_FINDINGS = """\
This task fixes the findings {ids} of the review of {reviewed}. End it with board done, or board split, and one \
--answer for each finding, by its id: --answer "<id> fixed", --answer "<id> does not apply: <why>", or --answer "<id> held by <task>" \
when one of the tasks split off from {reviewed} holds that part of the work ({children}). The reviewer reads each \
answer beside its finding and judges fixed and does not apply itself; a finding held by a split-off task moves to it."""
NO_SPLIT_CHILDREN = "none was split off"

HELD_FINDINGS = """\
A review of {reviewed} found these, and the session fixing them answered that this task holds them. This task's work \
settles each:

{list}"""

EARLIER_ROUNDS = """\
The review of {reviewed} sent work back before this round. Each earlier round, what it sent back, what the review \
after it said of each finding, and what its fix said it did:

{rounds}"""
EARLIER_ROUND = """\
Round {round}, fixed in {fix}:
{findings}
Its fix said: {outcome}"""
EARLIER_FINDING = "- {id} ({severity}): {title}"
NEXT_RESOLVED = "  The review after it: resolved. {note}"
NEXT_OPEN = "  The review after it: still open. {note}"
NOW_HELD = "  Now held by {task}, not by this review."
FIX_SAID_NOTHING = "(nothing recorded)"

OVER_BUDGET = """\
BOARD: this session is over its size budget ({context} of {limit} tokens). Do no further work on the task. Commit \
what is done, record the rest with board split, and end your turn."""

STOP_NUDGE = """\
BOARD: task {task} is still open. Before stopping, end it one of the three ways: board done, board split or board ask."""

PAST_STOP = """\
BOARD: this session is past its size limit ({context} of {limit} tokens). Only git commands and the board's own commands \
still run. Commit what is done, record the rest with board split (give its body with --body), and end your turn."""

HELPER_CAP = """\
BOARD: this session has already started {cap} helper sessions, which is the limit. Do the rest in this session."""

SKILL_FILES = """\
The skill below names files by paths relative to its own folder, which is {folder}"""

WORK_PAGE = """\
# What {kind} work is

This task is {kind} work. The page below is the game repo's {path}."""

EARLIER_WORK = """\
An earlier session on this task left {n} commit(s) on branch {branch} in this folder. Read them before you start: \
git log origin/main..HEAD"""

ALONE = """\
Inside a session, each of the board's commands goes on a line of its own, never joined to another command with &&, ; or a pipe."""

UNDER = "This task sits under these, nearest first:"
ANSWERED = """\
George answered a question on this task.

The question: {title}

{body}

George's answer: {answer}"""
WAITING = """\
The question waiting for George: {title}

{body}"""
PUT_IT_TO_GEORGE = """\
accepting or refusing a proposal is George's: to have him decide one before this task goes on, put it to him in a \
question, board ask --proposal <rule>, and his answer accepts or refuses it"""
PUT_TO_GEORGE = "The proposals this question put to George, which his answer decides, as they stand now:"
PUT_ONE = "- {id}: {rule} ({standing})"
RULES = "The rules in force for this work. Each says how it is enforced; why each holds is on its area's page, Docs/Rules/<area>.md in the game repo."
RULE_AREA = "{area}:"
SANDBOXED = "shell commands run inside the sandbox"
TALK = """\
George opened this session to talk about the task below. Nothing here starts, ends or changes the task."""

