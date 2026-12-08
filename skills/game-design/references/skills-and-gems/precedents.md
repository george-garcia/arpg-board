# Precedents: other games' skill systems, what to copy and what to avoid

What other action RPGs and a few other games did with skills, trees, supports and triggers, and what each cost. Use it
when proposing a skill mechanic: if another game shipped it, say what it did and what it cost. Path of Exile itself is
in `skills-and-gems/poe2-gem-baseline.md` (the baseline) and `skills-and-gems/design-ledgers.md` §1 (GGG's
decisions).

Each line is the studio's own account (a talk, an interview, patch notes) unless it says otherwise. "Community account"
means a wiki, a guide or a host: treat it as unverified, and doubly so where it says "from memory". "Observed" means
seen in footage. Lines marked **Overtaken** are kept for the reasoning, not as options.

## 1. Diablo I (1996)

- **Spells from books, gated by an attribute.** Each book raises a spell's level; each level needs 20% more Magic, so
  a class's Magic cap set how far it went (community account). Avoid: a stat gate the player can't plan around.
- **Spell level lowered mana cost to a floor** (Firebolt 6 → 3, Fireball 16 → 10; community account). Note: a cost
  floor is old practice; the game sets none (`skills-and-gems/costs-and-cooldowns.md` §5).
- **Life as a second cost** on two spells (Bone Spirit, Blood Star; community account). Note only.
- **The turn system priced each action, down to a step's direction**; real time was proved by feel in one weekend.
  Copy: judge a skill's feel in play before its numbers (`references/principles.md` J-4).

## 2. Diablo II (2000) and Resurrected (2021)

- **Trees were made to stop bad characters**, a Diablo I problem, and their nodes "could modify existing skills". Taken
  from strategy games' tech trees. Copy: the game has a tree per skill gem; D2's reason (guard rails on choice) is one
  of its jobs.
- **The tree was costly and late.** Copy as a warning: budget the trees' authoring.
- **Synergies (1.10, 2003)** rewarded spending points early and pushed builds to one main skill plus 3–4 maxed feeders;
  only hard points fed them, never +skills from items (the last part is a community account). Avoid: a feeder tax that
  makes hybrids worse. Note: D2's +skills not feeding synergies is a precedent for the game's rule that +gem levels
  give magnitude only, never tree points (`Docs/SkillMaths.md` §7).
- **Items granting a class's own skill gave a lower level** to that class. Note only: in the game no item grants a
  skill (`Docs/SkillMaths.md` §6).
- **Breakpoints:** 25 fps animation made attack and cast speed matter only at thresholds (community account). Avoid
  hidden breakpoints; the skill sweep looks for them (`skills-and-gems/abuse-cases.md` §4).
- **D2R 2.4 (2022):** retargeted synergies, raised per-level growth on weak skills, cut casting delays and mana growth,
  and had to roll two changes back. Copy: lift the least-used skills first, inside the fantasy.
- **Respec:** the three founders dislike it and "always lose the argument"; Brevik built a deliberately hard one into
  his own game. Note: one side of the respec question; the game's respec is free for now.
- **The mana pool exists to stop skill spam; every system has limiters.**

## 3. Diablo III (2012) and Reaper of Souls (2014)

- **Skill points removed:** points were "commitments before you even know what you're committing to"; "6 skill choices
  actually creates more build diversity than 7". **Overtaken** for the tree itself (the game has a tree per skill gem);
  still evidence for bounding the number of trees a character runs.
- **Runes: one of five authored variants per skill.** The 2010 runes were loot with seven ranks tied to difficulty;
  still socketed runestones in 2011 (observed). **Overtaken** as the tree layer. Copy: a variant **without a visual
  change "felt kind of weak or even broken"**: a behaviour node needs a visible change
  (`skills-and-gems/readability.md`).
- **"Making the numbers awesome":** a passive shouldn't read like a rounding error. Copy: every node felt
  (`references/principles.md`).
- **Too much synergy narrows builds:** three dodge passives that only paid together were removed. Copy: no node that
  only pays with another node.
- **5% better than other builds is fine, 50% is not.** Copy as a tolerance band
  (`skills-and-gems/power-budget.md` §4).
- **Free swaps in combat removed** as "less build commitment"; the launch rule was a 3 s cooldown on changes (as David
  Sirlin reports it). Note for respec.
