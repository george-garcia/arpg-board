# Water, mist and pooled effect lights

What it is for: water (flow, murk, shore, highlights) and still water, the systems behind `shaders.md` SH11–SH12 and
`lighting-support.md` L1 and L5. Every PoE2 fact here was read from the client's files (build 0.5.5.10) unless the line says
otherwise.

Where the rest lives (paths in the game repository):

- PoE2's water as read from the client: `Docs/Reference/PoE2/rendering/13-water.md` ("reference §13.x" below). The frame of §8a:
  `Docs/Reference/PoE2/rendering.md` §1.3, `Docs/Reference/PoE2/rendering/02-frame.md` and `03-buckets-and-state.md`.
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §25 to §27 (the water) and §11 (the frame).
- The design: `Docs/Studio/tech/rendering_design/06-water.md` (the water) and `01-frame.md` (the frame).

The older water template (`SG_Water`, `FlowingSurface.hlsl`, `StillSurface.hlsl`, its flow-map encoding, `CryptWater.shader`,
`WaterRipples`) is gone from the game: do not look for it or build on it.

## 1. What it is

PoE2 picks a water by the material (reference §13.1): **family A, the engine water**, on a tile's own flat section whose material's `shadertype`
names an engine family, and **family B, the mesh water**, a material graph like any other on a mesh. Ours copies both onto the
material model (`material-model.md`): a water surface is a recipe (`.amat`), never a template or a Material Variant.

- **Family A** (§2): `FlowingWater` and `NonsplashyFlowingWater` draw `Engine/water_flowing`, `Legacy_Water` `Engine/water_default`, both
  `Include/Water.hlsl` in `water.ffx`'s order, self-lit, in bucket 15. Its look is the area file's `water` section, never a material's.
- **Family B** (§3): `Environment/StillWater` (a pool's four layers of sediment, PoE2's `StillWater.fxgraph`) and `General/BloodWater`
  (PoE2's legacy blood), from the nodes in `Include/MeshWater.hlsl`; their numbers are the material's parameters, under PoE2's names.
- **The wetness** (§4): a quarter-size screen target the water writes and the ground reads; no weather float.
- **The fields** (§5): PoE2's river and ocean fields, baked on workers when an area loads; a scene that is not a generated zone bakes
  its own with `WaterSceneBake`.
- **Low's half-size water** (§6) and **splashes, not ripples** (§7).
- **Mist and pooled effect lights** (§9, §10).
- **The extras** (§13): the ocean family on tile sections and its mesh graphs, uvwater, the rocky coast, the minor wetness graphs,
  the minimap water, the ocean field's grid path and PoE2's flood wave; their example scenes `Assets/Scenes/Tech/WaterExtrasExample.unity`
  and `WaterExtrasExample_Grid.unity`.

## 2. The engine water (family A)

- **A recipe** (`material-model.md` MM3): `draw` `tile_section` and a `shadertype`; one base graph listed, as PoE2's water `.mat`s keep
  theirs, which the engine water sets aside. *Examples:* `Assets/Game/Art/Materials/SurfaceFx/Recipes/R_Example_FlowingWater.amat`,
  `R_Example_LegacyWater.amat`; the culverts' `Assets/Game/Art/Zones/WaterloggedCulverts/Materials/M_WC_Sump.amat` (Legacy_Water) and
  `M_WC_Gutter.amat` (FlowingWater), written by `CulvertsTestSlice.WaterRecipe`. The placeholder scenes that `SceneBuilder` builds take
  `R_Example_LegacyWater` for their flooded rooms (`SceneBuilder.WaterMaterial`). A recipe with a look number is refused by `WaterDefaultsTests`.
- **The surface is the tile's own flat section**: no zone-wide sheet, and `ZoneFinish` lays none; a generated zone's
  water arrives with its tiles' sections (the kit's tiles, as zone generation places them), and the fields bake regardless (§5).
- **The shader** is `Include/Water.hlsl` in `water.ffx`'s order: the surface (one ray-plane step; the river's surface and foam from the river
  field, the still and ocean surface from the ocean field or its grey fallback), the discard where the moved point lies behind the opaque,
  the edge ratio (0.03 a unit, × 30 on ground water), the Snell bend (the index lerped to 1 at the edge), the three-step march, the colour
  split (0.2, capped at 0.003 of the screen), the caustics (0.002 a unit, 15 to 65 units, 0.7), the murk T = exp(−L × a × (1 − edge)),
  PoE2's own lighting (the sun and the directional lights, the cubes, then the tiled point lights; translucency 3, front scattering 1; the
  specular capped at 10), the mix, alpha 1, the discard above 0.999999. Units are PoE2's inside (`Include/PoE2Units.hlsl`).
