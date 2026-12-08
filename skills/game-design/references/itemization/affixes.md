# Affixes: pools, ladders, weights, groups, placements

How to build and check an affix pool. PoE2 0.5's ladders are the values; PoE1's real weights are the weights. Every
PoE2 line is read from Path of Building v0.23.1 (`itemization/poe2-item-baseline.md` §3, §6). The data tables named
here (`B_affix_tiers.csv`, `G_poe1_affix_weights.csv`, `G_poe1_weight_shapes.csv`) are in
`Docs/Studio/research/game-design/itemization/`. The form for one family is `templates/affix-family.md`.

## 1. The game today

The game rolls PoE2's ladders per line with PoE1's weights (`AffixPool_Line*.asset`), groups authored per affix,
accuracy a prefix, local and global scopes per line. Read the rows in `Docs/ItemMaths.md` §3 and the code before
describing the game.

## 2. PoE2's top tier per slot (kept slots; first-match on a representative base, normal spawns)

Each cell: the item level of the top tier, its roll, the number of tiers on that slot, and the `B_affix_tiers.csv`
row (r14 is row 14). All checked against `Data/ModItem.lua` at the tag.

| Slot | Life | Each elemental res | Attribute | Other tops |
|---|---|---|---|---|
| Body (any) | il80 +200–214 (13 tiers, r14) | il82 +41–45 (8, r428) | il74 +31–33 | chaos res il81 +24–27 (6, r562) |
| Helmet | il65 +150–174 (10, r24) | il82 +41–45 | Int il81 +34–36 (9, r1482) | — |
| Gloves | il60 +120–149 (9, r33) | il82 +41–45 | Dex il81 +34–36 (9, r1449) | adds phys to attacks il75 12–19 to 22–32 (9, r810) |
| Boots | il60 +120–149 (9, r42) | il82 +41–45 | by defence type il74 +31–33 | movement il82 35% (6, r1407) |
| Shields | il70 +175–189 (11, r53/r64) | il82 +41–45 | il74 +31–33 | crest all-ele il80 +17–18 (r597); str shield PDR 4→8% suffix (`ModItem.lua`, not in the CSV) |
| Ring | il54 +100–119 (8, r72) | il82 +41–45 (r476) | il74 +31–33 | all-ele il68 +15–16 (r585); all attributes il33 +11–13 (r1519); adds phys to attacks il75 (r801); spell damage **Genesis-only** (r1243–r1250) |
| Amulet | il60 +120–149 (9, r81) | il82 +41–45 (r484) | il74 +31–33 | **% life il75 7–8% (3 tiers, r94), amulets only**; all-ele il80 +17–18; all attributes il82 +23–24; spell damage il75 27–30% |
| Belt | il65 +150–174 (10, r91) | il82 +41–45 (r492) | Str il81 +34–36 (r1416) | — |
| Quiver | — | — (never on quivers) | Dex il74 | adds phys to attacks il75 (r819) |
| Wand | — | — | Int il74 | spell damage il80 105–119% (8, r1230) |
| 1H / 2H sword | — | — | Str or Dex il74 | % phys il82 170–179% (8, r908); adds phys il75 1H 26–39 to 44–66 (r606), 2H 37–55 to 63–94 (r615) |
| Maul | — | — | Str il74 (r1432) | % phys il82 170–179% (r916); adds phys 2H (r624) |
| Bow | — | — | Dex il74 (r1465) | % phys (r924); **adds phys on the 1H ladder** (r633) |
| Crossbow / Trarthan Cannon | — | — | Str, Dex | % phys (r932); adds phys 2H (r642); cannon: grenade suffixes (r1618, r1620), no extra bolts |

## 3. Placement rules (PoE2)

All read from `Data/ModItem.lua` at the tag unless a line names another file.

- Elemental and chaos resistances: every armour slot, rings, amulets, belts; **never weapons or quivers**. All-elemental
  only on rings, amulets and str/int shields.
- Attributes: single on rings, amulets, belts and by defence or weapon class; Dex on every glove, Int on every helmet;
  all attributes on amulets and rings.
- **% maximum life on amulets only** (3 tiers); on body armour only from a Perfect Essence.
- **Physical damage reduction:** only a str-shield suffix 4→8% (5 tiers), plus a body-armour corruption
  (`ModCorrupted.lua`).
