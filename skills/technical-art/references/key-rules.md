# Key rules at a glance

The rules that are easiest to forget, one entry each. The detail, the reasons and the checks are in the reference
each entry names. Rule ids (C1, SH3, O3, P5 ...) are the ids used inside those references: C in `constraints.md`, SH in
`shaders.md`, MM in `material-model.md`, O in `occlusion.md`, EF in `effects.md`, L in `lighting-support.md`, PC in
`post-chain.md`, Q in `quality-tiers.md`, T in `tools.md`, B in `budgets.md`, P in `profiling.md`, R in
`technical-check.md`. `Docs/Engineering.md` §5 in the game repository states the renderer and shader rules (C1 to C4,
C9 to C11, B1) for every craft that writes one.

- No MaterialPropertyBlocks, no Animator above static meshes, no `OnBecameVisible` on renderers: each drops a renderer
  out of the GPU Resident Drawer (C1–C3). Per-placement variation comes from a world-position hash (C4).
- Nothing direction-dependent is baked into a tile: the sun is realtime; tiles may bake AO and their own lamps; every
  reflection and the room ambient are the area's two cubes, baked in the editor, never a probe (C6–C8, `lighting-support.md` L5).
- Every custom shader has DepthOnly and DepthNormals passes, clipped exactly like its colour pass, or it vanishes with
  depth priming (C9). Shader Graph for lit surfaces, maths in shared HLSL includes (SH1).
- ShadowCaster passes are never dithered or faded (C10), but for the roof fade: PoE2's world-space noise dissolve
  clips there too, and a shadow-only lid that never fades keeps a room in shade (O3).
- Keywords: at most two Shader Feature keywords per shader, no Multi Compile of our own; options switch by uniform branch
  or by material (C11).
- A new surface is a recipe (`.amat`) over PoE2's graphs (`.agraph`), merged by PoE2's rules into one generated Shader Graph a
  combination (ARPG > Tech Art > Build Combinations); never a hand-made template or a Material Variant (SH17, `material-model.md`).
