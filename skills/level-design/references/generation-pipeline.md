# How a zone is generated: graph → rooms and tiles → fill and border → objects → walk grid → population

How PoE2 builds an area, and how ours does the same. **Our generator is PoE2's own**, ported pass by pass from the
installed client (build 0.5.5.10); its code is in `Assets/Game/Core/World/Terrain/`.

- The system as the client has it: `Docs/Reference/PoE2/zone-generation.md`, with its parts in
  `Docs/Reference/PoE2/zone-generation/` (called "part NN" in this skill).
- What ours keeps, rewrites and adds: `Docs/Reference/PoE2/zone-generation-design.md` ("design §N").

This file is the background a level designer needs. The rules built on it (G1–G26) are in `tile-generation.md`. A
format the reference parts give is not restated here. The worked example is
described in `templates/example_terrain.md` (a small room-built test zone in the game repository; copy it to start a
zone).

## 1. How Path of Exile does it

From Rhys Abraham's ExileCon 2019 talk on PoE's procedural world generation, unless another source is named:

- **Tiles, keys, rooms, graphs.** "every beach every forest every city ... subdivided into square occasionally
  rectangular terrain tiles". Artists model to a shared "connection silhouette". Designers mark up "ground-types edge
  types and connection points as well as painting the walkability and height grid". "a tile key ... is defined by the
  tile size edge connections and what's going on at the corners". Rooms are "made of tile keys", with "connection
  points where doors could spawn". Areas come from hand-made graphs whose nodes are "the entrance the exit bossfights
  quest locations" and junctions, with typed edges (river, forest, chopped trees, trail).
- **Outdoor order:** nodes are jittered; each edge is pathfound across a weighted grid, smoothed into a spline and
  approximated by square tile keys; tiles are looked up (several art variants per key give micro-variation); the gaps
  are filled (blocking fill for forest and water; small tiles or "fill rooms" for walkable space). Outdoor edges can't
  cross.
- **Dungeon order:** edges open room connections; rooms are found for each combination of openings; rooms overlap by
  one tile and their keys combine by rules (two thick walls make a thin wall; two walls make nothing, merging the
  rooms).
- **Fixed points** (Jonathan Rogers, 2021): "fixed nodes (town edge, boss arena) ... the topology will always be
  maintained".
- **Validation:** the talk's server "restarts the entire terrain generation with a different seed" on an unresolvable
  failure (about 20 ms a try; most levels pass 90%+ first time; tests flag any graph under 60–70%). **The client we
  read does less** (part 01 §6): it fails a layout only on its own errors, each with its string, never validates one
  afterwards, and retries only in its world-map answer. Our checks are reports at authoring time (design §6.1).
- **File formats**, as community parsers of PoE's terrain files read them: graph files carry node positions, typed
  edges with polylines and node "existence"; tile definitions carry an edge type per side, ground types at the four
  corners and an "edge distance" per side (and, read since from the files, a ground type on every corner of the tile's
  2.5 m grid); room and tile sets list allowed transforms from the 8-element square symmetry group; fill files hold
  weighted obstacle pieces; tileset configs hold OuterBufferSize, RoofFadeMode and TallWallActivationDistance. The
  game's roof fade reads RoofFadeMode and its two distances as the client does (`navigation.md` N10).
