# Dressing: order, clusters, story, debris, clutter, density, edges, carcasses, blood

Dressing tells what happened here without blocking the game. Level design's walk rectangles and sockets are fixed
(`boundaries.md` H1); every dressed seed is put through level design's walk and occlusion checks again
(`review.md` A1–A3).

Where the evidence comes from, named in the rules below:
- **The dressing survey**: PoE2's dressing files read across 52 areas (all of Act 1, the culverts' eleven nearest kin,
  one area of every other tileset), from the extract of PoE2 build 0.5.5.8 and, for the meshes and materials the
  extract lacks, the installed client. The note with every table is
  `Docs/Studio/research/environment-art/K_poe2_dressing_files.md` in the game repository; its §2.11 holds what the
  client's code does with the files' numbers, read by disassembly.
- **The zone-generation reference**: PoE2's generator read from the client at build 0.5.5.10
  (`Docs/Reference/PoE2/zone-generation.md`; "part 17" below is
  `Docs/Reference/PoE2/zone-generation/17-doodads-and-client-finish.md`, "part 23" is
  `23-object-spawning-and-stamping.md`, "part 04" is `04-rooms.md` in the same folder), and our generator's design
  against it (`Docs/Reference/PoE2/zone-generation-design.md`).
- **The recorded zone clears**: the director's recordings of PoE2's Riverbank, Ogham Farmlands and Ogham Village
  (inventory in `Docs/Studio/research/environment-art/G_env_inventory.md`).
- **The director's screenshots**: 32 PoE2 screenshots with his notes
  (`Docs/Studio/research/environment-art/screenshots/notes.md`).

