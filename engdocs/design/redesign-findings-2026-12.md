# Redesign findings, 10 to 11 December 2026

What George and Claude found and decided over 10 and 11 Dec 2026, before redesigning the board's skills and crafts,
the game's direction (a GDD) and the pipeline from a zone's brief to a finished zone. It is a record for George to
read and decide from. No session is given it, and it states no rule: rules are records, decisions go to ADRs once
settled.

## 1. Decisions taken

| # | Decision | George's words, date | Where it stands |
|---|---|---|---|
| 1.1 | A question can put rule proposals to George, and his answer accepts, refuses or leaves each. This ends the loop where one decision was asked three times (t-3wrh) | "just run it and open up the PR", 10 Dec | PR 116 (ADR 0031 there): full suite and prose gate pass on the merged branch; waiting for CI and George's merge |
| 1.2 | The prose gate reads a table of words (a dict, list, tuple or set) as a line, which a test must hold | "make the proper changes to the PR", 10 Dec | In PR 116 |
| 1.3 | Craft prose does not become records George reviews line by line (the withdrawn ADR in PR 119) | "8200 is a lot to review manually", 10 Dec | PR 119 closed |
| 1.4 | No role has a craft skill. What the skills held of value moves to its home; quality comes from loops the code runs; craft returns only on evidence | "agreed", 10 Dec | ADR 0032, PR 122, held until this redesign settles |
| 1.5 | The rules are extracted from the skills before the skills are dropped | "extract the rules first", 10 Dec | Eleven tasks drafted, not filed; held (section 4) |
| 1.6 | The game copies all of PoE2's technologies: GI the way PoE2 does it, and the rest, ported to Unity | 10 Dec | Already George's direction in rule r-pkdq ("built now and in full") |
| 1.7 | Ours, not PoE2's: the story, characters, classes and feel; items, skills, gems, effects and VFX, audio and UI. Items and gems follow PoE2's guidelines and keep the same simple fields, with our own content | 11 Dec | Not yet a rule record or a page |
| 1.8 | A light GDD is wanted: it is the direction, covers every PoE2 system or field, says whether we copy it or what we do with it, and names the technologies taken from PoE2 | 11 Dec, as thoughts | Format open (section 5) |
| 1.9 | Restarting intakes, or the game, is acceptable if it serves the redesign | 11 Dec | See 3.2: the rendering intake should not be restarted |

## 2. What was found about the board

### 2.1 The craft skills

- Nine skills, about 8,200 blocks of markdown (one per paragraph, list item, heading, table or code block): game
  design 2,149, technical art 1,400, environment art 1,087, gameplay engineering 904, lighting 862, level design 719,
  image generation 639, QA 400, producer 72. All nine are still in `skills/` and loaded into every session of their
  roles.
