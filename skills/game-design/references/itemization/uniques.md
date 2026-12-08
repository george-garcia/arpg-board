# Uniques: purpose, bands, the "not just a better rare" rule, levelling uniques, the path upward

What a unique is for in this game, the purpose tag and level band each one carries, how its power is budgeted against
the rare it replaces, and what PoE2 and other games learned about uniques. The form for one unique is
`templates/unique-spec.md`. Where a developer's own words on video and a written summary of them disagree, the
video wins.

## 1. The rule

- **"They must be the best item for somebody, but most uniques should not be the best item for everybody"**
  (Hrishi Sidhartha, GGG, ExileCon 2023).
- GGG: uniques are "meant to enable wacky things … possibly be build defining"; "unique items are meant to have
  downsides" (Chris Wilson, 2021).
- A PoE2 unique seems to need "a skill or something" (Jonathan Rogers, 2026); it "has to come with a skill" (reported
  by press, 8 May 2026).
- **No rare mods on uniques:** "what I wouldn't want to do is just be like oh now a bunch of rare mods can spawn on
  uniques" (Rogers, 0.5; the speaker was identified from a video frame). Socketables are fine.
- GGG: a unique shares its base's shape, or it "ruins the item identity of both".
- "we want rares to still matter … don't want … only full of uniques" (Rogers or Mark Roberts, Mar 2025).
  The game's rule: rares carry builds; uniques change how you play (`references/principles.md`).

## 2. Purpose tags (every unique carries one)

| Tag | What it is | Evidence |
|---|---|---|
| **build-enabler** | changes a rule or grants something no rare can (a skill, a conversion, a condition) | GGG's example at ExileCon 2023: Winter's Bite, "Freezes Enemies that are on Full Life" |
| **levelling** (with a band) | a labelled stat stick for a level band, "powerful for a little while" with an endgame combo hook | GGG, 0.2.0; Goldrim as "remedial … the cheap option" |
| **chase** | rare by design, "should be hard to get" | GGG; the Breach amulet's 30/60/100 versions, rarer at higher (its reservation is Spirit, excluded) |
| **utility** | a narrow answer to one problem | an inference from GGG's "fixes come from items" |

GGG's own three kinds: clearly powerful, the "puzzle piece" ("generally failing when you find them"), and "throw it in".
The puzzle piece failed in PoE2: don't plan a unique that only works with a combination the player can't yet own.

## 3. Level bands and the drop order

- **GGG's PoE2 gap:** most uniques are level 1–30; "any unique drop between level 40 and 60 is just going to be bad",
  because the game first decides a unique drops, then picks which (GGG on Tavern Talk, May 2026). GGG plans to "add a
  ton of midgame uniques" before 1.0; its 0.1 shortfall came from designing down a spreadsheet by base level.
- **So fill every band the content reaches**, or the drop order hands out outgrown uniques (this is an inference from
  GGG's account). The game rolls unique first (Diablo II rolls the base first): `itemization/drop-systems.md` §6,
  question 8.
- GGG's 0.2.0 goal: "every base type have a unique … that you can chance". The game's Orb of Chance is a later
  wave, once each base has ≥ 2 uniques.
- Diablo III's rework: a legendary drops at any level from its base's level, scaled, with a floor so the worst roll
  stays viable ("you shouldn't have to be extra lucky on top of that"). A fixed band against a level-scaled unique is
  an open design question: state it as a question with a recommendation, never as a settled default.

## 4. The path upward

- Intended PoE progression: white → blue → rare → build-enabling uniques → endgame rares "more useful … than those
  uniques" (Wilson, 2021).
- PoE2 0.5 rescues low-level uniques: Unique Runeforging (from Act 3) raises a unique base below 55 (Amor Mandragora
  physical 26–42 → 111–174) and some uniques update with a Divine (GGG). A second roll for uniques (Last Epoch's
  Legendary Potential, Weaver's Will) is not in the first build (`itemization/drop-systems.md` §6, question 12).
- GGG: old chase uniques fade through power creep, not by item changes; a broken unique is made rarer or nerfed,
  case by case.

## 5. The budget

- Diablo IV (David Kim, 2019): "2–3 normal affixes ≈ 1 legendary power"; powers must not "completely dwarf" affixes.
  Use it as the unique's budget against the rare it replaces (this use is the skill's own, not Blizzard's).
- Out-scaling uniques make rares salvage (Diablo III). Levelling uniques may beat the P50 rare in their band and must
  fall behind the P90 rare by the band's top (`templates/unique-spec.md`). This rule is the game's own.
- "an economic factor involved in becoming ridiculous" (GGG): the strongest uniques are scarce, not common.

## 6. The game today

Every unique carries a `UniquePurpose` and a levelling unique a band; the bake refuses one without them
(`UniquePurpose.cs`, `LootValidator.CheckCatalog`). Gorefeast sits on the Rag Blade with 110–130% physical, bleeding,
attack damage against bleeding enemies and Onslaught on kill; its measured place against the rare P50 and P90 is in
`Docs/ItemMaths.md` §6 and `Docs/Specs/itemization/SPEC-010-uniques.md`. The Anvil Heart and Static Communion keep
older numbers and are test content: neither is a precedent, an example or a band for a new unique. Below the
catalog's lowest `BandMin` every unique roll becomes a rare (`LootGenerator`).

## 6a. PoE2 1.0's unique rework (ExileCon 2026; evidence)

PoE2 1.0 releases on 11 Dec 2026. These are what GGG said and showed at ExileCon 2026, before release.

- **Why:** "we didn't think that Uniques that we created back at the start of Early Access were good enough"; "around
  70 existing uniques" reworked and "over 40 totally new", "effectively 110"; "our new philosophy is that uniques need
  to really do something" (the keynote). The first set "were terrible … here's a number multiplying another number"
  (Rogers, in an interview).
- **How:** most reworked uniques **grant a skill** that support gems can scale, so the unique lasts into the endgame:
  Radiant Grief "used to simply ignite enemies around you with a fixed amount of fire damage. Now it has a built-in
  skill … you can also support the Radiant skill with support gems". Others add a mechanic: Keelhaul
  triggers Geyser on flask use; Edyrn's Tusks spawn spirit boars (the keynote's slides).
- **Granted-skill levels** don't follow the item's level simply (a level-16 hood grants a level-19 skill; a level-45
  wand level-12 skills). This was read off the keynote's screen.
- **Against this file:** §1's rule ("the best item for somebody, but not for everybody") and the game's Gorefeast
  (Onslaught, a mechanic) already point the same way. 1.0's main tool, a granted skill, is closed in this game: no item
  grants a skill. Reopening that is an open design question for when uniques are next touched: state it as a question
  with a recommendation, never as a settled default. XC2 (`references/principles.md`): the game accepts the
  principle (a unique does something), not the method (a granted skill).

## 7. Never

- Never a unique without a purpose tag and the line no rare has (or the levelling label and band).
- Never rare affixes on uniques; never sets in the first build (whether the game ever has sets is an open design
  question).
- Never a unique that needs an excluded system (spirit reservation, charges, stun buildup).
- Never unique drop weights from memory: they come from the Prohibited Library's PoE1 sheets when those are
  available.