- **Environments by room or sector** (`Docs/Reference/PoE2/rendering/07-area-settings.md` §7.3; the rendering
  design's part 4, `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.6 and §4.10): an area names its base row of PoE2's `Environments` table (ours: `environments.json`, a base
  area file, variants and a transition). A master file names a row per graph zone (`EnvironmentN`), per named sector
  (`EnvironmentSector`, faded in over `EnvMargin`) and the rows to preload (`EnvironmentPreload`); a graph's
  `EnvironmentOverride:` names one for its rooms. Zone generation turns them into region records (`AreaRegion`: a
  rectangle in tiles, the row, a layer, a blend distance in tiles), which the area store blends by where the player
  stands. A sector placed as an object is an `AreaSector` box (cells, a margin, an override file). Which rows exist
  and what they hold is a lighting matter; **where each applies is the layout's**, written in the level spec (a lit
  hall, a flooded vault, a boss room's own look).
- **Measured in PoE2's files:** a cell is 2.5 m; the standard outdoor tile is 3 × 3 cells (7.5 m); tile names encode
  straight, concave-corner and convex-corner pieces and, per edge end, where the boundary crosses (at 1/6, 1/2 or 5/6
  of the tile): the socket offset.
- **Dressing in rooms, tiles and fills** (read from PoE2's files): rooms carry doodad lines, tiles name the doodads
  fixed on them, fill files give each fill slot a weighted fill room or a blank, and a piece blocks only through its
  object's walk hull (`tile-generation.md` G16–G18).
- **Variation players see** (campaign layout guides and recorded runs): seeds rotate or mirror the layout, swap
  entrance and exit, or move points of interest between a few slots; the macro pattern stays. poe2db lists 5 Riverbank
  and 16 Farmlands topology strings, the latter reordering about eight slot types.

## 2. The pipeline

One generation runs the client's passes 0 to 35 in the client's order on PoE2's 2.5 m grid (250 world units, 23 walk
cells a tile), then our population after the last pass (design §5; part 01 §1):

1. **The pick** (passes 0–7): the area's topology rows (ours: the zone's `topologies.json`) give a graph by a uniform
   pick and an orientation from the row's allowed set; nodes and edges roll their existence (every node before every
   edge), unique groups keep their count, shuffle groups shuffle.
2. **The layout, by the graph's kind** (chosen by the file's ending, as the client does):
   - A **dungeon graph** (`.dgr`; design §5.1; parts 12, 13, 19) places rooms on the room-unit grid, fills long edges
     with roomless records found by a best-first search, gives typed nodes rooms by name and untyped records rooms by
     exact size and doors, then tiles every room slot by exact key, joining the rooms' shared ring through the edge
     combinations (`.ecf`).
   - An **outdoor graph** (`.tgr`; design §5.2; parts 10, 11, 20, 21) moves nodes in their Voronoi cells, re-routes
     each edge over a grid of random costs, lays it as rows of 3 × 3 tiles of its edge type found by exact key, and
     spreads the edges' ground types. **An outdoor edge is mostly the boundary of a mass (woods, a cliff, a bank), and
     the walk is the ground the masses leave.**
3. **The tile map, fill and border** (passes 8–15; design §5.3; parts 14, 15): overlays, the chisel's fill rooms, the
   blank fill, the edge blanks, the map's border (outer fill, outer buffer, impassable fill), storey heights.
4. **Objects and the finish** (passes 17–35; design §5.5; parts 17, 23): sectors, per-room blocks, environment areas,
   doodads (rooms' objects, object sets, the master's random doodads on the saved stream), the tiles' objects, the tile
   hash, then pass 35 (the corner pick, decals, critters).
5. **The walk grid** (pass 20; design §5.6; part 18): 4 bits a cell from the tiles' baked planes, every static
   object's hull stamped in as it is placed. Every placement test reads it.
6. **The population** (ours; design §6.2): packs and chests at the rooms' point groups and along the walked route, by
   the area's pack list, on a stream of its own, so it never moves a wall.

A layout fails only on the client's own errors, with their strings. **Our checks are reports** (design §6.1): the
runner's `zone-check` and `sweep` run them at authoring time; they never re-seed a layout at run time.

## 3. A zone's layout files

The layout source is a terrain folder in PoE2's own formats (design §3.1, §3.2; `Docs/Content.md`, the `Zones/<Name>/` row):

```
terrain/
  <zone>.tsi      the master file: the generation keys (RoomUnitSize, RoomOverlap, StoreyHeight, OuterBufferSize,
                  OuterGroundType, ...) and the files it names (part 03 §1)
  rooms.rs        the room set: each room by virtual path, the untyped ones with a weight (part 03 §2)
  rooms/*.arm     the rooms: tile key, grid of tile keys, an edge type and height on every border segment, point
                  groups, fill slots, sectors (part 04)
  graphs/*.dgr    dungeon graphs (part 02), or graphs/*.tgr outdoor graphs (part 10), as many as G1 says
  tiles.tst, fill.gft, edges.ecf, overlays.toy, tiles/*.tdt, edgetypes/*.et
                  the zone's own, where it has them (the example zone uses the shared greybox kit's,
                  Metadata/Terrain/Studio/Greybox/)
  topologies.json ours: the area's topology rows (graph, allowed orientations) and size_reference (G26; design §3.5)
```

