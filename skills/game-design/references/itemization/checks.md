# Itemization: the domain in one page, checks and never-do list

What the itemization domain covers and rests on, what every item answer contains, the checks before review (on top of `references/specs.md` §6) and what never to do.

## 1. The domain in one page

- **The baseline:** PoE2 0.5's item system from Path of Building v0.23.1 (`poe2-item-baseline.md`). **Monster drop tables are PoE2's; item drop tables are PoE1's**: affix weights from PoE1's files, currency weights from a 2014 PoE1 table mapped by role, unique and base weights from the Prohibited Library's PoE1 sheets.
- **Scope:** five weapon classes (wands, swords, mauls, bows, arm cannons); every armour slot, shields, rings, amulet, belt, quivers, the mechanical arms and legs; flasks as items. No other PoE2 class. The item system is not being redesigned: changes stay inside what its specs set.
- **Server-ready:** stable identity, rolls the server can make and check, rules in pure C# Core (`economy-and-trade.md` §1).
- **Drop systems are a menu** (`drop-systems.md`): the default at every layer is the one that file names; any other option is offered with its trade cost, as an open question, and never adopted silently. Standing rules: memoryless rolls on tradeables; pity, duplicate protection and smart loot only where bound; every targeted source tested by drops per hour at population scale; GGG's guardrails; no paid randomness for power.
- **The record:** `Docs/ItemMaths.md` (every item formula and table, the game's against the baseline, status, content, tests). It must agree with `poe2-item-baseline.md`. Specs are in `Docs/Specs/itemization/`.
- **Templates:** `templates/item-base-line.md`, `affix-family.md`, `unique-spec.md`, `currency-spec.md`, `loot-table.md`.

## 2. Every item answer

- **A trade and economy section, always,** even when trade doesn't exist yet: tradeable or bound (binding is only for deterministic crafts); what it does to the supply of good items or currency, and the price floor it sets; any loop (an item crafted then disenchanted, a source re-run); how its source could be farmed; determinism and order (what happens when two kills or crafts land in one frame); and its count against the currency budget (`Docs/Specs/itemization/SPEC-015-currency-and-crafting.md` §6.3).
- **Numbers players feel are questions, not defaults:** every new range, rate and threshold is written as an open question with a recommendation, never as a settled value in the text.
- **When the work names a report, cite its committed run with its seed** (the loot sweep: `Docs/Balance/SPEC-008_reports.md`, seed 115; `Docs/Balance/Step4_loot_before.md`; later `Docs/Balance/LootReport.md`) and say what it can't see.
- **A unique's budget is checked at its band's entry and its top:** say plainly if the top roll beats the same-base rare P90 at entry (levelling uniques shouldn't be overpowered), and put the range as an open question.

## 3. Checks before review

1. Every item number names where it was read: Path of Building v0.23.1's file, the client's table with its build where Path of Building lacks it, a research CSV row, or an official post with its patch. A PoE1 weight names its row in `Docs/Studio/research/game-design/itemization/G_poe1_affix_weights.csv` or `G_poe1_currency_weights.csv`.
2. Every changed table either matches `Docs/ItemMaths.md`'s baseline or has a recorded reason.
3. The loot sweep reports distributions (tier shares, rares with 2+ top tiers, rarity split per monster rarity) before and after, on the same seeds; `DropOdds` gives per-area expectations; any memory (pity, smart loot) gets effective rates and P50 / P90 / P99.
4. Every currency is simulated before it ships; every targeted source has its drops-per-hour test.
5. Excluded families removed and the pools rebalanced per slot; no excluded implicit ported.
6. Saves still load (former ids, parked bases at drop weight 0); identity and provenance on every new item.
7. Survivability and time to kill with real gear run (information only until real builds exist).

## 4. Never

- Never state a PoE2 or PoE1 item number from memory; never present the 2014 currency table as today's rates.
- Never place an affix family where PoE2 doesn't, or drop one of the game's earlier item rules, without recording it as a deliberate deviation with its reason (for example, flat damage off weapons reverses one).
- Never memory (pity, smart loot, duplicate protection) on a tradeable item; never a craft that is both deterministic and tradeable; never paid randomness for power.
- Never rare affixes on uniques; never a unique without its purpose tag and band.
- Never renumber a `StatId` or reuse an item or affix id; never delete a base (set its drop weight to 0).
- Never balance past item level 20.

## 5. The rules that get forgotten

- Line numbers in older notes come from a later Path of Building commit: use the tag's lines (`poe2-item-baseline.md` §6 maps them).
- PoE2's affix weights are 0/1 flags: the weights are PoE1's, and top tiers at a level-60 cap are ≈ 2.7%, not 0.66%.
- The rare affix count 8:3:1 is a PoE1 community figure recalled from memory: unverified.
- Where no unique can drop (below the catalog's lowest unique `BandMin`, `Docs/Specs/itemization/SPEC-010-uniques.md` §6.1), a unique roll becomes a rare (`LootGenerator.cs`): an early area's rarity shares aren't the act-wide ones, so work them per area.
