# Materials and ground

Environment art authors **recipes over technical art's graphs** (PoE2's `.mat`: an ordered list of a base graph and
tweak graphs with their parameters, M17; the design is `Docs/Studio/tech/rendering_design/02-materials.md`) and never
writes shaders or graphs: shaders, graphs, renderer features, validators and budgets are technical art's. Where a
surface still draws on a technical-art template that no graph has replaced (the per-corner floor's `SG_GroundCorners`,
the contact fades' templates), environment art sets that template's open values and nothing else. Anything the look
needs that no graph or template does is technical art's to build; this craft states the need with an acceptance test,
a capture or a number (`boundaries.md`).
Texture sizes and densities are in `metrics.md` (texel density and the budgets per asset class). The talks, pages and
notes named as evidence below are listed in `sources.md`.

## The zone's material set

**M1. One named material set per zone, made before the tiles.** GGG's senior material artist Stan Brown made a set per
area: eight ArtStation posts for eight Act 2 areas. Diablo IV's terrain sets and tileables were made per zone by
material artists, with floors per zone and use (Blizzard's quarterly update of March 2022). Modernising the textures
alone "can change the feel of an entire tileset" (Erik Olofsson, GGG's creative director, ExileCon 2019). Build the
set from scans (Megascans surfaces found in the index and fetched at 2K, `kit.md` K17; CC0 scans) and Blender node
graphs (tuned scans or parametric graphs exposing base, colour, wear and relief), graded into the zone's palette
(`readability.md` V1, V3), each material a recipe over technical art's graphs (M17). Size it like GGG's: Stan Brown's
Act 2 sets hold **5–8 distinct base materials per area** (52 across 8 areas), each shown in **stages** (clean, then
sand settled in the low areas, mostly buried, wet, flooded) that blend together within one room in the gameplay shots;
within one set the hue stays inside about 15°, with one or two deliberate accents; several wall materials build
ornamental bands into the tiling texture. All of that is seen on his pages. Typical Act 1 set: main floor, one or two
secondary grounds, their wet, buried or worn stages, wall stone or wood, rock, metal, a water edge. Scanned ground and
real decay are GGG's own method: Olofsson's ExileCon 2019 talk and Alexander Sannikov's 2019 renderer talk both
describe it.
*Check:* the art bible §5 (material set) and the material set board exist before the first kit piece is textured.

**M2. Judge the set in the zone, from the game camera, not on a swatch alone.** Stan Brown shows each material twice
on a displaced cylinder (full colour and a grey relief-only copy, under a warm key and a blue rim) beside the gameplay
shots it set up. Measured on his pages, the swatches render at luma 40–140 while the matching game frames sit at 17–34
indoors and 46–80 outdoors, so the swatch is never the judge. Diablo IV judges materials on a sphere and a plane with
a mannequin in the showcase (Sam Gao's GDC 2024 slides). Board it with
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/material_board.py`
(to be moved into the game repo's Tools/), then judge it in the Unity showcase (`lookdev.md` L7). Scanned material
sits darker and cooler in game than in the photo: grade albedo to the band (seen in Olofsson's 2019 talk). A
material's look must match between its Blender preview and Unity under matched light (Sannikov's 2019 talk, on viewer
parity).
*Check:* board and showcase captures, greyscale copies, value numbers on the board key.

**M3. One main floor per space; secondary grounds blend in; tilesets meet only at reasoned joins or transition
tiles.** A causeway, a hall or a camp uses one main floor with its worn, wet and broken variants; secondary grounds
(mud, silt, moss, gravel) blend in by height (M4). Two floors meet only at a reason (a threshold, step, kerb, drain,
bank) or in a dedicated transition tile (`kit.md` K8); never at a raw tile seam. Material changes are soft, by scatter
density and stone size; hard changes sit where the height changes. That is seen in the director's recorded clears of
the Riverbank and Ogham Village. Diablo IV polishes transitions between terrain materials and builds transition
scenes (Mahreen Fatima's GDC 2024 slides; Blizzard's March 2022 update), and PoE2 combines tilesets for new maps
(GGG's Blake and Fabian, interviewed in 2025).
*Check:* no seam lines up with a tile edge in any game-camera capture; joins listed in the art bible §8 (transition
pieces).

**M4. The ground is mesh ground with world-space UVs and PoE2's ground types laid per corner, height-blended** (the
game's rule EA6, `Docs/ArtStandards.md` §2). Every floor is laid as PoE2 lays its own; copying PoE2's ground whole is
the game's director's call. One material per corner of the 2.5 m grid, picked from the zone's ground types by PoE2's
client's own pick; each cell blends its four corners' materials through at most two masks of the zone's corner mask
atlas, chosen as PoE2's renderer chooses them, and PoE2's height blend; any number of materials in a zone, at most
four in a cell (the technical-art skill's `ground.md` §3, §9 and §10). The zone's ground rules name the types, and the
tiles and rooms carry where each lies, painted on their corners in the zone's dressing data, which is kept in the
zone's environment terrain folder (`<zone>/20_env/terrain/`; M16). There is no splat, no vertex colour, no macro
variation (PoE2's ground graphs have none: the corners are the variety) and no bombing on a type of several materials.

No new floor is laid on the earlier four-layer splat floor. The lines below are what that floor's rule held; each says
whether it still holds on the per-corner floor, so that nobody rebuilds what was dropped.
- World-space XZ UVs on every ground layer, so rotated and flipped tiles never seam (our own reasoning). Still holds.
- Height-blended layers: the layer whose height plus weight is greater wins, so lower material settles into gaps
  first (Andrey Mishkinis, "Advanced Terrain Texture Splatting"). At most 4 layers sampled at runtime, the rest baked
  into the layers (Diablo IV pre-composites terrain blends to save shader cost, per Blizzard's "Peeling Back the
  Varnish"; URP's terrain samples 4 layers per pass). The height blend still holds, as PoE2's; the count is now at
  most four materials in a cell.
- A per-map splat mask written by the seeded ground pass, with vertex colour only for touch-ups (our own reasoning:
  thin ground meshes can't carry vertex-colour edges). Dropped: the per-corner floor has neither.
- Macro variation (a world-space noise of ≈30–60 m on value and smoothness) and anti-tiling against repeats ("no
  tiling in 3 texture lookups", Sannikov's 2019 talk). Macro variation is dropped; anti-tiling is technical art's
  texture bombing, never on a type of several materials.
- Ground blends organically: moss into sand, grass in clumps, soft patch edges (seen in Sannikov's 2023 talk).
- No Unity Terrain: it doesn't follow placed, rotated tiles. Still holds.

*Check:* the zone's floor draws technical art's per-corner ground (`SG_GroundCorners`, `M_Ground_Corners_Template`),
its layer set's layers carry PoE2's keys (M18) and its rules lay their `"types"` in the `.mtd` form; its
`_CornerMasks` is the zone's own atlas, not `T_Ground_CornerMasks_Test` (M16, "The corner atlas"); captures across
rotated and mirrored tiles show no seam.

**M5. Wetness is a modifier on every layer; puddles fill low spots first.** Wet albedo darkens non-linearly (mid
values most, very dark and very bright little); smoothness rises; F0 stays ≈0.04; in puddles the normal flattens
toward the surface normal by depth (Sébastien Lagarde's article on the wet environments of Remember Me; a Polycount
thread on why wet things look darker). On PoE2's ground this is two things (M19): the frame's wetness target, which
the water's second material and wetness volumes write and every ground cell reads (`Engine/specular_wetness_mult`),
and each material's own wet graphs (`Wetness_BlendGround`, `Puddles_BlendGround`). There is no per-layer porosity on a
per-corner floor; that was the splat floor's. Wetness is a cheap state of the same material (Sannikov's 2019 talk),
and the same material serves dry, damp and flooded zones. Lioneye's Watch turned from rainy-dark to sunny-dry mainly
by materials and hue, not exposure (Fabian Seager's ArtStation breakdown; measured on his pairs, average brightness is
equal in 4 of 5 pairs, with wet puddles in the rainy one).
*Check:* every wet ground material names its wet graphs and their keys (M19); a wet/dry pair of captures shows
mid-tones darkening and puddles in joints before tops.

**M6. The route carries a wear and wet mask; the grass threshold drops along the path edges.** Two looks the game's
director has named as favourites, stony wet walkways and worn brown grass along paths, are two blend rules: (a) a wear
and wetness mask from level design's route polyline, with puddles filling by height inside it; (b) along the route
edges the grass layer's height threshold is lowered, so brown soil shows in irregular patches broken by the height
map, never following a tile edge. The mechanism is our own reasoning from the materials research
(`Docs/Studio/research/environment-art/D_materials_ground_terrain.md`). The look is seen in the director's recorded
zone clears (paths drawn by ground, a paler band or wheel ruts that bend with the route, centre bare) and in Patrick
Manson's Ogham Farmlands breakdown (a cobble-in-mud road with puddles and cart ruts).
*Check:* captures along the route show wear following the route's bends, not the tile grid.

On the per-corner floor there is no route mask (the technical-art skill's `ground.md` §4, "A per-corner floor's
properties", and §10, "Not on the per-corner floor"): a route's wear is its corners' paint (the path's ground type and
its worn variants, M16) and what grows on its lines, as PoE2 paints its paths. The mask rules (a) and (b) and "Laying
it" below hold only for a splat floor.

*Laying it* (the splat floor's worn-grass threshold): the ground material names its grass layer and the soil the wear
shows (`GrassLayer`, `WornLayer`; the technical-art skill's `ground.md` §4); left at 0, worn grass shows the set's
first layer. Lay soil under the grass wherever a route crosses it, and tune `GrassThreshold` on the zone's own ground:
one threshold wears grass with soil under it far more than grass painted alone (at 0.5 it changed 76% of the route's
core against 22%, and the path faded out where the paint changed), and at the template's 0.8 soil under the grass
gives a bare road. Those numbers are from our own re-test on the Culverts' grass strip
(`Docs/Act 1 scenes/waterlogged culverts/reviews/technical-art_clips_environment-art_r4.md`). Measure a route's wear
with `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/floor_checks.py`
(to be moved into the game repo's Tools/).

**M7. PoE2's texture slots and their packing.** A recipe's texture names one of PoE2's slots, whose mode decides its
channels. The slots are read from the PoE2 client at build 0.5.5.10, which holds 23 slot names at 0x14122c4d0
(`Docs/Reference/PoE2/rendering/04-materials.md` §4.12; ours, `Docs/Studio/tech/rendering_design/02-materials.md`
§2.3, item (e)):
- `AlbedoTransparency_TEX`: sRGB colour, opacity or coverage in alpha.
- `NormalGlossAO_TEX`: linear, the tangent normal's x and y in R and G, occlusion in B, gloss in A.
- `Metal_TEX` for a metal.
- The ground's two, ColourHeight (colour with height in alpha) and NormalAOGloss (x and y normal, occlusion, gloss),
  which a ground layer's layer set packs from its source maps (technical art's `GroundLayerSetBuilder`, M18). That
  channel layout is our layer set's own. PoE2's graph, read by its wiring and not by the slot names, puts occlusion
  in ColourHeight's alpha and height in NormalAOGloss's z, with gloss in w
  (`Docs/Reference/PoE2/rendering/14-ground-and-grass.md` §14.6); the shader reads our packing as PoE2's, a kept
  difference that is technical art's (its `ground.md` §10). Environment art supplies the source maps either way.

A source map stays ours in any layout the tool reads (the culverts' `T_<surface>_Albedo`, `_Height`, `_Normal`,
`_Mask`); what ships is in the slot's packing. Gloss, never roughness, unless the graph's `UseRoughness` is on. The
slots and their modes were read from the client by technical art (its `material-model.md` MM1).
*Check:* technical art's import validator (`TextureImportRules`: sRGB on colour slots, off on normal and mask slots,
BC7 by slot); every texture parameter of a zone recipe names a slot its graph declares.

**M8. Every ground and rock material ships a real height map and a baked AO.** PoE2's AO drives direct-light
micro-shadows through bent normals, and parallax needs height (Sannikov's 2023 talk, "Rendering Path of Exile 2").
Bake AO from real high-poly or scan detail; never paint it flat. The micro-shadow term that uses it is technical
art's: it is in the kit shader (the technical-art skill's `kit.md`), and on the per-corner floor it is PoE2's
bent-normal contact shadow (its `ground.md` §10).
*Check:* every ground and rock texture set has a height and an AO channel.

**M9. Variant materials for looks; variant models for structure.** Wet, dry, mossy, burnt, colour and wear are recipes
over one texture set (one recipe each, its parameters the variant's; M17). Lioneye's Watch was re-dressed that way
(Seager's breakdown); GGG's job posts for asset roles ask for "versatile assets" (our research note
`Docs/Studio/research/environment-art/D_materials_ground_terrain.md`); many materials on one shader suit the SRP
Batcher (Unity's documentation). Structural states (whole, partly collapsed, collapsed) are model variants (GGG's
environment artist Blake, interviewed in 2017). Author at least two variants per floor type (Diablo IV's floor
variants come in 01/02 pairs: `Docs/Studio/research/environment-art/C_blizzard_d4_env_art.md`). Zone-wide state
changes (burning, corrupted) are global overlays, never duplicated materials per asset (Sannikov's 2019 talk).
*Check:* every kit family lists ≥ 2 material variants; no `_burnt` material duplicated per asset.

**M10. Kit pieces stay clean; growth, grime and waterlines come from shader layers, decals and foliage.** World-up
accumulation (moss, silt, dust), curvature edge wear and cavity grime, a contact-grime and ground-blend band by height
above the floor, a waterline height: all are parameters of the kit template, varied per placement by a world-position
hash, never baked onto the mesh. Diablo IV does it with directional blending and curvature-driven colour and roughness
(Blizzard's "Peeling Back the Varnish"); a press recap of GGG's 2023 rendering talk says "PoE2 slightly blends
background elements into the floor" (`Docs/Studio/research/technical-art/B_poe2_d4_surface_tech.md`); Olofsson's 2019
talk shows overgrowth added per placement.
*Check:* kit textures carry no moss or grime that a shader layer should give; two placements of one piece differ.

**M11. Material parameters live in clamped 0–1 ranges.** So a material can't be pushed into broken values. Sannikov's
2023 talk says so of water parameters; taking it as a general rule is our own reasoning. Technical art's graphs
declare each parameter's range (an `.agraph`'s `min` and `max`, PoE2's uniform lines), as its templates do; never
exceed them by editing a graph.
*Check:* no recipe sets a parameter outside its graph's range, and no template's open value outside the template's.

**M12. Each ground material carries a surface tag** for footsteps and ambience (Olofsson's 2019 talk).
*Check:* every floor material in the set has a surface tag in the board key.

### Evidence from PoE2's engine (ExileCon 2026, "The Engine of Path of Exile")

Evidence for M4, M8 and M10, not new rules. It is from Alexander Sannikov's ExileCon 2026 talk, as studied by
technical art (`Docs/Studio/research/technical-art/E_exilecon_2026_x6.md`). The techniques are technical art's (its
technique sheet, `Docs/Studio/tech/technique_sheet_exilecon_2026.md`).
- **M4, anti-tiling:** PoE2 breaks tiling in the shader by blending neighbouring hexagons, each with a random texture
  offset ("this is a tiled texture, this is untiled texture"), and the same node scrolls each hexagon along a flow map
  for flowing materials (Sannikov, in the talk). GGG packaged it for artists; it extends the texture bombing of his
  2019 talk. It is evidence that PoE2's tileable ground doesn't lean on large unique textures to hide repeats.
  Anti-tiling is technical art's: ours is texture bombing, and hexagon tiling was tried in its place and not kept (the
  technical-art skill's `shaders.md`, "Bombing, not hexagons").
- **M8, height:** a ground or rock material's height serves the contact fade as well as parallax (`dressing.md` D1's
  evidence), and height-authored marks such as cracks light correctly and blend with the ground's own normals on any
  ground material (Sannikov, in the talk). M8's "every ground and rock material ships a real height map" carries more
  weight, not less.
- **M8 and M10, contact shading:** PoE2's GI pass gives "emissive surfaces + ao + indirect lighting" from what is on
  screen, at a 1–2 ms budget, with material AO applied after it (the talk and its slides). Much of PoE2's contact
  shading comes from that pass, not from baked or painted AO (seen in its cascade views). Our GI is PoE2's, ported,
  and runs on the Default bundle only (the technical-art skill's `radiance-cascades.md`); wherever it does not run,
  M8's baked AO and M10's contact-grime band carry that contact shading (our own reasoning).
- **Ice and crystal:** PoE2's are an opaque, cloudy core inside a transparent shell with screen-space distortion
  ("diffusive refraction", Sannikov's words). The finished crystal hides the floor behind it, reads by bright fracture
  planes and a cloudy interior, and casts a full shadow (seen in the talk's footage), as his 2019 talk has it: no
  crisp silhouette reads through ice. An ice or crystal family is authored as solid forms with fracture planes, never
  as see-through glass; the shader is technical art's.

### Evidence from PoE2's files (the campaign survey)

Evidence behind M1, M4–M6 and M16 and the scatter rule `dressing.md` D7: our survey of PoE2's dressing files across
the campaign, from the earlier extract of 0.5.5.8 and the installed client
(`Docs/Studio/research/environment-art/K_poe2_dressing_files.md` §2.1–§2.4). How the ground is drawn is technical
art's.
- **M1 and M4, the ground's layers by ground type.** Each ground type (the default ground, slopes, river banks, trims,
  shallow water…) names 1–9 main materials (median 3) with weights (summing to 100 in a third of groups), and some add
  an overlay of 1–4 materials at a coverage weight (8–75, median 25): puddles on the Riverbank's mud, dirt patches in
  the Hunting Grounds' lawn, bones and bedrock in Journey's End's sand. An area has a median 5–8 ground groups (1–13).
  Seen in the files (the note's §2.1 and Table 1).
- **Scatter belongs to a ground material.** A material line names zero to three scatter patterns; 21% of main ground
  materials carry one, so where that material's blend weight is at least 0.15, its plants or debris grow (Red Vale's
  swords on `G_RVL_CorrodedSoil02`, its grass on `…SoilGrass02`). The ground texture keeps the stains; the pieces are
  3D. Seen in the files (§2.1, §4.1).
- **The scatter's patch is one repeat of the ground's texture.** A pattern's spots lie in [0,1] over 2 × 2 ground-UV
  units, and PoE2's ground graph (`PBRGroundBN`) samples its textures at UV × 0.5: one repeat each. So fixed spots can
  sit on the stains painted for them; a pattern without spots gives a density per UV unit² and the game places the
  pieces. The UV unit's size is an engine uniform (`ground_scalemove_uv`) no file holds; measured from the director's
  Black Chambers clip, **one UV unit is 2.5 m, one tile, and a patch 5 m square** (§2.10; the clip's zoom is inferred,
  not measured). The files are seen, the size measured (§2.2, §2.10).
- **The ground material** (`PBRGroundBN`): colour with height in alpha, normal with AO and gloss (the survey's reading
  of the slot names; M7 gives the graph's own wiring), `NormalLOD_value`, `OcclusionPower`, `Sharpness` (1.6 on Red
  Vale's soil). Seen in the files (§2.1).
- **Random decals by ground type** (`.dct`): a density and per-ground lists of atlas cells with a size (0.1–2 m), in
  10 of 52 areas only. Seen in the files (§2.4, Table 7).
- **What PoE2's client says** (read from the client's code by disassembly, §2.11): a ground group's two counts are its
  "mix" and "sprinkle" (overlay) materials, the number after the weights its "material weight increment", and an
  overlay's two numbers its "sprinkle density" and "sprinkle adjacency" (their use not read). A material's scatter
  grows wherever its blend weight is at least 0.15, not only where it wins, and its patch is the texture's repeat
  (UV × 0.5) with a pattern's number counted per tile, so one UV unit is one tile. M16 and `dressing.md` D7 follow the
  client here.

## Decals

Decal placement rules are in `dressing.md` D4–D5. How a decal draws is technical art's: the ground's decals are PoE2's
decal manager (the technical-art skill's `decals.md` §11), cut from the floor's triangles on the 7.5 m grid, one
bucket an atlas, the same on both bundles. Environment art authors the **atlas files**: a zone's decal families as
PoE2's `.atlas`. The grammar is read from the PoE2 client at build 0.5.5.10, its parser at 0x142b2f9f0 and all 67 of
its atlas files (`Docs/Reference/PoE2/rendering/15-decals.md` §15.2; ours,
`Docs/Studio/tech/rendering_design/07-ground-grass-decals.md` §7.3, item 9):
- line 1, `version 2`;
- line 2, the material, a decal recipe (`"draw": "decal"`: `Materials/DielectricSpecGlossBN` with the atlas's
  `AlbedoTransparency_TEX` and `NormalGlossAO_TEX` in PoE2's packing, M7, then `General/ForceNoZWriteAlphaBlend`, as
  technical art's `R_Example_GroundDecal`);
- line 3, the texture's size;
- an optional `minimum_placement_distance` in world units;
- then cells, `group x y size` (or `w h`) in pixels from the image's top-left. The cells of one name are a group, and
  the group is a family.

A zone's `.dct` lists name the atlas and its groups (zone generation's format). One atlas a texture pair: families
that share a texture share an atlas. The textures stay matched to the ground's value range, BC7, 512² cells (our own
choice, from Unity's URP decal documentation and our materials research). The culverts' is
`Assets/Game/Art/Zones/WaterloggedCulverts/Decals/wc_culverts_decals.atlas`: its silt, mineral and rust stains, made
by `Docs/Act 1 scenes/waterlogged culverts/20_env_test/kit/make_decals.py` and written by
`CulvertsTestSlice.BuildDecalAtlas`.
There is no mesh decal batch and no depth-reading decal quad (the technical-art skill's `decals.md`): nothing is
authored for one.
*Check:* every decal family of the zone is a group of an `.atlas` file whose material is a decal recipe; the atlas
imports with its material (`DecalAtlasImporter`); no decal draws as a box-faded quad.

## Trim sheets

Diablo IV used a trim sheet only once, in the Cathedral of Light, for "Speed and Consistency"; its default was
sculpted modular panels (roof shingles in about six damage variants, plank walls in about four, brick panels, caps,
beams, arch trims) each with its own bake, plus shared tiling materials and baked masks (Sam Gao's GDC 2024 slides).
GGG's Maven platform is one banded trim on rings (Stan Brown's Maven Arena page, where it is also seen). Insomniac's
small team standardised one trim layout for speed and memory (the abstract of Morten Olsen's GDC 2015 talk "The
Ultimate Trim"; only the abstract was read). Blizzard's exterior team alone was 29 people.

**For a solo developer** the answer is the same hybrid the evidence points to, taken as a knowing deviation from
Diablo IV's volume:
1. a small set of hero sculpted or modelled panels per kit family, each in a few damage variants, with its own bake;
2. shared tiling materials with baked masks for every large surface;
3. one trim sheet per kit only for repeating ornament (mouldings, friezes, banding, ring architecture), the case both
   Blizzard and GGG used trims for.

**M13** states it: *a kit family uses tiling materials plus baked masks by default, adds a trim sheet only for
repeating ornament, and keeps unique bakes for hero panels and props.*
*Check:* the zone's kit list names each piece's texture route (tiling + mask, trim, unique).

## One material set for every form source, and weathering by height

This is the modelling method the game's director adopted for the project: whatever a piece's form comes from, it
leaves the conform step (`form-sources.md` FS6) wearing the zone's materials and the zone's weathering.

**M14. Every piece, whatever its form source, wears the zone's material set and the kit's trim sheet, never its
source's texture** (step three of the conform step, `form-sources.md` FS6). A generator's parts, a scan recombined, an
image-to-3D mesh and an SDF join all leave the conform step with only their own baked normal and AO; colour, roughness
and wear come from the zone's material set (tileable PBR graded into the band, M1–M2) through recipes over technical
art's graphs (M17), and repeating ornament from the kit's one trim sheet (M13 holds: tiling plus baked masks by
default, a trim only for ornament, unique bakes for hero panels). Image-to-3D textures carry baked light, and a scan's
colour belongs to somewhere else: that is why mixed sources read as one place.
What our method test on one culvert tile showed about the set (measured, with blind judges:
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md`):
- The method test's set was round 1 of the art bible's (ambientCG CC0: `Bricks094` wall, `Bricks105` floor,
  `Bricks066` dressed stone, `Ground110` grit, `Rust009` iron, `Bark012` roots), graded toward the moods' band in the
  shader; the judges asked for two swaps (the wall brick, the dressed stone), so the set is judged on the tile at the
  game camera, never as swatches (M2).
- **Fallen material keeps its parent's material.** A zoomed brick on the rubble read grey against the vault's red:
  rubble takes the wall's own brick with a per-chunk tint inside the set's hue range (M1's 15°; `form-sources.md`
  FS4).
- A join that reads as a blotch is a value error in its material (the SDF collar needed a darker brick).
- A material's look must match between Blender and Unity under matched light (M2): the zone's Blender look file (the
  culverts' `20_env_test/kit/wc_blender.py`; a zone keeps its own under `<zone>/20_env/kit/`) holds the same set and
  grades as the Unity materials.

*Check:* no conformed piece carries a texture from its source (the conform report's material is a zone key); every
piece's material is a recipe of the zone's set; fallen brick shares its wall's material.

**M15. Weathering by world height and position, the same on every piece, in the kit shader** (step four of the conform
step, `form-sources.md` FS6; it extends M10, and Diablo IV's directional blending is the precedent, per Blizzard's
"Peeling Back the Varnish"). Wet and dark below the zone's water or tide line, damp grime rising from the floor, silt
in the low spots, mineral runs down vertical faces, moss where the zone allows it: one layer group read from world
position, so a wall cell, a scan heap and a Meshy prop standing side by side are wetted, silted and stained to the
same heights. In Blender it is the zone's `WC_Weathering` group (the culverts' `20_env_test/kit/wc_blender.py`, copied
from the method test). In Unity it is technical art's kit shader: the zone waterline is in it, and the rest of the
weathering by world height (the grime band measured from the floor, the mineral runs, the silt and moss bands) is
described in the technical-art skill's `kit.md` §10 as planned, with the triplanar mode for derived pieces
(`shaders.md` SH15). The heights (water line, tide line, grime band) are the zone's, set in its own files from its
story (`lookdev.md` Z3), never in the shared shader.
*Check:* two pieces from different form sources, side by side at the game camera, show the waterline and grime at the
same heights; no piece has weathering baked into a texture.

**M16. A ground type names its main materials by weight, an overlay at a coverage, and the scatter each material
grows.** The zone's ground lists its ground types (the path, the default ground, banks, water edges). Each type has
1–9 main materials (median 3) at weights, and an optional overlay of 1–4 materials at a coverage weight (8–75, median
25: puddles on a mud bank, dirt patches in a lawn), as PoE2's `materials.mtd` does (seen in the campaign survey,
`Docs/Studio/research/environment-art/K_poe2_dressing_files.md` §2.1; an area holds a median 5–8 ground types). Each
material names the scatter patterns that grow where its blend weight is at least 0.15 (`dressing.md` D7; the 0.15 is
read from PoE2's client), and the path's material names none (`dressing.md` S6). The list lives in the zone's ground
rules (technical art's `materials.mtd` once the zone is packed: `Docs/Reference/PoE2/zone-generation-design.md`
§3.2), laid per corner (M4): the rules' `"types"` hold each type's mix materials, weights, increment and sprinkles,
PoE2's `materials.mtd` line for line, and no corner rules.

**Where each type lies is painted on the pieces.** That is the game's director's call ("I want it the poe2 way now"),
and it is how PoE2's tiles do it: they carry a ground type on every corner of their 2.5 m grid, (w + 1) × (h + 1) of
them, and line an edge with its trim on the corners just inside it (seen in the earlier extract's `.tdt` files:
`Docs/Studio/research/level-design/M_poe2_tile_corner_ground.md` §2–§3). On our zone generator, which is built as PoE2's:
- a tile's corner grounds are in its `.tdt` (environment art's paint is one of the `.tdt` bake's three sources:
  `zone-generation-design.md` §3.2, §3.3; `kit.md` K21);
- a room's are in its grid's keys (each slot's key carries its corner grounds:
  `Docs/Reference/PoE2/zone-generation/04-rooms.md` §3);
- the generator turns them with the piece and lays them on the map's one corner grid in PoE2's order
  (`zone-generation/14-tile-map-and-placing.md`, `15-fill-and-border.md`), and the corner pick reads that grid (the
  technical-art skill's `ground.md` §3, §9).

Paint each piece on its own lines: a trim on the corners of a closed side's line (and a corridor tile's outer corners,
where the wall beyond them diagonally stands), a deposit round its cause (silt on the sump and its rim), the walk's
floor between; a doorway's corners are the corridor's, laid after the room. A corner no piece names is typed by the
generator's passes, PoE2's (the spread from laid tiles, a fill tile's grid, the buffer's rim, `impassable_ground`
outside: `zone-generation/15-fill-and-border.md`), never by a table's default; paint every corner of the floor all the
same. The culverts' paint for the earlier generator
(`Docs/Act 1 scenes/waterlogged culverts/20_env_test/dressing/author_dressing.py`'s `ground()`) is the worked record;
the culverts' generated layout stands on the greybox kit's tiles, so its corners are that kit's until the culverts'
own tiles exist.

**The floor's stream:** the corner pick runs at the generator's pass 35 on the generator's own random stream, after
the UniqueMesh draws (`Docs/Reference/PoE2/zone-generation/17-doodads-and-client-finish.md` §6, §7), so the dressing
data carries no `stream` entry for the floor.

A deposit (silt, mud, grit) goes where PoE2 puts its own: into a variant, into the floor's list (Seepage,
`maps/seepage/materials.mtd`), as a sprinkle, or as an edge type of its own along the walls (the Apex of Filth's
trims, `gallows/act3/3_11/materials.mtd`: muck and the floor's tiles at 25 each, increment 32). Its falloff is then a
cell's, 2.5 m, not a texel's. How the blend is drawn (PoE2's height blend 1/(1 + Δh/0.01)) is technical art's.
The game's director asked for the ground to be "EXACTLY what poe2 does"; the file facts are from the campaign survey.
*Check:* the art bible §5 (material set) and the ground rules name the same materials per ground type; every corner
of a dressed layout's floor takes the type its piece paints (the culverts' `CulvertsGroundCornerTests`); the dressing
reads the floor's own corner map (the builder refuses a stale one); the dressing report's ground lines show each
material's area and its scatter.

**Laying a ground type as variants** (PoE2's weighted variants; first laid on the culverts' floor brick). A ground
type's materials of one look are its *variants*: in the ground rules they are simply the type's mix materials with
their weights, PoE2's `materials.mtd` lists, and the floor picks one a corner of the 2.5 m grid and blends each cell
through the zone's corner atlas ("The corner atlas", below). There is no variant option on the splat floor and no
variant mask atlas in a layout of its own (the technical-art skill's `ground.md` §9, "There is no variant floor"), and
a layer set has no `VariantMasks` to set (an old set's line is ignored).
- **How many, and what they are.** PoE2's paved and tiled floors carry two to six, most often three (equal weights,
  30 40 30, or 40 35 25); its two-variant floors most often split 40 60 (seen in the earlier extract of 0.5.5.8,
  `metadata/terrain/**/materials.mtd`, 1,680 ground types; Keth's `G_KethFloor01WithSand` and `_WithSand_2`,
  `gallows/act2/2_4_1`). A floor's variants are one paving's states, never other pavings (`Cobblestone_tc2kcitk`,
  `_mostlywet`, `_halfwet`, `maps/penitentiary`): make the second from the first, its bond moved by whole courses so
  its joints carry on and each brick's face differs, its state changed (silted, wet, worn); the culverts'
  `20_env_test/kit/make_ground_variants.py` is the worked example. A type's variants are its mix materials (the
  culverts' brick and silted brick); no cap counts them.
- **The floor height-blends every material by PoE2's rule, not only the variants** (measured on the culverts' floor):
  the higher layer wins within a hundredth of height (1/(1 + Δh/0.01)) and the blend mixes the rest in proportion.
  Author each layer's floor height in the main floor's distribution (a dry deposit's height ranked onto it), or the
  layer wins or loses by height alone: the culverts' grit, its scan at p50 0.42 under the brick's 0.84, vanished;
  banded over the brick it spread over every margin. A wet deposit may sit lower, so the puddles still fill it.
- **A lone corner shows its masks** (measured on the earlier variant atlas, whose masks were chosen cell by cell): a
  single corner drew four lobes. PoE2's chooser fixes it: each cell's mask crosses its edges at the points its
  neighbours share, so the four cells round a lone corner draw one patch (measured: `corner_masks.py`'s test and the
  culverts' `20_env_test/captures/pg6t/`, `s1_door` below the figure).

*Check:* the ground rules name each type's variants with their weights (the art bible §5); the floor blends through
the zone's corner atlas (its check is below); the dressing report's ground lines show each material's area;
`review.md` A4 still passes.

**The corner atlas** (the technical-art skill's `ground.md` §9; first drawn for the culverts). A per-corner floor
blends through the zone's corner mask atlas (`GroundLayerSet.CornerMasks`), never technical art's test atlas.
- **The layout and the border are PoE2's, fixed** (read from PoE2's client by technical art): 256 × 512, 19 masks in
  cells 12 and 14–31, each keyed by the edge a boundary enters by, the edge it leaves by and a variant per edge; each
  is 1 on the corners its edges enclose and crosses both edges at 0.35, 0.5 or 0.65, a ±0.03 step, so neighbours meet.
  `GroundCornerAtlas.Check` holds the border texels to it; only the inside is art. The other cells are 0.
- **The masks are ours, PoE2's kind.** PoE2's numbers, rules and methods may be copied; its files and assets never.
  Measured from the earlier extract's `art/textures/masks/mask.dds`, numbers only
  (`Docs/Studio/research/environment-art/L_poe2_corner_masks.md`): hard, eroded boundaries, a tenth of a mask soft and
  a sixth of its inside, a contour about twice its chord (a median 105 texel edges), one to four crumbs and islands a
  side, a few masks soft. The script that draws them is
  `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/corner_masks.py`
  (to be moved into the game repo's Tools/): a bowed curve between the crossings pushed by warped fractal noise, three
  of the 19 soft, greys along the boundary. It holds them to the check line for line and its tests to PoE2's medians;
  `--sheet` lays fields of cells by PoE2's chooser and a row of lone corners for review.
- **Wiring** (the culverts' `CulvertsTestSlice`): the builder checks the file with `GroundCornerAtlas.Check`, imports
  it as the test atlas is (one channel, linear, no mips, bilinear, clamped), sets it on the layer set and throws
  unless the floor blends through it. The corner map that the earlier slice's dressing read carries the cell's slot
  materials, its blend1, blend2 and count, and the atlas's bytes; on the generator the scatter is technical art's
  `GroundScatter`, which reads the renderer's masks itself. `-wc-test-corner-atlas` lays the floor through the test
  atlas for a capture beside it.

*Check:* `GroundCornerAtlas.Check` passes on the zone's file; the floor's `_CornerMasks` names it; a capture at the
game camera beside the test atlas's shows the deposits' edges eroded, a lone corner one patch, no cell edge;
`review.md` A4 still passes.

## The material model, the ground's keys and wetness

How environment art authors on the rendering as it is built: the materials, the ground, the decals and the wetness
are PoE2's, read from its client (the design: `Docs/Studio/tech/rendering_design/02-materials.md` §2.6 and
`07-ground-grass-decals.md` §7.6, each "Other skills' files").

**M17. A material is a recipe: an ordered list of graphs with their parameters, never a Material Variant.** PoE2 has
no material inheritance: each of its 206,689 `.mat` files lists a base graph and tweak graphs and sets their
parameters (the PoE2 client at build 0.5.5.10, read whole by technical art: `rendering_design/02-materials.md` §2.2
and §2.3; the technical-art skill's `material-model.md` MM1 to MM3). Ours copies it key for key: `<name>.amat`,
`version` 4, `graphinstances` (each a `parent` graph and its `custom_parameters`), and `roofsection`, `shadertype` and
`"draw"` where a surface needs them. Write a recipe by starting from another (a surface class's template recipe,
technical art's `M_Kit_Stone`, `_Metal` or `_Wood.amat`, or one of the zone's), setting what the surface needs and
appending its tweak graphs (the see-through cut, `General/SeeThroughFade`, last: `kit.md` K22). A zone builder writes
it through `ZoneRecipes` (`Assets/Game/Editor/Zones/ZoneRecipes.cs`: each graph's parameters in its declared order,
the import, and a refusal while the list has no combination), so the text is the same each build. A new list of graphs
is a new combination, which technical art's Build Combinations writes; every zone's count, build time and shader
memory go on technical art's budget sheet. A prefab or scene draws the recipe's material (an `.amat`'s import,
`fileID: 586645097001841572`, type 3), and its bucket and effect order are the merged graphs' (`FrameOrder`); a
builder sets each renderer it makes with `FrameOrder.ApplyToRenderer`. The culverts' kit is the worked example: 15
surface and wall recipes, the two see-through walls, the decal recipe, the two water recipes (`CulvertsTestSlice`),
their values carried over byte for byte from the Material Variants they replaced.
*Check:* every renderer of the zone's prefabs draws a recipe's material (the culverts' `CulvertsRecipeTests`); no kit
Material Variant is left in the zone's folder; the art bible §5's material list names recipes.

**M18. A ground layer carries PoE2's keys, and the zone its ground scale.** Every ground material of PoE2's is
`PBRGroundBN` or its kin (566 of 1,042 are `PBRGroundBN` alone: the PoE2 client at build 0.5.5.10,
`Docs/Reference/PoE2/rendering/14-ground-and-grass.md` §14.8 and `tables/ground-material-parameters.csv`), and a
layer of ours carries the same keys (`GroundLayerSet.Layer`; the technical-art skill's `ground.md` §10):
- `UVTiling`, its repeats over the zone's `ground_scale`: at PoE2's 0.004 one repeat is 5 m, so a 2.5 m repeat is
  `UVTiling` 2 (PoE2's 31 files that set it: 0.4 to 8). Set it on every layer; unset, the floor falls back to 5 / its
  old metres, which is no value of PoE2's.
- `Height_Center` and `Height_Steepness`, `PBRGroundBN`'s SmoothStep over the height. The default (0, 1) makes every
  height above about 0.003 a 1, so the height blend has nothing to settle deposits by and no puddle stands; the
  identity is (0.5, 0). PoE2's 32 files that set the centre run −0.99 to 0.75.
- `HeightBlend` (`PBRGroundBN`'s on, `PBRGroundDielectricBN`'s off), `NormalLOD_value` 0.5, `OcclusionPower` 1,
  `Sharpness` 2 (the Red Vale's soil 1.6), each the graph's default unless a material says otherwise; and the wet
  graphs (M19).
- The zone's `ground_scale` (and `ground_scroll_speedX`, `_Y`, `ground_scroll_height` for a floor that flows) are area
  keys: the area file is lighting's, these values environment art's (`rendering_design/07-ground-grass-decals.md`
  §7.6). Of the 524 PoE2 area files that set `ground_scale`, 478 sit at 0.004
  (`Docs/Reference/PoE2/rendering/14-ground-and-grass.md` §14.6).
- The layer set packs the ground's two textures, ColourHeight and NormalAOGloss, from the layer's source maps (M7);
  the zone's corner atlas stays a one-channel PNG, made R8G8 with a full mip chain at run time (`ground.md` §10).
- The ground rules' types are PoE2's `.mtd` lines (`ground.md` §3, "Material lines"): `material_names` names the
  slices in order, each type's `materials` is one line a material naming the `.dlp` doodad layers it grows
  (`layers`), with its weights, increment and sprinkles. The splat floor's keys and the mask's (`"texel"`, `route_*`,
  `wet_*`, `damp_*`, `standing_*`) are not written: the per-corner floor reads none.

The culverts' are `CulvertsTestSlice.GroundKeys` and `20_env_test/kit/ground_rules.json`: each layer's `UVTiling` its
old repeat, the identity curve on all four (so the deposits settle into the brick's joints by their own heights, as
they were authored), and the rules' lines with no layers yet (the culverts' scatter is the dressing's).
*Check:* every layer of the zone's ground set has its `UVTiling` and its curve; the area keys name the ground scale;
the ground rules' `"types"` are lines, each naming a slice `material_names` has.

**M19. The floor's wet look is its materials' own and the frame's wetness, never a band baked or painted.** PoE2 wets
a ground two ways (the PoE2 client at build 0.5.5.10: `Docs/Reference/PoE2/rendering/14-ground-and-grass.md` §14.9):
- each cell reads the frame's wetness target, which the water's second material and wetness volumes write
  (`Engine/specular_wetness_mult`: albedo × lerp(1, 0.3, …), the normal flattened, the gloss raised, the specular
  faded in the last tenth);
- a material carries its own wet graphs, read from no target: 47 add `Puddles_BlendGround` (puddles where its height
  is low and the ground flat: `Puddles_SmoothStep`, `Puddle_SlopeTolerance` 0.05 to 1, darkening 0.2 to 0.4, gloss
  0.95 to 1, an edge-wetness band) and 20 also `Wetness_BlendGround` (a constant wet look: `Albedo Darkness` and
  `Wetness Amount` 0.75 to 0.85 in the 15 files that set them).

So a wet ground type's materials turn on `Puddles` or `WetBlend` (`GroundLayerSet.Layer`), each key at its graph's
default until the zone has a reason (a puddle needs M18's curve); wet ground at the water is the target's; there is no
damp band, no route wetness and no per-layer porosity on a per-corner floor. Judge it under lighting's review rig (the
lighting skill's RG12): the wet blend darkens a walkable floor, which `readability.md` V2 must survive.
The culverts' wet look is provisional: the game's director has asked that PoE2's sewer ground materials be read one by
one and copied, and it stands only until they are. It has puddles on the two brick floors, the wet blend on the silted
brick and the silt, the grit dry, every key the graph's default; under the review rig the floor's p50 fell 2.5 to 4.9
levels and its split over the edges held at 2.09 or more (the culverts'
`20_env_test/validation/value_band_ykn6/` and `20_env_test/captures/ykn6/`).
*Check:* a wet/dry pair (the target on and off) shows mid-tones darkening and puddles in joints before tops;
`review.md` A4 passes with the wet look on; no ground material sets a wet key outside PoE2's range without a note.
