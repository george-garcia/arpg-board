# Abuse cases: the ten classes, per skill and per tree

The ten ways a skill, a tree or a support breaks the game, the standard guard for each, and how to write and test the
abuse checklist in a spec.

Every skill, tree and support spec answers the ten classes below. Design writes the checklist and the guards; testing
proves or breaks them with a seed and a blind repro. Where a guard's number is one players feel (a floor, an internal
cooldown), it is an open design question: state it as a question with a recommendation, never as a settled default.

Class 5 is checked as "no cost reaches 0 and no cooldown collapses under today's stackable reductions", not against
floors: the game sets no minimum cost and no minimum cooldown (§3).

## 1. The ten classes and where the game stands

| # | Class | Shape | Standard guard | Where the game stands |
|---|---|---|---|---|
| 1 | Trigger loop | A triggers B, B triggers A | provenance: a Triggered skill can't trigger | `Tags.Triggered` exists (`Tags.cs`); no skill, tree node or support sets it |
| 2 | Trigger multiplication | a chance per hit × many hits, projectiles or minions | internal cooldown; a cooldown shared across the group; a per-second cap | no triggers yet |
| 3 | Infinite scaling | "per stack" or "per kill" without a cap | decay; hard cap; diminishing returns | read the content at the commit the spec cites |
| 4 | Multiplier stacking | many generic "more" | count-limited slots; exclusive groups; conditional mores | supports' mores compound in one sheet (`Supports.cs`); `ExclusiveGroup` exists |
| 5 | Limits driven to zero | cost, cooldown, use time | floors | no minimum cost and no cooldown floor beyond PoE2's rounding; a use takes at least one server tick (`Docs/SkillMaths.md` §3 "Minimum cost", §4 "Cooldown" and "Fastest use"; `Supports.cs`) |
| 6 | Sustain beyond cost | leech or regeneration above cost | cost floors; one leech instance; leech caps | leech of physical damage has its row (`Docs/CombatMaths.md` §2); its interaction with skill cost: not checked |
| 7 | Double-dipping | one value counted in the hit and its ailment, or twice through minions | one owner per stat; explicit inheritance | ailments use the pre-mitigation hit (`Docs/CombatMaths.md` §3); skill-side double counts: not checked |
| 8 | Self-feeding | self-damage triggering "when hit" | exclude self-sources | no "when hit" effects on skills yet |
| 9 | Order dependence | the result depends on socket order | fixed evaluation order; fit judged on the skill's own tags | fit is judged on the skill's own tags, "a support never makes another fit" (`Supports.cs`) |
| 10 | Item-sold behaviour | a unique removes a cost or cooldown | price uniques in the same budget; sweep them | the game's uniques (`Docs/Specs/itemization/SPEC-010-uniques.md`): check each against every skill and its tree |

The guards are standard practice gathered from several games' histories. The last column is a reading of the game's
code and content at one time: read the file named again before relying on a line.

## 2. Triggers

- **Branching arithmetic.** If each triggered event triggers again with chance p on each of M targets, r = p × M. For
  r < 1 the expected events per root are 1 ÷ (1 − r): 2 at 0.5, 5 at 0.8, 10 at 0.9, 20 at 0.95; at r ≥ 1 the cascade is
  unbounded. **A loop that can reach r ≥ 1 needs a structural break** (provenance, internal cooldown, decay, slot cost),
  never a tuned number.
- **Worked, on one of the game's gems:** Scatter Blast fires 10 projectiles (`Skill_ScatterBlast.asset`
  `ProjectileCount` 10). If each pierced twice and then chained twice (hypothetical counts), one use is up to
  10 × (1 + 2 + 2) = 50 hits, so an "on hit, trigger" effect on it has M ≈ 50 and needs p < 1 ÷ 50 = 2% for r < 1
  without a structural break. This is an inference: the real count depends on the targets in reach, and the skill sweep
  measures it.
- **The guards GGG and Blizzard used:**
  - GGG has said triggered skills pay their cost, sometimes more than a hand cast; PoE1 3.15 made most triggered skills
    pay mana: "creates more design space".
  - One trigger per skill; cooldowns rounded up to 33 ms server ticks; Cast On Critical Strike's 0.15 s became 0.165 s,
    about 6.06 casts a second (Path of Building for PoE1, 3.29).
  - Diablo IV: Unstable Currents' effects "are not treated as casts"; Splintering Energy at most every 0.2 s; an evade
    affix firing off automatic casts gave endless teleports, so it now counts "only … intentional cast" (Blizzard's
    own account).
  - GGG has said Cast on Shock's energy scaled with the triggered spell's cast time, and that a spirit cost is what made
    triggers balanceable in PoE2. The game has no Spirit (`references/principles.md`), so it needs another limiter.
  - Blizzard has said stacked split effects multiplied Firebolts until servers crashed (Diablo IV, Season 4).
- **The game's trigger rule** (`Docs/SkillMaths.md` §7): an internal cooldown on every trigger; a Triggered skill is
  not a cast and can't trigger; triggered skills pay their cost; cooldowns on the 33 ms tick. Big skills triggered by
  spammed ones are planned: that is the case this rule exists for.

## 3. Floors

- **Why:** Blizzard has said cooldown reduction made Diablo IV's active skills near-instant, "unlimited uh resource …
  unlimited damage resist", dwarfing every other choice; Season 4 capped gear's cooldown reduction at 75% and area at
  100%, while the skill tree may still pass it.
- **PoE2's own floor** is the server tick: skill speed is capped at 33 ms (Path of Building for PoE2 v0.23.1,
  `Modules/Data.lua`, `ServerTickTime = 0.033`; `Modules/CalcOffence.lua` applies it to a use's speed and to a
  hit's).