- **Flat added damage to attacks:** rings, gloves, quivers (and weapons' local ladders).
- Accuracy is a prefix; local on weapons, global on gloves, helmets, quivers, rings, amulets.
- Item rarity: a suffix 6–18% (3 tiers) on rings, amulets, gloves, boots, helmets, and a prefix 8–19% (3 tiers) on
  rings, amulets, helmets; both families' higher tiers (19–25%) have spawn weight 0. `B_affix_tiers.csv` lists only
  the suffix.
- Movement speed: boots only, prefix.
- Bows take the **one-hand** flat-damage ladder; two-hand swords, mauls, crossbows ≈ 1.4–1.5 × the flat damage; ranged
  local attack speed caps at 17–19% (5 tiers) against melee 26–28%.
- Caster element lock: element wands carry the other four `no_<element>_spell_mods` tags from the start.
- **The game adopts these placements.** Flat added damage is therefore not weapon-only, and no game-only family is
  kept (`Docs/ItemMaths.md` §3, the Placements row).

## 4. Weights (PoE1's real weights)

- PoE2's weights are not public; Path of Building holds 0/1 flags. PoE1's are in its files: RePoE's PoE1 export,
  3.29.3.3.
- `G_poe1_affix_weights.csv`: 3,109 rows over 21 slots (slot, our_class, poe1_base, ladder, mod_group, type, category,
  tier, tiers_in_ladder, mod_id, affix_name, ilvl, stats, weight, weight_vs_lowest_tier). `G_poe1_weight_shapes.csv`:
  523 ladders × slot with their shape.
- **85% of ladders are flat** (445 of 523): every resistance, defence and attribute ladder, 81 of 86 life and mana
  (life 1000 on all 13 body tiers; fire res 1000 on all 8 ring tiers; move speed 1000 on all 6 boots tiers).
  Within item level 60, 92% are flat.
- **Decay only in** weapon % physical, added damage, spell damage, DoT multiplier, local attack speed, leech, +1 arrow,
  +minion gem levels (every other gem-level ladder is flat or a single tier), ring added elemental. Examples: % phys
  local 1000 @1/11/23, then 400 @35, 200 @46, 100 @60, 50 @73, 25 @83 (`G_poe1_affix_weights.csv` rows 446–453);
  wand spell damage 1500 to il46, then 500 @58, 150 @64, 40 @84 (rows 78–85).
- The "other" shape is accuracy only: 600 on the lowest tier, 1000 elsewhere.
- **P(top tier | family rolled):** 2H % phys at a level-60 cap 2.7% (equal weights 16.7%); at 86: 0.66% (12.5%). Wand
  spell damage at 60: 6.3% (16.7%). Body life 7.7% either way. A quoted "0.7%" is the 86-cap figure; at a level-60
  cap it is 2.7%. The game's own figures under its mapping rule are in `Docs/ItemMaths.md` §3, the Tier weights row.
- Class identity lives in weights: local added fire 1400 on bows, 1200 swords, 500 mauls and wands; spell damage 1500 on
  wands, none on martial weapons; a family's share = weight × tiers unlocked.
- **Mapping rule (the game's):** each of the game's tiers takes the weight of PoE1's highest tier unlocked at the same
  item level on the same slot; flat where PoE1 is flat; PoE1's relative family weights per class carried onto PoE2's
  placements. The rule is the game's own construction, not a PoE2 reading. PoE1 has no analogue for arm cannons or
  limbs: their weights are a proposal, flagged as one.
- Under 0/1 flags (no weights), top tiers still get rarer as item level rises, by tier count: body life top-two 2/2 at
  il15, 2/13 at il82 (computed).

## 5. The tier-frequency sweep (how weights are tuned)

- The loot sweep checks legality: 10,000 items per item level from the menu, 1,000 per level in CI, reporting
  rarity, affix counts, tiers, per-base and per-unique counts, invalid items with seeds (`LootSweepReport.cs`,
  `LootValidator.cs`).
- Tuning also needs **distributions**: per item level, the share of each tier; the share of rares with two or more
  top-two tiers; rares and uniques per area. The game's loot report prints them (`Docs/Balance/LootReport.md`,
  specified in `Docs/Specs/itemization/SPEC-016-loot-and-crafting-reports.md`).
- Reference odds to compare against (PoE2 model, Monte Carlo, 20,000 items per cell): rare str body armour at il45,
  P(any life) / P(top-two life): 3 affixes 24.4% / 8.0%; 4 (Alchemy) 34.4% / 11.5%; 6 59.8% / 20.5%. Across item
  levels a 4-affix rare's P(top tier) falls 4–7× from il15 to il82 while P(family) stays flat.

## 6. Groups, hybrids, local and global

- One mod per `group`; hybrids are their own group and stack with the pure mods: % defence + life (to "(39–42)%,
  +(42–49)" il78, r414), % defence + mana, % + flat of one defence, % phys + accuracy (to 75–79% + 175–200, r940), spell
  damage + mana (r1257). The game's affixes name their group (the ported affixes carry PoE2's); `GroupKey` falls back
  to the first line's stat, operation and condition only for content from before groups were required (`Affixes.cs`).
- **Local** (the item's own line): defences on the armour piece; weapon % phys, added damage, attack speed, base crit
  (+4.41–5% top, r1036), crit damage (+23–25%, r1077), accuracy. **Global:** crit on helmets, amulets, quivers; crit
  damage on gloves and amulets; attack speed on gloves and quivers (14–16%, r1026/r1030); armour on belts and amulets;
  evasion on rings; ES on amulets. The game has the flag: each line is Local, Hand or Global, folded as Path of
  Building's `Item.lua` does (`AffixScope.cs`, `LocalFold.cs`).
- GGG has said (Mar 2025) that base mod pools hold "only things that are really fundamental"; build-specific mods go
  in crafting. Mods must be felt: "at least … 5% boost to damage so you can feel the difference" (Chris Wilson, GDC
  2019).

## 7. Excluded families

Never ported: spirit, stun threshold, buildup and duration, deflection, armour break, charm mods and slots,
endurance / frenzy / power charges, Daze. They take pool weight in PoE2: **removing them changes every slot's odds, so
rebalance per slot** and re-run the sweep. Avoid stun has no counterpart (stun threshold is excluded); the game's
PoE1-style chance to stun stays. Rune-influence families, desecrated mods, essence-only mods and corruption
enchantments are not in the first build; they come with the later waves
(`itemization/currency-and-crafting.md` §5).

## 8. Never

- Never weight tiers from memory: name the `G_poe1_affix_weights.csv` row for every weight.
- Never place a family where PoE2 doesn't without recording it as a deliberate deviation with its reason.
- Never renumber a `StatId`; never reuse a family id (trade search keys on them, `itemization/economy-and-trade.md`).
- Never ship a ladder change without the sweep before and after on the same seeds.