- **Every bundle runs PoE2's foam as written** (the 25-step trace, two harmonics a speed node): Low has no cheaper foam.
- **The look numbers are the area's**: the area file's `water` section, PoE2's 25 keys in PoE2's units (`open_water_color` and
  `open_water_murkiness`, `terrain_water_color` and `terrain_water_murkiness`, `reflectiveness` 0.03, `refraction_index` 1.33,
  `subsurface_scattering`, `caustics_mult`, the wind, the swell, `flow_intensity` 1, `flow_foam` 1, `height_offset` ...).
  `WaterAreaSettings` (owned by `EnvironmentSettings`) writes them each frame as PoE2's uniforms; a scene with no `EnvironmentSettings` gets
  the client's defaults when the frame order starts (§5, "The defaults whenever no area applies"). The culverts' zone keys (the Red Vale's `flow_intensity` 0.15 and `flow_foam` 0.30,
  `CulvertsTestSlice.ZoneFlowIntensity`, `ZoneFlowFoam`) belong in the zone's area file, not in a material or in code.
  *Check:* `WaterUniformTests`.
- **The six lookups** are ours, drawn in code at PoE2's sizes, formats and channel roles (`SurfaceShaderGraphs.WaterTextures`, ARPG > Tech
  Art > Build Water Lookups; `Assets/Game/Art/Shaders/Textures/Water/`): `T_WaterSurfaceRipple`, `T_WaterWaveProfile`,
  `T_WaterWaveProfileGradient`, `T_WaterDistortion` (PoE2's `muddle_double` stand-in, also the mesh water's noise), `T_WaterStream`,
  `T_WaterCaustics`, and the fields' grey (`T_WaterGreyOpaque`, 0.216). `RenderOptionsSetup` puts them on the frame order.
- **The ocean family** (`Ocean`, `NonsplashyOcean`, `Deep_Ocean`) is built (§13.1). `Swamp_Water`, `NonsplashyWater` and `water1` draw their
  material's own graphs (`BasicWater`, family B), not built until a material asks.

## 3. The mesh water (family B)

A mesh's water is a material graph (`draw` `mesh_object`, the default), its numbers the material's parameters under PoE2's names,
its textures ours. The graphs built:

| Graph | PoE2's | What it does |
|---|---|---|
| `Environment/StillWater` | `Metadata/Effects/Graphs/Environment/StillWater.fxgraph` (83 nodes; 6 materials) | `CustomDepthTest`; `SampleFlowMaterial2` over 01 and 02 at 0.003 a unit, phase time × 0.5 + 04's alpha (0.0002 a unit) × 20, flow (04's RG at 0.0007 − 0.5) × 0.2; albedo its colour, gloss 1 − its A, specular 0.04; the normal through the ground's basis; the subsurface point lerp(08, 5, the colour's alpha) along the view with the Bayer seed; `RefractionDir` at 1.3, `ScreenspaceRaycast`, `GetLayeredWaterSubsurface` (05, 06 × their alphas, 07 × Layer depth mult; four layers, 0.003 a unit, the single-scatter term) into the subsurface colour × (1 − colour alpha); no GI; CustomLighting adds absorb × (1 − colour alpha) × `ReadDispersedGBufferColor` at 0.1. Bucket 15, effect order 5, stencil not 8 |
| `General/BloodWater` | `Metadata/Effects/Graphs/General/BloodWater.fxgraph` (legacy `BloodWater`, `CreateProjectedWaterCoords`) | Opaque, effect order 2. Two projected, scrolled and muddled UVs from the world position; the blood colour over the base's by its alpha, the normals blended by it; specular 0.2; specular power 100 as gloss (2 / 102)^(1/4) (the Phong mapping) |

- **The parameters** (`Environment/StillWater.agraph`): `01. Layer1 color` (sRGB, premultiplied), `02. Layer1 normal gloss` (linear: R and G
  the tangent normal, B occlusion, A one minus gloss; not a normal-map import), `03. Layer2 color`, `04. Noise`, `05. Albedo` and `06. Absorb`
  (colour and its strength a unit in A, marked sRGB in the client: to linear by pow 2.2), `07. Layer heights` (units),
  `08. Subsurface shadow dist` (units), `Layer depth mult`; defaults the client's graph's own. BloodWater's two textures are exposed under
  the node's uniform names `blood_colour_texture` and `blood_normal_texture` (the client's one parameter carries four uniforms); its
  normal is read from A and G.
