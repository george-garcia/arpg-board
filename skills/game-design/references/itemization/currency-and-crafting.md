# Currency and crafting: the baseline table, the starter set, later waves, sinks and sources

What each PoE2 orb does and why, the drop-weight evidence, the game's starter set, the order later currencies come
in, and the rules for adding one. Crafting matters as much as in PoE2 but starts small: a few currencies first, then
more, iterated in play. The form for one currency is `templates/currency-spec.md`. The game has the five orbs and
crafting built; its numbers are in `Docs/ItemMaths.md` §7.

## 1. What each orb does (PoE2 0.5)

Read from poe2db's Stackable_Currency page (0.5.x). The notes name what GGG's developers have said about an orb.

| Orb (stack) | Operation | Notes |
|---|---|---|
| Transmutation (40) | normal → magic, 1 mod | |
| Augmentation (30) | adds a mod to a magic item | |
| Regal (20) | magic → rare, +1 mod | the intended way to a rare (Jonathan Rogers, 0.2) |
| Exalted (20) | adds a mod to a rare | everyday crafting |
| Chaos (20) | removes one mod and adds one | one-out one-in since PoE2 |
| Annulment (20) | removes a random mod | later wave 1 (§5) |
| Alchemy (20) | → rare with exactly 4 mods ("or Magic" unverified) | uncommon by intent |
| Divine (10) | rerolls the numeric values | more common in 0.5, partly to break divines-per-hour benchmarks |
| Vaal (20) | corrupts unpredictably; 0.5 multiplies values from the current one | 0.5 odds unverified |
| Chance (10) | normal → unique, or destroys it | add once each base has ≥ 2 uniques |
| Fracturing (20) | fractures a mod on a rare with ≥ 4 mods | |
| Hinekora's Lock (10) | previews the next currency | 0.3, from Act 4 |
| Mirror (10) | a Mirrored copy | "mirror is still rare yes" (Rogers, 2024) |
| Greater / Perfect | minimum mod level: Transmutation / Augmentation 44 (0.5; 55 in 0.3) / 70; Regal / Exalted / Chaos 35 / 50 | |
| Essences | Lesser (12–25) / normal (40) / Greater (60) add one fixed tier of an ordinary mod; Perfect (72) an essence-only mod; 19 families | Path of Building's `Data/Essence.lua` |

