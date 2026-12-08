# The PoE2 item baseline: formulas, ladders, rarity, requirements, loot rules

What Path of Exile 2 does with items, as numbers: bases, requirements, affixes, rarity and loot, and what each currency
does. It is the reading the game's item numbers are compared against.

The baseline is PoE2 **0.5 Return of the Ancients**, read from Path of Building for PoE2 **v0.23.1** (the tag). File
names below are paths inside Path of Building's `src/`. Every base row and ladder row was compared with the tag by
script: of 1,542 base rows 1,541 match (the missing one is Runeforged Warden Bow), and all 1,625 ladder rows match
`Data/ModItem.lua` line for line. The game's own values, each against this baseline, are in `Docs/ItemMaths.md`; its
Baseline column must agree with this file.

Never write a PoE2 number from memory. Take it from this file or from the data tables it names:

- `Docs/Studio/research/game-design/itemization/A_bases_poe2.csv`: every PoE2 base row.
- `Docs/Studio/research/game-design/itemization/B_affix_tiers.csv`: every ladder row (1,625 rows; `pob_line` is the
  line in the tag's `Data/ModItem.lua`).
- `Docs/Studio/research/game-design/itemization/G_monster_rarity.csv`: monster quantity, rarity and item-level
  bonuses, PoE1 beside PoE2.

Where a row is a fit, a community figure, something GGG said, or an unverified reading, the row says so. Everything
else is read from the data.

## 1. Bases

| Rule | PoE2 0.5 | Read from, and notes |
|---|---|---|
| Body armour, armour line | 37.2 + 7.055 × level (Glorious Plate, L65: 496) | `Data/Bases/body.lua`. A fit. It leaves out Fur Plate, the second level-1 base; all 13 bases give 43.0 + 6.927 × L; both agree at L65 |
| Body armour, evasion line | 23.0 + 6.59 × level (Exquisite Vest L65: 451) | `body.lua`. A fit, with the same caveat: Quilted Vest left out; all 13 give 28.2 + 6.475 × L |
| Body armour, ES line | 26.3 + 1.713 × level (Havoc Raiment L65: 138) | `body.lua`. An exact refit |
| Past level 65 | body stays at its L65 value + an implicit, except implicit-less experts (+15% / +15% / +24%) | `body.lua` |
| Slot factors | body 1.00 · helmet 0.655 · boots 0.492 · gloves 0.327 · tower shield 0.409 (26% block) · buckler 0.328 (20%) · focus 0.408 | `helmet.lua`, `boots.lua`, `gloves.lua`, `shield.lua`, `focus.lua`. Verified at L45 and L65 |
| Hybrids | 55% of each pure value; three-way "Grand" ≈ 0.367 each | `body.lua` |
| Weapon DPS lines (campaign) | 1H sword 11.7 + 1.11 L · 2H sword 14.5 + 1.68 L · 2H mace 14.5 + 1.76 L · bow 8.0 + 1.05 L (total damage) · crossbow 13.9 + 1.43 L (shown, before reload) | `mace.lua`, `crossbow.lua`, `sword.lua`, `bow.lua`. Fits, R² 0.96–1.00. On physical only: bow 6.89 + 1.045 L, 1H mace 9.22 + 1.128 L |
| Weapon growth | DPS ×7.2–8.0 from level 1 to 65; expert bases add +17% (maces, crossbows) to +17–35% (bows) | the base files |
| Two-hand and ranged factors | 2H ≈ 1.5–1.65 × the 1H slope (maces 1.56 on physical); bows ≈ 0.94 × a 1H; crossbows 1.34 × shown, ≈ 0.6 × sustained | Maces 1.56 = 1.76 / 1.128, the physical-only 1H fit of the row above (a second fit at the tag gives 9.19 + 1.131 L). Against the total-damage 1H fit 11.9 + 1.07 L, maces are 1.65 |
| Crossbow reload | 0.7–1.1 s; sustained rate = 1 / ((bolts / rate + reload) / bolts); reload scales with attack speed; 1 bolt sustains ≈ 44% of shown | `Modules/CalcOffence.lua`. 2-bolt bases (Dyad) at 2 bolts: 19.6 |
| Trarthan Cannon | L65, 114 Str / 63 Dex, 58–134 phys at 1.4/s, no ammo, `cannon` tag, its own grenade-only suffixes; cannot roll extra bolts | `crossbow.lua`; `ModItem.lua` |
| Wands | no damage stats; each grants one spell (Level 1–20) | `wand.lua` |
| Band spacing | campaign line ≈ one base every 5 levels, 13 bases L1–65; advanced copies at 45–62; expert 65–80 (0.3) | `mace.lua`; `body.lua` |
| Armour implicits | none on 395 non-body bases; body: 2 of 72 campaign, 0 of 35 advanced, 32 of 40 expert | `body.lua` |
| Movement penalty | body 5% (armour), 4% (armour hybrids), 3% (evasion / ES); tower shield 3%; targe and crest 1.5%; buckler 0 | `Classes/Item.lua` |
| Quality | max 20 on weapons and armour, a separate (1 + Q%) on physical damage or on defences; none on jewellery or quivers | `Item.lua` |
| Sockets | 3 on one-handers, helmets, gloves, boots, shields, foci; 4 on two-handers and body armour | `Export/Bases/sword.txt` |
| Transcendent Limbs | 6 arms, 6 legs, one implicit each, no defences or requirements, own slots | `incursionlimb.lua`; `Classes/ItemsTab.lua`. The tag has 12 limbs (an earlier count of 13 is wrong) |
| Flasks | life flask 50 at level 1 → 920 at level 60 | `Data/Bases/flask.lua` |

## 2. Requirements

| Rule | PoE2 0.5 | Read from, and notes |
|---|---|---|
| Level requirement | = drop level when DropLevel > 4, else 1 (flasks and charms: > 2); an implicit raises it to floor(0.8 × the implicit's level) | `Export/Scripts/bases.lua` |
| Explicit affixes | requirement = max(base, highest rune rank, floor(0.8 × highest affix level)); a +200–214 life roll (item level 80) means level 64 | `Item.lua` |
| Attribute lines | weapons 4 + 1.70 L (even split 4 + 0.91 L each); body ≈ 4 + 1.51 L, then 121 flat 65–80; helmet 3 + 1.36 L; boots 3 + 1.275 L; gloves 3 + 1.185 L | Verified: Glorious Plate 121 Str (`body.lua`); Giant Maul 114 (`mace.lua`) |
| Splits | two-way splits ≈ 110% of a single; three-way 102% (Grand Regalia 41/41/41) | the base files |
| Attribute alignment | armour Str, evasion Dex, ES Int; Str weapons hit harder, Dex faster, Int crit | GGG said this at ExileCon 2023 |
| Jewellery, quivers | no attribute requirement; shown level only from the implicit | the base files |

## 3. Affixes

| Rule | PoE2 0.5 | Read from, and notes |
|---|---|---|
| Entry | type, name, stat lines, `level` (minimum item level), `group`, `weightKey` / `weightVal`, `tags` (added to the item), `modTags`, `tradeHashes` | `ModItem.lua`; `Export/Scripts/mods.lua` |
| Spawn weight | first match: the first weightKey tag the item has decides; `default = 0` closes every list; rolled mods' tags count | `Item.lua` |
| Weights | **0 or 1 only** (3,774 zeros, 3,322 ones); PoE2's real weights are not in the client data (poe2db) | `ModItem.lua` |
| Groups | at most one mod per group; a ladder shares one group; hybrids have their own | `ItemsTab.lua` |
| Counts | 2,550 prefix / suffix mods (1,395 P / 1,155 S) in 558 groups; 1,655 can spawn | reproduced at the tag |
| Item levels | 1–82, bar four mods at 83: two weight-0 chaos mods (`ModItem.lua`) and two **spawnable** flask tiers, Saturated and of the Chemist (`ModFlask.lua`); tiers every 5–15 levels, irregular (life 1, 6, 16, 24, 33, 38, 46, 54, 60, 65, 70, 75, 80) | `ModItem.lua`, `ModFlask.lua` |
| Growth bottom → top | amounts 10–30× (body life 19 → 214); rates 2.3–4.5× (resistances 10 → 45, % phys 49 → 179, movement 10 → 35) | `B_affix_tiers.csv` |
| Ladders | per family and per slot: `B_affix_tiers.csv` (1,625 rows; `pob_line` = the tag's line). The top tier per slot: `itemization/affixes.md` §2 | the CSV |
| Magic / rare room | magic 1 prefix + 1 suffix; rare 3 + 3; jewels 2 + 2; "+1 prefix allowed" lines raise it | `Item.lua` |
| Flat spell damage | does not roll on any 0.5 item (`SpellAdded*` weight 0) | `ModItem.lua` |
| Accuracy | a prefix | `ModItem.lua` |

## 4. Rarity and loot

| Rule | PoE2 | Read from, and notes |
|---|---|---|
| Item level | = area level; gear from magic / rare / unique monsters +0 / +1 / +2 above the area (PoE1 +1 / +2 / +2) | `G_monster_rarity.csv` rows 9–11. From poe2db, which does not state the patch |
| Area levels (0.5) | Act 1 1–15, Act 2 16–32, Act 3 33–46, Act 4 46–53, interludes 54–56, maps from 65, pinnacle 80 | `Data/WorldAreas.lua` |
| Monster quantity / rarity | magic +400% / +25% · rare +1980% / +167% · unique +2400% / +1500% | `G_monster_rarity.csv` rows 2–7. From poe2db, which does not state the patch |
| Per monster modifier | "at least 100% increased Rarity of Items Dropped" each | `G_monster_rarity.csv` row 8; the installed client's `keywordpopups.datc64` row `MonsterModifiers` (client 0.5.5.10), the line poe2db quotes. The game keeps it as PoE2's stated floor, with no quantity per modifier |
| Bosses | T2 unique boss rarity +1600%, quantity 0; map boss quantity +800%, rarity +800% (T1) / +1600% (T2), 25% chance of a waystone ≥ its tier | `G_monster_rarity.csv` rows 30–32; `Data/Spectres.lua`. The map-boss blocks also carry `unique_monster_guarantee_one_rare = 1`: one reading at the tag, not verified; check it before relying on it |
| 0.2.0g loot pass | "Item Rarity matters more than Item Quantity"; quantity cut; player rarity on gear reduced; tier-2 rares 4× more often, tiers 3–5 +30%; tier-2+ magic ≈ 5×, "Tier 2 Magic culls 50% of the mod range" | GGG's forum post for patch 0.2.0g (30 Apr 2025) |
| Guarantees (0.2.0g) | unique bosses drop a rare (campaign first kill, maps every kill; a few early Act 1 bosses excepted); no normal items from unique bosses; wisp rares drop a rare; magic / rare chests at least magic / rare | GGG's forum post for patch 0.2.0g |
| Campaign bases (0.5) | "Campaign Martial Weapons and Flasks are more likely to be the highest base type available at that level": a weighting, not a cutoff | GGG's 0.5.0 patch notes |
| Monster Effectiveness (0.5) | its quantity and XP bonus halved | GGG's 0.5.0 patch notes |
| Rare affix count on drops | **not in Path of Building or poe2db.** 4:5:6 = 8:3:1 is a PoE1 community figure quoted from memory | Unverified, low confidence |
| Diminishing returns on rarity | none found in data; GGG has said player rarity has hidden diminishing returns and that it means to remove player rarity (0.4) | GGG, in an interview |
| Drop weights | currency, rarity share, base chance (PoE1 community 16%, unsourced), class weights: **not public in either game** | Nothing to read; community figures only |

## 5. Currency (what each does in 0.5; drop rates are in `itemization/currency-and-crafting.md`)

Transmutation (stack 40) normal → magic with 1 mod · Augmentation (30) adds a mod to a magic item · Regal (20) magic → rare
+1 mod · Exalted (20) adds a mod to a rare · Chaos (20) removes one mod and adds one · Annulment (20) removes one ·
Alchemy (20) → rare with 4 mods · Divine (10) rerolls values · Vaal (20) corrupts unpredictably (0.5: multiplies values)
· Fracturing (20) fractures a mod on a rare with ≥ 4 mods · Mirror (10) a Mirrored copy. Greater / Perfect floors:
Transmutation and Augmentation 44 (0.5; 55 in 0.3) / 70; Regal, Exalted, Chaos 35 / 50. Not in 0.5: Scouring,
Alteration, Chromatic, Fusing. Read from poe2db's Stackable_Currency page (0.5.x) and GGG's 0.5.0 patch notes.

## 6. What the tag holds and what it lacks

Read Path of Building at the tag v0.23.1, not at a later development commit: the two differ.

- `Classes/Item.lua` has 2,283 lines at the tag and holds the requirements, the prefix and suffix room, the spawn
  weight rule, quality and the movement penalty. `Modules/CalcOffence.lua` holds the crossbow reload.
- `Modules/ConfigOptions.lua` gives Crushed as "15% reduced".
- `Data/ModRunes.lua` holds 287 socketables at the tag, not 305; it has extra "Bonded:" lines.
- **Absent at the tag:** `VerisiumCrafts.lua`, `CurrencyNames.lua`, `canSocketInUniqueItems`, and the rune-influence
  plumbing in `Data.lua` (the slot → tag map is in `Classes/TradeQueryGenerator.lua`). A reading of any of these comes
  from a later development commit of Path of Building: say so beside it.
