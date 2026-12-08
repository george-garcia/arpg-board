# Layout topology: critical path, branches, loops, endcaps, exits, checkpoints, zone shape

Each rule gives the instruction, why, and the check. A check named as a `metric` is a column of the terrain runner's
`sweep` (per seed, on the walk grid: zone-generation design §6.1; `tools.md`). "Unity" means the greybox walk
report. Thresholds in the checks are our own working numbers unless the evidence gives the number.

## The main route

**T1. Draw the critical path first: entrance → required beats → exit (or boss).** Decide which side areas are worth
building only after it exists, because only some players see them. Blizzard moved Diablo IV's objectives onto the
critical path after launch.
Check: the level spec lists the critical path as an ordered slot list; every required beat is in it.

**T2. Every required beat sits on the main route, or behind a bottleneck the main route passes.** Never put a required
objective, key item or quest NPC only at the end of a branch. GGG gave the Infested Barrens "a bottleneck requiring
you to go past the entrance to the Waterways near the start". Blizzard moved "Structure Objectives" out of side rooms
onto main pathways and later, as reported, placed "all Dungeon objectives on the critical path".
Check: metric `required_off_route` = 0 on every seed (nodes with slot `quest`, `boss`, `exit` or tag `required`).

**T3. Nothing requires walking back after the last objective.** The exit sits at the boss or last objective, or a
portal or shortcut opens there. Torchlight II has end-room portals; GGG moved the Machinarium's end checkpoint next to
the final altar; Titan Valley's canyons end in a portal home; the Riverbank's exit is the boss clearing's gate.
Check: the exit (or a portal marker) is within 20 m of the boss or last-objective marker.

**T4. The exit or boss is at the far end from the entrance.** Never a square zone with a free-floating target. GGG
made Azak Bog "more rectangular with the boss at the other end from where you start" because, as a large square, the
boss's position and so the search time varied widely. The Farmlands' exit is always on the wall opposite the entrance.
Check: metric `exit_far_share` ≥ 0.9 (route distance to the exit over the farthest walkable point) on every seed.

**T5. Zones are elongated: about 2:1 to 3:1, or a bending band.** The Farmlands is a band of about 3:1, the Riverbank
a snaking river band, Ogham Village a bent band. Community tier lists put linear and open maps with little
backtracking on top.
Check: metric `aspect` ≥ 2.0, or `straightness` < 0.6 for a band that bends back on itself (the Riverbank's
straightness is ≈0.2).

**T6. Exits never share a border with the entrance; a zone faces the camera, not the world map's compass.** The zone
keeps which areas it connects to. Where each connection sits on its grid follows the route's up-screen run (T7), not
the next zone's bearing on the world map. Diablo II's wilderness exits never share an edge with each other or the
entrance. PoE2 turns each zone at run time so it starts at the same arrival on screen with the route heading
up-screen, whatever side its graph drew the arrival on, and its exits don't keep the world map's bearings. GGG's "the
direction of the connections that you see on your world map match what you find in the 3d world" holds in PoE2 for
which areas connect, not for where they lie.
Check: entrance and exit markers lie on different sides of the zone's bounding box; T7's `downscreen_share`.

**T7. The main route trends up-screen or across the screen, not down-screen.** The camera shows 9.5 m ahead
(north-east) and only 6.7 m behind (`camera.md`). Last Epoch's maps "extend up and to the right" because the top of
the screen shows the most.
Check: metric `downscreen_share` ≤ 0.25. Where a stretch must run down-screen (a switchback), widen it to 15 m (one
room unit) and put no far-side pack points on it: any point there may draw a ranged pack, and a down-screen stretch
has no far side ahead of the hero.

**T8. Every graph keeps one recognisable macro shape on every seed** (a square, a T, a band, a U), so players learn
it. Seeds vary the order of a few strong pieces, rotation and mirroring, and optional nodes; not the macro shape.
GGG's lead level designer: "this big open area is actually just a square every time ... it always generates in the
shape of a T ... Every graph typically follows some kind of shape or pattern". PoE2 seeds rotate, mirror or swap
entrance and exit while the pattern holds. PoE2 1.0's Act 5 is random too: "You don't actually got a pre-planned route
here" (machine-transcribed from the ExileCon 2026 demo).
Check: overview images of 5 seeds side by side read as the same shape; `zone-check`'s orientation column shows only
the orientations its topology row allows (`tile-generation.md` G4).

