# The kit system: kit template and micro-shadowing

What it is for: the kit material template and direct-light micro-shadowing. There is no occluder fade, character
silhouette or foliage reveal: PoE2 has none, so do not add one; PoE2's roof fade, see-through
cut and outline are in `occlusion.md`. The kit is built; two parts are built differently from their first design (§5). Rules it follows: SH1–SH2, SH7–SH8,
C1–C4, C9–C11, C13 (`shaders.md`, `constraints.md`).

Where the rest lives:
- the game's rules for kit pieces (the 2.5 m module, states, the camera side, form, budgets, the conform step):
  `Docs/ArtStandards.md` §2, EA8 to EA15 and EA29;
- PoE2's material model the kit's recipes sit on (`material-model.md`): `Docs/Reference/PoE2/rendering/04-materials.md`;
  what differs and why, `Docs/Reference/PoE2/rendering-ledger.md` §24; the design,
  `Docs/Studio/tech/rendering_design/02-materials.md`;
- PoE2's see-through cut and roof fade (§4): `Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`; ledger §33; the
  design, `Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md`;
- PoE2's walk grid and a tile's baked planes (§11): `Docs/Reference/PoE2/zone-generation/18-walkability-and-spawn.md`
  §1.3 to §1.8 ("part 18" below) and `Docs/Reference/PoE2/zone-generation-design.md` §3.3.

## 1. What it is

One Shader Graph for every kit piece and prop (`SG_KitLit`). A piece keeps its own tiling surface on its mesh UVs and
stays clean in its textures; the shader puts it into the zone:
- **edges** wear lighter (or to bare metal) and **cavities** gather grime, from masks in vertex colour or a baked mask;
- every **placement** differs a little in hue, value and wear, from a hash of where it stands (no property blocks);
- **silt, moss or dust** settles on up-facing surfaces (ledges, wall tops), taken from the zone ground's own layers;
- the **foot** darkens in a contact band and the floor's layer rises into the joints, so walls grow out of the silt;
- a zone **waterline** soaks everything below one world height and leaves a dried tide mark above it, unbroken from
  piece to piece;
- **wetness**, **emission** for light-carrying props, and **micro-shadowing**: AO shadows the sun, not only ambient;
- a marked **occluder** takes PoE2's see-through cut (`occlusion.md` O1).

