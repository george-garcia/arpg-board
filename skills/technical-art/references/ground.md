# The ground system: layered ground, wetness, the ground pass

What it is for: the layered ground template; wetness, puddles, route wear, the worn-grass threshold and the damp band; the
ground pass that runs after a zone is generated. Rules it follows: SH3–SH7, C1–C4, C9, C11 (`shaders.md`, `constraints.md`).

> **The per-corner floor is PoE2's ground cell whole: §10.** §4 and §9 describe the splat floor and an earlier form of the
> per-corner floor; where their per-corner material table and corner codes differ from §10, §10 holds.

Where the rest lives (in the game repository):
- PoE2's ground as the client has it: `Docs/Reference/PoE2/rendering/14-ground-and-grass.md` (§14.1 to §14.9; "reference §14.8"
  below is this page) and, for the scene height map's writer, `Docs/Reference/PoE2/rendering/21-stage-d3g-reads.md` §21.2.
- The zone generator's side (a corner's ground type, the corner pick): `Docs/Reference/PoE2/zone-generation.md` §2 and its parts
  `zone-generation/14-tile-map-and-placing.md`, `15-fill-and-border.md` and `17-doodads-and-client-finish.md` ("zone-generation
  reference part 17 §7" below).
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` ("ledger §28" below is this page): §28 the ground
  cell, §29 the per-material wetness and the masked tiles, §31 the scene height map, §32 the `.mtd` lines; `Docs/Reference/PoE2/zone-generation-ledger.md`
  for the corner pick.
- The design: `Docs/Studio/tech/rendering_design/07-ground-grass-decals.md`.

## 1. What it is

One ground material per zone floor. Up to four layers (e.g. wet brick paving, silt, mud, grass) are projected on world X/Z
so rotated and mirrored tiles never show a seam. A **splat** written after the zone is generated says which layer goes
where, and the layers **height-blend**: silt settles into the brick joints before it covers the bricks. A **ground mask**
carries wetness, route wear, standing water and the damp band, so wet floors, puddles, worn paths and dry-to-wet shores
follow the zone's walls, water and route, never a tile edge.

**Two floors**: the splat's four layers above, and **PoE2's per-corner floor** (§9, "The per-corner
floor"): one material per corner of the 2.5 m grid, picked as PoE2's client picks it, any number of materials in a zone,
at most four in a cell. New floors are laid per corner. The splat's floor is still in use for the floors already authored on
it, and goes once they are redone per corner.

## 2. The parts

| Part | Where | Notes |
|---|---|---|
| Shared HLSL | `Assets/Game/Art/Shaders/Include/`: `GroundLayered.hlsl` (the surface), `HeightBlend.hlsl`, `Wetness.hlsl`, `GroundNoise.hlsl` | the kit template reuses `HeightBlend`, `Wetness` and `GroundNoise` |
| Shader | `SG_GroundLayered` (Shader Graph, Lit, opaque, world-space normal output) calling `GroundLayered_float` | what is built and tested: §6 |
| Per-corner shader | `SG_GroundCorners` (ARPG > Tech Art > Build Ground Corners Shader Graph) calling `GroundCorners_float` in `GroundCorners.hlsl`; the template `M_Ground_Corners_Template` | §9, "The per-corner floor"; both floors share `ArpgGroundSurface` (wetness, puddles, specular AA, micro-shadowing) |
| Layer set | a `GroundLayerSet` asset (Create > ARPG > Ground Layer Set): four layers' albedo, height, normal and mask files, tiling in metres, porosity, anti-tiling | ARPG > Tech Art > Build Ground Layer Set packs it into `<set>_A` (albedo RGB + height) and `<set>_B` (normal XY, AO, smoothness), BC7 Texture2DArrays (tools.md T4), and `<set>_V`, a BC4 array of the normal variance each mip averages away (Toksvig), for specular AA |
| Ground pass | `Game.Core.GroundPass` (pure C#, unit-tested), `Game.EditorTools.GroundPassWriter` (reads JSON, writes PNGs) | output `Assets/Game/Art/Ground/Generated/T_Ground_<name>_Splat.png` and `_Mask.png`, linear, uncompressed, clamped |
| Example | `Docs/Studio/tech/examples/ground_rules_culverts_test.json`; `Assets/Game/Art/Ground/Sets/GLS_CulvertsTest` (CC0 placeholders: Bricks075B, Ground054, BrownMud02, SparseGrass); the ground example's corner square on `GLS_CornerTest` (seven CC0 materials, §9) | test data only: a zone's real rules and layer sets are its own |

## 3. Ground rules (a zone's `ground_rules.json`)

```json
{
  "texel": 0.25,                 // metres per splat/mask texel
  "base": 0,                     // the layer laid everywhere first
  "layers": [                    // applied in order, each covering what is below by its amount
    { "layer": 1, "near": "wall", "distance": 1.2, "strength": 1.0, "noise_scale": 1.5, "noise": 0.6 },
    { "layer": 2, "near": "water", "distance": 3.0, "strength": 0.9, "noise_scale": 2.0, "noise": 0.5 },
    { "layer": 2, "near": "everywhere", "strength": 0.35, "noise_scale": 5, "noise": 1.0 }
  ],
  "route_half_width": 1.5,       // the worn band along the route and branches (mask G)
  "route_feather": 1.5,
  "wet_patches": 0.5,            // wet patches across the zone (mask R), 0–1
  "wet_patch_scale": 6,
  "damp_distance": 0.8,          // the damp band from water (and walls if damp_along_walls) (mask A)
  "damp_along_walls": true,
  "standing_water": 1.0,         // flooding inside the layout's water rectangles (mask B)
  "standing_feather": 1.0        // metres the water fades out past their edges, so the height fill gives a ragged shore
}
```

- `near`: `wall` (every blocker, low and tall), `water`, `route` (route and branches), `everywhere`.
- Each rule is 1 at its feature and eases to 0 at `distance`. `noise` 0 gives a clean falloff and 1 gives patches only.
- Seeded by the zone seed: the same layout, rules and seed give byte-identical maps; another seed changes only the noise
  and, per corner, the corners' picks.
- **There is no `variants` key**: PoE2 has one way to vary a floor, a ground type's materials laid per corner
  (`types` below, §9), so the splat floor has no variant groups. Rules that name `variants` are refused
  (`GroundRulesJson`), whatever they hold.
- **A per-corner floor** (PoE2's, §9): `types` in place of `base` and `layers` (refused together). The
  mask's keys (`texel`, `route_*`, `wet_*`, `damp_*`, `standing_*`) are read as above. A ground type of several
  materials is PoE2's variant materials (`materials.mtd`: weights, increment, sprinkles).

```json
{
  "texel": 0.25,
  "types": [                     // PoE2's ground types (materials.mtd): materials are the layer set's slices, any number
    { "name": "earth", "mix": [0, 1, 2], "weights": [40, 35, 25],
      "increment": 32,             // whole numbers, as PoE2's
      "sprinkles": [3], "sprinkle_density": 15, "sprinkle_adjacency": false },
    { "name": "cobbles", "mix": [4, 5], "weights": [60, 40], "increment": 32 },
    { "name": "ash", "mix": [6], "weights": [1] }
  ],
  "base_type": "earth"           // by name or index; missing: the first. Only a layout no generator laid reads it (below)
}
```

  Materials 0–255; weights 0 or more with a total above 0; a mix material may also be a sprinkle and a material may be in
  several types, as in PoE2's files. **A type is a `.gt` file by its name**: its `name` is the
  ground type's name, the `.gt` file's first word, which is what the generator writes on a tile's corners
  (`TerrainGroundType.Name`, `GtFormat`; zone-generation reference §2), and its five yes/no values n1 to n5 (n1 keeps its
  storey height, n2 spreads from laid tiles, n3 open walkable floor, n4 yields to any type, n5 none to the blank tilers;
  missing ones 1 1 1 1 0) are that file's own, never the rules': a type's `values` key, which only the old
  generator reads (`ZoneLayoutJson`), is read past. Refused
  (`GroundRulesJson`): no types, fractional numbers, a material past 255, a density outside 0–100, a base type the list
  doesn't have, two types of one name, types beside `layers` or `variants`, `base_type` without `types`, and `corners`: **there are no corner rules** (below). A worked example:
  `Docs/Studio/tech/examples/ground_rules_corners_test.json` (the ground example's corner square, whose cobbles and ash lie
  where the square's painted corners name them: `GroundExampleScene.CornerSquareStrokes`).
- **Material lines** (PoE2's `.mtd` lines, reference §14.8): a type's materials may be written as PoE2 writes them, one line a material naming the doodad layers (`.dlp`
  files) that grow where it is picked; `mix` is the same list with no layers. A line's material is its slice, or its name in
  `material_names` (the slices' names in slice order, which also lets the floor take the zone generator's own picks by name).
  Sprinkles may be lines too.

  ```json
  { "material_names": ["GM_WC_Silt01", "GM_WC_Silt02", "GM_WC_Puddle01"],
    "types": [ { "name": "bank",
                 "materials": [ { "material": "GM_WC_Silt01", "layers": ["Assets/.../GSP_WC_Reeds.dlp"] },
                                { "material": "GM_WC_Silt01", "layers": ["Assets/.../GSP_WC_Stones.dlp"] },
                                { "material": 1 } ],
                 "weights": [40, 40, 20], "increment": 32,
                 "sprinkles": [ { "material": "GM_WC_Puddle01", "layers": [] } ], "sprinkle_density": 15 } ] }
  ```

  Two lines may name one material (138 of PoE2's lines do): they are two lines to the scatter and one material to the pick,
  whose increments and sprinkle block compare materials as the client compares handles. The pass keeps each corner's
  **picked line** (`GroundMaps.CornerLines`, an index of `GroundMaps.Lines`: the rules' lines, every type's mix then sprinkles,
  `GroundRules.Lines()`; or, where the generator picked, its picked lines' material and layers), as the client files the
  picked line's record at the corner (0x1415b9980, zone-generation reference part 17 §7). The scatter grows a line's layers there
  (`scatter.md` §11). Refused besides the above: `mix` and `materials` together, a line without `material`, a layer that
  isn't a path, a material name `material_names` lacks, two slices of one name.
- **The tiles' corner types go first**, PoE2's way.
  PoE2's corner pass reads each corner's ground type from its tiles, a byte per corner of the area's corner entries
  looked up by name in the sub graph's ground table, and a null key or a name the table lacks gives the table's default
  (0x1415ae270, 0x1415d4210; `Docs/Studio/research/technical-art/I_poe2_corner_pick_client.md` §7); how its
  generator writes those bytes where two tiles share a corner (the later tile's type kept, none never erasing, a guard
  refusing two walkable types) is `K_poe2_corner_write_client.md` (the same folder), corrected from zone-generation
  reference parts 14 and 15 (client 0.5.5.10): the guard starts on (0x141d1805d) and is off while the fill tiler, the
  fill-rooms pass (0x141ff37cc) and the blank fills lay their own tiles (14 §1.4); an edge type's ground types reach the
  corners through the edge tiles' keys and the spread (15 §6). Our
  tiles, rooms and fill rooms carry those types on every corner of their 2.5 m grid, turned and mirrored with the piece,
  and the layout hands the zone's grid on as `ground` (the level-design skill;
  PoE2's `.tdt`: `Docs/Studio/research/level-design/M_poe2_tile_corner_ground.md`). So the per-corner pass
  (`GroundCorners.Write`), on a layout no generator laid, takes a corner's type **from the placed tiles, by name**
  (`GroundLayout.CornerTypes`, a `GroundCornerTypes`: corner (i, j) at world (origin + 2.5 i, origin + 2.5 j), i east
  and j north, none as null), and the base type where the tiles name none or a type the rules' `types` don't have. Names
  match exactly (ordinal, case and all, as PoE2 hashes them). The pick then runs on the corner's type, so a tile's type of
  several materials picks among them by PoE2's rule from the same stream.
- **A generated zone takes its generator's picks**. The generator types every corner itself
  (zone-generation reference part 15: the spread from laid tiles, the outdoor painter's top, default and bottom types, each
  fill tile writing its grid, the buffer's rim type, `impassable_ground` outside; on dungeon layouts the unwritten-corner
  painter 0x1420a9480 and the blank fill) and picks every corner's material at its pass 35 step 8 (`CornerPick`,
  0x1415ae270 on its live stream: `TerrainResult.CornerMaterials`). `ZoneFinish` hands those on by name
  (`GroundPicks.From` → `GroundLayout.PickedMaterials`, each with its picked `.mtd` line's layers) and the pass takes them
  whole, never picking again, whatever the rules' `types` say; a corner the pick left empty stays empty
  (`GroundMaps.NoMaterial`, line `GroundMaps.NoLine`), as the client leaves it null, and a cell of four empty corners is
  cleared (drawn by nothing, 0x141221380; ours draws it black with no specular, since a discard would split the colour pass from the
  depth passes, C9: `GroundCorners.hlsl`). No material is byte 255, so a floor's slices are 0 to 254 (`GroundType.MaxMaterials`). A picked material `material_names` lacks is a slice the zone's arrays don't have:
  its corners are empty too, and `GroundCorners.UnknownMaterials` lists it (`ZoneFinish` warns). So on a generated zone the
  rules' `types` only name the slices; their weights are the `.mtd`'s, read by the generator.
  - **Where the types come from.** A hand-laid layout's `layout_<seed>.json` `ground` entry,
    `{"step_m": 2.5, "size": [cols, rows], "key": {char: type}, "rows": [...]}`, rows north to south, `-` for none,
    corner (0, 0) at the grid's south-west corner, world (0, 0) (`GroundPassWriter.ReadLayout` / `ReadCornerTypes`).
    Refused: a step other than 2.5 m, a size other than the grid's corners (grid × cell / 2.5 + 1 each way), rows of
    another count or length, a key that isn't one character other than `-` naming a type, a character not in the key.
    A generated zone hands its corner types on as well (`TerrainGroundLayout.ToGroundLayout`, the tile map's (W + 1) × (H + 1)
    ground names), but its picks go first (above). The terrain runner's dump (`terrain lay --dump`, `tilemap_<seed>.json`)
    reads as a generated zone does: `GroundPassWriter.ReadLayout` takes it (`ReadDump`: the tile map's bounds, the filled
    slots as walk and the empty as walls, `finish.cornerMaterials` as the picks; the dump keeps a picked line's layer count,
    not its layers, so a dump read in the editor grows no scatter). ldgen's layout still reads, for the culverts test, which
    is not yet on the new generator.
  - **A grid off the ground's grid is refused** (`ArgumentException`): a step other than 2.5 m or an origin off the
    world's 2.5 m grid, whose corners the pass's can't meet. A tiles' grid may start anywhere on that grid and cover any
    part of the zone; a corner outside it is the rules'.
  - **A name the rules lack** takes the base type; `GroundCorners.UnknownTypes` lists such names and the editor's writer
    warns with them (a misspelt type in a tile or the dressing file shows only there).
  - **There are no corner rules**: a corner the tiles name none is never "the
    table's default" on a generated zone, because the generator types every corner (above); on a layout no generator laid it
    takes the base type alone. The rules' `corners` key is refused, so do not add one; a builder that wants types by a wall or the
    water paints them on the layout's corners first (`GroundCornerPaint`: a stroke lays its type where its amount, a splat
    rule's, reaches 0.5), as the example scenes do.
  - A splat floor (rules without `types`) reads no corner types.
  - **Tests**: `GroundCornersTests` (Core) lay an asymmetric 4 × 4 tile under all eight transforms by
    `LayoutTransform.PointAfter` (`ldgen`'s `point_after`, ported) and check every corner is the tile's type, with the rest the
    base type; a tile's type of two materials picking exactly as the rules' floor of it; names the rules lack; a grid
    starting elsewhere on the world's grid; grids off it refused; the generator's picks taken whole whatever the seed, and
    an empty or unknown pick left empty with a cell of four empty corners cleared. `GroundDumpLayoutTests`
    (EditorTools) read a runner's dump.
    `TileCornerGroundTests` (EditorTools) read `ldgen`'s own layout of its template zone, the tile `road_corner` laid
    under M0, M180, M270, R90 and R270 (`Docs/Studio/tech/examples/tile_corners/`, written by its
    `make_layout_tile_corners.py`), place the tile's grid by Core's transform, not `ldgen`'s, and check the floor; and
    the `ground` entry's rows and refusals.
- Watch corridor widths. A Culverts corridor is one 7.5 m cell, so a wall rule reaching 2.5 m from both sides covers the
  whole floor.

## 4. Material properties (on a Material Variant of `M_Ground_Template`)

| Property | Range | Meaning |
|---|---|---|
| AlbedoHeight, NormalAoSmooth, NormalVariance | arrays | from the layer set (`GroundMaterials.ApplyLayers`) |
| Splat, GroundMask | textures | from the ground pass; Splat defaults to white (then vertex colour alone weights the layers), GroundMask to black |
| SplatRect | x, z, width, depth (m) | the maps' world rectangle (the pass logs it) |
| LayerTiling | m per repeat, ×4 | from the layer set |
| LayerPorosity | 0–1, ×4 | how much wetness darkens each layer |
| AntiTile | 0/1, ×4 | texture bombing per layer (one extra A and B sample where it blends); hexagon tiling was tried in its place and not kept (§7) |
| DepthWindow | 0.02–0.5 | the height blend's softness (0.05 sharp, 0.3 soft) |
| MacroScale, MacroStrength | 30–60 m, 0–1 | world-scale value and smoothness variation |
| NormalStrength | 0–2 | detail normal strength |
| Wetness | 0–1 | the zone floor's own wetness (adds to the frame's wetness target's alpha, `_ArpgWetnessTex`; there is no weather float `_ArpgWetness`, `water.md` §4) |
| PuddleLevel, PuddleEdge | 0–1, 0.01–0.2 | how high water rises in the low spots at full wetness; the shoreline's softness (never under ~1.5 px on screen) |
| PuddleSmoothness | 0.5–0.95 (0.95) | the water's smoothness; the gloss and the flat normal switch on per pixel just inside the shore, along a shoreline two mips coarser than the pixel's (never blended in: a blend lights a bright line along the shore under a low sun, §6) |
| SpecularFilter | 0–4 (3) | how strongly the mip variance and the screen-space term widen highlights on bumps (the sparkle test, §6); 0 is the glossy, glittering ground |
| RouteWet | 0–1 | extra wetness along the route |
| GrassLayer, GrassThreshold | −1 or 0–3, 0–1 | which layer is grass (−1: none) and how much the route wears it |
| WornLayer | 0–3 (0) | the layer the wear shows: the soil under the grass. The grass loses the worn weight and this layer takes a quarter of it, so grass painted alone wears to soil in the same patches as grass with soil under it (§6). Name the rules' base layer unless the zone wants another. Set to the grass layer itself, the wear only thins the grass to whatever else is painted there, and grass painted alone stays grass |
| DampStrength | 0–1 | the damp band's wetness |

Vertex colour multiplies the splat (RGBA = layers 0–3): hand touch-ups on a tile without breaking world-space blends.

**A per-corner floor's properties** (a Material Variant of `M_Ground_Corners_Template`, set by `GroundMaterials.Corners` and
at run time by `ZoneFinish`, both through `GroundCornerMaterial`): AlbedoHeight, NormalAoSmooth, NormalVariance as above,
any number of slices; GroundMask and MaskRect (the mask and its rectangle); CornerMaterials and CornerCodes (the pass's
`T_Ground_<name>_CornerMaterials.png` and `_CornerCodes.png`: per 2.5 m cell, its four corners' materials and mask codes,
point, no mips) and CornerRect; CornerMasks (the corner mask atlas in PoE2's layout: the layer set's `CornerMasks`, or the test atlas `T_Ground_CornerMasks_Test`); MaterialTable
(`T_Ground_<name>_Materials.asset`, one texel a slice: R repeat in metres, G porosity, B bombing); MacroScale and
MacroStrength (default 0: PoE2's ground has no macro variation), NormalStrength, Wetness, PuddleLevel, PuddleEdge,
PuddleSmoothness, SpecularFilter, RouteWet, DampStrength, MicroShadow as above. Not on it: Splat, vertex colour,
DepthWindow (the blend is always PoE2's height blend), GrassLayer, GrassThreshold and WornLayer (worn ground along the
route is a ground type the tiles name, as PoE2 lays its ground; there are no corner rules).

## 5. Costs

Samples per pixel: splat 1, mask 1, then per layer with weight: A 1 (+1 with bombing), B 1 (+1) and V 1 (BC4). Two layers present
and bombing on: 10 samples; four layers: 18. The `[branch]` per layer skips absent layers, so on most screens 2–3
layers are sampled. Measured cost: §7's table and §9.

## 6. What is built, and what its tests showed

Built and tested:
- the HLSL, `SG_GroundLayered` (ARPG > Tech Art > Build Ground Shader Graph, written from code by
  `Editor/VfxGraphs/SurfaceShaderGraphs`: URP Lit, 10 passes, world-space normal), `M_Ground_Template` and its variants
  (`Editor/Ground/GroundMaterials`);
- the layer-set builder;
- the ground pass, with Core tests: determinism, silt at wall feet, wear through bends, water feathering and damp, weights
  summing to one, exact distances, smooth noise;
- the example scenes `Assets/Scenes/Tech/GroundExample` and its plain-Lit twin `GroundExample_Plain` (ARPG > Tech Art >
  Build Ground Example Scene): the tile test, the Culverts slice and the grass strip, nine tiles
  15 m south of the tile test under grass that a bent route wears to soil (`M_Ground_GrassStrip`, maps
  `T_Ground_GrassStrip_*`; grass is the only painted layer on 2,871 of its 8,100 texels and on 830 of the 1,556 in the
  route's core, which `EditorTools.Tests/GroundExampleTests` holds it to). The strip is left out of the NavMesh, so the
  harness's six capture points are §7's. The scene's camera runs the game's frame (post on, SMAA ULTRA
  and PoE2's post chain: `GameCameraPose.ApplyFrame`; `quality-tiers.md` Q9).

Test evidence (`Docs/Studio/tech/captures/ground/`):
- **No seams:** nine tiles at R0/R90/R180/R270/M0/M90/M180 under one splat, no seam at any tile edge
  (`tile_test_3x3_rotated_mirrored.jpg`).
- **The height blend:** depth window 0.05 vs 0.3; at 0.05 silt fills the brick joints before the tops
  (`depth_window_0.05_vs_0.3.jpg`).
- **Batching:** the floor cells draw as 6 GPU Resident Drawer (BRG) draws in 20 draws total, with no property blocks.
- **Wetness darkening:** `wetness_0_0.5_1.jpg`. Rendered luma lost at wetness 1, by dry value band: 0.10–0.25 −0.036 (21%);
  0.25–0.45 −0.104 (30%); 0.45–0.70 −0.136 (25%). The near-black band is unchanged, so mid-tones lose the most. The
  shader curve (a − a²) is zero at black and white by construction.
- **The pass is deterministic:** byte-identical PNGs on re-run (and the Core test).
- **The rules follow the zone:** silt follows the walls and wear follows the route through rotated tiles
  (`culverts_s0_silt_at_wall_feet.jpg`, `tile_test_pool_feathered_shore.jpg`).

Two faults the tests found, their causes and the fixes that are in:
- **Sparkle on wet ground** (a 10-second walking clip at the game camera).
  `Docs/Studio/tech/captures/clips/tr002_ground_puddles_walk_*` walks the tile test's pool with the sun put in
  front of the camera (the worst case; a zone may light from any side): without the fix the puddle's shore and the wet
  sand and setts glitter on both tiers (about 24,000 isolated highlight pixels a frame on High, 6,900 on Low). Cause: the smoothness
  ignores the normal detail the mips average away, and wetness lifts smoothness to 0.88 whatever the bumps; screen-space
  specular AA only sees pixel-scale change. Flattening the detail normal by wetness made no measurable difference
  (tried and not kept).
  **The fix:** each layer set has a third array, `_V`,
  holding per mip the normal variance its box filter averaged away (Toksvig; the shader adds 2σ² to α², Kaplanyan et
  al. 2016). Wetness smooths the surface's own roughness first, then the variance and the screen-space term are added, so
  wet bumps can't reach mirror smoothness; `SpecularFilter` (3) scales both. The puddle's gloss and flat normal come in
  together just inside the shore. Same front-sun clip, frames 108–118, top-1% change (the line to pass ≈ 12):
  wet cobbles Low 38.7 → 10.1, High 52.2 → 20.8; wet sand Low 11.9 → 6.8, High 21.8 → 16.3; isolated glints a frame
  Low 7,219 → 1,415, High 26,639 → 6,178. A dry, plain floor in the same build changes 4–6 (Low) and 7–10 (High), so
  Low passes and High sits at about twice its own dry level. That alone left a thin 1 px white line along the shore (next).
  Before/after: `captures/clips/tr002_ground_puddles_walk_before_after_<tier>.mp4` (1:1 crops),
  `tr002_before_after_High_f110.jpg`, `tr002_shore_4frames_High_before_after.jpg`.
  **The shore line:** any blend from rough wet
  ground to mirror water passes through the medium smoothness that spreads a low sun widest, so it drew a bright contour
  along every shore: dotted and flickering when narrow, steady and brighter when wide (both tried), and fading the
  specular filter out over the blend left the water's last pixels medium-rough (a mirror's α² is about 1e-5). So the
  water's gloss and flat normal switch on per pixel (`step`), along a shoreline read `ArpgShoreBlur` (4× the UV
  gradient, two mips) coarser than the pixel's, one more A sample a layer (two on a bombed one) and only where water can
  stand; the ground's specular filter is applied before the water, on the bumps before they are flattened; the darkening
  still blends on the full-detail height, so joints fill first. Without the blur the switch held too, but stray water
  pixels speckled the edge against the sun's halo. Same clip, frames 100–130, top-1% change at the shore (without → with the switch):
  Low 69.0 → 25.3 and 46.6 → 23.1, High 48.5 → 26.9 and 35.3 → 24.9, against plain sand at 17.4 (Low) and 23.8 (High);
  line pixels in the shore crop Low 701 → 33, High 680 → 158, fewer than plain sand the same size (52, 344). A puddle
  narrower than a few pixels on screen darkens without going mirror. The sun reflected in a puddle stays a clipped
  disc (a true cap needs the ground graph on the specular workflow). Measured with `Tools/perf/sparkle.py`;
  `captures/clips/tr002_shore_before_after_<tier>.mp4`, `tr002_shore_4frames_<tier>_main_vs_fix.jpg`.
- **Grass thinning along a route** (tested on the grass strip in this example, in place of an outdoor zone). The fault:
  a wear that takes the worn weight off the grass and gives it to no layer. Where another layer
  shares the splat that reads well; where grass is painted alone, the height blend scales what is left back up to
  full grass until the grass is worn right through, and then no layer has any weight: a stepped block of grass in the
  path and holes with no ground colour. So the worn layer (`WornLayer`, the soil) takes a quarter of what the grass
  loses (`ArpgWornSoilShare`), and a pixel with no weight at all draws the first layer. A quarter, not all of it:
  with the whole weight moved (tried first) the soil rose as fast as the grass fell, the height maps had half the say
  and the band was a clean bare road with a frayed edge; at a quarter the grass has to be worn most of the way before
  the soil's height shows through, so the band keeps tufts in its middle and breaks into tongues and islands at its
  edges, as it does where another layer shares the splat. On the committed strip, walking the route at the game camera
  (`Tools/perf/clips_tr002.json`, `tr002_grass_route_walk`, 240 frames a tier): no hole pixel in any frame on Low,
  Medium or High (dark, cold pixels in blobs of 5 px or more; the same count finds the holes in the captures taken before the fix), no
  stepped edge by eye, and no one-frame glints (0.0 per 10,000 pixels at X800 Y400 320×240, frames 60–70 and 115–125,
  all three tiers). `captures/clips/tr002_grass_route_walk_<Low|High>.mp4` and their sheets,
  `tr002_grass_route_walk_High_f120.jpg`.

Lessons from the Culverts slice:
- A wall rule reaching 2.5 m covers a Culverts corridor; 1.5 m reads as silt at the wall feet.
- Square water rectangles gave square shores until the standing water was feathered (`standing_feather`).

## 7. Measured cost per tier

Measured 25 Oct 2026 on the RTX 5070 Ti in the release capture player, 1080p, two rounds. The example scene against its
plain URP Lit twin at the same six capture points: tile test and Culverts slice, the floor filling most of the screen.

| Tier | Frame GPU ms, ground | Frame GPU ms, plain Lit | Ground's extra cost | Min-spec estimate of the extra (×5) |
|---|---|---|---|---|
| Low (0.75 scale) | 0.29–0.42 | 0.27–0.39 | 0.02–0.04 ms | 0.10–0.21 ms |
| High (1.0) | 0.42–0.67 | 0.39–0.61 | 0.03–0.07 ms | 0.17–0.36 ms |
| Low, with the variance array (26 Oct) | 0.29–0.42 | 0.27–0.38 | 0.026–0.047 ms | 0.13–0.24 ms |
| High, with the variance array (26 Oct) | 0.43–0.68 | 0.39–0.62 | 0.035–0.073 ms | 0.18–0.37 ms |
| Low, with the shoreline switch (7 Nov) | 0.30–0.44 | 0.27–0.38 | 0.033–0.060 ms | 0.17–0.30 ms |
| High, with the shoreline switch (7 Nov) | 0.44–0.88 | 0.39–0.62 | 0.053–0.263 ms | 0.27–1.32 ms |

The 7 Nov rows are two rounds without the switch and two with it in the same run: the switch itself adds 0.008–0.014 ms on
Low and 0.016–0.030 ms on High. Without it the ground measured 0.025–0.046 ms (Low) and 0.037–0.239 ms (High) over plain
Lit at the same points, so High's gap had grown since 26 Oct before the switch went in (the cause was not looked for).

| Tier | Frame GPU ms, ground | Frame GPU ms, plain Lit | Ground's extra cost | Min-spec estimate of the extra (×5) |
|---|---|---|---|---|
| Low, with the worn layer; the camera on TAA (11 Nov) | 0.24–0.30 | 0.22–0.26 | 0.020–0.038 ms | 0.10–0.19 ms |
| High, with the worn layer; the camera on TAA (11 Nov) | 0.57–0.84 | 0.52–0.74 | 0.048–0.107 ms | 0.24–0.54 ms |

The 11 Nov rows are two rounds at the same six points, with the example's camera on TAA and post-processing (the
game's frame that day; it is SMAA now, §6) and Low measured after the tier pass, so both scenes' frame times moved and
only the extra compares with the rows above: it is no higher. A seventh view on the grass strip's bend
(`Tools/perf/run_capture.ps1 -At -34:-24.5`; the capture scripts are PowerShell 7 and run on Windows, where the DirectX
player's GPU times are measured), where the wear draws grass and soil together: 0.051–0.053 ms over plain Lit on Low
and 0.103–0.105 on High, 0.26 and 0.52 ms at the min-spec estimate.

**Hexagon tiling, tried in place of bombing (measured 18 Nov 2026; `Docs/Studio/tech/hex_blending_check_r1.md` §4.1).**
Each layer with AntiTile on read through `Include/HexTiling.hlsl`'s hexagons (one a texture repeat, each with its own
offset, weights sharpened by the layer's height), three interleaved rounds against bombing at the same six views:
+0.034 to +0.037 ms on Low and +0.100 to +0.102 on High on the full-screen tile test (about +10% and +12% of the
frame), +0.17 to +0.19 at min spec; no less repetition at the game camera, only the layers' height breaks moved. PoE2's
ground graphs use no hexagon node (the extracted client files). **Bombing stays**; the A/B patch is
`Docs/Studio/tech/data/hex_blending_2026-11-18/ab_patch.diff`.

Within `budgets.md` §1's line (ground ≤ 1.6 ms full screen on Low, estimated). Samples per pixel at these points: 2–3
layers with bombing, 10–14 (12–17 with the variance samples, 2–6 more where water can stand for the shoreline; +2.8 MB VRAM per four-layer set at 1024²; the Memory Profiler's snapshot agrees, 2.67 MiB for `GLS_CulvertsTest_V`, 11 Nov 2026, and showed each of the set's three arrays also keeping a CPU copy of the same size). Variants: the graph declares no keywords of its own.

## 8. PoE2's ground, read from the extract and the client

Read from the extracted client files (`shaders/renderer/ground.ffx`, `renderer/nodes/internalonly.ffx` "Ground
nodes", `metadata/enginegraphs/ground_*.fxgraph`, `metadata/materials/ground/*.fxgraph`, every `.mat` under `art/`,
`metadata/terrain/**/materials.mtd` and `master.tsi`, the area files) and the client 0.5.5.10 (`Content.ggpk`, the same
files byte for byte; `PathOfExile.exe`'s strings). Full record: `Docs/Studio/tech/data/poe2_ground_water_2026-11-19/README.md` §2.

| Step | PoE2 | Ours today |
|---|---|---|
| The surface | One mesh per 2.5 m cell, no UVs, world XY projection (`CreateProjectedCoords`) | One material per floor, world XZ (SH3): same idea |
| A layer's read | **Once**: colour-height and normal-AO-gloss, plus the normal at a raised mip for the bent normal (`PBRGroundBN`); no bombing, hexagon or untiling node in any ground graph | Bombing: one extra A and B sample where it blends (§4 `AntiTile`) |
| The repeat | 5 m: `area.ground_scale` 0.004 (478 of 524 areas) × the graphs' 0.5; ~205 px/m at 1024² | `LayerTiling` per layer, from the layer set (the per-corner floor: `UVTiling`, §10) |
| Layers a pixel | Up to 4 ground materials a cell (13 engine graphs, `1a` to `4a`, `1a1b`, `2a1c`, …) | Up to 4 a cell, any number in a zone (the per-corner floor); the splat's floor 4 layers (`GroundLayerSet`) |
| Where each layer goes | **Variants by weight, blended cell by cell**: a ground type has 3–6 variant materials with weights (`materials.mtd`; Act 1's riverbank `G_RVB_MuddyBank01–03` at 40 35 25); each cell blends its materials through one 64-px cell of a **4 × 8 atlas of transition masks** (`Art/Textures/masks/mask.dds`, 256 × 512 R8G8: hard strokes, a gradient pair, soft blobs), chosen, turned and mirrored per cell by a 2 × 3 transform; an area or a tile may swap the atlas (`BlendMaskOverride`, `GroundMask`). The client lays one material per corner of the 2.5 m grid: a sprinkle first, else a mix material by weight raised by the type's increment for each matching neighbour (0x1415adff0, 0x1415ade70; §9); the renderer blends a cell's corners through at most two of the masks, chosen by a table keyed by the edges the boundary crosses and a hash of the cell (0x14121e4f0, 0x141358900, 0x1421a6ef0; §9) | **Per corner as PoE2's client picks it** (§9, "The per-corner floor"); the splat's floor: the ground pass's splat at 0.25 m from the zone's rules (walls, water, route, noise), §3 |
| Hand-made transitions | The tile mesh's own UV into the same atlas's G (`b`, `c` graphs), no unique texture | Vertex colour × the splat (§4) |
| The blend | Linear, or **height**: each weight ÷ (1 + (h_max − h) / 0.01), renormalised (`GroundInterpolate`, enabled by `PBRGroundBN`); `h` from the normal map's B through a smoothstep | Height blend with `DepthWindow` (`HeightBlend.hlsl`) |
| Macro variation | None in the ground graphs; the variants and their masks are it | `MacroScale`, `MacroStrength` |
| The ground read back | 385 decal, crack, footstep and effect graphs sample the ground texture under them (`SampleTileGroundTexture`, `…Normal…`) | Mesh decals carry their own maps (`decals.md`) |

What follows from it: PoE2's weighted variants and per-cell masks are laid per corner, PoE2's one way (§9). They were
first measured against bombing at the game camera as an option of the splat floor, which no longer exists (§9, "The
A/B"). Bombing goes from a material laid as one of a type's several and stays on a type's only material (§9).

## 9. PoE2's ground variety: weighted variants, laid per corner

**What it is.** A ground type of two or more materials with weights, a weight increment and sprinkles (PoE2's
`materials.mtd`, §8; the increment and sprinkles below). The ground pass picks one material at every
corner of the world's 2.5 m grid by PoE2's rule and the zone seed, and each cell blends its corners' materials through
at most two masks of PoE2's layout, chosen as PoE2's renderer chooses them; PoE2's height blend, `ArpgGroundInterpolate`
(`HeightBlend.hlsl`), goes on top. That is the per-corner floor (below). PoE2 has no other way: it has no splat floor at
all (§8).

**There is no variant floor.** Variants as an option of the splat floor (two to four of its four layers as one variant
group, a code per layer per cell, a mask each chosen by marching squares and a hash of the cell, which was our own
reasoning, not PoE2's choice) are not in the game: PoE2 lays variants only per corner. What PoE2's mask choice needs (a
cell's corners in turn, blend1 and blend2, the materials in the shader's slots) is what the per-corner floor already
carries, so copying it onto a variant floor would only build that floor a second time inside the four-layer splat. Do
not add one: the rules' `variants` key is refused (§3), the splat graph has no variant branch or properties, and the
scatter's atlas bytes are `ZoneFinish.CornerMasks`. What is laid per corner in its place, each keeping its
material's file: the variety squares `VarietyVariants` and `VarietyBoth` (one earth of three materials at 40 35 25,
`GroundExampleScene.VarietyRules`; the second with every slice bombed, `GroundMaterials.Corners(…, bombEverySlice)`) and
both scatter examples (`GroundScatterExampleScene`: brick, and silt as a type of two materials at 60 40). The culverts
slice is per corner too, on the zone's own corner atlas (`T_WC_GroundCornerMasks.png`); its old variant-layout atlas
`T_WC_GroundVariantMasks.png` is read by no floor. The atlas's loading helpers are `GroundCornerAtlas` (tests:
`GroundCornerAtlasTests`). An old layer set may still carry a `VariantMasks` line, which Unity ignores and drops on
its next save.
**Cost:** not measured since the option went. By construction the splat floor
sheds the option's branch (measured, while it existed and switched off, at +0.002–0.004 ms on Low and +0.004–0.012 on
High), and the two variety squares cost what the per-corner floor costs.

**Two pitfalls found on the variant floor** (the culverts test's
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/validation/ground_variants_nqh9.md`), which hold on the per-corner
floor too, since it height-blends every material by PoE2's rule:

