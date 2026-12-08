---
name: gameplay-engineering
description: Gameplay engineering for the PoE2-style Unity 6 ARPG. How the game's code is structured (layers, the hit pipeline, the skill runtime, timed effects, the stat and modifier store, content baking and migrations, saves, events, input), the one way each kind of thing is added, the architecture tests and the testing standard. Use when writing, designing, refactoring or judging gameplay code.
---

# Gameplay engineering

How the game's code is built so that it stays neat, reusable and practical while many hands add to it. The game is a
Path of Exile 2-style action RPG in Unity 6 (URP). Path of Exile 2's own object model, read from its client at build
0.5.5.10, is the yardstick the code is held against.

## What this craft covers

- **The architecture**: five one-way layers, lifetimes, the systems and their target shapes, the seams between Gameplay
  and Presentation, and what would run on a server.
- **The shared systems every feature stands on**: the bootstrap, ticking and the clock, where a hit lands, the skill
  runtime (`SkillUser`, `ProjectileSystem`, `GroundBursts`), timed effects, the stat and modifier store, content baking
  and migrations, saves, Gameplay's events, input.
- **The one way each kind of thing is added**: a stat, a modifier, a timed effect, a skill shape, a tree behaviour, a
  monster skill, a content field, a saved field, a setting, a system, an event, a pooled object, a play test.
- **Changing structure safely**: pinning behaviour, cutting a refactor, replacing a system while the game keeps playing.
- **Judging code**: the rubric, the hard checks, the measured sheet, and the testing standard.

It does not cover the numbers. Formulas, constants and what a report computes live in `Docs/CombatMaths.md`,
`Docs/ItemMaths.md`, `Docs/SkillMaths.md` and `Docs/Specs/**`. This craft decides where a number lives in code and what
shape it takes, never its value. Rendering, effect views, screens and the zone generator's insides are other crafts;
this one covers Gameplay's side of each seam to them.

## Which rule wins

1. `Docs/Engineering.md` binds as written. Point at it by section; do not reword it. Where the code and that page
   disagree on a fact, fix one of them in the same change.
2. Path of Exile 2, read in this order, stopping at the first step that answers: the committed readings under
   `Docs/Reference/PoE2/`; the installed client, read now (`Tools/poe2/poe2_client.py`, `Tools/poe2/poe2_dat.py`); Path of
   Building for PoE2 v0.23.1 for a formula; captures. `Docs/Reference/PoE2Sources.md` says what each source answers.
3. This skill's references.
4. What the code does today. The code is evidence, never a rule: a pattern that breaks a rule above is debt, not
   precedent.

Several target shapes in this skill (the seam rules, one timed-effect container, a source on every modifier) are not in
`Docs/Engineering.md`. They are where the code is heading. Build to Engineering.md as written, design new systems toward
the target, and do not make the gap wider.

## Core principles

- **Say only what the code does not show.** Point at a real file as the example. Never copy code into a document, where
  it rots.
- **A statement about what the code does today names its `path:line`, read now.** Line numbers in this skill were read on
  4 Dec 2026 and drift; re-read a line before relying on it.
- **Row, setting, verb.** Most content is a row with no code. Take the lowest tier that works.
- **One mechanic, one place.** Search for a helper before writing one. Copy twice knowingly, extract at the third use,
  never grow a helper by flags.
- **A rule goes in Core with its test first**, then Gameplay wires it, then Presentation shows it.
- **A change alters structure or behaviour, never both.**
- **Every rule that cannot bend becomes a machine check** whose failure message names the fix. A new check starts as a
  report with no threshold; it becomes a gate only once a baseline is calibrated.
- **A build changes no number a spec or maths page owns.** A number the code needs and no page gives is a question,
  never a guess.
- **The game stays playable through every change.** Tests pass and the proving ground plays after each step; old code
  moves out only once its replacement runs.
- **Build what PoE2 has, in full, when it is built.** A trigger path, weapon sets, charges or a trap wrapper is built
  whole, never left "until an asset needs it".
- **Copy PoE2's names, formats, rules, numbers, code and methods; never an asset.** A table's name or a stat id may
  become a C# identifier or a content field. A file's bytes never enter the build.

## How to approach a piece of work

1. **Read the spec and its acceptance numbers**, if the work has one.
2. **Ask the first question**: is this a new row (content), a new setting on a definition, or a new verb (code)? Most
   tasks that feel like code are rows. See `references/where-it-goes.md`.
3. **Find PoE2's counterpart** in `Docs/Reference/PoE2/player.md` and its chapters (`monsters.md` for a monster), and note
   the file and the build. Where ours differs, `references/architecture.md` says whether the difference is kept or a
   target.
