# Bases: the five weapon classes, armour, jewellery, quivers, limbs, flasks

How to make a base line for this game (the form is `templates/item-base-line.md`) and what each class of base is.
Formulas are PoE2 0.5's (`itemization/poe2-item-baseline.md` §1–§2).

Scope: the game's weapon classes are **wands, swords, mauls (two-handed maces), bows and arm cannons**. It has every
armour slot, shields, rings, an amulet, a belt, quivers, and the mechanical arms and legs. No other PoE2 class is
added. The game is not a complete item redesign; it starts fresh with a few bases. Base density is PoE2's (§1 step 2).

## 1. How to make a base line

1. Pick the class's PoE2 line: defence = type line × slot factor × hybrid factor; weapon DPS = a + b × drop level with
   the class's attack speed and crit (`itemization/poe2-item-baseline.md` §1).
2. Choose drop levels for the line. PoE2: a campaign base every ≈ 5 levels (13 from L1 to L65), advanced copies 45–62,
   expert 65–80. The game takes PoE2's density. Bases past the act being worked on may be created from PoE2's formulas,
   but only the current act's bases are balanced (Act I: levels 1–15). The game's lines:
   `Docs/Specs/itemization/SPEC-007-bases.csv` and `Docs/ItemMaths.md` §1.
3. Compute each base's stats from the formula (whole numbers; damage values are whole numbers in this game), and its
   requirement (level = drop level; attributes by the class's line, `itemization/poe2-item-baseline.md` §2).
4. Give each base at the same band an identity: alternatives within ±15% DPS trade attack speed, crit and implicit
   (Giant Maul 120 avg hit against Dark Blade 54). GGG said in 2023: "Every base type … will have a unique associated
   with it … there's no base type that repeats" its art. Model and icon belong to the base.
5. Implicit and movement penalty: both follow PoE2 (§3).
6. Check the line against the combat baseline: the par characters' survivability and time to kill
   (`combat-progression/balance-reports.md` §3). No par characters are named yet, so these tables are information only until
   real builds exist: report them, do not pass or fail on them.

## 2. Weapons

Every class runs on PoE2's base lines, in `Docs/Specs/itemization/SPEC-007-bases.csv` (692 bases). Read
`Docs/ItemMaths.md` §1 and the base assets before describing a class as it is today. The counts below are the CSV's
bases with drop weight above 0.

| Class | PoE2 line and identity | The game's | Notes |
|---|---|---|---|
| **Wands** | No damage stats; grants one spell, Level (1–20) rolled on the item; Int; element-locked wands roll only their element (`wand.lua`; the level-65 Runic Fork and its Runemastered copies grant none). 0.3: granted skills rebalanced as if 3 levels higher, rolling 18–20 even on uniques | 11 wands, drop levels 1–65 (`Item_SparkWand` … `Item_CrownglassWand`, `Item_Wand_16` … `_65`), each with Chaos Bolt, with no attack rate, crit or implicit | The game uses PoE2's model for the base: no damage stats. What Chaos Bolt is on a wand (a granted skill or the wand's basic attack) is the skills-and-gems domain's rule: `skills-and-gems/weapons-and-skills.md` |
| **Swords** | 1H 11.7 + 1.11 L; 2H 14.5 + 1.68 L; 5% crit; 1.5–1.65/s (2H 1.25–1.35); even Str/Dex; no implicits; no advanced or expert bands | 13 one-handed and 14 two-handed, drop levels 1–65 | The game has one- and two-handed swords. PoE2 0.5 has swords only in data (they arrive with 1.0, 11 Dec 2026): a reasonable baseline that may change. No advanced or expert sword bands until Path of Building's PoE2 1.0 export; campaign bands only |
| **Mauls** | 2H mace 14.5 + 1.76 L; 1.0–1.2/s; 5–8% crit; implicits: stun buildup (excluded), Crush (−15 on PDR, summed with armour's reduction: `CalcSetup.lua`, `CalcOffence.lua`; the tooltip's "15% reduced", `ConfigOptions.lua`, isn't what the code does), splash, explode on crit kill, warcry empower | 27 two-handed maces, drop levels 1–79 | The game keeps the archetypes. Stun buildup becomes the game's chance to stun where it fits (Oak Greathammer), else another archetype; warcry empower is parked until warcries exist |
| **Bows** | 8.0 + 1.05 L (total damage); implicits chain, extra arrow chance, reduced range, added chaos; local attack speed caps at 17–19%; flat damage on the one-hand ladder | 26, drop levels 1–79 | Needs a quiver (the off hand under a two-hander: `EquipSlot.cs`). That a bow can wear a quiver has not been checked |
| **Arm cannons** | No PoE2 equivalent. Nearest: crossbow 13.9 + 1.43 L shown, reload 0.7–1.1 s, ≈ 0.44 × sustained with 1 bolt; 2-bolt bases reload 1.1 s; reload scales with attack speed. Trarthan Cannon: no ammo, cannon-only grenade suffixes (`CalcOffence.lua`; `ModItem.lua`) | 26, drop levels 1–79 | See below |

**The arm cannon.** It requires the mechanical arms. It is drawn in one hand and is **two-handed in the rules** (no off
hand for now). It is the two-handed maul of ranged weapons: it hits hard and attacks slowly, with "higher ceilings and
lower floors" than bows, and attack speed is its main investment. Its identity is large blast explosions, lasers and
reloading ammunition. Its sustained DPS sits on the crossbow's shown line, 13.9 + 1.43 L (≈ 1.4× a bow standing still,
below a maul), a number to iterate on.