- **It lights itself** (our `self_lit`): PoE2 lights StillWater as SpecGlossPbrMaterial with SUBSURFACE_SCATTERING and SUBSURFACE_SHADOWS;
  URP's Lit has neither, so `MeshWater.hlsl` `ArpgSubsurfaceLighting` runs `ComputeLight`'s PBR branch with `ComputeDiffuse`'s
  subsurface term, every shadowed light integrated from the surface to the subsurface point as `IntegrateShadowMap` does (seven reads at
  (i + seed) / 7, decay to 0.5; each read URP's own shadow), the cubes with the subsurface colour in their diffuse, and the cap of
  10. The march, the colour split and the bent ray are the engine water's own functions.
- **Examples:** `Assets/Game/Art/Materials/SurfaceFx/Recipes/R_Example_StillWater.amat` (our own test sediment and normal-gloss textures, and
  `T_WaterDistortion` as its noise) and `R_Example_BloodWater.amat` (over `Materials/DielectricSpecGlossBN`), written by
  `SurfaceFxMaterials.WriteExampleRecipes`; test textures `Art/SurfaceFx/Generated/T_WaterTest_SedimentPremult`, `_NormalGloss`, `_Blood`,
  `_BloodNormal`, drawn in code.
- **Also built** (§13): `General/UvWater` and the ocean meshes (`Environment/CrashingOceanWaves`, `FloodWave`, `OpenOceanWaves`,
  `Materials/Environment/Water/WorldMap/EndGameMap_OceanWater`).
- **Not built, no material of ours asks**: `flowingwater`, `waterwayswater` (its vortex), `poolwater`,
  `subsurfacerefractivewater` (the shoreline field's data; the open-ocean graphs' `PixelTmp1` is its input), `flowingwater_texturebased`, `basicwater`.
  Their nodes are the same set plus `GetFlowingWaterSurface`, `WaterFlowUvField` and `GetLayeredFlowingWaterSubsurface` (`effects.ffx`:3072,
  3724; `utilitynodes.ffx`:7004), read and listed in the reference's `tables/water-materials.csv`.

## 4. The wetness

A screen target: `_ArpgWetnessTex`, a quarter of the render size each way, RGBA16F, cleared every frame, drawn first in the opaque pass
(after the GI's trace) while `screenspace_effects` is not 0, and Unity's black otherwise. Two writers: the engine water's sections again,
with `WaterWetness.shader` as an override shader (1 − edge³; both families in bucket 4, as the client's loader forces at 0x1413c50bc), and
**wetness volumes** (`ARPG/WetnessVolume`, PoE2's `wetness.fxgraph`: alpha its distance to the opaque behind it × `DepthMult` a unit). The
mesh water writes none (StillWater has no wetness twin, reference §13.10). Readers take one tap at their pixel (`Include/Wetness.hlsl`): the ground's
`Engine/specular_wetness_mult` and the materials' `wetness_blend`. *Check:* `FrameOrderTests`' wetness rows, `WetnessReadTests`.

## 5. The fields

- **Two bakes, no files**: `Game.Core.World.Water` `WaterBakeInput`, `RiverField` (the grid fluid solve) and `OceanField` (the
  tile-map path), copied from the client's order (`Tools/poe2/rendering_read/water/d3c2/`). Our markup until zone generation traces the
  edges: `WaterMarkup.ToLines`, `WaterBakeInput.FromLayout`.
- **At run time** `WaterFields` runs both on workers, uploads each river round the frame after it lands (RGBA32F, wrap) and writes the
  scene's uniforms every frame (`WaterSceneFields`); a field not built leaves PoE2's no-field values and the grey. Two components start it:
  `ZoneFinish` step 4 for a generated zone, and **`WaterSceneBake`** (`Presentation/Rendering/Water/`, one a scene) for a scene that is not one:
  it holds the scene's water layout as its builder wrote it (`Set(WaterLayout)`) and bakes it when the scene plays, as `ZoneFinish` does.
  The Surface FX example and the technical showcase's builders add one; nothing is baked ahead, and no flow map file exists.
- **No flow, no sheet of ours to feed:** water with no field (the culverts' gutters, a scene with no `WaterSceneBake`) reads the grey,
  as PoE2's does.
- **A renderer rebuild keeps the scene's fields**: URP rebuilds the renderer whenever a feature is switched (a bundle change turns
  `GiFeature` on or off), so `FrameOrderFeature.Create` runs again mid-scene. It binds the grey only to a field sampler nothing holds and
  clears the flood wave only where none is bound (`WaterLookups.BindNoFieldsWhereUnbound`), and writes the scene's no-field values only
  on the first bind of a session; a scene's ocean and river fields, its flood wave (bound once, in `WaterSceneBake.OnEnable`) and the area's
  water values stay (`WaterUniformTests.ARendererRebuildKeepsTheScenesFields`). A frame test renders its bare floor first, so a bundle's
  switch rebuilds the renderer on that frame and not between the two it compares.
- **The defaults whenever no area applies**: PoE2's renderer always reads the area manager's current store, every key starting at
  its registered default (`Docs/Reference/PoE2/rendering/07-area-settings.md` §7.4, the base store; reference §13.2: 0x141262530 copies it to the pass
  constants each frame; build 0.5.5.10), so an area with no water block draws in the defaults from its first frame. Ours: an area's
  `WaterAreaSettings.Apply` marks the uniforms as an area's (`AnAreaApplies`, the global `_ArpgWaterAreaBlock`, read by no shader: no
  static of ours holds it) and `Restore` clears the mark; `FrameOrderFeature.Create` puts the water block's defaults up
  (`PutDefaultsUp`, the scene's fields and their uniforms untouched) whenever no area applies, whatever field the scene bound before
  the renderer's first build (URP builds it at the first frame, after the scene's components have enabled), and never over an area's
  values. Do not key this off the field sampler: a scene that binds its ocean field first would draw black until an area applied.
  *Check:* `WaterUniformTests.ARendererBuildPutsTheDefaultsUpUnlessAnAreaApplies`,
  `WaterExtrasFrameTests.TheDefaultsDrawWhereTheFieldIsBoundBeforeTheRenderer` (both bundles: every water uniform 0, the field bound,
  the renderer built, then the frame).

## 6. Water Detail Low

On the Low bundle (`water_detail` 0) the frame order draws bucket 15 at half width and height: the scene colour and the depth to
half size (the top-left texel of every 2 × 2 block), the water into "Downscaled Water Color" (RGBA16F, cleared) against the half depth, then
one linear tap at (pixel / 2) + 0.5 texel blended back premultiplied, the full copy, and bucket 16 at full size. The mesh water's bucket-15
graphs take the same path. *Check:* `FrameOrderTests.LowsWaterReadsTheHalfSizeCopy`, `TheMeshWaterDraws`.

## 7. Splashes, not ripples

`WaterSplashes` (reference §13.9) gives each footstep a moving wader takes where the area's water has a level and it stands at or below it one splash
at its root, and anything handed to `Track` one where it falls through the surface. There is no ripple simulation: PoE2 has none
(reference §13.9), so do not add one. A scene with water has a `WaterSplashes` on its area, a spray as its placeholder splash, wired by
`GameBootstrap` (`SceneBuilder`). The effect stays a placeholder until PoE2's `WaterFootprintSplash` is made as an effect and the area key
`water_splash_ao` is resolved. *Check:* `WaterSplashTests`.

## 8. Where water draws in the frame

The water is bucket 15 (BackgroundGBufferSurfaces, queue 2993) after the frame's first full-size copy, the refracting 16 after the second;
inside a bucket by effect order (engine water 2, StillWater 5), never by distance. The whole frame:

### 8a. The frame: PoE2's 38 buckets, one queue each, in PoE2's order

PoE2's frame, read whole from the client (`Docs/Reference/PoE2/rendering.md` §1.3, `rendering/02-frame.md`,
`03-buckets-and-state.md`; build 0.5.5.10), rebuilt on URP. Code:
`Game.Presentation.FrameOrder` (the bucket table, the queue rule, the resolver), `FrameOrderFeature` (the passes),
`FrameTargets` (the targets' sizes and formats), `FrameSwitches` (the switches the display options carry),
`Game.EditorTools.FrameOrderSetup` (which bucket and effect order each material, effect output and renderer takes),
`Hidden/Game/FrameOrderDepth` (the depth steps), `Hidden/Game/Shimmer` (the composite).

- **Rule: every draw is in one of PoE2's 38 buckets, and every bucket has one render queue** (`FrameOrder.Queue`):
  URP's Geometry (2000) for PoE2's default bucket 7 and AlphaTest (2450) for its alpha-tested twin 9, the queues every
  URP material starts at; 2000 + b for 5, 8, 10; 2450 + b for 6, 11, 27; 2978 + b for 12 to 37 (12 at 2990, the
  water 15 at 2993, 22 at 3000, the Shimmer 32 at 3010). So URP's opaque range is exactly PoE2's Z prepass, and every
  bucket from 12 up sits inside Transparent ± 50, the range a VFX Graph output's sorting priority reaches. A bucket's
  GPU state (blend with its operation and alpha factors, alpha-test reference, depth test and write, stencil, its
  motion-vector and direct-light targets) is `FrameOrder.Buckets`, copied from the reference's `tables/frame-buckets.csv`.
- **Effect order is the renderer's priority, not a queue step**: `rendererPriority` = effect order − 5 (0 ground −5,
  1 decals −4, 2 water and refraction −3, 5 none 0, 6 last +1). Every bucket the frame order draws is one renderer list
  sorted `RenderQueue | RendererPriority | OptimizeStateChanges`, never by distance; the game camera's opaque sort is
  `NoDistanceSort` (`GameCameraPose.ApplyPlanes`). Checked with the GPU Resident Drawer on: transparents are not the
  drawer's, and the priority orders a bucket nearer or not (`FrameOrderTests.RendererPriorityOrdersABucket`).
- **A material's frame keys** are two override tags, which a material keeps whatever its shader declares:
  `ArpgBucket` (PoE2's bucket name; else the shader's `ArpgBucket` SubShader tag; else the bucket its queue holds) and
  `ArpgEffectOrder` (0 to 6; absent is 5). `FrameOrder.Apply(material, bucket, effectOrder)` sets the queue,
  `_QueueOffset`, both tags, and turns the ShadowCaster pass off for the no-shadow buckets 10 and 11;
  `FrameOrder.ApplyToRenderer` gives a renderer its priority from its materials (the last order that is not 5, PoE2's rule),
  bucket 5's and 6's ShadowsOnly and bucket 27's `Unprimed` layer; the ground decals' draws (`GroundDecalManager`) and the ground scatter's BatchRendererGroup
  ranges (`GroundScatterRenderer`) take the priority from their material. A Shader Graph can't carry a tag of ours, so its bucket
  is `FrameOrderSetup`'s path table until the material is a recipe (`material-model.md`). 22 and 24 share 17's and 21's state and are chosen by a
  material's tag, never by its blend (the health bars: back 17, fill 22).
- **PoE2's resolver** (`FrameOrder.Resolve`): inside an entry (a material's graph list) the last override wins; across
  entries and the default the maximum; once an entry with a `constant` graph has passed, a later one counts only if one
  of its graphs has `ignore_constant`; the effect order is the last that is not 5. Defaults: 7; an old emitter block 22.
- **Effects** (`effects.md`): an effect material names its bucket by tag; a shared VFX layer's outputs take their keys from its
  `.passes.json`; their depth write is `FrameOrder.EffectDepthWrite` (PoE2's rule by the draw's kind, with our default where PoE2 gives none: `effects.md`) and every VFX output
  sorts by camera depth.
- **The frame, in order** (URP events): URP's depth prepass (PoE2's Z prepass, priming Forced on every renderer; the
  `Unprimed` layer, 31, is in the prepass and out of URP's Equal opaque pass) → at AfterRenderingPrePasses:
  OverrideDepth (the far plane where bucket 8's stencil mark is, then 9, 10, 11 and 27 again under the cut; drawn while
  the feature's `Switches.DepthOverride` is on, the mark written through the material model's stencil hook, `material-model.md` hook 4), the prepass depth copied into
  `_ArpgReprojectionDepth` (R32 float, render size, a pair swapped each frame; the previous as
  `_ArpgReprojectionDepthPrevious`), the quarter-size Downsampled Depth (the full-size texel at 4p + 2) → URP's opaque
  pass (7 to 11, Equal) → at BeforeRenderingTransparents: LateOpaque (12 and the unprimed opaques bar 27, LessEqual and
  written), any stray queue (2501 to 2989), the ground's 13 and 14, a **full-size point copy**, the water 15, a second
  full-size copy, the refracting 16, the alpha 17, the **Downscaled** step (19 then 20 into a quarter-size R8G8B8A8 target
  cleared to 0, tested against the Downsampled Depth, with PoE2's alpha factors so it gathers coverage; then the
  depth-aware upsample, quarter to half and half onto the scene as a premultiplied "over": bilinear × (1e-7 +
  exp(−0.1 dz²)) per tap, dz in PoE2's centimetres, so 1,000 × dz² in metres), 21, 22, 23 to 26 (26's reverse subtraction
  from the run's state block: URP's Shader Graph has no `_BlendOp`) → GI's store (`FrameOrder.GiReadEvent`) → 27 (Equal:
  it was in the prepass), 3005 (27's empty place in the series), 28, the Outline step (every outlined object's mask, 29, then every rim, 30, drawn as more draws of the
  objects' own meshes by `OutlineDraws`, never a queue's materials: `occlusion.md` O4), the roof fade's 31 (no material: PoE2 uses none) → before post-processing: the Shimmer
  (32, gated on `screenspace_effects` ≠ 0) into its RGBA16F buffer, the composite, then the overlay queues (3016 up).
- **The copies are full size and point sampled** in the camera colour's own format (PoE2's Srgb Helper 1), bound
  as `_CameraOpaqueTexture` for what draws after them, on every tier: the water sees the ground's decals and rubble, the
  ice sees the water (`TheCopiesAreFullSize`).
