# 0034. The prose rules are retired

| | |
|---|---|
| Status | Proposed, 2026-12-11; accepted when George merges the pull request that brings it |
| Replaces in part | `adr/0003` (the gate and its lines; one home for each kind of record stays) |

## Context

Since phase 1 the board has had prose rules: what may be written where, enforced by a gate (`adr/0003`). They grew
with every failure they missed. On 11 Dec 2026 they were, in this repo, `docs/reference/specs/prose.md` (18 rules),
`checks/prose_gate.py` (459 lines), `checks/lines.toml` (248 lines held), a pre-commit hook in both repos and a
hook putting the prose pages into every Claude session; in the game, `Docs/Prose.md` (12 rules),
`Tools/ci/check_prose.py` (961 lines), its 991 lines of tests and `Tools/ci/prose_lines.toml`. 39 commits since
1 Nov 2026 changed them.

A check reads words, not what they mean. The gate passed while the audit of 10 Dec 2026 found George's rulings,
PoE2's facts and task instructions throughout the skills, and it held 234 lines as "judged" with no record that
anyone judged them (`engdocs/design/redesign-findings-2026-12.md` 2.3). A passing gate read as proof that the prose
was right.

George, 11 Dec 2026: "most of the checks can't really guard against prose because code checks can't understand
meaning in prose. That's why we kept adding more and more checks that still couldn't understand meaning." And: "If
we can guide direction through code then the redesign can keep things minimal. I don't think we need them at all
anymore."

## Decision

- Retired, in both repos: the prose pages (`docs/reference/specs/prose.md`, the game's `Docs/Prose.md`), their gates
  (`checks/prose_gate.py`, the game's `Tools/ci/check_prose.py` but for the check below), the lists of lines and what
  holds them (`checks/lines.toml`, `Tools/ci/prose_lines.toml`), the pre-commit hooks that run the gates, the hooks
  that put the prose pages into sessions, and the ids and holders of lines of prose.
- Kept, because it is code that holds George's rules, not a rule about prose: a rule record that names a test is held
  only while the game defines that test and the test names the rule (the game's `Tools/ci/check_rule_tests.py`, which
  the board's batches rely on). Rules and decisions stay records in the store.
- Specs stay as pages that say what the board does. The tests are what hold it; nothing checks that a test names a
  spec's rule.
- Agent-facing prose is kept small by three things in place of rules:
  - **Few places.** A session is given only its role's identity, its skill, its task, the rules in force, the board's
    messages and its repo's `AGENTS.md`. The runner builds that in code; nothing else reaches it unless linked from
    these.
  - **George merges every change to them.** The paths that hold what a session or a reviewer is given wait for his
    merge (`board/landing.py` `GEORGE_MERGES`): in this repo `roster.toml`, `skills/`, `AGENTS.md`, `CLAUDE.md`,
    `board/messages.py`, `board/questions.py` and `board/reviews.py`; in the game, `AGENTS.md`, `CLAUDE.md` and
    `.claude/skills/`. A person who reads meaning sees each change.
  - **Results.** A skill is worth its words when work done with it beats work done without it, as the Keth floor test
    of 11 Dec 2026 compared.

## Consequences

- The design's goal G10 is held by the landing's list: a pull request that changes a skill waits for George. Its
  section 6 says skills are judged by George and by results; section 8 loses the row of rules without enforcing code.
- The runner spec's rule 2.9 (a prose check at every commit) is retired, and the board no longer installs a
  pre-commit hook.
- Docs read by no session may drift; reviews and George's census of the game's pages are what catch it.
