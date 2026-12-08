# The material model: recipes over PoE2's graphs

PoE2's surface is an **ordered list of graphs** merged last-wins into one shader per distinct list, with the engine's own
graphs put round the list by the kind of draw (reference §4.5, §4.9, §4.14; client 0.5.5.10). Ours copies that architecture onto
URP. Every PoE2 fact here was read from the client's files unless the line says otherwise.

Where the rest lives (paths in the game repository):

- PoE2's materials and graphs as read from the client: `Docs/Reference/PoE2/rendering/04-materials.md` ("reference §4.x" below),
  its node library `Docs/Reference/PoE2/rendering/04b-node-library.md` and the shader builder `05-shaders.md`.
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §24.
- The design: `Docs/Studio/tech/rendering_design/02-materials.md`.

## MM1. The two files

- **A graph** is `<path>.agraph` (JSON) under `Assets/Game/Art/Shaders/Graphs/`, its path the file's without the extension,
  matched as written (PoE2 hashes the spelling). It copies a `.fxgraph`'s frame keys under our names
  (`blend_mode` for `overriden_blend_mode`, `lighting_model` for `overriden_lighting_model`; the rest as PoE2 names them)
  and adds `stages` (stage name → the HLSL function in `<path>.hlsl` beside it that runs there), `macros`, `parameters`
  (name, type, default, range, unit, texture slot, `exposed`, and ours `per_instance`: an exposed float each BatchRendererGroup
  instance carries, Shader Graph's Hybrid Per Instance declaration) and `flags` (`custom_depth`, `disable_early_z`, `disable_shadows`,
  `zprepass_epsilon`, and ours `self_lit`: MM3; and `sideeffects`, PoE2's own keyword of a fragment that discards, AlphaTest and
  SeeThroughFade among them, which the shader builder makes a root of every pass, 0x1412d4c1e: MM3). The body is our HLSL: PoE2's node bodies are
  never copied. A stage function is `void F(inout ArpgSurfaceData s, <parameters in the .agraph's order>)`.
- **A recipe** is `<name>.amat` (JSON), a `.mat` key for key: `version` 4, `graphinstances` [{`parent`, `alphatest_threshold`,
  `custom_parameters` [{`name`, `parameters` [{`value`} or {`path`, `srgb`}]}]}], `roofsection`, `minimaponly`,
  `splashywater`, `shadertype`, and ours `draw` (`mesh_object`, `tile_section`, `doodad`, `decal`). A texture's `path` is a project path.
  It imports (`RecipeImporter`) as a Unity Material, an import product never edited.
- Every key, copied, ours or retired with its reason, is `Assets/Game/Art/Shaders/Graphs/formats.json`; a key in no list is an
  error, as the client's are. *Check:* `Tools/poe2/test_amat_format.py` (every key of the client's 12,457 graphs and 206,689
  materials is copied or retired; every project file reads), `MaterialModelTests.TheReadersKeyListsAreFormatsJsons`.

## MM2. The merge is PoE2's

`MaterialMerge` (`Assets/Game/Editor/Rendering/Materials/`): defaults Opaque 7, Phong, effect order 5, alpha test 0.5; the
lighting model and each render-state key from the last graph that sets it; `disable_depth_write_if_blending` and the
flags OR-ed; only a Material-type graph's draw keys count; the blend mode the last set inside each entry group (one group
gives its own, several the highest with the default); the effect order the last that is not 5; the alpha test bound by the
last instance whose graph sets one; depth write the bucket's, then `depth_write_enable`, then off above bucket 11 when
blending turns it off; the constant rule. `Tools/poe2/poe2_merge.py` is the same rules in Python: over the client's
206,689 materials it gives the reference's counts exactly (Opaque 110,310, AlphaBlend 24,288 ... and every depth-write row:
`test_material_merge.py`, `POE2_MERGE_FULL=1`), and its 200-case fixture `Tools/poe2/fixtures/merge_cases.json` holds the C#
merge to the same answers (`MaterialModelTests`).

## MM3. One generated shader a combination

