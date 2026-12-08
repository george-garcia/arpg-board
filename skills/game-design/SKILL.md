---
name: game-design
description: Game design for the ARPG on a Path of Exile 2 baseline: combat and progression numbers, itemization, skills and gems, encounters and monsters. Covers writing a system spec with testable acceptance numbers, tuning a number, and running and reading balance reports and fight simulations. Use when a job sets, changes or judges a gameplay formula, number, item, skill, monster or boss.
---

# Game design

The craft of the game's numbers and rules: formulas, constants, tables, system specs, balance targets, and the reports and simulations that test them. Path of Exile 2 (PoE2) is the baseline; Diablo IV and other action RPGs are secondary research.

## What the craft covers

| Domain | What it holds | References | The game's record and specs |
|---|---|---|---|
| Combat and progression | Damage, defence and ailment formulas (PoE2's ailment buildup and exposure), player stats and pools, attributes, monster scaling by level and rarity, XP, the level, resistance and death penalties, flask charges, balance reports and fight simulations | `references/combat-progression/` | `Docs/CombatMaths.md`, `Docs/Specs/combat/` |
| Itemization | Bases and base lines, affix pools, ladders and weights, rarity and drop rules, drop-table systems, uniques, currency and crafting, requirements, flasks as items, trade-ready item identity | `references/itemization/` | `Docs/ItemMaths.md`, `Docs/Specs/itemization/` |
| Skills and gems | Gem levels and the requirement table, PoE2's spell formula and attack curves, costs and cooldowns, supports, a skill tree per active gem, basic attacks, weapon tags, combos and triggers, power budgets and the multiplier ledger, abuse cases, readability | `references/skills-and-gems/` | `Docs/SkillMaths.md`, `Docs/Specs/skills/` |
| Encounters | Monster archetypes and an act's monster table, PoE2's pack model, monster modifiers and their loot bonus, named rares, boss specs (moveset, phases, base states, arena inputs), telegraphs as shape data | `references/encounters/` | `Docs/CombatMaths.md` §4, `Docs/Specs/encounters/`, `Docs/Reference/PoE2/monsters/` |

The folder names differ between the references and `Docs/Specs/`, so read a spec's domain from this table rather than guessing it from its name. For a question that falls outside these domains, answer the part a domain covers (a monster's numbers, not its look) and say what is left over.

Game design does not decide art, finished effects, zone layouts, monster density and placement, or lighting. Where its work needs one of those, the spec states what it needs as an input (a boss spec's arena inputs, a telegraph's shape and timing).

## Core principles

