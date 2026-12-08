# Currency: <name> (`currency.<id>`)

The form for one currency. The rules are in `references/itemization/currency-and-crafting.md`. **No currency ships
before it is simulated**: its effect on the rate of reaching a target item is measured by the crafting simulator, not
argued.

| Field | Value | Source |
|---|---|---|
| What it does | the exact operation (e.g. "magic → rare, adds one modifier") | PoE2 0.5 behaviour, the `itemization/currency-and-crafting.md` §1 row |
| Valid targets | rarity, item classes, conditions (e.g. "a magic item with room for a modifier") | |
| Refusals | what it does on an invalid target (nothing consumed, the reason shown) | |
| Its job | the one role it fills in the starter set (`itemization/currency-and-crafting.md` §2); no other currency does that job | |
| Source | drops by area level; from which sources (layers L1 and L7 in `itemization/drop-systems.md`) | |
| Drop weight | the weight and its basis: PoE2's measured mix where there is one, else the PoE1 table by role (`G_poe1_currency_weights.csv`, a community table from 2014) until the Prohibited Library's sheets or measured drops replace it | `itemization/currency-and-crafting.md` §3, §4 |
| Sink | what it is spent on, and what destroys it | |
| Stack size | | |
| Server path | rolled in Core from the item's seed and a request id; logged in the item's provenance | `itemization/economy-and-trade.md` §1 |
| Excluded systems | none | |

## Simulation (from the crafting simulator, never by hand)

| Target item | Sequence | Applications (N) | Chance of reaching it | Currency spent P50 / P90 | Seed and output path |
|---|---|---|---|---|---|

And: the rate of near-perfect items before and after the currency exists (a currency that makes perfect items common
ends the chase).

## Economy

Expected orbs per hour by area level (from `DropOdds` and the pacing route's kills; the route is test content until
the game's real route exists); its rate against the other currencies (the ratio in the baseline table); whether bots
or a farm can mint it faster than intended.

## Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Operation | unit test of each valid and invalid target | as specified; invalid targets refused with nothing consumed | fix |
| Determinism | same seed, same item, same result | identical | fix |
| Simulation | the table above | the rates meet the target the spec states; the target is an open design question until it is set | retune or drop the currency |
| Drop rate | the sweep's currency per hour | within the band set here | retune the weight, and record the change |
