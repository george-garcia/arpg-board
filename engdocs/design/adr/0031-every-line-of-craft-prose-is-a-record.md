# 0031. Every line of craft prose is a record George reviews

| | |
|---|---|
| Status | Proposed, 2026-12-10; accepted when George merges the pull request that brings it |

## Context

The prose gate holds a skill's files, each role's identity and AGENTS.md's lines as "judged": 234 lines, 217 of
them skill files. Nothing records that George judged any of them, and the gate counts them as held. An audit of
10 Dec 2026 found the skills hold George's rulings, decisions, how work moves and copied game numbers, none of it
caught, because no check can read what a sentence means. A session can also change a skill file in a pull request
that only a reviewer reads.

Rules already have the life George can trust (`adr/0016`, `adr/0028`, `adr/0029`): one record per statement, a
session only proposes, nothing is in force until he accepts it, he rewords, refuses or retires any of them, and
every version is kept.

George, 10 Dec 2026: "what I can do is regularly check the rules as long as they are in the board the way the rules
are now every rule, every line of prose can be rejected/retired from the board. I can edit them myself", and "yes"
to the recommendation below.

## Decision

1. **A line of craft prose is a record**: the rule record, with a kind, `rule` or `craft`. A craft record's area
   is the role whose skill it belongs to, its section is the file in that skill (`SKILL.md`,
   `references/rig.md`), and it has a place in that file. Its text is one block of the file, word for word: a
   paragraph, a list item with what is indented under it, a heading, a table, or a fenced block.
2. **The skills are imported word for word, in force, and marked not yet reviewed by George.** Every markdown file
   under `skills/` is split into its blocks. The import writes nothing unless every file, written back from its
   records, is the same as the file it came from, byte for byte. Files that are not markdown (the JSON and
   `area.env` templates) are data and stay files.
3. **Sessions get their skill from the records.** At the start of any session of a role (a task's, `board as` or
   `board talk`) the board writes the role's skill folder
   from the records in force, with its data files, into the run's own folder outside the workspace, and gives its
   `SKILL.md` as the system prompt file, as now (`adr/0005`). Front matter is a block like any other. The skills'
   markdown files leave the repo; one put back fails the prose gate.
4. **George reviews on the page.** For each role: its lines not yet reviewed, in file order, each with **Accept as
   is**, **Reword**, **Retire** and **Make it a rule**. Accepting marks it reviewed by him. Rewording puts his words
   in force and keeps the old ones in its history. Retiring takes it out of force. **Make it a rule** proposes a rule
   in one of the role's rule areas, in the same words, replacing the line: the line stays in the skill until he
   accepts the rule, and is retired then. He can also add a line anywhere, in force at once.
5. **A session only proposes** a craft line, in its own role's skill: a new line after a given one, or new words
   for one. It is in force only once George accepts it, as a rule proposal is. There is no skill file left for a
   session to edit.
6. **A role's identity is a craft record** of that role, in the section `identity`, reviewed the same way.
   `roster.toml` keeps everything else about the role.
7. **AGENTS.md stays a file**, because Claude Code reads it from the checkout. Every line still held as "judged"
   (AGENTS.md's, and named text no test holds) names in `checks/lines.toml` who judged it, the date and a hash of
   its words; the gate fails it once its words change. A line with no recorded judgement is listed as not yet
   judged, never as held.
8. **The review prompt no longer points the reviewer at the QA skill's review method**, which grades on a scale of
   its own: how a reviewer grades lives only in the review prompt (`prose.md` 1.10). The QA skill stays a craft of
   the QA role's sessions.
9. **What the page shows him is what is unreviewed.** Every count of lines held only by "judged" or not yet
   reviewed is on the page, so nothing claims a check that did not happen.

## Not decided here

- What a skill may say where `docs/reference/specs/prose.md` and `adr/0011` disagree (whose decision something
  is, and how work is routed, in a skill). George's review of each line settles each line; the spec's wording is
  his to settle separately.
- Moving each area's rulings out of the skills into rule records continues by the method of the lighting sort;
  **Make it a rule** is the same step done one line at a time.

## Consequences

- About 8,200 lines across nine skills, from 72 (producer) to about 2,100 (game design), wait for George's review.
  They stay in force while they wait, as the skills are today.
- `checks/lines.toml` loses its 217 skill entries; the prose spec's sections 1 and 2 change to say craft lives in
  craft records, and its rule 2.8 to say a craft line is held by George's review.
- The store's rules gain a kind, a place in a file and when George reviewed one (a schema migration). Every
  reader of rules (the rules pages the batch writes, a session's first message, the review prompt, `board rules`
  and the check) reads only the kind `rule`.
- A skill's text changes only through `board` and the page, as a rule's does.