1. **PoE2's numbers are the baseline.** They come from Path of Building for PoE2 v0.23.1 and the installed client. The game departs from them later, on purpose, and each departure is logged with its reason.
2. **Never state a PoE2 number from memory or from PoE1 data.** Name the file and build it was read from. `references/sources.md` gives the order the sources are tried in.
3. **For skills, gems and trees, PoE2 is inspiration, never a template.** Take its magnitudes, trade-offs, costs, timings and effect shapes; design the mechanic yourself. Data, formulas and rules (combat maths, items, loot, encounters) may be copied; assets never.
4. **Some PoE2 systems are excluded** (spirit, charms, PoE2's stuns, armour break, electrocute, pin, deflection, charges) and some status effects are undecided. Never propose the first or assume the second. The list is in `references/principles.md` §1.
5. **Numbers live in data and in one maths page per domain.** A `GameRules` change and its maths page change in the same commit. Every `GameRules` field matches the baseline or has a recorded reason.
6. **Read the game before describing it.** A sentence about what the game does today names the code or data file it was read from. Pages describe intent; the code is the fact. If you didn't read it, say "not checked".
7. **Acceptance criteria are numbers** a unit test can assert, in one pass/fail table, each with its source and tolerance.
8. **Show the working for every prediction:** the arithmetic in a line, or the harness run with its seed and output path. A prediction with neither is a guess, and says so.
9. **Numbers players feel are questions, not defaults.** A new range, rate, threshold or duration, and any departure from the baseline, is written as an open question with a recommendation and its evidence.
10. **Fix the outlier, not the multiplier.** Find the specific monster, area or rule before touching a global number. Change one variable per measured pass.
11. **Ship small, revert fast, write down why.** Every change is logged with its reason; a change that misses its prediction is reverted, not defended.
12. **A passing report is not proof of fun.** Reports come first; fun and feel are judged in play.
13. **Early test content teaches nothing.** The first monsters, areas, items, loadouts, skills and supports are never a rule, an example, a band or a baseline. Today's monsters still follow every monster rule until real ones replace them.
14. **Scope today:** balance covers character levels 1–20 and item levels 1–20; the ten Act I gems (two per weapon class) are open to design, and no other new gem is made (`references/principles.md` §1).

## How to approach a piece of work

**A tuning change** (`references/tuning-workflow.md`):
1. Read the evidence and run the reports for that kind of problem (`references/combat-progression/balance-reports.md` §2).
2. Find the outlier before any global number.
3. Predict the effect as one number, with its working (`references/combat-progression/balance-maths.md` §6).
4. Change one variable in data, through a content migration for shipped assets. Re-run the same seeds. Log it (`templates/change-log-entry.md`). Keep or revert.
5. A set of changes toward one goal is a balance pass with a manifesto (`templates/balance-manifesto.md`).
6. Write what should be checked in play (`templates/balance-test-plan.md`).

While the game lacks real skills and weapons, a failing report is fixed in the game's own content numbers, never in a PoE2 constant or table.

**A system** (`references/specs.md`):
1. Establish the baseline: the PoE2 formula and where it was read.
2. Write the spec from `templates/system-spec.md`: deviations with reasons, `GameRules` fields, acceptance tests as numbers, the reports that must pass.
3. Write the balance test plan the build is checked against.
4. Update the maths page in the same commit as any `GameRules` change. A number the build shows to be wrong is changed in the spec, with its reason, not only in the code.

**An item, a skill, a monster, a pack or a boss:** start from the domain's `checks.md` (the domain in one page, what its spec must carry, its checks and its never-do list), then the template it names.

**Changing an existing rule:** name every existing test and spec row that encodes the old rule, and say how each moves.

## How to judge the result

A piece of game design is good when:
- every number names where it came from, and every PoE2 number names its file and build;
- every deviation from the baseline has a reason, or is stated as an open question with a recommendation;
- the acceptance table can be turned into tests without asking anything;
- each prediction shows its working, and the measured result is set beside it on the same seeds;
- the checks in `references/specs.md` §6 pass (baseline diff, unit tests, the pacing gate, survivability and time-to-kill tables, the more-ledger, exclusions, level ranges, pages agreeing, regenerated reports and golden tests, today's monsters), with the domain's own `checks.md`;
- nothing uses an excluded system, and nothing rests on early test content;
- what a report cannot see is said plainly, and what must be judged in play is listed.

When rules conflict: a recorded decision in the game's pages (the maths pages, `Docs/Engineering.md`, a spec) wins over the PoE2 baseline; the baseline wins over this skill's craft rules; the craft rules win over a precedent from another game or a research note.

## Which reference to read

| Need | Read |
|---|---|
| Which PoE2 source answers what, the order, how to read the client and Path of Building, every outside source | `references/sources.md` |
| The baseline rule, exclusions, scope; design principles G1–G20, I-1–I-20, IV-1–IV-28, S1–S23, XC1–XC16 | `references/principles.md` |
| Writing a spec, acceptance numbers, a skill's full sweep run, the balance simulation, the checks before review | `references/specs.md` |
| Changing a number, the change log, balance passes and manifestos | `references/tuning-workflow.md` |
| Any PoE2 combat constant or table, with the game's beside it | `references/combat-progression/poe2-baseline.md` |
| The order of a hit; where a modifier applies | `references/combat-progression/hit-pipeline.md` |
| Ignite, shock, chill, freeze, bleed, poison, exposure, stun | `references/combat-progression/ailments.md` |
| Monster level tables, multipliers, rarity, bosses | `references/combat-progression/monster-scaling.md` |
| XP, penalties, the resistance and death penalties, pools, attributes | `references/combat-progression/progression-and-xp.md` |
| Curves, effective life, time to kill, damage-reduction forms, increased against more, the ledger, ranges | `references/combat-progression/balance-maths.md` |
| Which report, par loadouts, target bands, the spike rule | `references/combat-progression/balance-reports.md` |
| Diablo IV and other ARPGs on combat | `references/combat-progression/precedents.md` |
| PoE2's item formulas, ladders, rarity, requirements, loot rules | `references/itemization/poe2-item-baseline.md` |
| A base line: the five weapon classes, armour, jewellery, quivers, limbs, flasks; the arm cannon | `references/itemization/bases.md` |
| Affix pools, per-slot top tiers, placements, PoE1 weights, the tier-frequency sweep, local and global | `references/itemization/affixes.md` |
| Rarity, affix counts, PoE2's monster drop bonuses, guarantees, the campaign gear curve | `references/itemization/rarity-and-loot.md` |
| A unique: purpose tags, bands, the path upward, its budget | `references/itemization/uniques.md` |
| What each orb does, the PoE1 currency table by role, the starter set, later waves | `references/itemization/currency-and-crafting.md` |
| Identity, provenance, stat ids, gold and trade friction, dupes and bots | `references/itemization/economy-and-trade.md` |
| The power share, budgets per item level, two-hander and ranged scaling | `references/itemization/item-budgets.md` |
| A drop source by layer; the menu of drop systems; pity maths; the standing rules | `references/itemization/drop-systems.md` |
| What other studios did with item systems, and what it cost | `references/itemization/precedents.md`, `references/itemization/design-ledgers.md` |
| PoE2's gem system: requirement table, spell formula, attack curves, costs, cooldowns, supports, granted skills; what to re-check at 1.0 | `references/skills-and-gems/poe2-gem-baseline.md` |
| A tree per skill: points, nodes, respec, budgeting and testing it; every node a change with a price | `references/skills-and-gems/skill-trees.md` |
| Supports: why PoE's "more" stack breaks a tree, precedents, the cookie-cutter test | `references/skills-and-gems/supports.md` |
| Which skills each weapon takes; basic attacks; swords, mauls, bows, the arm cannon; the Duelist and Shadow sets as melee inspiration | `references/skills-and-gems/weapons-and-skills.md` |
| Tags and keywords, weapon tags, support fit | `references/skills-and-gems/tags-and-keywords.md` |
| Cost curves, sustain, cooldowns, spirit's options (excluded) | `references/skills-and-gems/costs-and-cooldowns.md` |
| Tiers, the budget line, the multiplier ledger, the power share | `references/skills-and-gems/power-budget.md` |
| The combo rule and tags, the trigger rule, branching factor | `references/skills-and-gems/combos-and-triggers.md` |
| The ten abuse classes per skill and tree | `references/skills-and-gems/abuse-cases.md` |
| Telegraphs, hitbox equals visual, attention, what a skill's effect must show | `references/skills-and-gems/readability.md` |
| What other studios did with skill systems, and what it cost | `references/skills-and-gems/precedents.md`, `references/skills-and-gems/design-ledgers.md` |
| Which PoE2 source answers what for encounters; Act 1's numbers; what no file holds | `references/encounters/poe2-encounter-baseline.md` |
| A monster's archetype, nearest PoE2 variety, decision, pack role; an act's monster table | `references/encounters/archetypes.md` |
| A pack: PoE2's model, sizes, leaders, composition | `references/encounters/packs.md` |
| Magic and rare monsters: fixed rows and the loot bonus, the rolled pool, named rares | `references/encounters/monster-modifiers.md` |
| A boss: numbers, moveset, phases, base states, arena inputs | `references/encounters/bosses.md` |
| A monster's or boss's telegraph: shapes, sizes and delays as data, hazards | `references/encounters/telegraphs.md` |
| PoE2 1.0's Act 5 as shown at ExileCon 2026: named rares, monster sets, bosses | `references/encounters/exilecon-2026.md` |
| A domain in one page, its checks before review, its never-do list | `checks.md` in each domain folder |
| Templates | `templates/`: `system-spec`, `monster-numbers`, `balance-sheet`, `change-log-entry`, `balance-manifesto`, `balance-test-plan`; `item-base-line`, `affix-family`, `unique-spec`, `currency-spec`, `loot-table`; `skill-spec`, `skill-tree`, `support-spec`; `monster-spec`, `pack-spec`, `monster-modifier`, `boss-spec`, `act-monster-table` |

What GGG showed of PoE2 1.0 at ExileCon 2026 is in the "PoE2 1.0" section of the matching reference, and as principles XC1–XC16 in `references/principles.md` §6. It is evidence, not baseline.