- `DrawGraphLists` wraps a recipe's instances for its draw: a mesh object `Engine/base`, `Engine/fixed`, the material; a tile
  section `Engine/base`, `Engine/terrain`, the material; **a recipe with `roofsection`** ends with `Engine/roof_fade` (PoE2's tile-material
  builder appends `roof_fade.fxgraph`, 0x1413d27d0; a mesh object's recipe takes it the same way, since a shared Unity material cannot take
  PoE2's per-object `enable_roof_fade` graph, `occlusion.md` O3). **A tile section with an engine water
  `shadertype`** (`WaterFamily`, 0x1413d27d0) is `Engine/base` and the family's graph instead: `FlowingWater` and
  `NonsplashyFlowingWater` take `Engine/water_flowing`, `Legacy_Water` `Engine/water_default`; the material's own instances are
  set aside, as PoE2's engine water sets them aside (its water `.mat`s still list them: a recipe lists one too), and its
  `_ArpgShaderType` holds the type's index for the Wetness pass. The ocean family (`Ocean`, `NonsplashyOcean`, `Deep_Ocean`) is
  `Engine/base`, `Engine/terrain`, `Environment/BreakingOceanWaves` (`WaterFamily.OceanGraph`), its instances set aside the same way; a
  mesh object's water is a material graph (family B, `Environment/StillWater`, `General/BloodWater`, MM4; `water.md` §3). Example recipes: `Assets/Game/Art/Materials/SurfaceFx/Recipes/R_Example_FlowingWater.amat`,
  `R_Example_LegacyWater.amat`.
- **A doodad** (ground scatter, `scatter.md` §10) is `Engine/base`, `Engine/fixed`, `Engine/doodad`, the material, `Engine/grass_burn`,
  `Engine/grass_wind`, `Engine/grass_disturbance` (0x1413c2ff0's order). PoE2 adds the last three only for a waving or burning layer; ours
  always, run by `Engine/doodad`'s per-instance flags, so a material is one combination (C11). DoGrassDisturbance's DisableEarlyZOpt is not
  built.
- **A ground decal** (`decals.md` §11) is `Engine/base`, `Engine/decal`, the atlas's material (0x1413c33a0's order).
  `Engine/decal` is PoE2's `decal.fxgraph`: effect order 1, no culling, no depth write, and its `depth_bias` −0.000005, which is
  no bias (PoE2's Direct3D back ends truncate the float to whole units: `Combination.Offset`). Its macro `DECAL_OUTPUT_ENABLED`
  (PoE2's OutputDecalData) gives the combination two more geometry inputs, the mesh's UV1 and UV2 (the atlas cell's rectangle
  and the decal's two times, in `ArpgSurfaceData.decalUvClamp` and `decalTimes`), and wires PoE2's UpNormal into the vertex
  Normal block, since a decal's mesh carries no normal. A list without the macro is written exactly as before.
- **A Wetness list** (a merged bucket of 4, Wetness: PoE2's `wetnesswithnoise`, `crashingoceanwaveswetness`, the `floodwavewetness` graphs): PoE2 draws it only in PASS Wetness, and Shader Graph cannot add that pass, so `Combination.WetnessOnly` writes
  `C_<id>.shader` (`CombinationWriter.WriteWetnessShader`) in place of the Shader Graph: one pass tagged `ArpgWetness`, which the frame
  order's Wetness list draws, its properties the exposed parameters, the same vertex and surface functions; it returns the albedo (plus
  the emissive when lit) and the alpha, the wetness. `Combination.ShaderPath` names the shader either way; the material takes no queue
  (2000) and the `ArpgBucket` tag Wetness.
- **A side-effect graph** (the flag `sideeffects`): Shader Graph evaluates the surface in a depth or shadow pass only for the
  blocks that pass uses, so the combination is alpha-clipped (`Combination.AlphaClip`) to carry the node's discard there; in a bucket
  with no alpha test of its own its alpha is 1 (`SideEffectsOnly`), so only the node cuts.
- **A graph's vertex colours for the pixel** (PoE2's macros `VERTEX_OUTPUT_COLOR0` and `VERTEX_OUTPUT_COLOR1`, `Engine/grass_burn`'s
  OutFlammableGrassParams): a vertex stage writes `ArpgVertexData.color0` and `color1` (PoE2's semanticsData colours, started (1, 1, 1, 1) and
  (0, 0, 0, 1)); the combination's vertex function returns them, Shader Graph carries each in a custom interpolator (`ArpgColor0`, `ArpgColor1`)
  and the surface function starts `ArpgSurfaceData.color0` and `color1` from them. A list without the macros is written as before. The
  writer's version is 5 (it rose when they came in, so every combination took a new name).
- **A self-lit graph** (the flag `self_lit`, ours: the engine water's two, which run PoE2's `ApplyWaterSurfaceLighting` themselves, and
  `Environment/StillWater`, which runs PoE2's subsurface lighting itself because URP's Lit has no subsurface term: `MeshWater.hlsl`)
  is `lighting_disabled`, so its combination is on the Unlit target, but it keeps URP's light variants
  (`keepLightingVariants`) so its PostLighting function can read the sun, the Forward+ lights and the area's cubes.
- `CombinationWriter` merges the list and writes `Assets/Game/Art/Shaders/Generated/C_<id>.hlsl`: the macros as `#define`s
  (no keywords: C11 is untouched), the bodies' includes, and one surface function that starts `ArpgSurfaceData`
  (`Include/SurfaceData.hlsl`, PoE2's `SurfaceData` and its start values), calls every graph's stage functions by (stage,
  list position) and hands the struct to URP's Lit blocks. `SurfaceShaderGraphs.WriteCombination` writes
  `C_<id>.shadergraph` round it: Lit, **Specular workflow**, world normals, the bucket's surface, alpha clip and shadows, the
  merged depth write, depth test and faces. The id is PoE2's: the graphs' content ids (MurmurHash64A, seed 0x1337b33f) in
  order, so the same graphs in another order are another shader; the file name hashes it with the writer's version, so an
  existing combination is never rewritten (git stays clean).
- An exposed parameter is a material property (`_<Name>`, `_<Name>_<i>` where two instances share a name); an unexposed
  one is a literal in the call (PoE2's `mat_table.dat` inlining, done where the shader is written). A parameter in
  `Centimeters` or `Centimeters per Second` converts once, through `PoE2Units`.
- The alpha test is the material property `_ArpgAlphaTest`, fed to the Lit target's threshold as t − 0.001 (PoE2 cuts at
  a − t + 0.001 < 0: `common.ffx`:377).
- A missing graph is dropped with a warning (PoE2 draws its empty fallback graph); a value no exposed parameter takes is an
  import error.
- **Build:** ARPG > Tech Art > Build Combinations writes every recipe's combination and re-imports the recipes. A recipe whose
  combination is not written imports pink with an error naming the menu.

## MM4. The graphs (each named after the PoE2 graph whose formulas it ports; ours under `Arpg/`)

| Graph | PoE2's | What it does |
|---|---|---|
| `Engine/base` | `Metadata/EngineGraphs/base.fxgraph` | PreLighting: the tangent normal through the basis (`TransformNormalToWorld`); the rest is URP's frame |
| `Engine/fixed`, `Engine/terrain` | the same names | Unity's transforms: no stage |
| `Materials/DielectricSpecGlossBN` | 33% of environment materials | albedo + alpha, normal RG, AO B, gloss A (or 1 − A), specular 0.04, the bent normal at LOD 4 × 0.5 × AO^2, sharpness 2 |
| `Materials/MetalRoughBN` | 21% of item materials | the same with `Metal_TEX`'s R: albedo × (1 − m), specular lerp(0.04, albedo, m), gloss 1 − A unless `UsesGloss` |
| `Materials/BaseGraphs/PBRDielectricBN` | 14% of environment materials | as DielectricSpecGlossBN, bent normals at LOD 1, power 1 |
| `Materials/TriplanarDielectricSpecGlossBN` | the triplanar base | PoE2's world units inside (`PoE2Units.hlsl`): 0.0015 a unit (0.15 /m), the vertical × offset + 0.2857 or the mesh v, three samples weighted by the squared world normal × `Axis_Influence` |
| `General/ForceAlphaTestWithShadow` | 9% environment, 47% monsters | the bucket AlphaTestWithShadow (9) |
| `General/DisableZWrites` | 42,053 materials | depth write off |
| `General/DisableLighting` | 25% of effects | `lighting_disabled`: the Unlit target, the pixel albedo + emissive (`internalonly.ffx`:1076) |
| `General/AddAlbedoColToEmissive` | 690 materials | at Texturing, emissive += albedo |
| `General/HeightContactFade` | the height fade (13) | alpha × saturate((d × cos − range + range × h) / fade) from its own `Height tex`'s R; stencil not 8 |
| `General/MaskedContactFade` | the masked fade (17) | the scene's height below the pixel (PoE2's z) over Distance × 10 × (1 − (1 − |n.z|)^0.2); stencil not 8 |
| `Parallax/ParallaxUvSpace` | the UV-space parallax | UVSetup_Final: the UV marched through its `Height tex` (R) before the base graph samples |
| `Parallax/ParallaxUvSpaceContactFade` | the parallax fade (17) | the march, then alpha by the marched point's distance to the scene, SmoothStep(Center, Contrast); stencil not 8 |
| `Environment/StillWater` | `Metadata/Effects/Graphs/Environment/StillWater.fxgraph` (family B) | a mesh's still water: the flow material, the march, four layers of sediment, the colour split, PoE2's subsurface lighting (self-lit); bucket 15, stencil not 8 (`water.md` §3) |
| `Environment/BreakingOceanWaves` | the same | the ocean family's tile section: the beach waves (`Include/BreakingWaves.hlsl`), the vertex moved along z at WorldTransform, self-lit at PostLighting, its alpha the opacity; bucket 15, stencil not 8; its fixed textures globals (`OceanLookups`) (`water.md` §13.1) |
| `Environment/CrashingOceanWaves`, `Environment/FloodWave`, `Environment/OpenOceanWaves`, `Materials/Environment/Water/WorldMap/EndGameMap_OceanWater` | the same | the ocean's mesh water (`Include/OceanMesh.hlsl`): crashing waves and the flood surge self-lit, the open ocean lit, each moving its vertex; bucket 15 (`water.md` §13.2) |
| `General/UvWater` | the same (legacy UvWater) | bucket 16, lighting off, effect order 2, self-lit: the engine water's surface and refraction over five material values (`water.md` §13.2) |
| `Engine/water_minimap` | the same | water_default with MinimapSpeckle at Texturing_Calc, which the water's colour overwrites; never drawn by PoE2's client (`water.md` §13.5) |
| `Environment/WetnessWithNoise`, `Environment/CrashingOceanWavesWetness`, `Environment/FloodWaveWetness`, `Effects/Environment/Act4_FOUR/g4-5-2/PrisonerDoor/graphs/FloodWaveWetness` | the same | Wetness lists (bucket 4, MM3): white over their wetness in alpha, drawn only in the Wetness pass (`water.md` §13.4) |
| `General/BloodWater` | `Metadata/Effects/Graphs/General/BloodWater.fxgraph` (legacy) | Opaque, effect order 2: projected, muddled UVs; the blood colour and normal over the base's by its alpha; specular 0.2, Phong 100 as gloss |
| `Engine/decal` | `Metadata/EngineGraphs/decal.fxgraph` | the ground decal's graph: PixelInit cuts the pixel to its atlas cell (ClipUVClamp) and turns the uv to Unity's rows; Texturing_Final multiplies the alpha by the fade-in (ApplyFade) |
| `General/ForceAlpha`, `ForceNoZWriteAlphaBlend`, `ForceMultiply`, `ForceAlphaTest`, `ForceAlphaBlendNoGI`, `MoveToBack`, `Decal_Alphablend`, `Decal_Alphablend_MoveToBack`, `EffectOrderDecals` | the same names | no stage: a blend mode and/or an effect order, as the decal atlases' materials force theirs (buckets 17, 13, 23, 11, 28; orders 3, 1, 4, 1) |
| `General/ContactProjectiveDecal`, `ContactRenderProjectiveDecal`, `ParallaxDecal`, `ParallaxDecalFade`, `HeightTerrainProject`, `ContactZBias`, `Parallax/ParallaxDecal_Scaleable` | PoE2's graph decals (reference 15 §15.8) | the effects' ground marks (`decals.md` §12): the projective decal on the scene's depth, the height-mask march, the vertex stood on the scene height map; shared maths in `Include/GraphDecals.hlsl` |
| `Materials/Environment/Leagues/Abyss/abyss_chasmobject_groundblend` | the same name (70 nodes, no parameters) | Texturing: the chasm's up-facing, occluded faces take the ground's colour (HSV) and gloss at mip 2 from `tile_ground_texture`, `tile_ground_normal_texture` and `tile_ground_slice`, which `ChasmObject` writes on its own copy (`scatter.md` §12) |
| `General/HeightMapProject` | `Metadata/Effects/Graphs/General/HeightMapProject.fxgraph` (legacy.ffx:556-585) | WorldTransform: the vertex draped on the scene height map about the renderer's pivot, keeping its distance along the slope, raised by `ProjectionOffset` (cm) |
| `General/CutOut` | the same name | no stage: DepthOverride (bucket 8), constant, effect order 2: a hole (the chasm's), stencil 8 |
| `Engine/roof_fade` | `Metadata/EngineGraphs/roof_fade.fxgraph` | UVSetup: discard where `roof_fade` (the material's, 1 at start) is under 0.01 + 0.98 vnoise31(world × 20 a metre); `sideeffects`, so in every pass, shadow included (`occlusion.md` O3) |
| `General/SeeThroughFade` | the same name (legacy.ffx:451-481) | Texturing: PoE2's see-through cut on `_ArpgPlayerPosition`, not in the shadow pass; `sideeffects` (`occlusion.md` O1) |
| `Arpg/KitSurface`, `KitWear`, `KitGround`, `KitWaterline`, `KitEmission`, `KitFinish` | none | the kit template's (`SG_KitLit`) maths split by stage: the piece's layer-set surface and PoE2's bent normal; masks, hash variation, edge wear, grime and the foot band; accumulation and the ground blend; wetness and the waterline; emission; the metal conversion and the specular filtering last |

Examples: `Assets/Game/Art/Materials/Kit/Recipes/R_Example_*.amat` (`MaterialModelTests` builds them, checks each shader compiles
without errors and sits in its bucket's queue). The kit's materials: every SG_KitLit Variant has its recipe beside it
(`KitRecipeConverter`, ARPG > Tech Art > Convert Kit Materials to Recipes; an occluder ends with `General/SeeThroughFade`).

A test that reads a combination's material without drawing (`FindPass`, `passCount`, its queue) calls `TestPipeline.Start()` first
(`Assets/Tests/EditorTools.Tests/TestPipeline.cs`): a combination has URP's sub-shader and a one-pass fallback, and Unity takes
the sub-shader tagged `UniversalPipeline` only once URP's pipeline exists, after a first frame drawn in the run, so early in CI's
shuffled order the material read the fallback and FindPass found no DepthOnly (seen in a CI run, replayed on Linux). A test about the
shader's own passes reads `ShaderUtil.GetShaderData`, every sub-shader, as `MaterialModelTests` does. A test that draws one draws its
frame through `TestFrames.Render(camera)` (`Assets/Tests/EditorTools.Tests/TestFrames.cs`), never `camera.Render()` itself
(`TestFramesTests` fails a test that does): a draw whose variant compiles during the frame draws nothing in that frame, even with
`ShaderUtil.allowAsyncCompilation` off and no compile pending after it, so on a fresh Library the first test to draw a variant read
black while a warm shader cache hid it (Linux, Vulkan, batch, 6000.6.5f1; 9 of 28 render tests with the cache moved aside,
28 of 28 with `TestFrames`). `TestFrames` draws the same frame first through a throwaway copy of the camera into a target of the same
format, so every variant the frame uses, the pipeline's own passes included, compiles there; the copy is a camera of its own, so the
test camera's per-camera history (the GI's atlas, the depth history, the upscalers) is untouched. A material's `ShaderUtil.CompilePass`
alone also fixed the probe, but compiles only the material's keywords under the globals of that moment, not the pipeline's passes.
A test that compares two frames pixel for pixel, of a surface that moves with time (the water, anything reading `_TimeParameters`),
draws them with the shader clock held, never at URP's own: in edit mode URP's clock is `Time.realtimeSinceStartup` read as each camera
renders, and a variant compiling between the two frames moves it by seconds (2.3 s on a cold shader cache: water_default redrawn that far
apart differed from itself by 0.014 summed, over a 0.01 tolerance; Linux, Vulkan, batch, 6000.6.5f1). A wait or a
retry until two frames fall close in time is a wall-clock test (`Docs/Engineering.md` §8) and fails on a slow machine. `TestClock.Hold(t)`
(the EditorTools tests) enqueues a pass on every camera's renderer at AfterRenderingPrePasses, after URP's last camera set-up of the
frame, that writes URP's six time globals (`_Time`, `_SinTime`, `_CosTime`, `unity_DeltaTime`, `_TimeParameters`, `_LastTimeParameters`)
from `t` and a 60 Hz step, as `SetShaderTimeValues` does; the frame order's prepass steps and world-space targets, drawn earlier, still
see URP's clock. `WaterExtrasFrameTests.TheMinimapWaterDrawsWaterDefaultsPixel` holds it and checks each frame left `t` bound. A test whose picture needs an area's globals puts them up itself in its set-up, never trusting an
earlier test to have left them bound.

## MM5. At URP (the patch's hunks M, N and O, `Tools/urp/README.md`)

- **Hook 1:** a base graph's bent normal (`USE_BENT_NORMAL_CONTACT_SHADOWS`) reaches `UniversalFragmentPBR`, which multiplies PoE2's
  `ComputeBentNormalShadow` into every light's shadow, the sun's and every point light's (`lighting.ffx`:490-496, 1132, 1299).
- **The cap:** the pixel's whole specular, the lights' and the cube's, is capped once at 10 a channel, the hue kept (EndLighting).
- **Hook 4:** every combination's passes carry a property-backed stencil and depth bias (`_ArpgStencil*`, `_ArpgOffset*`): the merged
  graphs' stencil or the bucket's (bucket 8 writes 8; the contact fades test not 8). A bucket-8 combination carries an `ArpgShadowHole`
  pass (its cut in every shadow slice), and the prepass's OverrideDepth step is on.
- **The blend:** a transparent combination blends with its bucket's own factors and operations (PoE2's state table, `FrameOrder.Buckets`),
  from material properties (`_ArpgSrcBlend` ... `_ArpgBlendOpAlpha`), a graph's `src_color_blend` on the colour's source factor; the
  multiplicative buckets modulate toward white by alpha as PoE2's PixelOutputColor does.
- **The epsilon:** a graph flagged `zprepass_epsilon` pushes its prepass depth back by 1e-5 × w; `disable_early_z` keeps its renderer
  off URP's depth-equal pass (`FrameOrder.UnprimedTag`).
- `scene_depth_bias_scale` (`_ArpgSceneDepthBiasScale`) is the camera's near over 75 units, for the effects' depth-bias graph (`effects.md` EF3).
- **Hook 2a** (hunk O): a graph's CustomLighting stage may call `ArpgMultiplySpecularLight(m)`, PoE2's `MultiplySpecularLight`
  (`utilitynodes.ffx`:7515-7523): the pixel's whole specular, the lights' and the cube's, is scaled by the product of the calls before
  the one cap. `Engine/specular_wetness_mult` uses it to take the ground's own highlight away under the water (w above 0.9).
- **Wetness** (`water.md` §4): a graph reads the frame's wetness target through `Include/Wetness.hlsl` (`ArpgReadPixelWetness`,
  `ArpgPixelWetness`, PoE2's `SmoothStep` and `NormalVarianceToRoughness`): `Engine/specular_wetness_mult` (albedo to 30%, the normal
  flattened, gloss to 0.95, the specular gone above 0.9), its world-space twin `Engine/specular_wetness_mult_wspace` (wetness from the
  world height, no target read) and `Materials/Environment/Wetness/wetness_blend`. No graph reads a float: there is no `_ArpgWetness` global any more.

## MM6. Not here, and why

What the model does not hold, or holds another way:

- **A pixel lit at a position its graph moved** is the URP patch's hook 3: every combination hands `ArpgSurfaceOutputs`' final
  position to it.
- **The ground's list is code, not a combination:** one shader (`SG_GroundCorners`) runs PoE2's `base`, the cell's kind, every
  slot's `PBRGroundBN` and `Engine/specular_wetness_mult`'s two stages (calling that graph's own functions) over the zone's one
  material chain (`ground.md` §10), and a set's `_V` array is written only where the splat floor still reads it.
- **Not graphs of the model:** the effects' graphs (the effect shaders are `effects.md`'s); curves as textures (they wait for the
  first graph that has one).
- **A `custom_depth` graph is refused:** Shader Graph has no depth output.
- In the model, each with the system it serves: the `wetness_blend` graph and the derivative gloss with the wetness target
  (MM5), the doodad list with the grass's renderer and the decal list and the graph decals with the decals (MM3, MM4).

## Cost

The combinations draw through URP's Lit Specular workflow with the same passes as any Shader Graph Lit surface. Their cost per bundle
is in `Docs/Reference/PoE2/rendering-ledger.md` §24c (the converted kit against the `SG_KitLit` template).