- **Today:** 1.4 shots a second; Cannon Shot spends no rounds and has no reload; sustained DPS is held on the line
  above. Rounds and reload wait for the ammunition skills.
- **The rounds-and-reload design that waits:** "closer to a revolver", not a 1:1 crossbow. The twist loads each shot
  (slow attack speed), and a full cartridge reload follows after **6 shots** (a working number). A 2.0 s per-shot
  cycle to start (test 1.6–2.2 s); a 3.0 s reload at the reference base (3.75 × the crossbow's); attack speed shortens
  both the twist and the reload; the maul's attack-speed ladder at flat weights; flat ladders × 2.75; +2 rounds.
- The current rule and its numbers are the Arm cannons row of `Docs/ItemMaths.md` §1; read it before changing
  anything.

**Parked:** axes, staffs, claws and daggers (18 bases) sit at drop weight 0, which keeps old saves loading
(`ItemData`: `DropWeight` 0 never drops); the enum values stay.

**The arm cannon's slot.** It is a main-hand type with `RequiresMechanicalArms` (`ItemData`), two-handed in the
rules. The alternative, making it part of the mechanical-arm item, conflicts with `IsWeapon`, local flat damage
(`ItemMath.cs`) and the Gloves slot.

## 3. Armour

- Defence type by attribute: armour Str, evasion Dex, ES Int; hybrids in every slot at 55% of each.
- Implicits: PoE2 has none on campaign armour; expert body armour only. The game follows PoE2: none on campaign
  armour.
- Movement penalty on heavy body armour and shields (`itemization/poe2-item-baseline.md` §1). The game adopts it
  (the CSV's `move_penalty` column).
- Shields: PoE2 base block 20 (buckler) / 25 (targe) / 26 (tower) plus a local 15–30% increased block; shields grant
  Raise Shield or Parry.
- **0.5's defences came in under GGG's target** because "people aren't upgrading gear as much as we wanted": GGG has
  said it buffed armour and evasion on all bases (the 0.5 Return of the Ancients Q&A). Path of Building v0.23.1
  (28 Jul 2026) holds the buffed values: against v0.16.0 (0.4 data), campaign armour and evasion rose +20% (L11) to
  +34% (L62), ES +2–8%. PoE2 0.5.5 (Sep 2026) is after the tag and has not been checked.

## 4. Jewellery, quivers, belts

- PoE2: one implicit each that doesn't scale with level; higher bases unlock rarer kinds; no attribute requirement.
  Ring implicits +20–30% resistances (`ring.lua`).
- The game: its lines for rings, amulets and quivers are in `Docs/Specs/itemization/SPEC-007-bases.csv`, its belts in
  `Docs/Specs/itemization/SPEC-009-flasks-belts.md` (`Docs/ItemMaths.md` §1, §5).
- Belts carry flask implicits in PoE2 ("13% reduced Flask Charges used", "24% increased Life Recovery", seen in the
  2023 build) and roll flask mods (recovery 5–40%, reduced charges used 8–25%; `ModItem.lua`). Charm slots on belts
  are excluded.

## 5. Mechanical arms and legs (kept)

- The game: `ItemType` MechanicalArms / MechanicalLegs in the Gloves and Boots slots; the choice is permanent
  (`GameRules.asset`, `MechanicalChoiceIsPermanent: 1`).
- **A limb is a typed base:** mechanical or grafted, arms or legs, it has the defence of its type and rolls that
  gloves or boots line, so an armour base rolls armour and an evasion base evasion.
- PoE2's analogue: Transcendent Limbs, 6 arms and 6 legs in their own slots, implicit only, no defences or
  requirements, can't be corrupted (`incursionlimb.lua`; `ItemsTab.lua`).
- PoE2 0.5 calls socketables "Augments" ("Augment Socket"; 0.2 said "Rune Socket"). The game's limbs are named
  `Limbs` (`ItemCategory.Limb`), so "Augment" stays free for socketables when sockets come.
- A fixed "module" layer for limbs and quivers is an option. It is an open design question, for later: state it as a
  question with a recommendation, never as a settled default.

## 6. Flasks

- The game: flasks are items on PoE2's bases (`Docs/ItemMaths.md` §5).
- PoE2: 9 life flasks from 50 (L1) to 920 (L60), 9 mana flasks 50 → 310, flask affixes, belt flask mods
  (`flask.lua`). "Campaign … Flasks are more likely to be the highest base type available" (GGG's 0.5.0 patch notes).
- Flask charges stay; charms are excluded.

## 6a. PoE2 1.0's bases and crit (ExileCon 2026; evidence)

PoE2 1.0 releases on 11 Dec 2026. These are what GGG showed and said at ExileCon 2026, before release. None of it is
in Path of Building v0.23.1: re-read each line when Path of Building's 1.0 export is out.

- **"over 200 new base types"** with implicits that do something: "Buried Blades are Ancestrally Boosted" on a Karui
  sword, "Bejewelled" (jewel sockets) on a Twilight longsword, "Immune to Curses", "Generate 1 Glory when Hit".
- **Crit chance comes from gear:** crit chance is off the passive tree in 1.0, "the gear gives you the chance and the
  tree amplifies the damage"; daggers "25 base crit chance", crit mods on gear "more significant"; about 60% reachable,
  never 100% all the time. GGG's reason: "the daggers and traps are the most crit weapons in the game. We want that to
  matter". For the five classes: base crit becomes a weapon class's identity once the tree exists; numbers wait for
  the export.
- **A 1.0 life flask** (game text shown on screen): 840 life over 4 s; 10 of 75 charges a use; 0.25 charges a second;
  75% more recovery on low life; "Can only hold charges while in belt. Refill at Wells or by killing monsters". Compare
  with §6 at the export.

## 7. Never

- Never add a PoE2 class outside the five; never port an excluded implicit (stun buildup, Daze, spirit, charm slots).
- Never remove a base by deleting it: drop weight 0, keep its id and former ids (`ItemData.Key`, `FormerKeys`).
- Never set a base's stats by hand when the formula covers it: compute, and show one row's working.
