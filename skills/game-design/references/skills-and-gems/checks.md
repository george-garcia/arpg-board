# Skills and gems: the domain in one page, checks and never-do list

What the skills-and-gems domain covers and rests on, what every skill spec carries, the checks before review (on top of `references/specs.md` §6) and what never to do.

## 1. The domain in one page

- **The baseline:** PoE2 0.5's gem system from Path of Building v0.23.1, with RePoE 0.5.5.5 for skills Path of Building doesn't generate (`poe2-gem-baseline.md`). RePoE is a cross-check and a finder, so a number from it is a lead, read again in the client when next touched. The game's sword skills are its own designs on PoE2's attack curve and costs; poe2db's pre-1.0 swords are reference only.
- **The game as built** is the code and `Docs/SkillMaths.md`, never the gems as first made (early test content). Specs are in `Docs/Specs/skills/`.
- **The game's rules for skills:**
  - A skill tree per active attack or spell gem, which changes how the skill works.
  - Supports are rare, special and big, a real choice, never cookie-cutter. The 8 existing supports are frozen; their redesign makes them transformative and may wait.
  - Ten Act I gems, two per weapon class, and no other new gem. One copy of each skill gem.
  - No item grants a skill. Every weapon's left click is its basic attack, levelled with the character as PoE2's default attacks are (Chaos Bolt, the wand's, too: a deliberate deviation from PoE2), base cost 0 and modifiable, with supports on the character's basic-attack row.
  - Two weapons hit with both at 30% less damage.
  - No gem experience: uncut gems raise gem levels.
  - Trees are on the gem, points come from its level, and respecs are free for now.
  - No auras, no Parry, no Emergency Dash.
  - No cost or cooldown floor and no "more" ceiling (PoE2 has neither).
  - The rows are in `Docs/SkillMaths.md` §5 to §7.
- **Movement lives in skills, as PoE2 builds it.** A skill may carry any movement its PoE2 counterpart has, toward an enemy, away from one or anywhere else, with whatever hit or effect goes with it. For example: a leap, a charge, a dash, a step back, a backflip, a teleport. The examples are not a limit. Gap closers, escapes and travel attacks are all allowed. No skill is required to move: many are used in place, such as a trap thrown where you stand. Whether a skill moves depends on its purpose and how it's used, judged with its whole skill set in view. What matters most is how the class's skills work together and combo. A counterpart's movement is what a skill of ours may carry and what sizes it (a dash's reach, a step's length), never a move taken because PoE2's skill has it. The evidence and how a spec or tree applies it: `weapons-and-skills.md` §1a.
- **The Duelist, the Shadow and the Druid are the core inspiration for melee.** Read them for how their sets combo, move and pay off, and for the numbers a mechanic of ours is sized against. Their mechanics are never copied: the game's swords take no Duelist stance, its daggers don't copy the Shadow's set, and no class takes up the Druid's transformations. Their sets are read tooltip by tooltip in `weapons-and-skills.md` §9 (the study is `Docs/Studio/research/game-design/skills-gems/P_duelist_shadow_standard.md`). They are pre-1.0 readings, unverified against 1.0's client.
- **The tree rule.** When designing a tree, look at the PoE2 supports that fit its PoE2 counterpart skill for inspiration. A node may take an idea from one, change it, or come from anywhere else; it is never ruled out because PoE2 has it, and never required because PoE2 has it. Each node changes how the skill works and comes with a price, which is the main point. Adding projectiles to a projectile skill counts, with its drawbacks, as Multishot I and II do; a node that just adds flat damage doesn't. There is no magnitude node: a number on its own comes from the passive tree, gear and gem levels. A smaller share on the hits a node adds is a price (charging only the extra hits is fine). What counts as a price, where the fitting supports are read (the client's tables first) and how the built trees read against the rule: `skill-trees.md` §1a.
- **Every skill spec carries** (`templates/skill-spec.md`): the fantasy; weapon and tags; how it works alone; numbers per level with where each was read; cost and cooldown with reasons; the budget line (tier, damage per second against one target and a pack, coverage, cost: `power-budget.md`); readability (`readability.md`); the abuse checklist (`abuse-cases.md`); the excluded-mechanic filter; one pass/fail acceptance table. A spec without them is not finished. Trees use `templates/skill-tree.md`; supports, later, `templates/support-spec.md`.
- **A full sweep run waits for a finished skill** (`references/specs.md` §4a).
- **The gem levels that matter now** are the ones a level-20 character can use: 1–6 on PoE2's requirement table, which the game uses (`SkillGems.cs`; `poe2-gem-baseline.md` §1). PoE2's players end Act I with a main gem at 4–5.

