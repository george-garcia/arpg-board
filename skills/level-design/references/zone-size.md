# Zone size: copy a named PoE2 area

The rule is the game's: a zone's **footprint** (its layout's grid in metres) and its **route length** (entrance to
exit) copy a named PoE2 reference area of the same kind. `Docs/ArtStandards.md` §1, "Map size", holds the rule, PoE2's
band for each kind, and the run times kept as a check in play. Never size a zone by time.

## 1. Choosing the reference area

- The reference is the same area that sets the graph count (`tile-generation.md` G1): the nearest PoE2 area of the
  same kind. An outdoor zone copies an area built from PoE2's terrain graphs (`.tgr`); a room-built zone one built
  from its dungeon graphs (`.dgr`).
- The zone's brief may name a PoE2 area, or a size inside the band below. When it gives neither, pick the nearest PoE2
  area (outdoor or underground, narrow or open) and name it in the level spec.
- **Copy a named area's own range, never the band's ends.** The dungeon band's upper ends are frames that nest
  sub-graphs or lay storeys side by side.
- Size the graphs to the reference first (its grid, node spacing and edge lengths); the rooms then fill them.
- The sweep checks both numbers on every seed (`tile-generation.md` G26).

## 2. How PoE2's sizes are read

- The **footprint** is the graph's `Size` in metres. A terrain cell is one 2.5 m tile. A dungeon cell is one room unit
  of its tileset's `RoomUnitSize` tiles, neighbours sharing `RoomOverlap`. A tileset's unset `RoomOverlap` reads as
  1, as the client's does.
- The **route** is the shortest path along the graph's edges from the arrival to the main exit, node to node. This is
  the skeleton: it leaves out the walk inside each tile and room. A route runs to the area's main exit where the
  main-exit table names one (`Docs/Reference/PoE2/zone-generation/data/07/l21_main_exit.csv`; `entranceN` is the
  N-th connection, and two main exits are each counted), else to the area's other connections, else to its boss.
- Our zone is held to the reference by its **walked** route (`route_m`, the arrival to the main exit on the walk
  grid). PoE2's walked routes are not yet in the table: until `terrain calibrate` has read them from PoE2's own
  layouts, the sweep sets our walked route against the reference's skeleton range and says so in a warning. PoE2's
  walked-to-skeleton ratio is not known. The old generator's routes walked 0.96–1.09 times their skeleton. One known
  gap: the Grelwood's main-exit skeleton (92.4–264.7 m) runs well past its walked 60–117 m to the Grim Tangle.

The numbers below were read from the installed client at build 0.5.5.10 by
`Docs/Studio/research/level-design/P_scripts/zone_size.py --l21`. Re-run it when the client patches. The sweep reads
the same data from `poe2_zone_sizes.json` (beside this file), whose `source` and `build` name the client build it
was read at. Every other campaign area is in that file and in
`Docs/Studio/research/level-design/P_data/zone_sizes.md`. Freythorn is not in the table below because its graphs only
nest sub-graphs.

## 3. PoE2's band

Acts 1–4 and the interlude; towns, trials, boss-only arenas and league copies are left out.

| Kind | Route, smallest – largest | Footprint, smallest – largest |
|---|---|---|
| Terrain (7 areas; outdoor, `.tgr`) | 92.4 m (the Grelwood) – 329.0 m (the Vastiri Outskirts) | 120 × 120 m (the Blackwood) – 307.5 × 390 m (the Khari Crossing) |
| Dungeon (71 areas; room-built, `.dgr`) | 75.0 m (Cemetery of the Eternals) – 538.2 m (Mawdun Quarry) | 102.5 × 122.5 m (Mud Burrow) – 302.5 × 602.5 m (Kriar Village) |

## 4. Act 1's areas

| Act 1 area | Kind | Footprint, short × long (m) | Route (m), median |
|---|---|---|---|
| G1_1 The Riverbank | terrain | 150–165 × 165–180 | 152.8–188.3, 159 |
| G1_2 Clearfell | terrain | 112.5–150 × 150–187.5 | 125.5–240.6, 186 (to entrance3) |
| G1_4 The Grelwood | terrain | 180 × 180 | 92.4–264.7, 178 (to entrance3) |
| G1_5 The Red Vale | terrain | 127.5–150 × 150–172.5 | 185.2–226.2, 195 |
| G1_3 Mud Burrow | dungeon | 102.5 × 122.5 | 124.7–144.7, 136 |
| G1_6 The Grim Tangle | dungeon | 137.5–152.5 × 137.5–167.5 | 146.7–182.4, 163 (to entrance2) |
| G1_7 Cemetery of the Eternals | dungeon | 137.5–152.5 × 167.5–182.5 | 75–188.1, 162 (to entrance3) |
| G1_8 Mausoleum of the Praetor | dungeon | 107.5 × 122.5 | 89.9–258.7, 146 |
| G1_9 Tomb of the Consort | dungeon | 137.5–152.5 × 152.5–167.5 | 128.6–198.4, 161 |
| G1_11 Hunting Grounds | dungeon | 167.5 × 167.5–182.5 | 109.9–233.6, 167 (to entrance2) |
| G1_13_1 Ogham Farmlands | dungeon | 107.5–197.5 × 197.5–257.5 | 182.4–256.1, 221 (to entrance2) |
| G1_13_2 Ogham Village | dungeon | 152.5–212.5 × 197.5–257.5 | 180.3–300.5, 221 (to entrance2) |
| G1_14 The Manor Ramparts | dungeon | 212.5 × 227.5–242.5 | 294.8–368.6, 337 (to entrance2) |
| G1_15 Ogham Manor | dungeon | 167.5–272.5 × 302.5–482.5 (storeys side by side) | 142.1–272.3, 203 |

The tag in brackets is the connection the route runs to.

## 5. Run times as a check in play

The run times in `Docs/ArtStandards.md` §1 are a check, not the source of a zone's size. Measured PoE2 runs behind
them: a story run fighting the main route's packs took 4–5.5 minutes in the Riverbank and about 3 minutes to the exit
in the Farmlands; a full clear of the Farmlands took 8:43. A press report of 10–15 minutes for the Farmlands was a
first-timer at launch. The sweep reports `walk_min`, the walked route at the hero's 3.9 m/s; the times themselves
are judged in play.

Shape: elongated bands (the Farmlands is about 3:1) and a snaking river band (T5).

## 6. What the size moves

- Monsters per zone: density is per metre of route (D1).
- Branch metres: a share of the route.
- The number of checkpoints (one every 120 m or less) and of fights (60 m or less apart).
- Environment art's tile and dressing counts scale with the footprint.

The Waterlogged Culverts' early level-design test (`10_level_test/`) predates the rule and runs about twice PoE2's
longest terrain route (594–669 m of graph route on 315–480 m sides). It is not a size to copy.
