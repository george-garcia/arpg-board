# The game's documents: a census (11 Dec 2026)

Every file under the game repo's `Docs/` at GitHub's main (commit `0606671e7`, 10 Dec 2026), measured in the board's own copy of the game (`~/dev/arpg-workspaces/game-main`); the checkout at `~/dev/ARPG` is 44 commits behind and was not used, as data, for the
inheritance census George asked for: the team has been replaced, and what was done right is kept, what was not is
replaced. Nothing here is a verdict yet; it is the evidence the verdicts are made from. Read by no session.

## Files

- `census.csv`: one row per file. Columns: `path`; `group` (its first two folders under `Docs/`); `kind` (its
  extension); `bytes`; `last_changed` and `last_commit` (git); `commits` (how many commits touched it);
  `pointed_at_by` (how many other text files of the repo name it); `sessions` (how many board sessions touched it in
  a tool call); `generated` ("yes" when its head says it is generated or not to be edited by hand); `d_numbers` (how
  many times a markdown file cites a D-number).
- `groups.json`: the same, summed by group.

## How each column was measured, and its limits

- **pointed_at_by** counts the text and code files of the game repo (`.md`, `.cs`, `.py`, `.yml`, `.yaml`,
  `.toml`, `.txt`, `.sh`, `.hlsl`, each under 1 MB; 6,180 files) that name the file by a path that resolves to it:
  from the naming file's folder, from the repo's root, or from `Docs/`. Files under `Docs/Act 1 scenes/` are not
  scanned as namers, so a zone file named only from inside its own zone folder counts 0. A bare name with no folder
  is not counted.
- **sessions** reads the board's session logs on this machine (`~/.local/state/arpg-board/runs/`, 223 sessions since
  7 Dec 2026): a session counts when any of its tool calls names the file's path. Sessions of the retired studio left
  no such log, so older use is not seen.
- **generated** reads the first 4,000 characters only.

## What it shows (main at `0606671e7`)

- **9,240 files, 2.6 GB.** 4,859 are images and video (2.4 GB): captures and references. 1,362 are markdown.
- **Where they are:** `Studio/research` 4,039 files; `Act 1 scenes/waterlogged culverts` 2,191 (1.5 GB);
  `Studio/tech` 1,908; `Reference/PoE2` 326; `Specs` 556 (skills 259, itemization 214, combat 79, encounters 4);
  `Balance` 154; 18 pages at the top level.
- **Named by nothing:** 7,415 files, 457 of them markdown.
- **Touched by a session:** 69 files. The top-level pages carry most of it: `Prose.md` 34 sessions, `Project.md` 25,
  `Direction.md` 22, `CombatMaths.md` 20, `Engineering.md` 19, `ArtStandards.md` 15, `ItemMaths.md`,
  `PARKING_LOT.md` and `SkillMaths.md` 14 each.
- **D-numbers:** 507 markdown files cite them. `BalanceLog.md` cites 114; `CombatMaths.md` none (cleared on main).
- **Age:** 1,496 files last changed in October, 7,280 in November, 464 in December.

## The 18 top-level pages: verdicts (11 Dec 2026)

Ten read-only reviewers checked every page's claims against the game at main (the board's copy), the client readings,
the decisions D-001 to D-899 and the rules in force; their reports are in `verdicts/`, one per group of pages, each
claim with its evidence. Eight of their load-bearing claims were checked again by hand and all eight held.

| Page | Verdict | Verified | Wrong | Unchecked |
|---|---|---|---|---|
| `Direction.md` (and the 44 direction rules) | REWRITE | 13 (rules 22) | 6 (rules 6) | 2 (rules 16) |
| `CombatMaths.md` | REWRITE | 90 | 18 | 13 |
| `ItemMaths.md` | REWRITE | 52 | 9 | 10 |
| `SkillMaths.md` | REWRITE | 39 | 31 | 10 |
| `Engineering.md` | REWRITE | 119 | 11 | 15 |
| `Project.md` | SPLIT (repo map kept; CI half rewritten) | 59 | 16 | 12 |
| `Content.md` | REWRITE | 41 | 2 | 8 |
| `ArtStandards.md` | SPLIT, then retire (rules to records) | 30 | 1 | 11 |
| `Assets.md` | SPLIT (ledger and intake kept) | 26 | 9 | 7 |
| `AreaMechanics.md` | REWRITE | 49 | 25 | 8 |
| `ROADMAP.md` | REWRITE | 17 | 10 | 6 |
| `PARKING_LOT.md` | RETIRE | 2 | 0 | 1 |
| `Design.md` | RETIRE | 9 | 3 | 1 |
| `BalanceLog.md` | RETIRE (after re-pointing BL-001 to BL-061) | 51 | 11 | 10 |
| `SkillFx.md` | RETIRE | 71 | 25 | 14 |
| `SkillFxBrief.md` | RETIRE | 7 | 4 | 3 |
| `VfxReference.md` | RETIRE | 7 | 5 | 17 |
| `Prose.md` | REWRITE (from main's copy) | 37 | 4 | 3 |

No page is kept as it is. Six are retired, three split, nine rewritten.

## What comes next

A verdict per file or per group, each with its reason: kept (with its home and what it is for), merged into another,
rewritten, or retired (git keeps it). A kept page's claims are checked, not taken as written; `Direction.md` among
them, which grew from questions the craft skills raised and is not yet a GDD.
