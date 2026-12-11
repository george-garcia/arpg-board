# The game's documents: a census (11 Dec 2026)

Every file under the game repo's `Docs/` (`/home/george/dev/ARPG`, main as of 11 Dec 2026), as data, for the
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

## What it shows (11 Dec 2026)

- **9,242 files, 3.6 GB.** 4,859 are images and video (2.4 GB): captures and references. 1,363 are markdown.
- **Where they are:** `Studio/research` 4,040 files; `Act 1 scenes/waterlogged culverts` 2,191 (1.5 GB);
  `Studio/tech` 1,908; `Reference/PoE2` 326; `Specs` 556 (skills 259, itemization 214, combat 79, encounters 4);
  `Balance` 154; 18 pages at the top level.
- **Named by nothing:** 7,404 files, 445 of them markdown.
- **Touched by a session:** 70 files. The top-level pages carry most of it: `Prose.md` 34 sessions, `Project.md` 25,
  `Direction.md` 22, `CombatMaths.md` 20, `Engineering.md` 19, `ArtStandards.md` 15, `ItemMaths.md` and
  `SkillMaths.md` 14 each, `PARKING_LOT.md` 14.
- **D-numbers:** 513 markdown files cite them. `CombatMaths.md` cites 121, `BalanceLog.md` 114.
- **Age:** 1,497 files last changed in October, 7,287 in November, 457 in December.

## What comes next

A verdict per file or per group, each with its reason: kept (with its home and what it is for), merged into another,
rewritten, or retired (git keeps it). A kept page's claims are checked, not taken as written; `Direction.md` among
them, which grew from questions the craft skills raised and is not yet a GDD.
