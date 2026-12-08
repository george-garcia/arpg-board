# 0020. Reviews grade by the input real users would write, and read the author's answer to each finding

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

- The scale the reviewer grades by said nothing about how plausible an input must be. On a check over the repo's
  own documents a reviewer can always build one more input that defeats it, and grade it a blocker. On 8 Dec 2026
  t-cvt5 (the game's docs index check, pull request 1244) was stuck after 5 rounds and again after 7, the last P1
  being a link written as `//Docs/B.md`. George, the same day: documents and rules are to be treated the way a .md
  file would be; the rule records live in SQL only because parallel sessions write them.
- A review judged the whole asked work, even where the task had split part of it off. t-4hn5 split its hooks into
  t-vqas and its skills into t-jgsd, and both of its review rounds reported them as open P1 findings (f-26wg,
  f-8s8x), which alone would have left it stuck at the round limit.
- A fixing session could answer only in one free-text outcome, which the reviewer read and could set aside: in
  t-4hn5's round 2 the reviewer wrote "The author reports deferring them to t-vqas" and kept f-26wg open.
- The review prompt had a row of the prose spec (1.10), but the prose gate did not read it.

## Decision

- The scale, in the review prompt only, gains: grade a finding by what it does with input the people and sessions
  who use this would actually write. A defect only an input built to defeat it can reach is P3, unless the change
  guards against someone hostile (security, untrusted input from outside, money). A check over the repo's own
  documents, rules or records guards against honest mistakes, as a review of a .md page would.
- The review prompt lists each task the reviewed task split into (origin split): its title, its body and why it was
  split off, and says that a part of the asked work one of them holds is not a finding.
- A fixing session answers each finding it was sent by its id, with `board done --answer`: fixed, does not apply
  (with why), or held by a split-off task (naming it). It can't be recorded done until every one is answered.
  - Held by a split-off task is settled by code: the named task must exist, have the reviewed task as its parent
    and origin split. Then the finding moves to it, accepted, as minor points move to their follow-up, and no longer
    holds the pull request. Any other task is refused.
  - Fixed and does not apply change no state. The reviewer reads each answer beside its finding and judges it. The
    author never marks its own finding resolved.
  - A finding sent back again loses its answer until the next fix answers it.
- The answer is two columns of the finding (schema 6), not a new kind of record.
- The prose gate reads the review prompt's named text as it reads skills and identities: no board command,
  task-handling wording, task id or decision id (prose 3.1, 3.3).

## Consequences

- A check over the board's or the game's own documents is no longer held for rounds by inputs nobody writes. A
  finding a hostile input reaches in code that does guard against one keeps its grade.
- A task that splits is reviewed on what it kept. What it split off is reviewed when that task's own pull request
  is.
- A fix task George closes by hand, outside a session, need answer nothing; the reviewer is told no answer was
  given.
- The words a session is given about `--answer` are named text in `board/messages.py`, shown only to a fix task's
  session that was sent findings.
