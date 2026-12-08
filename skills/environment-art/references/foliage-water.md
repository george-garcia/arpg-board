# Foliage and water

Shaders and graphs are technical art's (wind, push, burn, water). Environment art makes the assets and the recipes
over them (`materials-ground.md` M17). Where the look needs a shader, a graph or an import step that does not exist, it
is technical art's to build; this craft states the need with an acceptance test, a capture or a number
(`boundaries.md`).

## Foliage

**F1. One act-wide foliage library.** Trees, crops, weeds and grass are built once per act and reused; a new species
only when a zone's story needs it. General trees made for the Grelwood were used across all of Act 1 (GGG's
environment artist Patrick Manson, in his ArtStation breakdown of the Grelwood). The library is one page for the act
that holds each species' cards, atlases, budgets and states. The game repository has no such page for Act 1 yet.
*Check:* a zone's foliage set in the art bible names only library species, or adds one with its story reason.

**F2. Biomes are composed in three layers, never as a species list:** Base (ground cover), Filler, Accent, each with a
density, split into walkable and non-walkable biomes. This is Blizzard's method for Diablo IV (Sam Gao's GDC 2024
slides on the open world's assets and style); Blizzard composes biomes "like a traditional painting".
*Check:* each biome preset in the library lists exactly those layers with densities.