- **Free mana before the tools exist** (levels 1–10). Note for the sustain check: Act I's sustain test is at levels
  1–20.
- **A skill that does everything becomes the only button:** Zeal failed and was cut to a rune; a rune everyone took for
  one feel trait had the trait folded into the base skill. Copy both: for the ten Act I gems and for tree nodes
  everyone takes.
- **Reaper of Souls moved build identity to items:** legendaries that "break the game"; launch legendaries were "piles
  of stats"; six-piece set bonuses then grew into very large multipliers (community account, from memory, not
  verified). Avoid: letting items pick a skill's behaviour over its tree (Lost Ark's split, §8).
- **"In a killing game, kill-faster always wins."** Copy: damage nodes will crowd out utility unless budgeted apart
  (`skills-and-gems/power-budget.md`).

## 4. Diablo IV (2023–2026)

- **2019 design: ranks add power, some ranks add a part of the skill.** A capstone that **switches off one of the
  class's own mechanics to buy power** (Endless Winter). Copy: a node may trade a behaviour away.
- **An item turned Teleport into a damage skill**; an affix pushed a talent past its rank cap. Note for +gem levels,
  which give magnitude only in the game.
- **Cooldown reduction made skills near-instant**; Season 4 capped gear's cooldown reduction at 75% and area at 100%,
  while the skill tree may still pass the cap. Note for floors and caps by source: the game sets no floor
  (`skills-and-gems/costs-and-cooldowns.md` §5).
- **Vulnerable was a multiplier on a multiplier**, must-take, fixed by moving it to an additive bucket, which needed
  changes all through the power systems. One skill reached 10^37 damage. Copy: the multiplier ledger
  (`skills-and-gems/power-budget.md` §5).
- **A generic 30%[x] while Healthy was "generically powerful"** and became conditional and defensive. Season 4 kept
  `[x]` and added `[+]`; conditional bonuses moved where players opt in. Copy: prefer conditional to unconditional
  "more"; show which bucket a bonus is in.
- **Triggers:** automatic casts stopped counting as casts after an evade-reset loop; split-and-copy effects crashed
  servers on the PTR. Copy: the trigger rule (`skills-and-gems/combos-and-triggers.md` §2).
- **Skill ranks on items limited to one skill per item**, and two weak upgrade nodes merged into one. Copy: tune a tree
  by its nodes; merge the weak.
- **Scoundrel's Kiss** turned Rapid Fire into an exploding barrage that kept every modifier and its single-target role.
  Copy: the model for a support that changes a whole skill (`skills-and-gems/supports.md`).
- **No nerf aimed at diversity until compelling alternatives exist; meta changes at season start.** Copy: nerf timing
  (`references/tuning-workflow.md`).
- **A persistent minion pays with a skill slot** ("the weight of an ability"). Note: one option if a persistent skill
  is ever designed (`skills-and-gems/costs-and-cooldowns.md` §6).

## 5. Last Epoch (Eleventh Hour Games)

- **A specialization tree per skill, at most 5 specialized**, matched to the action bar. Copy: the game's tree per
  skill gem is this model; the bound informs how many trees a character runs.
- **Item levels, not item nodes:** affixes add levels to one skill or all; losing the item removes points unless spare
  points cover it (community account). Note for +gem levels.
- **Respec costs time, not an item:** a new skill starts at a capped minimum level with an XP catch-up (partly a
  community account). An option for respec, if it stops being free.
- **How a tree is built:** related nodes together; moderate depth, a few options 4–5 deep; breadth near the start;
  niche nodes harder to reach; no node forces a build; one designer owns it; playtest for degenerate nodes before
  tuning numbers. Copy (`skills-and-gems/skill-trees.md`).
- **Decay, not a cap:** Recurve chance ×0.8 per recurve, so even from 100% the expected count is ≈ 2.73 (the studio's
  rule; the arithmetic is worked here). Copy for repeats and chains (`skills-and-gems/abuse-cases.md`).
- **A taste split became a node with a small real benefit.** Copy for cosmetic-behaviour nodes.
- **How skills gain experience is unconfirmed.** Don't cite Last Epoch for how gems level.

## 6. Grim Dawn and Titan Quest (Crate, Iron Lore)

