# Tile generation rules (G1–G26)

The level designer's rules for graphs, tiles, rooms, fill, features and seeds, on top of PoE2's generator. How the
generator works, the files and how to debug a layout are in `generation-pipeline.md`. "part NN" is a file in
`Docs/Reference/PoE2/zone-generation/`; "design §N" is a section of `Docs/Reference/PoE2/zone-generation-design.md`.
Named tests (`...Tests`) are the game's own.

## Graphs

**G1. Each zone has as many hand-authored graphs as its PoE2 reference area has skeletons, each with one recognisable
macro shape.** The reference area is the nearest PoE2 area of the same kind: an outdoor zone against PoE2's terrain
graphs (`.tgr`), a room-built zone (G19) against its dungeon graphs (`.dgr`), narrow or open by the zone's map type.
The level spec names it and its count. PoE2's kinds follow its generator, not indoors and outdoors: Ogham Farmlands,
open fields, is a dungeon-graph area. A skeleton is one layout however many sides PoE2 draws it for (Mud Burrow's four
files are one burrow mirrored); league-only copies don't count. Grouping graphs into skeletons is our own test. PoE2's
Act 1:

| Kind | Area: skeletons | Median |
|---|---|---|
| Terrain | the Riverbank 5 · Clearfell 18 · the Grelwood 12 · the Red Vale 8 | 10 |
| Dungeon | Mud Burrow 1 · the Grim Tangle 4 · Cemetery of the Eternals 12 · Mausoleum of the Praetor 12 · Tomb of the Consort 12 · Root Hollow 3 · Hunting Grounds 12 · Freythorn 12 · Ogham Farmlands 15 · Ogham Village 12 · the Manor Ramparts 5 · Ogham Manor 16 | 12 |

Every other campaign area: `Docs/Studio/research/level-design/P_data/graph_counts.md`. The same area sets the zone's
size (G26).

