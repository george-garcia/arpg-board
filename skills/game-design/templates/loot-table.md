# Loot table: <source> (`loot.<id>`)

The form for one drop source, described layer by layer (`references/itemization/drop-systems.md` §1). The baseline at
every layer is PoE2's monster drop tables with PoE1's item drop tables (`references/itemization/rarity-and-loot.md`).
An option from the menu is an open design question: name it with its trade cost and a recommendation, never as a
settled default.

| Layer | This source | Baseline, or option (its M number in `itemization/drop-systems.md` §2) | Trade cost |
|---|---|---|---|
| L1 Source | monster rarity / boss / chest / area / event | | |
| L2 Count and scalars | drop chance; quantity and rarity (PoE2's by monster rarity, `G_monster_rarity.csv`); +100% rarity at least per monster modifier; boss bonus | | |
| L3 Pool, category and base | the table and its nesting, picks and NoDrop entries (below); roll order | | |
| L4 Rarity and rolls | the rarity curve; affix count; tiers by item level | | |
| L5 Memory and protection | memoryless (default on tradeables); guarantees (e.g. a unique boss's first kill: a rare) | | |
| L6 Player bias | none by default | | |
| L7 Delivery | ground drop | | |
| L8 Economy gates | tradeable / bound | | |
| L9 Presentation | label and filter | | |

**Provisional:** the base drop chance is fitted to measured PoE2 play and stays provisional with those targets
(`itemization/rarity-and-loot.md` §5).

## The table

```
Root  Pick(<n>)                       # rolls; scalars from L2 apply here
  NoDrop        <w>
  Equipment     <w>   -> base pool by item level (PoE1 base weights when the Prohibited Library's sheets are available)
  Currency      <w>   -> currency table by area level (PoE2's measured mix; else PoE1 by role, a 2014 community table)
  Gem           <w>
  Unique        <w>   -> unique pool (purpose and band, itemization/uniques.md)
```

Integer weights, walked in stable-key order, so a roll never depends on float rounding or on catalogue order.

## Expected output (from DropOdds and the pacing route's kills, never by hand)

The pacing route is test content until the game's real route exists; say so beside the numbers.

| Area (level) | Kills | Items | Magic | Rare | Unique | Currency by type | Expected upgrades | Seed and output path |
|---|---|---|---|---|---|---|---|---|

Report means and percentiles (P50, P90, P99 kills to the first of each target), and the effective rate where any memory
is involved (`itemization/drop-systems.md` §4).

## Drops-per-hour test (every targeted or boosted source)

| Target item | Drops per hour before | After | At population scale (N players × hours) | Pass if |
|---|---|---|---|---|

## Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Port first | today's rules re-expressed as this table | identical sweep results to today's generator | fix the table |
| Legality | the loot sweep | every item valid at every item level | fix |
| Distribution | the sweep's tier and rarity shares | within the spec's bands | retune, and record the change |
| Targeted supply | the drops-per-hour table | the rate is within the cap set for the source (`itemization/drop-systems.md` §3 rule 2) | retune or drop the option |
