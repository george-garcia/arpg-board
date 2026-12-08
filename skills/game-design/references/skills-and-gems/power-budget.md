# Power budget: tiers, the budget line, the multiplier ledger, the power share

How a skill, a tree and a support are priced: the tier a skill is measured in, the budget line every spec carries, the
band a full tree must land in, the ledger of "more" multipliers, and where a character's power comes from at Act I's
levels. Template: `templates/skill-spec.md` (its budget line). The more-ledger's mechanics are
`combat-progression/balance-maths.md` §4 (rule M1); the time-to-kill bands are `combat-progression/balance-reports.md` §4;
this file sets how a skill, a tree and a support use them.

The game's rules (`Docs/SkillMaths.md` §7): every skill spec carries the budget line; a full tree's best path is ×1.5
and each branch at least ×1.15, the same for all tiers on each tier's own measure; the multiplier ledger is a report
with no ceiling; PoE2's gem tables are the base and the tree a bounded layer on top.

## 1. The tiers

| Tier | How often it's used | Its measure (the number its budget is checked on) |
|---|---|---|
| **Spam** | every second or faster | damage per second against a reference pack, with cost per second against sustain |
| **Regular** | every few seconds | damage per second against one target and against the pack, both |
| **Big** | a few times a fight | damage per use and per cooldown cycle against one target (a rare, a boss) |