- Each graph is drawn afresh, never another one turned or mirrored (G4's orientations and the connections give those).
  Several may share a family of shape, as the Grelwood's twelve rings and the Cemetery's twelve yards round a central
  arrival do.
- Each graph is one row of `topologies.json`; the pick between rows is uniform, as the client's (design §3.5).
- Within a graph, variation comes from the order of a few strong pieces, orientations, optional nodes and edges,
  unique and shuffle groups, and outdoors the edge permuter and the noisy path search (2,775 of PoE2's 3,133 outdoor
  nodes are pinned on both axes: design §5.2). Not from free mazes.
- GGG on this: "the macro path stays stable and the micro paths vary"; designed pockets of layout and set pieces,
  randomly distributed. Every graph of a PoE2 area is in play. poe2db's 16 Farmlands strings reorder about 8 slot
  types.

Check: `terrain/graphs/` and `topologies.json` hold the reference area's count, named in the level spec;
`terrain zone-check <zone> --seeds 0-299` lays every row (its graph column); `layout-topology.md` T8.

**G2. Write the expected rooms in route order per graph** (the route's typed rooms in order, then the off-route ones
in brackets), the way poe2db lists topologies, in the level spec. Using that listing as our spec is our own choice.
Check: the greybox overviews of five seeds show the order; `zone-check`'s walked route from the arrival to the way on
passes the typed rooms in it.

**G3. Anchors always spawn; only side features are optional.** A node the zone needs (the arrival, the main exit, the
boss, a quest room) has existence 100 and is in no unique group that could delete it. An optional node's chance is its
existence (an edge rolls even at 100 %, a node does not: design §4; part 09). The lesson is GGG's inside-out failure
(`layout-topology.md` T16).
Check: the graphs' required nodes at existence 100 (read in the `.dgr` or `.tgr`); every `zone-check` seed shows the
arrival and the main exit; the sweep's `required_off_route` 0.

**G4. A graph's orientations must keep the screen bearing.** A topology row lists the orientations the graph may be
laid at (PoE2's `Topologies._6` mask, 0 to 7: four turns, each plain or mirrored; design §3.5). Under our fixed
north-east camera, allow only those that keep the route heading up-screen or across: the result must pass
`downscreen_share` ≤ 0.25 (T7). A zone faces the camera, not the world map's compass (T6). The example zone allows 0
and 7. PoE2 turns each zone so its route heads up-screen.
Check: `zone-check --orientation <n>` for each allowed orientation; the sweep's `downscreen_share` and
`upscreen_share` on every seed.

## Tiles and rooms

**G5. Tiles are found by their exact key; every key the rooms and edges need must exist.** A tile key is its size,
each side's edge type and both its positions, and each corner's ground type and height (part 05 §2.4). A tile-list
line is filed once per orientation it allows, under its turned key; the lookup retries once with the heights of
n1-less corners zeroed, then draws over the key's bucket by weight (design §3.3; part 14 §5; part 03 §3.2). No tiler
fits corners. A missing key is one of the client's errors when the zone lays: an authoring fault in the kit or the
rooms, never a seed to retry.
Check: `zone-check` lays every seed with none of the client's errors; `terrain check-files <zone>` reads every file
of every kind.

**G6. Rooms are hand-made and carry their points.** Pack spots, chests, connections (`default`, `entranceN`),
checkpoints, the boss's and quest points, and our landmark, vista and quest locators live in the rooms' point groups
(part 04 §5), not in code. A pack spot never chooses its pack: it draws from the area's whole list unless its text
forces a rarity or names a pack (PoE2's grammar, design §6.2). In GGG's words rooms hold "monster packs treasure
chests various quest items" and spawn markers.
Check: every typed room a graph names carries the points its beat needs (read in its `.arm`;
`CulvertsTestZoneTests` for the example zone); the sweep's `points_walled_off` 0.

**G7. Rooms must work in every orientation they may lay in,** and nothing in a room depends on a wall that may change.
GGG: "don't put a couch against a wall that may become a pillar"; rooms "have no fixed entrance or exit and can be
rotated or flipped". A room turns with its graph's orientation and, for an untyped record or a `(best)` node, by its
doors (part 13).
Check: the Unity greybox of enough seeds that each room appears in each orientation, read from the play camera.

## The camera side and the border

**G8. Tall sides never face the camera.** A piece whose art stands taller than 1.2 m on one side may only stand with
that side north or east of the walk, unless it is a roof that fades (N10). The 1.2 m threshold is ours. PoE2 hides the
upper half of tiles facing up-screen; its tile sets carry a tall-wall activation distance, which pass 31 sets per tile
from height drops (design §5; part 21 §E.1).
Check: the sweep's `occluded_feet_share` ≤ 0.05 on every seed (`occluded_body_share` reported), measured on the walk
grid with the play camera's slopes (`camera.md` §3); the Unity greybox's camera-side ray-casts.

**G9. Blocking fill goes only where the map type allows it** (large open maps), as fill tiles and fill rooms whose
hulls block, never on a connection, a point or the route's 5 m core, always keeping the walk connected. No cluster
smaller than 7.5 m across (`Docs/ArtStandards.md` §1, blocker classes). PoE fills gaps with blocking fill or fill
rooms (part 15: the blank fill, edge blanks, impassable fill).
Check: the sweep's `route_width_min_m` ≥ 3, `longest_narrow_run_m` ≤ 7.5 and `points_walled_off` 0 on every seed,
`unreachable_cells` reported.

**G10. The map's border and the greybox's walls follow the camera side.** The border is the master's
`OuterBufferSize` and `OuterGroundType` with the client's outer fill and impassable fill (part 15; part 21 §D). The
greybox draws every blocked cell within one tile of the floor as a wall: low (1 m) where floor lies toward +x or +y of
it (the camera's side of the floor) and tall (5 m) elsewhere (`GreyboxGeometry`, which the game's generated zones and
the Blender greybox use too). The low and tall split is our own. PoE2's edges are environment, and ground beyond the
edge is unwalkable; what the edge is really made of is an environment-art question.
Check: `GreyboxGeometryTests`; the greybox overview: no walk cell borders void.

## Failures, determinism and the sweep

**G11. A seed that fails is an authoring fault.** The client fails a layout only on its own errors (a missing key, a
room no edge serves, a sub graph outside the tile map, mismatching ground types) and never validates one afterwards
(part 01 §6). Ours retries on those errors as the client's world-map answer does (up to 30, reseeding from the
stream's next output: design §8, a provisional choice). But a campaign zone of ours must lay every swept seed first
time: PoE2's client never retries a campaign area. A seed that needs a retry is fixed in its graphs or rooms (usually
rooms too close for their edges, a too-tight grid, a missing key). Rhys Abraham's example: "the two rooms in the
middle are too close and so it could not create the edges between them".
Check: `zone-check <zone> --seeds 0-299` shows no error and no retry on any seed.

**G12. Seeds are deterministic, on the client's streams.**
- A generation draws from one MT19937 seeded with the area instance's seed, with the client's `RandBelow` (no draw
  for n < 2), one thrown-away draw before every shuffle, weighted picks as one `RandBelow(total)` over the list in
  stored order, and its second, linear congruential stream for the few choices that use it (design §4). No real-number
  draw is left.
- Library orders are part of the draw order: the client's sorts and partitions decide the order of equal keys.
- **The population draws after the last pass on a stream of its own** (design §6.2), so changing packs never moves a
  wall or the corner pick.
- **The client's own log is the end-to-end test**: given PoE2's files, the area's row and a logged seed, our generator
  gives the logged tile hash (design §1). PoE hashes the final tile placement on server and client.

Check: `TerrainStreamTests`; `terrain client-log` over a PoE2 `Client.txt` (the logged tile hashes); the same seed
gives the same dump (`terrain lay ... --dump` twice) and the same `zone-check` line.

**G13. Sweep at scale, flag outliers.** At least 300 seeds per change of graph or room; read the summary's p10/p90 and
outlier seeds (route length more than 2.5 σ from the mean). Both numbers are our own working thresholds. Keep the
zone's size inside its reference's band (G26), as PoE does: GGG's designers ran thousands of layouts per area into a
spreadsheet.
Check: `terrain sweep ... --seeds 0-299 --size-area <reference> --out <folder>`: `seed_sweep_summary.json`'s
`route_m` and footprints inside the reference's band on every seed, no outlier left unexplained.

## Set pieces and features

**G14. Overlays and set pieces are graph nodes or the generator's overlays, never dropped into a finished layout.** A
set piece too big for its node is an authoring fault, not a squeeze. PoE2's overlay placer (part 16 §1, its
`required=N`) and its feature rooms (G25) are the only ways the generator adds a piece after the rooms. Betrayal's set
pieces, auto-spawned into existing layouts, became inaccessible; Diablo 1 reserved space for its one set piece.
Check: every set piece is a node with a typed room, an overlay or a feature room.
The exception is content that cuts its own hole: PoE2 places an encounter that needs a pit under the floor (Abyss) on
any walkable ground after generation, "like a moving hole", and its tiles carry no variants for it (Alexander
Sannikov, ExileCon 2026); ours is a chasm object's placement rule. Such content asks for clear floor of its footprint,
not a special tile or a node (our own reading); anything that needs a room stays a node. PoE2's act map is also a
walkable area built by its zone generator.

**G25. A feature stands in a socket: a room's `missiontile` patch that only its feature room takes.** Socket variants
are rooms with the plain room's grid and a `missiontile` key, offered by the room set by weight with no graph asking.
The feature rows come from the area's mechanic requests (`Docs/AreaMechanics.md` §4; design §3.5), in request order,
with the client's per-sub-graph quota; a socketed feature draws its turn per kept candidate (part 19 §1.4; part 09
§8). In PoE2's files a feature room is one room unit of 3 × 3 tiles with wildcard sides, and each of the campaign's
108 `mission` rooms has one `missiontile` key.
Generated packs keep clear of a placed site by PoE2's killzone (`killzone=N` in tiles; `DefaultKillZone` 7 tiles,
17.5 m, when unset: design §8) and checkpoints keep their 15 m bubble (T20) off it. The pack clearance, counting the
site as an encounter for D4 and the checkpoint bubble are our own provisional choices.
Check: `MechanicFeatureRowsTests`; `zone-check` with the zone's expected requests places them on most seeds.

