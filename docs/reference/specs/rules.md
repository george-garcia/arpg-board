---
title: Rules specification
description: What a rule record is, who changes it, and how rules reach sessions, reviews and the game. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-10 |
| Implementation | `board/rules.py`, `board/export.py`, `board/rulecheck.py`, `board/batch.py`, `board/landing.py`, `board/page.py` |
| Design | `engdocs/design/adr/0016-rule-records.md`, `engdocs/design/adr/0028-george-accepts-every-sessions-rule.md`, `engdocs/design/adr/0029-an-accepted-rule-is-in-force-at-once.md`, `engdocs/design/adr/0031-an-answer-decides-the-proposals-its-question-puts.md` |

The words "must", "must not" and "may" are normative in this page.

## 1. What a rule is

- 1.1 A rule is one record: its area, its text, and why it holds or the decision that set it. Its area is George's
  direction or one a role reads. It may have a code (like LT18), a section, and how it is enforced: a named test, a
  named zone check, or judged.
- 1.2 An area's page is a view of the rules in force in that area, in its sections. It is never a record itself.

## 2. Who changes a rule

- 2.1 A rule George adds is in force at once. It retires the rule it replaces, and any rule in force under its code.
- 2.2 A rule a session writes, in any area, is a proposal of its task, in force only once George accepts it. A
  session never adds a rule and never accepts or refuses a proposal. It retires a rule only in its own role's areas,
  and the change names its task.
- 2.3 George accepts one proposal, in its words or reworded in his own, or every proposal of a task, or those a
  question put to him that his answer accepts (questions 2.5); or he refuses one, and it is dropped. An accepted
  proposal is in force at once, in the words he accepted, wherever it may be on the game's main as it stands (6.2),
  whether its task is open or closed. Only one whose task is still open and whose enforcement needs that task's
  unmerged work (its test is not on main yet, or a test there still names the rule it retires) waits, and comes into
  force when its task lands; a rule in force is not dropped when its task's pull request closes unmerged. Refusing a
  proposal enforced by a test of a task still open says that its branch must take the test's marker out.
- 2.4 A retired rule is no longer in force and can't be retired twice. Every version of a rule is kept.

## 3. When a task lands

- 3.1 When a task's pull request lands, the proposals George has accepted of it and of the review fixes whose work
  the merge took come into force. The rest stay proposals, waiting for him; those of a fix whose work the merge left
  out, or that closed as not done, are dropped. Where the pull request reached main by no batch of the board's (George
  merged it by hand), each accepted proposal is first checked against the game's main, as one he accepts is (6.2): one
  that fails goes back to him, and the Rules page says why.
- 3.2 When it is closed without merging, its proposals are dropped.
- 3.3 A task that ends with nothing to merge leaves its proposals for George. Those he accepted while it was open
  that waited for it to land come into force as it closes, as an accepted proposal of a closed task does (6.2), as
  they stand then: one he refused meanwhile stays dropped. One that may not yet waits for him again. George's accept
  or refuse waits while they do.

## 4. In the game

- 4.1 A batch for the game repo carries one generated commit (`reviews.md`, 3.9). In it is a page per area under
  `Docs/Rules/`, from the rules in force and the proposals George has accepted of the batch's members and of the
  review fixes whose work the heads it merges hold, the same tasks its landing brings into force. A proposal he has
  not accepted is on no page.
- 4.2 When the rules in force change, a batch carries the pages alone, ahead of any pull request waiting
  (`reviews.md`, 3.17). A page for an area with no
  rule left is removed.
- 4.3 A pull request is left out of a batch while a test marker it adds names a rule its batch's pages would not
  carry. While the rule is a proposal of its task, or of a fix whose work it carries, that George has not accepted, it
  waits for him, and takes no place in the batch: those behind it go on. Any other (one he refused) sets it aside
  until its branch changes, and its owner is sent a task to take the marker out.
- 4.4 A batch moves the game's main only while its rules pages are those the rule records give now; otherwise it is
  dropped and built again. The accepted proposals it carries come into force as main moves to it, before anything
  else is read back from GitHub. George's accept or refuse waits from the check of its pages until they are in force;
  that of a proposal the batch carries waits, should the pass stop after main moved, or GitHub answer its push with an
  error before main is read back, until a pass that reads main brings them in or drops the batch.

## 5. Sessions and reviews

- 5.1 A session's first message holds the rules in force for its role's areas and George's direction, and no others.
- 5.2 The reviewer is given the same rules, with the task's own proposals, and is told a change that breaks one is
  a finding.

## 6. The check

- 6.1 `board rules --check` fails a rule in force whose named test doesn't exist, a test whose own file doesn't
  name its rule (a marker elsewhere doesn't count), and a test that names a rule not in force.
- 6.2 A rule enforced by a test has a code, and is refused unless a test file defines the test and names the rule: in
  the board's copy of the game at main for a rule put in force at once (George's, or a proposal he accepts), and in the
  session's own workspace for a session's proposal, which may land with its task. A rule is not retired, nor replaced by one under another code, while
  a test on the game's main names it.
