# Combat spaces: fight areas and corridors against skills, area effects, dodge and ranged monsters

The numbers come from `metrics.md` and `camera.md`. Each rule gives the instruction, why, and the check. Thresholds
in the checks are our own working numbers unless the evidence gives the number.

**C1. Corridors are for travel and release; fights happen in fight areas.** Corridors keep the 5 m+ walk core and open
into fight areas: 15 m regular, 22.5 m for big fights (`Docs/ArtStandards.md` §1). GGG's environment artist Fabian
dislikes "real skinny hallways" in maps; players say long corridors with few enemies (Crypt) weaken league mechanics.
Check: the sweep's `fight_spaces_on_route` (stretches of the walked route at least 12 m wide, counted apart when 15 m
of route separates them) ≥ one per 80 m of `route_m`; `max_walk_between_packs_m` ≤ 60.

**C2. Size fight areas from what the hero and monsters do in them.** A fight area must hold the largest player area
(13 m across: Glacial Bloom), a dodge (5 m) in any direction from its middle, and a ranged monster's preferred band
(6–13 m from the hero) on its far side. Minimum 12 m for any space with a pack; 15 m regular; 22.5 m for big fights
and where the area's ranged packs and the big player areas meet (any pack point may draw a ranged pack). PoE2's
clearings and squares measure 13–17 m, its fields 18–25 m.
Check: a fight space's size is **the largest circle that fits in it** (what a 13 m area skill or a dodge needs), not
its bounding box. The sweep reads the route's width as twice the largest clearance on the walk grid within 3.5 m of
each route point (an exact distance transform), and counts a fight space only where that is 12 m or more (C1's
`fight_spaces_on_route`). Every room holding a far-side pack point (C4) fits a 15 m circle; read that on the greybox,
since the sweep measures along the route, not each room.

**C3. Lay fight areas across the screen, and enter them from the south-west side.** The screen is 20.7 m across but
only 16.2 m deep, with 9.5 m of it ahead of the hero. An 18 m area along the camera axis doesn't fit on screen.
**On our grid every rectangle shows on screen as a diamond**: a square room is as deep on screen as it is wide. To
make a room wider across the screen than deep, shape its slot grid as a band stepping along the north-west–south-east
diagonal (cells whose i + j stays within a narrow range), each step at least 2 cells thick: cells that touch only at a
corner leave a non-walkable slit. This is deduced from the camera geometry; a blind judge marked square rooms as "deep
rather than wide" in a test layout.
Check: fight rooms with a side over 13 m are either diagonal bands or entered on their south or west side (read the
overview, where screen-up is north-east).

**C4. Give a fight room far-side pack points, so what draws there starts on screen.** Ranged monsters at 10–13 m are
off-screen anywhere behind the hero (6.7 m visible), and every monster is easier to read ahead of the hero (9.5 m).
**A point doesn't choose its pack.** Every pack point (a room's group-0 point or a random one along the route, in a
room or a corridor) draws from the area's whole pack list by PoE2's weights
(`Docs/Specs/encounters/SPEC-052-monster-packs.md`), so the layout can't put ranged monsters on a far side, only
points. What the layout still does:
- A fight room's authored pack points (its `.arm`'s group-0 points, part 04 §5) go in the room's far half from the
  route's entry (the **far-side pack point**), placed so every orientation the room may lay in keeps them ahead, since
  rooms turn per seed. Whatever pack draws there, ranged or melee, starts ahead of the hero. The population's random
  packs stand along the walked route and have no far side (zone-generation design §6.2).
- Rooms are entered from the south-west (C3) and the route heads up-screen (T7), so most of any room is ahead.

A ranged pack drawn at a route-side or corridor point is the area's mix, as in PoE2; how many ranged packs an area has
is set by its pack list, not by the layout.
Why: Diablo IV added a far camera because players were hit from off-screen; ranged attacks from off-screen or behind
other monsters are a top melee complaint; in the Farmlands, ranged mercenaries fire across a field from its far side
as you come through a wall gap. PoE2's room points carry no ranged or far-side kind (`""`, `magic`, `rare`,
`killzone=`, `preferred`, forced monster ids) and its rooms turn per seed. The far-half placement is our own rule:
PoE2 doesn't say where a generated point stands in its room.
Check: the sweep's `pack_points_on_near_side` = 0 (pack points in their room's near half, measured along the route
through the room, beside `pack_points_measured`). The sweep reports it and fails a seed on it only with
`ValidationTargets.CheckNearSide` set, which is off by default.

**C5. Retired; the number is not reused.** There is no rule keeping ranged-heavy packs out of 5–8 m corridors. PoE2
has none: its points have no kinds and each draws from the area's list. GGG's lever when ranged monsters were a
problem (Lost City, Azak Bog) was the area's monster list, not the layout. Corridors keep their own rules: fights
belong in rooms (C1), corridor runs ≤ 45 m (C13), packs 21 m+ apart (D3).

