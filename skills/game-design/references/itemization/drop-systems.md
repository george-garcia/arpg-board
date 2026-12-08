# Drop systems: the nine-layer pipeline and the 64-option menu

The drop-table types and options used across ARPGs, laid out as a pipeline of nine layers and a menu of 64 options,
with the rules for offering one and the maths for checking it.

Drop tables are the one part of itemization where the game does not have to copy GGG. **This file is a menu, not a
set of decisions.** The game's baseline (`itemization/rarity-and-loot.md`) is the default at every layer. An option
from the menu is offered as a swap or an add-on, always with its trade cost, as an open design question with a
recommendation; it is never written into a spec as a settled default. The form for a table is
`templates/loot-table.md`.

Each option's full card (what it is, where it shipped, its knobs, pros, cons and fit) is in the studies under
`Docs/Studio/research/game-design/itemization/`: H1 = `H1_blizzard_drop_systems.md` (cards OC1–21), H2 =
`H2_other_arpg_drop_systems.md` (cards OC1–28), H3 = `H3_targeted_and_adjacent_drop_systems.md` (cards O1–23), H4 =
`H4_drop_system_design_toolbox.md` (tools A1–C9). Card numbers are per file. Open the card before offering an option.
The pros, cons and fit on every card are the study's judgement, not evidence.

## 1. The nine layers

The layering is this skill's own synthesis of how ARPG drop pipelines are built.

| Layer | Decides | Baseline |
|---|---|---|
| L1 Source | who or what drops: monster, boss, chest, area or biome, encounter, event | PoE2 monster bonuses by rarity + ≥ 100% rarity per monster modifier |
| L2 Count and scalars | rolls, quantity, rarity, what scales them (party, difficulty) | PoE2 quantity and rarity; one global roll |
| L3 Pool, category and base | what can drop at this item level, weights, roll order | PoE1 item tables; rarity first, one global pool |
| L4 Rarity and rolls | rarity checks and curves, affix bands and tiers, flags | PoE1 affix weights; linear increased rarity |
| L5 Memory and protection | pity, streaks, guarantees, duplicates | memoryless; a rare on unique bosses (PoE2) |
| L6 Player bias and targeting | how the player steers L1–L4 | none |
| L7 Delivery outside the ground drop | shops, choices, gambles, recipes, wagers, upgrades | ground drops; gems drop uncut and are cut by the player, and no vendor sells gems outside the proving ground's test vendor (`GemVendor.cs`) |
| L8 Economy gates | who can trade what, at what cost | open trade (the planned auction house) |
| L9 Presentation and disclosure | what the player sees, filters, is told | nothing published |