**T9. No free mazes.** Mazes are rare, deliberate, and keep a readable macro direction.
- GGG added "simpleton maps ... after you run it the first time you should memorize the layout" in 0.3. Hidden Grotto
  "was generating really claustrophobic maze-like spaces" and got more open space.
- Maze maps sit at the bottom of community tier lists. Diablo III adopted fixed-shape tiles to avoid Diablo II's
  Maggot Lair mazes.
- GGG still ships a deliberate maze in 1.0's campaign: the Cisterns are an orthogonal maze of right-angled corridors
  along pits, guided by its grate light (N1) and its checkpoints. It still cost a first-timer time ("I just did a big
  loop … thank God for checkpoints"), and its game director: "it's too new, I don't know all the layouts yet".

Check: no more than 3 choices at any junction (T13); **at most 4 dead ends** (metric `dead_ends`). Recorded Riverbank
runs had one or two dead ends, the Farmlands a few; a blind judge marked 12 spurs as the main fault of a test layout.
Read the generator's count, not the raster `off_route_pockets`, which also counts big rooms' corners.

## Branches and dead ends (the genre's top complaint)

**T10. Every dead end pays off, or it is removed.** A payoff is a chest, an elite or rare, a shrine, lore, a quest
object, an event or a vista with a reward. An empty dead end is a validation error. The payoff list and "empty dead
end = error" are our own rule, built on these:
- GGG removed the Drowned City dead end that led to an inaccessible door, and Utzaal's two dead ends.
- GGG's lead level designer's measure of a good map: a dead end "doesn't feel punishing ... It rewards you for
  exploring".
- Diablo IV, as reported, added endcaps so layouts would not feel too linear.
- Leah Miller (GDC 2019): "if you see something cool there's almost always something there".
- In one recorded Riverbank run a 46 s detour held a few packs, looped back and paid nothing visible.
- PoE2 1.0's Act 5 pays its side spaces with named sub-areas, each one set piece with a story and often a rare (N14).

Check: metric `unpaid_dead_ends` = 0 on every seed (a pocket counts as paid when it holds a node with an `endcap` or
a reward slot).

**T11. Dead ends are short; you can see the end, or it loops back.** Prefer, in order:
1. a loop that rejoins the route;
2. a **spur** whose corridor is at most 22.5 m (3 of the 7.5 m pieces) and ends in an endcap room of at most 15 × 15 m
   (2 × 2 of those pieces), visible from the junction;
3. a longer **side area** that ends at a checkpoint, an exit or a portal.

From the same GGG level-design interview: "dead ends aren't too long. You don't feel like you've wasted a lot of time". Grim Dawn
gives each destination several paths. The 22.5 m and 15 m limits are our own, about one screen deep.
Check: metric `long_dead_ends` = 0 (depth measured from the edge of the route's rooms, so a spur's length is its own).

**T12. Branches never look like the main route.** Branches are narrower (one 7.5 m cell against the route's one to
two; the walk widths are in `Docs/ArtStandards.md` §1), differently lit or dressed. The main route carries the
guidance cue (road, river, light) and the branch doesn't. The Level Design Book: "wider bigger passages feel like
primary public circulation, while narrower areas will feel more like secondary circulation". The width, lighting and
cue rule is our own reasoning from that. GGG removed the Drowned City dead end so players would stop taking the wrong
route, and a streamer skipped a set piece because the minimap showed a dead end.
Check: in each graph, branch edges are no wider than the route, no guidance cue marker sits on a branch, and rooms on
branches are smaller than route rooms (at most 15 × 15 m) or read differently (shape, dressing, light) in the asset
list.

**T13. At most three choices at a junction.** GGG's lead level designer, from a town-planning book: "a road with like
more than three decisions ... people actually take ... a lot longer"; Xesht's arena has three prongs for that reason.
He applied it to an arena; using it for junctions is our own extension.
Check: no room or node on the main route offers more than three ways on, read in the graphs and on the greybox
overviews (the sweep has no column for it). A crossroads piece like the Farmlands' exit is exempt.

**T14. Branch budget: 20–40% of the main route, each branch with a reason** (`Docs/ArtStandards.md` §1). Spurs alone
rarely reach 20% on a 150–250 m route, PoE2's Act 1 range (four 15 m spurs are ≈60 m, about 30% of 200 m), but side
areas that end at a checkpoint or exit count too. Loops don't count: they are alternative routes, not branches. An
act's pace sets how much there is to find (GGG calls Act 5 "exploratory" and its finale "single-minded"), so branch
share can step down toward an act's end inside the band; that last step is our own reasoning.
Check: metric `branch_share` in [0.2, 0.4] on every seed.

**T15. Side areas and their entrances sit near the start or near each other, and behind a bottleneck so they aren't
missed; randomisation never pushes two related entrances far apart.** GGG moved the Temple of Chaos and Machinarium
entrances closer after random placement split them.
Check: in the graph, related nodes share a parent node or sit within 3 cells; the sweep's route distance between them
≤ 25% of the route on every seed.

## Zone anchors and the boundary

**T16. Nodes that anchor the boundary or the main route always spawn.** Optional nodes hang off the route and never
hold the outline open. The lesson is GGG's inside-out failure: a Cemetery seed generated inside-out because the
outer-wall loop's only anchors were semi-optional features; the fix made two pseudo-nodes into full nodes that always
exist.
Check: every anchor node has existence 100 (`tile-generation.md` G3); `zone-check` lays every seed with no
"Subgraph {} extends outside the TileMap!" (the client's error); metric `unreachable_cells` = 0 on every seed.

**T17. The route's edges are walkable along their inside.** Players follow edges; give them a continuous inner edge to
follow, and put optional rewards near edges. GGG's lead level designer: "they typically follow edges and and shapes
and lines ... you realistically only have the outer border to follow". The inside of every edge was walkable in all
three recorded PoE2 zones, and edge-hugging is every community guide's heuristic.
Check: the greybox has no walk cell whose only neighbour outside the walk is void (every boundary cell is an
environment blocker or water); `navigation.md` N8 for edge readability.

**T18. Open centres get interest from detail, not from blockers dotted about.** Trees, shadows and plants fill open
middles; this is dressing, so list it as a requirement on the dressing. GGG's lead level designer: "even using trees
and shadows from other taller objects to provide interest in these open spaces and plants".
Check: no blocker cluster under 7.5 m across in the fill (`tile-generation.md` G9); open-centre dressing listed as
walk-over clutter.

## Checkpoints

The game has waypoints but no checkpoint feature in play yet. Place checkpoints anyway, as markers; the greybox shows
them as blue posts. Say in the level spec that the feature is missing.

**T19. A checkpoint at every entrance and exit, about every 100–120 m of main route, and outside every quest building
and boss arena.** Each is visible from the route, never tucked into a corner.
- GGG added checkpoints at every zone entrance and exit, with teleport between them; moved the Jungle Ruins checkpoint
  further out so it is more visible; added another to the Farmlands (0.1.1f) and a boss checkpoint (0.2.0).
- In recorded runs Una's porch, the Riverbank arena mouth and the Village arena neck each have one.
- In 1.0's Cisterns maze a lost player was saved by them: "thank God for checkpoints".

Check: metric `max_checkpoint_gap_m` ≤ 120 on every seed; metric `boss_without_checkpoint` = 0 (a checkpoint within
12 m of each boss room). Checkpoints are authored, as PoE2's are: a room's group-8 `checkpoint` point and its
`Checkpoint*` object. Nothing inserts them (zone-generation design §6.2).

**T20. Checkpoints sit in a safe pocket.** No pack within the safe bubble (15 m) of an entrance or checkpoint. PoE2's
0.1.1 patch stopped monsters spawning near map entrances because players were attacked as soon as they moved;
Torchlight II has a no-spawn region at entrances; Diablo III guaranteed a monster-free area near each floor entrance.
Check: no pack marker within 15 m (route distance) of the entrance or a checkpoint in the sweep layouts.

## Constraints from the game's map rules

`Docs/ArtStandards.md` §1 holds these; a layout that departs from one says where and why in the level spec.

- Zone size (a named PoE2 area's footprint and route, `zone-size.md`) and branches of 20–40%.
- Walk widths, fight-area sizes, tile size and blocker classes.
- No climbing interactions; height only by walkable ramps and stairs.
- Quests and quest items may be in maps as simple low-poly placeholders; no quest mechanics are built. Quest objects
  sit on the route (T2); write the intended mechanic in the level spec.

Two more that are this skill's own: the game comes first and the art second (GGG's lead level designer: "gameplay over
realism 100%"), and every route is proven by a NavMesh walk (`review.md` R2). What an edge is made of is a dressing
question; the layout only needs it walkable along its inside (T17).