- The FX brief already sorts every skill into these three tiers for effect density (`Docs/SkillFxBrief.md` §2 "How
  often it's cast"); the same tier indexes its gameplay budget, so one word means one thing.
- A tier is declared in the spec, never derived after tuning. A skill whose real use rate puts it in another tier is
  re-tiered openly, as a design question with a recommendation, not re-tuned silently.
- Cooldowns place a skill in Big only for a stated reason (`skills-and-gems/costs-and-cooldowns.md` §4).

## 2. The budget line (every skill, tree and support spec carries it; a spec without it is not finished)

One line, filled from the skill sweep, never by hand once the sweep exists. While the skill is being built it reads the
bench half and the hand model, marked so, and for the pack fields a scratch run of one cell where the bench can't see
them; the skill's full run fills the line once the skill is complete with its tree
(`Docs/Specs/skills/SPEC-029-skill-sweep.md` §3b; `references/specs.md` §4a):

| Field | What |
|---|---|
| Tier | Spam, Regular or Big (§1) |
| DPS, one target | at the gem levels a level-1 to level-20 character can use (gem 1–6 under PoE2's table) |
| DPS, pack | at the sweep's reference pack density |
| Coverage | expected targets hit (area grows with radius², `Supports.cs`; projectiles, pierce, chain) |
| Availability | share of a fight it runs at that rate: cost per second against sustain, cooldown |
| Safety, setup, utility | range and movement; wind-up and conditions; debuffs and tags it gives others |
| Cost | mana per use and per second at the same levels |
| For a tree or support | its **net multiplier** on the skill's measure, and its cost multiplier |

- **One currency.** Every cost and benefit is turned into the tier's measure (damage per second; after Ian Schreiber's
  cost curves). "A restricted benefit is never a cost"; "a choice is priced at its better option"; "when unsure, err
  weak".
- **Net multiplier, worked:** a support with +40% targets and 25% less damage is ×1.4 × 0.75 = ×1.05 against packs and
  ×0.75 against one target.
- **Check order** for a weak skill (GGG's own): the default attack first, then the base skill's numbers, then supports
  and tree, then items, with pack coverage judged apart from single target.

## 3. Where a skill's power comes from at Act I's levels

| Source | What it gives by the end of Act I (character 13–16) | Working |
|---|---|---|
| Gem level, attack | ×1.42 from gem 1 to gem 5 (100% → 142%) | PoE2's default-attack curve as the game holds it: `Skill_SwordSlash.asset` levels 1 and 5; Path of Building's attacks share it |
| Gem level, spell | about ×3 from gem 1 to gem 5 | PoE2's formula: ratio = (1 + 0.13 × 13.07) × (1 + d)^13.07 with actor level 14.07 at gem 5; d ≈ 0.0074 from Fireball's 10.1 → 73.2 at gem 10 (5.589 × (1 + d)^35.3 = 7.25); 2.699 × 1.101 = 2.97. The value of d is fitted, an inference, not read from data |
| +2 gem levels, spell | about +50% (gem 5 → 7) | formula: 3.768 / 2.699 × 1.0074^8.22 = 1.48; in one recorded PoE2 playthrough, +2 to spell levels raised panel damage by about 50% (observed) |
| +1 gem level, attack | about +7–8% (gem 4 → 5: 1.32 → 1.42; 5 → 6: 1.42 → 1.53) | `Skill_SwordSlash.asset` |
| The weapon, attack | in a recorded PoE2 playthrough, Pounce rose 39 → 133 on the panel (×3.4) with no gem change, from weapon upgrades | observed in footage |
| Supports | two sockets on every skill through Act I in every run; few socketed (1 in one run; 6 across 4 skills in another) | observed in recorded PoE2 playthroughs |

**What it means** (an inference, not verified): in PoE2 a spell's growth sits in its gem and an attack's in its weapon.
Main gems end Act I at their requirement cap, gem 4–5. A per-skill tree is a new layer on top of both. GGG has said
what it does when it adds a layer: lower the base, or every node has to be small (the Atlas tree).

## 4. Bands per tier

GGG's method, not its numbers (the 50k / 500k DPS figures are pinnacle endgame, far past level 20): one known target
life, a benchmark DPS for an ordinary build, an accepted band above it (up to 10× faster is "okay"), and a nerf line
beyond, aimed at the stacked multiplier, not the base.

- **Time to kill by rarity** (Chris Wilson): "the white monster gets off half an attack the blue monster actually gets a
  chance to do an attack and rare monsters last more than one and a half seconds ideally". The measured campaign bands
  are `combat-progression/balance-reports.md` §4: normal 1–3 s, magic 1.5–3× normal, rare 5–8× normal (Act I ≈ 5–12 s),
  Act I bosses 30–120 s, Count Geonor 120–150 s (these bands are provisional). Name the target content first: GGG has
  said it keeps Uber bosses out because the hardest content defines a "viable" build.
- **Between skills:** GGG has said every adjusted skill lands "at 110 percent"; a nerf goes "150 → 110", not to zero; a
  new skill stronger than the best existing one is "terrible", weaker is ignored. Blizzard, 2011: a build 5% stronger
  than any other is fine, 50% is not.
- **A felt step:** "at least … 5% boost to damage so you can feel the difference" (Chris Wilson's GDC talk); a node
  should read big, "25 50 100%" (Blizzard, on Diablo III before its release); "every notable is felt", especially early (GGG).

**The bands weighed for a full tree** (the arithmetic behind the game's band):

| Band | Net multiplier, best path, on the tier's measure | Why |
|---|---|---|
| (a) | ×1.3 | one PoE1 damage-only support slot: "30–35%" (GGG's 3.15 manifesto) |
| (b) **the game's band** | ×1.5, floor ×1.15 per branch | about +2 spell gem levels at Act I (×1.48, §3); Blizzard's 50% line between builds |
| (c) | ×2.0 | a Lost Ark-style payoff; leaves no room for supports on top (§5) |

The same ceiling for all three tiers, measured on each tier's own measure (§1). A tree that changes behaviour without
raw damage counts its coverage and availability gains in the same currency (§2). Nerfs go to about 110%, and a viable
Act I build is named first (`Docs/SkillMaths.md` §7).

## 5. The multiplier ledger

- **Rule M1 applies to skills** (`combat-progression/balance-maths.md` §4): every "more" (skill-intrinsic, tree node,
  support, unique) is a ledger row with id, value, condition, level band and bucket; a report computes the largest
  product one build reaches per level band; a new "more" source without a row is a blocking defect in a spec.
- **Why:** Blizzard has said Diablo IV's Vulnerable was "multiplicative stacking on top of the base vulnerable damage
  which is already multiplicative", fixed by moving it to an additive bucket, which dragged crit and overpower with it
  because builds were balanced around it; one skill reached 10^37 damage.
- **Prefer conditional "more" to generic.** Ursine Strength's "30%[x] Damage bonus while Healthy was generically
  powerful", so it moved to a condition and a defensive stat (Blizzard, on Diablo IV). Season 4 states no rule against
  multipliers: its cuts were justified by competition between builds.
- **Cut the stacked top, keep the base:** GGG has said Lightning Conduit's 150 million hits came from stacked exposure,
  conductivity and shock effect; the fix took from the shock scaling and raised the base.
- **The slot count is the multiplier count.** The game adds each working support's modifiers to one sheet
  (`Supports.cs`), so supports' mores compound with each other and the player's. 5 × 30% = ×3.71
  (`combat-progression/balance-maths.md` §4).

**No ceiling.** The game sets no cap on the product of the "more" multipliers on one skill: the ledger is a report of
every "more" and how many stack on a skill, and it blocks nothing by itself (`Docs/SkillMaths.md` §7). Where the
report shows a product that breaks the band, the fix is the stacked multiplier (§4's GGG rule). Supports get their own
budget on top of a full tree (`skills-and-gems/supports.md`), and enter the ledger as rows.

## 6. The power share

- **Items stay at PoE2's values**; the passive tree's share is a measured placeholder outside items until the tree
  exists. It is built as two allowances: the requirement allowance and the damage allowance
  (`Docs/CombatMaths.md` §1, `TreeAllowance`).
- **Measured** in maxroll's PoE2 levelling builds, run in Path of Building, at levels 10–20: the tree costs ×1.85–2.95
  when taken off a geared, gemmed character, and is 26–53% of the damage gain (Shapley); gear 28–60%, gem levels 10–40%
  (the caster's 32–40%). Its nodes are "increased", so a flat increased-damage line replaces it (medians 110 / 138.5 /
  173.5% at 10 / 15 / 20), not a "more". The game's placeholder: +10% increased damage per passive point to 11 points,
  +5% after, to every skill (`Docs/CombatMaths.md` §1, damage allowance).
- **The game's rule:** keep PoE2's gem tables as the base (spells grow in the gem, attacks in the weapon, §3), add the
  tree as a bounded layer (§4), and if the sweep shows tree + gem + items over the time-to-kill bands, lower the bare
  gem rather than shrink the nodes (GGG's Atlas rule). The alternative, cutting the gem tables to make room, departs from
  the baseline.
- Items made the power peaks in Diablo III's recovery: "our items were the right vector to give us those peaks and
  valleys" (Blizzard's talk on Reaper of Souls). Keep gear the magnitude lever (Lost Ark's split, `skills-and-gems/skill-trees.md`).

## 7. Process (how a band is applied)

1. Decide in advance which number triggers a change: "you have to know before you check the numbers … what number is
   going to make you make a decision" (GGG's Jonathan Rogers).
2. Outliers down first, then the middle up; play rate points at the weakest (GGG).
3. Judge trees and supports by pick rate with confidence intervals, not damage alone: a node near 100% is cookie-cutter,
   near 0% has no place (Slay the Spire's metrics-driven balance; applying it to skill trees is an inference).
4. Every change is logged with its reason (`references/tuning-workflow.md`); a miss is reverted, not defended.