- **Sessions barely use them.** From the board's session logs (223 logged, read 10 Dec):

  | Role | Work sessions | Opened a skill reference | Reads of the game's `Docs/` |
  |---|---|---|---|
  | technical-art | 16 | 11, mostly `budgets.md` (the game's numbers) | 165 |
  | lighting | 15 | 5 | 75 |
  | game-design | 8 | 3 | 61 |
  | producer | 27 | 2 | 174 |
  | gameplay-engineering | 3 | 0 | 1 |
  | qa | 1 | 0 | 0 |

  Each skill's `SKILL.md` was in every session's context; its effect was never measured.
- **An audit of every line** (11 read-only auditors, 10 Dec; the reports are in
  `/home/george/dev/prose-audit-2026-12-10.md`, outside both repos) found the skills hold George's rulings, PoE2
  readings and the game's numbers copied from its pages (several already stale or contradicting each other), how work
  moves, decisions and their history, pointers into the retired `arpg-*` skill folders, and generic advice. Its
  findings were not each verified, and they overcount: many lines it called violations are allowed by ADR 0011 (whose
  decision something is, and routing, as craft).
- **PoE2 baselines live only inside skills**, and are lost when the skills are dropped unless moved first:
  `game-design/references/combat-progression/poe2-baseline.md`, `encounters/poe2-encounter-baseline.md`,
  `itemization/poe2-item-baseline.md`, `skills-and-gems/poe2-gem-baseline.md`,
  `gameplay-engineering/references/poe2-model.md`, `lighting/references/poe2-model.md` and
  `level-design/references/poe2_zone_sizes.json`.
- **The pilot of a line-by-line pass** on the QA skill (two independent classifiers) agreed on 367 of 400 blocks, but
  both made the same mistakes from one shared rubric: agreement showed consistency, not correctness. A sample checked
  by hand is what found it.

### 2.2 Rules

- The store holds rules in one area only: **direction**, 44 in force and 24 retired (11 Dec). No other area has a
  rule record, proposed or in force.
- **Lighting's rules never reached the store.** Its sort wrote records in `migration/lighting-sort/`, but applying
  them is t-n2jm, which is Ready and has never started. PR 107's title says it took the rules out of the skill; it did
  not touch `skills/lighting/`. t-n2jm's body still says to keep the craft in the skill, against decision 1.4.

### 2.3 Prose and its checks

- The prose gate held 234 lines as "judged" (217 of them skill files) without any record that George judged them.
- Its task-wording check (3.1) misses most task-handling wording ("explicit yes", "done when", "who decides").
  Bare four-letter ids from the old board pass. Board commands are checked only in `board/messages.py`, while the
  page heads the board writes into the game and the task bodies `reviews.py`, `landing.py` and `batch.py` write
  inline name commands too. Words kept in tables passed unseen (fixed in PR 116, decision 1.2).
- **Verified defects:** the review prompt tells the reviewer to use `skills/qa/references/review-method.md`, which
  grades on S1 to S4 against the prompt's own P0 to P3; a question that follows the template's "PoE2: ... (read from
  <file>...)" line is refused by rule 3; `docs/runbooks/runner.md` still describes a session's rules as in force
  when its task lands (ADR 0017, replaced by 0028 and 0029); runner spec 4.1 lists the wrong commands a session may
  run (it leaves out `check`, `rule`, `balance` and `ledger`, which `board/session.py` lets a session run).

### 2.4 George's decisions (the D-numbers)

Imported on 11 Dec into the board's decision records under their own numbers (PR 126); the store holds 907
decisions with d-900 to d-904.


- `Docs/Studio/DECISIONS.md` holds D-001 to D-899 (11 Dec): 289 rows mention PoE or PoE2, 229 supersede an earlier
  row. D-numbers are cited 6,487 times across 857 files of the game repo.
- **The log is git-ignored**: a view the old studio generated from its decisions store, which is retired. The 899
  decisions exist only in that untracked file on this machine. A copy was made on 11 Dec at
  `/home/george/dev/decisions-D001-D899-backup-2026-12-11.md`. The board's own decision records hold three.
- What they solved: a ruling of George's has one id, his words and a date, so a later proposal finds the precedent
  instead of asking him again, and a reversal names what it reverses. Most of them settle where the game departs
  from PoE2, or what to do where PoE2 has no answer.
- What went wrong with them: pages cite them as instructions (6,487 times), so a page depends on a log no session
  reads; and a decision that something holds is a rule in force written as history.

### 2.5 The game's documents