Beside it sit the generator's outputs for the zone: `tilemap_<seed>.json` (the runner's dump of one generation,
`TerrainDump` version 3: the tile map, the rooms laid, the walk grid, the points, the objects, the corner pick, the
hashes and where the streams stopped), the sweep's `seed_sweep.csv` and `seed_sweep_summary.json`, the Unity walk's
`unity_walk_<seed>.txt`, and the greybox captures.

- The files name each other by **virtual path** under the zone's root (e.g.
  `Metadata/Terrain/ARPG/Act1/WaterloggedCulvertsTest/`). The paths the client hard-codes (the room edge
  `Metadata/Terrain/Dungeon/rooms.et`, `impassable_ground.gt`, the root objects) are shared files, listed in design
  §3.2.
- **A zone's files are written by its builder, never edited by hand.** The example zone's builder is
  `CulvertsTestZone` (`Assets/Game/Core/World/Terrain/Greybox/`), run by `terrain make-zone`; its test checks the
  files byte for byte. A new zone gets a builder like it.
- **Where one PoE2 file kind holds both layout and dressing, each is a fragment.** A room's grid, border, points and
  fill slots are the layout's `.arm`; its objects, links and decals are the dressing's `rooms/*.armobj`, spliced in.
  A key both fragments give is a join error (design §3.2).

**What each part of a room or tile means** is the reference's:

- A tile key: size, side edge types and both positions of each, corner grounds and heights (part 05 §2.4).
- A room's border: one segment per room unit of each side, sides 0 to 3 as part 04 §4 numbers them, with its
  correction.
- A room's point groups (part 04 §5): group 0 pack spots, 1 and 2 chests, 3 named locators, 8 the player's spots
  (`default`, `entranceN`, `checkpoint`), 10 league spots.
- A graph's nodes (position, type name, existence, `(any)` or `(best)`, tags such as `uniqueN`, `shuffleN`,
  `killzone=N`) and edges (edge type, existence, priority, the void flag `V`) (parts 02, 10).
- Our own markers that PoE2 has no kind for: group-3 locators named `ARPG/Landmark`, `ARPG/Vista` and
  `ARPG/Quest`, and a sector named `safe` (design §8).

## 4. Debugging a layout

- **One seed in full:** `terrain lay <zone|dump> --graph <path> --seed N --dump <folder>` prints the records,
  fingerprint, invariants, hashes and what passes 17 to 35 made. Its dump (`tilemap_<seed>.json`) goes to the Blender
  greybox (the overview, the route and the connection shots) or the Unity greybox (`-ld-dump`); see `tools.md`.
- **A client error names its step with the client's own string** (part 01 §6 and each part's list):
  - "Subgraph {} extends outside the TileMap!": the graph's size or an offset box.
  - A missing tile key: add the tile or allow its orientation in the tile list (G5).
  - No room for a node: a typed room missing from the room set, or no room of that size and doors (G20).
  - "Mismatching ground types": two corners' grounds (G24).
- **Compare seeds:** `zone-check <zone> --seeds a-b`; one row or one orientation with `--topology n` and
  `--orientation k`.
- **A sweep column that fails names its rule** (each column's rule: design §6.1 and
  `Docs/Reference/PoE2/zone-generation-design/a6-walk-grid-spawn-checks.md` §3.5). For the dressing's share, lay the
  zone with and without the dressing (`make-dressing`) and compare the widths.
- **A layout that passes the sweep but fails in Unity** (a PathComplete leg broken): read the walk grid at that spot
  in the dump. A tile whose baked walk planes stop short of its open side leaves a seam; the fault is in the tile's
  baked planes (design §3.3).