- **A material whose height map sits apart from the others wins or loses by height alone.** A layer 0.4 below the top
  keeps 1/41 of its weight: the culverts' grit scan (p50 0.42 against the brick's 0.84) vanished under the brick. Rank the
  material's floor height onto the others' distribution (the culverts' `T_wc_grit_GroundHeight.png`, ranked onto the
  brick's).
- **A builder that writes maps before it sets the floor.** In batch, the map imports (`ImportAsset`, `SaveAndReimport`)
  unload a layer set nothing in the open scene holds, and Unity's `==` then calls it null although its fields still read.
  `GroundCornerAtlas.For` and `Bytes` load such a set, or its atlas, again from its
  asset by its id, and throw `InvalidOperationException` on one destroyed for good, never falling back to the test atlas.

**The weight increment and sprinkles.** Read from the extracted client files
(`metadata/terrain/**/materials.mtd`, 455 files) and the client 0.5.5.10
(the reader 0x142924810, version 5; a ground type
0x142923990; the pick 0x1415adff0 and 0x1415ade70). A ground type in the `.mtd` is:

```
"Name" <mix count> <sprinkle count>          (the area's main floor has no name)
"<mix material>.mat" ["<doodads>.dlp"]       (one line per mix material)
<weight> <weight> ... <increment>             (one weight per mix material, then the material weight increment)
<density> <adjacency>                         (only with sprinkles: a percentage, and 1 or 0)
"<sprinkle material>.mat"                     (one line per sprinkle; no weights)
```

The Mausoleum of the Praetor's crypt floor (`gallows/act1/1_8/materials.mtd`): `2 1`, CryptFloor02 and 03, `3 2 4`,
`15 0`, CryptFloor01. Act 1's riverbank (`1_1`): `3 2`, MuddyBank01–03 at `40 35 25 32`, two puddle sprinkles at `15 1`.
Over the 1,433 weighted types the script parsed (a later recount, 2,444 types, counts each line: reference §14.8; a few
lines with doodads after a sprinkle were skipped), the increment is 32 on 570, 16 on 409, 10 on 137, 1 on 93, 20 on 89; on
two-material types 32 (126), 10 (85), 16 (76). 92 types carry sprinkles: density 25 (29), 35 (18), 15 (13), 45 (9);
adjacency on for 65, off for 23.

**The pick, copied from PoE2's client completely** (`GroundCorners.Pick` and `PickCorner`). Read statically from the client 0.5.5.10:
`Docs/Studio/research/technical-art/I_poe2_corner_pick_client.md`
(the sampler, the stream, the scan, the order, with addresses).

- **One corner grid for the whole area**, every entry first none, scanned record by record in the list's order: PoE2's
  sub graphs, the primary graph (the whole area) first, then the secondary graphs and later features in the order they
  were made, each record's corners x0..x0 + w by y0..y0 + h, edges included, row by row, y outer and x inner. A corner
  is picked by the last record that covers it; a record whose clamped corners are one picks nothing. Our zone generator
  lays one graph, so a zone is the whole area alone (`GroundLayout.SubGraphs` holds any sub graph a layout gets).
- **Every draw is the next from one MT19937 stream** (`Mt19937`, `std::mt19937`'s engine and seeding, the seed
  untransformed), through MSVC's `_Rng_from_urng` (`Mt19937.Below`): one 32-bit draw an attempt, kept when r / n is below
  0xffffffff / n or n is a power of two, r % n; n of 0 or 1 is 0 with no draw. A flag makes every draw 0 without drawing:
  PoE2 sets it in hideouts (`Mt19937(seed, zeroDraws)`; no zone of ours sets it). No hash per position.
- **At a corner** (0x1415adff0): with sprinkles and adjacency off, a left (x − 1) or upper (y − 1) neighbour holding any
  of the type's sprinkles sends the corner to the mix with no roll; else `rand(100)` below the density gives a sprinkle,
  picked by `rand(count)` (evenly; no draw for one); else the mix (0x1415ade70): no draw for a single material; each weight
  raised by the increment once for a matching left neighbour and once for a matching upper one (by material, whatever
  its type), `rand(total)`, the first material whose running total passes the draw. Left is west and upper south
  (our own reasoning, not verified: PoE2's x east and y north, z down, to Unity's x and z is a rotation with no mirror).
- **The stream is the layout generator's**, as PoE2's is
  (`I_poe2_corner_pick_client.md` §2): PoE2 seeds one MT19937 at the area's seed for its whole terrain generator, every pass draws from it in turn, a
  failed try re-seeds from the failed run's next output (0x141faaf00), and the pick takes the next draws after the
  generator's last. Ours, on the old generator: `ZoneGenerator` draws every step from one `Mt19937` seeded by the zone seed (try 0; try k by
  try k − 1's next output), through `LayoutDice`: an index by `Below`, a whole number lo..hi by `Between` (PoE2's
  0x141fab0b0), a real in [0, 1) by `NextDouble`, the Twister's own 53-bit `genrand_res53` (two draws; Python's
  `random()`), kept although PoE2's real draw has not been read. The layout records where the
  stream stopped (`ZoneLayout.Stream`, an `Mt19937.Position`: the try's seed and the 32-bit outputs it gave, 183–216 for
  the template zone's first ten seeds), `ToGroundLayout` carries it (`GroundLayout.Stream`) and `GroundCorners.Write`
  resumes it (`Position.Resume`, `std::mt19937::discard`), so a generated zone's corners are the generator's next draws.
  A hand-laid layout's `layout_<seed>.json` hands it on by `"stream": {"seed": s, "draws": n}` (`GroundPassWriter.ReadLayout`;
  a bad entry is refused); ldgen writes none, so the culverts slice's floors keep a fresh
  stream until a layout carries one. **On the new generator the pick is its pass 35 step 8**:
  `Generation/Finish/CornerPick.cs` runs 0x1415ae270 in Core on the live generator stream after passes 24 and 26 and step 5's
  UniqueMesh draws (`ClientFinish.Run`, 0x1415aa880), record 0's own rectangle first and each later record over it, each
  corner keeping its picked line and its `.dlp` list; the ground pass takes `TerrainResult.CornerMaterials` as they are
  (`GroundLayout.PickedMaterials`, §3) and never resumes a stream or picks again. `GroundCorners.Pick` stays the pick of a
  layout no generator laid (the examples, the editor's tools), making the same draws and choices as `CornerPick` where no
  material repeats, and `ZoneLayout.Stream` goes with the old generator. A layout no generator drew for (the examples' hand-made squares, `GroundCornerCells`)
  seeds a fresh stream at the pass's seed: what a generator that drew nothing would hand on.
  **What the one stream changes in the layout** (measured): a step's draws move
  every later step's. Packs draw after the rooms, corridors, tiles and fills, so spreading packs moves no wall, but a
  fill room's draws move the packs, and a retried try depends on how much the failed one drew. A generation draws some 200 outputs, so resuming costs nothing worth measuring.
- **The tiles' types, copied**: PoE2's tiles carry each corner's ground type, and the
  pass reads ours from the placed tiles before the rules (§3, "The tiles' corner types go first"); the rules lay only the
  corners the tiles leave none.

So a corner depends on every draw before it: two passes over different rectangles do not agree on a shared corner
(a hash per chunk of corners would make them agree, and is not PoE2's way). The shares and clumping below hold (the tests).

**What it does** (`GroundCornerPickTests`). A type's materials clump
into patches and keep their shares. Cells that are one material alone: at the culverts' 60/40 with no increment 15.5% (0.6⁴ + 0.4⁴); the crypt floor's 3:2 at increment 4,
39%, still 60/40; 60/40 at PoE2's two-material increments 10, 16 and 32, 20%, 23% and 28% (simulated). The riverbank's
40 35 25: 4.5% at 0, 7.5% at 10, 14% at 32, shares within a point. A sprinkle at 15% with adjacency off lands on about
12% of corners (some tries are barred), and with adjacency on 15%. A sprinkle is one of its type's materials: it blends
through the masks like the mix and scatters its own patterns. No increment and no sprinkles pick each corner by its
weights alone.

**The per-corner floor** (it lifts the splat floor's limit of four layers).
PoE2 lays one material per corner and a cell blends the materials of its four corners, so a cell holds at most four
(0x141355fc0's twelve ground shaders) and a zone any number: a material costs only where it lands. Ours does the same:

1. **Materials** are the slices of the zone's ground arrays (`GroundLayerSet`, any number up to 256, the builder packing
   them as before; the example's `GLS_CornerTest` has seven). A ground type names them by index (§3).
2. **The pass** (`GroundCorners.Write`, from `GroundPass.Run` when the rules lay `types`): on a generated zone each corner's
   material is its generator's pass 35 pick (§3); on a layout no generator laid, each corner's ground type from its tiles
   or the base type (there are no corner rules), the pick above over the whole grid; then each cell's four
   blend as PoE2's renderer chooses it (`GroundCornerMasks.Choose`, below): its materials in the shader's slots
   (`GroundMaps.CornerMaterials`) and blend1's and blend2's codes with the count (`CornerCodes`). The corners themselves
   are kept (`GroundMaps.Corners`, one byte a corner). The mask is still written; no splat.
3. **The shader** (`SG_GroundCorners`, `GroundCorners_float`): one load of the cell's materials and one of its codes,
   at most two mask reads through PoE2's transform and its nested lerps (`ArpgCornerWeights`, below; a material in two
   slots takes both shares), one A sample a material (its repeat,
   porosity and bombing from the floor's material table), PoE2's height blend (`ArpgGroundInterpolate`), then B and the
   variance only where a material keeps weight: at most four A and four B reads a pixel. Wetness,
   puddles, the damp band, specular AA and micro-shadowing are the splat floor's own (`ArpgGroundSurface`, shared).
4. **Bombing** (from the A/B below): a slice that is one of a type's several materials draws once, PoE2's way,
   unless its layer's `AntiTileAsVariant` is on; a type's only material keeps its layer's `AntiTile`
   (`GroundCornerMaterial.AntiTile`, written into the table by `GroundMaterials.Corners`).
5. **Scatter** (`scatter.md` §11): each material line names its `.dlp` layers and the pass keeps each corner's picked line
   (`GroundMaps.CornerLines`); a layer grows in a cell a corner of which picked a line naming it, where that corner's material leads
   the cell's blend as the shader shares it (`GroundCorners.Weights`, doubles, `GroundScatter`).
6. **A generated zone** (`ZoneFinish`): the pass runs on its worker thread; `GroundCornerMaterial.Apply` sets the floor's
   corner maps, rectangle, ground mask and atlas, the one implementation `GroundMaterials.Corners` calls too; the floor's
   table stays the one its editor build gave it.
7. **The example**: the ground example's corner square (`GroundExampleScene.CornerSquareOrigin`, 45 m at x −250 to −205,
   z −190 to −145, left out of the NavMesh, views `CornerViews`): an earth of three materials at the riverbank's 40 35 25
   and 32 with grass sprinkled on 15% kept apart, cobbles of two materials along the west wall and round a pillar, ash in
   a pool. Its batch captures (20 Nov 2026) show the cobbles' two materials patching round the pillar and the earths'
   patches 2.5–7.5 m across with height-broken edges.

**Not drawn on a per-corner floor:** the splat, vertex colour and the grass threshold (worn ground along the route is a
ground type the tiles name, PoE2's way; there are no corner rules). **Cost:** not measured. By construction it reads what the
variant floor of the A/B below read less two mask reads (at
most two, against four), plus one cell load and up to four table loads.

**The mask choice, copied from PoE2's renderer** (`GroundCornerMasks`). Read statically from the client
0.5.5.10 and the extracted shader sources: `Docs/Studio/research/technical-art/J_poe2_ground_mask_client.md`
(addresses, the table, the measurements). Do not choose a cell's masks by marching squares and a hash of the cell: that
was our own reasoning before the client was read, and it is not PoE2's choice.

- **A cell's corners in turn**: c0 (x, y) south-west, c1 (x + 1, y) south-east, c2 (x + 1, y + 1) north-east, c3 (x, y + 1)
  north-west; edge e from corner e to e + 1 (0 south, 1 east, 2 north, 3 west); (x, y) the cell in the pass's grid
  (0x1415aebb0).
- **The chooser** (0x14121e4f0) counts the edges whose corners differ. None: one material. Two: blend1 from the first such
  edge to the last, materials m[first], m[last]. Three: about the one edge e whose corners match, blend2 from edge e + 2 to
  e and blend1 from e + 3 to e + 1, materials m[e + 2], m[e + 3], m[e]. Four (a diagonal of two materials too): blend2 from
  edge 0 to 2, blend1 from 1 to 3, materials m0, m1, m3, m2.
- **The blend** (`GroundGenerateWeights_1a` to `_4a`): lerp(first, second, blend1); lerp(lerp(first, second, blend2),
  third, blend1); lerp(lerp(first, second, blend2), lerp(third, fourth, blend2), blend1). They sum to one, so no
  normalising and no + 1e-6. PoE2's height blend goes on top, as before.
- **Which mask**: a table (0x141358900) keyed by the edge the boundary enters by, the edge it leaves by and a variant 0–2
  for each, 19 masks each in eight orientations (four turns, then a mirror in u with the turns: 0x142f134a0), a later
  insert winning a key: all 108 keys. The variant is a hash of the cell's position per edge (0x1421a6ef0:
  (1979 y + 4259 e + 823 x) mod 3 for the south and west edges; the east and north edges read the neighbour's as 2 − v),
  so both cells beside an edge cross it at the same point. **No draw from the random stream.**
- **The transform** (`GenerateBlendUVs`): the cell centred and scaled to its atlas cell's inner 62 texels
  (1/8 − 2/512 of the height), turned by the orientation's rows, moved to the cell's centre, u doubled for four columns.
  The shader and `GroundCornerMasks.Sample` (bilinear, doubles, for the scatter) do exactly that.
- **The atlas** (`GroundLayerSet.CornerMasks`, PoE2's layout; the test atlas `T_Ground_CornerMasks_Test`,
  `GroundCornerAtlas`, ARPG > Tech Art > Build Ground Corner Mask Atlas): 256 × 512, one channel, its 19 masks at
  columns 0–3 of rows 3–7 (row 3's column 1 and rows 0–2 unused), rows from the texture's bottom in UV. A mask is 1 on the
  corners passed going from its entry edge to its exit edge and crosses each at the variant's point, **0.35, 0.5 or 0.65**
  along the edge from its first corner (measured from PoE2's atlas: 0.348–0.359, 0.487–0.514, 0.642–0.665). Our test masks
  are our own: a curve leaving each edge square, bowed and pushed by noise inside, a step 0.03 either side of the
  crossing at the edges (PoE2's are hard: 10–90% in a median 0.032 of the cell), some softer inside. **Its border is fixed:**
  the gutter and the two texels in from it hold `GroundCornerMasks.EdgeValue` whatever their distance across, so a cell's
  border reads the same from both sides; `GroundCornerMasks.Check` (and `GroundCornerAtlas.Check(path)`) holds any atlas
  to it within 2/255. A zone draws its own corner atlas (the culverts' is `T_WC_GroundCornerMasks.png`).
- **Not copied**: a PoE2 tile's hand-made transitions (ground indices 1 and 2 through its mesh's UV, the `b` and `c`
  graphs), as our tiles carry none; PoE2's atlas mips (ours has none: at the game camera a cell covers some 200 pixels).
- **What it looks like** (batch render at the game camera, 20 Nov 2026: `Docs/Studio/tech/data/ground_corner_masks_2026-11-20/`,
  the corner square's four views and the test atlas): patches with hard, bowed edges, no seam along any 2.5 m cell edge.

**Tests:** `Core.Tests/GroundCornerMasksTests` (the table's 108 keys in PoE2's cells and spot values, the
edge hash's values and each crossing shared with the neighbour, the chooser's cases, the lerps, every key's mask holding
its corners and crossing at its variants through the transform, the atlas's border rules, neighbouring cells agreeing
along every edge of a random grid), `Core.Tests/GroundCornersTests` (`std::mt19937`'s outputs and the client's emulated draws, the sampler's rejection
and power-of-two rule, the zero flag, no draw for one material, the adjacency block taking no roll, the increment by
material and twice for both neighbours, the last record owning a shared corner, a one-corner record picking nothing,
the increment crossing a record's edge one way, the tiles' types laying seven materials in a zone, each
cell's blend as the chooser gives it, the blend summing to one and seamless across every cell edge, determinism, a sub graph
after the whole area, refused types, the generator's picks taken whole and empty corners left empty), `Core.Tests/DeterminismTests.GroundCornerCells`
(ef1a360c9a04522d: silt and mud are the tiles' names), `EditorTools.Tests/GroundCornerRulesTests` (the
`corners` key refused and a type's `values` read past),
`EditorTools.Tests/GroundExampleTests` (the corner square's seven materials and its floor's maps),
`EditorTools.Tests/GiFrameTests` (every graph that lights through URP reads the GI there) and
`Performance.Tests/GeneratedZoneGroundVariantTests.APerCornerFloorDrawsItsCornersAndEachMaterialScattersOnItsOwnTiles`
(a generated zone laid per corner from its generator's pass 35 picks: its floor's maps as the editor's, the picked lines' layers on the
tiles a corner of which holds their material),
`Core.Tests/LayoutStreamTests` (a resumed stream giving the next outputs across the state's refills, the
53-bit real and the inclusive draw against Python and the client, a layout carrying its stream after the last draw, a
retry seeded by the failed try's next output, the corner pick taking exactly the generator's next draws and not a fresh
stream), and `EditorTools.Tests/GroundLayoutStreamTests` (a layout's `stream` entry read and resumed, bad ones refused).

**More tests:** `Core.Tests/GroundCornerPickTests` (the pick's statistics: corners
following the weights, the increment's clumping with the shares kept, the sprinkles' density and adjacency, every corner
the next draws of one stream), `Core.Tests/GroundScatterTests` (a type's two materials each scattering only where it
leads and following its patches), `Core.Tests/DeterminismTests.GroundScatterCornerPlacements` (one
hash in Unity's Mono and .NET), `EditorTools.Tests/GroundVariantRulesTests` (the `variants` key
refused), `EditorTools.Tests/GroundScatterRendererTests` (the scatter example per corner), and
`EditorTools.Tests/GroundCornerAtlasTests` (the corner atlas's loading: a set or atlas an import unloaded is loaded again,
one destroyed for good refused, no set given the test atlas).

**The A/B** (measured 19 Nov 2026 on the splat floor's variant option, which no longer exists; release capture players, RTX 5070 Ti, three
interleaved rounds, four views in each square at the game camera). "Repetition" is the correlation of the frame's fine detail between ground points one 5 m repeat apart, less the
same at four offsets that are not a repeat: 0 means nothing repeats and 1 an exact copy
(`Docs/Studio/tech/data/ground_variety_2026-11-19/repeat_measure.py`).

| Way | Repetition, Low / High (range over views) | GPU over bombing, Low / High | Over plain Lit, Low → min spec (× 5) |
|---|---|---|---|
| Plain (one layer, no anti-tiling) | 0.97 / 0.99 | −0.007 / −0.026 ms | 0.039–0.047 → 0.20–0.24 ms |
| Bombing (as the ground shipped) | 0.57 / 0.59 (0.25–0.94) | — | 0.046–0.053 → 0.23–0.27 ms |
| PoE2's variants, no bombing | **0.38 / 0.38 (0.33–0.42)** | **+0.022–0.024 / +0.048–0.054 ms** | 0.069–0.075 → **0.35–0.38 ms** |
| Variants and bombing | 0.10 / 0.10 (0.07–0.14) | +0.035–0.038 / +0.099–0.103 ms | 0.080–0.088 → 0.40–0.44 ms |

Bombing's patches are about 13.5 m across, and inside one the layer reads one copy, so its repetition swings from view
to view. The variants change every 2.5–5 m. With the option off, the shader cost +0.002–0.004 ms on Low and
+0.004–0.012 on High against the ground without it (a uniform branch); that branch went with the option.

**What follows from it:** a ground type's
several materials draw **without bombing**, PoE2's way: they repeated less than bombing on every view's average (0.38
against 0.58) and were steadier from view to view. A material that is its type's only one **keeps bombing** (0.58 against
0.98 plain). Bombing on top of the variants (0.10, +0.013 ms Low and +0.05 High more) is not drawn by default:
a zone may turn it on per layer (`AntiTileAsVariant`) where a material still shows its repeat once dressed. The
A/B did not cover the doodads and decals PoE2 lays over its ground. Ground scatter weighs each material by its share of
its cell's blend, so each scatters its own patterns on its own patches, as PoE2 gives each variant material its own
`.dlp` (`scatter.md` §4a). The per-corner floor's own cost per tier is not measured here.

**A generated zone**: `ZoneFinish.ApplyGround` sets a per-corner floor through
`GroundCornerMaterial.Apply`, the one implementation `GroundMaterials.Corners` calls too. **Which atlas at run time:**
`ZoneFinish`'s `_cornerMasks` (the zone layer set's own, set by the scene that makes the zone), else the one the shared
floor material already names (set by `GroundMaterials` from its layer set), else the test corner atlas,
generated from `GroundCornerMasks.GenerateTest` off the main thread (the same bytes `GroundCornerAtlas` writes to its
PNG). An imported atlas isn't readable, so its bytes for the scatter (`ZoneFinish.CornerMasks`) are read back from the
GPU once at load (`AsyncGPUReadback`, R8); one that can't be read logs and leaves the scatter on the test atlas's
weighing. Tests: `Performance.Tests/GeneratedZoneGroundVariantTests` (the floor's corner maps as the editor's, materials
past the splat's four scattering on their own tiles by PoE2's coverage rule, a non-readable atlas read back byte for byte).

## 10. PoE2's ground cell, whole

Built from the client 0.5.5.10 as the rendering reference reads it (reference §14.1 to §14.9). This section replaces
§4's per-corner properties and §9's material table and corner codes; §9's corner pick and masks stand.

**The cell model** (`Core/World/Ground/`). `GroundChooser` is PoE2's chooser 0x14121e4f0 whole: from a cell's four corner materials,
their ground indices (0 a, 1 b, 2 c), the tile's centre material, user mask and four edge variants, the cell's kind (PoE2's twelve
engine graphs, `ground_1a` to `ground_3a1c`), its slots, `invert_g_mask` and both engine masks' codes, with the client's three
errors in its own words and the cleared cell (four empty corners, kind 255). Its answers are the client's own: `Tools/poe2/rendering_read/ground/emu_chooser.py` ran
0x14121e4f0 over all 10,854 input classes and `GroundChooser.Cases.cs` holds the 2,371 that draw
(`Tools/poe2/rendering_read/ground/chooser_table.py` writes it from `Docs/Reference/PoE2/rendering/tables/ground-cell-cases.csv`); `GroundChooserTests` holds every
row. The placed tiles' indices, centres, variants and masks are `GroundTiles` (`GroundLayout.Tiles`; none: PoE2's no-tile case).
`GroundCorners.Write` takes the zone generator's own corner pick when the rules name its materials (`GroundLayout.PickedMaterials`
from `GroundPicks.From(TerrainResult)`, `GroundRules.MaterialNames`) and otherwise picks as §9 has it.

**The cell textures** (`GroundCornerMaterial`, the one setter): `_CornerMaterials` RGBA8 (the slots), `_CornerCodes` RGBA8 (R blend1, G
blend2, B the kind, A bit 0 `invert_g_mask`), `_CornerTiles` R16 (the tile mask slice + 1), `_TileMasks` (a Texture2DArray of the
tiles' `GroundMask`s, R engine masks, G painted masks; left unset where no tile has one: only a cell whose tile has a mask reads it), `_CornerMasks` (the zone's atlas; made at run time as
R8G8 with a full mip chain, PoE2's `mask.dds` layout), `_CornerRect`. The material table is RGBAHalf, a column a slice: row 0
(`UVTiling`, `Height_Center`, `Height_Steepness`), row 1 (`NormalLOD_value`, `OcclusionPower`, `Sharpness`, flags 1 HeightBlend, 2
AntiTile, 4 Puddles, 8 WetBlend), rows 2 to 6 `Puddles_BlendGround`'s keys and row 7 `Wetness_BlendGround`'s (eight rows,
two of them for the sludge tint's colour and the wet blend; ten with the rain's, below). A layer set's layer carries the keys (`GroundLayerSet.Layer`: `UVTiling`,
0 meaning 5 m in place of its older `TilingMetres`; `HeightCenter` 0, `HeightSteepness` 1, `HeightBlend` on, `NormalLOD` 0.5,
`OcclusionPower` 1, `Sharpness` 2).

**The shader** (`SG_GroundCorners`, `Include/GroundCorners.hlsl`): one shader for every kind, Lit in the Specular workflow,
PoE2's steps in order: `InitGroundVectors` (tangent world x), `CreateProjectedCoords` (uv = (xz + scroll) × `ground_scale` × 100 × 0.5
× `UVTiling`: 5 m at 0.004), every slot of the kind sampled (`PBRGroundBN` on our arrays: ColourHeight's albedo and occlusion and
NormalAOGloss's normal, height and gloss read from the layer set's own packing (§2; `shaders.md` SH5), the height through `SmoothStep(center, steepness)`, specular 0.04,
the bent normal at mip 4 × `NormalLOD_value` × occlusion^`OcclusionPower`), the kind's weights (engine masks R from the atlas for kinds
1 to 3 and from the tile's mask for 4 to 11; user masks G at the mesh's UV0 and UV1; kind 10 with 1a1b1c's weights), `GroundInterpolate`
(hmax over every slot of the kind, on when any slot's material enables it), `GroundMaterialMulAdd`, then `Engine/specular_wetness_mult`'s
two stages (the frame's wetness target, `water.md` §4; `NormalVarianceToRoughness`; hook 2a of the URP patch) and URP's Lit with
PoE2's bent-normal contact shadow (hook 1 of the URP patch).
The scroll's velocity is URP 17.6's custom motion vector. The ground's area keys are `GroundAreaSettings` (`EnvironmentSettings`,
each frame: `_ArpgGroundScaleMove`, `_ArpgGroundSpeed`; the factor 0 while the game's time is stopped, a provisional choice).
*Check:* `GroundShaderGraphTests`, `GroundShadingTests` (the C# twin `GroundShading`: the curve, the height blend, the UV and scroll,
the wetness curves, the specular AA, the tiles' kinds, the generator's picks), `GroundChooserTests`, `DeterminismTests`' two ground hashes.

**The scene height map** (`SceneHeight`, `SceneHeightMap`, `Include/SceneHeight.hlsl`): built by `ZoneFinish` from the floor's
triangles over the zone's terrain rectangle as PoE2's writer lays it (0x1412badf0: reference §21.2, read 2): two
16-bit float channels with a full box-filtered mip chain (red the height in metres, green the room index), 10 texels a tile
square while the map is 10,000 squares or fewer and 5 above (0.25 m or 0.5 m), texel i a point sample at walk-grid cell
i × 23 / density, the shader's uv (xz − corner) / size + 0.5 / texels (`_ArpgSceneHeightTexSize`). Ours reads the floor's
triangles where PoE2 reads the walk grid's height, and sinks no unwalkable cell (ledger §31). The same triangles, by tile
square (`GroundSurface`), are what the ground's decals are cut from (`decals.md` §11). The fog's march C stands on its mip 3,
the floor plane where no map is bound.

**Not on the per-corner floor:** the variance arrays and `SpecularFilter` (PoE2's screen-space term instead; a set's `_V` is
written only where a splat floor still reads it, `GroundLayerSetBuilder.ReadsVariance`, so `GLS_CornerTest` has none), the
ground mask's wetness, damp and route channels, porosity, macro variation, the floor's puddles and the shoreline switch, `MicroShadow`
(the bent normal's contact shadow instead). The splat floor keeps them while it is in use.

**Kept differences** (ledger §28): the arrays keep the layer set's own packing (`shaders.md` SH5), read as PoE2's from the same two samples; a cleared
cell draws black with no specular where PoE2 draws nothing (§3); the engine masks' mips come from analytic derivatives (one draw covers many
cells); the culverts dressing's corner file keeps its count in `cell_codes`' B.

**PoE2's per-material wetness** (`Include/GroundPuddles.hlsl`, the twin `GroundShading.WetBlend` and
`Puddles`): `Wetness_BlendGround` (21 nodes) and `Puddles_BlendGround` (115 nodes, 130 links), read whole from the client 0.5.5.10
(`metadata/materials/environment/wetness/wetness_blendground.fxgraph`, `.../puddles/puddles_blendground.fxgraph`), run inside each
slot after `PBRGroundBN`, in the client's `.mat` order (`PBRGroundBN > Wetness_BlendGround > Puddles_BlendGround` in all 20 materials
that chain both), before the slots blend; neither reads the wetness target. The wet blend lerps albedo towards sat(albedo x (1 − Albedo
Darkness)) and gloss towards sat(FitRange(gloss, 0, 1, Gloss_Min, Gloss_Max)) by Wetness Amount (0.25, (0.5, 1), 0.5). The puddles: a
slope mask from the vertex normal through `ground_1a`'s TBN basis (`Transform(n, TBN).z` = n.z² − n.y² / √(n.y² + n.z²) in PoE2's
axes: 1 flat, cos² across x, cos 2θ across PoE2's y), fitted over 1 − tolerance ± 0.05; the puddle = sat((1 − SmoothStep(size, h)) x
slope), the wet band round it and the sludge mask by their own curves; albedo by the base, puddle and band darkness, the sludge colour
lerped by its alpha against the albedo and by 0.75 against the occlusion (indirect colour w); the TBN normal lerped towards (0.2176,
0.2176, 1); gloss refitted, lerped to Puddles_Gloss_Amount and in the band to lerp(edge + gloss, edge + 0.5, 0.5), unclamped as the graph
leaves it. `Sludge_Albedo_Tint` is used as written: its parameter has no `srgb` key and the client's parameter reader (0x1412c6af0)
reads only `value`, `path` and `srgb`, never the colour picker's `layout.unit`. A layer turns them on with `Puddles` and `WetBlend`
(`GroundLayerSet.Layer`, each key at its graph's default). A puddle needs a height curve that isn't flat: with the default (0, 1) every
height above about 0.003 is 1, so no water stands (the corner square's mud takes centre 0.5, steepness 0, the curve's identity).
*Check:* `GroundPuddleTests`.

**PoE2's rain ripples, `RainAdd_Ground`** (`Include/GroundRain.hlsl`, the twin `GroundShading.RainAdd` and
`RainField`): read whole (35 nodes, every one at Texturing_Init), run in its material's slot last, after the puddles, as the client's chains
order it (`PBRGroundBN > [Puddles_BlendGround >] RainAdd_Ground`). Flag 16, row 8 (`Base_Ripple_Scale` 0.004 a wu, `Phase_Interval` 2 s,
`Puddle_Multiplier` 2, `Ripple_Intensity` 1) and row 9 (`Flow_Direction`, `Use_PuddleMask`, the mask's slice of the floor's
`_PuddleMasks` or −1): the table is ten rows. Two ring layers half a period apart on our ripple field `T_RainRipple` (`RainRipples`: PoE2's
256² RGBA8 with mips and channel roles, our drops, beside the water's lookups, an ordinary git file), w = sat(3 h), albedo towards
× 0.25 and gloss + 0.45 by w, the ripple normal added; inside the puddle mask the field is larger and faster. **It reads no rain key**: the
area's rain keys drive only the screen-space streaks, so a material with the graph ripples all the time, as PoE2's do. A layer turns it on
with `Rain` (`GroundLayerSet.Layer`: the keys, `UsePuddleMask` and its readable `PuddleMask`, packed by `GroundMaterials` into
`T_Ground_<floor>_PuddleMasks`). *Check:* `GroundRainTests`, `GroundExtrasFrameTests.RainAddGroundRingsAFloorAndLeavesOneWithoutPlain`.

**A sub graph's shared material**: the `.mtd`'s optional quoted path after its version line (`MtdFile.SharedMaterial`)
is appended to every cell of the sub graph after the wetness graph, so its roots fall in by stage round `specular_wetness_mult`'s. Ours: a
floor variant written for the recipe (`SurfaceShaderGraphs.BuildGroundCornersShared(recipe)`: `Surface/GroundShared/GroundCorners_<name>.hlsl`
defines `ARPG_GROUND_SHARED_BEFORE_FINAL`, `_FINAL` and `_LIGHTING`, the hooks `GroundCorners.hlsl` leaves, with the recipe's values written
in, and `SG_GroundCorners_<name>.shadergraph` over it). Numbers and pixel stages only. None of the client's 455 `.mtd` files names
one; the example is `R_GroundShared_Example` (wetness_blend at Albedo Darkness 0.8). *Check:*
`GroundExtrasFrameTests.AFloorWithItsSharedMaterialDrawsItAfterTheWetness`.

**The footstep's material, `WalkableGroundMaterialOverride`**: a tile set key that is never drawn: the material a
footstep plays over the sub graph's whole rectangle, ahead of the tile's own and the ground's (`Game.Core.FootstepMaterial.At`; the last
sub graph holding the point decides). The footstep player that reads it is gameplay code, not part of the ground. *Check:* `FootstepMaterialTests`.

**The masked tiles**: the corner square (`GroundExampleScene`) carries three tiles with PoE2's tile data
(`CornerSquareTiles`: ground indices b and c on inner corners only, the client's error otherwise; edge variants; a centre material; the
square's tile mask `T_Ground_CornerSquare_TileMasks`, one 256 x 512 R8G8 slice with its 10 mips, R the test atlas's engine masks, G a
painted mask), each on `Mesh_GroundTile_7_5m_Masked` (UV0 for mask b, UV1 a quarter-turn for mask c), so the floor draws all eight
masked kinds (4 to 11). *Check:* `GroundExampleTests.TheCornerSquaresMaskedTilesDrawEveryTileKind`.

**Built on the cell:** grass on the client's model (`scatter.md` §9, §10), decals (`decals.md` §11), the scatter on the picked
`.mtd` lines and its weights on masked tiles (`scatter.md` §11; the tiles' masks on the CPU, `GroundTiles.Masks`).