- Readability is PoE2's three things (`occlusion.md`): the roof fade (a recipe with `roofsection` takes `Engine/roof_fade`
  last; `RoofFadeSystem` tests PoE2's probes along its fixed ray and writes each key's material copy), the see-through cut (the graph
  `General/SeeThroughFade`, reading `PlayerPositionGlobal`'s `_ArpgPlayerPosition`) and the outline (`OutlineTarget` → `OutlineDraws`,
  `Hidden/ARPG/Outline`'s mask and rim drawn after bucket 28). No silhouettes, no occluder fade, no foliage reveal, no dither.
- A graph whose node discards in every pass (PoE2's `sideeffects` fragments: AlphaTest, SeeThroughFade) carries the flag `sideeffects`:
  its combination is alpha-clipped so the cut reaches DepthOnly, DepthNormals and ShadowCaster (`material-model.md` MM1, MM3).
- Ground in world XZ; one planar projection, never mesh UVs, so rotated and mirrored tiles can't seam (SH3); only a tile's
  painted user masks read the mesh's UV0 and UV1, as PoE2's do.
- A ground cell is PoE2's (`ground.md` §10): `GroundChooser` gives it one of the twelve kinds from its corners, their
  ground indices and its tile, `SG_GroundCorners` draws every kind in one shader from the cell textures, each material's PoE2
  keys come from the floor's table, and the ground's wetness is the water system's Wetness target through `Engine/specular_wetness_mult`; no
  porosity, puddle level, variance array or wetness float on the per-corner floor.
- A ground scatter pattern is PoE2's `.dlp` file, imported by `DoodadLayerImporter` (read by the zone generator's `DlpFormat`), every key
  PoE2's; whether its pieces cast is their material's ShadowCaster pass, and the pinned points repeat with the area's `ground_scale`
  (`scatter.md` §9). A ground material's puddles and wet blend are PoE2's per-material graphs on the floor's table (`ground.md` §10).
- Ground scatter is placed as PoE2's client places it (`scatter.md` §4): a block of 3 x 3 tiles a layer on its own
  `minstd_rand` from seed B, the layer's corner mask, coverage of at least 0.15 through the renderer's masks, MinEdgeScale on it, the
  walk test the generator's walk grid (`WalkGridScatterGround`); single precision in the client's order. A generated zone's floor is its
  generator's pass 35 pick taken whole (`ground.md` §3, §9): no corner rules, an unpicked corner empty.
- Where a scatter layer grows is PoE2's `.mtd` lines (`scatter.md` §11): a ground type's material lines name their `.dlp` layers
  in the zone's ground rules, the ground pass keeps each corner's picked line (`GroundMaps.CornerLines`), and a layer grows in a cell a
  corner of which picked a line naming it; a zone finds the layers by path in its `DoodadLayerSet`. There is no `GroundScatterSet`.
- Ground scatter draws through `GroundScatterRenderer`, PoE2's doodad manager on one BatchRendererGroup: the 7 x 7 chunks round the camera's
  target placed as they enter, one draw command a record, `FlipWinding` on a mirrored one; a piece's material is a doodad recipe
  (`"draw": "doodad"`), whose grass graphs wave, push and burn it by the per-instance flags; disturbers come only from footfalls
  (`scatter.md` §10).
- An ocean tile section (`Ocean`, `NonsplashyOcean`, `Deep_Ocean`) is `Engine/base`, `Engine/terrain`, `Environment/BreakingOceanWaves`,
  and needs an ocean field (with the grey its wave direction is normalize(0), as PoE2's) and `scene_planar_size` (every bake sets it); its
  fixed textures are `OceanLookups`' globals. A recipe whose merged bucket is 4 is a Wetness list: `C_<id>.shader`, one `ArpgWetness` pass
  (`Combination.WetnessOnly`). The flood wave is PoE2's grates' map (`FloodWaveField`); nothing writes its phase, so the game's stands at 0
  (`water.md` §13).
- A chasm (`ChasmObject`) blends into the ground through PoE2's ground-blend graph on its own material copy (the floor's arrays and
  the slice under it) and clears the scatter's circle (`ExcludeCells`, 34 or 11 cells, live chunks rebuilt); a ground material's rain is
  PoE2's `RainAdd_Ground` (flag 16, rows 8 and 9), which no rain key drives (`scatter.md` §12, `ground.md` §10).
- An integer never goes to a shader as a float's bits (`asfloat`): the Linux editor zeroes the denormal, so URP's light-layer
  masks go up as two exact halves (C17, the URP patch's hunk R).
- An atomic goes on a `RWStructuredBuffer<uint>` (`InterlockedAdd(buffer[i],...)`), never a raw buffer's method: Unity's Vulkan and
  Metal translator mistakes some raw atomics for structured ones, which DirectX never shows (C18).
- A flipped piece is a negative scale on its own renderer, right on every bundle; never a negative scale in an instanced
  batch, which draws it inside out (C16).
- URP's occlusion map darkens indirect light only; direct-light micro-shadowing is our own term (SH8).
- Transparent surface graphs turn "preserve specular" off, or sheen and glow ignore their soft edges; with one shadow
  cascade URP's screen-space decal projectors are mis-shadowed, so decals are mesh decals (SH9; `decals.md` §5).
- A decal on the ground is PoE2's ground decal (`decals.md` §11): a cell of an `.atlas` file (PoE2's text format, its material
  a recipe with `"draw": "decal"`) added to the zone's `GroundDecalManager`, whose mesh is the ground's own triangles under the
  decal's rectangle, kept whole and lifted 1 mm, depth-tested with no depth write and no depth bias, in its material's bucket at
  effect order 1; 7.5 m cells, one bucket an atlas, the atlas's spacing the only thinning, 1,200 vertices a bucket with the newest
  left out, the 5 × 5 cells round the camera's target alive, nothing ever removed, a town locked. An effect's ground mark is a
  graph decal instead (`decals.md` §12: `General/ContactProjectiveDecal` and the rest). There is no depth-reading decal quad and no `MeshDecalBatch`: a
  graph decal is lit where its graph moved the pixel (the URP patch's hook 3) and lays its mesh at or under the ground (`decals.md` §12).
- Every draw is in one of PoE2's 38 buckets, one render queue a bucket (`FrameOrder.Queue`: 2978 + b from 12 up), drawn
  by `FrameOrderFeature` in PoE2's order on every renderer (URP's own transparent pass draws nothing): the prepass and
  its depth steps, LateOpaque, the ground, a full-size copy, the water, a second copy, the refracting, the effects bucket
  by bucket with the quarter-size 19 and 20, GI's store, NoGI, then the Shimmer. Inside a bucket by effect order, which
  is the renderer's priority (order − 5), never by distance. A new material takes `FrameOrder.Apply`, a renderer
  `ApplyToRenderer`, or `FrameOrderTests` fails; every PoE2 number comes in through `PoE2Units` (`water.md` §8a).
- An effect is PoE2's in the frame (`effects.md`): an effect material that blends names its bucket (`ArpgBucket`, Apply Frame Order
  writes it) and a shared VFX layer its outputs' PoE2 keys in `<layer>.passes.json` (bucket, effect order, `render_state_overwrite`, culling
  keys), which Build Shared Graphs writes in; its depth write is PoE2's rule (`FrameOrder.EffectDepthWrite`: converted quads and trails never
  above bucket 11, the rest off in a blended bucket but 15 and 21 unless they say `depth_write_enable`); its fades are
  `Include/EffectFades.hlsl` (PoE2's radial DepthDistance, soft, no-bias, camera and noise fades, FadeByTime, contact render and z bias, the
  depth biases); every VFX output sorts by camera depth, holds PoE2's 8,192 cap (1,638 persistent) and steps on VFXManager's fixed 17 ms.
