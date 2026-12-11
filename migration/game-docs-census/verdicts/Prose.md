# Verdict: Docs/Prose.md

- **Page:** `/home/george/dev/ARPG/Docs/Prose.md`. On disk it has 84 lines, from commit c0cdda973 (9 Dec). The on-disk checkout is **44 commits behind origin/main** (0606671e7, 10 Dec), and main's copy has 97 lines. Four commits since then changed the page or its checker (ebba01b2b parking lot, 22f33ff89, 90b1d6d5e, 3f5c8c401). The statements below come from the on-disk page. Each place where main's copy differs is marked **[main]** and checked against main (`git show origin/main:...`).
- **Usage:** 34 board sessions since 7 Dec and 9 files naming it (`_top_pages_census.json`), with 0 D-numbers. It is also read by every session: `.claude/hooks/prose.sh:13` puts sections 1 and 2 into each Claude session at start. It is the second of the two `LINE_PAGES` (`Tools/ci/check_prose.py:231`).
- **Purpose:** the game repo's policy on what may be written where: the home of each kind of statement, and the rules for pages, with the holder of each. Every session that writes in the game repo uses it, and `Tools/ci/check_prose.py` partly enforces it.
- **Checks run:** `python3 -B Tools/ci/check_prose.py` on the on-disk tree exited 0. `Tools/ci/test_check_prose.py` ran 86 tests, all OK. Main's tests were not run: running them would need main checked out, and this review is read-only.

## Statements checked

