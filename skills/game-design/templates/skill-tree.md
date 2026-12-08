# Skill tree: <skill> (`skill.<id>`)

The template for one active gem's skill tree: its nodes and their prices, its branches, its budget, and its tests. The
rules for a tree are `skills-and-gems/skill-trees.md`.

A tree **changes how the skill works**; magnitude comes from the passive tree, gear and gem levels. **Every node changes
how the skill works and comes with a price** (`skills-and-gems/skill-trees.md` §1a): adding projectiles with
Multishot's drawbacks counts, a node that just adds flat damage doesn't, and a number on its own is no node: it comes
from the passive tree, gear and gem levels. A smaller share on the hits a node adds is a price. Look at the PoE2
supports that fit the skill's PoE2 counterpart, as inspiration, never as a list. The tree is written beside the skill's
spec (`templates/skill-spec.md`), which it assumes: the skill works alone first, with its budget line.

| Field | Value |
|---|---|
| Skill and tier | the skill, its tier (Spam, Regular, Big) and its budget line from its spec |
| PoE2 counterpart | its spec's nearest PoE2 gem, or the skill types it is read by where the client holds no counterpart (`skills-and-gems/skill-trees.md` §1a) |
| PoE2 supports looked at | the build read and the command (`Docs/Studio/research/game-design/skills-gems/s7kd/poe2_support_fit.py --skill "<gem>" --narrow`), or the committed list it came from |
| Points | how many at the end of Act I and at character level 20, and where they come from (the gem's level: `Docs/SkillMaths.md` §7) |
| Where the choices live | on the gem (`Docs/SkillMaths.md` §7); what a trade of the gem carries |
| Respec | the rule (free for now: `Docs/SkillMaths.md` §7) |
| Size | tiers, nodes, nodes per path at full |
| Effects | each behaviour node's stand-in where its permanent effect doesn't exist yet: the existing effect it reuses, or the plainest new one that shows the change (`skills-and-gems/readability.md` §3); the permanent looks are visual effects' work, and Glacial Bloom's effect is left as it is |
| Excluded systems | none of: spirit, charms, light or heavy stun, the stun meter, armour break, electrocute, pin, deflection, endurance / frenzy / power charges; aggravate not assumed |

## 1. Layout

Draw the tree as a list: tier, node id, kind (behaviour, transformation with a price, taste, tag-adding), what it does
in one line, **its price** (what the player gives up: damage, speed, area or reach, cost, a cooldown, duration, a lost
mechanic, a condition of use, a smaller share on the node's own added hits; never the exclusive group's other node, an
anti-abuse limit or a condition on the benefit: `skills-and-gems/skill-trees.md` §1a), exclusive group (pick one of),
gem level it opens at, prerequisites, and the PoE2 support it takes an idea from, if any (name and build; "none" is an
answer).

| Tier | Node | Kind | What it does | Price | Exclusive with | Opens at gem level | PoE2 support or other precedent |
|---|---|---|---|---|---|---|---|

Rules: every node changes how the skill works and has a price; related nodes together; breadth near the start; a few
options 4–5 deep at most; no node forces a build; a taste node has a small real benefit (Last Epoch's practice). One or
two impactful things a node (GGG's own rule).

## 2. Branches

Each branch: the play it creates in one sentence, its setup and payoff (a payoff with no finale is a gap), **the PoE2
supports that fit the counterpart it looked at** (by name and build, and for each what the branch took, changed or
left; inspiration, so a branch owes PoE2 nothing and may also take what PoE2 has), which of the game's supports it is
meant to pair with, if any, and its other precedent (a Duelist variant, pre-1.0; a Diablo IV upgrade; a Lost Ark
tripod).

## 3. Budget (show the working)

| Path | Single-target DPS × | Pack DPS × | Coverage | Availability (cost, cooldown) | Safety | Net at full | Band (`skills-and-gems/power-budget.md` §4) |
|---|---|---|---|---|---|---|---|

Every multiplier against the skill with no points spent, from the skill sweep (cite its run and seed: the bench half or a
scratch run of one cell while the tree is built, the skill's full run once it is complete) or a line of arithmetic. A
choice is priced at its better option; a restricted benefit is no cost; when unsure, err weak. List every "more" in the
multiplier ledger (`skills-and-gems/power-budget.md` §5).

## 4. Abuse checklist

The ten classes (`skills-and-gems/abuse-cases.md`), answered per node and per full path: loops and repeats (decay, not
caps), cost and cooldown driven to zero, triggers, tag-adding nodes against every support, speed, stacking with
+levels.

## 5. Readability

Each behaviour node looks different in play; the hitbox matches the visual; the tree screen shows each node's effect in
one line (`skills-and-gems/readability.md`).

| Node | What the player sees (and whether the effect is a placeholder) | Hitbox = visual |
|---|---|---|

Every stand-in in the table is built to `Docs/Engineering.md` §9 and §10, with a test that reads each row from the
look.

## 6. Saves

Where choices are stored, the save version change, and how an old save loads (no tree: all points unspent).

## 7. Acceptance tests

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Tree rule | §1's table: each node's change and price | every node changes how the skill works and names a real price (a smaller share on its added hits counts); none only adds damage or a number on its own | rework the node before pricing |
| Dominant path | while built: the hand model, the bench half's tree tables, a scratch run of one cell for a behaviour (probe, seed); at completion: the skill's full run, every full path, one target and a pack (commit, seed) | none beats all others on both by more than the band | retune or merge |
| Dead node | the same | every node on some path inside the band | rework |
| Degenerate play | each branch is played (scripted play counts) | no loop, lock or trivial kill: no branch clears an arena Act I normal pack with one use (`Docs/Specs/skills/SPEC-025-skill-trees.md` §9); uses and seconds to clear reported | rework before tuning |
| Gem gate | each node's opening level | reachable at the character level the requirement table gives (`Docs/SkillMaths.md` §1) | move the node |
| +levels | equip and unequip a +level item | choices unchanged (+gem levels give magnitude only) | fix |
| Save | choose, save, load, respec, load | kept; former ids redirect | fix |
| Tag fit | every tag-adding node with every support | none fits without doing something | remove the tag |

## 8. Open design questions

Every number a player will feel, and every rule this tree depends on that isn't settled, as a question with the
options, the evidence and a recommendation. Nothing here is settled by writing it into the tree.
