---
title: Question specification
description: What a question to George must contain, and what asking and answering do. Normative.
---

| | |
|---|---|
| Status | In force |
| Last verified | 2026-12-10 |
| Implementation | `board/questions.py` |
| Design | `engdocs/design/board.md`, section 5.5; `engdocs/design/adr/0031-an-answer-decides-the-proposals-its-question-puts.md` |

George reads a question on its own, often on his phone, with none of the session's context, and decides from it
alone. `board ask --rules` prints these rules and the template.

## 1. The rules a question must meet

- 1.1 The title must be one plain question ending in "?", with no task ids, file paths or code.
- 1.2 The body must have these sections in this order, each starting a line with its name: The problem; The
  choices (at least two, each on its own "- " line); Copied from PoE2 or not (each fact tagged "PoE2:", "Our own
  design:" or "Not checked:", or the words "PoE2 doesn't answer this"); My recommendation; If you change your mind
  later; What waits.
- 1.3 Task ids, file paths and code must appear only on one last line starting "References:".
- 1.5 The body, without the References line, must be 120 to 500 words.
- 1.6 A question may put to George proposals waiting for him (`board ask --proposal`), and only those: each must be a
  proposal he has neither accepted nor refused. Every proposal waiting for him that its References line names by its id must
  be one it puts to him.

## 2. Asking and answering

- 2.1 A question that breaks a rule is refused with every rule it breaks, and nothing is written.
- 2.2 Asking holds the task: it becomes asking, and can't start until every question on it is answered.
- 2.3 Answering stores the answer on the question and makes the task open again. The task goes back to the queue
  only as runner 8.5 says, and `board answer` runs a pass of it (runner 8.6).
- 2.4 An answer must have text, and a question can't be answered twice.
- 2.5 George's answer decides every proposal the question puts to him that is still waiting: each is accepted, as
  worded (rules 2.3), refused, or left waiting. An answer that leaves one undecided, names a rule the question does not
  put to him, or gives one two choices is refused, and nothing is written; so is one whose accepts can't all come into
  force. One he decided elsewhere meanwhile is left as it is.
- 2.6 `board show` gives each proposal a question puts to George with its words, what it replaces and how it stands
  now; so does the first message of the task's next session, under the question and its answer.