## One piece's metric

**G15. A pipe junction gets about 1.5 m of the far band to show its bend.** Where a pipe main along the far wall turns
into the wall (a junction), the band between the walk core and the far wall's face must be about 1.5 m deep at the
bend, or the main has to turn down instead of in. With the main 0.6 m off the wall (the 0.75 m band of a 6 m culvert
core), neither bend tried in an environment-art test read as a bend from the game camera: the judges read both as a
"bullet nose". Give the junction's tile a walk that stops about 1.5 m short of its far side there, keeping a core of
5 m or more; a narrower room may need the junction moved.
This rests on one test, judged at the earlier 57° camera. The cause (no room for the elbow) and the 1.5 m are a
reading of that test and have not been measured on a built junction. Check the bend again at the play camera.
Check: every junction in the asset list names its band; the tile's baked walk keeps 1.4 m or more off the far side at
the bend; the sweep's route width there 5 m or more.

## Dressing and fill

**G16. Dressing lives in the authored rooms and tiles, turns and mirrors with them, and blocks only through a hull.**
A room's objects (its `.armobj`, spliced into the `.arm`), a tile's objects (`.tmd`), object sets (turned in
radians, offset in cells) and the master's random doodads (`.ddt`, on the saved stream) are dressing. Static object
types block through their walk hull, stamped into the walk grid as each is placed; `DoodadNoBlocking` and upper
pieces never block (design §5.5; parts 17, 23). A piece that should stop shots has a projectile hull where PoE2's like
piece has one (C8). In PoE2's files every dressing type has `blocking = false`, and 10,611 of 20,731 doodad objects
carry a hull.
**A mirror mirrors the meshes too.** Every placement carries its own flip; a mirrored room or tile inverts it, and the
piece's hull is mirrored in x before the turn. An object marked `flip_lock` is never drawn mirrored, whatever asks
for it: its placement's own flip is ignored, as PoE2's client does; it still stands and faces where the mirror puts
it. In PoE2's files every `.arm` and `.tmd` placement has a flip flag; its hand-mirrored rooms invert 114 of 117
pieces' flags; `flip_lock = true` is on 19 object files (portals, NPCs, levers, quest switches, set pieces).
Check: `ObjectsTests`, `DoodadScatterTests`, `NoOverlapCasesTests`; with the dressing joined, G17's checks on every
seed.

