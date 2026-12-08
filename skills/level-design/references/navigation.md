# Navigation: guidance per biome, landmarks, exit readability, camera-side occlusion, edges

The layout **places** cues and states readability **requirements**. The cue's art, its light and the fade systems are
built elsewhere; the layout says where each goes and what it must do, in the level spec's guidance section and in the
asset list. Thresholds in the checks are our own working numbers unless the evidence gives the number.

## Guidance vocabulary

**N1. Each biome gets a guidance vocabulary of two or three cues, one of them loud and continuous.** The loud one
(river, road, wall-line, a trail of light) does the real work; quieter cues (roots, mushrooms, parchments, carcasses)
confirm it once the player knows the rule. The "loud cue plus one or two quiet cues" vocabulary is our reading of this
evidence:
- PoE2's 0.5 added environmental guidance to campaign zones. On screen the loud cues were the river (35–40% of the
  frame), the road, the titan heads and lit checkpoints, while the "glowing" roots showed no visible glow (subtlety
  1–2 of 5).
- Players asked for roads, rivers, torches, caravans and monster tracks instead of smaller zones. GGG's answer for
  campaign zones is the same: "don't necessarily reduce the size … add more things to make people know where to go,
  because I don't want to compromise that first experience" (machine-transcribed from the ExileCon 2026 Q&A).
- Where an interior has no road or river, the loud cue can be light: PoE2 1.0's Cisterns are guided by a chain of
  patterned pools of light from grates overhead, dark between them, the brightest non-effect thing on screen.

Check: the level spec names the vocabulary (loud cue + 1–2 quiet cues) and the graph puts the loud cue's edge type on
every main-route edge.

**A lit cue is a light-only object in the room's doodads, never a marker.** A grate's pool of light, an exit's lamp, a
landmark's glow or a checkpoint's light is an object that carries no mesh, only PoE2's `Lights` block
(`<object>.lights.json`, drawn by `ArpgLight` through the zone's light gather: 256 tiled lights a frame, no cap a
screen; `Docs/Reference/PoE2/rendering/08-lights.md`). It is placed as a doodad of the room or tile it belongs to, so
it turns and mirrors with the room on every seed. The layout says where (the room, the point, what the light marks) in
the asset list's guidance table; the light's values are a lighting matter.

**N2. Structural guarantees beat props.** Make the rule true in the generator ("the river always leads to the exit",
"one branch always goes to the boss"), then label it with props. The principle is ours; the two examples are GGG's:
"if you happen to find the river, you can follow it upstream and it will always lead you to the Red Vale"; "a
guaranteed intersection where one of the ways will always lead to [Balbala] and one to the exit".
Check: the sweep holds the rule on 100% of seeds (e.g. the river edge type runs from the entrance to the exit).

**N3. Water is a directional spine.** A river runs along the main route and flows one consistent way (toward or away
from the exit); crossings and bridges are its fixed chokepoints. The Riverbank's river runs beside about 80% of the
route, crossed only at bridges; Riverbank and Grelwood tiles carry source, sink and join tokens; PoE2 places "a single
unbroken bridge to guarantee traversability" in the graph, others by overlay.
Check: in a water zone, the river edge type's polyline is monotone along the route; each required crossing is an edge
with exactly one crossing tile on it.

**How the layout's water reaches the game** (`Docs/Reference/PoE2/rendering/13-water.md`;
`Docs/Studio/tech/rendering_design/06-water.md` §6.6):
- The water cells a layout marks are traced into the river field's `RiverBank` lines
  (`Game.Core.World.Water.WaterMarkup`, by the client's tracer rules: a point a walk-grid cell, the water on each
  line's left), and PoE2's river solve flows the water between them (`RiverField`, `ZoneFinish` step 4).
- A `WaterPortMarker` (a source where water enters, a sink where it leaves, a radius in metres; placed in the prefab)
  becomes one of the solve's discs (value 1 a source, −1 a sink).
- PoE2's third list, blocking discs that dam the flow inside them (its scripts' `SetWaterBlocking`), is in the bake's
  input (`WaterBakeInput.Blocking`) with nothing placing one yet. A dam or a sluice the layout needs has to be asked
  for as a new feature.
- PoE2's other three line sets, `ShoreShallow`, `ShoreDeep` and `SmallCliffWater`, come from the tiles' edges once
  zone generation's tracer hands them over; until then all of a layout's water is river bank.
- So the spine's one-way flow is set by its ports: a source upstream, a sink at the far end. This is deduced from the
  solve's source term (a channel with no port has no flow to follow), not tested on a built zone.
