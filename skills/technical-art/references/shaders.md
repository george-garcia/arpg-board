# The shader library

Where the rest lives (paths in the game repository):

- PoE2's materials, graphs and shader builder as read from the client: `Docs/Reference/PoE2/rendering/04-materials.md`,
  `04b-node-library.md` and `05-shaders.md` ("reference 04 §4.x" below).
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §24 (the material model).
- The design: `Docs/Studio/tech/rendering_design/02-materials.md`.
- Each system's own reference, ledger and design pages are named in its file of this skill (`ground.md`, `kit.md`, `decals.md`,
  `water.md`, `fog.md`, `material-model.md`).

`Assets/Game/Art/Shaders/` also holds hand-written HLSL shaders from the placeholder maps (`CryptGround` and the VFX shaders among
them), and `SG_VfxIce` calls `VfxIce.hlsl` (built by `Editor/VfxGraphs/SharedShaderGraphs`). They keep working for the placeholder
maps and go with them; the library below is built new. Read them only to learn what the pipeline already wires (DepthNormals smoothness for
SSR), never as the look.

## Rules

**SH1. Shader Graph for every lit surface; the maths in shared HLSL includes.** Shader Graph generates every URP pass
(Forward, DepthOnly, DepthNormals, ShadowCaster, GBuffer, Meta), keeps the `UnityPerMaterial` layout the SRP Batcher
needs and compiles the DOTS-instancing variants the drawer needs, and it follows URP's pass changes across upgrades —
6.4 broke all compatibility-mode code (Unity's upgrade notes; that Shader Graph shields us from such changes is our own reasoning, not
verified). Custom Function nodes call one include per
concern in `Assets/Game/Art/Shaders/Include/` (built: `GroundLayered.hlsl`, `HeightBlend.hlsl`, `Wetness.hlsl`,
`GroundNoise.hlsl`, `KitLit.hlsl`, `WorldHash.hlsl`, `MicroShadow.hlsl`, `FoliageCard.hlsl`,
`SceneDepth.hlsl`, `DecalProjector.hlsl`, `ParallaxRubble.hlsl`, `ContactFade.hlsl`, `FlowMap.hlsl`, `Water.hlsl`,
`NoiseMist.hlsl`, `ScreenspaceFog.hlsl` (PoE2's two fog marches, their light and the full-screen quad, included by the hand-written
`Fog/ScreenspaceFog.shader` and `Fog/ScreenspaceFogFlat.shader`: `fog.md`), `ScatterWind.hlsl` (PoE2's wind and push on waving scatter, `scatter.md` §6b), `EffectFades.hlsl` (PoE2's effect fades and depth biases, included by the effect shaders: `effects.md` EF3) and `DepthDistance.hlsl` (PoE2's DepthDistance and SmoothStep nodes, shared by `ContactFade.hlsl` and `EffectFades.hlsl`), `WorldSpaceTargets.hlsl` (PoE2's wind, burn and walkability readers: `effects.md` EF8), `SplineLut.hlsl` (PoE2's spline table `spline_lut`, bound by `SplineTable`: `scatter.md` §10's burn glow; `Game.Core.SplineLut` builds its tracks as the client does); `HexTiling.hlsl`, the hexagon grid and hexagon flow for flowing effects, included by no shipped
shader yet). The graphs are written
by `Assets/Game/Editor/VfxGraphs/SurfaceShaderGraphs.cs` (that assembly is the one with Shader Graph's internals). Hand-write only the indirect grass shader and full-screen render
graph passes. Graphs are generated from code where a builder exists (as `SharedShaderGraphs` does), so a rebuild is
deterministic (`Docs/Engineering.md` §7). *Check:* no new hand-written lit shader; each include has one owning function.
**A new surface is a recipe over PoE2's graphs** (SH17, `material-model.md`): its Shader Graph is
generated per combination by `SurfaceShaderGraphs.WriteCombination`, never written by hand; the SG_* templates above stay in use until
their materials are converted to recipes.

**SH2. Material templates are parent materials; instances are Material Variants.** One parent per surface class
(`M_Ground_Template`, `M_Kit_Stone`, `M_Kit_Metal`, `M_Kit_Wood`, `M_Decal_<Family>`; water is a recipe, SH17) with the
shader, keywords and defaults locked; a zone's materials are Material Variants that override only the open properties
(Material Variants inherit, lock and push up; editor-only, no runtime cost). Every 0–1 parameter is clamped
0–1, every size in metres (Sannikov clamps all shore parameters to 0–1).
*Check:* the validator fails a material whose shader isn't a template's.
**Being replaced** (PoE2 has no material inheritance, reference 04 §4.9): a recipe (`.amat`, SH17) lists a base graph and
tweak graphs instead; no new Material Variant of a template is made. Every kit Variant has its recipe beside it (ARPG > Tech Art >
Convert Kit Materials to Recipes: `KitRecipeConverter`, the kit's graphs `Arpg/Kit*`; `MaterialModelTests` fails a stale one), and
the piece validator takes a recipe's material as its own template. The Variants and `SG_KitLit` go when the zone's prefabs point at
the recipes and the occluders have PoE2's see-through fade graph (`occlusion.md` O1).

**SH3. Ground is world-XZ planar, never mesh UVs.** One planar projection (not triplanar) per layer; the normal map's
XY swizzled into world XZ and blended with the mesh normal; tangents don't matter, so mirrored tiles can't flip the
lighting (our own reasoning, not verified; PoE2 ground meshes carry no UVs). Triplanar only where the UVs are a bake's and not in metres: rocks, cliffs and the pieces
derived from scans, image-to-3D and SDF (SH15). *Check:* the ground's 3×3 mixed-rotation floor shows no seam at any tile edge (`ground.md`).

**SH4. Height blending with an exposed depth window.** One HLSL function blends four weights in a float4: each
layer's height plus its splat weight, max minus the window, renormalised; lower layers settle into the gaps of higher
ones first (Diablo IV blends many tiling layers). The window is a material float. The same
function drives ground, mud banks and water edges. *Check:* the ground's depth-window test (0.05 vs 0.3 window; `ground.md`).

**SH5. Two textures per layer.** A = albedo RGB + height A (BC7 sRGB); B = normal XY, AO, smoothness (BC7 linear,
imported as Default, Z rebuilt). Four layers: 8 samples plus splat and macro noise, 10 per pixel (our own count, not verified).
Layers in two Texture2DArrays (A and B), so 2 samplers instead of 8 (the Sample Texture 2D Array node exists in Shader
Graph 17.6). Test BC7 normals against BC5 on a real ground before locking; fall back to three textures for
the two most visible layers if BC7 bands. The source textures' house packing (mask R metal/porosity, G AO, B
curvature/height, A smoothness) is the **source** format; the Texture2DArray builder repacks it (`tools.md` T4).
*Check:* the ground's sample count in the generated code; a BC7/BC5 capture pair.

**SH6. Anti-tiling on every ground layer and grass.** Texture bombing or stochastic sampling; GGG: "no tiling in 3
texture lookups". Plus a world-space macro variation of 30–60 m on value and smoothness.
*Check:* no repeat visible across a 1080p screen at the game camera, measured as below and not by eye.
**Bombing, not hexagons** (`Docs/Studio/tech/hex_blending_check_r1.md`): hexagon tiling
(from GGG's ExileCon 2026 engine talk) was tried against bombing on the ground example and costs +0.10 ms a full screen on High and +0.035 on
Low (about +0.18 at min spec) for no less repetition at the game camera, and no ground graph in PoE2's extract uses a
hexagon node (the client extract, build 0.5.5.9, `Docs/Studio/tech/data/hex_blending_2026-11-18/poe2_nodes.md`).
**How PoE2's ground avoids tiling** (the client extract and the client 0.5.5.10,
`Docs/Studio/tech/data/poe2_ground_water_2026-11-19/README.md` §2, `ground.md` §8): with **no per-layer anti-tiling**.
Each ground material reads its colour-height and normal once, world-projected at a 5 m repeat (`area.ground_scale` 0.004
× the graphs' 0.5). The variety is in the blend: an area gives a ground type three to six variant materials with weights
(`materials.mtd`: Act 1's riverbank 40 35 25), and every 2.5 m cell blends up to four of them through one cell of a 4 × 8
atlas of 64-px transition masks, turned and mirrored per cell, with a height blend (each weight ÷ (1 + (h_max − h) / 0.01))
on top; tile artists paint further transitions through the same atlas on the tile mesh's UV.
**The call per layer** (`ground.md` §9,
`Docs/Studio/tech/ground_variety_check_r1.md`). It was measured on the ground template's `VariantBlend` option, PoE2's cell blend
through our own test atlas with its height blend: a ground type laid as weighted variants (the rules' `variants`). That option is gone:
the per-corner floor (`SG_GroundCorners`) is PoE2's one way, and the call per layer holds there. The A/B measured
repetition at the game camera: the correlation of fine detail one 5 m repeat apart, 0 none and 1 an exact copy. A plain
layer read 0.98, bombing 0.58, the variants alone 0.38 and both together 0.10. So **a variant layer draws unbombed** (PoE2's
way: +0.023 ms on Low and +0.05 on High over bombing a full screen, 0.35–0.38 ms at min spec over plain Lit) and **a layer
with no variants keeps bombing**; bombing (AntiTile) may be turned on per variant layer where a variant still
shows its repeat once dressed. *Check:* `repeat_measure.py` (`Docs/Studio/tech/data/ground_variety_2026-11-19/`) on the floor's stills at the game camera. Eyeballing missed it: by eye
bombing "showed no repeat", but one of its four views here reads 0.93, a single copy across the
screen. GGG's "no tiling in 3 texture lookups" most likely describes its `untiling3` node (our own reasoning, not verified: three
lookups is that hexagon node's count), which no ground graph uses.

**SH7. Wetness is a state of the same material.** A global `_Wetness` times a splat or vertex channel: albedo darkens
non-linearly (mid-tones most) by a per-layer porosity, smoothness rises, F0 stays ≈ 0.04; puddles fill where layer
height is under a water level, flattening the normal by depth and taking smoothness to ~0.95 (Lagarde;
GGG's "incredibly cheap … wetness shader"; Diablo IV puddles in ruts). Specular anti-aliasing on wet
and glossy surfaces (geometric or normal-variance roughness), because PoE2 ships without TAA and Sannikov is "ashamed of
specular aliasing". The game has no TAA, as PoE2 has none:
with SMAA ULTRA and NIS on the defaults the wet ground's sparkle test (a walking clip at the game camera) glints again (wet setts up to 26 one-frame glints per 10,000
pixels against 2 dry, wet sand up to 63 against 8; `quality-tiers.md` Q9), so the filter must clear it
alone: the material model's specular filtering (`material-model.md`) is the fix.
*Check:* the wetness stills at 0, 0.5 and 1 and the sparkle clip (`ground.md`).

**SH8. Direct-light micro-shadowing from AO is our own term** (on the SG_* templates; **a recipe takes PoE2's own**: its base
graph's bent normal, AO^OcclusionPower long, and hook 1 of the URP patch multiplying `ComputeBentNormalShadow` into every light,
`lighting.ffx`:490-496, `material-model.md` MM5; our term goes with the templates). URP 17.6's material occlusion goes to indirect light
only (`aoFactor.indirectAmbientOcclusion = min(ssao, occlusion)`); direct light is darkened only by SSAO, scaled by its
"Direct Lighting Strength" (`ShaderLibrary/AmbientOcclusion.hlsl`, `RealtimeLights.hlsl`). The game has no
SSAO on any tier (`quality-tiers.md` §2), so URP darkens no direct light at all and this term
is the only direct-light occlusion a surface gets. PoE2 treats AO as an unoccluded cone around a bent normal and shadows direct light with it,
"almost free". Built differently (`kit.md` §5): Naughty Dog's fit of the same cone,
`saturate(|N·L| + 2·AO² − 1)`, for the main light, applied to the albedo with URP's occlusion divided by the
same factor so ambient keeps the baked AO; a literal cone blacked out walls whose AO sits near 0.5, so the layer-set
packer normalises AO that never reaches white. *Check:* the on/off pair under a low key light
(`Docs/Studio/tech/captures/kit/`); cost within `budgets.md` §1.

**SH9. Decals never show a hard line.** Depth-faded, with the UV corrected to where the depth buffer point would sit
(GGG's contact decals, depth test off, "never sharply appears, never sharply disappears"). Mesh
decals for every decal, walls and gameplay decals included (no prepass, every tier); one atlas and one instanced material
per family. Built (`decals.md`): mesh
decals are the permanent standard for every decal; URP's screen-space projectors are mis-shadowed under one cascade
(`decals.md` §5), and DBuffer is revisited only on a concrete need. Every transparent surface graph turns URP's "preserve
specular" blend off, or sheen and glow ignore the soft edges. A decal on the ground is a ground decal, PoE2's decal manager (`decals.md` §11), and an effect's ground mark a graph decal
(`decals.md` §12); the older depth-reading quad (`SG_DecalMesh`) is gone. *Check:* the decal tests (`decals.md`).

**SH10. Rubble sinks into the ground by a height contact fade; the parallax march under it is the cost.** What seats
a patch in the floor is the fade: no depth write and no depth test, the patch's own height map opening its edge and its
gaps stone by stone onto the real ground, and a fade by scene depth where something stands in front (GGG's
method, from its talks). The fade is the cheap part: one depth read on top of the surface's own two
samples, the same on every tier. The march is the part that costs, one more sample per step: GGG's artists put parallax
"on top of every environment" until "parallax is kind of an expensive thing", and the fade alone "basically looks
mostly the same ... for much cheaper" (slide: "Just fade gets us 90% there for 10% of the cost").
GGG's earlier "basically again for free" was
said of dropping the depth write: the march was never free. Measured here the march is small (below the noise for
one 4 × 4 m patch, about a third on top of a whole screen of faded rubble on High: `decals.md` §7), so the reason to
hold it back is GGG's, that it spreads to everything, not one patch's cost. So the fade is never dropped, on any tier,
and it is the default: the march is an extra a patch has to ask for, through its material's `Steps`, and then runs on
High and at half on Medium, never on Low (the A/B is
`Docs/Studio/tech/perf_report_2026-11-10_rubble_march.md`; the graph and
`M_Rubble_Template` default to 0 steps). A patch is a quad lying on the floor it covers, and a march starts from the
stones' top above the quad, so a patch drawn without the march (every default patch, and a marched one on Low) is
seated where it lies and the gaps it opens onto the ground stay in one place from tier to tier (`decals.md` §3, §5;
our own reasoning, not verified, from the first build, whose quad sat at the stones' top and left the flat picture hanging that high).
Parallax with depth writes stays out (GGG: "terrible for performance", and aliased). A marched or faded patch has no outline of its own (GGG's
slide "Does not support edges/silhouettes"): real meshes where a silhouette shows. *Check:*
the rubble tests (`decals.md`); the A/B's captures and costs; `RubbleDefaultsTests` (the graph, the template and a new variant
don't march; the example keeps one material of each kind). The gaps open by PoE2's height contact
fade, of which the patch is the floor-quad case (SH16): the same picture on a flat floor, and tied to the real
floor where it steps.

**SH11. Water and liquids: two noise-phased flow layers, layered murk, flow solved per zone.** "For any sort of liquid"
two noise-phased layers on a flow map (GGG's words and method); murky water from one debris texture sampled at several depths;
river flow from tile water markup plus artist-placed source and sink, solved into a flow map in
the background (GGG: algebraic multigrid on a background CPU thread); foam where velocity changes;
highlights controlled under the fixed camera (Diablo IV's water talk). Refraction from the frame's first copy, taken after
the ground's decals, on every tier (`water.md` §8a). *Check:* the water tests (`water.md` §11).
**PoE2's zone water, adopted** (read from the client extract and the client 0.5.5.10, `Docs/Studio/tech/data/poe2_ground_water_2026-11-19/README.md`
§3; ours is `water.md` §2). PoE2's rivers are its **engine water**: about 1,400 tiles carry `nvidian_(Nonsplashy)FlowingWater`,
whose shader type draws `water_flowing.fxgraph`. The surface is a **height field of 8 layers**, 4 octaves (32, 16, 8, 4 m) ×
2 phases half a cycle apart, of one tiling height-and-slope texture, each layer turned 0.5 rad from the last and dragged
along the area's solved flow map, the octaves' drags spread −0.3 to +0.3 rad off the flow, octave k 1.3^k times faster on
a cycle of 3 / 1.3^k s, weights 4p(1 − p), amplitude rising with speed; **no re-seed**: the incommensurate cycles keep the
sum from repeating. One ray-plane step against the height; the normal from the slope. **Foam from the flow**: its curl,
its speed, the shallows and a 25-step trace upstream, × the area's `flow_foam`, drawn as procedural noise dragged along
the flow. Colour from an absorbing medium, refraction by a screen-space trace with caustics, a shore fade by depth. The
area sets `flow_intensity` (median 0.45) and `flow_foam` (median 0.4); one that leaves them out gets the client's 1.0 and
1.0 (the area file's `water` section, `water.md` §2). **Built** as the engine water: `Engine/water_flowing` and `Engine/water_default`
over `Include/Water.hlsl` in `water.ffx`'s order, PoE2's functions in PoE2's own unit (about 1 cm) so its constants stand as written,
every bundle running PoE2's foam as written (`water.md` §2). Low has no cheaper foam: an earlier build (`SG_Water`,
`FlowingSurface.hlsl`) cut Low's trace and harmonics, and that build is gone; do not bring the cut back. *Check:* `loop_octaves.py`
(`Docs/Studio/tech/data/engine_water_2026-11-19/`) on still clips of the water (it comes round again in part, as PoE2's does, and stays
so). PoE2's **mesh-material water** (`SampleFlowMaterial2` scum, re-seeded ripples by
`GetFlowingWaterSurface`, sediment at four depths by `GetLayeredFlowingWaterSubsurface`) is on 4 special pools and its
liquid effects; our sediment layers copy that path, re-seeded each cycle (below). `GetSurfaceRippleField` is drawn by no graph.
**Two-phase on the water, hexagon flow for effects** (`Docs/Studio/tech/hex_blending_check_r1.md`;
this is the mesh-material water: the zones draw the engine water, above): PoE2's mesh-material water is two phase-reset layers too, but **re-seeded each cycle** with a fresh offset from the
cycle's index and **variance-preserved** (the extract's `SampleFlowMaterial2`, `untiling2`,
`preserve_variance`); a layer that re-uses one offset loops once a `FlowPeriod` (measured on ours before the re-seed: frames one period apart
differed by 2.6–3.5 grey levels against 6.0–8.7 half a period later). **Ours does the same** (`Docs/Studio/tech/flow_reseed_check_r1.md`): every layer of every caller takes a seed per cycle from floor of its phase
(`FlowMap.hlsl` `ArpgFlowNodesAt`, PoE2's `GetLinearInterpNodes` and `hash33`), changing only where its weight is zero;
the drag is centred (`phase × 2 − 1`); a normal map turns each cycle and blends its slopes with
`ArpgFlowPreserveVariance` about its top mip's mean; colour blends plainly, as PoE2's material node does. *Check:* a
still clip's `loop_period.py` (`Docs/Studio/tech/data/flow_reseed_2026-11-18/`) shows no dip at any multiple of the period (measured −2 to +4%, against +39 to +64%
before), at +0.005 ms Low and +0.009 High. It belongs to the sediment, PoE2's mesh-water path; the engine water's
eight octaves are unseeded, as PoE2's are. Hexagon flow (`HexTiling.hlsl`,
each hexagon scrolled in its own direction read from the flow map, never reset) is PoE2's flow for **effects**: its
`SampleFlowMaterial3` appears only in monster and boss ground flows, flow decals and portals. It cost +0.01 to +0.02 ms
on the example water.

**SH12. Mist and pools from tiling noise, not flipbooks.** Two scrolling world-space noises, soft depth fade, height
falloff, lit by the main light and VFX lights (Diablo IV builds mists, fire and poison pools from tiling noise).
`Docs/Engineering.md` §10's "lit, not glowing" applies. *Check:* a mist capture in a dark and a bright scene. A zone's mist is its
area's fog (`fog.md`); the noise mist stays only for the scenes that still name it (`water.md` §9).

**SH13. Foliage: wind and push in the vertex shader; dense grass by indirect draw.** Global wind direction per zone
plus scrolling world noise, weight from vertex colour R; push from a small global array (player, skill impacts) (Diablo IV foliage reacts to characters and skills). Dense grass by `Graphics.RenderMeshIndirect` with compute
culling per tile; sparse clumps as drawer-instanced prefabs (our own reasoning, not verified). Grass casts no shadow on
any tier.
**For ground scatter:** PoE2 has no zone wind direction or wind noise on its grass:
three fixed sines a piece, phased by its root's position, full at 40 cm above the root, and a push from four
disturbers a draw (`nodes/internalonly.ffx` GrassWind, DoGrassDisturbance). Waving scatter copies that
(`ScatterWind.hlsl`, `scatter.md` §6b), on the kit template and the foliage card. There is no reveal push: PoE2's grass has none (`occlusion.md` O6).

**SH14. Dissolve and state layers by parameter, never per-material variants.** A shared dissolve sub-graph; zone-wide
states (burnt, corrupted) as overlays or global values (GGG did Synthesis dissolve as a post-process because a
variant per material "would double the number of shaders"). *Check:* no duplicated "burnt" materials.

**SH15. Triplanar on derived pieces, and what it costs at min spec.** A piece derived from a scan, an image-to-3D
model or an SDF carries unique bake UVs (xatlas) whose islands are neither in metres nor aligned,
so a tileable surface laid on them seams at every island border and changes scale from island to island. Such a
piece takes its surface on world axes and keeps its own detail in its baked normal and mask on UV0 (the modelling method's
class table, `Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2: "triplanar rock materials (3 samples a layer: watch min spec)"). How (our own reasoning, not verified, unless
a line says otherwise):
- the kit graph gets a projection switch, UV or world triplanar, as a material float read by a uniform branch: no
  keyword (C11);
- blend weights from the baked normal in world space, sharpened (a power of 4 or more); a plane under 1% weight is
  skipped by `[branch]`, with the gradients taken before the branch (`SampleGrad`), as the ground skips an absent
  layer (`ground.md` §2), so most pixels sample one plane or two;
- each plane's normal swizzled into world space by Golus's whiteout blend, then combined with the
  baked normal; world axes, not object, so every placement differs and the hash still varies hue (C4);
- accumulation and the foot keep their own projections (world XZ, the face's plane), so they add no samples.

Samples per pixel (a kit layer is two textures, SH5):

| Pixel | UV (today's kit with `kit.md` §10) | Triplanar, all three planes | Triplanar, one or two planes |
|---|---|---|---|
| Surface, one layer | 2 | 6 | 2–4 |
| The piece's own normal and mask (derived only) | — | 2 | 2 |
| Weathering's floor height (`kit.md` §10) | 1 | 1 | 1 |
| Accumulation on up-facing pixels; the foot | +2; +2 | +2; +2 | +2; +2 |
| **A derived piece, one layer** (alone; with accumulation and the foot) | 3–7 | **9–13** | **5–11** |
| **Two height-blended layers** (rock and moss) | 5–9 | **15–19** | **7–15** |

**The cost at min spec, estimated.** The ground's measured extra over plain Lit, 10 to 17 samples against plain Lit's
three, is 0.10 to 0.30 ms for a full screen at the min-spec estimate on Low (`ground.md` §7); that puts one sample at about 0.01 to 0.04 ms a full screen, its ALU included, and the conservative end, 0.04,
is used (our own reasoning, not verified). A derived piece adds 3 to 7 samples a pixel over
today's kit pixel at one layer and up to 13 at two, so a **full screen** of it costs today's kit (≈ 0.2 ms, `kit.md`
§7) plus **0.1 to 0.3 ms at one layer (≈ 0.3–0.5 ms)** and **0.3 to 0.5 at two (≈ 0.5–0.7 ms)**: inside
`budgets.md` §1's kit line of 1.0 ms. Derived pieces fill a part of a screen (heroes, roots, rubble, rocks: perhaps
half of one in a cliff zone), so the real share is lower. A pixel on High costs about what one on Low does (`budgets.md` B2a). If
the measurement comes in over the line, the Low path is biplanar (two planes) or the dominant plane
alone, by the tier's uniform branch; either changes Low's look, so compare captures before choosing one. VRAM: a derived piece's own two maps, BC7 with mips, are 2.7 MiB at 1024² and 10.7 MiB at 2048², counted in
`budgets.md` §2's `textures_mb` (≤ 1,000 MB on Low). *Check:* measure one layer, two layers and the
weathering, Low and High, with `Tools/perf/compare.py --cost-of` over at least three interleaved rounds; the measured rows replace
this estimate. **Planned, not built.**

**SH16. Parallax and contact fades on any mesh are PoE2's, in the mesh's own UV space.** Three surfaces, copied from
PoE2's nodes and graphs (the client extract, build 0.5.5.8, `shaders/renderer/nodes/utilitynodes.ffx`
FixModelTBN and SmoothStep, `nodes/effects.ffx` UvSpaceRaymarchChord, ParallaxUvSpace and DepthDistance, the graphs
`parallaxuvspace`, `parallaxuvspacecontactfade` and `heightcontactfade`): the march runs in the mesh's UVs through its
tangent frame stretched by the UVs' screen derivatives, so it works on any mesh; linear steps, then chord refinements;
the contact fades take alpha from the scene's real distance behind the surface, along its normal, never from a
threshold on the height map alone. The fade alone (`SG_HeightContactFade`) is the default, as PoE2's
census has it (426 fades alone against 292 marched in the client's environment materials, build 0.5.5.10; the
extract's `art/` gave 279 to 98); the marched fade and the opaque march are asked for by the piece.
Steps are the material's own on every tier, defaults the client's census medians (`contact-fade.md` §3). The floor-quad rubble patch is the
height contact fade's floor-quad case (SH10). Shader Graph lights the mesh's surface, not the marched point (a known
limit, still open). *Check:* `ContactFadeSurfacesTests` (the march's relief at the predicted screen row, both fades
melting a dome into the floor, on Low and High); costs in `contact-fade.md` §7 and `budgets.md` §1. **Built** (`contact-fade.md`).

**SH17. A surface is a recipe: PoE2's ordered graphs, merged as PoE2 merges them, one generated shader a combination.** A recipe
(`.amat`, a `.mat` key for key) lists graph instances (`.agraph`, a `.fxgraph`'s frame keys, with our HLSL body beside it); the
draw's engine graphs go round it (`DrawGraphLists`); `MaterialMerge` resolves the bucket, the lighting model, the render states,
depth write and the alpha test with PoE2's rules and defaults; `CombinationWriter` writes one `Generated/C_<id>` include and Shader
Graph a distinct ordered list (Lit, Specular workflow), its macros as `#define`s (no keyword: C11), its unexposed parameters as
literals (the client's graphs and executable, reference 04 §4.5, §4.9, §4.14, §4.15; build 0.5.5.10). Graphs are named after the
PoE2 graph whose formulas they port, and a graph of ours with no PoE2 twin lives under `Arpg/`. *Check:* `MaterialModelTests`
(the merge against 200 of the client's materials; the example recipes compile in their buckets), `RecipeRenderTests`,
`Tools/poe2/test_amat_format.py` and `test_material_merge.py`. The whole model: `material-model.md`.

## The library

| Template | Shader | Status |
|---|---|---|
| Layered ground (+ wetness, puddles, route wear, grass threshold) | `SG_GroundLayered` | **built** (`ground.md`) |
| Kit (+ accumulation, curvature, contact grime, ground blend, waterline, hash, emissive, see-through slot, micro-shadow) | `SG_KitLit` | **built** (`kit.md`); weathering by world height (`kit.md` §10) and the triplanar mode (SH15) **planned, not built** |
| Foliage card | `SG_FoliageCard` | **built**; it has no reveal (push, camera-side squash): PoE2's grass has none (`occlusion.md` O6) |
| PoE2's outline (mask and rim) | `Hidden/ARPG/Outline` (`Shaders/ArpgOutline.shader`, hand-written, unlit) | **built** (`occlusion.md` O4); there is no character silhouette override: the outline is PoE2's way |
| Mesh decal, projector families | URP Decal + `SG_DecalProjector` (the mesh decal `SG_DecalMesh` is gone: its decals are ground decals, `decals.md` §11) | **built** (`decals.md`); projectors built, unused (`decals.md` §5) and due to be removed |
| Parallax rubble | `SG_ParallaxRubble` | **built** (`decals.md`); its gap fade is the height contact fade's floor-quad case |
| UV-space parallax, parallax contact fade, height contact fade, on any mesh | `SG_ParallaxUvSpace`, `SG_ParallaxContactFade`, `SG_HeightContactFade` | **built** (SH16; `contact-fade.md`) |
| Water and liquids: PoE2's engine water (family A) and mesh water (family B), the river and ocean fields | `Engine/water_flowing`, `Engine/water_default`, `Environment/StillWater`, `General/BloodWater` (recipes, `material-model.md`); `Game.Core.World.Water` | **built** (`water.md`); the older `SG_Water` and `Game.Core.WaterFlow` are gone |
| Noise mist and pools | `SG_NoiseMist` | **built** (SH12; `water.md`); still in use, and goes for PoE2's screen-space fog once the lighting test scenes stop naming it |
| PoE2's screen-space fog (march A, march C) | `Game/Fog/Screenspace Fog Flat`, `Game/Fog/Screenspace Fog` (hand-written: a full-screen vertex stage and a light loop with a 7-tap shadow integral, which Shader Graph's targets do not give) | **built** (`fog.md`) |
| The material model: recipes, PoE2's merge, generated combinations; PoE2's base, triplanar, contact-fade, parallax and tweak graphs; the kit's graphs and the converter | `Generated/C_<id>` (`SurfaceShaderGraphs.WriteCombination`) | **built** (SH17; `material-model.md`) |
| Foliage (clumps), indirect grass | `SG_Foliage`, `GrassIndirect.shader` | not built |
| Dissolve sub-graph, character states | sub-graph | not built |

Each system's description follows `templates/system_sheet.md`: what it is for, where it lives, how to use it, its rules, its measured cost on each bundle.