**G17. Dressing and fill keep the walk core.** With every hull stamped in, the walked route keeps its widths (a 5 m
core, never under 5 m for more than 7.5 m, chokepoints no narrower than 3 m), every room keeps a 5 m way through, and
no point is walled off.
A body's fit at a point is the client's body test on the walk grid (its `object_size` against the cell's value:
design §5.6; part 18), not a distance. **There is no flat 1 m clearance round a marker**: PoE2 keeps none (24% of its
campaign rooms' points stand within 1 m of a hull and 1.1% inside one). No engine step moves a body to a free spot; a
pack member whose ring search finds nothing stands at its point's centre, the client's own answer (design §6.2).
Check: the sweep's `route_width_min_m` ≥ 3, `longest_narrow_run_m` ≤ 7.5 and `points_walled_off` 0 on every seed,
`route_under_core_share` reported, on the zone joined with its dressing (`terrain make-dressing <zone> --lay 0-299`
lays it with the hulls); `BodyPlacementTests`.

**G18. Fill takes whole pieces by weight, blanks included.** PoE2's fill is three things (design §5.3): a room's plain
ground slot draws from the master's fill list (`FillTiles`, a `.gft`) by ground type; the blank fill draws by the
blank's low-corner ground, weighted without replacement; the edge blanks fill by an edge section's side (part 15 §3,
§4). Give the fill list's sections lines by weight with a blank share, and keep a fill room's gameplay to points
(ambushes, a cache). PoE2's sections are mostly pieces (blanks are a median 22% of an Act 1 section's weight, up to
47%). How much fill a room has is our own call. Pass 12's chisel (extra rooms cut into solid ground beside a straight
edge, part 14 §7) is the client's and runs as it does.
PoE2's fill rooms are scenery patches, such as the Cemetery's gravestone clusters, grave rows, trees, crows and
breakable baskets; never monster packs, rares or bosses. Being wide open doesn't on its own give a map fill rooms:
PoE1's Dunes is wide open, dense and well loved, with none. Most open story maps will have them, and PoE2's room-built
and underground areas carry their dressing in rooms. Whether a zone's open ground gets fill rooms, and of what, is a
question for the zone's brief; never assume either way.
Check: `FillBlanksTests`, `BlankTilerTests`, `ChiselTests`; the greybox shows the fill pieces where the rooms leave
ground.

## Room-built zones (the dungeon mode)

**G19. A room-built zone runs on PoE2's room units: rooms sharing their border tile.** A one-unit room is 7 tiles of
2.5 m a side and the next room starts on its last tile, so rooms step 15 m; the master sets `RoomUnitSize 7` and
`RoomOverlap 1` (one that sets neither reads as 1). There are no carved corridors: long edges fill with roomless
records joined by a best-first search, each taking a room by exact size and doors (part 12; design §5.1). The
campaign's dungeon `.tsi` files carry these two keys; PoE2 has 588 campaign dungeon graphs, median 11 × 11 units.
Check: the master's two keys; `DungeonTiliserTests`.

