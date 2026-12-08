# Skill trees: one per active attack or spell skill gem

How to design, budget and test a skill gem's tree: the game's rule for a node (a change to how the skill works, with a
price), where PoE2's supports come in as inspiration, how other studios built per-skill trees, and the evidence behind
each of the tree's rules.

The game's tree rules in one place: `Docs/SkillMaths.md` §7 and `Docs/Specs/skills/SPEC-025-skill-trees.md`. In short:
points come from the gem's level; the tree lives on the gem; respec is free for now; every equipped skill gem has its
tree; the game has no dedicated movement skill, and movement follows PoE2 (`skills-and-gems/weapons-and-skills.md` §1a);
+gem levels from items give magnitude only. Template: `templates/skill-tree.md`.

## 1. The game's rule and direction

- **The rule:** the game has a skill tree for each active attack or spell skill gem.
- **What a tree is for:** it lets the player change how the skill works.
  Supports are the other layer (`skills-and-gems/supports.md`).
- **Who doesn't get one, for now:** a weapon's basic attack, which is a gem that fills its own row and needs no
  tree. Glacial Bloom has no tree until its visual effects are redone: leave the skill untouched.
- **A node that needs a new effect** is designed with a placeholder stand-in: one of the game's existing effects where
  one can show the change, else the plainest new one that does (`skills-and-gems/readability.md` §3). Every stand-in is
  a placeholder: the permanent look is visual-effects work.

## 1a. The tree rule: PoE2's supports as inspiration, every node a change with a price

**The game's rule:** when designing a tree, look at the PoE2 supports that fit
its PoE2 counterpart skill for inspiration. A node may take an idea from one, change it, or come from anywhere else; it is
never ruled out because PoE2 has it, and never required because PoE2 has it. Each node changes how the skill works and
comes with a price, which is the main point. Adding projectiles to a projectile skill counts, with its drawbacks, as
Multishot I and II do; a node that just adds flat damage doesn't. PoE2's support list is never copied: it is used
merely as inspiration, which does not mean that something is avoided because PoE2 did it.