- `ARPG/Docs` holds 9,242 files (11 Dec): `Studio` 5,949 (the old studio's research, designs, captures and process),
  `Act 1 scenes` 2,191, `Specs` 556, `Reference` 366, `Balance` 154, 18 pages at the top level.
- In every session the board has logged, a tool call touched 137 distinct files under `Docs/`. The most used:
  `Prose.md` (34 sessions), `Project.md` (25), `Direction.md` (22), `CombatMaths.md` (20), `Engineering.md`
  (19), the lighting rules page (16), `ArtStandards.md` (15), `Reference/PoE2Sources.md` (15).
- `Direction.md` is the page closest to a GDD today.

## 3. What was found about the game's PoE2 knowledge

### 3.1 What is read from the client

- **Rendering:** `Docs/Reference/PoE2/rendering.md` and seventeen parts in `rendering/`: the whole renderer read
  from the installed client, build 0.5.5.10, with addresses, shader lines and tables (72), made by scripts kept in
  `Tools/poe2/rendering_read/`. Beside it: a census, a map to our code, 513 open readings and a port ledger of about
  4,000 lines (by its kind column: 54 closed, 37 to build, 50 differences, 23 captures owed).
- **Player:** `Docs/Reference/PoE2/player/`, ten parts: character, stats, skills, skill classes, buffs, items, text,
  time and network, client and server, animations.
- **Monsters:** `Docs/Reference/PoE2/monsters/`, nine parts: varieties, object types, actors and projectiles,
  animated objects, animations, skills, mods and buffs, packs, behaviour.
- **The whole client's census:** `Docs/Reference/PoE2/census.csv` (1,642 rows): every folder, file kind and loader
  of the client, each given to a system and its owner, or a verdict with its reason. It is where "every PoE2 field"
  can start.
- **Zone generation:** `Docs/Reference/PoE2/zone-generation.md` and 26 parts in `zone-generation/`, read whole from the
  client (build 0.5.5.10; 102,813 files parsed by readers that follow the client's own parsers; 106 load-bearing claims
  re-derived by two fresh agents, 4 found wrong and 3 overstated, each corrected at the head of its part): the layout
  graphs, the master file and lists, rooms, tiles, edge types and edge combinations (how two tiles join), what stands on
  a tile, objects, the tile map and placing, fill and border, walkability and spawn, object spawning and stamping, the
  dungeon and outdoor layouts. Beside it: a census, a design, a ledger, the differences and the fields. (An earlier
  version of this document said it had no part there: the listing it rested on was cut short.)
- **The intake plan** the census points to, `Docs/Studio/production/poe2-intake-plan.md`, was removed on 6 Dec 2026
  with the old studio's process documents (commit `a8caf8b86`, PR 1228). Its last version is in the game repo's git:
  `git show a8caf8b86^:Docs/Studio/production/poe2-intake-plan.md` (184 lines). George approved it on 22 Nov 2026
  (D-791 to D-796): one intake per PoE2 system, a census and a full read of the client before any rewrite, in place of
  tasks that each read a slice. Its systems: I1 zone generation, I2 rendering (lighting inside it), I3 monsters and
  packs at run time, I4 effects (through the VFX role's build, never built). Left out of it: combat and item maths,
  whose whole baseline is Path of Building (`Docs/CombatMaths.md`, `Docs/ItemMaths.md`). Skills not built then
  (character art, animation, audio, UI) were to start with a census and a full read too. It also describes the old
  studio's task flow, which is why it was removed; its systems table is what bears on the GDD.

### 3.2 The skills against the rendering reference

Twenty-eight technologies named by the technical-art and lighting skills were looked for in the reference, its ledger
and the game's code (by keyword, 11 Dec): GI by radiance cascades, parallax occlusion, SSR, ambient occlusion, soft
particles and contact fade, cloud shadows, screen-space shadows, the shadow atlas, volumetric fog and the fog
marches, bloom, tone mapping, grading lookups, SMAA, FSR, depth of field, the roof fade, outlines, water refraction
and murk, the ground's corner blend, grass wind, decals, GPU particles, dynamic resolution, tiled lights, light
styles, wetness and subsurface scattering.

- **All 28 are in the PoE2 reference**, and nearly all in the ledger.
- Most are built: GI in `Assets/Game/Presentation/Rendering/Gi/ScreenGi.cs`, parallax in `ParallaxRubble.hlsl`.
- Two gaps this check first reported were wrong, artefacts of searching by keyword: cloud shadows are built
  (`Core/World/Lighting/CloudShadowMath.cs`, held by `CloudShadowTests`), and so is PoE2's dynamic particle culling
  with its groups (`Presentation/Rendering/ParticleCulling.cs`, `ParticleGroups.cs`, held by their tests). Whether
  each technology is ported in full is the ledger's to say, not a keyword count's.
- So the skills did not hold technologies the reference lacks. They restated it, with drift, beside George's
  decisions and the output standards.

The rendering intake is the project's strongest asset and should not be restarted. What it lacks is a view that
reads at a glance: technology, what PoE2 does (with its section), our decision, ported or not, where in our code,
the test that holds it.

## 4. Work drafted and held

Drafted on 10 Dec, not filed, held until this redesign settles:

- t-n2jm reworded: apply lighting's records, and drop "keep the craft in the skill".
- One task per remaining skill (game design and technical art in two halves): every true-or-false standard the skill
  states becomes a rule proposal in the role's area, with the source as its why; a disposition list per skill under
  `migration/rules-from-skills/`; the skill itself not edited.
- Drop the craft skills (ADR 0032's build), waiting on all the above.

Section 3.2 shrinks the technical-art and lighting tasks to George's decisions and the output standards: their
technologies are already catalogued. The PoE2 baselines of 2.1 need a home before any skill is dropped.

### 4.1 From George's answers of 11 Dec, and the census

The census of the game's 18 top-level pages (PR 127, `migration/game-docs-census/verdicts/`) found five conflicts;
George settled them on 11 Dec (decisions d-900 to d-904). What follows, not yet done:

- **Saves** (d-900): saves need not be recoverable until the game's other systems exist. Rule r-yq66 is retired.
- **Asset licences** (d-901): r-nsdq is reworded to list every source George's decisions approved (D-003, D-004,
  D-028, D-650, D-651, D-652, D-672), each with its condition; the words go to him to accept.
- **RePoE** (d-902): r-rq6s stands. The monster experience table (`Core/Progression/ExperienceTables.cs`) and the
  currency stack sizes and drop levels (`Editor/Content/CurrencyMigration.cs`) are re-read from the client.
- **What is copied** (d-903): r-sp37 is retired, and the 11 Dec direction (decision 1.7) becomes the rule records for
  what is copied from PoE2 and what is the game's own; the words go to George to accept.
- **The spawn roll** (d-904): PoE2's roll from the client stands, as `TerrainGenerator.Roll` does; the game's older roll
  and its part of `AreaMechanics.md` are retired.

Found on the way:

- `board decide --on <date>` always fails: the CLI reads `--on` as a task id (it is `board wait`'s option name too).
- The board can add a decision record but not change one; changing a decision in place (decision 2.4's evidence)
  needs a command that keeps its id, with Dolt keeping the earlier words.
- The old studio's skills are still in the game repo at main (`.claude/skills/arpg-*`); one reviewer took its
  zone-size data as evidence. They are inherited material to be censused too.
- The checkout at `/home/george/dev/ARPG` is 44 commits behind GitHub's main; the board's own copy
  (`~/dev/arpg-workspaces/game-main`) is current, and every check from 11 Dec on reads that.

## 5. Open questions for George

1. **The GDD's format.** One page of direction (what is ours) with a technology index per domain under it, each row
   pointing into the reference instead of restating it? Generated from the ledgers (board records since ADR 0026), or
   written by hand?
2. **"Every PoE2 field".** By system, built from the census's rows, with copy, adapt or ours per system and the field
   tables pointed at; or by field?
3. **Which domains need a new intake.** Read already: rendering, player, monsters (and zone generation, not under
   the reference); effects (I4) was only begun. Combat and item maths follow Path of Building today (rules r-mbzf,
   r-y8c3, r-ukeh, r-mwp5). George, 11 Dec: the client may hold all of it. The player reading says the client holds
   every stat, mod and base item, and 4,479 stat formulas as functions in its code (`player/02-stats.md`), while the
   damage roll, an object's final totals, the socket roll, inventories, drops and monster AI are the server's (Not
   readable: server). Whether Path of Building can be dropped needs a check of each formula `CombatMaths.md`'s golden
   test holds (hit chance, armour, resistance with penetration, crit, conversion, ignite and shock chance): which the
   client computes, and which only the server does. Ours by decision 1.7: items, skills, gems, effects and VFX, audio, UI; for items and gems, which
   PoE2 fields we keep is itself a GDD row.
4. **The zone pipeline** from brief to finished zone, once sessions work from the GDD, the references and the rules
   instead of skills.
5. **The held work** of section 4: reworded, shrunk or replaced by the GDD's rows.

A sample of the format, ten rendering rows each checked against our code and tests, is in
`gdd-sample-rendering.md` beside this document.

## 6. Proposed order

1. George settles the GDD's format (5.1, 5.2).
2. A pilot on rendering, the domain with the best reference: its technology index, each row with its section, our
   decision, status, code and test.
3. The other domains, starting with those read from the client, then those that are ours (decision 1.7).
4. The zone pipeline redesigned around the GDD.
5. The held work of section 4, as the GDD leaves it; then the skills are dropped.
