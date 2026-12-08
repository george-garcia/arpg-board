# Item budgets: per item level, the power share, two-hander and ranged scaling, how items feed combat

How much power an item may carry at an item level, where a character's power comes from, how two-handers and ranged
weapons scale against one-handers, and how item stats enter the combat maths. Items must feed the combat baseline
(`Docs/CombatMaths.md`; `combat-progression/balance-maths.md`).

## 1. The power share

- **No GGG figure exists** for how much of a character's power comes from items. Developers have made statements
  only:
  - "no one really cares if you've got level 97 or 94": items are the progress (Chris Wilson, GDC 2019).
  - Gear gives the base stats, the tree multiplies (Mark Roberts, 0.2). "how much power do you get for free … all
    white gear"; "the more base stuff … on the tree the more the same characters can be" (GGG, 0.4).
  - Weapons matter more for attacks than for casters, partly "to make attribute requirements actually matter"
    (Jonathan Rogers, 2023); "we just want weapons to matter" (GGG, 0.3). Casters scale through +skill levels, "quite
    hard to think of multiplicative ways to improve spell" (GGG, 0.4).
  - Diablo IV: "2–3 normal affixes ≈ 1 legendary power"; power not mostly from items (David Kim, 2019). Glyphs
    carrying "80%" of power had to be cut.
  - Diablo III gave every class primary stats and weapon damage: items became "a big math game" with no build changers;
    D2's least item-reliant class was the most played (Jay Wilson, 2013).
  - Last Epoch's Stanzwar (2022) contradicts himself on it. Unverified.
- **The one computed number:** a one-hand mace with the best base and only the best flat and % physical prefixes at
  mid-roll goes from 23 DPS at L1 to 332 at L65 (×14.4), while monster life rises ×437 (Path of Building's
  `Data/Misc.lua`, monster life). The remaining ≈ ×30 comes from gems, supports, the tree, attributes and the other
  slots; that split is an inference. **Caveats:** it was computed from a development commit of Path of Building later
  than the tag v0.23.1; it is a one-hand mace with two prefixes only, not a full rare, a maul or a bow. Re-derive it
  for each of the five classes before using it as a budget.
- Defences track monster damage (monster damage ×27 L1–70; base player life ×28; the top +Life tier ×11); offence
  deliberately doesn't track monster life. This is an inference from the data, not something GGG has said.
- **The game has no passive tree yet**, so the share must be stated, or the gap shows as monsters that feel too tough.
  The game's rule: items stay at PoE2's values, and the tree's share is covered by a placeholder allowance until the
  tree exists (`Docs/CombatMaths.md` §1, the Requirement allowance and Damage allowance rows). Check every item
  budget against that.

## 2. Budget per item level

- A rare's budget = base + implicit + its affixes' tiers at that item level; uniques are priced against the rare they
  replace (`itemization/uniques.md` §5); gem-level and flat-damage mods are the strongest (Rogers, as reported by
  press). The budget formula is the skill's own construction.
- PoE2's flat mods grow ≈ ×9 from L1 to L60 (1H flat phys 1.5–4.5 → 20–35; +Life +10–19 → +120–149), rates ≈ ×3 (% phys
  40–49% → 135–154%) (`Data/ModItem.lua`). The game rolls PoE2's own ladders (`AffixPool_Line*.asset`) and PoE2's
  flasks; its older pools never roll.
- **A survivability report with real gear reads PoE2's base lines** (`Docs/Specs/itemization/SPEC-007-bases.csv`),
  never hand-set defences.
- WoW's community budget model (stat weights; slot factors 1.0 / 0.75 / 0.5625; a socket costs its expected gem; set
  bonuses outside the budget; a proc = stat × uptime) is a hypothesis to fit to PoE2's tiers, not a source. It is a
  community model.

## 3. Two-hander and ranged scaling (PoE2 0.5)

| Rule | Value | Read from |
|---|---|---|
| 2H base DPS slope | ≈ 1.5–1.65 × the 1H slope (swords 1.68 / 1.11; maces 1.56 on physical) | `itemization/poe2-item-baseline.md` §1 |
| 2H flat added damage | ≈ 1.4–1.5 × the 1H ladder (top phys 26–39 to 44–66 vs 37–55 to 63–94) | `Data/ModItem.lua` |
| 2H other mods | more % elemental with attacks (120–139% vs 87–100%), +5 vs +4 melee levels; % phys, attack speed, crit equal | `Data/ModItem.lua` |
| Bows | base ≈ 0.94 × a 1H; the **one-hand** flat ladder; ranged local attack speed caps 17–19% (melee 26–28%) | `itemization/poe2-item-baseline.md` §1; `Data/ModItem.lua` |
| Crossbow (arm-cannon analogue) | 1.34 × shown, ≈ 0.6 × sustained (reload); ≈ 0.44 × with 1 bolt | `itemization/poe2-item-baseline.md` §1 |
| Staves | 2 × the wand's caster values | `Data/ModItem.lua`; GGG, 0.4 |
| Quality | PoE2's numbers assume up to +20% quality on weapons and armour | `itemization/poe2-item-baseline.md` §1, the Quality row |

## 4. How items feed combat

- Every item stat lands in an existing combat bucket (`combat-progression/hit-pipeline.md`): local weapon lines into the
  weapon's base hit; increased into the increased sum; a new "more" needs a more-ledger row
  (`combat-progression/balance-maths.md` M1). Excluded systems never appear.
- Resistances: ≈ 30% of the needed elemental resistance comes from quest rewards outside items in PoE2. This is an
  estimate, not a reading. Co-ordinate with `ResistPenaltyByActsCompleted`.
- Power creep: "8% more player power per expansion", tenfold by the 30th release (Chris Wilson, PoE1 3.15; taken from
  the audio and checked by ear). New content creates creep; challenge is added at the top (GGG).
- "it needs to feel like you still broke it … just not actually break it" (Rogers, 2023).

## 5. Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Power share | the par loadout's DPS and EHP split by source at L15, L30, L60 | matches the stated share (§1) within its band; the band is an open design question until it is set | retune the item budget |
| Defences | naked hits to evade or absorb per defence type | no defence type far ahead at the same level | retune the base line |
| Reports | survivability and time to kill (combat reports) with real gear | report only until real builds exist | report |
