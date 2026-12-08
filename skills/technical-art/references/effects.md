# Effects in the frame: PoE2's effect keys, depth write, fades, sort, caps, steps, world-space targets, dynamic culling and debug views

The frame side of every effect, read from client 0.5.5.10. The look of an effect is the vfx skill's craft (every effect today is a
placeholder); this is what every effect, placeholder
or not, sits on. The wind, burn and walkability targets are EF8; the dynamic particle culling and PoE2's debug views EF9.

Where the rest lives:
- PoE2's readings: `Docs/Reference/PoE2/rendering/17-effects-in-the-frame.md` ("17.6" below is its §17.6), and the later reads
  in the same folder, `24-stage-d4b-reads.md` (keys, depth write, fades, sort, caps, steps), `25-stage-d4c-reads.md` (wind, burn map,
  walkability), `26-stage-d4d-reads.md` (culling, debug views), `27-stage-d4e-reads.md` and `28-stage-d4g-reads.md` (the air, the
  groups);
- what differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §34 to §36, §39 and §40;
- the design: `Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md` §8.3 ("Effect keys", "Fades", "Culling"), §8.13 to
  §8.15 and §8.19;
- the game's rules for every effect (GPU for visuals, CPU for gameplay): `Docs/Engineering.md` §10.

## EF1. Every effect names its bucket and effect order (PoE2's keys)

PoE2 picks an effect's bucket from its material's graphs (the last `overriden_blend_mode`; a GPU pass with none is 7 Opaque, 0x141366b14) and
its place inside the bucket by `effect_order` (0 to 6, 5 unset), never by distance (17.6, 17.10). Ours:

- **An effect material** (under `Assets/Game/Art/Materials/VFX` and `Assets/Game/Art/VFX`) that blends carries the override tag `ArpgBucket` with
  PoE2's bucket name and, where not 5, `ArpgEffectOrder` (`FrameOrder.Apply`). ARPG > Tech Art > Apply Frame Order writes the tag from
  the material's place (its blend factors, its shader's tag) and `FrameOrderSetup.EffectMaterialProblems` fails one without it.
- **A shared VFX layer** (`Assets/Game/Art/VFX/Graphs/*.vfx`) has its PoE2 keys in `<layer>.passes.json` beside it
  (`Game.EditorTools.VfxLayerKeys`): `render_passes`, one an output in the order `SharedVfxGraphs` makes them, each with PoE2's own key names:
  `blend_mode` (absent: 7 Opaque), `effect_order`, `render_state_overwrite` (`depth_write_enable`, `depth_test_enable`,
  `disable_depth_write_if_blending`), `optional`, `culling_prio` (Gameplay, Important, Cosmetic, Debug), `culling_tag` (Misc, Blood,
  ScorchMark, GroundImpact, Footprints, Environment, Remains), `independent_group_culling`, and ours, `kind` (EF2); and the layer's
  `is_persistent`. Unknown keys and names are refused. ARPG > VFX > Build Shared Graphs writes them into the graph
  (`VfxGraphBuilder.ApplyLayerKeys`): each output's sorting priority from its bucket (its queue − 3000), its depth write (EF2), sort on (EF4);
  the layer's renderer takes the passes' effect order (the last that is not 5) as its priority when a scene is saved.
- A new effect: a material takes its tag (Apply Frame Order) or names one; a new shared layer gets its `.passes.json` first, or the builder
  throws. `EffectFrameTests` and `FrameOrderTests` fail anything out of place.

## EF2. Depth write is PoE2's rule (the default is PoE2's majority, by count)

