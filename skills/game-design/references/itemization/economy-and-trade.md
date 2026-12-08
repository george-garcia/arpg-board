# Economy and trade: what trade requires of item data, drop rates for a trading player, gold, risks

What an item must carry so that the game can later trade and run on a server, how trade changes drop rates, how gold
and trade friction work in PoE2 and PoE1, and the integrity risks to design against from the start.

The game has trade and an economy, like PoE2, and will run client and server, with formulas on the server and an
auction house. Fun comes first: there is no networking now, but items are built server-ready: stable identity, rolls
the server can make and check, and rules in pure C# Core.

## 1. Requirements on item data (build now, while it's cheap)

| Requirement | Why | Evidence | Today |
|---|---|---|---|
| **Instance id** on every item | detect duplicates; rollback; trade history | D2 1.10 (28 Oct 2003) added unique item IDs plus Uber Diablo against duped Stones of Jordan; GGG would "rather drop a thousand players on the ground than have economic abuse" | built: 32 hexadecimal digits given when the item is made, never reused or changed (`ItemData.cs`, `ItemInstance.Id`) |
| **Provenance**: seed, source, time, and a log of every craft | audit, rollback, server checks | `itemization/drop-systems.md` §3 rule 8 | built: origin, source, area and its level, seed, rules version, time (`ItemProvenance.cs`); one `History` line per currency used (`ItemData.cs`); `LootGenerator.Regenerate` and `Crafting.Replay` remake the item |
| **Stable stat ids** usable for trade search | search keys on them; never renumbered | every PoE2 mod carries `tradeHashes` (e.g. Path of Building's `Data/ModRunes.lua`) | `StatId` saved by name; every affix has a stable id (`Affixes.cs`, `AffixData.Id`); no trade hash yet |
| **Stored rarity**; item states (corrupted, fractured, mirrored…) as fields | currency needs it; trade filters | the item states in Path of Building's `Item.lua` | rarity stored (`ItemData.cs`; save version 15); no item states yet (no corrupted, fractured or mirrored field in `Core/Items/`) |
| **Origin / tradeable flag, trade count** (reserved fields) | origin-based tradeability (Last Epoch), binding for deterministic crafts | Last Epoch; `itemization/drop-systems.md` §3 rule 9 | origin built (`ItemOrigin.cs`); `Bound` and `TradeCount` reserved, nothing sets them (`ItemData.cs`) |
| **Deterministic rolls independent of catalogue order**, integer weights walked in stable-key order | the server re-rolls and verifies | `itemization/drop-systems.md` §3 rule 9 | built: each item rolls from its own 64-bit seed, walking bases, uniques and affixes in stable-key order with integer weights (`LootGenerator.cs`); loot on its own stream; PCG32, chances against a 53-bit double (`Docs/ItemMaths.md` §4, the Determinism row, and its revision log) |
| **Hidden information rolled at reveal** (or re-scrambled on restore) | a rollback leaks pre-decided hidden results | Chris Wilson, Jan 2026, his own view after leaving GGG | items drop identified, so nothing hidden yet |
| Rules in pure C# Core | a server hosts them | the item rules are pure C# in `Assets/Game/Core/Items/` | met: no file there uses `UnityEngine` |

## 2. Drop rates are tuned for the trading player

Everything quoted here is what the developers named have said.

- "Easy trade reduces the number of times a character improves their items"; with easy trade the game "receives
  reduced drop rates" (GGG's Trade Manifesto, 2017).
- Trade is "both critically important … and harmful"; SSF gives "like 10 times as many item upgrades per character
  slot" (Wilson, 2021). GGG balances "around standard trade".
- Last Epoch tunes drops for self-found players instead (EHG's FAQ, 2021): the par player is a design fork. The game
  assumes the trading player: one economy (`itemization/drop-systems.md` §6, question 1).
- "we try and keep almost everything tradable" (GGG, 0.5); "if it's an item it's tradeable" (Wilson, 2020).
  Untradeable exceptions exist where trade would ruin intent (Sanctum relics "personal progression"; beasts, to
  avoid a chore).
- Tradability must not raise use: tradable Harvest crafts would have needed to be ≈ 10× rarer.
- "I can't test that internally because there is no economy" (GGG, 0.5): the economy is measured live, so every
  targeted source gets a drops-per-hour test at population scale (`itemization/drop-systems.md`).

## 3. Gold and trade friction (PoE2 0.3 and PoE1 3.25)

Everything here is what GGG's developers have said, unless a line names someone else.

- **PoE2 0.3 asynchronous trade:** the buyer teleports to the seller's hideout merchant; 24 visitor slots; buying is "a
  race"; the merchant tab sells only what isn't on the Currency Exchange; old methods kept; trade unlocks in Act 4 for
  everyone; not in SSF.
- **The gold fee does three jobs:** offsets the bigger supply; floors campaign prices (no full set of gear in Act 3);
  gold comes only from play, which curbs bots and flipping and prevents "catastrophic hyperinflation". It
  was pitched high at launch; "buying a rare should cost you about one map worth of gold", lower early; the fee is "a
  multiplier per level of what the shop prices are". Buy-then-vendor nets no gold. 0.5 raised
  weapon gold prices ≈ +50%.
- **PoE1 3.25:** gold untradeable, "a measure of how much actual play", "a perfect currency to … gate the player to
  player trade"; **"items do not sell for gold so it's not like you can trade items to bypass that"**; the exchange fee
  is "balanced around mid-game campaign … end-game … nominal". That "items don't sell
  for gold" is PoE1's rule: PoE2's 2023 build sold items to vendors for gold.
- The exchange takes only stackables "with no other … variable"; GGG "shouldn't be conflating equipment trades
  with commodity [trades]" (2021).
- Friction across the roundtable (each for his own studio): David Brevik, "the easier it is to trade the item, the
  more you need something that restricts trading"; no one argued for an auction house (ExileCon 2023).
- Diablo III's auction house: Blizzard expected small use, "about 50%" used it regularly; the gold AH did more harm
  than the real-money one; closed 18 Mar 2014. The claim "drops were tuned around the auction house" is not supported
  by what its developers said.
- The game's sinks and sources: read `Docs/ItemMaths.md` §7 (gold per kill is open there: PoE2's formula has not been
  found). Sinks before sources.

## 4. Duplication, bots and integrity (design risks from day one)

- D2 had duping at launch; gold dupes were fixed in about a day. GGG has said it finds dupes "once a year" and
  cleans them "completely … ideally silently"; it's against NFTs because a ledger can't be rolled back (May 2022).
- Chris Wilson (Jan 2026, his personal view after leaving GGG, not GGG policy): rollbacks game-wide, never partial;
  always remove cheated gains; "no character or item restorations under any circumstances"; support is "effectively
  an admin interface to the economy"; trades between economies count as RMT; ban bots and every linked account.
- GGG: free accounts can't list for trade, so bots must pay; trade bots are disallowed.
- Real money: cosmetic only, "a fair playing field" (GGG); **no paid randomness for power** (the ethics rule,
  `itemization/drop-systems.md` §3).

## 5. Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Identity | every created item | has an instance id and provenance | block the change |
| Duplicates | save round trip, crafting loops | no two items share an id | fix |
| Determinism | same seed, reordered catalogue | identical item | fix the roll order |
| Stat ids | old saves after a content change | every stat id resolves | add a redirect |
| Supply | drops per hour of a targeted item at population scale | the rate is within the cap set for that source (`itemization/drop-systems.md` §3 rule 2) | retune |
| Gold balance | sources and sinks per hour by act | sinks exist before a source is raised | add the sink first |