The checker for a zone's dressing files and for each generated seed is
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/dress_seed.py` (to be moved into the game repo's
Tools/); "`dress_seed.py`" below is that script. The generator is run headless by the game repository's terrain runner
(`Tools/terrain`: `dotnet run --project Tools/terrain/Terrain.csproj -- <command>`; "`terrain make-dressing`" below is
its command, which so far knows only the culverts test zone).

## Order and method

**S1. Dress in this order:** (1) floors and walls, under the review rig; (2) large props and blockers; (3) medium props;
(4) small props and clutter; (5) decals; (6) a critical look over the whole, then a second pass. The light is in from
the first step: the "basic light" of `Docs/ArtStandards.md` §2 EA16 is lighting's review rig, one neutral rig supplied
once for every zone (the lighting skill's `rig.md` RG12; its values are in the lighting skill's `metrics.md`), and the
zone's own lighting replaces it when the zone is lit. Environment art never adds or tunes a light; final lighting is
lighting's. The order is Obsidian's day-by-day order for the environments of Pillars of Eternity II; Diablo IV puts
decals and transitions in its "presentable" stage, before polish.
*Check:* the art bible's revision log shows the steps in order; the first capture already has the review rig, and every
capture names it (RG12's check).

**S2. The generator places the dressing; its passes are seeded and re-runnable.** The zone generator is PoE2's
(`Game.Core.World.Terrain`; design `Docs/Reference/PoE2/zone-generation-design.md` §5.5), and it places every layer of
the dressing from the zone's files on its own streams, in PoE2's order, so a seed always lays the same dressing and a
zone is re-dressed by changing its files (passes 24, 26 and 35 of
`Docs/Reference/PoE2/zone-generation/01-pipeline.md`; part 17). Environment art writes the files (`kit.md` K21),
never placements. GGG's procedural rebuild of every map (its lead map designer Steven, 2025) and Diablo IV's 150+
dungeons from tilesets (Blizzard's quarterly update of March 2022) support working this way.
*Check:* the zone's Core test lays it on many seeds through every pass with every room line placed (the culverts':
`CulvertsTestDressingTests`); `terrain make-dressing <zone> --lay 0-1 --dump <dir>` twice gives identical dumps and doodad
hashes; `dress_seed.py` checks each dump (S12).

**S3. Build from clusters, not single props.** A cluster has one hero piece, one to three secondary pieces and many
fillers, and says one thing that happened. The recorded zone clears show the Riverbank's and the Village's clusters
(notice post + bodies + chest + rubble); Diablo IV builds location prefabs and set-dressing clusters from an object
bank (Blizzard's quarterly update of March 2022); GGG's Patrick Manson built the Ogham Farmlands' livestock in herds.
A cluster is a room's lines (S12), not hand-scattered pieces; each line names a family's set, not a piece, and the
generator draws its build (S8).
*Check:* the art bible's story-clusters section lists each cluster with its parts and its one-line story; every placed
cluster has a hero.

**S4. Clusters go where the story puts them.** Rubble under the wall or arch it fell from; water-carried junk against
kerbs, rails, drains and corners; camp litter round the camp; weapons and rust where a fight was. Diablo IV mixes the
Drowned's debris into its gothic keep (Blizzard's quarterly update of March 2022); the director's note on his
screenshot 0006 asks "what wars were waged here?". Never a neat ring, never a cluster with no cause nearby.
*Check:* each cluster type's "where it may go" entry in the art bible's story-clusters section names a cause (wall,
water edge, marker).

**S5. The floor carries a story layer, in quantity.** Every walkable space shows its event on the floor: a mass build
(many items fused into one shape, "so rusted together that they form a blob"), a scatter build (loose items spreading
away), and a stain the event left (rust, blood, ash, sawdust) that spreads past the items and fades. At any point of a
stretch the floor shows at least four of: base variation, a second ground, story items, story stains, small plants,
leaves, sticks and stones, in one colour family; no visible repeat between two screen-sized captures. It is decals and
flat walk-over clutter, never a blocker. This is the director's direction, from his notes on screenshots 0006 and 0009
(the quote is his); the same screenshots show the Red Vale's weapon scatter and Clearfell's sticks.
*Check:* five captures along the main route; a reviewer who knows only the zone logic can say what happened in each.

**S6. The walk core stays readable.** Nothing blocks or snags the middle of a walk; small stones are floor texture,
decal or walk-over, never obstacles. GGG's creative director Erik Olofsson (ExileCon 2019): "a lot less stones and
things that can break your flow". GGG cut map clutter so skills read (PoE2's 0.1.1 patch notes); dressing gives way
to combat, and detail is removed where a space becomes claustrophobic (GGG's lead map designer Steven, 2025).
Walk-over clutter stays within 1.5 m of a walk edge, leaving the centre bare (the recorded zone clears show the
Riverbank's centre-bare paths); arena floors keep only low pebble scatter that thins toward the centre (seen in
Manson's Ogham Manor arena images).
*Check:* `dress_seed.py` over each generated seed (every hull stamped, no group-8 point under one); the zone's Core
test walks a route from the arrival to the way on; level design's walk check passes on the dressed seed
(`review.md` A1).

**S7. Density falls from walls to the walk.** Densest against walls and on the far side, sparse in walk cores and
fight spaces (Obsidian's environment artists dress this way, and the recorded zone clears show it in PoE2). Foliage
follows the same grading: walkable grass, then bushes at the edge, then trees deeper in (Blizzard's Sam Gao, GDC
2024).
*Check:* the dressing's density per band (core / margin / against the wall) falls in that order on every tile class;
the art bible's density section states the three numbers per tile class. `dress_seed.py`'s report does not print bands,
so the count is made from the dumps or read on the captures.

**S8. Every family ships its builds, drawn by weight alone.** Large story props come in several builds and states: the
director's screenshots show Clearfell's ≥4 log-pile builds and 3 stump types, the recorded zone clears the Riverbank's
≥5 dead-tree shapes and ≥4 bridge builds. A zone's kit is small and repeated: about 8–12 families of 2–5 variants
each (counted in the recorded zone clears). The game's director: "a good map always has variation. When you play poe2
or diablo 4, you don't encounter the same exact box every time you encounter a box. There are multiple variations of
these assets placed together in clusters that make things believable".
- **The builds a family ships, by class** (the class goes in the zone's `families.json` and in the kit list):

  | Class | What | Builds |
  |---|---|---|
  | `"prop"` | small and secondary props (crates, sacks, pots, rope, tools) | **3–5** |
  | `"story"` | large story props that repeat (carts, timber, wagons, huts) | **2–4** whole builds, each family with its partly collapsed and collapsed states (K3) |
  | `"hero"` | one-off hero pieces (the crew's broken platform, a shrine) | **1** |
  | `"scatter"` | the debris kit (D1, D7): pieces under about 0.5 m placed by the dozen, the only class the scatter and random layers place | **3–15**, 6 by default (C1: PoE2's patterns hold 3–15 meshes, median 6) |
  | `"mound"` | a walk-over mass build on a contact-fade base, with real pieces stuck in (D9) | **3–7** (C9: Red Vale's `rustpile` 6, `dirtpile` 7, the Manor's rubble 3) |
  | `"decal"` | a decal family placed by the decal layer (D8); each build gives its size range | at least 1 |

  A build is a different shape, not a recolour. Where a family's builds come from (the library first, then the
  workbench for the builds it lacks): `form-sources.md` FS9.
- **Debris is not exempt** (the game's director: "debris are certainly not exempt and are important"), and it repeats
  the way PoE2's does. PoE2 places debris in its layers (S12): ground scatter bound to a ground material, random
  doodads by ground type, pieces placed in authored rooms and tiles, weighted fill rooms. It repeats a debris build on
  one screen by design: Red Vale's sword patterns turn and scale ten builds, one of them at 94 of a pattern's 588
  spots (read from PoE2's `metadata/doodads/woods/rvl_swordscatter02.dlp`; the dressing survey §2.2, Table 4). So
  **scatter, random-doodad and decal builds repeat on one screen**. A scatter family ships 3–15 builds, and its
  most-placed build holds at most 39% of its placements (PoE2's p90; C1).
- **Any build may repeat on one screen, as PoE2's do.** The game's director, on the earlier rule that kept a prop
  build off a second spot on a screen: "Drop it: props are picked by weight alone".
  PoE2's client has no step that keeps a build off a second spot on a screen: it draws an AOSet's member by weight
  (the dressing survey §2.13), and at p90 an Act 1 area's rooms show 5 copies of one build in a frame, the culverts'
  kin 8, story pieces least (the dressing survey §4.3, Table 3). So hero, story, prop and mound builds are drawn by
  their weights alone, as scatter's, random doodads' and decals' are, and may land twice on one screen. The variety
  the director asked for comes from the builds a family ships and the weights an author gives them, never from a
  check on the screen. There is no rule C6: it kept a prop build off a second spot on one screen, with a give-way
  pick for when it could not, and both are gone because PoE2 has no such step
  (`Docs/Reference/PoE2/zone-generation-differences.md` K17).
- **Technical art's per-placement hash goes on top of the builds, never instead of them.** It varies hue, value, wear
  and accumulation by world position, never shape (the technical-art skill's `constraints.md` C4, which is not this
  file's C4): two placements of one build with different hashes are still the same build twice.
- **The generator draws the builds** from each family's object set by the members' weights alone (S12; part 17
  §3.4): a line, a `.ddt` line or a `.tmd` record names the family's set wherever it would name a piece. The set's
  weights keep its broken states to no more than 25% of the weight, the collapsed one rarer (K3); a scatter family's
  most-placed build at most 39% of a pattern's placements (C1) is the pattern's weights, in technical art's `.dlp`. A
  stretch where one build shows too often is an author's fix: more builds, other weights, another family's set on some
  lines, a mixing set, or a blank set (S12).

*Check:* `dress_seed.py --terrain` refuses a family whose whole builds are outside its class's count (a scatter family's
3–15 and a mound family's 3–7 included) or whose broken states hold over 25% of its set's weight; its report over each
dump lists each family's placements and broken ones; the capture sweep confirms it on screen.

C1 and C9 are rules: the game's director accepted PoE2's dressing numbers as rules (the C-numbers are listed after
D10).

**S9. Set pieces on, or visible from, the critical path.** A week of waterfall work went unseen in a dead end, and
small details are low priority under deadline (both from GGG's Blake and Fabian, 2025). Spend the hours where the
route passes.
*Check:* each set piece's position is within the route's view (level design's route polyline ± 8 m up-screen).

**S10. Lore objects are physical props, placed where they would really be.** The Count's proclamation on the camp
board, the offering at the Tree of Souls (GGG's narrative designer Matt Dymerski, ExileCon 2019); each shows who left
it and never "the answer". Quests should be readable from the surroundings (Olofsson, ExileCon 2019).
*Check:* every lore object in the zone's quest list has a prop, readable as an object before its label shows.

**S11. Story NPCs stand in a clear spot with their own light.** A clear radius free of clickable clutter, a local warm
light source prop with a `LightSocket_<kind>` of a kind in the zone's table (`kit.md` K15; the light is lighting's),
a background darker than the NPC (Dymerski, ExileCon 2019).
*Check:* a capture at each NPC marker.

### Evidence from PoE2 1.0's Act 5 (ExileCon 2026 gameplay showing)

Evidence for S3–S5, not new rules. The showing had no captions, so the quotes are machine-heard; GGG's game director
Mark Roberts was commentating. The study is `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md`.
- **S5 and Z1, settlements:** Roberts: "It's much harder to make something feel lived in, natures actually are just
  significantly easier, so you have to just think about everything, like what happened here, what were they building,
  what were they making, why were they doing it, so obviously you have fishermen and boat building … all of a sudden now
  you need 10 times[,] 100 times even the level of decorations you would otherwise need in other areas". A town or
  city zone budgets its dressing by trade and daily work, at a density no wild zone needs.
- **S5, the floor carries what fell on it:** the Slums' flags are strewn with terracotta tile shards under collapsed
  tile roofs; the Harbour's rubble lanes with splintered planks (seen in the showing). Kitava's footprints are left
  for players who look (said by Roberts).
- **S4, story by contrast:** in the filthiest slum, a Templar nun's "pristine garden with this pristine cottage and
  even all of the undead just know, don't mess with us" (Roberts): clean, cared-for, fenced, flowered, its floor the
  zone's brightest (p50 83 against 57–75 elsewhere, measured on the showing's frames). A cluster can tell its story by
  being the one thing untouched.
- **S3, named story spots:** each Act 5 sub-area is a minimap label with one cluster and one picture (Wretched Men's
  cages, the Fallen Sister, the Orphanage, Foul Oubliette); "a lot of these sub areas in this act" (Roberts).
- **Breakables are the zone's junk:** Urns and Barrels at the Harbour, Crates in the Slums, Loose Planks, Bucket, Loose
  Brick and Trash Pile in the Cisterns (read off the on-screen labels): the kit list names containers for the place,
  with game design.
- **E7, arenas:** the Orphanage yard keeps its fire and burning debris on the edge, the floor clear and the brightest
  thing on screen (seen in the showing).

## Placement layers: PoE2's way (S12–S13)

The game's director's direction for dressing is to do "EXACTLY what poe2 does in every sense with decals, occlusion
mapping, paralax occlusion mapping, authored tiles, the clusters, everything". S12 and S13 are how.

**S12. Dress in PoE2's placement layers, in PoE2's kinds; the generator places each.** PoE2 places dressing in five
ways plus decals and critters, and an area uses the ones its kind needs (seen across the 52 areas of the dressing
survey, §4.1). Each layer is a kind of file and a pass of the generator (the zone-generation reference, read from the
client at build 0.5.5.10; `Docs/Reference/PoE2/zone-generation-design.md` §3.2 for whose file each is, §5.5 for the
passes):

| Layer | PoE2's file (whose) | What goes in it | When the generator places it |
|---|---|---|---|
| **room** | an `.arm`'s objects, links and decals sections: environment art's `rooms/<room>.armobj`, spliced into level design's room | one-off stories and set pieces: hero clusters (S3), lore objects (S10), NPC spots (S11), mounds (D9) | pass 24, `PlaceRoomObjects`: each line's set resolved on the generator's stream (part 17 §3.4, §3.5) |
| **tile** | a tile's `.tmd` (environment art's `tiles/<tile>.tmd`) | what every copy of a tile carries: wall-foot drift, spall under a springing, a drain's silt | pass 26, `SpawnTileSubObjects` (part 17 §5) |
| **fill** | a fill room's `.arm` (`fill.gft` is level design's) | whole fill rooms drawn by weight per fill slot, blanks included | as a room, once the fill laid it |
| **random** | the master's `Doodads`: environment art's `doodads.ddt` | single debris pieces by ground type (D8) | pass 24, on a saved copy of the stream, which it moves by nothing (part 17 §1, §2) |
| **scatter** | the picked material's `.dlp` list (`materials.mtd` and `scatter/*.dlp` are technical art's) | plants and small debris bound to a ground material (D7) | not generation: technical art's `GroundScatter` while the area is shown, a 3 x 3-tile block at a time (part 17 §8) |
| **decal** | the master's `Decals`: environment art's `decals.dct`; a room's own decals in its `.armobj` | random decals by ground type (D8); stains with a cause stay with their cause (D5) | pass 35 step 9, on both streams (part 17 §6.2) |
| **critter** | the master's `Critters`: environment art's `critters.clt` | ambient creatures by ground type | pass 35 step 10 (part 17 §6.3) |

Environment art's files sit in the zone's environment terrain folder (`<zone>/20_env/terrain/`).

- Underground and built areas dress in rooms and tiles and carry almost no scatter: nine of the culverts' eleven
  nearest kin have no scatter pattern at all (the dressing survey §4.1, §4.6). Outdoors the floor's load is the
  scatter and the random doodads, and rooms are sparse (the dressing survey §4.2).
- S4 still decides where a cluster goes; the layer decides how it gets there. Story items stay in rooms and fills;
  loose debris with no single cause (grit, chips, stray bones) is scatter or random. A tile's dressing is placements
  that travel with the tile, never geometry in its mesh (D3).
- **A room line** (`RoomObject`, part 04 §6, part 17 §3.1): a cell from the room's low corner (whole cells, 23 a tile),
  a heading in **radians from +x toward +y**, a quaternion tilt, a scale, a flip, an optional fixed height, a type and an
  `.ao`. The generator turns it with the laid room by the orientation table (`TransformPlacement`, part 17 §3.2): the
  cell mirrored by the rule, the heading reflected under a mirror, the flip toggled. Write lines through the zone's
  builder (`kit.md` K21), at the far walls and in the corners (S7), clear of the room's doorways and of level design's
  points: a walk hull never stands on a group-8 point (the arrival, the transitions), and the room keeps its way
  through.
- **PoE2's AOSet: a line's `.ao` is a family's set of builds** (the director's decision to copy PoE2's; read from PoE2's
  files, the dressing survey §2.13). An `.ao` whose `AOSet` block lists weighted members (`ao = "<weight> <path>"`) and
  the set's own draws. **The generator resolves it as the client does** (`ResolveSet` 0x141ff62a0, part 17 §3.4): a
  member by weight on the generator's stream (a null member is a blank and ends the placement: nothing stands); then,
  each only when the set asks for it, the turn (`random_rotation`, or `random_rotation_min`/`max` in **radians**), the
  orientation (`random_orientation`, `random_flip`), the scale (`random_scale_min`/`max`) and the offset
  (`random_translate_radius`, in **cells**), in that order; **only the innermost set's keys count** when a member is
  itself a set. A family's set lists exactly its builds, by weight alone, its broken ones within K3's 25%, and no
  blank; a blank is a set of its own when a placement should sometimes stand nothing. Over PoE2's 438 sets under
  `metadata/terrain`: 340 pick among weighted members (4 at the median), 98 are compound pieces of fixed members; of
  the 340, 318 hold one object's builds and 22 mix objects. We copy the mixing sets, with no limit: a set may list
  builds of several families, each family's weight its members' sum.
- **PoE2's mirror** (copied from PoE2 by the director's decision; the study is
  `Docs/Studio/research/level-design/K_poe2_mirrored_pieces.md`). A line's flip is the `.arm` column after the
  quaternion and the `.tmd`'s `F`: its mesh is drawn mirrored. A mirrored room or tile (orientations 4 to 7) toggles
  every piece's flip, so its meshes mirror with it, and **the piece's hull is mirrored in x before the turn** with the
  same bit (part 17 §3.3; part 23 §2.6). A type with `flip_lock` (`Positioned`) is never drawn mirrored, though it
  still stands and faces where the mirror puts it: set it on portals, NPC spots (S11), levers and set pieces that read
  one way round, as PoE2 does on its 19 locked objects. PoE2 sets the flip on 26% of its room dressing and 33% of its
  tile placements (the dressing survey §2.6); `dress_seed.py`'s report sets ours beside those shares.
- **Hulls block, by type** (part 23 §2.3, §2.4): a static doodad type (`Doodad`, `static = true`) stamps its `.ao`'s walk
  hull into the walk grid as it is placed; `DoodadNoBlocking` and upper pieces (`TileUpperDoodad`) never stamp one. A
  no-overlap piece (`DoodadNoOverlap`) is set aside and flushed by groups (one anchor per 3 x 3 cells: part 17 §4;
  the technical-art skill's `tools.md` T10).
- **Scatter keeps off a placed piece's walk hull only, never its box** (the director's decision to copy PoE2's; seen
  in his Ogham Farmlands recording, the dressing survey §2.14): a scatter piece is refused where its cell is blocked
  on the tested layer, which a stamped hull's cells are (value 0), and not by its four-cell fall-off (part 23 §4.2).
  **Random doodads keep off a placed piece as PoE2's client keeps them** (the director's decision to copy PoE2's; the
  dressing survey §2.15): by the walk test (on n3-flagged ground the anchor's walk value must be 5: part 17 §2.3), the
  tile's doodad mask, and the circles and ramps round the objects that carry `clear_radius`, `inner_radius` and
  `outer_radius` (script globals the generator reads: part 17 §2.3; none in Act 1, so no culverts piece carries one),
  never its box.
- **Order of work:** write the zone's builder (the families and their sets, the rooms' lines, the `.ddt` and `.dct`);
  `terrain make-dressing <zone>` writes the folder; the Core test holds it and lays it on many seeds;
  `terrain make-dressing <zone> --lay 0-1 --dump <dir>` and `dress_seed.py <dumps> --terrain <folder> --report` check
  and report each seed. A new fill room, or a new section line in `fill.gft`, is level design's decision.

*Check:* `dress_seed.py --terrain` finds no spec problem (families, sets, hulls by class and footprint, the `.ddt`'s and
`.dct`'s numbers); over each dump it finds every piece of the zone's a build of a family, every hulled build stamped,
the random doodads apart by their clear radius and spacing and no group-8 point under a walk hull, and its report lists
every layer per seed and per screen, each family's placements and broken share, and the share drawn mirrored.

**S13. How much a screen holds, by zone kind.** Authored dressing (rooms, tiles and fills) at the median screen:
**Act 1 outdoors 5.7** (0.2–16 across its areas), **the underground kin 16** (0.6–31; their densest rooms 30–50 a
screen), other tilesets 3 (the dressing survey's Table 8; C5). Room and fill pieces sit at scale 1, but for 5%
underground and 12% in Act 1, scaled 0.75–1.5; the yaw is free, about 6% lean onto the ground, and a height offset
sinks or lifts a piece (the dressing survey §2.6, Table 3; C7). Fill sections leave a median 22% of their weight
blank in Act 1 (to 47%); the kin barely use fills, their density being in rooms (the dressing survey §2.5, §4.1; C8).
C5, C7 and C8 are rules, accepted by the game's director with the rest of PoE2's dressing numbers. The zone's
`families.json` sets `zone_kind` (`outdoor` or `underground`; underground when absent) and each room line its own
scale. Every piece a screen shows counts, whoever made it: a zone whose rooms are the greybox kit's carries only the
kit's pieces there, so environment art dresses the zone's own rooms (the culverts test zone showed this).
*Check:* `dress_seed.py` fails a generation whose median screen's authored pieces (rooms and tiles) are outside the
zone kind's range (C5); C7's scale share and C8's fill blanks are read off the zone's builder (its lines' scales, level
design's fill sections) when the dressed zone is judged.

## Debris, clutter and decals

**D1. Debris is a 3D kit, assembled into piles with real height; a mass build is a mound on a contact-fade base.**
Rubble, bricks, planks, bones and sacks are small meshes from one shared atlas, piled and partly sunk into the floor;
scatter is its own asset class (GGG's Manson builds scatter separately from terrain tiles in his Red Vale work, and
his Canopy Hideout structures are built from stick clutter). Rubble *fields* and mass builds that don't block are
**mound meshes drawn into the ground with a contact fade, with real pieces stuck in** (D9), as PoE2's are: Red Vale's
`rustpile` is a 4.4–5.5 m, 0.5–0.6 m tall mound under `ParallaxUvSpaceContactFade`, swords stuck in it, walked over
(the dressing survey §4.5). The fade is what matters: a height-only contact fade "gets us 90% there for 10% of the
cost" (GGG's lead engine programmer Alexander Sannikov, ExileCon 2026); PoE2's materials use a contact fade alone 279
times to 98 with parallax, and its ground never parallaxes (technical art's study,
`Docs/Studio/tech/technique_sheet_poe2_ground_parallax.md`). Which surfaces get parallax as well as the fade is
technical art's decision; a debris layer of the ground is scatter (D7), not a parallax ground.
*Check:* debris-kit pieces are in the kit list's debris-kit section; mass builds are mound meshes with a contact-fade
material, not hundreds of loose meshes and not a parallax ground layer.

**D2. Relief cards only for things a few centimetres tall.** At 48.7° the camera sees the sides of objects: a 15 cm pile
shows a ≈9 px side band at 1080p, 7 px at min spec (its side projects at ≈0.67 × its height at the player:
`metrics.md`'s camera worksheet; ≈8 px at the 57° camera used before 17 Nov 2026, so the rule holds with more margin).
Paper, coins, leaves, rags and flat planks may be cards or decals; anything taller is a mesh. Make clutter references
at the game angle as well as top-down (the image generation skill's `clutter-reference` recipe). The rule is our own
reasoning from the camera.
*Check:* no card in the kit stands for an object taller than 5 cm.

**D3. Debris and story items are never baked into floor tiles.** The same tile would repeat the same pile everywhere
(the repetition problem GGG's environment artist Blake described in 2017). Tiles stay clean; ground layers, decals and
the dressing give each placement its own look.
*Check:* tile meshes carry no debris geometry; the kit list lists debris separately.

**D4. Decals have soft edges, never a hard line, and come in families.** Stains, cracks, streaks, grime, moss, mud,
scorch, footprints and wear: projected with soft edges and matched to the ground's value range, so the fade is
invisible (GGG's contact decals never "sharply appear": Sannikov, ExileCon 2023). Ground every prop with a contact
decal or a ground-blend band (our own rule, carried from the game's earlier art rules and supported by Sannikov's
2019 renderer talk: shadows show contact). One atlas and one instanced material per decal family (Unity's own advice
in its URP decal documentation). Rut decals follow traffic and curve through junctions (Blizzard's Mahreen Fatima, GDC
2024). Random decals by ground type are a light layer (D8); most stains live in the ground's own texture and in decal
meshes placed by hand beside their cause, as PoE2's blood, rust and dirt do (the dressing survey §2.4). PoE2 draws
every decal as a lit mesh on the surface, never a projector, and so do we (the technical-art skill's `decals.md`
§10).
*Check:* no straight decal edge visible in game-camera captures; decal families are in the kit list.

**D5. Blood is decals or a blended floor layer, dark, with a cause.** Big splats, smears and drag marks, drips, densest
at the event's centre and thinning outward, following floor grooves; dark crimson, p95 luma ≤ ≈35 under the zone's light
(the director's note on his screenshot 0025, and what his screenshots show). Large pools may be a placed liquid piece
(Manson's portfolio listing for the Pantheon names "blood pools"; the saved page lacks that text) or a splat channel in
the floor shader. Never baked into a tile variant (D3). Never a stain with no cause nearby.
*Check:* every blood decal cluster sits beside its cause (altar, body, weapon); `readability.md` V5.

**D6. Zone-themed carcasses are story props; human and humanoid bodies wait for their models.** The shipped Ogham
Farmlands has herds of posed dead livestock: about 8 cows in one pen, about 12 sheep and 5 lambs in two, with ≥4 coats
and ≥4–5 poses each, beside broken troughs, rotting feed, flies and wet mud (counted in Manson's Ogham Farmlands
images). Carcasses come in herds with their cause beside them, ≥3 poses visible in one screen. Human and humanoid
bodies will come from the game's own modelled characters and humanoid monsters, placed only once those models exist;
designing them belongs to the character and monster designer, not environment art (the game's director's decision).
Until then environment art places none and states what the zone needs (which bodies, where, in what poses) for that
craft; monsters and corpses dressed to the place are the same need (the director's note on his screenshot 0031).
*Check:* each carcass cluster has ≥3 poses and one "what happened" prop.

**D7. Scatter belongs to a ground material, in patterns.** Each ground type names its main materials with weights,
and may add an overlay at a coverage; a material names its scatter patterns; a pattern is one scatter family's builds
at a count a tile, with a turn and a scale (PoE2's `.mtd` → `.dlp`; the dressing survey §2.1–§2.2). The corner pick
gives each tile corner a material of its ground type's mix, and **the picked material's own `.dlp` list is used for
the corner** (part 17 §0, §7; the generator's pass 35 step 8). The `.mtd` and the `.dlp` files are technical art's
(`Docs/Reference/PoE2/zone-generation-design.md` §3.2), and the scatter is grown by technical art's `GroundScatter`
while the area is shown, as PoE2's client grows it (its function at 0x142ae2e90; the technical-art skill's
`scatter.md` §4). A pattern's meshes are environment art's scatter builds. A pattern the look needs is technical
art's to write; environment art states it with PoE2's numbers below. The ground texture keeps the stains, the pieces
are 3D (D1). How the client grows it (read from the client's code: the dressing survey §2.11; part 17 §8, part 23 §4;
copied into this rule by the director's decision):
- **Where:** a 3 x 3-tile block lays a mesh's count (round(number × 9) a block: pieces a tile) in rounds, a rejected
  try not made up; a tile the material covers at all four corners carries it whole, one none of whose corners it covers
  none, and on a partly covered tile a piece is kept where the material's blend weight is at least 0.15, whether it is the
  strongest material there or not.
- **The walk test:** one cell, the piece's own: refused where it is blocked on the walk layer (on the projectile layer
  with `AllowOnBlocking`), has no tile, or the tile's doodad mask is set; water is not read (part 23 §4.2; the dressing
  survey §2.11).
- **Builds, turn and scale** (C1, C3): 3–15 builds a family, 6 by default, the most-placed at most 39% of the
  placements. A piece's yaw is `BasisAngleOffset` − pi / 4 ± `MaxRotationZ` (radians from +x toward +y, the heading's
  frame), tilts ± `MaxRotationX` and `MaxRotationY`, each whole degrees kept 0–180, so debris's 360 is a free turn and
  the plants that face one way turn ±15–45° about their basis. Scale is one even draw within `RandomScale` (inside
  0.5–1.5), × (`MinEdgeScale` + (1 − `MinEdgeScale`) × the weight) where its material covers the ground in part
  (0.7–1 in PoE2's files).
- **The patch** is one repeat of the ground's colour texture, 2 × 2 ground-UV units, 5 m square, measured on captures
  (the dressing survey §2.10); a pattern's fixed spots repeat with it. **Density** (C2): outdoors PoE2's default ground
  carries 0–105 spots a patch; underground almost none: the kin that carry scatter put 9–25 a patch on wet or gritty
  ground only.
- **The path keeps a material with no pattern**, so the walk core stays bare (S6): the core is a ground type of its
  own, as PoE2's paths are, not an exclusion zone (our reading of the files, not a statement in them).
- **The same scatter on both display bundles**, as PoE2 draws it (the director's decision); if Low breaks its budget
  line, Low drops scatter shadows first, then density.

*Check:* each pattern environment art states has numbers inside C1–C3 (spots a patch 9–25 underground, 0–105 on an
outdoor default ground; `MaxRotation` 0–360; `RandomScale` inside 0.5–1.5; `MinEdgeScale` 0.7–1) and names a scatter
family's builds; no pattern on the path's type; technical art's `GroundScatterClientTests` hold the client's growth.

**D8. Random doodads and random decals go by ground type.** A ground type's section lists sets by weight at a
density a tile (PoE2's `doodads.ddt` and `decals.dct`; the dressing survey §2.3–§2.4): **the unit is one 2.5 m tile**,
measured (the client draws both layers over each area's tiles at the density a tile: the dressing survey §2.11). A
screen shows less than the client draws, since its tests drop some (45–90% is shown on open ground: the dressing
survey §2.12). **Random doodads** are single debris pieces (rusted weapons, sticks, bones, shards), mostly on the
default ground, at 0.1–1 a tile (underground 0.1–0.5), 1–7 builds a family, from scatter families' sets only (C4).
**Random decals** are few (1–14 listed in an area, in 10 of 52 areas): small (0.1–0.45 m) or 1–1.6 m (scorch, grunge,
blood), at 0.01–1 a tile (C11); their sizes are world units in the file (10–160). A stain with a cause stays with its
cause (D5): in the room's `.armobj`.
**How the generator draws them**, as the client does (part 17 §2.3, §6.2; the dressing survey §2.11; copied into this
rule by the director's decision):
- **Random doodads** (pass 24, on a saved copy of the generator's stream): candidates at the file's highest density
  over each area's tiles, each at a random cell; per candidate the position x, position y; a chance draw only where a
  gradient cuts it; the walk test (only on a ground type with the `.gt`'s third flag, n3, or a corner with no ground:
  the anchor's walk value must be 5 and no body in reach) and the tile's doodad mask, which draw nothing; the keep draw
  of 1024 (kept with chance its section's density ÷ the highest); the weight draw (the line); **then** the spacing
  circles: dropped where distance² ≤ radius², in cells, to an earlier doodad within its ground type's **clear radius**
  (the head's second number, a section's own overriding it: 0–30) or a copy of the same line's object within the line's
  **spacing** (its first number); then the set's draws, the mirror and the turn: a line's second number is a **fixed
  heading in radians**; without one the turn is one of 512 steps of a full turn and the piece **mirrors on a coin flip**
  (the dressing survey §2.11).
- **Random decals** (pass 35 step 9, both streams): per try a random cell, the section by the ground there, a decal by
  weight, a turn of 512 steps, a size drawn evenly between `min_size` and `max_size`, a coin-flip mirror; an atlas the
  piece catalog lacks places nothing (the decal atlases are technical art's).
- **On both display bundles** both layers are drawn alike, the same pieces at the same density: PoE2's client settings
  hold no doodad, decal or clutter setting (read from the graphics keys of `poe2_production_Config.ini`). What Low may
  change is how a decal is drawn, which is technical art's, never how many.

*Check:* `dress_seed.py --terrain` refuses a random section's density outside 0.1–1 a tile (0.1–0.5 underground), a
clear radius outside 0–30, a line naming no family's set or a set of a family that isn't scatter or has builds outside
1–7, a decal section's density outside 0.01–1, a decal sized outside 10–160 units and more than 14 decals; over each dump
it fails two random doodads of the zone's within a clear radius or a spacing.

**D9. Mounds are walk-over mass builds on a contact-fade base, with no footprint.** PoE2 has two kinds (the dressing
survey's Table 6, §4.5). Walk-over mounds are drawn into the ground with a contact fade and real pieces stuck in: Red
Vale's `rustpile` (4.4–5.5 m, 0.5–0.6 m tall, 2,400–5,600 triangles), the flat `dirtpile` (2.7–5.2 m, 0.1–0.3 m,
100–280 triangles), Ogham's 6.9 × 6.3 × 0.6 m rubble. Solid piles block through a footprint over 44–76% of their box.
Here a walk-over mound is class `"mound"` (3–7 builds, C9), placed in rooms, tiles or fills, its builds drawn by
weight and free to repeat on one screen, as PoE2's mass builds are (S8). A solid pile is a `"prop"` or `"story"` build
with a footprint that stands off the walk (D10). At a ledge or pit rim, where its outline shows against a lower
background, the mound's base mesh carries the shape (the engine-talk evidence below).
*Evidence, which fade* (the dressing survey's Table 6): no pile or mound in that table is on the height fade. Every one
drawn into the ground uses `parallaxuvspacecontactfade`: the walk-over `rustpile`, `dirtpile` (the near-flat ones
too) and `dungpile`, and the Drowned City's and Seepage's `mudpilelarge`, which has a walk hull over 23–35% of its box.
The wet ones, the mud and dung piles, add `specular_wetness_mult`. That graph takes no value from the material
(`SloppyMud02_mcfc.mat`, read from the client); it reads the scene's wetness at the pixel, so a pile is as wet as its
ground. The culverts' silt drifts use both (that fade and the wetness multiplier), by the director's ruling; ours
approximates the pixel read with the floor's mean wetness. That is a ruling on those drifts; no rule here picks the
fade.
*Check:* every mound build in the kit list names its contact-fade material and has no footprint; `dress_seed.py`
refuses a footprint on a mound.

**D10. Only a footprint blocks; debris, scatter and mounds carry none.** A build blocks the walk only through its walk
hull (`Hull` `walk_tri` or `walk_circle`, in cells of 0.109 m), stamped into the walk grid when a static type places it,
and projectiles through its projectile hull (`proj_tri` or `proj_circle`; the dressing survey §2.6–§2.7; part 23 §2).
Which pieces get which hull, and their shape, is `kit.md` K20. A build with a footprint says `"footprint": true` in the
zone's `families.json`, names its collision class in the kit list (`Docs/ArtStandards.md` §1: a tall or a low blocker),
and its `.ao` carries the hull; one without is floor clutter, walked over. Scatter, random doodads, decals and mounds
never carry one. A walk hull stands only where it keeps the room's way through and off every group-8 point, so level
design's walk rules hold without a re-layout. In PoE2 the share of builds with a footprint rises with size: 13% under
0.5 m, 28% at 0.5–1 m, 50% at 1–2 m, 68% at 2–4 m (the dressing survey's Table 5; C10, evidence set beside ours).
*Check:* `dress_seed.py --terrain` refuses a build whose walk hull and footprint disagree and a footprint on a scatter,
mound or decal build; over each dump it fails a hulled build the generator didn't stamp and a group-8 point under a walk
hull; the zone's Core test walks a route from the arrival to the way on over many seeds (`review.md` A1).

### The C-numbers: PoE2's dressing numbers as rules

C1–C11 are PoE2's dressing numbers, measured in the dressing survey and accepted by the game's director as rules
("accept PoE2's dressing numbers as rules"). Each is stated in full in the rule that uses it, and the reading behind
each is in the dressing survey's Table 10:

| Number | What it sets | Stated in |
|---|---|---|
| C1 | builds a scatter family ships, and its most-placed build's share | S8, D7 |
| C2 | scatter spots a patch | D7 |
| C3 | scatter's turn and scale | D7 |
| C4 | random doodads: density a tile, builds a family, scatter families only | D8 |
| C5 | authored pieces at the median screen, by zone kind | S13 |
| C6 | gone: it kept a prop build off a second spot on one screen | S8 |
| C7 | the scale, turn, lean and height of room and fill pieces | S13 |
| C8 | the share of a fill section's weight left blank | S13 |
| C9 | builds a mound family ships | S8, D9 |
| C10 | the share of builds with a footprint, by size | D10 |
| C11 | random decals: how many, their sizes, density a tile | D8 |

`dress_seed.py`'s `POE2_RULES` and `CLASS_BUILDS` check the ones a zone's files can break; the patterns' numbers (C1–C3)
are checked on technical art's `.dlp` files when a pattern is written. C4's and C11's density unit is one 2.5 m tile,
measured from the client; C10's shares by size are set beside ours, never a pass or a fail. Where a spread has no pass
mark in PoE2's files, the survey report's marks stand, by the director's decision: C1's 39%, C7's share, C11's span,
C8's cap outside underground zones.

### Evidence from PoE2's engine (ExileCon 2026, the engine talk, X6)

Evidence for D1–D6, not new rules. The talk is Sannikov's "The Engine of Path of Exile"; technical art's study of it is
`Docs/Studio/research/technical-art/E_exilecon_2026_x6.md`, which has a part for environment art. What any of it
takes in Unity is technical art's (`Docs/Studio/tech/technique_sheet_exilecon_2026.md`), and which of it the game
takes up is the game's director's call; nothing here depends on it.
- **D1, rubble fields: the fade is what matters, not the parallax.** GGG's artists put parallax contact fade "on top of
  every environment" until its cost became a problem; "artists actually care about just the fade part", and a height-only
  contact fade "basically looks mostly the same" (Sannikov; his slide reads "Just fade gets us 90% there for 10% of the
  cost"). This supersedes his 2023 talk's "basically again for free" on cost. The fade needs a height map that
  separates stones from gaps cleanly: the fade reveals the mound stone by stone (seen in the talk's footage), and
  Substance Painter's height export is enough (Sannikov). D1's check (no hard line, not hundreds of meshes) holds
  whichever surfaces technical art gives parallax.
- **D1, where a parallax mound goes:** a parallax surface "does not support edges/silhouettes" (Sannikov's slide; GGG
  fixes it with a second "outer parallax" pass). Seen against a lower background, at a ledge, a pit rim or a wall's
  foot, a height-faded mound's outline stays the smooth base mesh, so there the base mesh carries the shape (our own
  reasoning; `kit.md` K9's silhouettes).
- **D4, cracks and impact marks can be a height, not a decal:** ground cracks authored as a height "have correct normals
  that react to lighting, and they also blend with the ground normals correctly", on two different ground materials
  (Sannikov, and seen in his demonstration). A crack family on any floor can be one height-authored mark rather than a
  decal per material; which technique it is is technical art's.
- **Holes in the floor:** PoE2 cuts a hole into any ground at runtime (the "cutout": stencil, then infinite depth, then
  the inside drawn), so an Abyss pit needs no tile variant "that doesn't have a ground there" (Sannikov). The rim is
  ordinary geometry on the ground (broken paving, an earth lip) and hides the cut edge (seen in the talk's footage).
  For us a pit, shaft or burrow below the floor is a prop with an underground part and a modelled rim; the cut itself
  is technical art's (`kit.md`'s evidence from the same talk).
- **D6 and S5, crowds:** PoE2's seated crowds are "three or maybe five people" updated and the rest drawn as copies on
  the GPU, "huge crowds ... that behave like a particle system", and "you'll see more of this in the new acts"
  (Sannikov). Copies share their parent's pose at the same moment (our reading of "update once"). A crowd is
  characters, so D6 holds: environment art states that a place needs one and never places humanoid figures of its own.

### Evidence from PoE2's files (the campaign survey)

Evidence behind S8, S12–S13 and D1–D10, which were written from it; their numbers are rules, accepted by the game's
director. Read from 52 areas' dressing files (all of Act 1, the culverts' eleven nearest kin, one area of every other
tileset; `Docs/Studio/research/environment-art/K_poe2_dressing_files.md`, its tables in §3). Everything below was read
or counted in the files unless it says otherwise.
- **Five placement methods.** (1) Ground scatter bound to a ground material (`.mtd` → `.dlp`), mostly plants: of 376
  meshes in 61 patterns, 206 are grass, ferns, weeds and crops and 72 mushrooms; median 6 meshes a pattern. (2) Random
  doodads by ground type (`.ddt`), almost only on the default ground, in 26 of 52 areas (Red Vale's 34 rust pieces,
  Clearfell's 47 sticks). (3) Pieces placed by hand in authored rooms (`.arm`): the main method everywhere and the only
  one underground. (4) Weighted fill rooms (`.gft`): bodies, ambushes, dead trees; blank tiles take a median 22% of a
  section's weight in Act 1 (to 47%; Red Vale 28%), so most fill slots get a piece. (5) Dressing fixed on tiles
  (`.tdt` → `.tmd`): the Grim Tangle keeps almost all its dressing there. Random decals by ground type (`.dct`) are a
  light extra layer in 10 of 52 areas (the survey's §4.1).
- **Underground areas carry no scatter.** The Black Chambers, the Machinarium, the Venom Crypts, the Molten Vault,
  Mawdun Mine, Qimah Reservoir, Channel, the Mausoleum and the Tomb have no pattern: everything on their floors is
  placed in rooms or on tiles (§4.1, §4.6).
- **Density per screen, rooms (measured):** median room 5.7 doodads a screen in Act 1 (0.2–16), **16 in the culverts'
  kin** (0.6–31; p90 rooms 30–50), 3 in the other tilesets; doodads per room 4, **27** and 3. Outdoors the floor's load
  is the scatter and the random doodads. The scatter's is measured on captures: Red Vale's default ground about 1,270
  pieces a screen, mostly grass, its sword ground about 150 swords. The random doodads' are per tile, from the client:
  Red Vale's rust weapons 56 a screen as the client draws them, of which the director's still 0017 shows about a third
  and his recorded Ogham Village walk 45–90% on open ground (§2.12, §4.2, Table 9).
- **S8, builds and repeats:** most room families are one-offs (59–67% have one build at the median; the largest
  families 5–44 builds); half of an Act 1 area's rooms hold no build twice, the kin's rooms none. PoE2 **does** repeat a
  build on one screen: at p90 over an area's rooms the most copies of one build in one frame is 5 in Act 1, 8 in the
  kin, more where the pieces are architectural runs or tree lines (the Grelwood 73, Port 31) and least for story
  pieces. A scatter pattern's most-used mesh holds 25% of its spots (p90 39%) (§4.3). For S8: no step of PoE2's keeps a
  build off a second spot on one screen; the fewer repeats of story pieces come from their builds and weights, so S8
  copies that and checks no screen.
- **Scale and turn:** a median 12% of Act 1 room dressing is scaled (5% in the kin), mostly 0.75–1.5; big pieces are
  reused at other sizes (Clearfell's logs to ×5.65). The yaw is free; about 6% are tilted onto the ground; a height
  column sinks or lifts pieces (−3.75 m to +2.87 m at p05–p95 as stored, 29% none). Scatter turns 360° (24 of 61
  patterns) or not at all (14: plants that face one way), and scales by `RandomScale` (1–1.1 to 0.5–1.5) (§2.2, §2.6,
  §4.3).
- **S6 and D1, nothing placed blocks by itself.** Every dressing type (`Doodad`, `DoodadNoBlocking`,
  `Doodad_Distant_N`, `TileUpperDoodad`…) has `blocking = false`; a piece blocks only through a walk footprint
  (`Hull walk_tri`, in subtiles of 0.109 m). By longest side: under 0.5 m 13% have one, 0.5–1 m 28%, 1–2 m 50%,
  2–4 m 68% (§2.6–§2.7, §4.4).
- **D1, mass builds come in two kinds.** Walk-over mounds on a parallax contact-fade base, with **no walk footprint**:
  Red Vale's six `rustpile` (4.4–5.5 m, 0.5–0.6 m tall, 2,400–5,600 triangles, real weapons stuck in), seven
  `dirtpile` (2.7–5.2 m, 0.1–0.3 m tall, 100–280 triangles), Ogham's `rubble08_01` (6.9 × 6.3 × 0.6 m). And solid piles
  that block on 44–76% of their box (rubble, mud piles, the Manor's rubble, wet wood piles), some as light as 99–201
  triangles under a ground-like material (the Drowned City's 6.6–10.6 m mud piles) (§4.5).
- **D4–D5, where decals come from:** random decals are few (1–14 an area; flowers 0.1–0.45 m, scorch, grunge and blood
  1–1.6 m); the blood, rust and dirt seen in play sit in the ground textures and in decal meshes placed by hand in rooms
  (`pbrblooddecals` as doodads). How decals are drawn is technical art's (the technical-art skill's `decals.md`)
  (§2.4).
- **The culverts' kin dress in rooms:** 6–128 families an area (median 71), almost no scatter, few random doodads,
  decals specific to the place (dead eels, snake skins), builds repeated more than outdoors (§4.6; the list of kin
  areas is provisional).

### Evidence from PoE2's client

What PoE2's client (`PathOfExile.exe`, as installed on 14 Nov 2026) does with D7's and D8's numbers, read from its code
by disassembly (`Docs/Studio/research/environment-art/K_poe2_dressing_files.md` §2.11 and Table 10;
`K_scripts/client_dressing.py` beside it, whose 26 checks for these readings each print the instructions a reading rests
on). The four readings below
are in D7 and D8, copied there by the director's decision; D8's unit is measured. Each was read from the code unless
it says otherwise.
- **Every density is per 2.5 m tile.** Random doodads and decals are drawn over each area's tiles at the file's
  highest density, each on a random subtile, and kept with chance (its ground's density ÷ highest); scatter grows
  3 × 3 tiles at a time, each mesh laying round(9 × its number) a chunk. So D8's unit (one tile, 6.25 m²) is PoE2's,
  C4's and C11's numbers stand, and a pattern's number is pieces a tile, which puts one UV unit at one tile without
  the zoom measured on captures. That one UV unit is one tile is deduced from the client and the files together.
- **Scatter at a blend** grows wherever its material's blend weight is at least 0.15, not only where it wins, and
  `MinEdgeScale` scales a piece by that weight. An earlier reading shrank pieces by a step within 0.5 m of the ground's
  edge; that step is gone. **Turns** are ± `MaxRotation` whole degrees (0–180) about `BasisAngleOffset` − 45°: a 360
  stays free, and a plant's 15–45 is twice the arc of the earlier reading, which drew a turn of 0 to N.
- **Random doodads keep apart:** a ground type's clear radius (the `.ddt` head's second number, a section's own) and a
  line's first number (between copies of one object), both in subtiles; a line's second number fixes its turn in
  radians, else the turn is random and the piece mirrored on a coin flip, as random decals are.
- **A room piece's `H` and `h`** are a fixed height in the room's frame (without one the piece sits on the ground),
  not an offset from the ground; S13's sunk and raised pieces read the same on a flat floor (the survey's §2.6,
  §2.11).

## Edges

**E1. The walkable edge reads through the art.** Every edge of a walk rectangle coincides with a visible change:
a value step, a foliage height or density change, a debris strip on the line, a kerb, bank or water edge. Blizzard's
Mahreen Fatima (GDC 2024): Diablo IV's navmesh boundaries are readable from blockout on, and its edges are simplified
to straight runs that follow physical blockers. Overlay the walk rectangles on game-camera captures.
*Check:* a walk overlay per dressed seed (kept with the zone's validation files,
`<zone>/20_env/validation/walk_overlay_<seed>.png`): no edge segment without a visible change.

**E2. Camera-side edges are low.** Walls facing the bottom of the screen are "much shorter" than walls facing the top,
so the character stays visible and far walls can still be tall; the near walls of the Ogham Manor were cut to rail
height (Olofsson, ExileCon 2019, and seen in his talk's footage). Our rule: camera-side edges are 0.8–1.2 m (the
low-blocker class, `Docs/ArtStandards.md` §1), and nothing over 1 m stands south or west of a walk without a fade (the
level-design skill's N9). PoE2's Village breaks this only where lanes run up-screen between full-height huts, so the
player is never behind one (the recorded zone clears); following that is level design's decision, and the occlusion
check must still pass.
*Check:* level design's occlusion check on the dressed scene: feet hidden ≤ 5% (the level-design skill's R3).

**E3. Far-side masses silhouette the play space.** Tall, dense masses at the top of the screen: walls, trunks, root
banks (the recorded zone clears show the Village's 8–10 m castle wall and the forest's trunks; Diablo IV silhouettes
the player space with light and mass, per Blizzard's quarterly update of March 2022). Visible wall tops are dark caps,
not detailed (seen in Olofsson's 2019 talk).
*Check:* captures show a continuous far-side mass on every corridor tile.

**E4. Unreachable space looks plausible, quiet and clearly unreachable.** Daresso's pit spectator area had to look good
without distracting and read as unreachable (GGG's Blake, 2017). Background activity may add life (the Iron Manor
tease, known to us only from a summary of the interview with GGG's Steven). Background sits darker than edges
(`readability.md` V2).
*Check:* in greyscale, the background is the darkest layer; no background prop is brighter than the floor.

**E5. Foreground pieces stand outside the walk by the occlusion distance, or fade.** A camera-side object of height h
hides floor up to 1.50·h behind it at the top of the screen and 0.91·h at the player (`metrics.md`'s camera
worksheet). It stands at least 1.50·h south or west of any walk rectangle, or it fades as PoE2's do: with the roof
fade, a roof-fade object or the see-through cut. There is no occluder fade (`kit.md` K22). Dark foreground silhouettes
at the bottom edge (dead branches, stumps, hanging roots) frame the screen, as in Olofsson's new forest (ExileCon
2019); Diablo IV places foreground without blocking play (Blizzard's quarterly update of March 2022).
*Check:* every foreground piece's distance to the nearest walk is listed against 1.50·h (the art bible's camera-side
section holds the list; `dress_seed.py`'s report does not print it).

**E6. Where buildings meet the ground, no raw 90° corner.** Paths are slightly concave with silt pushed to their
edges; earth and foliage pile at wall bases; foundations sit on dark bedrock that marks non-walkable ground; the ground
is pulled up the wall and foliage tapers down it (Diablo IV's building-terrain sheet, in Sam Gao's GDC 2024 slides).
Each wall family ships a base skirt or berm piece, or the kit shader's ground-blend band covers it (`kit.md`'s
K-rules).
*Check:* every wall–ground line in game-camera captures has a berm, rubble or foliage skirt or a blended band.

**E7. Boss arenas: rubble and retaining walls hold the fight in the centre.** Rock walls and debris around the edge
keep players central; floor planks or slabs follow a deliberate pattern; set pieces are kitbashed from existing kit
(Manson's Ogham Manor arena). The arena carries the boss's story in the zone's densest detail (Dymerski, ExileCon
2019; Blake and Fabian on the Manor's hole, 2025), while the fight stays readable, which is level design's call.
*Check:* arena floor clutter is low and decal-like inside the fight circle; the arena brief lists what it says
about the boss.