- **What a floor needs:** a minimum cost (a skill never becomes free), a minimum cooldown, and both under every
  reduction the game can stack (gear, tree node, support, unique, buff). The game sets neither: it takes PoE2's
  rounding (a cost reduction rounds up, so a skill is free only at 100% reduction; a cooldown rounds up to the tick:
  `Docs/SkillMaths.md` §3, §4), so the check is that no cost reaches 0 and no cooldown collapses under the
  reductions today's content can stack. Proposing a floor is an open design question: state it as a question with a
  recommendation, never as a settled default; where PoE2 has a value, recommend it.
- **Cancel refunds:** a skill abandoned in its wind-up refunds its mana (`AbilityRules.cs`). Probe: press and cancel
  in a loop must never gain mana or a cooldown reset.
- **A refund gives back resources, never time.** Whatever a use takes at its start and a cancel gives back (mana, heat,
  a charge, a tree's fill), a timer it touched runs on through the wind-up as if nothing were pressed, and one that ran
  out meanwhile ends as it would have. The bug this rule comes from: a cancelled Overcharge handed back the Overheated
  window as it was at the press, so pressing and cancelling held it open for free. PoE2's own rule: GGG has said a
  cancel saves the cost (ExileCon 2023), and its timers stop only by a stat that names it
  (`skill_cooldown_does_not_tick`, `*_do_not_expire`: the client's `stats.datc64`, client 0.5.5.10). Spec it in the
  abuse checklist's cancel row and test the loop frame by frame
  (`HeatGaugeTests.T10_PressingAndCancellingNeverHoldsTheWindowPastItsThreeSeconds`).

## 4. The tests GGG's and Blizzard's history asks for

| Test | What it checks | Pass if |
|---|---|---|
| Worst trigger loop | the strongest chain buildable from every support, node and item proc | r < 1 by construction (provenance or cooldown), whatever the numbers |
| +gem levels on the top items | `SkillGems.EffectiveLevel` adds every "+x to Level" and clamps to the table's top (`SkillGems.cs`); basic attacks hold 40 levels | no skill past the top of its table; damage at the top item's +levels stays inside the tier band (`skills-and-gems/power-budget.md` §4) |
| Speed sweep | attack and cast speed from 0 to the cap in small steps | use time continuous; no hidden breakpoints from frame or tick quantisation (Diablo II's 25 fps breakpoints) |
| Mana sustain | cost per second against regeneration and pool, per skill | at the gem levels a level-1 to level-20 character can use, not gem 1/10/20 (in PoE2 playthroughs, casters and the slam build ran dry in bosses) |
| Floors | cost and cooldown under every stackable reduction | no cost reaches 0 and no cooldown collapses (§3: the game sets no floors) |
| Least-used skill | the weakest skill's best build | inside the band; fix the bottom first, by levers in the order of Blizzard's Diablo II patch 2.4: scaling per level, supports, cost and delay, quality of life, raw damage last |

## 5. Per tree

- **A node that adds a tag is a buff of unknown size:** every conditional modifier on gear and the coming passive tree
  that names the tag switches on (`Tags.cs` conditions). Each new keyword "adds unplanned interactions" (Mark
  Rosewater, "Twenty Years, Twenty Lessons"): rank the top combinations of skill, node and support. Tag-adding nodes
  are few and budgeted.
- **A path that dominates** is the abuse a tree invites: measure pick rate per node; ≈ 100% is cookie-cutter, ≈ 0% has
  no place (Slay the Spire's metrics-driven balance).
- **Shape-changing nodes** (return, bounce, split): in Hades' development a returning thrown shield applied its boon to
  its owner, "do like 60 damage to you and then you would die". Every returning, bouncing or chaining projectile never
  hits its owner.
- **Combination bugs** show only when two modifiers meet: in Hades an effect failed on one enemy type under "this very
  specific combination of traits". The interaction matrix covers node × support × item, not each alone.
- **Late rewards can't be playtested in time:** two of Hades' late systems were "almost impossible to player test". A
  support earned from a special boss is checked by the sweep and these classes before anyone plays it.
- **A node reachable before its skill** is a trap: in PoE2 0.5, Tame Beast's node needed a gem the character couldn't
  yet cut.
- **Respec as an exploit:** respec is free for now (`Docs/SkillMaths.md` §7), so a tree can be swapped per fight;
  test that a swap mid-cooldown or mid-buff resets nothing it shouldn't.

## 6. Writing the checklist in a spec

- One row per class: "can this skill, node or support reach it? If yes, which guard, which test." "Not reachable" needs
  a reason (no trigger, no stack). Never leave a class blank.
- **A tuning change runs the checklist too**, on every path it changes: a changed node with no class answered is an
  unfinished change. A both-weapons skill's row counts its hits as uses × weapons, each rolling its own ailment.
- **The ten rows by name, every time**, area change and dying mid-use included even where the answer is "as the skill
  without its tree". Gear that changes the shape (a bow's added chain, Cable Bow,
  `Docs/Specs/itemization/SPEC-007-bases.md` §6.3) is priced on each branch's best, with a guard or a cap where it
  breaks the band.
- "When unsure, err weak": an overpowered object "will *always* get used" (Ian Schreiber's game balance course).
- Each guard names its test, and the test runs with a seed, so a finding can be reproduced blind by someone who did not
  write it.
- Damage that "is literally breaking the game or crashing the servers" is fixed at once, whatever the patch rules
  (Blizzard, on Diablo IV).