- The wind, the burn map and the walkability field are PoE2's world-space targets (`effects.md` EF8): `WorldSpaceTargets` draws them in
  the frame order's WorldSpace step before the VFX update (wind and burn while `screenspace_effects` is not 0, the flood always); wind comes
  only from `WindEvent` sources (8 shapes, 256 each, the player's Wake; a source moves with its object only when its template sets `is_attached`:
  `WindSources.Follow`), burn from `AddTerrainBurn` and fire sources, and every reader includes `Include/WorldSpaceTargets.hlsl`, never a target
  of its own. Grass reads the burn, never the wind; its glow is PoE2's spline table (`Include/SplineLut.hlsl`, `SplineTable`).
- Live particles thin by PoE2's dynamic culling (`effects.md` EF9): every shared layer's update ends in the culling step (Build Shared Graphs
  writes it; `VfxLayerKeys.Problems` fails a layer without it), the frame order resolves the tiles after the VFX update, and the aggression moves only
  while `use_dynamic_particle_culling2` is on. An effect's `culling_prio` is its own (`ParticleCulling.SetPriority`; absent = Gameplay, never culled);
  there is no particle scale by bundle. PoE2's debug views are ARPG > Tech Art > Debug Views (`Game.Core.DebugViews`).
- A layer whose particles come in PoE2's groups sets `group_size` (2 to 64) in its keys and is one strip system of that many a strip (`effects.md` EF9): its effect takes a range of the group table where it sets its priority (`ParticleCulling.SetPriority`, or `ReserveGroups`) and gives it back
  (`ReleaseGroups`, or when destroyed), the lead pass
  and the verdict pass round the resolve cull the group whole at max(1, trunc(triggered^¼ + 0.5)) refused leads, a member's death ends its group (a culled member's doesn't: its record stays hidden), and
  with no range its members cull alone. A frame test of a fade holds the follow camera still and reads with PoE2's GI off.
