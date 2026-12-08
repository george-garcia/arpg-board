# Density and pacing: spawn budget by route length, pack spacing, safe bubbles, escalation

Pack sizes and magic and rare chances are game data: each area's `Assets/Game/Content/Areas/Area_<Zone>.asset` and
its pack list (`Docs/CombatMaths.md` §4, rows "Pack size" and "Pack rarity's monster";
`Docs/Specs/encounters/SPEC-052-monster-packs.md`). This file says where packs go in the layout, and how many a metre
of route carries. Thresholds in the checks are our own working numbers unless the evidence gives the number.

## PoE2's density (the number D1 sets a zone to)

PoE2 gives every area one density value, the unnamed column 44 of its `WorldAreas` table. It is 0 for every town and
hideout, so it is read as the area's monster density. That reading is a deduction, and the column's unit is not known
(it is not in the client or the community's schema), so the value is used only as a relative scale.

Recorded zone clears turn it into monsters per metre of main route: **0.006–0.012 monsters a metre for each 1,000 of
the value** (Riverbank 0.012, Farmlands 0.0073, Village 0.0059). Per metre of main route, PoE2's Act 1 then runs:

| PoE2 area (value) | Monsters a route metre | One pack every (PoE2's mean size) | Our zones that take it |
|---|---|---|---|
| The Riverbank (6,000), tutorial band | 0.04–0.13 (measured, mid 0.07) | 20–60 m (2.5) | a quiet first zone |
| The crypts: Mausoleum (17,000), Tomb (12,500) | **0.07–0.20** (mid 0.12) | 19–56 m (3.9–4.2) | **halls and dungeons** (the Waterlogged Culverts) |
| Ogham Village (24,250), hut lanes | 0.10–0.22 (measured, mid 0.14) | 16–35 m (3.6) | towns and lanes |
| The Grelwood (25,000), Hunting Grounds (28,000), open forest | 0.15–0.34 | 12–29 m (4.0–4.3) | open woods |
| Ogham Farmlands (33,500), walled fields | 0.20–0.31 (measured, mid 0.25) | 20–30 m (6.1) | fields and yards |

A zone takes the band of the PoE2 area nearest its kind (halls, lanes, open ground), not of its level: PoE2's density
follows the area, not the level (Act 1 runs 6,000 at level 1, 25,000 at 4, 14,000 at 6, 12,500–17,000 at 8).

## Rules

**D1. Spread the spawn budget by metres of route, not by room, and have fights happen in rooms.** Divide the area's
monster budget along the main route (and branches), so no stretch is empty and no room is overpacked.
- GGG admitted inconsistent spawn density room to room. In maps it aims "to spawn a fixed number of monsters per area
  ... and then ... control the geometric area to be within ... plus or minus 10% or 20%". Its designers averaged
  monster and chest counts over thousands of layouts.
- **The target is PoE2's** (the table above). The population (zone-generation design §6.2; `PopulationRules`) aims at
  the middle of the zone's band, placing random packs along the walked route to the main exit until the band is met.
- `PopulationRules`' defaults are the crypts' band (0.07 to 0.20). A zone's own band has no home in its files yet.
- The earlier generator placed a pack every so many metres and moved each into a big route room within 12 m when
  there was one, so fights happened in rooms (C1). Whether today's population does the same is not confirmed; check
  it on the greybox.

Check: the sweep's `monsters_per_m` (monsters over the walked main route) inside the zone's band on every seed. The
sweep can fail a seed on it only once the zone's band is among its targets; until then read the column against the
table. The sweep's `monsters` column stays within ±20% of its mean on 90% of seeds (its p10–p90).

**D2. More, smaller packs.** Prefer packs of the area's own pack size spaced along the route, over a few large blobs.
PoE2's 0.3.1 patch restructured natural spawns into "more packs with fewer monsters each", keeping about the same
total; players want packs far enough apart that you don't pull the neighbours.
Check: the population's packs take their sizes from the area's pack list, never from the layout.

**D3. Two packs that share a room or a stretch of route stand at least 21 m apart** (twice PoE2's 10.5 m notice range:
closer, the hero between them is noticed by both), closer only where one fight is meant to chain into the next (an
ambush, a horde set piece). The 21 m is our own deduction from the notice range. Packs the route reaches only round a
wall (a doubled-back leg, the next field) are fights of their own, as in PoE2's Farmlands, one pack to a walled field
15–25 m apart. Along the route, PoE2's packs come every 16–35 m in the Village and the Farmlands, 20–60 m in the
Riverbank: the zone's spacing comes from its density (D1), not from this rule.
Check: the population's `PackApartMetres` 21 (a random pack's station is drawn again until it holds); the sweep's
`closest_packs_m` (the nearest two generated packs in one room, or within 21 m of each other along the route) ≥ 21 on
every seed. Authored packs and ambush markers are the exception.

**D4. Maximum walk between encounters: 60 m on the main route** (about 15 s at the hero's 3.9 m/s). Blizzard raised
density where players had downtime between groups; Diablo II's Act IV layouts were scrapped as too empty; GGG, at
third hand, says maps are too sparse more than too large. The 60 m itself is our own number.
Check: metric `max_walk_between_packs_m` ≤ 60 on every seed.

**D5. A safe bubble of 15 m at the entrance and around every checkpoint.** A pack that would fall inside a bubble is
moved to the bubble's edge. It is never just dropped, which would double the gap and break D4. PoE2 allows no spawns
near map entrances; Diablo III keeps a monster-free area near each entrance; Torchlight II has a no-spawn region. Ogham
Village's first pack is about 25 m in.
Check: no pack marker within 15 m of the entrance or a checkpoint (the sweep's `packs_in_safe_bubble`).

**D6. Narrow halls carry fewer monsters a metre than open ground; very open fields carry fewer for their area.**
- Per metre of route, PoE2's halls and dungeons run about half its open ground: the crypts 0.07–0.20 against the
  Farmlands' 0.20–0.31.
- A corridor holds a pack only where it can't see the next (D3), so in narrow sections the 21 m apart, not the
  density, sets how close packs come.
- Per square metre, the most open layouts run lower. GGG: "maps with very open layouts have slightly lowered pack
  density compared to the more closed indoor maps ... to prevent you getting swarmed too much". 50 of PoE2's 157
  endgame maps carry a round value cut by exactly 1.15, which fits that remark; whether those 50 are the open ones
  has not been checked.
- GGG de-swarmed the Dreadnaught.

Check: the zone's band is its kind's from the table above (halls the crypts', open ground the Grelwood's or the
Farmlands'). A corridor's pack point draws from the area's whole list like any other (C5 is retired), so how many
ranged monsters a hall zone meets is set by its pack list.

**D7. Escalate through the zone.** Quiet entrance → small fights → larger fight areas and the zone's rare or magic
packs in the second half → a rest beat → boss or exit. Don't run at maximum intensity for long.
- The Level Design Book: start slow, alternate highs and lows, rest after peaks, no maximum-intensity finale.
- Hades' chambers grow through a biome. Diablo III's developers say dense summoner zones work for about five minutes,
  not a whole zone.
- An act paces the same way: GGG calls PoE2's Act 5 "exploratory" and its finale "single-minded", and its last zone's
  set piece is "a full actual monster v monster battle … the most difficult area to make hands down".

Check: `fight_growth` ≥ 1.0; at least one 30 m+ stretch with no pack between the last big fight and the boss arena's
checkpoint (the rest beat).

**D8. Roster and mix per encounter: two monster types for a regular fight, three for a set piece, a brute for an
escalated beat.** The area's types come from its monster pool (the area asset). The Level Design Book: 1 type for a
tutorial or rest beat, 2 for a regular encounter, 3 is "complex", 5+ is chaos. Diablo III designed each zone's roster
so monsters combine well, and randomised within those combinations. "Three for a set piece" and "a brute for an
escalated beat" are our own additions.
Check: the level spec's density plan lists the mix per beat.

**D9. Required content never depends on clearing.** If a zone ever uses a kill quota, the main route alone fills it
with margin. GGG moved PoE2 maps from "kill all rares" to "kill the map boss" because it "degenerate[d] into just
following mini map icons"; Diablo IV's last monsters seek the player.
Check: the main-route monsters (the population's random packs along the route and the route's rooms' pack points)
≥ 70% of the zone's total, read from `zone-check`'s packs.

**D10. Rares are guaranteed, and findable.** A minimum count per zone, placed on or next to the route. GGG raised rares
to a minimum per map type and showed them on the minimap when 200 monsters remain; 0.1.1 set a minimum of three per
map. The rare chance per pack is game data (the area asset); the layout only guarantees places for them: at least two
fight areas on the route large enough (15 m+) to stage a rare fight.
Check: count of 15 m+ route fight rooms ≥ 2.

**D11. Monsters that start dormant need space to rise.** Dormant monsters lie still and rise within 5 m
(`DormantWakeRange`): put them beside the walk (in shallow water or growth at the edge), never in a corridor where
waking them blocks the way. Monsters disguised as dressing are the same case: the Plaza of Patrons' statues are
possessed ("even that statue on the left there, like, looks cosmetic. That is a monster").
Check: dormant-monster markers sit in fight rooms or beside walk cells on the far (up-screen) side.

**Crowds are dressing, not packs.** PoE2 draws crowds as instanced copies that "aren't even calculated on the CPU"
(Alexander Sannikov, ExileCon 2026), so a crowd can't be a monster or anything the player meets one by one; that
conclusion is ours. A battle set piece (Act 5's "monster v monster battle", D7) is packs and goes in the density plan;
a crowd around it is dressing, and the plan doesn't count it.

## The density plan in the level spec

For each beat in route order: metres from the entrance, room or corridor, pack count and size, mix, rare chance (from
the area asset), safe bubbles, the rest beat. End with the totals the sweep reports (packs, monsters p10–p90, monsters
a metre against the zone's PoE2 band, max gap, closest packs). State the zone's monster total too: it feeds XP pacing.