**C6. Give big fights a foothold: the pack shows on screen as it notices the hero.** Aggro (PoE2's 10.5 m) reaches
past the top of the screen (9.5 m), so no pack can be seen before it can aggro. Put a room's pack 6–10 m in from the
hero's entry edge: it comes on screen as the hero steps in, which is about when it wakes, and the hero meets it with
the room around him rather than in the corridor. The idea (footholds and vistas before arenas) is from the Level
Design Book; the 6–10 m is our own number.
Check: authored pack points sit 6–10 m from the room's route entry (the sweep reports nothing here; read the
overview).

**C7. Blockers inside fight areas are large, few and on the rim; nothing small in the middle.** PoE2's arenas keep
props on the rim, with no cover in the middle. GGG stripped clutter from maps so skills read, and from a tight floor
when a monster kit turned lethal. The cluster size and the narrow-path rule are in `Docs/ArtStandards.md` §1.
Check: fill-pass blocker clusters only in rooms flagged `open` in a large open map; none within 4 m of a pack marker.

**C8. Collision and visuals agree, and blocking reads.** A blocker that stops movement but not projectiles needs a
visible reason; anything that blocks projectiles is clearly taller than the hero.
- PoE paints tiles green (walkable), yellow (blocks walking, projectiles pass: water, embankments) and red (tall:
  blocks projectiles and leap slam). Rhys Abraham: "the yellow is the unwalkable water ... we can also paint in red
  places where the terrain is very tall like a tree or a wall and therefore should block projectiles". GGG's hull
  editor shows the same three states, and projectiles pass over yellow.
- **Being tall doesn't make a piece stop shots.** Whether a tall slot or dressing piece stops them follows PoE2's like
  piece, not a rule that every tall blocker does. The tall walls that bound the walk stop shots; a dressing piece
  stops shots only through a projectile hull (G16), given where PoE2's like piece carries one.
- PoE2 gives a projectile hull (`proj_tri`, `proj_circle`) to 493 of its 1,432 walk-hulled dressing builds over
  1.2 m (34%), solid masses more often than trees, racks and open frames, and to almost none lower (11 of 1,032).
- A known complaint from another game: Last Epoch pillars that block movement but not ranged attacks.

Check: in the tileset spec every non-walk slot is typed `low` (≤ 1.2 m: water, ledges, low walls; projectiles pass)
or `tall` (> 1.2 m), and each `tall` slot says whether it stops shots, as PoE2's like piece does. The 1.2 m line is
ours, near PoE2's 1.25 m greybox ledge. The greybox colours low and tall differently.

**C9. Everything plays with base movement and dodge only.** No gap, chokepoint or arena that needs a movement skill.
GGG opened up Hidden Grotto "to allow people who didn't have movement skills" to play it; players report leap and
rolling slam getting stuck on terrain and blockers.
Check: the Unity greybox walk (agent radius 0.5, no skills) is PathComplete on every leg; the no-movement-skill pass
(`review.md` R5) finds no pinch under 3 m on the route.

**C10. Fight areas grow through the zone: small early, larger later, a rest beat after the biggest.** Hades' Tartarus
chambers are smaller early in a biome and larger later; the Level Design Book: alternate highs and lows, rest after
intensity.
Check: the sweep's `fight_growth` ≥ 0.9 (the later half of the route's fight spaces against the earlier half, by the
mean of their squared widths, once the route has four or more; the 10% tolerance is ours).

**C11. Leave a few spare open spots off the route for random encounters.** Shrines, strongboxes and league-style
events need a cleared 12 m+ spot that isn't on the critical path. Every PoE2 map gets 1–3 extra random features;
Diablo III left "holes" in fixed exteriors and Diablo IV has event sockets.
Check: at least one 15 × 15 m room or field per 200 m of route that can take a feature: a socket variant or open
ground for an open feature (`tile-generation.md` G25).

**C12. Chokepoints carry no packs.** Bridges, gates and one-cell necks are crossings, not fight spaces. The
Riverbank's plank bridges (≈2–3 m in PoE2) are pinch points, never fight areas.
Check: no authored pack point on a chokepoint (read in the rooms' points); the sweep's `longest_narrow_run_m` ≤ 7.5
(the longest stretch of route under the 5 m core) and `route_width_min_m` ≥ 3. Chokepoints may be 3–4 m wide
(`Docs/ArtStandards.md` §1).

**C13. Keep corridor runs between fight areas short: at most 45 m of corridor in a row on the main route.** Corridors
are travel and release, not the zone's body; long empty runs read as dead time. The 45 m is our own number, reasoned
from D4 (≤ 60 m between encounters) and C1. PoE2's Farmlands joins its fields directly through wall gaps, and the
Riverbank's banks open into clearings every few tens of metres; a blind judge named 60–70 m corridor runs as the top
gap of a test layout.
Check: the walked route between two fight spaces (C1's `fight_spaces_on_route`) runs at most 45 m on every seed. The
sweep has no column for it, so read it from the greybox's route until a column measures it.