Trade risk: **low** (doesn't change what reaches the market) · **supply** (adds tradeable supply; model it) ·
**bind** (safe only if outputs are bound).

## 2. The menu (M1–M64)

Tests: **T-dph** drops per hour of the target item before and after, at population scale · **T-sum**
table probabilities sum to 1 and `DropOdds` matches the sweep · **T-ren** effective rate by the renewal
formula (§4), with P50 / P90 / P99 kills to first success.

| # | Option | Layer | What, and its main knobs | Trade risk | Test | Card |
|---|---|---|---|---|---|---|
| M1 | Nested treasure classes | L1, L3 | recursive weighted tables, Picks × (entry or NoDrop); depth, groups | low | T-sum (DropOdds must recurse) | H1 OC1; H3 O3; H4 A3 |
| M2 | Source-exclusive items, boss pools, Monster Infrequents | L1 | items only or far more often from one source; pool size, first-drop guarantee | supply | T-dph | H1 OC13; H2 OC12; H3 O1 |
| M3 | Summoned boss ladders, keyed dungeons | L1, L6 | keys summon bosses with own pools; key cost, tiers, party +33% a member | supply | T-dph; keys become a commodity | H1 OC14; H2 OC11 |
| M4 | Known-contents encounters | L1 | typed chests, visible contents | low | | H3 O13 |
| M5 | Region and biome tables | L1, L3 | weights per biome | low | | H3 O21 |
| M6 | Nemesis spawns ending in a loot boss | L1 | kill counter unlocks a boss chest | supply | T-dph | H2 OC15 |
| M7 | No drops in waves, checkpoint chests | L1, L7 | a chest every N waves | low (watch supply) | T-dph | H2 OC16 |
| M8 | Rotating empowered zones, timed events | L1, L6 | timer, +2/+4/+5 monster level, exclusives | supply | T-dph; spikes with rotation | H1 OC12; H3 O22 |
| M9 | Picks per kill, ordered guaranteed sequences | L2 | roll count; negative Picks drop listed entries in order | low | T-sum | H1 OC2; H4 A4 |
| M10 | Party size shrinks NoDrop | L2 | more players, fewer empty picks | multibox risk | NoDrop formula vs H1 §2.2 | H1 OC3; H4 A4 |
| M11 | Difficulty tiers or an open-ended scalar | L2, L6 | player-chosen tier scales risk and loot (×1.15 a tier in D3; Corruption) | supply | T-dph at the top tier | H1 OC15; H2 OC6; H3 O6 |
| M12 | Independent extra pools per mechanic | L2, L3 | | supply | | H4 A2 |
| M13 | Budget or value-based allocation | L2 | drop a value, then spend it | values drift with prices | | H4 A7 |
| M14 | Table upgrades by area level | L3 | remap to the highest table at or below the level | low | one level can jump a table | H1 OC4 |
| M15 | Level window with a bell curve | L3 | hard window + soft target level | low | DropOdds needs the same curve | H2 OC17 |
| M16 | Roll order | L3 | rarity, base or category first | low | unique frequency by base under each order | H1 §2.6; H4 A5 |
| M17 | Rarity checks in order, keyed to the item | L4 | unique → set → rare → magic, odds by base tier | low | reproduce 128/939 ≈ 13.6% | H1 OC5 |
| M18 | Diminishing returns on increased rarity, per rarity | L4 | effective MF = MF × F / (MF + F), F 250 / 500 / 600 (D2) | low | limits ×3.5 / ×6 / ×7 | H1 OC7 |
| M19 | Source quality factor after the rarity cap | L4 | bosses push past the cap | low | | H1 OC6 |
| M20 | Affix-level bands (a floor at high item level) | L4 | affixes from a level window | low | tier-frequency sweep | H1 OC9 |
| M21 | Rarity layers and top-tier flags | L4 | a further roll makes a better version (×1.5); drop-only tiers | supply | T-dph per layer | H1 OC18; H2 OC10 |
| M22 | Legendary Potential | L4 | a 0–4 allowance for a later merge craft | low (price ladder per unique) | | H2 OC8 |
| M23 | Weaver's Will | L4 | a 5–28 budget grows affixes while worn | low (needs versioned state) | | H2 OC9 |
| M24 | Fallbacks and once-per-game items | L4, L5 | failed unique → rare (today's rule) | low | | H1 OC8 |
| M25 | Pseudo-random distribution | L5 | chance rises after each failure | low | T-ren | H4 B2 |
| M26 | Shuffle bags | L5 | draw without replacement | counting; global bags race | | H4 B3 |
| M27 | Pity and bad-luck protection | L5 | a counter raises odds or forces a drop | **bind** | T-ren (1% + hard pity 100 → 1.58%) | H1 OC17; H2 OC24; H3 O15; H4 B4 |
| M28 | Guaranteed first kills, capped premium sources | L5 | e.g. D4's first unique from each boss | per-character farming | | H3 O20; H4 B6 |
| M29 | Duplicate protection | L5 | hide or convert duplicates | **bind**; hoarding | | H3 O16; H4 B7 |
| M30 | Streak breakers | L5 | | low | T-ren | H4 B5 |
| M31 | Smart loot | L6 | bias to the class and its stats | shrinks the market | T-dph of off-class items | H1 OC16; H4 C4 |
| M32 | Loot director | L6 | adapts to recent drops | **high if keyed to tradeables** | | H4 A9 |
| M33 | Persistent bias tree (an Atlas) | L6 | | supply | T-dph | H3 O4 |
| M34 | Run-modifying consumables (scarabs, sextants) | L6 | | supply; the bias items trade | T-dph | H3 O5 |
| M35 | Focusing and targeted conversion | L6 | | supply | T-dph | H3 O17 |
| M36 | Purchasable bounties (Prophecies) | L6, L7 | buy "do X, get Z" | supply | T-dph | H2 OC4; H3 O18 |
| M37 | Reward preview on the map | L6, L9 | nodes show reward type | supply | T-dph; preview and roll from one seed | H2 OC5 |
| M38 | Divination cards | L6, L7 | a set of cards trades for an item | supply | T-dph | H3 O2 |
| M39 | Threshold-gated exclusives | L1, L6 | drops only past a level or difficulty | supply | | H2 OC7 |
| M40 | Choose one of N | L7 | N candidates, keep one | **bind**, or price it as quantity | T-dph | H2 OC26; H3 O14 |
| M41 | Reveal-then-choose | L7 | | supply | | H3 O9 |
| M42 | Ritual tribute shop | L7 | | supply | | H3 O7 |
| M43 | Barter, haggle and gamble vendors | L7 | pay for an unidentified item of a chosen type (D2 odds 1/2,000 unique) | sink if priced in gold | gamble value vs farming per hour | H1 OC10; H2 OC18; H3 O8 |
| M44 | Targeted caches | L7 | activity currency buys a typed chest | supply | T-dph | H1 OC19 |
| M45 | Upgrade ladders | L7 | N of a tier + catalyst → the next | sink | ratio arbitrage | H1 OC11 |
| M46 | Blueprints | L7 | account-wide recipe unlocks | low | | H2 OC13 |
| M47 | Reputation vendors with bound purchases | L7, L8 | | bind | | H2 OC14 |
| M48 | Harvest-style deterministic crafting | L7 | | **high**: GGG pulled it back | | H3 O12 |
| M49 | Ultimatum wagers and item stakes | L7 | | supply | | H3 O10, O11 |
| M50 | Set completion drop | L7 | | low (floods set items) | | H2 OC28 |
| M51 | Gold drops by level | L2, L7 | level-linear gold with a spread | faucet | faucet vs sinks | H1 OC21 |
| M52 | Fishing | L1 | a minigame loot source | low | | H2 OC22 |
| M53 | Additive enchant with safe removal | L7 | up to a cap; strip only added enchants | low | | H2 OC23 |
| M54 | Two-faction economy | L8 | trade or self-found with locked drops | by design | simulate both profiles from the same seeds | H2 OC1; H4 §6(c) |
| M55 | Earned trade throttle (Favor) | L8 | non-tradeable play-earned currency pays for trades | by design | | H2 OC2 |
| M56 | Self-found drop-bonus ladder | L2, L8 | ranks bend drop odds | **bind** | | H2 OC3 |
| M57 | Trade currency as a drop; taxed trade house (12.5%) | L8 | | by design | | H2 OC20 |
| M58 | Binding and trade counts | L8 | flags or counters limit trade | by design | | H1 OC20; H2 OC25 |
| M59 | Group loot modes | L8 | personal or shared | depends | | H3 O19; H4 C5 |
| M60 | Built-in loot filter | L9 | show, hide, recolour; display only | none | | H2 OC27; H4 C2 |
| M61 | Pet courier | L9 | carries loot to town | none | | H2 OC21 |
| M62 | Published drop tables | L9 | | none | | H3 O23 |
| M63 | Loot-shaping card deck | L6 | slotted cards modify runs | supply | T-dph | H2 OC19 |
| M64 | Seeded server rolls and item identity (an enabler) | all | | prevents duplication | | H4 B8 |

On five rows (M6, M7, M22, M23, M50) the trade-risk label disagrees with the option's own card: the card's wording is
shown in brackets. H4's A1 (a flat table) and B1 (memoryless rolls) are the baseline itself.

## 3. Standing rules

These are conclusions drawn from the studies of other ARPGs' drop systems. Where GGG said something, the rule says so.

1. **Memoryless rolls on anything tradeable.** Pity, duplicate protection, smart loot, directors and choose-one only
   where outputs are bound. Pity on tradeables raises supply and rewards alt and bot fleets.
2. **Every targeted or boosted source is tested by drops per hour of its target item, at population scale**, before
   and after. The cap itself ("no more than X an hour at Y investment") is an open design question for each source:
   state it as a question with a recommendation, never as a settled default.
3. **GGG's guardrails for targeted farming** (from PoE1's 3.13 and 3.17 patch notes): measure items per hour
   per source and retune outliers; gate the strongest bias deep in progression; never let a deterministic reward replace
   a currency's job; make the bias items tradeable rather than the outputs deterministic. GGG adds a condition: a
   tradability change must not raise use.
4. **The ethics rule:** no paid randomness for power; publish odds for anything random that is sold (Korea's rules, in
   force 22 Mar 2024, as the conservative bar); no odds adapted to spending or engagement. No law
   found requires publishing earned-drop rates. Diablo Immortal: a pity counter on a purchasable roll turns a
   drop table into a pricing instrument.
5. **Never recommend an option without its trade cost.**
6. **Port today's loot to tables first, with identical sweep results, before changing anything.** Today's loot is the
   rules of `Docs/Specs/itemization/SPEC-011-loot-rules.md` (`Docs/ItemMaths.md` §4); read them in the code before
   porting.
7. One data shape for every source: a table that may nest, force base, type or rarity (`LootRequest` already can), or
   roll extra pools; one validator and one `DropOdds`.
8. Server readiness: every offer, preview, meter, flag and counter is rolled from a server seed with stable ids; only a
   loot filter is client-only.
9. Small Core additions open most of the menu: a source tag on drop entries; an item-level ceiling and target-level
   falloff; reserved `Bound`, `TradesLeft`, `FactionLock` fields; a pick-N wrapper around `Generate`; integer weights
   walked in stable-key order.

## 4. The toolbox maths

- **One renewal formula covers PRD, pity and escalators:** effective rate r = 1 / Σ_{n≥1} Π_{i<n} (1 − p_i), where p_i
  is the chance on the i-th try. 1% with hard pity at 100 → **1.577%**; a 3% escalator (Slay the
  Spire) → 5.0%. **The rate on the sheet isn't the real rate once memory is involved**: `DropOdds` must report
  the effective rate and P50 / P90 / P99 kills to first success, not only the mean.
- Tests to add: table probabilities sum to 1; the NoDrop formula matches the worked numbers in
  `H1_blizzard_drop_systems.md` §2.2; the diminishing-returns limits are ×3.5 / ×6 / ×7; the sweep reports kills per
  item by source.

## 5. Starting points

These are the studies' suggested starting points, not rules. The game's choices are in §6.

- H4's guide: **(a) trade economy, like PoE:** a global pool with thin per-source overlays; memoryless rolls on
  tradeables; guarantees tied to character progress; pity only on bound outputs; smart loot off or light; directors only
  for consumables. (b) self-found first. (c) both, like Last Epoch: one table set, two parameter profiles, everything
  self-found bound, both simulated from the same seeds.
- H3's campaign-first order (cheap with today's code): boss drops on nested tables (M2, M1); typed chests and first-kill
  guarantees (M4, M28); quest one-of-three rewards (M40); biome weights (M5). Endgame options wait for endgame content.