**What a node needs, both of them** (the rule; how to judge it is the craft's reading of the rule's words and PoE2's
supports):
- **It changes how the skill works:** its shape, delivery, targeting, timing, what it leaves behind, what it consumes, or
  a setup and payoff (§3's behaviour row). More damage does not count, whether flat, "more", "increased", a bigger share
  or damage on a condition (15% more against a bleeding enemy); nor does a number on its own (attack speed, cost, area,
  duration, reach) unless it comes with a change to how the skill is used.
- **It comes with a price:** something the player gives up when the node is taken, paid in the skill's own currencies
  (§5): damage (less on the hit, the main hit or every hit), speed (a longer use, cast, draw or charge), area, reach or
  range, cost, a cooldown, duration, a mechanic lost (no ignite, no pierce past a point, not usable while moving), a
  condition of use, or **a smaller share on the hits the node adds** (a node may
  charge only its extra hits, as Spark Bolt's forks at 60% less while the lance itself is unchanged). **These are not
  prices:** the other node of an exclusive group not taken (every node would pass); a limit that stops an abuse (one hit
  a cast); a condition on the benefit (§5: "a restricted benefit is never a cost"); added hits at the skill's full share
  (they charge nothing).
- **The added hits' share:** the player does not have unlimited tree points, so while the
  original skill may be unchanged, it still costs to take these nodes, and it still needs to be a choice. Charging only
  the extra hits is fine in this case. PoE2 pays so too: its Fork (forked projectiles 30% less,
  `Data/Skills/sup_dex.lua` in Path of Building; its row in `B_poe2_gems.csv`) and Pierce I (20% less after a pierce),
  while 0.5's Chain I and Multishot charge the whole skill. "Still a choice" is checked as every node is: the tree's
  dominant-path and dead-node tests (§6) catch a node priced so lightly that every build takes it.
- **What counts as the hits a node adds** (the craft's working reading, not a settled game rule: the game has no ruling on a
  payoff's price, so payoffs are designed on best judgement): the skill's own hit delivered
  again, to more enemies or once more: another projectile, a fork, a split, a chain, a bank's leg, an aftershock, the blow
  carried on to more enemies. A payoff that deals a share of the hit on a condition (a discharge, a burst or an eruption
  on a death) is added damage, not a smaller share of the skill's hit, and needs a price of its own. This is an
  inference.
- **The model is PoE2's Multishot:** Multishot I fires 2 more projectiles at 35% less damage and 20% less skill speed;
  Multishot II, 2 more at 25% less damage and 20% less skill speed (Path of Building v0.23.1,
  `Data/Skills/sup_dex.lua`; the client 0.5.5.10's `gemeffects` line: "Supports Projectile skills, making them fire
  extra Projectiles. Also lowers Attack and Cast speed of supported skills, as well as lessening their damage"). They
  do transform the way a skill works by adding more projectiles: it is more damage, but not in the way that it is just
  added flat damage. Other prices PoE2's 0.5 supports pay (the client's `gemeffects`, 0.5.5.10): Flamepierce and
  Freezefork give up the skill's own ignite or freeze; Dauntless can't be used until you have stood still; Breachlord's
  Amalgam adds a cooldown.
- **PoE2 is inspiration, never a list:** a node may take a PoE2 support's idea as it is, change it, or come from
  anywhere else. Neither "PoE2 has it" nor "PoE2 hasn't" decides a node; the two needs above do. The game's eight
  supports stay frozen and the support redesign's direction stands (`skills-and-gems/supports.md`): the rule is about
  tree nodes.
- **A number on its own is no tree node:** attack or cast speed, reduced cost, area, duration, a longer window. Such
  numbers come from the passive tree, gear and gem levels: on a skill tree they read as passive damage nodes. A number
  stays in a tree only as a
  trade that changes how the skill is used and pays for it (Full Draw's 40% longer draw for 40% more). The
  built trees' magnitude nodes are findings in the audit below.

**Where a tree's author finds the supports that fit:**
1. **What has already been read:** `Docs/Studio/research/game-design/skills-gems/s7kd/poe2_supports_0.5.5.10.csv`, every
   support gem the client 0.5.5.10 holds (633 support effects, 565 of them in Path of Building's 0.5 gem list by name;
   the rest unreleased or test gems), with its requirement and exclusion in words and GGG's own line; and
   `counterparts_narrow_0.5.5.10.txt` beside it, the supports that fit each built tree's nearest PoE2 gem. Path of
   Building's 0.5 numbers for each support: `B_poe2_gems.csv` in `Docs/Studio/research/game-design/skills-gems/` (567
   supports; `support_more_multipliers`). PoE2 1.0's
   supports (ExileCon 2026) and the melee videos' are evidence only: `skills-and-gems/supports.md` §8, §9.
2. **The installed client:** `python Docs/Studio/research/game-design/skills-gems/s7kd/poe2_support_fit.py
   --skill "<the counterpart's name>"` reads `skillgems`, `gemeffects`, `grantedeffects`, `activeskills` and
   `activeskilltype` and lists every support whose requirement the counterpart meets and whose exclusion it doesn't, by
   Path of Building's rule (`Modules/CalcTools.lua`); `--narrow` keeps the supports that ask for
   more than Attack, Spell or Damage (the ones that speak to what the skill is), `--types` takes skill types by hand. A
   new build: run it again and name the build it prints.
3. **Path of Building v0.23.1** for a support's numbers: `src/Data/Skills/sup_*.lua` (the row `B_poe2_gems.csv`'s
   `source_skill` names).
4. **Captures, then patch notes,** for 1.0's supports until its client ships (PoE2 1.0 releases 11 Dec 2026).

**The counterpart** is the skill spec's "Nearest PoE2 gem" row (Pile Driver's is Perfect Strike, Long Draw's Snipe,
Slag Blast's Molten Blast …). A skill whose counterpart the client doesn't hold (the sword skills: PoE2 0.5 ships no sword
gem, and Charged Slash and Earthrend are pre-1.0) is read by its types with `--types`, the types
named in the tree.

**What the tree writes:** each branch (template §2) names the PoE2 supports it looked at, by name and build, and what it
took, changed or left; each node (template §1) names what it changes and its price. A node with no PoE2 source says so.

**The built trees read against the rule**
(`Docs/Studio/research/game-design/skills-gems/Q_tree_rule_audit.md` and its `s7kd/tree_rule_audit.csv`): of the
twelve trees' 136 nodes, 53 change the
skill and pay for it (15 of them by a smaller share on the hits they add); 27 change it with no price, 11 just add damage
and 44 are magnitude nodes. Each verdict is the craft's reading of the node, an inference. A built node that fails the
rule is a finding to fix when its tree is reworked, never a precedent.

## 2. How other studios built per-skill trees

| Game | What a node does | Points and limits |
|---|---|---|
| Last Epoch | nodes on one skill's own tree; four sections (unique mechanic, damage over time, conversions and utility, catch-all) | skill level 1–20 from experience; at most 5 specialised skills, tied to the 5-slot bar; +levels from items raise the cap |
| Lost Ark | tripods: tier 1 minor, tier 2 stronger, tier 3 a transformation with a price (adds a cooldown, turns a static area mobile) | tiers at skill levels 4, 7, 10; one pick per tier; gear upgrades tripod levels, never the choice |
| Diablo II | the tree chose skills and its nodes "could modify existing skills" | one point a level; 20 hard points a skill; synergies count hard points only |
| Diablo IV, 2019 | ranks add about 33–37% damage each; some ranks add a part of the skill | ranks gated by character level; a pick-one capstone tier |
| Diablo IV, Season 4 | a weak skill's two upgrade nodes merged into one, the freed node given a new stacking bonus | — |
| Hades | Daedalus Hammer: rare, one weapon's moves changed, usually with a price, a pick of one | earned in the run |
| PoE1 3.9 ascendancy (shown 2019) | a pick-one node (extra chain, two pierces, or fork) with a cheap refund | one regret orb |
| Into the Breach | a four-tier, 18-node weapon tree, **cut** for readability | — |

Last Epoch's row is from Eleventh Hour Games' developers; Lost Ark's from community guides; the Diablo rows from
Blizzard's developers and what their footage shows; the PoE1 and Into the Breach rows from their developers' talks;
Hades' from its documentary footage, the price an inference.

**EHG's layout rules** (Justin Carpenter of Eleventh Hour Games): one designer builds each tree; related nodes sit
together;
moderate depth, "a few options 4 or 5 nodes deep"; more breadth and cross-links near the start; common nodes easy to
reach, niche ones harder; no single node forces a build; each tree's layout feels distinct; playtests hunt "degenerate
gameplay" before numbers are tuned (two Heartseeker nodes needed several rounds).

## 3. Node kinds

| Kind | What it does | Rule |
|---|---|---|
| **Behaviour** | changes shape, delivery, targeting, what the skill leaves behind, or adds a setup or payoff | the tree's main job. Each must look different in play: "if we didn't have a graphical change the skill Rune just felt … weak or even broken" (Blizzard, on Diablo III's runes) |
| **Transformation with a price** | a bigger change paid for by a cooldown, less area, less damage or a lost mechanic | Lost Ark's tier 3 adds a cooldown; Diablo IV's Endless Winter gives up Freeze for crit chance; Triskelion Cascade pays 40% less area, 30% less damage and a cooldown of 800% of the empowered cast time |
| **Magnitude** | numbers: damage, area, speed, cost | Lost Ark leaves magnitude to gear and levels; must be felt: "at least you know 5% boost to damage so you can feel the difference" (GGG). **Not a node of the game's trees** (§1a): a number on its own comes from the passive tree, gear and gem levels; it stays in a tree only as a trade that changes how the skill is used and pays for it |
| **Taste** | a look or feel choice | give it a small real benefit, so it is neither a wasted point nor mandatory (Heartseeker's curved path got a slow chance; EHG) |
| **Tag-adding** | the skill gains a tag | a tag decides which supports fit and which gear lines count, so adding one is "a buff of unknown size" (an inference); a change of form changes the support pool (GGG has said so of 0.3's gems) |

**Every kind needs the tree rule's two** (§1a): a behaviour, taste or tag-adding node changes how the skill works and,
like the transformation row, pays a price for it.

Working rules for nodes (inferences from the sources named):
- **One or two impactful things a node**, not stat clutter (GGG, ExileCon 2019). "Making the numbers awesome"
  (Blizzard, BlizzCon 2010).
- **A downside buys a bigger, felt bonus**, but don't overuse it (a GGG developer).
- **Extra layers dilute nodes**: "fundamentally everything competes with every other thing" (a GGG developer).
  Keep the tree small enough that each node matters.
- **Decay, not caps, for repeats** (Last Epoch's Recurve × 0.8 each time: from 100% the expected repeats are ≈ 2.73).
- **A tree-unlocked thing never needs a gem level the character can't use yet** (PoE2 0.5's Tame Beast tier trap).
- **A combo node needs its finale**: a setup with no payoff is a design gap (a GGG developer).

## 4. The tree's rules, with the options and evidence behind each

**Points.** *The game's rule:* points come from the gem's level. The options: from gem level (Lost Ark's tiers at skill
levels 4/7/10; Diablo IV ranks gated by level); from use (Wolcen, recalled, not verified; Last Epoch's model
unconfirmed); or earned
(Hades' hammer). **Gem levels are low in PoE2's Act I:** main gems end Act I at level 4–5 and a
level-20 character can use gems up to level 6 on PoE2's table, which the game uses (observed in the playthroughs;
`skills-and-gems/poe2-gem-baseline.md` §1). So a tree has about 4–6 points across all of Acts I–II, and the tree is
sized to the levels a level-20 character reaches.

**Where it lives, which decides trade.** *The game's rule:* the tree lives on the gem, so a traded gem carries its
choices. The other option is on the character, keyed by skill, where the
gem carries only its level. The case for it: Lost Ark lets gear touch magnitude, never choice, "so trade can't sell
behaviour that is out
of budget", and one copy of each skill gem makes a per-skill tree on the character unambiguous.

**Respec.** *The game's rule:* free respec for now, with no reset item. The evidence: Diablo II's designers "hate"
respec and "always lose the argument" (Brevik and the Schaefers). GGG: a costly respec forced the old Atlas tree's
bonuses to be watered down, so behaviour choices moved to a
small tree that switches in one click; a pick-one node was made cheap to refund
(ExileCon 2019). Diablo III locked swaps in combat ("less committed"; a 3 s
cooldown). Last Epoch charges time, capped. Diablo IV charges gold rising with level (recalled, not verified).
Small trees make cheap switching safe.

**Size.** *The game's rule:* about 3 tiers of 2–3 exclusive behaviour choices, fitted to the points above; no magnitude
nodes: the tree's size counts behaviour and transformation nodes only (§1a). The evidence: EHG: 4–5 deep. Lost Ark: 3
tiers, one choice each. Into the Breach cut an 18-node
tree. Content grows with skills × nodes, and every behaviour node needs gameplay and effects
work. Author two or three trees first and play them before writing more.

**How many skills carry a tree.** *The game's rule:* every gem on the bar has its tree; the bar is the bound. It is
always bounded elsewhere: Last Epoch 5, matched to its bar; Torchlight and
Wolcen 5 slots. The game's bar has five rows (`Assets/Game/Gameplay/Progression/PlayerSkillBar.cs`),
plus the basic-attack row.

**Which skills.** Attack and spell gems. Basic attacks: none for now. The game has no dedicated movement skill.
PoE2's dodge roll is no gem and takes no modifiers. **Movement follows PoE2:** a
tree may give a skill the movement its PoE2 counterpart has (toward an enemy, away from one or anywhere else, with the
hit or effect that goes with it), as Rending Strike's Lunge and Pile Driver's Advancing Ram do,
and no tree is required to add any. A movement node is judged by the skill's purpose and how it's used, with its whole
skill set in view and how the set combos, never added skill by skill (`skills-and-gems/weapons-and-skills.md` §1a).
Because the game's skills are its own design, the counterpart's movement sizes a node and allows it, never puts it in
the tree because PoE2's skill moves.

**What nodes may do.** *The game's rule:* every node changes how the skill works and pays a price; flat damage doesn't
count; a number on its own is no node (it comes from the passive tree, gear and gem levels); a
smaller share on the hits a node adds is a price (§1a). A node may
add a tag only when the skill then honours that tag's mechanic, and the tag is budgeted
(`skills-and-gems/tags-and-keywords.md`; §3's tag-adding row). The evidence: behaviour from the tree, magnitude from
gear and levels (Lost Ark); GGG's
small trees hold "how things behave … as opposed to just like x% increased something".

**+gem levels from items.** *The game's rule:* +levels raise damage only, never tree points, so unequipping never
strands a choice (Diablo II's split). The evidence: Last Epoch: +levels raise the cap, and removing the item removes
points unless
spare points cover it. Diablo II: +skills never fed synergies, only hard points did. Diablo IV: an affix
pushes a talent past its maximum, on purpose; Season 4 narrowed ranks on items to one
skill. The game already adds +levels by tag (`SkillGems.cs`).

**Stances.** *The game's rule:* the game has no sword stances. Stances are the Duelist's
signature system and are not taken, as a gem, a tree branch or a node. The evidence: they are the Duelist's identity.
Ready Stance is held; Sand and Blood are entered by heavy
stun, a frenzy charge or a parry, all excluded or tied to excluded mechanics (GGG's Duelist deep dive and Q&A).
GGG leaves other routes: supports, uniques, blood pools. Stances need several
stance skills, and sword numbers are pre-1.0. What a stance shows (a short window
between skills, a held entry, variants shown on the bar, `skills-and-gems/readability.md` §8) may inspire a mechanic
of the game's own, sized on its timings.

## 5. Budgeting a tree

- Price every node in the budget currencies: single-target and pack damage per second, coverage, availability, safety,
  setup, utility. A choice is priced at its better option; a restricted benefit is never a cost;
  when unsure, err weak.
- Each branch is priced alone and at full; the full tree's net multiplier sits inside the game's band for its tier
  (`Docs/SkillMaths.md` §7, Budget line and tiers; `skills-and-gems/power-budget.md`). Every "more" on a node goes in
  the multiplier ledger.
- A finished tree is the base supports sit on (`skills-and-gems/supports.md` §2): budget the tree first, then any
  support on top.
- The aim per skill is GGG's "110 percent": strong and fun, never above the best (Chris Wilson).
- **Price the weapons the sweep holds:** a hand model prices the class the skill sweep reads the
  skill with (two swords for a sword skill, `SweepWeaponClass`), or the sweep's hand-model test
  (`Docs/Specs/skills/SPEC-029-skill-sweep.md` §8, test 13) sets unlike beside unlike. A both-weapons
  attack hits once with each weapon, and each hit leaves its own ailment sized from that hit alone; only the strongest bleed or
  ignite acts (PoE2: Path of Building v0.23.1 `Modules/CalcOffence.lua`; the game's `Ailments.cs`). So with two weapons
  a bleed, and a rupture or burst that reads it, is worth half a use's hits, not a whole use's. Rending Strike's Open Wound +
  Execution priced × 1.497 on one sword and read × 1.307 on the sweep's two (`Docs/Balance/a34h/`). Before calling a model or
  the game wrong, read the model's fight again with the arena's weapons, its effect point and its kept-ailment rule
  (`Docs/Balance/a34h/mirror.py`), and probe the arena on the same seed with the model's weapons
  (`A34hBleedProbe.cs.txt` beside it).
- **Match the model's hit test to the game's:** before pricing a shape (an arc, a circle, a
  line), read the game's own test and use it. The game counts a monster in an arc by its centre, anything within 0.5 m
  always (`SkillUser.cs`, `minDot` from `ArcAngle`). A model that counted the
  body's edge made a 60° Flurry behave like about 136° at 1 m and priced the narrowed arc's pack cost at about 1% where
  the arena reads about 23% (`Docs/Balance/SkillSweep_Trees.md`, seed 3). PoE2 counts the same way: its melee cone takes a body
  whose edge is within reach and whose centre is inside the angle (client 0.5.5.10, the executable's `MeleeAttackAction`
  prediction). Every hand model's arc and
  cone test counts the centre (`Docs/Balance/SPEC-026/trees.py`, `area_gems.py`, `sword_gems.py`, and the tree models
  that import them): reach to the
  body's edge (`dist ≤ reach + BODY`), the angle on the centre, within 0.5 m always. A new model copies that test, never the
  edge rule. When the arena and a model differ by more than the hand-model test's 10%, find which rule differs before
  pricing any change on the model.
- **Every tree's row in the spec, the model beside it:** the spec prints every legal full tree's price, not a sample,
  and its model and report sit under
  `Docs/Balance/<SPEC>/` with the seed, so anyone can re-run them. A price nobody else can run is marked down. A value
  written in a node is the value its open question
  recommends; where the question recommends another, the node says so.
- **Read an OVER by the nodes that carry it, on the measure the spec names:** before retuning a
  tree over its band, probe the arena on the tree run's own machinery with the behaviour nodes alone, then one other node at a time
  (`Docs/Balance/hn4s/`: `Hn4sProbe.cs.txt`, checked by reproducing a recorded row). Power Shot's × 1.694 was its magnitude nodes'
  (Wide Blast × 1.076, Quick Draw × 1.068 on Plunging Shot; Broadhead × 1.18 on Rail Shot), its behaviour nodes alone × 1.475;
  those nodes are no longer tree nodes (§1a), so the tree is reworked and read against the band again, and nothing is
  retuned before that. And read the band on every pack the tree spec
  names: Spark Bolt's tree is read on the better of the open disc and the corridor, and with the corridor unfought its wall-bank nodes read
  dead while the corridor put the tree over (× 1.625, `Hn4sCorridorProbe.cs.txt`). A verdict on a measure that can't see a node's
  payoff is no verdict on it: say so, and fight the measure (the corridor is part of the tree run:
  `Docs/Specs/skills/SPEC-029-skill-sweep.md` §4.4, test 24).
- **A test of a shape change tells the two shapes apart:** a dummy placed between the new and the old edge (Flurry's test
  6 put its side dummy at 70°, outside both 60° and the skill's own 110°, so it passes either way).

## 6. Testing a tree (the skill sweep runs them)

**When** (`Docs/Specs/skills/SPEC-029-skill-sweep.md` §3b): while a tree is being designed, its rows read the hand
model, the bench half's tree tables and a
scratch run of the tree in one cell (`SkillSweepTreePlan`, one skill, the top cell) for a behaviour the bench can't see; dominant,
dead and the hand-model test on the arena's measures are read at the skill's full run, once the skill is complete with
its tree. Write each row's measure that way: the quick tool now, the run named.

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Tree rule | each node's row: what it changes and its price (§1a) | every node changes how the skill works and names a price that is one (a smaller share on its own added hits counts; the group's other node, an anti-abuse limit or a condition on the benefit don't); none only adds damage or a number on its own | rework the node before pricing it |
| Dominant path | the sweep: damage per second for every full path, one target and a pack (the hand model and the bench half while the tree is designed; the skill's full run at completion) | no path beats every other on both axes by more than the game's band | retune or merge nodes |
| Dead node | the same | every node is on some path within the band | rework the node |
| Degenerate play | someone who did not design the tree plays each branch (EHG's order: play first, numbers after) | no loop, lock or trivial kill (a trivial kill: one use clearing an arena Act I normal pack at the tree's top cell, `Docs/Specs/skills/SPEC-025-skill-trees.md` §9; uses and seconds to clear reported as information) | rework before tuning |
| Visible change | each behaviour node in play | it looks different | give it a placeholder stand-in effect (§1); the permanent one is visual-effects work |
| Gem gate | each node's required gem level | reachable at the character level it opens | move the node |
| +levels | equip and unequip a +level item | tree choices unchanged | fix the rule |
| Save | choose, save, load, respec, load | choices kept; former ids redirect | fix |
| Tag fit | each tag-adding node with every support | no support fits without doing something | remove the tag |

## 7. Branch candidates from PoE2's Duelist (pre-1.0)

GGG built "how the skill works" variants into single sword gems: Perforate's blood waves or sand disks;
Cyclone's blood or sand; Worldcutter's blood ground or sandstorm; Blade Plunge's blood pools, sand disks or
charged-blade bolts; Charged Slash's Readied Spin; Haemorrhage's immediate final strike. The clean combo carriers need
no excluded mechanic: Buried Blades, Wind Blades and Bleeding. Strip anything that runs on a mechanic the game excludes
(`references/principles.md`) before borrowing a variant. These are candidates for the sword gems' trees, not designs,
and the readings are pre-1.0 (poe2db's datamine), unverified until 1.0. Read them under the game's own-design rule
(`skills-and-gems/weapons-and-skills.md` §9): a variant's shape, price and timing may be taken; the stances and a
PoE2 skill's core mechanic may not.

## 8. Branch ideas from PoE2 1.0's Duelist (ExileCon 2026; candidates, not designs)

Kevin Readen's first-ideas sheet (shown on screen at ExileCon 2026) lists mechanics that fit tree branches without
excluded
systems: **skill flow** ("Many Sword Skills might have increased Attack speed if used after a different Sword skill");
**skills used while channelling block or parry**; **behaviour by weapon setup** (one-hand and off-hand, two-hand, dual
wield); **optional reactivation** ("There is no malus to not doing so and this 'perfect timing' is meant to be
optional"). GGG's own 1.0 variants show the shape of a branch: a skill that changes in a state, dual-wield extra hits
(`skills-and-gems/weapons-and-skills.md` §8); the Ready, Blood and Sand Stance versions themselves are the Duelist's
and never the game's. Every idea is designed as the game's own before it is a branch, and is a branch only if it
changes how the skill works (§1a).