4. **Pick the recipe** in `references/recipes.md`. It lists the files in order, the hub files it will grow, the checks
   that catch a mistake and what people miss. A change no recipe covers (a new system, a changed seam, a refactor of a
   shared system) gets a design note first (`templates/design_note.md`).
5. **Read the neighbours before writing**: the recipe's example file and every helper near where the code goes. A copy
   in place of reuse is the commonest fault of agent-written code.
6. **Pin behaviour first where existing code changes**: suites green, hashes, reports and saves as they stand, a
   characterisation test where none covers it. For a bug, a failing test first.
7. **Know the checks you will meet**: the architecture tests, the warning check, the measured sheet, and the Unity
   suites the change touches (`references/judging-code.md`).

## How to judge the result

`references/judging-code.md` holds the rubric (seven rows scored to 10), the seven hard checks that cap a score at 6, and
the list to run before calling a change finished. In short, good gameplay code here:

- sits in the right layer, with the rule in Core and every tuned value in content or `GameRules`;
- uses the existing system and its named way of extending, and adds no second way to do a job;
- is the size of the task, and grows hub files only where the recipe says;
- has tests at the lowest level that can hold the behaviour, asserting exact values where they are known;
- keeps ids stable, bumps the schema or save version with a migration or a clean refusal, and draws dice only from its
  own named stream over sorted queries;
- allocates nothing on a per-frame or per-hit path, including what those paths call;
- leaves the docs that describe it true.

Score only from files a script wrote and from the diff. A figure nobody can show is "not assessed", and not assessed is
never a pass.

## What not to build on

New code does not extend what is being replaced: `EnemyBrain`'s old ability fields and `BossBrain` (the monsters are
moving to the model in `Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md`), the placeholder effect views and
`SkillVfx`, and the old `AreaGenerator` rooms. A fix that keeps the game playable is fine; a new feature on them is not.

## The references

| File | Read it for |
|---|---|
| `references/poe2-model.md` | how PoE2 builds an object, a stat, a skill, a buff, text and the network; how to use it as the yardstick; a term map, PoE2's to ours |
| `references/architecture.md` | lifetimes, the systems and their target shapes, the seam rules, the decisions that stand, what runs on a server, every difference from PoE2 and what becomes of it |
| `references/where-it-goes.md` | the first question; one table of each kind of code, its layer, folder and suffix, with a real example; what each suffix means |
| `references/recipes.md` | the one way to add each kind of thing, as a checklist of files |
| `references/stats-and-modifiers.md` | the modifier store beside Path of Building's and PoE2's; the order of preference for expressing an effect; tags; what a conditional modifier costs |
| `references/combat-pipeline.md` | a hit's stages and the one place their order is written; snapshot or live; triggers and loop guards; the evasion counter |
| `references/skills-runtime.md` | a use's life; shapes and behaviour keys; translation at the edge; where a new skill's code goes |
| `references/events-and-seams.md` | what Gameplay offers Presentation; event ownership and payloads; the seams for screens, effects, sound, text and input |
| `references/simulation.md` | ticking, the clock, dice, sorted queries, playing without Presentation, frame rate, what online play asks of the code |
| `references/data-and-saves.md` | content baking, ids, the schema and migrations, validation; a save's shape and versions |
| `references/performance.md` | hot paths beyond the machine checks; the idioms; the stress tests and how to read them; when a loop earns Burst |
| `references/testing.md` | which test for which layer; the testing standard; characterisation tests; determinism hashes; mutation testing |
| `references/refactoring.md` | how structure changes: what is pinned, how the change is cut, when to extract, known debt |
| `references/libraries.md` | the steps before a package is added, and the register of candidates with their triggers |
| `references/judging-code.md` | the measured sheet, the rubric, the hard checks, a structure reading, the list before a change is finished |
| `references/glossary.md` | the craft's terms in plain words, each with its nearest web pattern and where the comparison breaks |
| `references/sources.md` | the outside sources this skill draws on |
| `templates/` | `design_note.md`, `refactor_plan.md`, `decision_record.md`, `library_case.md`, `structure_reading.md` |

## Scripts

The measuring scripts live at `/home/george/dev/ARPG/.claude/skills/arpg-gameplay-engineering/scripts/` (to be moved
into the game repo's Tools/): `measured_sheet.py` (what a branch did to the code), `touch_points.py` (files a feature
touched), `baseline.py` and `dotnet_metrics.sh` (the code's size, copies and complexity), `csharp_metrics/` (the Roslyn
reader they share), `metrics_lib.py` and `test_measuring_scripts.py`. `references/judging-code.md` says how to run them.