- **The targets** (`FrameTargets`, held to `Fixtures/poe2_frame_targets.csv`): PoE2's format codes as ours (0x15
  R8G8B8A8_UNorm, 0x22 R16G16_UNorm, 0x4b D32_SFloat_S8_UInt, 0x70 R16G16_SFloat, 0x71 R16G16B16A16_SFloat, 0x72
  R32_SFloat, 0x73 R32G32_SFloat, 0x76 B10G11R11_UFloatPack32); the wetness, wind, burn, desaturation and direct-light
  targets are described there for the parts that build them.
- **Units:** every PoE2 number comes in through `Game.Core.PoE2.PoE2Units` (0.01 m a unit; PoE2 (x, y, z) is Unity
  (x, −z, y)); the game camera's offset (−10, 16.1075, −10) m, 21.435 m, and its planes 0.75 m and 30 m are PoE2's
  (`GameCameraPose`; the scene builder sets them). An area's `near_plane` and `far_plane` reach the camera with the area
  file.
- **Shimmer, PoE2's distortion:** a Shimmer material adds an offset and a blur, in 0.05 of the
  screen, into the buffer; the composite reads a full-size copy along them. Our heat haze is Shimmer.
- **Previews:** URP's own transparent pass draws a preview camera's every layer, so the frame order skips previews; a
  Shimmer shader multiplies what it writes by `_ArpgShimmerPass`.