| # | Statement (short quote) | Kind | Status | Evidence |
|---|---|---|---|---|
| 0.1 | "applies the board's prose specification to the game" | fact (file) | VERIFIED | `arpg-board/docs/reference/specs/prose.md` exists |
| 0.2 | "Every rule below names how it is held" | fact (page) | VERIFIED | 2.1 to 2.12 each end with "Enforced by"; section 1's holder is 1.11 |
| 1.1 | Build/test/find lives in `AGENTS.md` and its "Read first" table | home ruling + file | VERIFIED | `AGENTS.md:8-26` |
| 1.2 | Standing direction lives in `Docs/Direction.md`, "Any other page" | home ruling + file | VERIFIED on main | Main's Direction.md has 25 lines and two sections. The on-disk copy (114 lines) still has `## Standing rules` at line 86, which conflicts with 1.3. The checkout is stale |
| 1.3 | Rules are records on the board, "read here as `Docs/Rules/<area>.md`" | home ruling + format | VERIFIED | `board/schema.sql:150` (rules table); `board/export.py:11,30-45`. Main's `Docs/Rules/README.md` lists "direction: 44 rules" (on disk: 1 rule). All 44 are in one area, so "one page per area" is one page |
| 1.4a | The maths pages are `CombatMaths.md`, `ItemMaths.md`, `SkillMaths.md` | file | VERIFIED | All three exist |
| 1.4b | Must not appear in "... skills" | ruling | STALE (George 10-11 Dec: roles have no craft skills) | Main still has 8 role skill folders under `.claude/skills/arpg-*`. Once they go, the word is dead |
| 1.5 | Specs live in `Docs/Specs/<domain>/` | file | VERIFIED | combat, encounters, itemization, skills |
| 1.6 | Engineering lives in `Docs/Engineering.md` | file | VERIFIED | Exists |
| 1.7 | "What is planned and what is parked": `ROADMAP.md`, `PARKING_LOT.md` | home ruling + file | WRONG on disk, fixed [main] | Main's 1.7 says parked work is deferred tasks on the board's page Parked. Main's `Docs/PARKING_LOT.md` is a stub saying the work moved |
| 1.8 | A piece of work is "The task on the board" | ruling | VERIFIED | Board tasks table; board AGENTS.md 0.1 |
| 1.9 | How work moves is "The board's code" | ruling | VERIFIED (judged) | Agrees with the board's AGENTS.md 0.2 |
| 1.10 | Decisions are "Decision records on the board", "Read by nothing as an instruction" | home ruling | VERIFIED | `board/schema.sql:139` decisions table. `Docs/Studio/DECISIONS.md` is not on main (it is still on the stale disk). The board can only add decisions: `board/records.py:92` and `board/importer.py:28` INSERT, and no code UPDATEs decisions, so changing one in place has no command |
| 1.11 | Section 1 is "judged in review" | holder | VERIFIED | `Tools/ci/prose_lines.toml:38-50` |
| 2.1 | "A statement appears once" | ruling | UNCHECKED | Judged; a whole-repo sweep is out of scope. The page itself breaks it [main]: 2.7 and 2.9 repeat the checker's matching rules, which `check_prose.py`'s docstring also states |
| 2.2a | "A number appears once" in its maths page or data file | ruling | UNCHECKED | Judged; would need a sweep of every page |
| 2.2b | Tests `TheCommittedBalanceReportIsCurrent`, `...Loot...`, `...DpsBench...`, `...SkillSweep...` | test names | VERIFIED (4/4) | `BalanceReportSnapshotTests.cs:21`, `LootReportTests.cs:27`, `DpsBenchToolsTests.cs:209`, `SkillSweepToolsTests.cs:253` (under `Assets/Tests/EditorTools.Tests/`) |
| 2.2c | "Generated pages under `Docs/Balance/` are reports" | fact (folder) | WRONG as a description of the folder | Main has 79 `.md` files there; 32 have a "generated" header in their first 4 lines. At least 47 are hand-written manifestos and test plans, many in folders named by task id. `make_balance_reports.sh` writes 4 pages |
| 2.3 | A rule is a record, "never into a page ..., a skill or a comment" | ruling | VERIFIED as ruling; "skill" STALE | Same as 1.4b |
| 2.4 | The board rewrites `Docs/Rules/` in every batch, so "a hand edit is lost" | fact (board) | VERIFIED in code | `board/batch.py:24` (WROTE); `board/export.py:94` (the tree holds only the board's files in that folder). That it happens on each live batch is not checked |
| 2.5a | Rule records "refuse a test or zone check without a name" | fact (board) | VERIFIED | `schema.sql` constraint rule_enforced; `board/rules.py:31` |
| 2.5b | ... "and a test that the game's main does not define in a file naming the rule" | fact (board) | VERIFIED | `board/rules.py:56-67` (`_held`). It reads the checkout the rule will be held in, which is not always main |
| 2.5c | A rule naming no enforcement shows "not yet named" | fact (board) | VERIFIED | `board/export.py:41` |
| 2.6a | Test `Prose26RulesAndTheirTestsAreHeldTogether`, read "against the rules pages under `Docs/Rules/`" | test + behaviour | VERIFIED | `test_check_prose.py:436`; `check_prose.py:559-617,665-666` |
| 2.6b | It runs "at every commit and in CI" | fact | VERIFIED | `Tools/ci/pre-commit`; `.git/hooks/pre-commit` ("Put here by the board"); `tests.yml:58-65` inside job `core` |
| 2.6c | A test naming a rule not in force fails "on the board's batches only" | behaviour | VERIFIED | `check_prose.py:613-621` (`GITHUB_HEAD_REF` starting `batch/`) |
| 2.6d | "a marker elsewhere in the same file satisfies it" | behaviour | VERIFIED | `check_prose.py:601-612` (markers matched by file) |
| 2.7a | Test `Prose27LinePagesCarryNoRetiredIds` | test | VERIFIED | `test_check_prose.py:511`; regex at `check_prose.py:254` |
| 2.7b | "a decision number the board writes into a `Docs/Rules/` page" | fact (board) | VERIFIED (mechanism only) | `board/export.py:43` writes "set by decision <id>" only when a rule has no why. None of main's 44 rules has one |
| 2.7c | "Older hand-written pages still carry such ids" | fact | VERIFIED | On main, 504 `.md` pages under `Docs/` cite D-numbers (3,871 citations). 314 of them cite a decision `_replaced_decisions.json` lists as replaced (1,031 citations) |
| 2.7d [main] | Test `Prose27AddedLinesCarryNoIds` in "Core rules (.NET)", on added lines of hand-written pages and of skills in `.claude/skills/` and `Tools/dream-loop/` | test + paths | VERIFIED | Main's `test_check_prose.py:602`; both folders exist on main. The skills part is STALE by the 10-11 Dec ruling |
| 2.7e [main] | "The generated pages (`Docs/Rules/`, `Docs/Balance/`, `Docs/BalanceLog/` and the pages the board writes) are left out" | behaviour | VERIFIED as code, WRONG as classification | Main's `check_prose.py:572-573` exempts all of `Docs/Balance/`, which leaves at least 47 hand-written pages unchecked (2.2c) |
| 2.8a | "`AGENTS.md` stays under 80 lines" | fact | VERIFIED | 56 lines; `check_prose.py:61,78-83` |
| 2.8b | Test `Prose28AgentsMdStaysUnder80Lines` in "Core rules (.NET)" | test + CI | VERIFIED | `test_check_prose.py:39`; `tests.yml:29` (job name), `:58-65` |
| 2.9a | Test `Prose29ReadFirstTableIndexesEveryDocsPage`, one step, a folder covers its pages, never a URL, code or comment | test + behaviour | VERIFIED | `check_prose.py:152-217`; tests at `test_check_prose.py:55-300`, all passing |
| 2.9b | `NOT_FOR_AGENTS` in `check_prose.py` | file/const | VERIFIED | `check_prose.py:65-67` (one page, which exists) |
| 2.10a | Task state, answers, rules and decisions are records | ruling | VERIFIED | Board schema tables |
| 2.10b | Generated pages are "(`Docs/Rules/`, `Docs/Balance/`)" | fact (list) | WRONG (incomplete), also on main | Missing `Docs/BalanceLog/` (ADR 0027; `board/balance.py:2`) and the PoE2 ledgers `Docs/Reference/PoE2/*-ledger.md` (ADR 0026; `board/export.py:3,17`). Main's checker lists both (`check_prose.py:572-573`). `Docs/Balance/` is mostly not generated (2.2c) |
| 2.11a | A line is a paragraph, list item or table row; its id is its leading number | behaviour | VERIFIED | `check_prose.py:252,258-330` |
| 2.11b | Markers `line: <page> <id>` in a Python docstring or a C# `//` comment above attributes | behaviour | VERIFIED | `check_prose.py:253,255`; `test_check_prose.py:376-416` |
| 2.11c | `prose_lines.toml`, `BOUNDARIES`, `LINE_PAGES` | files/consts | VERIFIED | `prose_lines.toml`; `check_prose.py:231-250` |
| 2.11d | Test `Prose211EveryLineIsHeld` | test | VERIFIED | `test_check_prose.py:324` |
| 2.12 | Test `Prose212NoSectionIsNotYetEnforced`, on every page under `Docs/` and `AGENTS.md` | test + scope | VERIFIED | `test_check_prose.py:482`; `check_prose.py:466-475,661-662` |
| hook | Sessions are given sections 1 and 2 (boundary "prose hooks") | fact | VERIFIED on disk; UNCHECKED on main | `.claude/hooks/prose.sh:13`; the test `SessionsKnowTheRules...` passes on disk. Main's page grew by 13 lines, and its size limit was not run there |

**Counts:** VERIFIED 37 · WRONG 4 (1.7 on disk; 2.2c; 2.7e's classification; 2.10b) · UNCHECKED 3 (2.1, 2.2a, the hook's size on main). Three more statements are marked STALE under George's 10-11 Dec ruling (1.4b, 2.3's "skill", the skills part of 2.7d); they are counted as VERIFIED for what they say today.

