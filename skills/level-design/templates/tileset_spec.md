# <Zone>: tileset spec (gameplay rules)

The art is not decided here; this file fixes what the pieces must do. Units are PoE2's (`tile-generation.md`
G19–G23): a **2.5 m tile** of 23 × 23 walk cells; rooms on **room units of 7 tiles that share their border tile** with
the next room (the master's `RoomUnitSize 7`, `RoomOverlap 1`: a 15 m step, a one-unit room 17.5 m across its walls);
kit tiles 3 × 3 the standard and 1 × 1 the second grain (zone-generation design §3.3). The generator reads the zone's
terrain folder: the master `<zone>.tsi`, the room set `rooms.rs`, the rooms `rooms/*.arm` and the graphs (worked
example: `example_terrain.md`). This file describes those files; it never stands in for them. "part NN" is a file in
`Docs/Reference/PoE2/zone-generation/`, read from the client at 0.5.5.10.

## 1. Ground types (`.gt`, part 05 §5)
Name · virtual path · walkable? · height · reads as (value/brightness) · examples (e.g. `floor`, `walkway`, `water`,
`wall`). The master's `OuterGroundType` (the border's ground).
**Corner ground types (G24):** every tile key carries a ground type and a height on each of its four corners (part 05
§2.4), and a room's inner corners, where four of its tiles meet, can carry their own list at the end of its `.arm`
(part 04 §2). Name the types the zone uses, which pieces carry which, and where the painted corner grounds of the
environment art take over (design §3.2). The `.gt` values (n1–n5, part 05 §5.2) decide what a corner's height and
ground do in the lookup.

## 2. Edge types (`.et`, part 05 §4)
Name · virtual path · what it is (door, corridor mouth, water's edge, cliff) · walk-core width · two-sided or chiral
(part 04 §4, part 05 §4.4) · camera-side treatment. Where an edge crosses a tile's side is part of the tile's key: a
position in thirds of the side, a virtual edge two (part 05 §2.4); PoE2 puts a plain edge at the side's middle third
far more often than anywhere else. The room-to-room default `Metadata/Terrain/Dungeon/rooms.et` is a path the client
hard-codes (design §3.2).

## 3. Tiles (the tile list `.tst`, part 03 §3)
| tile | key: size, side edge types and positions, corner grounds and heights | orientations filed | walk planes (baked: design §3.3) | tall sides | weight |
|---|---|---|---|---|---|

A tile is found by its **exact key** (design §3.3; no tiler fits corners), so every key the rooms' grids and the
graphs' edges need must exist (G5): a missing key is one of the client's errors when the zone lays. Name the kit's
tiles here, and say which are final kit pieces and which are still the greybox kit's.

## 4. Rooms (`.arm`, part 04; the room set `.rs`, part 03 §2)
Per room:
- file · type name (what a graph node asks for; empty for an untyped room) · size in room units and in tiles
  (W = 6 × units + 1) · `unique`, `random_monsters` · weight in the room set;
- its grid of tile keys (part 04 §3);
- **an edge type and height on every border segment**, one segment per room unit of each side: side 0 (low y) west to
  east, side 1 (+x) south to north, side 2 (+y) east to west, side 3 (-x) north to south (part 04 §4, with its
  correction);
- **its point groups** (part 04 §5): group 0 pack spots, each drawing from the area's whole list; groups 1 and 2
  chests; group 3 named object locators; group 8 the player's spots, `default`, `entranceN` (the N-th connection),
  `checkpoint`/`checkpoint#`; group 10 league spots;
- the orientations it may lay in (G7); tall sides and camera-facing notes (G8);
- low and tall blocker typing, and whether each tall one stops shots (C8);
- if walk-in: its roof pieces, the tile set's `RoofFadeMode` and how it opens (the ray, HideRoof floor, a forced-fade
  trigger: N10);
- its environment row or sector, if not the zone's.

## 5. Fill and boundary
Fill tiles (`.gft`, part 03 §4) and blank fill (part 15). The map's border: `OuterBufferSize` and `OuterGroundType`
in the master (part 03 §1.3; part 15). Blocker cluster pieces for open maps (at least 7.5 m across; G9). Camera-side
height (≤ 1 m), far-side height, water edges (G10).

## 5b. Fill rooms and dressing (G16–G18)
Which rooms and tiles take dressing and why there; the fill rooms and their points (ambushes, caches), as the brief
settled them. The dressing itself is a separate fragment of the terrain (`doodads.ddt`, `decals.dct`,
`critters.clt`, the rooms' `.armobj`: design §3.2). Say which pieces may carry a walk hull and where they must not:
the route's 5 m core, a room's 5 m way through, and wherever a hull would wall off a point (G17; a body's fit is the
body test, design §6.1).

## 5c. Feature sockets (G25)
Which rooms have socket variants (their `missiontile` patch and its tag), which plain room each varies, and their
weights against it; where the zone's open ground for open features is. List the feature fill rooms the zone hosts
(their socket tag or open, the site, the points) and the mechanics that name them; the feature rows are built from the
area's mechanic requests (design §3.5, `Docs/AreaMechanics.md` §4). Generated packs and checkpoints keep clear of a
site.

## 6. Camera-facing rules
Which sides of which pieces may be tall; which roofs fade and how they open (N10); walk-through foliage as side space,
with no reveal (N9–N11).

## 7. Checks
- `terrain zone-check` lays every seed with none of the client's errors (G11: PoE2 never retries a campaign area, so a
  missing key, a room no edge serves or a door that can't be met is an authoring fault).
- `terrain sweep` passes on every seed (design §6.1): the route's width (`route_width_min_m` ≥ 3,
  `longest_narrow_run_m` ≤ 7.5), `points_walled_off` 0, `occluded_feet_share` ≤ 0.05, and `unreachable_cells`
  (reported, not checked) 0.
- Corner seams: none. A tile is found by its exact key, corners included, so a seam shows up as a missing key.
- Every room seen in every allowed orientation from the play camera (the Unity greybox).
- With the dressing joined, the same widths and `points_walled_off` hold on every seed (G17).
