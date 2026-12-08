# The kit: modules, sockets, states, transitions, theme layers, rotation, form, edges, triangles, parts, LODs

Level design's tileset spec decides footprints, sockets and walk rectangles (`boundaries.md` H1, H4); this file
decides how the art on them is built. Numbers: `metrics.md`. Every piece is recorded in the kit list
(`templates/kit.md`).

Where a rule says a number was measured in PoE2's Act 1 art files, it comes from the earlier extract of 0.5.5.8,
measured in `Docs/Studio/research/environment-art/H_art_files.md`; that note's §11 checks the same sets against the
client at 0.5.5.10, and the rules built on the numbers (K1, K12, `metrics.md` §2–§5) still hold.

## Structure

**K1. Kit pieces are PoE2's tiles on the 2.5 m grid: 3 x 3 tiles the standard, 1 x 1 the second grain, any whole-tile
size for a set piece; runs are whole tiles; no filler pieces.** A tile is 2.5 m (250 world units, 23 cells). Every
outdoor edge is a row of square tiles whose side is 1 or 3, and every ordinary edge of PoE2's 148 outdoor graphs is 3,
so the standard piece is 3 x 3 tiles (7.5 m) on the 2.5 m grid, not a 7.5 m grid. 1 x 1 slots are 30% of the outdoor
areas' non-boss room slots, and the 97 other campaign areas name 3 x 3 tiles 61.8% and 1 x 1 22.5% of the time. A boss
arena or set piece is a bigger tile or a room of 3 x 3 and 1 x 1 slots. All of this is read from the PoE2 client at
0.5.5.10 (`Docs/Reference/PoE2/zone-generation.md` §2 and §5 hold the counts). 1.25 m is used only as the half-tile
offset and as the height step (a storey is 1.25 m at `StoreyHeight` 16). Cut wall art at tile borders, so tiles can be
swapped: every PoE2 Act 1 tile measured is whole 2.5 m cells (`H_art_files.md` §4). A prop that isn't part of a kit is
an object (K21) and ignores the grid.
*Check:* every row of the kit list has a footprint of whole tiles (3 x 3, 1 x 1, or a set piece's size, named), or
names why not; the grey kit's dimension sheet matches.

**K2. Pivots, sockets and edge profiles are shared, so any end meets any other.** Pivot at ground level at a cell
centre (or the cell corner the tile spec names). Every open end of a family sits on a cell border with one profile
(height, thickness, batter) and a few cm of overlap to hide the cut. Families that may meet another tileset share its
edge profile and a compatible material palette, so two tilesets can combine into a new zone: GGG's Blake and Fabian
describe PoE2's endgame maps combining tilesets (their 2025 interview), and the shared profile is ordinary modular-kit
practice.
*Check:* the grey kit laid out in a test scene with every end against every other end, in each allowed rotation, from
the game camera: no gap, no step, no z-fight.

**K3. Every repeating family ships whole, partly collapsed and collapsed states on one footprint; the broken ones are
rarer.** A collapsed wall over a whole corridor looks bad, so GGG makes intact, partially collapsed and collapsed
versions of the same piece, the most distinctive one rarest (GGG's environment artist Blake, in his 2017 forum
interview). Farmlands walls, wagons, carts and huts each show 3–4 states, in the recorded Ogham Farmlands zone clears
and in Patrick Manson's Ogham Farmlands art. The rubble of a collapse is debris-kit dressing placed by story
(`dressing.md` D1, S4), not baked into the piece. A repeating story prop is a family of the story class (2–4 whole
builds with these states: `dressing.md` S8), and its object set (K21) weights its broken states: a set draws by weight
alone, as PoE2's object sets do, so the broken builds hold no more than 25% of its weight.
*Check:* the kit list names all three states per family;
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/dress_seed.py` (to be moved into the game repo's
Tools/) refuses a set whose broken states hold more than 25% of its weight, and its report shows each family's broken
placements on every generated seed.

**K4. Ends, corners, tees and breaches are arms of the standard section.** Junctions are the standard section mitred
or butted, not a new design; ruined states keep the standard foot so they sit on the same ground blend. Patrick
Manson's Ogham Farmlands dry-stone wall shows the set: straight runs, an L-corner, a gateway pillar, broken ends
stepping to rubble, a collapsed gap. Building junctions as arms of one section is ordinary kit practice.
*Check:* each family's row in the kit list's States section has ends, corners and a breach, or says why not.

**K5. A wall that can rotate onto the camera side ships a low variant, or the tile forbids that rotation.** Tiles
rotate and flip (Rhys Abraham of GGG, in his ExileCon 2019 talk on procedural world generation), so a far-side wall
can land on the camera side. Either the family has a camera-side height of 0.8–1.2 m (stump, parapet, cut-down
courses) chosen by socket, or the tile spec forbids the rotation. The height is our own reasoning from the occlusion
numbers in `metrics.md` §1; it agrees with what GGG shows (Erik Olofsson's ExileCon 2019 talk: camera-facing walls are
"much shorter") and with the level-design skill's N9. The Village's tall hut roofs at the bottom of the screen are the
one exception, only beside lanes running up-screen (`dressing.md` E2).
*Check:* `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/game_camera_preview.py` (to be moved into
the game repo's Tools/) at every allowed rotation; the occlusion re-run (`review.md` A3).

On PoE2's grid the low variant is a tile of its own. A tile-list line is entered once for each orientation it allows,
under its turned key (`Docs/Reference/PoE2/zone-generation/14-tile-map-and-placing.md` §5,
`03-master-file-and-lists.md` §3.2). So the full-height wall's line allows the orientations that put its floor
down-screen of it, and the low one's the orientations that put its wall on the camera's side; both carry the same key
and edge types, so the layout never changes. This is our own recommendation, not a copy of PoE2: how PoE2's own tile
lists enter a low camera-side wall has not been read yet, and the rule is provisional until it is. PoE2 fades nothing
else on that side: only roofs and roof-fade objects fade (K22), so the low line is the fix. The greybox draws its
walls low on the camera's side from the walk grid (`GreyboxGeometry`), which is the grey kit's stand-in for it.

Until a zone's tile list carries the low lines, the piece catalog chooses the line when it stands the pieces, from
that greybox: a tile is low where any of its wall cells is low (`TilePieces`; the culverts' kit works this way). The
orientation alone agrees with it on 1,333 of 1,422 culverts wall tiles. The rest are far walls back to back with the
next room's floor, which lies up-screen of them within a tile, so a tile-list line of its own orientations would leave
them tall over that floor. Choosing by the greybox's side is the method in force, by the game's director's call; the
tile-list lines stay provisional.

**K6. Detail on tops and on south- and west-facing faces; delete backs only where nothing can ever see them.** Tops
get the most screen area, about 1.5× a south- or west-facing face at the play camera; north and east faces are never
seen (measured from the game's own camera: `metrics.md` §1). Delete faces that look into solid mass, into the void or
under the ground, and the bottoms of placed architecture. PoE2's Act 1 files do the same: no ground-resting faces on
any tile class; wall backs into the blocked mass not modelled, a black cap on top (`H_art_files.md` §3.7). **Never
delete a face by camera side on a piece that can rotate**: 90% of PoE2's doodads keep both sides (the same files).
Small loose debris stays closed (it is placed at random rotations).
*Check:* the kit list's "Rotations allowed" and "Backs deleted?" agree for every piece; the preview at every allowed
rotation shows no hole.

**K7. A tileset is a neutral base kit plus theme layers toggled per zone.** The same Diablo IV tileset is a burial
site in one dungeon and an empty cave in another, by toggling layers of thematic props (Blizzard's Diablo IV quarterly
update of March 2022). Our theme layers: story props and dressing on sockets, material variants (`materials-ground.md`
M9), decal families (`dressing.md` D4), foliage (`foliage-water.md` F2).
*Check:* the art bible's Theme layers section lists each layer and what it adds; the base kit renders believably with
every layer off.

**K8. Transitions between tilesets or edge types are their own tiles.** Crypt → flooded cave, causeway → bank,
farmland → swamp: designed transition pieces, never two sets butted at a seam. Diablo IV builds tileset transition
scenes (the same quarterly update; Mahreen Fatima's GDC 2024 level-art slides), and Rhys Abraham said mixing PoE
tilesets caused height and lighting problems.
*Check:* every pair of tilesets or edge types that can meet in level design's tileset spec has a row in the art
bible's Transition pieces section.

### Evidence from PoE2's engine (Alexander Sannikov's ExileCon 2026 talk, "The Engine of Path of Exile")

Not new rules. Notes on the talk: `Docs/Studio/research/technical-art/E_exilecon_2026_x6.md` (its T1 and T10).
- **K3, no tile variant for a hole:** PoE2 cuts holes into existing ground at runtime, so content that needs a pit
  under the floor (Abyss) spawns "anywhere in the game ... on top of anything" and tiles carry no variant without
  ground: "otherwise ... we would have to have a separate version of a tile that doesn't have a ground there"
  (Sannikov). The hole's rim is ordinary geometry on the ground and hides the cut (seen in the talk's footage). A pit
  or shaft family here is a rim prop with an underground part, not a floor-tile state, once technical art has a cut
  (`dressing.md`, its evidence from the same talk; level design decides where such content may go).
- **One terrain system:** PoE2's act map is a 3D, walkable area built by the zone generator (Sannikov). Our kit and
  ground would serve a map diorama the same way; nothing to do now.

### Evidence from PoE2's files (the campaign survey of its dressing files)

Evidence behind K19, K20 and `dressing.md` S12, D9 and D10. The survey read the earlier extract of 0.5.5.8 and the
installed client; its note is `Docs/Studio/research/environment-art/K_poe2_dressing_files.md`. The tile and room
formats themselves are level design's.
- **Tiles carry dressing.** A tile (`.tdt`) can name a tile-doodad file (`.tmd`: position, height, yaw, tilt, scale
  per piece), so its dressing travels with it wherever the generator puts it: 595 Act 1 tiles carry 3,030 pieces, and
  the Grim Tangle and Grelwood `1_4a` keep almost all their dressing on tiles (208 tiles, 5 pieces a tile). Rooms
  (`.arm`) carry the rest, placed by hand. Measured (the note's §2.6, §4.1).
- **What blocks is a footprint, not the piece.** No dressing object blocks; a build blocks the walk only through its
  `Hull` `walk_tri` or `walk_circle` (in subtiles of 0.109 m), and projectiles through `proj_tri` or `proj_circle`.
  The share of builds with a walk footprint rises with size: 13% under 0.5 m, 28% at 0.5–1 m, 50% at 1–2 m, 68% at
  2–4 m (the note's Table 5, triangles only; 19%, 41%, 55% and 72% with the circles, from
  `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/poe2_hulls.py` (to be moved into the game repo's
  Tools/)), and more with height (K20's table). Measured (the note's §2.7, Table 5).
- **Scatter meshes are light:** longest side median 1.0 m, height 0.47 m, 184 triangles (p10 24, p90 834), mostly
  alpha-tested with shadows (`forcealphatestwithshadow`), subsurface from albedo, vertex AO and wind (`vertexmuddle`,
  `vertexmuddletree`). Measured (the note's §4.1).
- **Mounds and the contact fade:** of placed builds 2 m and larger, 17% use `parallaxuvspacecontactfade` with
  `effectorderground` and `forcenozwritealphablend` (drawn in the ground's order and blended into it); 1% of those
  under 0.5 m do. 463 builds use it, mounds, rubble fields, boulders, cart tracks and wall bases among them. How it is
  drawn is technical art's (its `contact-fade.md`). Measured (the note's §4.5, Table 6).

## Form

**K9. Shape language first: big masses, then medium forms, then detail in the textures; judge the silhouette in plan
first.** Strong, readable silhouettes (Christian Lichtner on the art of Diablo III). Tops get the most screen area, so
the plan-view silhouette matters most (our own reasoning from `metrics.md` §1).
*Check:* `game_camera_preview.py` two-value renders, plan first: the family reads as what it is in black and white at
game size (84 px figure height at min spec).

**K10. No dead-straight long lines on organic pieces and props; stonework may be straight.** Diablo III avoided
real-world straight lines and right angles (Lichtner). PoE2's stonework is straight (≈60% of its area within 2° of a
world axis) while its organic tiles and props almost never are (< 1–12%), measured in its Act 1 files
(`H_art_files.md` §3.5). So: **props and organic pieces ≤ 15% of their area within 2° of an axis; stonework ≤ 70%**.
These caps are our own, set above PoE2's 75th percentile. Stonework's straightness is broken by block sizes, chips,
lean and sag rather than by bending whole faces. Lay stonework in 3–4 block or slab sizes, no two neighbours alike, no
joint running the full length or height of a wall (the game's director's notes on his PoE2 screenshots of the Vaal
city, 0022–0029: `Docs/Studio/research/environment-art/screenshots/notes.md`). PoE2's crypt wall blocks are 0.5–1 m
inside 2.5 m cells (`H_art_files.md` §4).
*Check:* technical art's validator (axis share per class: the technical-art skill's `tools.md` T1); the game-camera
preview shows no long ruled edge on a prop.

**K11. Every piece takes its shape from a form source, then goes through the one conform step; build pieces from
parts** (ArtStandards §2 EA29; the method in full: `form-sources.md`). Draw each family's breakdown sheet from its
concept first (the kit breakdown sheet, `templates/kit_breakdown_sheet.md`), as Obsidian staged the environments of
Pillars of Eternity II from blockout to completion: its parts, their sizes from the brief and the grey kit, and the
**form source** of each (FS1):
- a **code generator** for everything on the grid (walls, vaults, floors, steps, pipes and junctions, arches, piers,
  gutters, grates, frames and their states; the library is
  `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/kit/` (to be moved into the game repo's Tools/),
  FS2);
- **image-to-3D** (Meshy) for one-off designed and organic pieces (FS3);
- **Megascans as raw material** for rubble and stone, never placed whole (K17, FS4);
- **SDF** for joins and damage (FS5).

Never a shape by eye: there is no one-off Blender script per piece, except for a rare simple prop of no family (FS1).
Then **every piece, whatever its source, goes through the conform step** (FS6): fitted to its grid, sockets and the
brief's part sizes, cut to its budget, slivers stripped, unwrapped to its texel density and rebaked, its source
texture thrown away for the zone's material set and trim sheet, weathered by height in the kit shader, checked at the
game camera beside its concept. Props are assembled from separate, intersecting parts, never stacked single bricks
("Lego"): PoE2's doodads have about 4 parts over 1% of their area (2–13) and 79% have more than one; wall cells have
about 9 (measured in its Act 1 files, `H_art_files.md` §3.3). A generator's parts are those parts. Big sculpted
surfaces (rock, root masses, broken masonry) come from a scan, image-to-3D or SDF as one high mass and are baked onto
a light mesh by the conform step.
*Check:* the breakdown sheet, with each part's form source, exists before the build; every row of the kit list names
its form source in Source and has its conform report beside its `.blend` (FS6); a generator piece's tests pass and its
`problems` list is empty; parts are visible in the preview's two-value render.

**K12. Edges and shading by the min-spec threshold.** Bevel face width **2–3 cm on stonework, 1.5–2 cm on props**:
PoE2's stonework measures 2.7 cm (2.3–3.0) and its hard-surface props 1.9 cm (1.3–2.8) (its Act 1 files,
`H_art_files.md` §3.4). Anything narrower is baked; leave many convex edges hard and wear them in the normal map (PoE2
leaves 1.5–2 m of hard convex edge per m²). Anything under about 8 px (≈11.5 cm at min spec) that doesn't change the
outline is baked (`metrics.md` §2). **Shading by class:** stonework splits normals at creases over ~30° and keeps big
faces flat; organic pieces and props are smooth-shaded across all creases (as PoE2's Act 1 files do, `H_art_files.md`
§3.6).
*Check:* technical art's validator; a close preview shows the bevels as 2+ px at 810p.

## Budgets and tiers

**K13. Triangles, textures and texel density by class (`metrics.md` §5).** Spend triangles on silhouettes and organic
forms, not on flat stonework. Normal map at or above the colour resolution; tiling stonework 128 colour / 256 normal
px/m, props 256 px/m. Every family ships 2–6 material variants on one texture set (contact fade, wet, dust, gloss,
colour), as PoE2's Act 1 materials do (`H_art_files.md` §6.2; `materials-ground.md` M9).
*Check:* the kit list's triangle and texture columns inside the class budget; technical art's validator report
(`review.md` A5).

**K14. Ship LOD0 only: no bundle swaps a LOD.** PoE2 Act 1 ships one LOD on every mesh, because the camera never
changes distance (its Act 1 files, `H_art_files.md` §1.4), and neither of our display bundles drops one (the
technical-art skill's `quality-tiers.md` §1: max LOD 0 on both; `performance.md` P4). A LOD1 is made only where
technical art's budget sheet asks for one for another reason.
*Check:* the kit list's LOD column says LOD0, or names the budget line that asks for more.

## Light sockets

**K15. Lighting defines the socket kinds; environment art names its sockets by kind.** In the game's director's words:
"Lighting defines the kinds and values; environment art names sockets by kind" (the lighting skill's `rig.md` RG5;
ArtStandards §2 EA27). Every light-carrying prop (brazier, lantern, candle cluster, torch bracket) carries an empty
`LightSocket_<kind>` at the flame or the lamp, and the kit list's Light sockets section lists it (`boundaries.md`).
- **The socket is a mount; the light is the object's `Lights` block.** PoE2's placed light is a block in its object's
  file, its position a `bone_name` on the mesh or an offset (the block was read whole from the client at 0.5.5.10:
  `Docs/Reference/PoE2/rendering/08-lights.md` §8.4). Ours is `<object>.lights.json` (`LightsBlock`), whose
  `bone_name` names the socket (`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.6). So the kind
  suffix does not pick a value: it keeps the name lighting's table gives the light, and the block's values (colour,
  radius, style, shadow) are lighting's, written in its files (`<zone>/30_light/lights/<kind>.lights.json`). A
  light-carrying piece ships its socket where the flame hangs and its object names the block; environment art writes
  no light value.