**George's rulings and old process:** the page carries no D-numbers. No statement cites a replaced decision. It has no beads, STUDIO_PLAN, producer, gates or cycles. The history it carries is one sentence: "Older hand-written pages still carry such ids; they are cleared when the page is next changed". It is accurate (2.7c), but it is a pending to-do. A to-do belongs on the board as a task, which is this page's own 1.8 and 2.12.

## Problems found

1. **The checkout under review is stale.** Main's page differs in 1.7, 2.7 and 2.9, and the on-disk `Docs/Direction.md` still has a "Standing rules" section that main has dropped. Any work on this page must start from origin/main.
2. **Skills as a place to write.** 1.4, 2.2, 2.3 and main's 2.7 (which scans `.claude/skills/` and `Tools/dream-loop/`) treat skills as a home that must not copy rules or numbers. George ruled on 10-11 Dec that roles have no craft skills. These mentions go when the 8 `.claude/skills/arpg-*` folders go. `Tools/dream-loop/` is a tool's skill, not a role's, so George must say whether it stays in 2.7's scope.
3. **Records missing from section 1 and 2.10.** The PoE2 ledgers (one record per entry, ADR 0026) and the balance log (ADR 0027) are board records the batch writes into the game. Section 1 gives neither a home, and 2.10's list of generated pages leaves them out, although main's checker already knows both.
4. **`Docs/Balance/` is called generated, but most of it is not.** At least 47 of its 79 pages are hand-written manifestos and test plans, many in folders named by task id. Main's checker exempts the whole folder from 2.7, so task ids in those pages are never failed. The fix belongs in the checker: list the generated report pages by name instead of exempting the folder. The hand-written pages there need their own verdicts.
5. **The page restates the checker [main].** Main's 2.7, a 20-line item, and 2.9 spell out regex-level matching rules (HTML element names, placeholders, "a `D`, a number and a lower-case letter"). `check_prose.py`'s docstring states the same rules. Under the page's own 2.1 and the board's rule that behaviour lives in code, the page should give the rule and name its test, and the script should hold the detail.
6. **Decisions changed in place, which the user asked about, with evidence:**
   - The old append-only log replaced or amended 167 of its decisions with later ones (`_replaced_decisions.json`).
   - On main, 314 hand-written pages still cite a replaced decision, 1,031 times. A reader who follows such a citation lands on a ruling that is no longer in force. This is the cost of appending plus citing by number.
   - The page already blocks this coupling. 1.10 says no page reads a decision as an instruction. 2.7 bans decision numbers in hand-written pages, and it is enforced on added lines on main. 2.7 also makes the Rules pages show a decision only through the board's own record.
   - So changing a decision in place is safe for pages that follow this page, and it is what this page implies. The page needs no "append" clause, and none should be added. How decisions are kept is board behaviour, so under the page's own 1.9 it is not this page's to state.
   - The board, though, cannot do it today. The `decisions` table has no edit path (INSERT only, in `records.py` and `importer.py`). Rules are replaced by a new record (`rules.replaces`, `board/rules.py:51-53`), so a rule's id changes. That is a gap in the board's code, not in this page.