**Not in 0.5:** Scouring, Alteration, Chromatic, Fusing (client name data only, absent at Path of Building's tag).
**Removed in 0.5:** Recombinators. Shards: 10 make an orb; disenchanting rares is the campaign's main Regal source
(GGG, 0.2).

## 2. Why PoE2's orbs are what they are

Everything here is what GGG's developers have said in talks and interviews.

- The old Chaos made "picking up a rare … identical to using a single Chaos Orb on that same base type", so nobody
  picked rares up: Chaos now replaces one mod (ExileCon 2023).
- Alteration went because "spam your alterations … and then regal" would be the best way to make items.
  Scouring went with no stated reason: "alch a white one"; with Scouring and the old Chaos "once you've got a
  white base … that's the only white base you ever need" (Rogers, Feb 2024). No reset to white "unlocks the
  ability to do more".
- Crafting is checked against the ground: "the more the better stuff you can craft the less important the ground stuff
  is"; PoE1 went too far. Determinism at "a two or three" out of 10, on purpose (Chris Wilson, 2021).
  No craft step may guarantee minimum power. Tradable Harvest crafts would have needed to be about 10× rarer,
  and a tradability change must not raise use.
- "don't want to lower the top end … drastically improve the bottom end"; crafting is the currency sink; no spammable
  currency; each crafting system scoped to a few slots at the start (Rogers, Feb 2024).
- Socketables "don't compromise the ground" and "replaced the crafting bench"; whole benches were "80%
  implemented and then discarded". Crafting started small: "it is hard to take the stuff away".
- Every league ships a long-term crafting system; each owns a domain (an item slot or build type).

## 3. The PoE1 currency table (the drop-weight baseline)

For the five starter orbs the game uses PoE2's measured mix (§4), which replaced the by-role mapping below for those
five. The table stays the evidence for the shape of a currency economy and the by-role mapping the starting point for
an orb that has no measurement.

- **Provenance, stated with it every time:** a 2014 table from the Taiwanese PoE wiki, never confirmed by GGG,
  discussed at https://www.pathofexile.com/forum/view-thread/1848036 ("an old table from 2014", no GGG reply).
  Pre-3.0: no Annulment row, still has Eternal. **It is a community table: it gives the shape of PoE1's currency
  economy (common orbs 100–1,000× more common than rare ones), not today's rates.**
- `Docs/Studio/research/game-design/itemization/G_poe1_currency_weights.csv`: 23 rows (currency,
  relative_probability_pct, weight_per_million, use_in_the_game, source). Rows used: Transmutation 20.831% (row 2),
  Augmentation 10.328% (row 5), Alchemy 2.754% (row 11), Chaos 1.652% (row 13), Vaal 0.689% (row 15), Regal 0.207%
  (row 20), Exalted 0.055% (row 21), Divine 0.034% (row 22). Its `use_in_the_game` column is the **by-name** mapping;
  the game's mapping is **by role**.
- **By role:** Transmutation and Augmentation keep their own weights; Regal takes PoE1 Alchemy's; Exalted takes PoE1
  Chaos's; PoE2's Chaos takes PoE1 Vaal's. Per 1,000 starter orbs: **Transmutation 575, Augmentation 285, Regal 76,
  Exalted 46, Chaos 19**; Divine ≈ 1 either way. By name it would be about 6 Regals and 2 Exalts per 1,000. This is
  arithmetic on a community table, provisional until the Prohibited Library's sheets or measured drops replace it.
- The weakest link: the Chaos row assumes PoE2's Chaos is rarer than Exalted. That was written from memory and is not
  verified.
- The table says nothing on how often a drop is currency, or how currency scales with area level.
- **Over-level penalty (PoE1):** currency and divination cards drop 2.5% less per character level above area
  level + 2, character level counted as at most 68. This is a community figure of medium confidence, from poedb's
  Drop_rate page. It is a cheap guard for a trade economy. The game has it as switchable data
  (`Docs/ItemMaths.md` §7, the Over-level penalty row).

## 4. The starter set

**The game's set:** the five orbs only, **no essences** (they come from a monster mechanic the game does not have yet;
a later wave), dropping in **PoE2's measured mix** (27 / 39 / 8.5 / 7 / 1; the measurement is
`Docs/Studio/research/game-design/itemization/F_loot_evidence.md`) at 0.0050 × (1 + PoE2's quantity), fitted to ~14
orbs an Act I. The fit was made on the current pacing walk, which is test content: refit it when the game's real route
exists. Built, the five orbs give Act I about half of one Regal-and-Exalt try at a target
(`Docs/Balance/SPEC-015_crafting_simulation.md`, on the same walk's supply).

**Sockets and runes** are specified (`Docs/Specs/itemization/SPEC-017-sockets-and-runes.md`) and on hold: PoE2's
crafting stays for now and may get a complete overhaul after the skills. The reason for them: "they help with
attributes and resists and early game preparedness". What is settled for their return: two-handed weapons and body
armour 2 sockets; one-handers, shields, helmets, gloves and boots 1; the game's limbs as gloves and boots; gear drops
with sockets and the Artificer's Orb adds one up to the limit; their own drop roll at PoE2's measured 1.0 Artificer's
and 3.0 runes an Act I; every item but gold tradeable. Still open: which runes, and the cannon's rune flats. The
record is the Quality, sockets row of `Docs/ItemMaths.md` §1.

**Selling** is a vendor system of its own, starting with PoE2's disenchant for shards
(`Docs/Specs/itemization/SPEC-037-vendor-disenchant.md`; `Docs/ItemMaths.md` §7).

The reasoning behind the set:

- **Five orbs:** Transmutation, Augmentation, Regal, Exalted, PoE2's Chaos.
- **A sixth was optional:** essences (Lesser and normal tiers, ≈ 6 families: life, the three resistances, flat
  physical, flat elemental), or the Divine as the money anchor. Essences fit GGG's "problem solver" role for items;
  Divine fits trade (a price unit). Neither is in the starter set.
- Gaps on purpose: "rares, once full, are finished except for Chaos" is the hook for the next wave.
- Gold sinks before gold sources.

## 5. Later waves (each tested in play first)

1. Annulment and Divine · 2. essence tiers · 3. Vaal and corruption · 4. Chance, once each base has ≥ 2 uniques ·
5. Greater and Perfect, once mod levels reach ≈ 35–70 · 6. omens · 7. Fracturing and Hinekora's Lock · 8. Mirror (only
with trade). Socket and quality currencies whenever those are adopted. This order is the game's own plan, not a PoE2
reading.

## 6. Growing in layers

The itemization principles behind these are in `references/principles.md`.

- Each new currency fills a gap, doesn't make another pointless, adds at the top, and **is simulated before it ships**
  (the game's crafting simulator, `CraftingSimulation`).
- Every currency has a use, a source and a sink; drop rates are set by how fast crafting burns it.
- Binding goes with determinism: a craft is never both deterministic and tradeable (Diablo IV binds any crafted item;
  PoE1's Harvest is the counter-example). How random a new currency is and whether it binds is an open design
  question for each currency: state it as a question with a recommendation, never as a settled default.
- "Currency modifies random, never replaces it" (Travis Day, GDC 2017).
- GGG has said that Exalt sinks are "an inevitability"; that the Exalt:Divine rate reaching 969 was "bad"; and that
  when a common orb crashes, about 100:1 still "feels like something".

## 6a. PoE2 1.0's crafting rules (ExileCon 2026; evidence)

PoE2 1.0 releases on 11 Dec 2026. These are what GGG's Jonathan Rogers said in an interview at ExileCon 2026, unless a
line names the keynote or the gameplay demo:

- **Don't make players learn mod families:** "avoid too many cases where you need to understand that much about mod
  families and how … some mods cut others out".
- **Simple act, large consequence:** "if you just do what it says on the tin, it's simple … the implications are
  huge"; 1.0's league reforging replaces chosen mods with random fractured ones, "Have an item with a mod you don't
  like? Replace it" (the keynote).
- **Currency with level ranges,** "so that you're not incentivized to keep them around till end game".
- **Craft on the fly from what drops,** unlike PoE1's "one white base".
- **Determinism:** "as developers we want as little determinism as possible and as players we want the most … if it's
  all deterministic, obviously you just get the best item very quickly … it kind of takes the chase out".
  This matches §7's "never a deterministic tradeable craft".
- **Stage it:** simple currencies first, targeted crafting later; GGG worries "we're starting too complicated".
- Seen on screen: Perfect Orbs of Transmutation and Augmentation (minimum modifier level 70), Regal and Exalted (50)
  (the keynote); a Greater Orb of Augmentation at 44 (the gameplay demo).
- For any redesign of the game's crafting: 1.0 shows no overhaul of the base orbs; the level-ranged currency is the
  rule to carry into it.

## 7. Never

- Never ship a currency without its simulation (rate of reaching a target item, currency spent P50 / P90).
- Never a reset-to-white orb in the first build (GGG's reasons above); never a deterministic tradeable craft.
- Never state a drop weight from memory; never present the 2014 table as today's rates.