- **The name is a kind in the zone's table** (the lighting spec's §2; before it exists, the list in lighting's targets
  and RG5's studio kinds: `candle, torch, brazier, lantern, opening, glow, beacon, exit`, and a zone's own, which
  names the studio kind it descends from). Write it as the table does. The spawner reads the kind up to a dot or a
  space, whatever its capitals, so Blender's `LightSocket_torch.001` is a torch (the technical-art skill's
  `lights.md`). The test kit's `LightSocket_Flame` is not a kind: lighting's test maps it to the lantern kind by an
  alias, and new pieces never use it. A source the table has no kind for needs a kind from lighting before its socket
  can be named; this craft never invents one.
- **Where it sits comes from the kind's row** (RG5, "what the prop's maker needs"): its height on the prop, its offset
  from the surface behind it, where its forward points (a spot's beam), how many flames make it and its reach. Put it
  where the flame would hang, never on the wall: a light flat on a wall burns it. A candle cluster under five flames
  carries its socket and gets flame and bloom only; five or more share one small light (RG5, RG5a step 3). What a
  socket lights, and how much, is the kind's row, never the piece's.
- **A wall lamp is a bare lamp on an arm, as PoE2's are** (the lighting skill's `rig.md` RG5: "A wall lamp is a bare
  point light, as PoE2's are, and its wall takes its light"). In the earlier extract of 0.5.5.8, all 150 of PoE2's
  torches, lanterns, lamps, sconces, braziers and candles are point lights that cast no shadow, and so are the
  client's at 0.5.5.10, 152 lights in 150 files (read by lighting's `read_lights.py`); its wall torch,
  `metadata/terrain/maps/bastille/doodads/walltorch01_light01.ao`, has no hood. Build it with no hood and no back
  plate, its flame on a bracket arm or on the far side of a pipe, so its `LightSocket_<kind>` sits 1.4 m up and
  **0.40 m off its wall's face**, PoE2's own stand-off, measured to the face, never to the walk's edge (the Culverts'
  test wrote 0.4 m for six rounds while its lamp hung 1.08 m off the face). Size the arm for it: the bracket's back on
  the wall, the flame 0.40 m out from the face. The socket's forward doesn't matter: lighting runs a point light
  there.
  - The numbers are PoE2's, from its client and the extract
    (`Docs/Reference/PoE2/client-checks/rjw2-questions-client-check.md`): its wall torches hang 0.40 m off their
    origin, 0.46 m off the bracket's back and 1.38 m up, and the client gives its placed lights the hard 1/d² falloff
    Unity's lights have, so a Unity light matches its 3 m wall torch's wall at 0.45 to 0.50 m. An earlier stand-off of
    0.75 m made up for a soft core PoE2's placed lights don't have; it is wrong and no longer used.
  - A lamp standing free is a bare point too.
  - There is no hooded lamp: PoE2 doesn't have one. A zone that still wants the hood departs from PoE2 in its own
    lighting spec (RG5), and only then is a hood built, as that row says.
  - Measured: `Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/wall_lamp.md`.