**G20. A room names an edge type and height on every room-unit segment of its border, and is chosen by name or fit.**
A typed node takes its room by name, orientation and fit, one weighted draw (one re-draw if the same room stands
beside it). An untyped record takes a room by exact size and doors, weight (10 × walls² + 1) × its line's weight.
`(best)` gives each edge a side by angle and takes every room entry with those exits (part 13; part 04 §4; design
§5.1). A segment with no edge type is closed; PoE2's `wildcard.et` takes what meets it.
Check: `DungeonTiliserTests`; `zone-check` lays every seed with no room missing.

**G21. Where two rooms meet, the edge combinations decide the side.** The rooms' shared ring is combined through the
master's `.ecf`, whose trailing number is a height step, not a weight, and which draws nothing (design §5.1; part 13
§8). Two rooms join as the client joins them; there is no "a side no edge uses closes first" rule and no `merge`
type. PoE2's mausoleum `combination.ecf` has thick wall + thick wall → thin wall, as Rhys Abraham described: "two
thick walls make a thin wall; two walls make nothing, merging the rooms".
Check: `DungeonTiliserTests`.

**G22. Long edges fill with roomless records; passages are not beats.** The units between two rooms are the client's
placeholder records, found by its search and given rooms after routing (G20; part 12 §5). They count as corridor for
C13 and T11 and stay out of G2's list and the fight areas. In PoE2, 71% of campaign rooms are unnamed fillers drawn by
fit; of the 11,020 non-void edges of the 588 campaign dungeon graphs, 31% join nodes one unit apart and 59% two to
five.
Check: `DungeonTiliserTests`; the greybox.

**G23. Void nodes and void edges cut empty space into the layout.** A void node (flag `V`) and the units on a void
edge hold no room, so the zone keeps the shape its graph draws, as the client's layout leaves them (part 12; design
§5.1). In PoE2, 19% of dungeon nodes carry `V`, always "(any)" or "(best)", joined by `void.et` edges (1,724 of
them).
Check: `DungeonTiliserTests`; the greybox overview.

## Ground

**G24. Every corner of the 2.5 m grid has a ground type and a height, written as tiles are placed.** A tile key
carries a ground type and a height on each of its four corners (a `.tdt` one on every corner of its grid); a room's
inner corners can carry their own (part 04 §2). The tile map writes every corner of a tile's grid as the tile is
placed, under the guard (on for rooms and the graph fill, off for a fill room's own tiles): two types neither
compatible (none or n4) nor both impassable-shaped throw the client's "Mismatching ground types" (part 14; design
§5.3). Where a corner's type comes from is the passes' order: the spread from laid tiles, the outdoor painter, each
fill tile, the border's rim type, `impassable_ground` outside. Pass 35 step 8's corner pick (`GroundCorners.Pick`)
runs on the generator's stream (design §5.5). The ground types themselves are art: they are painted as part of the
environment art, and each `.gt` gets its values (n1–n5) from the ground shader's side.
Check: `TerrainGroundLayoutTests`, `CornerPickTests`; `zone-check` shows no "Mismatching ground types".

## Size

**G26. A zone's footprint and route length copy its PoE2 reference area, and the sweep checks both on every seed.**
The reference is G1's (the nearest PoE2 area of the same kind, named in the level spec), or the area or size the
zone's brief gives, inside PoE2's band for that kind (`zone-size.md`).
- `topologies.json`'s `size_reference` names it. The sweep reads the area's ranges from `poe2_zone_sizes.json`
  (`ZoneSizeTable`; written by `Docs/Studio/research/level-design/P_scripts/zone_size.py --skill-table`).
- The sweep fails a seed whose footprint (short and long side in metres) or walked route (`route_m`, the arrival to
  the main exit on the walk grid) falls outside the reference's range widened by 10 %.
- Until `terrain calibrate`'s walked routes join the table, the route is set against the reference's skeleton range
  and the sweep says so in a warning.
- A sized zone reports `walk_min`, the walked route at 3.9 m/s, for the run times, which stay a check in play.
- Size the graphs to the reference first (its grid, node spacing and edge lengths); the rooms then fill them.

Check: `ZoneSizeTests`, `MainExitsTests`; the sweep's `footprint_short_m`, `footprint_long_m`, `route_m` and
`walk_min` columns, its summary naming the reference.