PoE2's pipeline builder (0x1411c27d5-0x1411c2856): the bucket's state, then `depth_test_enable`, then `depth_write_enable`, then
`disable_depth_write_if_blending`, which turns it off above bucket 11 and wins. PoE2's converted quads carry that flag from their
`Conversion/face_*` graph and every trail from `trail_default` / `trail_camerafacing`; GPU emitters and meshes do not. Ours is
`FrameOrder.EffectDepthWrite(bucket, kind, …)` over `FrameOrder.EffectKind`: a Unity ParticleSystem billboard (`VfxParticle`, URP's particle
shaders) is a converted quad, its mesh mode a converted mesh, a VFX Graph quad or mesh output a GPU pass, a strip, TrailRenderer or LineRenderer a
trail, any other effect mesh a GPU mesh. **The default of `depth_write_enable`** where nothing sets it follows the count of PoE2's own draws
(`FrameOrder.DefaultEffectDepthWrite`): off in every blended bucket but 15 BackgroundGBufferSurfaces (107 of 121 of PoE2's write) and 21
PremultipliedAlphaBlend (536 of 836); the opaque and alpha-tested buckets keep their state. An effect that must write where the default does not
says so: `ArpgDepthWrite: true` on the material (the placeholder ice in 16, as 684 of PoE2's 1,541 draws there), `depth_write_enable` in a layer's
keys (the ice layers). A shader with `ZWrite [_ZWrite]` takes the rule's value from Apply Frame Order; a fixed `ZWrite` line must agree with it.
Test 2 (`Tools/poe2/rendering_read/effects/test_effect_bucket_counts.py`) recounts the rule over every `.pet` and `.trl` in the client.

## EF3. The fades: `Include/EffectFades.hlsl`

PoE2's fades are graphs on the effect's material, not a renderer feature. `EffectFades.hlsl` copies each (metres, PoE2's value beside it; the C#
twin `Game.Core.EffectFadeMath`, `EffectFadeTests`); `Include/DepthDistance.hlsl` holds the two nodes it shares with the contact fades:

| Ours | PoE2 (client 0.5.5.10) | What |
|---|---|---|
| `ArpgEffectDepthDistance(p, uv)` | `DepthDistance` (effects.ffx:169-195) | the scene behind the pixel less the pixel, **radial** from the camera; discards where negative |
| `ArpgSoftAlpha(a, d, centre, steepness, 0.2)` | `softalphaparticle` (20 wu) | a × saturate(SmoothStep(d / 0.2 m)); centre and steepness the material's (PoE2's values per material not counted); the graph also takes `DisableEarlyZOpt` |
| `ArpgSoftColour(d, 0.2)` | `softcolorparticle` | the colour × saturate(d / 0.2 m) |
| `ArpgSoftNoBias(p, uv, 0.5)` | `softalphanobias` (depth test off, 50 wu) | saturate(dot(scene − p, view) / 0.5 m + 1) |
| `ArpgCameraFade(a, p)` | `camerafade` | nothing within 2.0 m of a point 0.5 m below the camera, all past 2.3 m |
| `ArpgCameraFadeNoise(a, p, uv, 6, 7)` | `camerafade_noise` | 6 → 7 m (per material), through SmoothStep with centre Noise31(**UV** × 100) and steepness 0.5 |
| `ArpgFadeByTime(a, t, tool, start, info, alphaTest)` | `FadeByTime` (legacy.ffx:706-728) | `fade_time_info` (active, out, in, alpha-test max; defaults 1, 1, 0, 0.5 s); start max(tool_time, start_time) |
| `ArpgContactRender` | `contactrender` | an alpha test on 1 − saturate(SmoothStep(d / 0.5 m, 2, 1)) |
| `ArpgContactZBias`, `ArpgDeviceDepth` | `contactzbias` | 0.5 m along the view ray in the depth-only passes; (noise − 0.4) × 0.5 m with its own depth in colour |
| `ArpgCameraDepthBias(p, bias)` | `cameradepthbias` | the vertex toward the camera by its bias (PoE2's cm ÷ 100) |
| `ArpgClipWithBias(clip, b)`, `ArpgProjectionWithBias(p, b)` | `ProjectionWithBias` → `Projection` (internalonly.ffx:770-790) | clip w less b × the camera's near / 0.75 m (`scene_depth_bias_scale`); the second for a stage that can move only the world position (Shader Graph): the point whose projection is the same after the divide |

`ArpgPoe2SmoothStep` is the client's node exactly (no clamp on the centre: `contactrender` pivots at 2). `VfxParticle` fades by `ArpgSoftAlpha`
(`_SoftDistance` 0.2 m, `_SoftCentre` 0.5, `_SoftSteepness` 0: linear); VFX Graph's planar outputs keep VFX's own soft particle at 0.2 m (the shared layers' look); a
quad output that takes PoE2's per pixel shades with `SG_VfxSoftSprite` (`SharedShaderGraphs.BuildSoftSprite`, `VfxSoftSprite.hlsl`: `ArpgSoftAlpha`
over `ArpgEffectDepthDistance`, its centre and steepness the exposed `_SoftCentre` 0.5 and `_SoftSteepness` 0) as a composed output, the particle's colour
and alpha linked into `_ParticleColor` and `_ParticleAlpha` (`EnginePiecesPlayTests` measures it in the frame, the camera held still and PoE2's GI
off; its gap is the geometry's within 0.6 mm, `SoftFadeDepthPlayTests`). The fixture `Assets/Tests/EditorTools.Tests/Fixtures/poe2_frame_effects.json` holds every number;
`Tools/poe2/rendering_read/fades/test_frame_effects_fixture.py` holds it to the client.

## EF4. Sort, caps and steps

- **Sort.** PoE2 sorts every native GPU emitter on the GPU, back to front by projected depth, in windows of 256 shifted 128 on odd frames (17.6).
  Every VFX output of ours sorts on, by **camera depth**, back to front (VFX Graph's full sort a frame; its sorting and update settings are in the package source's
  `VFXAbstractParticleOutput`, `VFXSortingUtility` and `VFXAssetEditor`). Between draws: bucket, then effect
  order (the renderer's priority), then state; never distance.
- **Caps** (`Game.Core.EffectFrameRules`): 8,192 particles an emitter, 1,638 a persistent (ring) one (0x141365fe8): a layer's capacity over its
  cap fails the build of the graph and `EffectFrameTests`. The pool's 599,186 particles, 26,214 emitter records and 65,536 bones are budget lines
  (`budgets.md` §5), not engine cut-offs: VFX Graph allocates per system. Groups: the next power of two of `group_size` in 1..64.
- **Trails**: PoE2's segment rule, clamp(trunc(max(q, 1) × 30 × d) + 2, 18, 256) (0x14139fe74), is `EffectFrameRules.TrailSegments`: a strip layer's
  capacity per trail. No shared strip layer exists yet; the first trail takes it, with `kind: Trail` in its keys (no depth write above 11).
- **Sub-steps.** PoE2 runs n = clamp(ceil(dt × 58.8235), 1, 8) equal shares of the frame (`EffectFrameRules.SubSteps`). Ours: VFXManager's fixed
  step 0.017 s and max delta 0.136 s (`ProjectSettings/VFXManager.asset`), every shared layer on Fixed Delta Time with exact steps
  (`SharedVfxGraphs.FixedStepMode`): steps of 17 ms from an accumulator, not equal shares.

## EF5. Starting an effect: PoE2's CPU limits (`Game.Core.EffectSpawnDedup`)

Both run once, on the tick an emitter starts, and only when its `emitters_per_sec` is 0 or more; the default −1 skips both (0x141243a6b):
- **the old limiter** (`enable_cpu_culling2` off; 0x141241bc0): 32 × 16 screen cells with a cell of margin each side, one next-allowed time a
  template a cell (now + 1 / rate); a rate under 1e-7 refuses every start;
- **CPU culling 2** (on): maps emptied each frame and refilled by the starts younger than 1 / rate; a start's key (0x1413c9630) is its template,
  its screen point in cells of c = 2^trunc(log2(trunc(r × 4096 / 3))) 4096ths of the screen and its section; a hit in the 3 × 3 cells round it
  refuses it. r = R √3 × P / D, R `cpu_culling_effect_world_radius` (15 wu) × the largest scale.
**The call**: `EffectStarts` on the frame order (`FrameOrderFeature.EffectStarts`; `EffectStarts.Allows(effect, keys)` reaches it) runs,
before a shared layer starts or fires, the optional rule (an effect whose passes are all optional waits while the aggression is above 0.5), then for a
template whose rate is 0 or more the limiter its keys pick, at the effect's screen point on the game camera. A template's keys are
`Game.Core.EffectStartKeys` (`emitters_per_sec`, `enable_cpu_culling2`, `cpu_culling_effect_world_radius`, the template's name; PoE2's defaults skip both
limits), a field of each `VfxSpriteLayer` (`StartKeys`); `VfxSpriteLayer.Start` and `Puff` and Glacial Bloom's bursts call it. Every placeholder has PoE2's
rate −1, so neither limit runs today; an effect's own keys and an effect director are not built (they come with the effects themselves: the vfx skill).

## EF6. The roof fade on effects

An object whose `RoofFadeObject` sets `set_roof_fade_dynamic_parameter` writes 1 − its drawn value to the exposed float `roof_fade` of every
`VisualEffect` under it, when the value changes (`RoofFadeSystem`; PoE2's `General/RoofFade.fxgraph` reads it and dissolves the effect with the
roof). A graph reads it by exposing `roof_fade`.

## EF7. What is not here yet, and where it goes

- The dynamic particle culling and the debug views: built (EF9). The wind, burn and walkability targets: built (EF8).
- The effects' engine pieces: the radial soft sprite output (EF3), the start checks (EF5), PoE2's air (EF8), all in the test layer
  `Assets/Tests/EditorTools.Tests/Fixtures/Vfx/VFX_EnginePieces.vfx` with an optional pass (EF9); where each is used is decided effect by effect (the vfx skill).
  The group rule on strips: built (EF9), in the test strip layer `VFX_CullingGroups`; no shared layer of ours is grouped yet.
- PoE2's culling graphs on an effect (`onlycullsome`, `donttriggeronspawn`, `triggereveryframe`, `triggeronaggression`, the speed by aggression or
  density), an effect's own `culling_prio` and its optional passes: set per effect, on EF9's keys and calls (the vfx skill).
- Each effect's look (lit by default per Engineering §10, its fades and soft edges through `EffectFades.hlsl`, its culling priority): the vfx skill.
- Standard-lit particles read the GI as a mesh does (17.8: PoE2's do); only PoE2's six-point lighting and volumetrics skip the GI's occlusion,
  and no six-way output of ours exists.

## EF8. The world-space targets: wind, burn map, walkability

PoE2's three targets the effects read (reference 17.11 to 17.13 and part 25), drawn by the frame order's WorldSpace
step at `BeforeRendering`, before URP's VFX update, once a frame for the game camera. The class: `Game.Presentation.WorldSpaceTargets`
(`FrameOrderFeature.WorldSpace`); Core twins `WindRules`, `WindSources`, `BurnRules`, `WalkabilityRules`; readers
`Include/WorldSpaceTargets.hlsl`. Everything here is read from the client's code and files (reference parts 17 and 25) unless marked.

| Target | Size and format | Where it lies | What writes it | Runs |
|---|---|---|---|---|
| Wind (`_ArpgWindTex`) | 512², R16G16_SFloat, cleared each frame | over twice the camera's ground cut, its centre on a whole texel (`_ArpgWindRect`) | every live wind source, added (bucket 34: `Hidden/ARPG/WindSource`, a pass a shape) | while `screenspace_effects` is not 0 |
| Burn map (`_ArpgBurnTex`) | max(128, 5 × tiles) a side, R16G16B16A16_SFloat, kept | the area's terrain rectangle (`SceneHeightMap`'s; `_ArpgBurnRect`) | `TerrainBurn.compute` (progress, clear), then the fire sources (bucket 35) | while `screenspace_effects` is not 0; reset when the area changes |
| Walkability (`_ArpgWalkabilityTex`) | 736 × 184 RGBA8 (region 0 of four) | 4,000 units round the player, snapped to a texel of 21.74 | `DynamicWalkability.compute`: the jump flood over the walk grid's mask | always |

**Adding wind** (an effect, a skill, a monster): `WorldSpace.Wind.Add(WindEvent, position, axis, scale)` with PoE2's `WindEvents` fields
(`WindEvent`, PoE2's units: world units and seconds); call `WindSources.Follow` each frame with the object's bone, which moves only a template
that sets `is_attached` (PoE2's 0x1428ce2e0: any other stays where it started, the player's Wake included); `WindSources.Release`
ends it (a persistent or continuous one fades over its duration). Eight shapes, 256 live a shape, the oldest erased. The player carries PoE2's Wake
(`PlayerPositionGlobal`). **Adding burn**: `WorldSpace.AddTerrainBurn(position, radius in navigation cells, intensity)`, PoE2's script call.
**PASS Burn's two sub-passes**: the first draws every fire source, never culled (PoE2's kind 14, filed under the
world-space view); the second the objects whose material is in bucket 35 that the game camera sees (`WorldSpace.AddBurnDraw(renderer)`,
culled in `Prepare` by the camera's frustum, drawn after the fire sources with each such sub-mesh's material, pass 0). A bucket-35 shader
places its world points on the map with `ArpgBurnClip` and adds with `ArpgBurnAdd(intensity)` (`Include/WorldSpaceTargets.hlsl`; PoE2's
BURN_RTT output, One add One). The client's data puts no material in bucket 35, so the list is empty in every zone today.

**Reading them** (`Include/WorldSpaceTargets.hlsl`): `ArpgSampleGlobalWind(position, decay)` (PoE2's `SampleGlobalWind`: the target's wind
fading with height, the fire's updraft, curl noise; world units a second), `ArpgEnvironmentWind` (the particles' `environmentwind` graph),
`ArpgBurnSample` and `ArpgBurnTemperature`, `ArpgSceneColliders` and `ArpgStaticCollidersSample` (the distances and directions to the walk
grid's and the projectile grid's nearest edge, 0 to 400 units). A shader that includes it needs nothing bound: `BindFallbacks` binds black
until a target exists (a compute refuses to run otherwise). Grass reads the burn, never the wind (PoE2's grass line is commented out).

**The VFX layers**: the sprites' and the debris' updates carry `environmentwind` round VFX's drag (the drag runs in the wind's frame), its
exposed `WindInfluence` (0, 0) and `WindDecayHeight` 300; an effect sets its influence as PoE2's effects place the graph.

**PoE2's air** (reference 28.1, 28.2): `SharedVfxGraphs.AirBlock` puts PoE2's `air` graph in a layer's update in place of VFX's Drag:
environmentwind's wind velocity w, then k = saturate(|w − v| × (1.29 × 0.001) × π (size / 2)² × (0.5 × 0.47) × inverse mass × dt) in PoE2's world units,
v += k (w − v) and the position += k (w − v) dt (`Include/ParticleAir.hlsl`, twin `Game.Core.AirRules`). A particle's `mass` is then PoE2's (500 at spawn), its scale's volume divides the inverse mass and its cube root scales the size; the frame fraction is 1 (VFX spawns at the step's start).
Exposed: `WindInfluence`, `WindDecayHeight`, `AirDensity`, `AirResistance`. The test layer runs it; the shared layers keep VFX's drag.

**Two readings that correct earlier ones** (reference 27.3, 27.4): a source follows its bone only with `is_attached`; the Jet's band phase is the Explosion's.
**Not here yet**: the cost (not measured yet); a custom fire source's material; the animation events that restart a continuous
source, as PoE2's do for the player's Wake.

## EF9. Dynamic particle culling and the debug views

PoE2's particle budget of a screen tile (reference 17.5 and part 26). The class: `Game.Presentation.ParticleCulling`;
twin `Game.Core.ParticleCullingRules`; shaders `Include/ParticleCulling.hlsl` and `WorldSpace/ParticleCullingResolve.compute`. Everything here is read from the
client's code unless marked.

- **The grids** (constants, no setting changes them): main 128 × 64 tiles of 512 slots, persistent 32 × 16 of 32, each tile 4 meta uints (kept, new,
  chance, density) and its list; the outer ring of tiles lies off screen. Ours adds an admit list a grid. The buffers are made and bound as
  globals before the first scene (every VFX update declares them; a compute refuses an unbound buffer). They are structured buffers of uints (`GraphicsBuffer.Target.Structured`, stride 4;
  the shaders index them in uints, `ARPG_DYN_CULL_META_POS` PoE2's byte offset / 4), where PoE2's are raw: Unity's Vulkan and Metal translator
  mistook a raw atomic for a structured one and every layer's update failed on Vulkan (the fault was observed; the fix is our own reasoning, not verified: `constraints.md` C18).
- **Step 1, the update** (every shared layer's last update block, `DynamicCulling` → `ArpgDynamicCullingOutput`, written by
  `VfxGraphBuilder.ApplyLayerKeys` from the layer's keys; its state the custom attribute `arpgDynCull`): a particle's first update with a priority
  above 0 arrives in its tile (the next slot; past a full list a random slot by the chance W / (W + p)); every other live particle counts itself once a
  culling frame. At its next update after the resolve an arrival is admitted by its key or dies.
- **Step 2, the resolve** (the frame order's culling step, `BeforeRenderingShadows`, the game camera once a frame): each tile's limit
  min(slots, (min(used + 1, slots)) × f(v, shape) + 0.5) less its kept count, v = saturate(vignette × aggression), shape 1 − 2 × used / slots: an empty
  tile keeps 1 − v² of what arrives, a full one (1 − v)².
- **The aggression** (`ParticleCulling.Tick`, from `FramePacing`'s frame in players): climbs at 2.6316 r − 2.5 a second above r = 0.95 of the budget
  max(1 / `dynamic_resolution_fps`, the frame's busy time), falls at 0.5 − 0.475 / r below; 0 whenever `use_dynamic_particle_culling2` is off (the
  defaults; Low turns it on). With it 0 a tile only drops arrivals past its 512 slots. Held as a half, with last frame's beside it
  (`_ArpgCullingAggression`).
- **Priorities** (a template's `culling_prio`; absent = Gameplay): Gameplay 0 (never arrives, never culled), Important 100, Cosmetic 1, Debug 0.
  A layer's keys give its default; an effect sets its own: `ParticleCulling.SetPriority(effect, CullingPrio.Cosmetic)`. An effect whose passes are all
  optional asks `ParticleCulling.Starts(true)` before it starts; an optional pass's particles hide above 0.5.
- **The debug views** (`Game.Core.DebugViews`, PoE2's 55 in its table's order): ARPG > Tech Art > Debug Views. Dynamic Culling, Global Wind,
  Fire Sources, Walkability, Terrain Heightmap, Projectile Hull and Depth are `Hidden/ARPG/DebugView`'s passes over the frame after the post at the
  overlay's strength (1: PoE2's `debug_overlay_strength` is unreadable); the material and lighting views are URP's Rendering Debugger
  (`DebugViewSelection`): they act through URP's `DEBUG_DISPLAY` variant, which every Shader Graph surface carries and every hand-written surface shader of
  ours declares (URP's keyword, not ours: C11; stripped from release players); a new hand-written surface shader adds
  `#pragma multi_compile_fragment _ DEBUG_DISPLAY` and hands URP its `InputData` and `SurfaceData`. Each other row says why ours has none. Editor and development builds only.
- **Tests**: Core `ParticleCullingRulesTests`; EditorTools `ParticleCullingTests` (test 15: the resolve on both grids equal to the twin, the controller's
  gates, every layer's computes compiling with the step on the editor's API, no raw buffer's atomic in our shaders, the overlay's passes); PlayMode `ParticleCullingPlayTests` (the proving ground: 200 Cosmetic
  sprites all live at 0 and none at 1, Gameplay ones always, 1,000 from one still point capped at 512); the fixture's `dynamic_culling` and
  `debug_views` rows held to the client (`test_frame_effects_fixture.py`).
- **An optional pass in a real layer**: the test layer's output 1, its keys `optional: true`, compiles with its block and is hidden above 0.5
  (`EnginePiecesTests`, `EnginePiecesPlayTests`).
- **Groups** (reference 28.3): a layer whose particles come in PoE2's groups (born, living and dying together) sets PoE2's
  template key `group_size` (2 to 64) in its keys and is one strip system of exactly that many a strip, a strip one group (the builder refuses
  anything else). Its effect takes a range of the group table before it starts, `ParticleCulling.ReserveGroups(effect)`, and gives it back,
  `ReleaseGroups`; with no range its members cull alone. Each member's update writes its record (`ArpgDynamicCullingGroupMember`); the frame order's
  culling step runs `GroupLeads` before the resolve (the last member in a tile leads with the tile's count: one arrival for the group, SPAWN + 1 and
  COUNT + count − 1) and `GroupVerdicts` after it (the group culled when max(1, trunc(triggered^¼ + 0.5)) of its leads were refused; with
  `independent_group_culling` each member's own; a member no update wrote ends its group, unless the verdict culled it, which leaves its record
  hidden), and each member reads the verdict at its next update. Twin
  `Game.Core.ParticleGroupRules`; tests `ParticleGroupRulesTests`, `ParticleGroupsTests` (the GPU passes equal to the twin), `ParticleGroupsPlayTests`.
  The table is 131,072 records of six uints (3 MiB, `budgets.md` §5). Read from gpuparticles.ffx:610-699, 3131-3426, 3927-4279; where ours
  differs it is our own reasoning, not verified.
- **A frame test of a fade** holds the follow camera still (it eases toward the hero for seconds after a scene loads) and reads the fade with PoE2's GI
  off or away from the edge where the effect meets a face: the GI spreads an Unlit effect's full-bright light over the surfaces round it (`SoftFadeDepthPlayTests` reads the gap itself, within 0.6 mm).
- **Not here yet**: the cost (not measured yet; to be measured with EF8's).