- **The wall behind a wall lamp takes its light, so its material keeps it in the band** (RG5: "Nothing on the lamp
  keeps the wall dark: the wall's material does"). Nothing on the prop shades it, so the wall a lamp hangs on is a lit
  surface held to the value band, no lighter than the floor (ArtStandards §2 EA3; `readability.md` V4). This is how
  PoE2 does it: its torch-lit prison dungeon wall reads a mean linear luminance of 0.046 against its floor's 0.038,
  its walls 1.2 to 2.0 times their floor (the same client check). On the test's placeholder kit, a pale untextured
  wall beside a quarter-grey floor, the square nearest the flame read 73 points beside a 27-point foot, 2.6 to 3.1
  times what a wall of the floor's albedo would, and took the top of the culvert's travel view (`wall_lamp.md` §4).
  Set that wall's albedo against the floor's under the review rig before a lamp hangs on it; its share of the frame's
  top is judged with a fight running (the lighting skill's RD1).
- **A source with no piece at its light is a marker, never a socket** (RG5, RG11). An opening in a vault the camera
  never shows, 7 m over the middle of its pool, can't sit on a wall piece, because the spawner runs a spot from the
  socket along its forward. What you build is its visible cause (the grate, the window, the stair head), and for a
  cookie an orthographic mask of the opening piece rendered along the beam from its Blender source, white where light
  passes, with the piece's metres; lighting makes the cookie from it (RG5).
- **Socketed props stand where the kind's row says** (against which wall, by which feature, never a point on open
  floor), no more of them on one screen than §6 of lighting's targets allows before the cap culls them, and with their
  pools out of a fight's core, since the warm kinds share a telegraph's hue (RG5). The seeded dressing pass keeps to
  all three (`dressing.md` S2).

*Check:* every `LightSocket_<kind>` in the kit list uses a kind in the zone's table (RG5's check); every wall lamp's
row in the kit list's Light sockets section is a bare lamp with its socket 1.4 m up and 0.40 m off its wall's face,
its arm sized for it (RG5); lighting's marker report (on the culverts' test, `place.py markers` in
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/`) shows no prop's light on open floor; every marker the
targets ask for has its visible cause in the kit list.

## Cards and sheets for lighting

**K16. No mist sheets or light-shaft cards to author: PoE2 has neither.** PoE2's fog is a full-screen pass through the
area's `player_environment_ao` weather attachment, and every light lights it, in every bundle (read from the client at
0.5.5.10: `Docs/Reference/PoE2/rendering/11-fog-and-mist.md`; our design:
`Docs/Studio/tech/rendering_design/05-gi-fog.md` §5.6). There are no mist sheets on a noise-mist template and no shaft
cards for the Low bundle: both were earlier methods, and they are gone with the template (`M_Mist_*`) and with Low's
missing haze. Mist is the zone's fog attachment, its values lighting's (the area file); a fog card is an effect, the
vfx skill's (`.pet`, bucket 19). What stays environment art's is the visible cause of a shaft (the grate, the window,
the stair head: K15) and the surfaces the fog lies over. The culverts' `M_WC_Mist` is gone with it.
*Check:* no mist sheet, shaft card or `M_Mist_*` material in a zone's kit or scene.

## Starting material from the library

**K17. Find scan material in the Megascans index first; fetch only what you pick, at the tier the job needs; never
place it as it comes.** The game's rule is `Docs/Assets.md` §1a (starting material, never dropped in); the method is
`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2. Megascans is the raw material for the scan classes:
rubble, fallen masonry, rocks, cliffs, ground and wall surfaces, rotten wood, trunks (the method's §2), and the
material set's scanned surfaces (`materials-ground.md` M1), **and the first place a prop family looks for its builds**
(the game's director: "I have the full quixel megascans to use now"; `form-sources.md` FS9): several scans of one
object are ready-made builds of one family, each reworked through the conform step. Each library build names its
listing id and tier in the kit list.
- **Search** the offline index of all 22,619 listings by what the thing is, before anything is fetched or generated:
  `python -I Tools/assets/megascans.py search "<what it is>" [--type material|3d-model|decal|brush] [--category
  <prefix, e.g. nature-plants/rocks-stones>] [-n N] [--html <page>.html]`. Each hit gives its name, tags, category,
  listing id and whether it is on disk; `--json` adds the sizes per tier and the Fab link; `--html` writes a page of
  thumbnails to pick from by eye (write it to a scratch folder: the thumbnails are Fab's); `--local` lists only what
  is already fetched. The index lives outside the repo, in the library folder's `index/` (`MEGASCANS_ROOT`, else
  `~/Megascans` on Linux; `Tools/README.md`).
- **Pick** a few by the job and its story (the zone logic, Z1–Z3; the breakdown sheet, K11), and write each pick's
  name, listing id and tier where it will be used: the material set board's Source column, the kit list's Source
  column, or the look-development notes (`lookdev/notes.md`) for a candidate.
- **Fetch on demand, never in bulk**: only the listings a piece of work picks (the game's director: "catalogue
  everything and fetch on demand, no bulk download"; the whole library is 393 GB at 2K). Queue them with `python -I
  Tools/assets/megascans.py queue --ids <id,id> --tier <tier> --out <library>/index/queue.json`. Fab gives files only
  to a signed-in account, so the download itself is `Tools/assets/fab_console.js` run in the director's signed-in
  Chrome on fab.com (its header gives the steps); nothing else signs in to that account.
  `python -I Tools/assets/megascans.py ingest <folder>` then puts the downloaded zips under
  `<library>/assets/<type>/<category>/<slug>_<id8>/<tier>/`. As far as this skill records, the download endpoint has
  not been proven with a real download (the claim endpoint has): a fetch that fails is a fault in the tool to be
  fixed, never something to work around.
- **The tier.** The tool names Fab's tiers low, mid, high and raw: a surface's 1K, 2K, 4K and 8K, a 3D model's own
  low, mid, high and raw.
  - **Surfaces (materials, decals, brushes): `mid`, 2K, is the working tier.** What we ship is 512–1024 with 2048 only
    for a hero surface (`metrics.md` §3), so 2K covers every shipped size.
  - **The high tier, 4K, only for a surface spread over a large area or cropped**, where 2K would fall below the texel
    density `metrics.md` §3 asks for.
  - **A 3D model that will be rebaked: `raw`.** Only raw holds the source scan, and the conform step bakes the shipped
    piece from it.
- **Nothing is placed as it comes** (`Docs/Assets.md` §1a). A surface is graded into the zone's value band and becomes
  a recipe over technical art's graphs (`materials-ground.md` M1–M2, M17); a mesh keeps at most its shape and goes
  through the conform step: cut and recombined into our shapes, fitted to the grid and budget, rebaked, its own
  textures thrown away for the zone's material set and weathering (the method's §2).
- **Raw files stay outside git** in the library folder; only the reworked piece is committed. Its `Docs/Assets.md` §5
  row names the listing's name and id, the tier, the Fab link, the Fab Standard License and what was changed (how the
  row is written: `Docs/Assets.md` §2a; the method test's three Megascans rubble rows in §5 are the model). The index
  leaves out the 20 UE-only listings (Megaplants and Unreal's samples); a listing that says "UE-Only Content" on its
  Fab page is never used.

What a scan becomes once fetched (picked by shape and height, recombined to a target silhouette, fallen brick tinted
to its wall, then the conform step) is `form-sources.md` FS4.
*Check:* every library-derived piece or material names its listing id and tier in the kit list or the material set
board, and has its `Docs/Assets.md` row; nothing from the library folder is in git; no source texture is left on a
shipped piece; no surface was fetched above 2K, or a 3D model below raw for a rebake, without the reason written
beside the pick.

## Pieces passed on the asset workbench

**K18. Take a piece the game's director passed on the asset workbench from its folder; commit only what was passed and
chosen; the asset register's row and the prompts go in when a file made from it ships.** The workbench is the
director's tool for taking each asset from a prompt to a passed concept, and a prop or organic piece on through its
input views, the mesh and the conform step to a game-camera render that is passed a second time. In the director's
words: "I would then pass on that asset to its next step to be created, rigged, etc depending on what it was". What
was passed there is the piece this craft picks up: the passed concept and the chosen versions, never another version
from the work folders.

The workbench tool (`workbench.py`, with its settings file `workbench.json` and its prompt templates) is not in the
game repository now, and neither is its store of asset folders (a git-ignored folder,
`Tools/imagegen/work/workbench/<zone>/<asset>/`). What the repository holds is the committed copy of one passed piece,
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/workbench/supply_bundle/`, which shows the folder described below.
The rules here are how a passed piece is taken on; where they name something the tool did, they describe it and give
no command.
- **When a piece is ready.** An asset is ready to take on at the stage **done** (the image-to-3D route: concept
  passed, render passed) or **handed on** (the generator, scans and rigging routes: concept passed, nothing made yet).
  At the stages "making" and "second pass" it is still the director's, and so is one whose render was marked "redo".
- **Read only its folder, in this order.** `handoff.md` first: what the director passed, the second pass and the next
  step for its route. Then `asset.md`: the card (size, fit, class, material, pivot, where it came from in the brief),
  the passed concept and its lineage, every step's versions with the director's notes, and which version of each step
  is the chosen one, with its numbers. `card.json` holds the same as data; `events.jsonl` every action, timed; each
  image's sidecar `.json` its prompt, its inputs with hashes and roles, and its Codex thread.
- **What each file stands for.** The **passed concept** (the image `handoff.md` names) is the piece's concept: it
  replaces the concept sheet of `lookdev.md` L4 for this piece, and its breakdown sheet (K11) is drawn from it. The
  **chosen views** (front, left, back and right, marked chosen in `asset.md`) are its image-to-3D inputs; a re-run of
  the mesh uses them, never new ones made outside the workbench. The **chosen conform** (`conform/conform_vN/`: the
  `.blend`, its baked normal and AO, `spec.json` and the numbers `.json`) is the piece as it stands: triangles against
  its class's budget, texture size, texel density and size in metres, against `metrics.md` §5; the **chosen render**
  is what the director passed. The mesh's numbers `.json` stay with it; the raw GLB never leaves the store and is
  never committed (`Docs/Assets.md` §1a). Where the card records no choice (`card.json`'s `chosen` empty), a step's
  chosen version is its newest finished one, as `asset.md` marks it; follow the render the director passed back
  through its parents to be sure.
- **Check the conform against the card before anything else.** `handoff.md`'s "Check before taking it on" and
  `asset.md`'s "Checks against the card" list where the card's dimensions (its `"dims"`: x wide as the front view
  shows it, y deep, z tall) and settings disagree with the views as drawn and the chosen conform (its `size_m` is x,
  y, z; the fit is on one axis, so the others follow the views). Each one is settled before the piece goes into the
  kit. A size that differs from what the director passed in the render is the director's call. The conform gives one
  material and a baked normal and AO, no colour map: colour and wear come from the zone's recipes over technical art's
  graphs (`materials-ground.md` M17), the piece's parts split by material (timber, iron, cloth, rope…), with grime and
  wet from shader layers and decals (M1–M2, M10). The conform cuts to the top of its class's budget (`metrics.md` §5):
  that number is a cap, not a target; spend triangles on the silhouette (K13) and come in under it where the form
  allows.
- **By route.**
  - Image-to-3D: the conformed piece goes into the zone's kit (a row in the kit list, then the Unity prefab under
    `Assets/Game/Art/Zones/<Zone>/` when the zone's kit is built in Unity). Anything the conform left short (sockets,
    a pivot, the zone's weathering, a budget or texel miss) is fixed on the `.blend` as a new version of the piece,
    never by regenerating what the director passed. When only the conform's settings were wrong (pivot, fit,
    material), the conform is run again with the right settings instead: it remakes nothing the director passed, and
    the card's numbers stay true. The working copy lives at `<zone folder>/20_env/blender/<asset>.blend` (a test
    round's `20_env_test/blender/`), never inside the committed workbench copy, so that copy stays a clean copy of the
    workbench.
  - Generator: build it in the kit's code generator (`scripts/kit/`, `form-sources.md` FS2) from the passed concept,
    then the conform step.
  - Scans: Megascans as raw material cut to the passed concept's silhouette (K17), then the conform step.
  - Rigging: nothing to take on; no rigging pipeline exists yet.
- **Commit only what was passed and chosen.** The committed copy of a piece lives at
  `<zone folder>/20_env/workbench/<asset>/` (a test round's: `20_env_test/workbench/<asset>/`). It holds the card,
  `asset.md`, `handoff.md`, `ledger.md`, `events.jsonl`, the passed concept's lineage with its prompts and sidecars,
  the chosen views with theirs, the mesh's numbers, the chosen conform folder and the chosen render; never the raw
  mesh. It is committed as it comes: its `asset.md` lists every version, but only the passed lineage and the chosen
  versions are copied, and the others stay in the store. The piece's own working `.blend` and Unity files are kept
  apart from it (above).
- **When a file made from it ships**, in the same commit: its row goes into `Docs/Assets.md` §5 (`ledger.md` holds the
  row; §2a says how a derived piece's row is written), with its paths rewritten from the store's to the repo's, and
  the prompts of the passed concept's lineage and of the chosen views are committed with it. The workbench wrote both
  as they would be in the repo: the row with the committed copy's paths, the prompts of the concept and the views
  under `Tools/imagegen/prompts/<zone>/` (`<zone>` being the zone's id in the asset's key, `waterlogged_culverts`),
  the concept's inputs as files, and the Licence column joined to the mesh generator's terms ("Tencent Hunyuan
  Community License" for Hunyuan3D-2mv, "Meshy paid-plan ownership" for Meshy). That prompts folder does not exist in
  the game repo, because no workbench piece has shipped; a committed copy carries its prompts in its own `prompts/`
  folder. What the row still needs written by hand: Used in, the shipped files (the row says the zone), and the hand
  edits made on the `.blend`.
- **Record it** in the kit list's Source column as `workbench <zone>/<asset>`, with the chosen mesh's generator and
  model and the chosen conform's version (`conform_v2`), and the passed concept's id; numbers from the conform's
  `.json`.
- **A card is a family.** A card has `builds` (1 to 6; 1, a family of one, is the default and every old card) and
  `variation`: what may change between the builds and what may not (for the supply bundle: the crate open or shut, the
  sack slumped or upright, the bucket there or gone; never the materials, the era or the size class). Set `builds` by
  the family's class (`dressing.md` S8: the prop class 3–5, the story class 2–4 with its K3 states, the hero class 1);
  a family that repeats can name its states as builds. The director passes the **lead** build first, as for any card;
  the workbench's Grow step then makes builds 2 to N as cards of their own (`<lead>_b<n>`), each an image edit of the
  lead's passed concept, passed or re-rolled side by side with the lead; each passed build runs on its own to a
  render, and the second pass sees every build's render together, a redo of one leaving the others as they are. **Each
  build is passed by the game's director**; a build that has not been passed is not one the dressing may place.
  - **The library first** (the game's director: "if we have multiple megascans medieval barrels, wouldn't we just
    modify them to our needs?"). A family the Megascans index covers never comes to the workbench (`form-sources.md`
    FS9). When the index has fewer fitting scans than the family needs, the reworked scan's game-camera render leads
    the family (the workbench takes it as a lead from a render, with the scan's listing id), and the missing builds
    grow from it by edits, so the generated builds match the scanned ones. That lead is "made outside": no steps of
    its own, no register row from the workbench, no prompts (its `Docs/Assets.md` row is the scan's, K17).
  - **The committed copy and the register row go build by build**: a lead's committed copy is the family's folder with
    one sub-folder per build and a `family.md`, and there is one row per build. Each build is its own row in the kit
    list, Source `workbench <zone>/<lead>_b<n>` (build 1: the lead's own key), and its own entry in the family's
    builds in the zone's `families.json` and its object set (K21; `dressing.md` S8).
  - Cost: each build is its own mesh run, so a family of four costs four of Meshy's generations.
- **The workbench's settings and prompts.** The zone's seed cards are this craft's to write: one card per family, with
  its `builds` and `variation`, transcribed from the zone's brief (§4–§6) and level design's asset list, each naming
  where it came from in `source`, with its dimensions and where they come from (a size the brief and the asset list
  don't give is an estimate, and says so). The list grows as the kit list grows, and never holds an asset the brief
  and the asset list don't have. The prompt templates (a concept, an edit, a masked edit, a front view, a side view,
  and the sibling edit that grows a family) follow the method test's input recipe: front first, then the three other
  views from the front, no scale figure in a view (OpenAI's moderation rejected it). The image generation skill holds
  the recipe for image-to-3D input views, and the templates follow it. The workbench itself is engineering's code. Its
  conform step is the kit library's (`scripts/kit/conform_step.py`, FS6) through the zone's own `conform.py` and look
  file `wc_blender.py` (the Waterlogged Culverts': `Docs/Act 1 scenes/waterlogged culverts/20_env_test/kit/`); its
  mesh generators are the method test's scripts
  (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/scripts/`: `meshy_mv.py`, `hunyuan_mv.py`). A new
  zone gets its own `20_env/kit/conform.py` and look file, copied from the culverts'.

*Check:* every workbench piece in the kit list names its asset key and chosen versions (a family's build: its own key,
`<lead>_b<n>`), and its committed copy is in the zone's `workbench/` folder; every build the zone's `families.json`
lists was passed; nothing taken on was at the stage "making" or "second pass"; no GLB from `mesh/` is in git; every
shipped one has its `Docs/Assets.md` row with the right licence, and its prompts are committed.

## Footprints and hulls

**K19. Every build records its size and its footprint; debris, scatter and mounds have none.** A build blocks the walk
only through a walk footprint the walk sees (PoE2's `Hull` `walk_tri` and `walk_circle`), never through the piece
itself (`dressing.md` D10). The kit list's Collision class column names it (tall, low, none), the zone's
`families.json` marks it `"footprint": true` with its `size_m`, its `.ao` carries the hull (K20), and no footprint
stands on walk space. Scatter, random doodads, decals and mounds have none (`dressing.md` D7–D9). Which pieces get
one, and what shape, is K20.
*Check:* every row in the kit list has a collision class; `dress_seed.py` refuses a footprint on a scatter, mound or
decal build.

**K20. A piece's hulls come from its blocker class: its height first, then its size and what it is.** A build's `.ao`
(K21) carries its hulls in its `Hull` section, PoE2's form: `walk_tri` where it blocks the walk and `proj_tri` where
it stops shots (and `walk_circle`, `proj_circle`), triangles in cells (23 a tile) about its origin in its own frame,
which the generator turns by the piece's heading and mirrors in x before the turn when the piece is flipped
(`Docs/Reference/PoE2/zone-generation/17-doodads-and-client-finish.md` §3.3, `23-object-spawning-and-stamping.md`
§2.6). Its size [x, y, height] at scale 1 is in the zone's `families.json`. An object whose handedness matters has a
type with `flip_lock` (`Positioned`), so a mirrored room never draws it mirrored (`dressing.md` S12). Its class is one
of the three of `Docs/ArtStandards.md` §1, and PoE2's own dressing bears them out. The numbers below are measured: the
4,606 sized builds of the campaign survey, their `Hull` read with every key by `poe2_hulls.py` over the
`metadata/terrain/` folder of the earlier extract of 0.5.5.8, and read again from the client at 0.5.5.10 with every
number the same (placed builds; scatter left out).

| Height (size's third number) | Class | Walk hull | Projectile hull | PoE2's builds with a walk hull [and a projectile hull] |
|---|---|---|---|---|
| under 0.8 m | floor clutter, or a low mass | none on loose clutter (bones, planks, pots, a body, a silt drift); on a long solid mass a body can't step over (a platform, a beam, a fallen column, a heap's solid core) once its longest side is 1 m or more | none | 24% [0.4%]: 9% under 0.5 m long, 23% at 0.5–1 m, 28% at 1–2 m, 34% at 2–4 m |
| 0.8–1.2 m | low blocker | yes from a longest side of 0.5 m; under it only a fixed mass (a post, a bollard, a stump), never a loose object (a bucket, a jar) | none | 78% [0.4%]: 52% under 0.5 m, 66–91% above |
| over 1.2 m | tall blocker | yes from 0.5 m; under it a post or a pole | where PoE2's stop shots (below): on the solid core of a solid mass 2 m or taller; none on an open frame, a loose stack, or a piece under 2 m unless it is a broad solid mass from 1.6 m | 80% [34% of those: 9% at 1.2–1.6 m, 24% at 1.6–2 m, 48% from 2 m]: 41% under 0.5 m, 75–85% above |

- **The walk hull traces the piece where it meets the floor:** overhangs, canopies and leaning tops left out, gaps a
  body can't use filled, simplified to 2–8 triangles (a round base an octagon: PoE2 also writes `walk_circle`, level
  design's format takes triangles). In PoE2 a small piece's hull reaches past its mesh to whole cells of the walk grid
  (0.109 m) and a large one's stays inside its box: area over the mesh's box, median (p10–p90), 1.88 (0.91–3.18) under
  0.5 m, 1.28 (0.61–2.10) at 0.5–1 m, 1.04 (0.50–1.69) at 1–2 m, 0.84 (0.19–1.46) at 2–4 m, 0.55 (0.11–1.10) from 4 m.
  A hull outside its size's band is reported, not refused: piles and mounds (44–76%: Table 6 of
  `K_poe2_dressing_files.md`) and long leaning pieces sit low in it.
- **Which tall pieces stop shots follows PoE2's.** The game's director ruled: "Follow PoE2, that rule predates our
  studio skills and should be removed". The earlier rule that every tall blocker blocks projectiles is gone
  (`Docs/ArtStandards.md` §1 now says tall blockers stop projectiles only where PoE2's do). PoE2 gives a projectile
  hull to 485 of its 1,432 walk-hulled builds over 1.2 m, 34% (an earlier count of 493 included 8 tall builds that
  have no walk hull), and the height decides first: 34 of 386 at 1.2–1.6 m (9%), 53 of 225 at 1.6–2 m (24%),
  398 of 821 from 2 m (48%). From 2 m, what it is decides (from the build's name): columns, statues, walls and tombs
  62 of 82 (76%), carts and wagons 24 of 31 (77%), trees and roots 55 of 75 (73%), shelves and cabinets 16 of 23
  (70%), tents 7 of 9, piles and rubble 26 of 38 (68%), rocks 10 of 18 (56%); container stacks 16 of 40 (40%); open
  frames (tables, benches, scaffolds, fences, racks, stalls, canopies, arches) 11 of 92 (12%). Under 2 m even the
  solid kinds mostly let shots through (columns, statues and walls 3 of 38, trees 0 of 11); the few that stop them are
  broad solid masses (loaded carts, barrel-and-crate blocks, log packs, by name). So a tall piece gets a projectile
  hull when it stands 2 m or more and is a solid mass a shot would strike (a column, a statue, a wall piece, a tree's
  trunk, a cart or wagon, a shelf, a tent, a heap's core, a boulder), and from 1.6 m when it is a broad solid mass a
  body can't see past (a loaded cart, a block of stacked barrels); none on an open frame at any height, a stack of
  loose containers, or anything else under 2 m. These counts are measured (`poe2_hulls.py`'s tall table over the
  extract's `metadata/terrain/` `.ao` files and the survey's `builds.csv`; the client's at 0.5.5.10 give the same
  table). The files don't say why a piece stops shots, and an earlier reading that a tree lets a shot through holds
  only under 2 m.
- **The projectile hull is the solid core a shot would strike:** a column's shaft, a statue's body, a trunk, a cart's
  bed; in PoE2 a fifth of the walk hull's area at the median (p10 0.07, p90 0.56). It stays inside the walk hull (our
  own reasoning: a shot stopped where a body walks through reads as a bug), and a piece with one always has a walk
  hull (PoE2: 10 builds of 4,606 break that).
- **What it is confirms the class** (PoE2's builds by name, a walk hull on): furniture 94%, structures (columns,
  statues, fences, doors) 81%, rocks 73%, containers 66%, piles 55%, bones and bodies 38%, wood 38%, metal 32%, plants
  30%. Heavy and fixed things block, loose things don't; the height still decides the class.
- **The layer agrees:** PoE2's rooms 58%, fill rooms 66% and tiles 53% of builds carry a walk hull, its random doodads
  6% and its scatter none, as `dressing.md` D10 has it: the seeded dressing's own layers carry none here.
- Every build of an object's families shares its class, so the generator's walk and the builder's colliders block the
  same pieces (`dressing.md` D10).

*Check:* `dress_seed.py` refuses a build whose walk hull and footprint disagree, a projectile hull on a build 1.2 m
tall or lower and one without a walk hull, and a generation where a hulled build was not stamped into the walk grid or
a group-8 point stands under a walk hull; a tall walk-hulled build without a projectile hull is not refused (which
tall pieces stop shots is what they are, which the files don't record), and each one's projectile hull is checked by
eye against the list above.

## On PoE2's grid and in PoE2's kinds

**K21. A tile is found by its exact key and varies by its key's bucket; a room is an `.arm` grid of tiles; a prop is
an object, a family an object set.** The zone generator is PoE2's (`Game.Core.World.Terrain`; our design:
`Docs/Reference/PoE2/zone-generation-design.md` §3.3, §5.5), so the kit is made in its kinds:
- **Tiles (`.tdt`).** The generator finds a tile by its **exact key** (its size; each side's edge type and both
  positions of it; each corner's ground and height), retries once with the heights of n1-less corners zeroed, then
  draws a tile by weight from the key's **bucket** {tile, orientation, weight}; a tile-list line is entered once for
  each orientation it allows, under its turned key; no tiler fits corners (`Docs/Reference/PoE2/zone-generation.md`
  §2; its parts `zone-generation/14-tile-map-and-placing.md` §5 and `03-master-file-and-lists.md` §3.2; 81% of the
  campaign's keys have one tile). So a kit piece's variety is more tiles under the same key, never a new key, and a
  piece is built for every key the zone's rooms and fill lay. Which keys those are is the tile store's: level design's
  tile list and rooms name them, and `terrain lay --dump` lists the laid slots. On the culverts' test zone today they
  are the greybox kit's: five 1 x 1 kinds (solid, floor, a straight wall, an outer corner, an inner corner) and the
  3 x 3 floor, each in some orientation (`GreyboxKit`), so the culverts' first kit is those six pieces and their low
  camera-side lines (K5); a bigger piece covers a room's `n` slots under its low corner, as PoE2's 3 x 3 floor does
  (`zone-generation/04-rooms.md` §3).
- **What a `.tdt` holds and who writes it.** Level design's edges and the key's sources; **environment art's painted
  corner grounds** (`materials-ground.md` M16: one of the `.tdt` bake's three sources, the design's §3.2); and the
  walk and projectile planes and the doodad mask, baked by technical art's `TilePlaneBake` from the piece's colliders
  (the kit's import step: its validator refuses an `arpg-tile-WxH` prefab without planes; the technical-art skill's
  `kit.md` §11). A piece's mesh is named by the `.tdt`'s `.tgt` list as our prefab id (the design's §3.4).
- **Rooms (`.arm`).** A room is level design's grid of tile keys and points; its objects, links and decals sections
  are **environment art's `.armobj`** beside it, spliced in by the pack builder (`RoomSplice`): objects at whole cells
  from the room's low corner, headings in radians from +x toward +y, a type and an `.ao` each
  (`zone-generation/04-rooms.md` §6, `17-doodads-and-client-finish.md` §3).
- **Objects (`.ao`, `.ot`).** One `.ao` a build: its hulls (K20), its mesh as
  `client { FixedMesh { fixed_mesh = "<our prefab id>" } }` (the design's §3.4; never a PoE2 path); one object set
  (`AOSet`) a family, its builds by weight, the broken ones within 25% (K3), its own turn, scale, flip and offset
  (`random_rotation`, `random_scale_min/max`, `random_translate_radius` in cells; turns in radians:
  `17-doodads-and-client-finish.md` §3.4). A type (`.ot`) of the zone's own only where the client's `MiscObjects`
  doodad types (`Doodad` static and hulled, `DoodadNoBlocking`, `DoodadNoOverlap`, `TileUpperDoodad`) don't serve,
  e.g. a `flip_lock` piece.
- **Every file through the C# writers, never by hand.** A zone's environment-art files are made by a builder in Core
  (the culverts test's: `Game.Core.World.Terrain.Greybox.CulvertsTestDressing`,
  `terrain make-dressing culverts-test`), each through its kind's writer and read back by the strict reader, and a
  Core test holds the committed folder to the builder byte for byte; beside them `families.json` (ours: each family's
  class, set and builds' states, sizes and footprints), which `dress_seed.py` checks.
- **The piece catalog** (the design's §3.4). A zone's ids resolve to Unity assets in one `ZonePieceCatalog`, named by
  the zone's `ZoneTerrainDefinition`: a tile by its `.tgt`'s first id, or by its own path while its tile names none;
  an object by its art's `FixedMesh`; a `.dct`'s atlas by its text, so the generator's pass 35 keeps its decals.
  `ZonePieceBuilder` stands the pieces after generation. The greybox's walls stay as colliders only
  (`ZoneTileBuilder.DrawWalls`), so the NavMesh is still the walk grid's, and no piece collides. A piece is built from
  its tile's walk footprint (`TileShape`; the culverts' generator `CulvertsTileKit`, made by
  `CulvertsTileKitBuilder`), and its baked planes must equal the tile's cell for cell (`boundaries.md` H1: its test).
  A floor tile adds nothing: its ground is the zone's floor, the walk grid's floor mesh, which the ground pass paints.
  A wall's foot carries an apron in the floor's material, and the ground under hulled objects is laid with it. A solid
  tile within a tile of the floor carries the wall's mass; past that it is the void.

*Check:* the zone's environment terrain folder (`<zone>/20_env/terrain/`) is its builder's (the Core test);
`dress_seed.py --terrain` finds no spec problem; the kit has a piece, or a reason, for every key the zone's rooms and
fill lay; the catalog resolves every id the zone names (its EditMode test) and the zone stands every tile on its seeds
(its play test).

## Fades: the roof fade, the see-through cut, and what never fades

**K22. A piece fades only as PoE2's do: a roof with the roof fade, a tall camera-side object with its roof-fade keys,
the rare material with the see-through cut; the camera side's first fix stays a low variant.** PoE2 "relies on the
camera, the roof fade and level design" (read from the client at 0.5.5.10:
`Docs/Reference/PoE2/rendering/16-fades-and-outlines.md` §16.1 and §16.8; our design:
`Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md` §8.6; the technical-art skill's `occlusion.md` O1 and
O3). There is no occluder fade, no silhouette behind a wall and no foliage reveal. In the order to reach for:
- **A low camera-side variant** (EA10, K5): a south or west wall at 1 m or under, as PoE2's layouts keep theirs (the
  level-design skill's N9). A camera-side mass that still hides a monster is a fault in the layout, level design's to
  change, never a reason for a fade.
- **A roof is a roof section.** Its recipe carries `"roofsection": true`, which ends its graph list with
  `Engine/roof_fade` (PoE2's tile-material builder appends `roof_fade.fxgraph`): the roof cuts away in a 5 cm world
  grain round the player, in every pass, its shadow included. Which tiles and ground fade (`RoofFadeMode`, its
  distances, forced-fade triggers, `HideRoof` ground) is level design's placement (the level-design skill's
  `navigation.md` N10).
- **A tall camera-side object fades with the roofs** when PoE2's like it do: trees and pillars carry PoE2's type key
  `enable_roof_fade` and a box (316 of PoE2's metadata files:
  `Docs/Studio/research/technical-art/M_poe2_roof_fade_client.md`), ours a `RoofFadeObject` with those keys, and its
  recipes `roofsection` too (a shared material cannot take a per-object graph).
- **The see-through cut is a material's opt-in, default off** (`General/SeeThroughFade`, appended last; 17 of PoE2's
  206,689 materials): a pixel within a cone from the camera to the player and more than 1.5 m nearer the camera is
  discarded, the shadow kept. The kit template has no `_Occluder` any more: a zone's occluder material is the wall's
  recipe with the graph appended. The culverts' `M_WC_WallOccluder` and `M_WC_WallTopOccluder` carry it on the
  greybox's tall camera-side stand-in walls, and only until the kit gives that side its low variants (the game's
  director's call: the cut stays until the kit's low walls stand).
- **A shadow-only lid is a kit piece**: a mesh in PoE2's shadow-only bucket (5, or 6 alpha-tested), drawn into the
  shadow map alone, for the shade a roof the camera never shows would cast (`FrameOrder.ApplyToRenderer` makes its
  renderer ShadowsOnly).

Every one of these is a gameplay matter, and level design may refuse any of them (the technical-art skill's
`occlusion.md` O7; the level-design skill's `review.md` §3).
*Check:* every roof piece's recipe has `roofsection`; every see-through material is listed in the kit list with its
reason; no piece carries an occluder-fade or reveal component; the zone's tall camera-side pieces are low variants,
roof-fade objects or listed as layout faults for level design.