- The water is drawn opaque (PoE2's bucket 15, depth written, no alpha blend at its edge), so judge how the water
  reads on captures of the built water, not on earlier ones.

**N4. Roads pull players: put the road on the main route, never on a branch.** GGG's lead level designer: "you
introduce a road, someone's bound to follow it immediately. They won't deviate from that path". The Farmlands' road
leads to the exit crossroad.
Check: road edge types appear only on route edges.

**N5. One landmark per zone with a gameplay hook,** visible from far off, near a key beat (a boss, a quest, the exit),
and recognisable from the minimap.
- GGG's Blake: every area needs a hook that justifies it. Titan Valley's heads are "immediately presented ... your
  goal". Torchlight II's landmarks each have a mini-boss. The Level Design Book: landmarks must be relevant to
  navigation, not skyline dressing.
- A vista can carry a goal that is off the map: Act 5's spyglass, from the top of a building in the first zone, shows
  the allied fleet waiting at sea "to remind you what you're fighting for".
- A landmark is found by its shape once it is on screen, not by its glow from beyond the screen's edge. PoE2's
  indirect light and ambient occlusion come only from what is on screen, so an off-screen source lights nothing in
  view; the layout doesn't plan on an off-screen glow. Put the landmark where the route brings it on screen from the
  far side.

Check: one node tagged `landmark` with a hook (boss, quest, event, reward) on the route; the asset list asks for it
taller than its surroundings on the far (north or east) side.

**N6. Exits read from a distance: a lit opening, on the far side of the last room, with a checkpoint beside it.** The
brightest thing on screen is a gameplay object (exit, checkpoint, camp), never decoration.
- GGG made the Jungle Ruins exit clearer from a distance and moved its checkpoint out. Every new PoE2 entrance sits
  next to a checkpoint, waypoint or lamp; the Clearfell gate is lit by warm torches; PoE2's door-glow marks usable
  exits.
- Diablo IV's lighting leads the player (braziers to a door, torches at exits).
- New PoE2 acts are built with markers that tell the next area from a side area from the start (Act 5's estates).
- An exit's form can tell the story of the connection: the Cisterns run under a rampart and come out through a round
  grated hatch in the Plaza's floor, labelled with the area's name.

Check: the exit room has an exit marker on its up-screen or across-screen side and a checkpoint within 12 m; the asset
list asks for the exit's light.

**N7. Trails cross open ground toward the next beat**, one cue per screen or so (about 15–20 m apart), ending at the
target. Use them for a boss or an optional chain, not for the main route (the road or river does that). PoE2 examples:
the cattle-carcass trail to the Crowbell (about one carcass per screen) and the locust trail after a ritual.
Check: trail markers (`cue` in rooms or a `trail` edge type) ≤ 20 m apart and end at the target node.

## Readability under the fixed camera

**N8. The walkable floor reads as different from what isn't walkable, mainly by value (brightness).** Edges read as
edges: cliff lips, rubble lines, water margins, walls. Never a walkable-looking surface that blocks, or the reverse.
GGG's environment artists say walkable ground must read differently from non-walkable, mainly by brightness; Diablo IV
made the navmesh boundary readable, and its floors read as a calm lighter plane against darker, lumpy edges;
Torchlight II: it must be clear what is pathable.
Check: the greybox already shows it (light floor, dark mass); state it as a requirement on the dressing and the
lighting, and check it again once the zone is dressed and lit (`review.md` §3).

**N9. Camera side (south and west) of any walk: low (≤ 1 m), cut away, or a roof that fades. Tall masses go north and
east.** Rhys Abraham: "tiles facing down screen can be tall tiles facing up screen are much shorter". Diablo IV's
fixed camera "allows us to place assets in the foreground without blocking the playable space". The numbers are in
`camera.md` §3. No recorded PoE2 run ever hid the player behind a wall.
**Nothing else clears the camera side.** There are no character silhouettes and no occluder fade: PoE2 has neither
and "relies on the camera, the roof fade and level design" (`Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`
§16.8). PoE2's see-through cut (a material's opt-in) clears only the line to the player, never a monster's. A
camera-side mass that hides a monster or a pack is a layout fault, and this rule owns it.
Check: metric `occluded_feet_share` ≤ 0.05 and the Unity greybox's "feet hidden" ≤ 5% (no fades exist in a greybox);
tiles flag their tall sides, and no tall side stands south or west of a walk cell (`tile-generation.md` G8).

**N10. Walk-in buildings fade their roof when it would hide the player; seen from outside, the roof stays as a
landmark.** The fade is PoE2's (`Docs/Reference/PoE2/rendering/16-fades-and-outlines.md` §16.2–16.4;
`Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md` §8.6). A roof is a piece whose recipe carries
`roofsection`. Each frame the zone casts PoE2's fixed ray from the player's cell toward the camera (its 45° yaw and
48.7° pitch, never the live camera) against the roof sections round it. What a hit fades is the tile set's
**`RoofFadeMode`**: `Island` (the default: the hit roof and the roof tiles joined to it, one building), `Tile` (the
hit tile), `BoundingBox` (the hit section) or `Global` (every roof of the region, the part of the map laid from one
tile set). A roof dissolves in 0.5 s and comes back about 1.5 s after the ray leaves it.

