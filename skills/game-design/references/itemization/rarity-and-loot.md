# Rarity and loot: rarities, affix counts, drop rules, guarantees, the campaign gear curve

How drops are decided: the monster drop tables, PoE2's loot rules, how many affixes a rare has, what the campaign
should hand out, and the checks every loot change runs.

The baseline at every layer: **PoE2's monster drop tables** (quantity and rarity per monster rarity, rarity per
monster modifier, boss bonuses) with **PoE1's item drop tables** (affix weights from PoE1's files; currency weights
from the 2014 PoE1 table, by role, except where measured PoE2 drops replace it, `itemization/currency-and-crafting.md`
§3–§4; unique and base weights from the Prohibited Library's PoE1 sheets when they are available). Options beyond the
baseline: `itemization/drop-systems.md`. The form for a table is `templates/loot-table.md`.

## 1. A drop today

A kill drops q × (1 + PoE2's quantity) items. Each item's rarity is decided by sequential linear checks (unique, then
rare, then magic) with PoE2's monster bonuses and +100% a monster modifier. Item level is the area's plus a bonus by
monster rarity. Rares roll 4 / 5 / 6 affixes at 8 : 3 : 1. The best base weighs ×3 on weapon and flask lines. A unique
boss's first kill adds a rare. The numbers (q, the three base chances, the bonuses) are in `Docs/ItemMaths.md` §4 and
live in `LootRules.cs` and `GameRules.asset`; read the code before describing a drop. Currency drops on its own roll:
`itemization/currency-and-crafting.md` §4.

## 2. PoE2's monster drop tables (the baseline for L1–L2)

The monster rows are from poe2db, which does not state the patch; they are tabulated in
`Docs/Studio/research/game-design/itemization/G_monster_rarity.csv` (rows 2–8). The boss rows are from Path of
Building's `Data/Spectres.lua`.

| Source | Quantity | Rarity |
|---|---|---|
| Magic monster | +400% | +25% |
| Rare monster | +1980% | +167% |
| Unique monster | +2400% | +1500% |
| Per monster modifier | — | **at least +100% each** |
| Unique boss (T2) | 0 | +1600% |
| Map boss | +800% | +800% (T1) / +1600% (T2) |
| PoE1 for contrast (RePoE's PoE1 export, 3.29.3.3) | magic +600/+200, rare +1400/+1000, unique +2850/+1000 | |

- Item level of gear: area level, +0 / +1 / +2 for magic / rare / unique monsters.
- At +100% a modifier, a rare monster's rarity grows with its modifier count (PoE2's campaign rares roll up to 4, a
  community-grade figure: `combat-progression/monster-scaling.md` §4). This is an inference, not verified.
- **Read linearly, a rare monster drops ×20.8 a normal monster's items.** The game's base chance carries PoE2's
  monster bonuses (§1). Whether quantity maps linearly to item count in PoE2 is unverified.

## 3. PoE2's loot rules (since 0.2.0g)

All from GGG's forum post "Item Changes in PoE2" (30 Apr 2025, patch 0.2.0g) unless a line names another source.

- "Item Rarity matters more than Item Quantity": quantity cut, player rarity on gear reduced, "to reduce item spam".
- **The game does not adopt tiered drops.** Every rare from every source rolls the same: an affix's tier odds depend
  only on item level, never on the monster or content it dropped from. PoE2's rule, for reference:
- Tiered drops: tier-2 rares 4× more often, tiers 3–5 +30%; tier-2+ magic ≈ 5×, tier 2 culls 50% of the mod range;
  tier 5 usually rolls only the highest mod for the type. Normal items stop dropping above some rarity (threshold not
  public).
- High-rarity monsters drop less gold, magic and quality currency, flasks and runes, for ≈ 20–30% more rare currency.
- **Guarantees:** a unique boss drops a rare (first kill in the campaign, every kill in maps; a few early Act 1 bosses
  excepted); no normal items from unique bosses; wisp-possessed rares drop a rare; magic chests at least a magic item,
  rare chests and strongboxes a rare.
- Campaign floor by fixed rewards, not drop rates: Artificer's Orbs and attribute runes (0.2), Greater and Perfect orbs
  late in the campaign (0.3), Ritual rewards in every campaign area (0.5.5). GGG has put the number of Artificer's
  Orbs at "12".
- "Campaign Martial Weapons and Flasks are more likely to be the highest base type available at that level" (GGG's
  0.5.0 patch notes; a weighting, not a cutoff).
- "Difficulty equals reward": every monster-mod source writes to shared rarity, XP and life columns (GGG, 0.5); GGG's
  target is rewards in proportion to a monster's life.
- Drop rules don't change by act; loot rises with magic and rare monster counts; **more drops were refused** because
  players would "saturate on rares" and stop changing gear (GGG, 0.2, in an interview with Zizaran, Apr 2025).
- GGG has said player item rarity "is still meant to go"; it has hidden diminishing returns (0.4).
- 0.3 converts low-tier currency drops into fewer higher-tier ones as level rises, keeping enough low tiers for
  waystone crafting (GGG).

## 4. Rare affix count

- PoE2's drop count is **not in Path of Building or poe2db**. 4 / 5 / 6 at 8:3:1 is a PoE1 community figure quoted
  from memory: low confidence, not verified. Alchemy makes exactly 4.
- GGG's target rare is a "near miss": "two to three great mods, maybe one or two really bad mods … one or two chaos orbs
  away" (ExileCon 2023). GGG gave no numbers.
- What the counts do (a Monte Carlo model of PoE2's pool, rare str body at il45, P(top-two life)): 4 affixes 11.5%;
  8:3:1 mix ≈ 13.2%.

## 5. The campaign gear curve and upgrades per area

- **No developer publishes an upgrades-per-area target.** The one published pacing target is Diablo III's: about one
  legendary an hour in Reaper of Souls, then ×2, ×4 and "ten to fifteen times" live, in a game without trade.
- GGG: "Am I strong enough … Not. Am I lucky enough" (0.2.0). The share of equipped items taken from the
  ground unmodified "close to zero … not the right amount" (Chris Wilson, 2021).
- Trade cuts upgrades: "Easy trade reduces the number of times a character improves their items" (GGG's Trade
  Manifesto, 2017); SSF gives "like 10 times as many item upgrades per character slot" (Wilson, 2021).
- GGG has said 0.5's defences fell short because players upgraded less than it expected.
- **Targets (provisional).** They are measured from recorded PoE2 playthroughs
  (`Docs/Studio/research/game-design/itemization/F_loot_evidence.md` §4; NS and KD are two of its runs): Act I drops
  ~250 items (200–300; NS's 251 labels are a lower bound), ~13 rares (10–16; NS 13, KD 13), most of them from bosses,
  1–2 uniques, and gives ~12 upgrades (one every ~8 minutes, ~0.7 an area; NS). Currency in Act I: Transmutation ~5,
  Augmentation ~7, Alchemy ~1, Regal shards ~2, Exalted 0–3, Wisdom ~10. Gold ~1,000–1,400 an hour in Act I. Each
  figure is either read off the footage or inferred from it; the evidence file says which.

## 6. Clutter and pickups

- GGG: quality over quantity; drops "must be worth the click"; new players shouldn't need a filter.
- Two clicks for a pile is enough; merge stackables when generated; a minimum worth per pickup; no vacuum pickup
  (Wilson, 2021).
- GGG made Wisdom scrolls drop "five times less often" in stacks of "five or so".
- Identification: the game drops items identified. Wilson's case for unidentified drops (anticipation, filters can't
  read stats) and his concession ("tedious … a chore") stay on record for a later wave.

## 7. Checks (every loot change)

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Port first | today's rules as a loot table | identical sweep results | fix the table |
| Legality | loot sweep, 10,000 per item level | no invalid item | fix |
| Distribution | tier shares, rares with 2+ top tiers, rarity split per monster rarity | within the spec's band | retune, and record the change |
| Per area | `DropOdds` × the pacing route's kills (the route is test content until the game's real route exists) | expected rares / uniques / currency per area stated | report (the targets of §5 are provisional) |
| Saturation | rarity split at the highest monster bonus | no class reaches 100% non-white unless intended | change the rarity model |
| Effective rates | P50 / P90 / P99 kills to first success where memory is involved | reported, not just the mean | report |