Beside it stands the **foliage card** (it has no push or squash: PoE2's grass has no reveal).

## 2. The parts

| Part | Where | Notes |
|---|---|---|
| Kit surface | `Assets/Game/Art/Shaders/Include/KitLit.hlsl` → `SG_KitLit` (Lit, opaque, alpha clip, world-space normal) | written by `Editor/VfxGraphs/SurfaceShaderGraphs.BuildKit` (ARPG > Tech Art > Build Kit Shader Graph) |
| Shared includes | `WorldHash.hlsl` (placement hash, hue/value shift), `MicroShadow.hlsl` (also in the ground), `SeeThroughFade.hlsl` (the Occluder key's cut), with the ground's `HeightBlend`, `Wetness`, `GroundNoise` | one owner function each (SH1) |
| Templates | `Assets/Game/Art/Materials/Kit/M_Kit_Stone`, `M_Kit_Metal`, `M_Kit_Wood` | parents; `Editor/Kit/KitMaterials` makes variants (`KitMaterials.Variant`) |
| Kit surfaces | a `GroundLayerSet` (same asset and packer as the ground: one slice per surface) | `Assets/Game/Art/Kit/Sets/GLS_KitTest` (CC0 castle wall slates, rusty metal 02) |
| Zone state | `Game.Presentation.SurfaceGlobals` (one per zone): the waterline `_ArpgWaterline` (there is no weather float `_ArpgWetness`: wetness is the frame's target, `water.md` §4) | `[ExecuteAlways]`, so dressing in the editor shows it |
| See-through cut | `Game.Presentation.PlayerPositionGlobal` on the game camera writes `_ArpgPlayerPosition` once a frame; `Game.Core.SeeThroughFadeMath` mirrors the shader's maths (unit-tested) | `occlusion.md` O1 |
| Foliage card | `FoliageCard.hlsl` → `SG_FoliageCard` (Lit, alpha clip, two-sided), `M_Foliage_Template` | wind and the indirect grass path come with the foliage system (SH13) |
| Example | `Assets/Scenes/Tech/KitExample` and its plain-Lit twin `KitExample_Plain` (ARPG > Tech Art > Build Kit Example Scene); test meshes from `Editor/Kit/KitTestMeshes` | test content only |

## 3. How to use it

1. Pack the kit's surfaces into a layer set (Create > ARPG > Ground Layer Set; ARPG > Tech Art > Build Ground Layer
   Set). Sources in the house packing (albedo, height, normal, mask G AO / A smoothness). The packer **normalises AO**
   whose 95th percentile sits below 0.9 (logged), because micro-shadowing reads AO as "how open": a map baked with a
   long reach (PolyHaven's castle wall slates: 0.62) otherwise blacks out whole walls.
2. Make a Material Variant of `M_Kit_Stone`, `M_Kit_Metal` or `M_Kit_Wood` (`KitMaterials.Variant` does it in code),
   point it at the surface slice and at the **zone's ground set** (`KitMaterials.ApplyGround`): accumulation and the
   foot read the ground's layers.
3. Bake masks into **vertex colour** (R edge wear, G cavity, B grime by hand, A emission mask) and leave `MaskSource`
   at 1. Hero pieces with sparse meshes use a mask texture (`MaskSource` 2). Meshes without colours: `MaskSource` 0.
4. Mark occluders: `Occluder` 1 on a variant used for pillars, tall camera-side walls and tall props (the layout's
   "Fades / reveals" column says which). Everything else leaves it 0.
5. One `SurfaceGlobals` per zone: its waterline height (wetness is the frame's target, `water.md` §4). A piece above the water opts out
   with `Waterline` 0.

| Property | Range | Meaning | Default (stone) |
|---|---|---|---|
| SurfaceA, SurfaceB, SurfaceLayer | arrays, slice | the piece's surface from its layer set | — |
| Tiling | repeats per UV unit | UVs in metres: 1 / metres per repeat | 1 |
| NormalStrength, Metallic, Porosity | 0–2, 0–1, 0–1 | detail normal; metal; how much wetness darkens it | 1, 0, 0.6 |
| MaskSource, MaskMap | 0 / 1 / 2, texture | none / vertex colour / baked mask (R edge, G cavity, B grime, A emission) | 1 |
| GroundA, GroundB, GroundTiling | arrays, m ×4 | the zone ground's layer set | — |
| AccumLayer, AccumAmount, AccumMaxHeight | layer, 0–1, m | what settles on up-facing faces, how far down the slopes, up to what height above the pivot | 1, 0, 10 |
| BlendLayer, BlendHeight, DepthWindow | layer, m, 0.01–0.5 | the floor's layer rising into the foot, how high; the height blend's softness | 1, 0, 0.15 |
| GrimeColor, GrimeHeight, GrimeStrength, CavityGrime | colour, m, 0–1, 0–1 | the contact band at the foot and cavity grime (a multiplier) | (0.74, 0.7, 0.63), 0.6, 0.5, 0.5 |
| EdgeWear, EdgeColor, EdgeMetallic | 0–1, colour (A = amount), 0–1 | edge wear and what it reveals | 0.4, (1, 0.97, 0.92, 0.6), 0 |
| HueVariation, ValueVariation, WearVariation | rad, 0–0.3, 0–1 | per-placement spread from the world hash | 0.08, 0.08, 0.25 |
| Wetness, Waterline, SiltColor | 0–1, 0–1, colour (A = amount) | own wetness; how much the zone waterline shows; the tide mark | 0, 1, (0.84, 0.8, 0.7, 0.95) |
| EmissionColor, EmissionIntensity | HDR, 0–50 | emission × intensity × mask A; lighting reads `_EmissionIntensity` | black, 1 |
| MicroShadow | 0–1 | direct-light micro-shadowing | 1 |
| Occluder | 0 / 1 | PoE2's see-through cut (`occlusion.md` O1) | 0 |

Colour properties are sRGB: a multiplier colour (grime) of 0.74 is 0.51 in the maths.

**Height above the foot** is measured from the piece's **pivot**: kit pieces pivot at their base (the 2.5 m kit's
convention). A pipe on a wall keeps its pivot on the floor and its axis up in the mesh.

**Foliage card** (`M_Foliage_Template`): BaseMap (alpha-cut card), Tint, Cutoff, ValueVariation (it has no reveal
properties). Vertex colour R darkens toward the root. Cards cast no shadow (C13).

## 4. The see-through cut

There is no occluder fade, silhouette or foliage reveal (PoE2 has none: `occlusion.md`). A kit
material with `Occluder` on draws PoE2's see-through cut (`KitLit.hlsl` → `ArpgSeeThroughFadeClip`): a discard near the
line from the camera to the player, more than 1.5 m short of the player, in colour and the depth passes, never in the shadow caster
(C10). Its recipe ends with `General/SeeThroughFade` (`KitRecipeConverter`).

## 5. Built differently

- **Micro-shadowing.** Two changes from the first design:
  - Sannikov's literal cone (visible when the light is within acos(sqrt(1 − AO)) of the bent normal) blacked out the
    first test wall, whose AO sat near 0.5: texture AO isn't calibrated to a cone. The term is Naughty Dog's fit of
    the same idea, `saturate(|N·L| + 2·AO² − 1)` (the "BRDF micro shadowing" of Uncharted 4, which Unity's HDRP Micro Shadows
    follow too); open surfaces are never darkened.
  - URP's Lit Shader Graph target owns the light loop, so the term is the **main light's**, applied to the albedo, with
    the occlusion handed to URP divided by the same factor so ambient still sees exactly the baked AO. Main-light diffuse
    is shadowed as intended; point lights take the same factor; direct specular is untouched. A per-light term needs
    our own lit target (an Unlit graph with the light loop in HLSL) and is not worth it until a zone shows the
    difference.
- **Masks in vertex colour by default**: no extra texture sample; a mask texture for hero pieces.
- **The ground blend's projection.** Accumulation reads the ground layer on world XZ (the floor's own projection).
  The foot reads it on the vertical plane the face lies in, because an XZ projection streaks down a wall (seen on the
  first test wall); the height blend and the noise hide the change of plane at the corner.
- **The foot is a height contact fade, built the other way round** (checked 10 Nov 2026 against GGG's ExileCon 2026 talk). GGG's fade breaks a mound's edge into separate stones standing out of the paving, by the piece's own
  height map. The kit's foot does the same: the band's weight and the piece's height (surface A's
  alpha) go through `ArpgHeightBlend` against the ground layer's height, so the floor's layer takes the joints first
  and the tall stones last. The two cross where `foot = 0.5 + (piece height − ground height) / 2`: a full-height stone
  holds out for about half the band after its joints have filled, softened by `DepthWindow`
  (`captures/kit/foot_stone_by_stone.jpg`, the wall foot of `foot_and_microshadow_low.jpg` enlarged). It needs what
  GGG's needs: a height map with clean separation between stones and joints. Two differences, both because a kit
  piece is opaque and writes depth (C9), so it can't read the ground behind itself as GGG's faded surface does:
  - it blends **to** one layer of the zone's ground set (`BlendLayer`) instead of fading out to show the real floor,
    so the foot shows that layer whatever the floor's splat, route wear or puddles show at that spot;
  - the band is measured from the piece's **pivot**, not from where the piece meets the ground, so it is level and
    doesn't "respond automatically", as GGG's does, when the geometry under it changes.
  On a flat tile floor with pieces pivoted at their base the result is the same as GGG's. The limits are in §9.

## 6. Costs

Samples per pixel: surface A and B 2; + mask texture 1 (`MaskSource` 2 only); + accumulation 2 on up-facing pixels;
+ foot blend 2 within `BlendHeight`. Most wall pixels take 2; a wall foot or a ledge 4. Micro-shadowing, the waterline,
the hash and the see-through cut are ALU only. Alpha clip is on for every kit material (the cut needs it): with depth priming the
clip runs in the prepass only, and the colour pass tests depth Equal.

Measured cost: §7.

## 7. Measured cost per tier

Measured 25 Oct 2026 on the RTX 5070 Ti in the release capture player, 1080p, two rounds (identical to 0.002 ms). The
example scene against its plain URP Lit twin (walls, pillars, pipes and crops on URP Lit with the same textures) at the
harness's four capture points; at the busiest one (p0, the north-east corner) kit pieces fill about a quarter of the
screen. The kit numbers include micro-shadowing, the waterline, the hash and the branch of the occluder fade the template had when measured (the see-through cut now
stands in its place and is not measured: `occlusion.md`).

| Tier | Frame GPU ms, kit (p0–p3) | Plain Lit | Kit's extra at ~25% of the screen | Per full screen of kit (×4) | Min-spec estimate, full screen (×5) |
|---|---|---|---|---|---|
| Low (0.75 scale) | 0.29–0.35 | 0.28–0.35 | 0.00–0.01 ms | ≈ 0.04 ms | ≈ 0.2 ms |
| High (1.0) | 0.43–0.54 | 0.42–0.53 | 0.00–0.02 ms | ≈ 0.08 ms | ≈ 0.4 ms |

Within `budgets.md` §1's lines (kit ≤ 1.0 ms, micro-shadowing ≤ 0.1 ms over it, estimated). Draws: every kit piece is
drawn by the GPU Resident Drawer (`brg_draws`; no SRP Batcher fallbacks); the example's five kit materials make 21 BRG
draws at p0 against the twin's 15 with two materials, so variants cost draws and SetPass stays flat (19–21). Variants:
the graph declares no keywords of its own. Not measured separately: the ground's
micro-shadow term (ALU only; re-measured with the ground in the showcase run,
`Docs/Studio/tech/perf_report_2026-10-26_showcase.md`).

## 8. Acceptance evidence (`Docs/Studio/tech/captures/kit/`)

- **Kit test 1** (five placements differ, one batch): `hash_variation.jpg`, the north run as rendered beside each
  piece's hash shown as colour (every copy its own); no property blocks (C1); one material, drawn by the drawer (§7).
  The default spread (±8% value, ±0.08 rad hue) is subtle once tonemapped: raise it per material where the look needs it.
- **Kit test 2** (the foot grows out of the silt): `foot_and_microshadow_low.jpg` (the dry east run and the north
  run, low view), `walls_game_camera.jpg`; `foot_stone_by_stone.jpg` (its wall foot enlarged: the sand fills the
  joints and single stones stand out of it, §5).
- **Kit test 3** (waterline continuous across pieces): `waterline_tide_red.jpg` (the tide mark tinted red for the
  test, running unbroken across three piece joints).
- **Kit test 4** (accumulation 0 gives the clean piece): the clean variant beside the run (`clean_vs_dressed.jpg`).
- **Micro-shadowing test** (on/off under a low key light): `microshadow_off_on_low.jpg`, `microshadow_off_on_game.jpg`.
- The captures `fade_*.jpg`, `silhouette_*.jpg` and `crop_reveal_off_on.jpg` in that folder show the occluder fade, the
  silhouettes and the foliage reveal, which are no longer in the game.

## 9. Known limits and next steps

- The tide mark's colour and the grime colours are look values, tuned per zone.
- The foot's band is level and shows one ground layer (§5). A piece standing across a step or on a slope, one sunk
  into the floor, or one on ground that shows another layer there, gets a band at the wrong height or of the wrong
  material: keep `BlendHeight` low on such pieces, or cover the join with a mesh decal (`decals.md`), which does read
  the real ground. A band that follows the real ground needs a ground height the shader can read (a per-tile height
  map, or a distance baked per vertex by the dressing builder): not built, nothing needs it yet.
  §10's floor-height map is the planned answer.
- The roof fade (`occlusion.md` O3) is built: a roof's recipes take `roofsection`; no zone has one yet.
- Wind and skill interaction on foliage come with the foliage system.


## 10. Weathering by world height (planned)

**What the method asks.** The conform step's fourth step weathers every piece "in the kit shader, by world height and
position: waterline, wetness, silt, grime, moss, the same on every piece" (`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md`
§2). It is
what makes pieces from a generator, a scan, Meshy and an SDF read as one place. The method's test on one culvert tile did it in
Blender with one node group on every piece, `WC_Weathering` in
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/scripts/wc_blender.py`; that group is the stand-in,
not the spec (its numbers are look values for one tile).

**What the kit already has, and what this adds:**

| Part | `WC_Weathering` (Blender) | The kit today (§1–§3) | What §10 adds |
|---|---|---|---|
| Wet and darker below the water, glossier | below a tide height ±5 cm: colour × 0.5, roughness 0.35 | the zone waterline, `_ArpgWaterline` from `SurfaceGlobals`: a world height, soaked below it, unbroken across pieces | nothing: already world height and zone-wide |
| A mark at the waterline | a 3 cm dark line | a dried silt tide mark above it (`SiltColor`) | nothing; its colour stays a look value |
| Damp grime rising from the floor | 0 to 0.9 m of world height, broken by noise | the contact band, `GrimeHeight` (0.6 m) from the piece's **pivot**, set per material | the band measured from the **floor**, and its height, strength and colour set once per zone |
| Mineral runs down vertical faces | noise stretched about twelve times along the height, on faces near vertical, from 0.5 m up | none | new: `ArpgValueNoise` (`GroundNoise.hlsl`, ALU) stretched along world Y on near-vertical faces, under a zone amount × the material's |
| Silt where the water left it | (the floor's own material) | accumulation on up-facing faces from one ground layer, up to `AccumMaxHeight` above the pivot | the silt band by world height: up to the zone's flood height |
| Moss | none | the same accumulation, one layer a material | a moss band above the silt band, on up-facing and cavity faces; the layer is chosen per pixel by height, so a pixel samples one layer (both only inside the blend between bands) |

**Height above the floor, not the pivot.** A piece derived from a scan or Meshy is pivoted where its conform put it,
and a root mass breaking through a springing hangs from the wall: a band from the pivot lands at a different height on
every such piece. The floor's height under each pixel comes from a **floor-height map** on world XZ that the ground
pass writes beside the splat (`GroundPassWriter`, from the tiles' floor heights; one R16 sample), so the band follows
steps and slopes; a zone with one floor height may set it as a constant instead (ALU only). This also lifts §9's
first limit, the level band across a step. Which of the two a zone uses is to be settled on the ground pass's data when it is built
(our own reasoning, not verified).

**The same on every piece.** The zone's values sit in one `SurfaceGlobals` (a weathering profile asset in the zone's
own folder: its numbers are the zone's look values). A
material keeps one `Weathering` amount (0–1, 0 opts out, as `Waterline` 0 does today) and its `Porosity`. With
no profile in the scene the per-material values of §3 drive the kit as they do now, so the examples and the existing
variants look as they did. Per-placement spread still comes from the world hash (C4), never a property block (C1);
the switch is a uniform branch on the profile's flag, no keyword (C11); colour only, so the depth and shadow passes
are untouched (C9, C10).

**Cost** (estimated): one sample (the floor height) and ALU; the accumulation's two samples stay two. About +0.02 to
+0.05 ms for a full screen of kit on Low at min spec, at SH15's rate per sample, inside `budgets.md` §1's kit line.
On every tier: it is part of the look, so no tier drops it.

**Acceptance**: the bands run unbroken across three pieces with different pivots (one hung from a wall) and
across a 0.5 m floor step; a piece with `Weathering` 0 is clean; the cost per tier is measured with
`Tools/perf/compare.py --cost-of` and recorded in §7. The triplanar mode for derived pieces is `shaders.md` SH15, planned
with it.

## 11. A kit tile's planes: the import step

PoE2's generator builds its walk grid from each laid tile's own planes (pass 20; part 18 §1.3 to §1.8): a value a cell, 23 x 23 cells a
2.5 m tile, walk in the low nibble and projectile in the high (0 blocked, 1 to 4 cells from a blocked one, 5 open), and the tile's doodad
mask (cell map 5), all baked in the `.tdt`. So a kit tile carries them too, made from the piece itself:

- **Label.** A kit tile is a prefab labelled `arpg-tile-WxH` (its size in tiles: `arpg-tile-3x3`, the standard; `arpg-tile-1x1`, the
  second grain). Its pivot is the tile's corner (0, 0) on the floor, its footprint running +x and +z (PoE2's tile frame through
  `PoE2Units`: PoE2's +y is Unity's +z). The label and the pivot are our own convention, not verified against PoE2: the client holds
  the baked planes, not the tool that wrote them.
- **The bake** (`Assets/Game/Editor/Kit/TilePlaneBake.cs`; ARPG > Tech Art > Bake Tile Planes): the prefab stands alone in a preview
  scene, each cell's centre is cast down on its own colliders, and a solid surface more than 0.1 m above the floor blocks walking there,
  one 1.2 m or more blocks projectiles as well (Docs/ArtStandards.md §1: a low blocker stops walking, a tall one sight); a trigger named
  `DoodadMask` marks the doodad mask under it. The walk and projectile values are the blocked cells' distance field
  (`TileBaker.DistanceField`), and `TileBaker` (the one the greybox fixtures use) writes them, the mask and the kit author's key
  fields (edges, corner grounds and heights, tag, `.tgt`, `.tmd`) as a version 15 `.tdt` beside the prefab
  (`<name>.tdt`). A blocker at a tile's edge casts the client's 4-cell skirts over its neighbours (the baker's default).
- **The validator** (T1's `ARPG > Validate > Environment`, `EnvironmentValidation`): a prefab labelled `arpg-tile-WxH` fails without its
  `.tdt`, with one that doesn't read, whose size isn't the label's, whose subtile count isn't W x H, with a subtile carrying neither its
  uniform flags nor a plane ("no planes"), or whose planes the walk grid's builder refuses (`TileBaker.Rebuild`).
- **What is not here:** heights (the baker writes none: subtile flag 2), the UniqueMesh numbers and the other cell maps (rendering's or
  unread), and the piece catalog that names a `.tdt`'s prefab in the game.
- *Check:* `TilePlaneBakeTests` (EditorTools: a floor, a low kerb, a tall pillar and a mask trigger cast into the right cells; the baked
  planes rebuilt through the walk grid cell for cell; a tile without planes, an unreadable file, a missing file and a wrong size refused).