## 2. Checks before review

1. Every skill number names where it was read: Path of Building v0.23.1's file, the client's table with its build, a research CSV row, or an official post with its patch. RePoE is a cross-check, never the source. Sword numbers say they are pre-1.0.
2. Every changed row in `Docs/SkillMaths.md` matches the baseline or has a recorded reason.
3. Spells reproduce PoE2's formula at gems 1, 10 and 20 where they follow it; attacks name their curve.
4. Cost per second against sustain at gems 1–6; no cost reaches 0 and no cooldown collapses under every reduction today's content can stack (there are no floors, but a free skill must not be reachable now).
5. Every trigger states its branching factor (r = p × M < 1) and its internal cooldown.
6. The budget line against its band (a full tree's best path ×1.5); the more-ledger reported (there is no ceiling); no unconditional "more" without a reason.
7. The abuse checklist's ten classes answered per skill and per tree path.
8. Saves load (former ids; the basic-attack row's supports empty on old saves).
9. The mechanic is the game's own: the spec's "Nearest PoE2 gem" and "What it takes from it" rows name what was taken (magnitudes, trade-offs, costs, timings, effect shapes) and how its core mechanic differs; a tree's branches say the same of the supports they looked at.

## 3. Never

- Never state a PoE2 or PoE1 skill number from memory; never copy a line number from an older note without re-checking it at the tag.
- Never create a gem beyond the ten Act I gems; never a skill granted by an item (none, beyond each weapon's basic attack).
- Never design a support before the support redesign is opened (the 8 are frozen, later transformative); never a support every build would take; never a support whose power is a plain "more" or a doubling.
- Never copy a PoE2 skill's core mechanic, a class's signature system (stances, stealth, transformations) or a set's roles one for one: design the mechanic, then size it with PoE2's numbers.
- Never size a skill on a PoE2 row without the excluded-mechanic filter (spirit, charges, stun, armour break, electrocute, pin, deflection); never replace spirit with a flat budget under another name.
- Never touch Glacial Bloom's gameplay or look; never balance past character level 20.
- Never start a full arena or tree run for a skill that is still being built.

## 4. The rules that get forgotten

- The gem levels a level-20 character uses are 1–6 on PoE2's table, the game's too: balance those, keep the rest as data.
- Compare a skill against PoE2's rows and the game's specs, never against a gem as first made; any rebase is a balance pass with a manifesto, not a fix.
- Skills and gems are the game's own design; PoE2 sizes them: its magnitudes, trade-offs, costs, timings and effect shapes, never a skill's core mechanic, a class's signature system or a set's roles. Its formulas still apply.
- PoE2 has no explicit cost or cooldown floor (a reduction rounds a cost up; a cooldown rounds up to the 33 ms tick), and the game follows it: no floors, but no content may reach a free skill.
- The arm cannon's weapon tag is `ArmCannon` (bit 27); `Ranged` (bit 11) is PoE2's ranged attack, set by the skill (`Tags.cs`; `Docs/Specs/skills/SPEC-018-gem-data-model.md` §4.6). Jeweller's Orbs on item-granted skills came in PoE2 0.5.0's 26 May update.
- An effect written to show a skill before its finished effect exists is a placeholder, marked so in its spec; never a finished look.