- **For an effect or a material:** call `FrameOrder.Apply` (or `ApplyByBlend` after setting the blend); a VFX Graph
  output takes its bucket's queue − 3000 as its sorting priority (`SharedVfxGraphs`); a renderer takes
  `ApplyToRenderer`. ARPG > Tech Art > Apply Frame Order rewrites stored materials, VFX Graph outputs and prefab
  renderers in place, and saving a scene sets its renderers' priorities; `FrameOrderTests` fails on anything out of place.
- **What it costs:** two full-size copies, the R32 depth copy, the quarter depth, the quarter colour and its two upsample
  passes, on every tier. Measured in release capture players: `budgets.md` (the frame order's own steps).
- **Checks:** `FrameOrderTests` (EditMode): the table against the fixture, the queue rule and each queue's one place,
  PoE2's resolver, every material, effect output and prefab renderer in its place (read as text), every renderer's frame
  order, priming, Forward+ and Unprimed masks, the targets' formats, the game camera, and renders on both bundles (Low and Default):
  the buckets' order and copies, the priority order, the full-size copies, the downscaled composite, the depth cut.
  `test_frame_fixtures.py` holds the fixtures to the reference and every bucket name in the client's 12,457 graphs and
  emitters to the table.

## 9. Mist and ground pools

**Replaced by PoE2's screen-space fog** (`fog.md`: a zone's mist is its area's fog, march A for a low layer): use the fog for anything
new. `SG_NoiseMist` and `M_Mist_Template` are still in the project only because the lighting test scenes name them. How they work: two
world-space noises scrolling different ways multiply
into slow wisps (Diablo IV's mists and pools from tiling noise); a sheet just above the floor thins where the floor is close and
thickens where it drops, so mist pools in gutters and sumps; lit by the main light and the effect lights (`Docs/Engineering.md` §10).

**Mist:** a Material Variant of `M_Mist_Template`; a quad laid **just above the floor** (5–10 cm) over the area. Pools:
`Shape` 1 (a disc) and an emission colour.

| Property | Range | Meaning | Default |
|---|---|---|---|
| Color, Density | colour, 0–1 | the mist's albedo (lit) and how thick it gets | (0.45, 0.47, 0.46), 0.5 |
| NoiseScale, Scroll, Contrast | m, m/s ×2, 0.2–4 | wisp size; the two noises' drift; how patchy | 3.5, (0.12, 0.05, −0.07, 0.09), 1.4 |
| SoftDepth, PoolDepth | m | the gap to the floor over which it fades in; how deep a drop makes it full | 0.25, 1 |
| Shape, EdgeFade | 0 rectangle / 1 disc, share | the sheet's outline | 0, 0.2 |
| EmissionColor, EmissionIntensity | HDR, 0–20 | a pool's own glow | black, 1 |

## 10. Pooled effect lights

`Game.Presentation.EmissiveLightPool` and `PooledLight` (maths in `Game.Core.EmissiveLightMath`): spells, glowing monsters, torches and
pools that should light the floor round them ask the scene's pool for a light; the pool makes its point lights once, never casts shadows
from them, and gives them each frame to the requests that matter most to the view. They are still in use, and go once every light is
an object's `Lights` block (`lights.md`).

**Effect lights:** one `EmissiveLightPool` per scene (the scene builder or bootstrap makes it and hands it the game
camera). A glowing prop or monster gets a `PooledLight` with its colour, intensity, range and offset, handed the pool by
whoever places it (later: the tile generator's light-socket step, `lighting-support.md` L2). Spells call `pool.Flash(position, colour,
intensity, range, attack, hold, release)` from their Presentation listener; a channelled effect uses
`Attach(transform, …)` and `Release(handle)`. Effect lights never cast shadows (`Docs/Engineering.md` §10).

## 11. Tests

`WaterFamilyTests` (Core), `WaterUniformTests`, `WaterMarchTests`, `WaterShadingTests`, `WetnessReadTests`, `RiverFieldTests`,
`OceanFieldTests`, `WaterLineSetTests`, `WaterMarkupTests`, `WaterSplashTests`, `FrameOrderTests` (the wetness pass, the half-size water,
`TheWaterRecipesTakeTheirBuckets`, `TheEngineWaterWritesItsWetness`, `TheMeshWaterDraws`), `StillWaterTests` (the
StillWater graph's names, defaults, state and literals against the client's graph), `WaterDefaultsTests` (no water recipe carries a look
number), `WaterViewRayTests` (the mesh water's march, split, bent ray and layers are PoE2's), `CulvertsWaterTests` (the sump and gutter
recipes), `GeneratedZoneWaterTests` (no zone-wide sheet). `UrpPatchTests` (hunk O).

## 12. Cost

**Measured 27 Nov 2026** (ledger §29c): the Surface FX example's water (`-perf-hide Water`) in the release capture player,
three interleaved rounds, each scene's mean over its 6 views of each view's median GPU time, the median of the rounds (RTX 5070 Ti, 1080p):
**Low +0.053 ms** (0.743 with, 0.691 without; rounds +0.036, +0.053, +0.053), **Default +0.119 ms** (1.546 with, 1.427 without; rounds
+0.124, +0.119, +0.110); the Showcase's below the noise (ledger §28c). At min spec an estimate (`budgets.md` B2). Samples a pixel: the engine water
as `Water.hlsl` reads them (the fields, the six lookups, the three-step march, three colour taps, the caustics); StillWater two flow-material
nodes (four reads), two noise reads, the march, four layer reads, three colour taps, and seven shadow reads a shadowed light.

## 13. The extras: ocean, uvwater, rocky coast, minor wetness, minimap water, the grid path, the flood

Read from the client 0.5.5.10 (`Docs/Studio/research/technical-art/P_poe2_water_extras_client.md`, its readers' notes in
`P_reads/`). Shown together in `Assets/Scenes/Tech/WaterExtrasExample.unity` and its twin `WaterExtrasExample_Grid.unity` (ARPG > Tech Art >
Build Water Extras Example Scenes, `Editor/SurfaceFx/WaterExtrasExampleScene.cs`): a coast of 8 × 6 tiles whose sea lies north of a beach,
each part in its own group (`Ocean`, `RockyCoast`, `Minimap`, `OceanMesh`, `UvWater`, `Wetness`), so `-perf-hide <group>` prices it.
Their textures first: ARPG > Tech Art > Build Ocean Textures and Build Ocean Mesh Textures; then Build Combinations.

### 13.1 The ocean family on tile sections

- A tile section whose recipe names `Ocean`, `NonsplashyOcean` or `Deep_Ocean` draws `Engine/base`, `Engine/terrain`,
  `Environment/BreakingOceanWaves` (`WaterFamily.OceanGraph`; 0x1413d27d0), the material's own instances set aside as the engine families'
  are. The graph (`Include/BreakingWaves.hlsl` over `Include/OceanShore.hlsl`) moves the vertex at WorldTransform (z only) and lights
  itself at PostLighting (`self_lit`, as StillWater), its alpha the opacity; bucket 15, stencil not 8. Example `R_Example_Ocean.amat`.
- Its fixed textures are globals, ours (`OceanTextures`, `Game.Presentation.OceanLookups`, bound by the frame order at start):
  `T_OceanWaveProfilePositive` 256² RGFloat, `T_OceanFlowMuddle` 512² RG16, `T_OceanSeaFoamColour` 2048² BC7 sRGB, `T_OceanSeaFoamNormal`
  1024² BC7, `T_OceanBackwaterNormal` 256² BC1, `T_OceanCaustics` 256² BC1 sRGB, and PoE2's pass noise `noise_sampler` (`T_OceanNoise`
  512² BC1: its client file is a lead, not confirmed: the read's P5). A new reader of one includes `OceanShore.hlsl`, never a sampler of its own.
- **An ocean section needs an ocean field**: with the grey no-field texture its wave direction is normalize(0), as PoE2's (which places
  ocean tiles only where a field exists). `scene_planar_size` is the area's size in units (`WaterSceneFields.SetScenePlanarSize`, set by
  every bake); at 0 the shore gradients divide by zero.
- Its second material is `BreakingOceanWavesWetness`: `WaterWetness.shader`'s ocean branch (shadertypes 7 to 9) moves the vertex as the
  water does and writes the graph's wetness.
- Its merged effect order is 5 until `Engine/terrain` takes PoE2's 0.

### 13.2 The ocean meshes and uvwater

`Environment/CrashingOceanWaves`, `Environment/FloodWave` (self-lit, bucket 15), `Environment/OpenOceanWaves` and
`Materials/Environment/Water/WorldMap/EndGameMap_OceanWater` (lit, bucket 15; the unmoved point reaches the pixel in `color0`) are mesh
water: their textures are material parameters defaulting to ours (`OceanMeshTextures`, twelve `T_OceanMesh_*`, `T_Crashing_*`,
`T_Flood_*`), their numbers PoE2's (`R_Example_OpenOceanWaves` takes `islcs_ocean01c.mat`'s, `R_Example_EndGameMapOceanWater` the world
map's `waterc.mat`'s). `General/UvWater` (legacy.ffx:112-157) is bucket 16, lighting off, effect order 2, `self_lit`; its five values are
five named parameters where PoE2's `.mat` holds them in one, `uvwater_props`. Example `R_Example_UvWater.amat` (jungle `waterc.mat`).

### 13.3 The rocky coast

`Water.hlsl`'s `ArpgOceanWaterPlanarState` takes `ArpgClashingWaterPlanarState` where the field's foam intensity is negative and
`sum_longitude` ≥ 1.01 (`water.ffx`:2276), else the tidal swell. A tile-map field keeps a negative intensity only on its one-texel border,
where SmallCliffWater lies within 10 units of ShoreShallow (`OceanField` step 2; reference §13.3 step 4): the example's coast lays SmallCliffWater
along the shallow line, so its Legacy_Water border sections (`RockyCoast`) take the branch.

### 13.4 The minor wetness graphs and Wetness lists

`Environment/WetnessWithNoise`, `Environment/CrashingOceanWavesWetness`, `Environment/FloodWaveWetness` and Act 4's
`Effects/Environment/Act4_FOUR/g4-5-2/PrisonerDoor/graphs/FloodWaveWetness` set blend mode Wetness. **A recipe whose merged bucket is 4 is a
Wetness list** (`Combination.WetnessOnly`, `material-model.md` MM3): its combination is `C_<id>.shader`, one pass tagged `ArpgWetness` that
the frame order's Wetness list draws (blending off, LEqual against the quarter depth, no depth write), calling the same surface function;
its colour is the albedo (plus the emissive when lit) and its alpha the wetness. It takes no queue (`renderQueue` 2000, `ArpgBucket`
Wetness). Examples `R_Example_WetnessWithNoise`, `_CrashingOceanWavesWetness`, `_FloodWaveWetness`, `_PrisonerDoorFloodWaveWetness`.

### 13.5 The minimap water

`Engine/water_minimap` is water_default with MinimapSpeckle, whose colour the water overwrites: it draws water_default's pixel. PoE2's
client never draws it (its minimap is prebaked 2D atlases: the read's P3), so neither does our game; it draws in the example scene on one border
section (`Minimap`) and in `WaterExtrasFrameTests` against water_default. `minimap_speckle_colour` has no setter in the client.

### 13.6 The ocean field's grid path

`OceanField.BuildFromGrid` (`OceanFieldGrid.cs`) over `OceanMarkupGrid` (the tiles' cell map 2 sampled one grid cell per 5 map cells,
0x1415c27d0) replaces the tile-map path whenever the grids hold a marked cell (`WaterBakeInput.OceanGrid`, `TakesOceanGrid`; 0x1412bd240):
the jump-flood branch, or the deep-water flood with a class-2 cell; one texel a grid cell over the region's own rectangle, which
`WaterSceneFields.SetOcean` binds with its near corner; `sum_longitude` 0. `ZoneFinish` builds it from the generated tile map; our baked
tiles write no cell map 2 yet (`TileBaker`), so a zone takes it once zone generation writes them. An example scene hands rectangles of
a class (`WaterSceneBake.SetOceanGrid`).

### 13.7 The flood wave

PoE2's "Flood Wave" texture (`Game.Core.World.Water.FloodWaveField`; 0x141f839a0, 0x1412bcb60) is built from an area's `WaterCellGrate`
objects (only Act 4's prison has them): two texels a tile, the path distance from each grate's line, RGBA32F; `flood_wave_size` (W, H, 0, 0).
With none, the size is 0 and the texture black (`WaterSceneFields.ClearFloodWave`, bound with the no-field defaults). The fog flow map is
the grey through (0, 0, 1, 1) in every area (`WaterLookups.BindNoFields`). **Nothing writes the phase** (`flood_wave_size.z`) in 0.5.5.10, so
the game's flood stands at phase 0, where it draws nothing; the example scene drives it from the time (`WaterSceneBake`'s
`_floodPhaseFromTime`, an example's switch only) and the tests at 12 s, as the shader reads it. The game keeps the phase at 0, as the client binds it: do not drive it outside the example.

### 13.8 Tests and cost

`WaterExtrasFrameTests` (every part through the frame on the Default and Low bundles: drawn, finite, never pink; the ocean's and the
wetness graphs' wetness; the rocky coast against the tidal swell; the minimap water equal to water_default, the two frames drawn with the shader clock held
(`TestClock`) and no area's mark left in the set-up; the defaults drawn where the field is bound before the renderer; the grid path built and bound;
a Wetness list one `ArpgWetness` pass), `OceanFieldGridTests`, `FloodWaveFieldTests` (Core). Cost: `budgets.md` (the extras' row).