**F3. Foliage is graded by distance from the walk.** Walkable grass, then bushes at the edge, then trees deeper in;
trees kept back so they rarely need fading (Gao's slides). In PoE2's Riverbank and Village nothing stands between
about 1 m tufts and the trees, and tufts ≤ 0.8 m stay at the walk's sides (seen in the recorded zone clears).
*Check:* no tree trunk inside a walk rectangle or its camera-side band; tufts in the walk ≤ 0.8 m.

**F4. Trees: trunks and the lower canopy carry the detail; crowns stay out of frame.** In the Grelwood and the Red Vale
the camera sees trunks, low leaf clusters and saplings (seen in Manson's ArtStation images of both zones). Main
species ship as a state series from dead to full, 3–5 states (Gao's slides). Crowns get forced spherical normals so
leaves sit close in value (Gao's slides); the import step that forces them is technical art's to build.
*Check:* budgets in `metrics.md` §5 spend triangles on trunks; each main species has its state series.

**F5. Card foliage reads from the play camera's 48.7°.** Grass is single-sided camera-facing planes, cheap enough to
fill the scene (Manson, on the Canopy Hideout). Vertical cards show only 0.48–0.67 of their area and edge-on cards
vanish (`metrics.md` §1), so clumps splay outward and lean back, their faces tipped up toward the camera; the ground
material carries most of the ground-cover read. That is our own reasoning from the camera, not something GGG has said.
**The lean is smaller than at the older 57° camera**, and how far to lean is this craft's call (the game's rule EA22,
`Docs/ArtStandards.md` §2, asks only that clumps lean back for the play camera): a camera-facing card tipped back about
10–15° shows 0.8 of its area at the player, where 57° needed about 20°; more lean flattens the clump into the
ground's plan read, so stop at 15° unless the card's own capture asks for more. The figure is geometry, our own: a
card tipped back by φ shows cos(47.7° − φ) of its area.
*Check:* a game-camera capture of each clump at four rotations reads as a clump, not as lines.

**F6. Grass never repeats visibly.** GGG names visible repetition as grass's failure and breaks it with texture
bombing (Alexander Sannikov, "Evolving Path of Exile's Renderer", ExileCon 2019); in the same talk, grass alone "can
create a nice level". Field grass reads as continuous cover and receives shadows.
*Check:* no repeat pattern across a screen in captures; anti-tiling on grass and ground, which is a shader feature and
technical art's (the technical-art skill's SH6).

**F7. Crops are card atlases in sections, with a performance budget.** Ogham's crops are SpeedTree atlases built as
square sections: tall walkable wheat, scraggly harvest wheat, maize, weeds — "a lot of on screen foliage that had to be
really optimized" (Manson, on the Ogham Farmlands). Ship at least one tall walkable crop, one low scraggly crop, one
tall blocking crop behind fences, and one weed clump. Walk-through crops in lanes stay low: no crop reveals the player,
because PoE2 has no foliage reveal and neither have we (the technical-art skill's `occlusion.md` O5 and O6; the
level-design skill's N11). Tall maize stands behind fences as a hard edge (seen in the recorded zone clears of the Ogham
Farmlands: `Docs/Studio/research/level-design/G_zone_measurements.md` §2.4).
*Check:* each crop has a section asset and its budget; no tall crop stands in a walk.

**F8. One wind direction per zone; foliage moves by vertex shader.** Diablo IV's Scosglen grasses are directional,
bent by offshore wind, and its foliage reacts to characters and skills (Blizzard's March 2022 quarterly update and its
"Peeling Back the Varnish" graphics post). One weather overlay per zone, with one consistent direction, as PoE2 has
(seen in the recorded zone clears: the Riverbank's rain, the Village's smoke and embers).
*Check:* the art bible's foliage set names the wind direction; every foliage recipe uses it.

**F9. Brambles and vines are draped on walls and trunks as decay and blocking mass.** GGG built a tool to paint
brambles onto walls and trees in the Hunting Grounds (Erik Olofsson, "Building the World of Path of Exile (2)",
ExileCon 2019); a thorny mass reads as impassable. Road and grass edges are broken by overgrowth running over the edge
and into joints, never a straight seam (seen in the same talk's footage).
*Check:* curve-based bramble pieces in the library; no straight material seam along a path edge.

**F10. One grass and crop density on every bundle; foliage shadows the same on both.** Grass and crops are drawn at
the same density on both bundles, Low and Default, as PoE2 draws them; a scatter layer's shadow is its material's or
a shadow pattern's (`ShadowDLP`), the same on both. The game's director's ruling is "copy PoE2 for grass and crops
too", as for ground scatter. What PoE2 does: its `shaders/renderer/grass.ffx` holds no density, distance fade or LOD,
and its client settings file has no grass, doodad or foliage setting (read in the earlier extract of 0.5.5.8). An
earlier plan of 40 / 70 / 100% density by tier is retired, and so is the older wording "no foliage shadows on Low":
nothing differs by bundle. If Low breaks its budget line at min spec (`performance.md` P5), the content gives way,
foliage shadows first, then density, never density first, and on both bundles, since no PoE2 option thins it
(`performance.md` P4). Instanced clumps.
*Check:* the scatter layers' shadow settings; the showcase on Low and Default shows the same grass and crop clumps; the
profile at min spec (the P-rules of `performance.md`).

## Water

**W1. River, stream and liquid tiles and their materials are environment art's, on technical art's water.** Rivers
and bridges are their own tiles in the Red Vale (Manson, on the Red Vale); a liquid can be a recolour of water (its
blood river, seen in his images); GGG's environment artist built the Pantheon's water shader (per the portfolio
listing for the Pantheon of the Forsaken Gods). Here the water system is technical art's; the tile, its water section
and its recipe are environment art's. A water is one of two families, as in PoE2 (its `water.ffx` and its
tile-material builder, client 0.5.5.10: `Docs/Reference/PoE2/rendering/13-water.md` §13.1; ours:
`Docs/Studio/tech/rendering_design/06-water.md` §6.6 and the technical-art skill's `water.md` §2 and §3):
- **Family A, the engine water: a flat mesh section of a tile or piece with a shadertype material.** Its recipe lists
  one base graph (`Materials/DielectricSpecGlossBN`), which the engine water sets aside, and names a `shadertype`:
  `FlowingWater` or `NonsplashyFlowingWater` draw `Engine/water_flowing`, `Legacy_Water`, `Swamp_Water` and
  `NonsplashyWater` `Engine/water_default` (`"draw": "tile_section"`). It carries no look number: the look is the area
  file's water section (W7). There is no zone-wide water sheet: the section is the tile's own, and its edges come from
  level design's water lines.
- **Family B, mesh water with a look of its own** (sediment pools, recoloured liquids): a recipe over PoE2's
  mesh-water graphs (`Environment/StillWater` with its four sediment layers, `General/BloodWater`), its parameters its
  own.

The culverts' sump is `M_WC_Sump.amat` (Legacy_Water) and their gutters `M_WC_Gutter.amat` (FlowingWater), both
family A.
*Check:* each water tile in the kit list names its section, its recipe and family, and the level design water lines it
rides on.

**W2. Water is marked up in the tile; its direction is solved, not painted per tile.** PoE rivers come from water
markup in the tile plus artist-placed source and sink, solved into a flow map with foam; shorelines come from the same
contour (Sannikov, ExileCon 2019). Liquids flow by two noise-phased flow layers "for lava, for water, for any sort of
liquid" (Sannikov, "Rendering Path of Exile 2", ExileCon 2023). Rivers flow downhill and stay continuous across tiles;
foam where flow speeds up or meets banks and rocks. The solver is technical art's (the technical-art skill's
`water.md` §5).
*Check:* every water tile has a markup mask and source/sink markers; the river's flow is continuous across tile seams
in captures.

**W3. Murky water gets its depth from layered debris, not from transparency.** One sediment texture sampled at several
depths (Sannikov, ExileCon 2023). Author a sediment/debris texture per murky water material.
*Check:* each still-water material has its debris layer.

**W4. Shores and banks have dry, damp and wet bands.** Dry is pale and rough; wet is darker and glossy with small sharp
highlights; the moving foam line is the water shader's, the static damp band the ground's (seen in Sannikov's 2023
talk). On PoE2's ground the bands are not painted or baked: under the water and at its edge the frame's wetness target
wets the ground (the water's second material writes it), and beyond it placed wetness volumes and the bank materials'
own wet graphs do (`materials-ground.md` M19).
*Check:* captures of every water edge show the three bands, with no damp band in a texture or a ground key.

**W5. Puddles live in the floor material and fill low spots first.** Rain makes surfaces wet and puddles form in ruts
and hoofprints (Blizzard's March 2022 quarterly update on Diablo IV); water collects in low spots first (Sébastien
Lagarde's article on the wet environments of Remember Me). Puddles are a height-filled state of the ground (M5), not
decals: on PoE2's ground, a material's own `Puddles_BlendGround` over a height curve that isn't flat
(`materials-ground.md` M18, M19). "Wet areas will actually look wet" (Olofsson, ExileCon 2019).
*Check:* the ground material's puddle level fills joints and ruts before tops in a capture sequence.

**W6. Control specular under the fixed camera.** Diablo IV's water talk lists "avoiding distracting highlights with a
fixed camera angle" (Aaron Aikman's GDC 2024 talk, known to us only by its abstract); PoE2 has no TAA and its renderer
lead is "ashamed" of the trailer's specular aliasing (Sannikov, ExileCon 2023). From our camera water reflects only
≈2–3.5% of the sky (our own calculation from Lagarde's reflectance values:
`Docs/Studio/research/environment-art/D_materials_ground_terrain.md`). Keep glossy areas to broad smooth shapes; never
pair very low roughness with fine normal detail on large surfaces; check materials in motion.
*Check:* a 10-second walking clip over every glossy or wet surface shows no sparkling or crawling highlight.

**W7. The zone's water numbers are the area file's water section, in PoE2's keys and units, and they are environment
art's.** `WaterAreaSettings` copies the blended block into the water pass's uniforms each frame, as the client's
0x141262530 does (build 0.5.5.10). The area file (`<area>.env`, PoE2's format) is lighting's; its water section's
numbers are environment art's (`Docs/Studio/tech/rendering_design/06-water.md` §6.6), chosen from PoE2's files in the
source order of `Docs/Reference/PoE2Sources.md`: a PoE2 area like the zone, named, or PoE2's registration default
where its areas leave the key alone. The keys: `open_water_color` and `open_water_murkiness`, `terrain_water_color`
and `terrain_water_murkiness`, `reflectiveness`, `refraction_index`, `subsurface_scattering`, `caustics_mult`,
`water_wind_intensity`, `water_wind_speed`, `directionness`, `water_wind_direction_angle`, the swell's four,
`flow_intensity`, `flow_foam`, `flow_turbulence`, `height_offset`, `shoreline_offset` and the bake's resolutions
(their defaults and PoE2's ranges: `Docs/Reference/PoE2/rendering/tables/area-keys.csv`).
`water_specular_attenuation` and the block's three unregistered wind keys (`wind_direction_angle`, `wind_intensity`,
`wind_speed`) are dead: the client reads none of them (`Docs/Reference/PoE2/rendering-ledger.md`). The numbers are
provisional choices: how a zone's water looks is the game's director's call, made on the area file as a whole. A scene
without the zone's area file (a test scene under lighting's review rig) applies the section itself: the culverts'
slice carries `AreaWaterGroundKeys`, which writes only an area file's water and ground uniforms each frame, made from
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/area/culverts_env_art.env` (the Red Vale's flow keys; every other
key PoE2's default, as its Act 1 interiors leave theirs).
*Check:* no water recipe carries a look number; the zone's water keys are in its area file (or its test scene's area
keys) and each names its source; the water is measured on them (the culverts' `20_env_test/engine_water_r3/`).

## Evidence from PoE2 1.0's Act 5

From the Act 5 gameplay shown at ExileCon 2026 (`Docs/Studio/research/environment-art/I_exilecon_2026_x3.md`). Not new
rules.
- *W3, W6:* the Cisterns' filth pits and the black water under its plank bridges read wet by sparse specular on a dark
  body (pit p50 10–14 under a walk of 51–56), never by a bright surface (measured on frames of the demo).
- *W5 and wet zones:* rain is rare in PoE2, and in the rainy Harbour GGG had to "make wet versions of all the monster
  textures": dry monsters "look strange" in a wet scene (Mark Roberts, game director, commentating; the quotes are
  machine-transcribed). A wet zone (the Culverts) lists its wetness in the art bible's palette and value section so
  that characters and technical art can match it; matching it is their work, not something environment art paints.

## Evidence from PoE2's engine

From Alexander Sannikov's "The Engine of Path of Exile", ExileCon 2026
(`Docs/Studio/research/technical-art/E_exilecon_2026_x6.md` T5). Not new rules.
- *F6:* the texture bombing named for grass in 2019 is now an artist-facing node in PoE2: neighbouring hexagons
  blended, each with a random offset.
- *W2:* the same node scrolls each hexagon along a flow map, so any material can flow, and Sannikov uses the technique
  "heavily" in his water shaders. It extends the two noise-phased flow layers of his 2023 talk; W2's markup, source and
  sink stay environment art's, the shader technical art's.
- The talk says nothing else on foliage or water; no foliage or water rule rests on it.

## Evidence from PoE2's area files

Read from the water block of PoE2's area files (`metadata/environmentsettings/**/*.env`, 870 files; first read in the
earlier extract of 0.5.5.8, and the same counts and ranges stand in
`Docs/Reference/PoE2/rendering/tables/area-keys.csv`, read from the client at 0.5.5.10). Not new rules.
- *W1, W7:* a zone's water takes PoE2's two flow keys from its area file's water section (W7); they are not properties
  of its water material. `flow_intensity` sets how fast the surface moves along the solved flow (62 areas, 0 to 5,
  median 0.45). `flow_foam` sets how much foam it draws (46 areas, 0 to 2, median 0.4). The campaign sets 0.15 for its
  stillest water (the Red Vale `1_5`, Aggorat `3_16`, The Black Chambers `3_17`), 0.4 for its rivers (the Riverbank
  `1_1`), and 1.5 and up for towns and ports. Where no PoE2 area is like the zone, take an area whose water PoE2 really
  draws on the engine's flowing surface at those keys, name it and mark the choice as provisional: `flow_foam` is read
  only by that surface (`water_flowing.fxgraph`), and an area that swaps its engine water for another material draws
  none of its foam, as The Black Chambers' blood does (read from PoE2's client). The culverts take the Red Vale's 0.15
  and 0.30 (`gallows/1_5.env`, on `nvidian_FlowingWater` tiles: the only area drawing foam at 0.15 on that surface),
  which is the game's director's choice; The Black Chambers' 0.37 was taken first and dropped for the reason above.
  Their measured effect on the sump:
  `Docs/Act 1 scenes/waterlogged culverts/reviews/technical-art_engine_water_environment-art_r1.md`.
- *W3:* PoE2 draws standing water with a graph of its own, `water_default.fxgraph` (`WaterComputeSurface`: wind
  ripples, no flow foam), and flowing water with `water_flowing.fxgraph`. The client sends `Legacy_Water`,
  `Swamp_Water` and `NonsplashyWater` to the still surface and `FlowingWater` and `NonsplashyFlowingWater` to the
  flowing one (read from PoE2's client). So a standing pool's recipe names a still shadertype (`Legacy_Water`: W1,
  family A), and a trickle or a running channel a flowing one. The still sheet's wind keys are its area's
  `water_wind_intensity`, `water_wind_speed`, `directionness` and `water_wind_direction_angle`, and the client's
  defaults (1.06, 1, 1, 0) where the area sets none. Only two of the 870 area files set the intensity, both under the
  default (`maps/crimsonshores.env` 1.0, `maps/lake.env` 0.034), so don't raise it to liven a pool. Judge one sheet on
  that sheet's own mask (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/scripts/water_stats.py --sump`), not on
  every water surface on screen. The culverts' sump:
  `Docs/Act 1 scenes/waterlogged culverts/reviews/technical-art_tr015_environment-art_r1.md`.
