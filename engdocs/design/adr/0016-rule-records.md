# 0016. A rule is a record; the game reads them as pages the batch writes

| | |
|---|---|
| Status | Accepted by George, 2026-12-08 |

## Context

The lighting skill was sorted statement by statement on 8 Dec 2026 (`migration/lighting-sort/`): of 1,433
statements, 493 are rules of the game, not craft. 296 of those copy a game page, 40 contradict one, and 157 exist
nowhere but the skill. Game rules belong to the game, and anything several sessions write must be a record in the
store, not a file (`docs/reference/specs/prose.md` 4.3). George also asked what keeps a rule enforceable: CLAUDE.md
enforces nothing, so every rule must say how it is enforced.

George, 8 Dec 2026: "1 and 2 approved", on the naming and the design below.

## Decision

1. **Naming.** Everything in the store is a **record**, the board's version of a bead. A **task** is the kind of
   record that is run. Rules, decisions and questions are kinds that are read. Records of one kind share one table.
2. **One rule is one record**, not one document. A rule states one thing that is true or false on its own, with its
   area (lighting, combat, direction ...), an optional code (LT18), the section it sits in, why it holds, and how it
   is enforced: a named test, a named zone check, or judged. A "rules page" is a view of the records of one area,
   never a record itself. Two tasks changing different rules never touch the same row, and each rule has its own
   history in Dolt.
3. **Who changes a rule.** George adds, accepts and retires rules, and his changes take effect at once. A session
   proposes; its proposal is attached to its task and comes into force when the task's pull request lands. A
   proposal may replace a rule, which is retired when the replacement comes into force. A task that ends with
   nothing to merge leaves its proposals for George to accept.
4. **The game reads rules as pages the batch writes.** The game repo and its CI can't reach the store. So when the
   board builds a batch for the game repo, it adds one generated commit: a page per area under `Docs/Rules/`, from
   the rules in force and the batch's own proposals. CI tests it with the code, and main only gets it inside a
   tested batch. When rules change and no pull request is waiting, a batch carries the pages alone. The pages are
   never edited by hand.
5. **Sessions and reviews are given the rules.** Each role names the rule areas its sessions get (`roster.toml`).
   The runner puts those rules in a session's first message; the reviewer is given them too, and a change that
   breaks one is a finding.
6. **A check holds rules and tests together.** A game test names the rule it enforces (`rule: LT18`). The board's
   check fails a rule in force whose named test doesn't exist, and a test that names a rule that isn't in force.

## Not decided here

- Values the game reads (the value bands, budgets) stay in the game's data files, changed in pull requests, until
  a real case shows a rule record should carry a machine-read value. The rule's text then says which file holds it.

## Consequences

- Rules are changed through `board rule` and the page, not a text editor.
- The copy on GitHub is as current as the last batch.
- A skill no longer restates a game rule; it points at the area's page.
