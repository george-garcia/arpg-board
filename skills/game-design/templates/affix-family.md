# Affix family: <family id> (<what it does>)

The form for one modifier family: the stat, where it may roll, its ladder per slot, its weights and its group. The
rules are in `references/itemization/affixes.md`. PoE2's ladders are in
`Docs/Studio/research/game-design/itemization/B_affix_tiers.csv`, PoE1's weights in `G_poe1_affix_weights.csv`
beside it.

| Field | Value | Source / reason |
|---|---|---|
| Family id and stat id | `affix.<family>`; `StatId.<Name>` (appended, never renumbered: a trade search keys on it) | `itemization/economy-and-trade.md` §1 |
| Prefix or suffix | | PoE2's placement (`itemization/affixes.md` §3) |
| Local or global | local (changes the item's own line: weapon damage, the armour piece's defence) or global (the character) | `itemization/affixes.md` §6 |
| Slots and classes it rolls on | by spawn tag: e.g. `gloves`, `ring`, `quiver` | PoE2's tags (`itemization/affixes.md` §3) |
| Group | the group no other affix on the item may share | |
| Hybrid of | none / the two stats it carries | |
| Excluded? | never for spirit, charms, stun buildup, armour break, electrocute, pin, deflection, charges | `itemization/affixes.md` §7 |

## Ladder per slot

| Slot | Tier (1 = best) | Name | Item level | Value range | PoE2 row (`B_affix_tiers.csv` key) | Weight | Weight source |
|---|---|---|---|---|---|---|---|

- **Values:** PoE2's ladder for that slot, each slot keeping its own top tier.
- **Weights:** PoE1's real weight of the highest PoE1 tier unlocked at the same item level on the same slot;
  flat unless PoE1 decays for this family. Name the PoE1 row (`G_poe1_affix_weights.csv` key) for every weight.

## Expected frequencies (from the tier-frequency sweep, never by hand)

| Item level | Share of each tier | Share of rares with this family at tier 1–2 | Seed and output path |
|---|---|---|---|

## Deviations from PoE2 / PoE1

| Row | Ours | Baseline | Reason | Status: a deliberate deviation (its reason recorded), or an open design question (with a recommendation) |
|---|---|---|---|---|

## Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Ladder | tiers in order | ranges climb, never overlap, unlock by item level | fix the ladder |
| Placement | the slots it rolls on | only those named above | fix the spawn tags |
| Frequency | the sweep at item levels 10, 30, 60 (seeds named) | within the band the spec sets | retune the weights, and record the change |
| Whole numbers | damage rolls | integer ranges | fix the values |
