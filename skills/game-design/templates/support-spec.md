# Support: <name> (`support.<id>`)

The template for one support gem's spec. The game's rule for a support: it is rare, special and big, a special way of
changing a whole, finished skill, and **a real choice, never cookie-cutter**. The rules are
`skills-and-gems/supports.md`. The game's eight existing supports are frozen until the support redesign
(`Docs/SkillMaths.md` §5); this template is for the supports that redesign makes.

| Field | Value |
|---|---|
| What it changes about the whole skill | one sentence: the behaviour, not a number |
| Which skills it fits | the skill's own tags it requires and excludes (fit is judged on the skill's own tags, `Supports.cs`); its family (one per family per skill, `ExclusiveGroup`, `Supports.cs`) |
| Where it comes from | the source (a boss, an encounter, a drop), the level band, how rare; tradeable or bound |
| How many | per skill, per character (PoE2's lineage supports: one of each per character) |
| The price | what it pays in a currency that doesn't dilute: less area, less damage, slower use, a cooldown tied to the skill's own use time (PoE2 0.5's Triskelion: 800% of the empowered cast time), a lost mechanic |
| Cost multiplier | its mana cost multiplier, and that no cost reaches 0 under it (`skills-and-gems/costs-and-cooldowns.md` §5) |
| Excluded systems | none of: spirit, charms, light or heavy stun, the stun meter, armour break, electrocute, pin, deflection, endurance / frenzy / power charges; aggravate not assumed |

## 1. Budget on top of a finished tree (show the working)

| Skill and full tree path | Without it: single / pack DPS | With it | Net × | Ledger entry | Band (`skills-and-gems/power-budget.md` §4) |
|---|---|---|---|---|---|

Measured on the best realistic full tree path for each skill it fits, from the skill sweep (run and seed). Its "more"
goes in the multiplier ledger with its condition, if any; a conditional "more" is preferred to an unconditional one.

## 2. The cookie-cutter test (`skills-and-gems/supports.md` §5)

| Check | Measure | Pass if |
|---|---|---|
| Not on most builds | share of the sweep's best builds per tier that would take it | below the share set for it (an open design question until one is set) |
| Not only a number | what it changes in play | a behaviour change a player can see |
| Has a price | the price row above | at least one non-diluting cost |
| Keeps the role | the skill's role before and after | unchanged (Diablo IV's Scoundrel's Kiss kept Rapid Fire's single-target role) |

## 3. Abuse checklist

The ten classes (`skills-and-gems/abuse-cases.md`) with this support on every skill it fits: repeats and loops,
triggers (triggered skills aren't casts and trigger nothing; an internal cooldown), cost and cooldown under every
reduction, speed, stacking with the tree's nodes and with +levels.

## 4. Readability

What the player sees change; the tooltip says what it does to the whole skill in one line.

## 5. Acceptance tests

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Budget | the table in §1 | inside the band on every fitting skill | retune the price |
| Cookie-cutter | §2 | passes all four | redesign |
| Fit | each skill it should and shouldn't fit | fits exactly those; never fits without doing something | fix the tags |
| Family | linked with another of its family | refused (`SupportFit.Conflict`) | fix |
| Saves | linked, saved, loaded | kept; former ids redirect | fix |

## 6. Open design questions

Its source, its rarity, its price and every number a player will feel, each as a question with a recommendation.