- The effects' engine pieces are PoE2's (`effects.md` EF3, EF5, EF8, EF9): a quad output that fades by PoE2's softalphaparticle per pixel shades with
  `SG_VfxSoftSprite`; a shared layer starts or fires only through `EffectStarts` (the optional rule and PoE2's two CPU limits, the effect's
  `EffectStartKeys`, PoE2's rate −1 skipping both); a layer that drags by PoE2's air takes `SharedVfxGraphs.AirBlock` in place of VFX's Drag, its `mass`
  then PoE2's (500). Each is held in the test layer `VFX_EnginePieces`.
- A render test draws its frame through `TestFrames.Render(camera)`, never `camera.Render()`: the editor drops a draw in the
  frame that compiles its variant, so a fresh Library reads black (`material-model.md` MM4); a test comparing frames of a moving
  surface holds the shader clock (`TestClock.Hold`), as URP's edit-mode clock is the real time, which a compile moves by seconds.
- Every budget line says measured or estimated, on which GPU, at which bundle (B1).
- Profile release players, never the editor, for GPU numbers (P1).
- VRAM in use is the Memory Profiler's graphics estimate from a snapshot of the development capture player, taken on
  every bundle, with Windows' own count of the player's video memory beside it (P5, P6). When a CPU line moves, the
  Profile Analyzer says which markers moved it (`profiling.md` §6).
- Lights and shadow maps are counted by URP for the capture camera, never from a scene's light list or a component's
  own count; a light line is a cap with no warn margin (P7; `budgets.md` §2). The Default bundle is judged at the
  recommended GPU, the Low bundle at min spec (B2a).
- The one pipeline asset has local-light shadows on, so every bundle's build has the variants that read one (a
  build with them off has none, and its cost is read against a second build: P8). The
  player's light has no shadow map on either bundle: its shadow is PoE2's screen-space march on channel 0 (Q10), and a light that is not a block light but the march should shadow (the scene builder's torch) takes
  `MarchedLight`.
- Cameras: everything is judged at the game camera, 1080p output, on both bundles of display options: Low (FSR at
  Balanced, 1 / 1.7 a side, AMD's FSR 3 with PoE2's jitter: `post-chain.md` PC8) and Default (NIS at the full size, sharpening at 0.15) (R4).
  Every game camera takes `GameCameraPose.ApplyFrame` (post on, SMAA ULTRA); there is no TAA, as PoE2 has none
  (`CameraSetupTests`).
- The post after SMAA is PoE2's (`post-chain.md`): URP's bloom, tone mapping, vignette and grading never run (the URP
  patch's hunk B); bloom has no threshold, the uber is `postprocessuber.hlsl`'s order, the area's post keys come through
  `PostFx.Area` and the options through `FrameSwitches`. A zone's Volume profile moves none of them.
- PoE2's vendor upscalers and Reflex run where the device runs them, and fall back to NIS where it doesn't (`post-chain.md` PC9,
  PC10): DLSS through Unity's NVIDIA module, XeSS and Reflex through the native plugin `ArpgVendor` (NVAPI, Intel's
  `libxess.dll`, players only); a vendor feature asks `VendorFeatures` (one a post-chain feature), never a static, and a
  new vendor library has its licence read and is recorded in `Docs/Assets.md` §5 before it is added.
- There are no tiers: one pipeline asset, one renderer, one quality level, and PoE2's [DISPLAY] options in two bundles,
  Default and Low. Every switch reads its option through `FrameSwitches` (`RenderOptions.Switches()`), never a
  bundle's name or a quality level; `RenderOptionsSetup.Problems()` fails a second asset or level (`quality-tiers.md`).
- The GI is PoE2's, ported from its shaders (`radiance-cascades.md`): it runs at `screenspace_effects` 2 only (the Default
  bundle; `GiFeature` is switched by the option), its sizes from `screenspace_effects_resolution` (`GiLayout`), and it traces the
  second colour output, never the picture. Every surface that lights through `UniversalFragmentPBR` reads the atlas and writes
  that output inside URP (the patch's hunk K): a new lit surface needs nothing, and a pass that draws lit buckets binds the target
  through `FrameOrder.BindsGiTarget`. The GI macro goes by the bucket (PoE2 refuses 4, 19, 20, 27, 28 and 32 to 37): the frame order
  sets it for each bucket's pass as `_ArpgGiPass` (`FrameOrder.GiPassOf`, `Include/GiPass.hlsl`), and the Shader Graph Unlit
  target writes PoE2's full-bright GI light (colour × alpha × 20); an effect shader of our own writes `GiOutputFullBright`.
- The area's fog is PoE2's screen-space fog (`fog.md`): the area file's `screenspace_fog` keys and the weather attachment
  its `area.player_environment_ao` names, a full-screen quad whose material marches camera to scene depth in layers at a quarter
  of the size (buckets 19 and 20), lit by every light through its shadow map, thinned round the player's trailing ghost, on
  both bundles. No distance fog (`RenderSettings.fog` off in every builder), no Volume haze, no light layer for the air.
- Every light is an object's `Lights` block (PoE2's keys and units) or the player's light: an `ArpgLight` beside its
  URP light writes PoE2's colour, its cutoff as the range and a falloff code that the URP patch's hunk G draws; one
  gather a frame keeps 256 point lights in order and 31 others, gated by `light_quality`, with no per-screen cap, priority
  or fade. A directional light never carries a code (`lights.md`; `lighting-support.md` L1).