- H1 defers or avoids: smart loot, campaign multipliers, pity on tradeable chase items, monetised rolls.

## 6. The game's decisions

The fourteen questions every drop system has to answer, and the game's answer to each. An option from §2 that would
change one of these is a change to the game's rule: put it as a question with a recommendation.

| # | Question | The game's rule |
|---|---|---|
| 1 | One economy or two | one economy (trade); self-found as an opt-in mode later, with no self-found-only rewards |
| 2 | Trade friction | PoE2's model: a gold buyer fee for gear and an exchange for stackables; binding only for deterministic crafts, and the first build has none |
| 3 | Targeted farming (how much, which kinds; source-only uniques?) | campaign boss pools only, each with a drops-per-hour test; no source-only uniques until endgame content exists |
| 4 | Pity | none on tradeables; progress guarantees instead (a unique boss's first-kill rare) |
| 5 | Smart loot | off |
| 6 | Delivery styles | ground drops, guarantees and quest rewards; a gamble vendor priced in gold later, as a sink |
| 7 | Rarity curve | sequential linear checks with no diminishing returns, as PoE2 has none; rarity never raises an affix's tier (`Docs/ItemMaths.md` §4, the Rarity chances row) |
| 8 | Roll order for uniques | unique first, filling every band the content reaches |
| 9 | Level window | PoE2's best-base weighting, no hard window |
| 10 | Party loot | left until networking |
| 11 | Endgame shape and scalar | PoE2's waystones as the baseline; settled with the endgame |
| 12 | Uniques with a second roll | not in the first build |
| 13 | Real money and transparency | nothing random is ever sold for money; publish sources, not rates; announce any change that affects player decisions |
| 14 | Loot volume targets | set from measured PoE2 play (`itemization/rarity-and-loot.md` §5) |