7. **Overlapping homes for "what is planned".** 1.2 gives Direction "what we build, in what order, what is on hold". 1.7 gives ROADMAP "what is planned". 1.8 makes each piece of work a board task, and parked work is now board tasks. Three homes for order and plan can drift apart. Which one wins is judged.
8. **A pending to-do inside a rule.** 2.7's "cleared when the page is next changed" is work still to do, which by the page's own 1.8 and 2.12 is a task on the board.

## Verdict: REWRITE

Keep the purpose: the game repo needs one page saying where each kind of statement lives. Every session reads it, and the checker and its 86 tests hold most of its rules accurately. Its code-backed claims check out: 37 VERIFIED, and every named test, constant, file and boundary exists. Its errors are about what lives where, not about the checker. Change, starting from origin/main's copy:

1. Drop "skills" from 1.4, 2.2 and 2.3. Narrow 2.7's skills scope once the role skills are removed, and get George's ruling on `Tools/dream-loop/`.
2. Add homes in section 1 for PoE2 ledger entries and balance log entries (board records), and add `Docs/BalanceLog/` and the board-written ledgers to 2.10's list of generated pages.
3. Stop calling `Docs/Balance/` generated. Name the generated report pages, and change `GENERATED_FOLDERS` in `check_prose.py` to match (a code change). The hand-written balance pages need their own verdicts.
4. Cut 2.7's and 2.9's matching detail down to the rule and its test name; the checker's docstring keeps the detail.
5. Move 2.7's "cleared when next changed" to a board task.
6. Settle which of 1.2 and 1.7 owns order and plan, or say how they split.
7. Add nothing on appending decisions. Changing a decision in place is supported by 1.10 and 2.7 as written. What is missing is a board command to edit a decision record, and a rule replacement that keeps the rule's id; both are board work, not this page's.