**The placements are the layout's:**
- the tile set's mode and its two distances, `RoofFadeDistanceUpscreen` and `RoofFadeDistanceDownscreen` (grid units
  of 250/23 cm; 5 by default, 0.54 m): extra probes that far up and down the screen from the player;
- **`HideRoof`** ground: in a `Global` region, every roof stays faded while the player stands on a ground type that
  carries the flag, so a whole building opens as the player steps in;
- **forced-fade triggers**: `AddForcedRoofFades(r)` fades every roof tile within r grid units of the caller,
  `AddForcedRoofFade` one object, `DisableRoofFade` and `EnableRoofFade` the zone's, for an event or a door that
  must open a roof; a tile flagged 0x80 or a `no_roof_fade` footprint never fades.

The tile set, its ground types and their flags are in zone generation's formats.

What PoE2 does on screen: Una's Hut dissolves its whole thatch with a stipple in ≈0.2 s when the player reaches the
porch, by an area trigger around the hut, keeping the rafters and walls (camera-side arc ≈1.2–2 m); the roof returns
8–10 m away; huts the player only passes never fade. Una's thatch going whole at the porch reads as HideRoof ground
under the porch in a Global region, or a forced fade at the door; that reading is a deduction from the observed area
and the client's keys.
Check: every walk-in room in the tileset spec names its roof pieces, the tile set's mode and distances, and how the
roof opens (by the ray, by HideRoof floor, or by a forced-fade trigger); camera-side walls ≤ 1.5 m. No zone has had a
roof yet, so the fade's cost in a zone is not measured: capture the first one and judge it (`review.md` §3).

**N11. Tall crops and thick foliage the player can walk into are side space, never route or fight space.** PoE2's
wheat hides player and monsters, with only a faint 3–4 m pale patch around the player and no outline; GGG uses it for
an ambush (the Crop Circle). We copy it: there is no reveal and no silhouette (grass and crops react only by PoE2's
footfall disturbance), so nothing keeps a figure readable inside. Monsters inside are allowed only as a deliberate
ambush that comes out onto open ground. Foliage hiding enemies and ground effects is a PoE2 clarity complaint.
Check: no route cell and no fight room inside a `crop` region.

**N12. The fixed camera never moves, so nothing may depend on it moving.** No layout that only reads with a zoom-out.
The camera never moved, zoomed or turned in any recorded PoE2 run, boss fights included; GGG zooms out only where
terrain supports it.
Check: every greybox shot from the play camera shows the next route direction (the route leaves the screen through
the top or a side, not the bottom).

**N13. Familiar shapes and consistency over realism.** The same visual element always means the same affordance in a
zone and across zones (doors oversized, stashes in the same place, the same light for an exit). GGG's lead level
designer: "it doesn't have to be realistic. It just has to be consistent"; "gameplay over realism 100%"; doors
"extremely wide, extremely tall"; the guild stash "is always on the left in towns. Always." He adds: "Most things are
based off realism, but we ... bend the rules wherever we need to", and Dreadnought's narrow bridges kept realism where
wide ones would look "bizarre".
Check: the level spec has a short consistency sheet: door and opening widths (never under the 5 m core on the route),
bridge widths = corridor widths, the exit cue, the checkpoint look.

**N14. Minimap.** The layout should read on the minimap: roofs, walls and arenas with distinctive outlines. PoE2's
boss arenas often have a distinctive edge shape on the minimap, and hut roofs show on it. PoE2 1.0's Act 5 names its
set pieces on the minimap as sub-areas (the Twilight Watchpost, Wretched Men, The Fallen Sister, The Orphanage,
Obscure Filth, Foul Oubliette), each one set piece with a story and often a rare ("a lot of these sub areas in this
act").
Check: the plain overview image shows the boss arena and landmark as distinct shapes.