- **Celestial powers: one proc per skill**, bound to a mastery or item skill, levelling only while bound; multi-summon
  units share one cooldown (community account). Copy: exclusivity per skill; precedent for a rare support earned
  outside the gem system.
- **Transmuters: one exclusive behaviour change per skill** (community account, from memory, not verified). Same
  pattern.
- **Respec with dependencies and a boss-dropped full reset** (community account). An option for respec.

## 7. Torchlight Infinite (XD)

- **Support slots belong to the character's skill slot**, 5 per skill, bought with a progression currency (community
  account). Note for sockets on basic-attack gems.
- **Persistent effects seal mana:** PoE1's reservation renamed; every support has a mana multiplier (community
  account). One option for persistent skills (`skills-and-gems/costs-and-cooldowns.md` §6).
- **A trigger takes the first support slot** (community account): the trigger pays a slot before any other limit.
- **One Main Skill** gets the big effects (community account). Copy for big supports: name one skill, not the loadout.
- **Core talents "change skill effects or overhaul a build"; consistent tagging lets players rebuild.**

## 8. Lost Ark (Smilegate)

- **Tripods: one pick per tier at skill levels 4, 7, 10**; tier 3 changes heavily and may add cooldown for it
  (community account). Copy: transformations cost more and sit deeper.
- **Gear levels a tripod, never picks it:** behaviour from the tree, magnitude from gear, so trade can't sell
  behaviour out of budget (a reading of the system, not the studio's statement). Copy: this is the game's split too.

## 9. Wolcen

- **Skills from consumable items, five slots, weapon-defined; modifiers from skill levels** (community account).
  Skills levelling from use is from memory, not verified. An option for how gems level, which the game doesn't take
  (it has no gem experience); launch problems show a novel skill system doesn't carry a game (community account).

## 10. Hades (Supergiant)

- **A boon names the action it changes** (Attack, Special, Cast, Dash), one god per slot, choice of three (observed).
  Copy: a node names what it changes in the skill (`skills-and-gems/readability.md`).
- **The Daedalus Hammer changes how one weapon's moves work**: the closest model for a per-skill tree with a price
  (observed; the comparison is an inference).
- **A move-while-firing gun became standing fire, a grenade and a reload.** Test for the arm cannon's reload skills.
- **Tuning is driven by what nobody picks**; testers are assigned to unused options. Copy for the sweep and playtests.
- **Bugs hide in combinations** (one boon pair; 60% of feedback is tuning, hardest from combinations). **Two late
  systems were "almost impossible to player test".** Warning for supports earned from special bosses: simulate them.
- **A strong boon was replaced by something simpler and its idea moved to a weapon aspect.**

## 11. Other studios in the videos

- **DOOM (id):** reload was cut because it forced the player out of the fight; every idea passed a "push forward"
  filter; mods are "ability modifiers, not stat upgrades" (the last reading is an inference from the talk). Copy: the
  arm cannon's reload must pass a test like this; tree nodes change behaviour.
- **Into the Breach (Subset):** telegraphs fully reliable, showing target and type; a four-tier, 18-node weapon tree cut
  for readability; reward choices fail when one option is ten times better. Copy: build only nodes the tooltip and
  screen can show.
- **Slay the Spire (Mega Crit):** "every card should have its place", judged by pick rate with confidence intervals;
  stratify data (Madness's selection bias); cut slow, grindy, optimal loops first. Copy for node and gem viability.
- **Magic: the Gathering (Rosewater):** name every mechanic as a keyword with one meaning; two reasonable cards can
  combine into a broken one; "you don't have to change much to change everything"; a card everyone rates 7 has failed
  (applying these to skills is an inference). Copy for tags and for supports.
- **God of War:** studied; the talks hold nothing on hit-stop.

## 12. Patterns across all of them

These are inferences drawn from the sections above.

- The number of modified skills is always bounded (Last Epoch, Torchlight, Wolcen, D3's six slots).
- Transformations are a separate, costlier tier from small numbers (Lost Ark tier 3, D4's capstones).
- Exclusivity is the main stacking control.
- Items reach skills through levels and magnitudes more than behaviour; where they grant behaviour, it's the rarest
  items (D4's uniques, D3's sets).
- Triggers always carry an extra price (D4's casts rule, Torchlight's slot, Grim Dawn's cooldown).
- Every studio that let unconditional multipliers stack had to cut them later (D3's sets, D4's vulnerable and S4).
