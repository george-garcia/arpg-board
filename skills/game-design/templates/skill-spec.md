# SPEC-NNN: <skill name>

The template for one active skill gem's spec: what the skill is, its numbers per level, its budget, its readability and
its abuse checklist, with acceptance tests that pass or fail.

**Domain:** skills-and-gems · **Tier:** Spam / Regular / Big (`skills-and-gems/power-budget.md` §1)
**Its tree:** `SPEC-NNN-<skill>-tree.md` (`templates/skill-tree.md`; every active attack or spell gem has one; a
weapon's basic attack has none)

The spec is not finished while §6 (budget line), §8 (readability) or §9 (abuse checklist) is empty. Every sentence about
the game as built cites `File.cs:line` or the asset; every PoE2 number cites its source: Path of Building for PoE2
v0.23.1 (file:line), the installed client (table and build), or an official post with its patch. RePoE is a
cross-check, never the source of a number. Sword numbers from pre-1.0 footage or data are marked pre-1.0.

## 1. Fantasy
One sentence on how it should feel, and why it fits beside the weapon's other skills and its basic attack. The
expectation it meets before its twist (`references/principles.md` XC13: swords feel like melee first). A weapon's first Act I gem names the
weapon's core mechanic it carries (XC12: "we can't risk players missing it").

## 2. Identity
| Field | Value | Source |
|---|---|---|
| Kind | Attack / Spell / Movement | |
| Weapon classes it accepts | of wand, sword, maul, bow, arm cannon (`skills-and-gems/weapons-and-skills.md`) | |
| Tags | from the fixed list only (`skills-and-gems/tags-and-keywords.md`); each one honoured by the skill | |
| Combo tags | setup / payoff / … from the fixed list (`skills-and-gems/combos-and-triggers.md`), or none | |
| How it's gained | cut gem / a weapon's basic attack (and which weapon); no item grants a skill | |
| Usable while moving | yes (70% less) / no; one rule in both movement modes (`Docs/SkillMaths.md` §6) | |
| Nearest PoE2 gem | name, tier, Path of Building file:line | |
| What it takes from it | the magnitudes, trade-offs, costs, timings and effect shapes taken; how its core mechanic differs (the game's own, never PoE2's copied) | |

## 3. How it works alone
What the player does and what happens, standalone first (the combo rule, `skills-and-gems/combos-and-triggers.md`
§1): shape, hit sizes in metres, timings (use time or attack speed multiplier, effect point, delay, fixed time), targets
hit. Then its setups and payoffs, if any.

## 4. PoE2 baseline and the excluded-mechanic filter
| Rule | PoE2 0.5 value | Source |
|---|---|---|
Excluded-mechanic filter: the PoE2 row's excluded parts (spirit, charms, light or heavy stun, the stun meter, armour
break, electrocute, pin, deflection, endurance, frenzy and power charges), each stripped or replaced, with what replaces
it. "None" only after reading the row itself, not a keyword column in a gem list.

## 5. Numbers per level
Gem levels a level-1 to level-20 character can use carry the balance (under PoE2's requirement table, gem 1–6); data
past them is carried, never balanced.

| Gem level | Requires | Damage (spell min–max, or attack % of weapon) | Attack speed / cast time | Cost | Other per-level stats | Source per column |
|---|---|---|---|---|---|---|

Curve: PoE2's spell formula or its common attack curve; a reason for any departure.

### Cost and cooldown
| Item | Value | Reason | Under every stackable reduction |
|---|---|---|---|
| Mana cost per use (and per second at the tier's rate) | | sustain check at the levels above | never reaches 0 (`skills-and-gems/costs-and-cooldowns.md` §5) |
| Cooldown | none, or a value **with a stated reason**; never shared implicitly | | never collapses |

## 6. Budget line (`skills-and-gems/power-budget.md` §2)
| Tier | DPS one target | DPS pack | Coverage | Availability | Safety / setup / utility | Cost per second | Source (sweep run, seed, path) |
|---|---|---|---|---|---|---|---|
Against the tier's band (`skills-and-gems/power-budget.md` §4), and against the weapon's other skills (110% rule: none
beats every other gem for its weapon; none that nobody picks). Before the sweep exists, the arithmetic in one line per
number, marked "hand arithmetic, provisional".

More-ledger rows this skill adds (rule M1): id, value, condition, bucket. Or "none".

## 7. Deviations from PoE2
| Rule | The game's | Reason |
|---|---|---|
A deliberate deviation records its reason. One that is not settled is also a question in §13.

## 8. Readability (`skills-and-gems/readability.md` §1)
R1 hit shape and size = the visual; R2 telegraph for delayed damage; R3 reliable; R4 attention by tier; R5 never hides a
monster's telegraph; R6 cues keep their meaning; R7 felt weight matches the hit. The FX brief's gameplay fields
(`Docs/SkillFxBrief.md` §2) filled. Where the skill's permanent effect doesn't exist yet, the effect it needs is a
placeholder, marked here as one (`skills-and-gems/readability.md` §3); the permanent look is visual effects' work.

## 9. Abuse checklist (`skills-and-gems/abuse-cases.md` §1, the ten classes)
| # | Class | Reachable? (why, or why not) | Guard | Test |
|---|---|---|---|---|
| 1 | Trigger loop | | | |
| 2 | Trigger multiplication | | | |
| 3 | Infinite scaling | | | |
| 4 | Multiplier stacking | | | |
| 5 | Limits driven to zero (cost, cooldown, use time) | | | |
| 6 | Sustain beyond cost | | | |
| 7 | Double-dipping | | | |
| 8 | Self-feeding | | | |
| 9 | Order dependence | | | |
| 10 | Item-sold behaviour | | | |

## 10. Data
| Content field (`SkillDefinition`, GemLevel rows) / GameRules field | Old | New | Migration |
|---|---|---|---|
Save impact: ids kept, former ids for renames; old saves load or are refused cleanly (`Docs/Engineering.md` §3).

## 11. Acceptance tests (one pass/fail table)
| # | Test | Measure (test name, or report row and seed) | Pass if | On a fail |
|---|---|---|---|---|
| 1 | Numbers at gem 1, 5 and 6 match §5 | | exact (spell by formula) | fix the data |
| 2 | Budget line inside the tier's band | while built: the hand model and the bench half (`SkillSweep.md`), a scratch run of one cell for packs (probe, seed); at completion: the skill's full run (commit, seed) | | retune one variable, re-run, log the change (`references/tuning-workflow.md`) |
| 3 | No cost reaches 0 and no cooldown collapses under every stackable reduction | | | escalate the guard |
| 4 | Hitbox = drawn size | | | |
| 5 | Each reachable abuse class's guard holds | | | a blocking defect: fix before anything else |
| 6 | Path of Building golden rows (where PoB computes it) | `PathOfBuildingGoldenTests` | | |

## 12. Reports that must pass
The skill sweep's bench half, the DPS Bench and the balance reports before and after, same seeds; the arena and tree
reports at the skill's full run once it is complete with its tree (`Docs/Specs/skills/SPEC-029-skill-sweep.md` §3b);
what is report-only (the pacing report, and every row on the placeholder areas or the old par loadouts).

## 13. Open design questions
Each number players feel as a question with options, evidence and a recommendation; nothing settled in the text.
Every grace window (XC8: generosity that costs no balance) is one of them.

## 14. What to check in play
Where (the proving ground: strip every slot before a damage reading), with which weapon and level, what to feel for.

## 15. Revision log
| Date | Change |
|---|---|