- A `directional_limited` light is a box light (`lights.md` §7c): a URP additional directional light with a slot in the patch's
  `ArpgBoxLights` (hunk P), cut per pixel to its volume (PoE2's orthographic view, `BoxLightRule`) and, when the pick gives it a map,
  shadowed from `BoxLightsFeature`'s atlas (a quadrant of S / 2, the camera's casters, the sun's bias); never the scene's main light.
- PASS GameplayEffects' stages run in the Shimmer's composite (`post-chain.md` PC12): the decay map, the overlay, the darkness
  sphere and the map shroud, PoE2's uber code under our names on our own noise, driven through `GameplayEffects`; PASS DoF runs
  only with the area's `dof_enabled` and the renderer's byte (`DepthOfFieldScene`), before bloom (PC11).
- `renderer_type` takes effect at the next start (one relaunch with Unity's `-force-` switch, never from a forced start, never onto an
  API that failed: a fall writes the running API into the option, as PoE2's handler does, `RendererRules.Fallback`); textures
  stream by Unity's mip streaming to PoE2's target and headroom (`quality-tiers.md` §1). A row's quest flags pick its variant
  (mode 1) and its preload group loads a `PreloadGroupCatalog` group; PoE2's Abyss row is our `Corruption` marker.
- Every tiled point light's only shadow is PoE2's screen-space march (`ScreenSpaceShadowsFeature`, `lighting-support.md`
  L4): the gather hands it the tiled lights, a lit surface reads its channel at its own pixel through the URP patch's hunk I,
  and a shader that lights with URP's additional-light loop gets it for nothing. A bucket-8 material that cuts a shadow
  carries the `ArpgShadowHole` pass (`Include/ShadowHole.hlsl`).
- Shadows are PoE2's (`lighting-support.md` L4): at most four maps a frame, each S / 2 of `shadow_type`, kept by
  `LightGather`'s pick (type, then score at the camera's eye; no hysteresis, the same on both bundles); the sun's map
  PoE2's fit over the view's slab (the box light's feature), a caster past its near plane casting nothing; PoE2's
  rasteriser bias, 24-bit maps and 7-tap hexagon in the URP patch's hunk H, never URP's soft-shadow filters or biases; a
  shader reading the sun's shadow inside a loop defines `ARPG_SHADOWS_IN_LOOP`; no realtime shadow fades by distance
  from the camera. URP is embedded and patched for it: a new editor or URP goes through `Tools/urp/` and the `BoxLight`
  tests first, and `UrpPatchTests` fails until it has (`Tools/urp/README.md`).
- The room ambient and every reflection are the area's two cubes (`lighting-support.md` L5): a diffuse cube (32, 6 mips)
  and a specular cube (512, 10 mips), BC6H, baked in the editor by `CubemapBake` with PoE2's filters (specular mip i at
  `GetMipRoughness`), named by the area file and bound by `AreaEnvironment`, the blend's heaviest name each, never
  cross-faded. Every lit surface sums them as PoE2's do through the URP patch's hunk J in `UniversalFragmentPBR` (E = env_brightness + the lights' summed intensity × `direct_light_env_ratio`, `gi_additional_env_light` and
  `gi_env_occlusion`, the specular mip by `GetRoughnessMipGGX`, our GGX table `T_EnvironmentGgx` baked from Core, the cap of
  10), so a new lit surface needs nothing of its own; shaders that don't light through it get them as URP's ambient probe and
  environment reflection. No reflection probe, no bounce bake, no gradient ambient.
- A piece derived from a scan, Meshy or an SDF keeps none of its source's texture, collides with a proxy, fails below
  its class's texel density on its own baked maps, and takes its surface triplanar on world axes; every piece
  weathers by world height from the zone's one profile (T9, SH15, `kit.md` §10).

