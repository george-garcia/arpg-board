# Lighting support: the systems under a zone's lighting

**Where the rest lives.** PoE2's own: reference §7 (`Docs/Reference/PoE2/rendering/07-area-settings.md`), §8
(`08-lights.md`), §9 (`09-shadows.md`), §10 (`10-global-illumination.md`), §11 (`11-fog-and-mist.md`) and the later
client reads `19-stage-d2-reads.md` ("reference 19" below), all in that folder; client 0.5.5.10. What differs from PoE2
and why: `Docs/Reference/PoE2/rendering-ledger.md` §15 to §22. The design:
`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` and `05-gi-fog.md`.

A zone's lighting is data: its area files, its objects' light values and, while they last, its Volume overrides. This
file is the systems and the settings underneath: the pipeline asset, the renderer features, the atlas sizes and anything
per bundle. A project-wide look switch is judged on captures, with its black point and its cost checked (L6). Lights are
PoE2's object blocks (L1, L2), and the room ambient and every reflection are the area's two cubes (L5): there is no
`RoomBounce`, no fake bounce light under a fire and no reflection probe, so do not add one.

## Rules

**L1. A light belongs to an object: its `Lights` block, PoE2's.** (Reference §8; the implementation is `lights.md`.) A lamp, a brazier, a glowing monster, an effect and a light
with no prop each carry their own block (`<object>.lights.json`, PoE2's keys and units), made into URP lights by
`ObjectLights` with an `ArpgLight` beside each; PoE2's effects folder alone holds 687 such lights (`lights-folders.csv`).
**No pool and no per-screen cap:** one gather a frame (`LightGather`) draws at most 256 point lights in the order they
came and 31 spots and shadow-flagged lights, drops a light whose `usage_frequency` is above the `light_quality` option
(2 in the defaults, 0 on Low), and nothing else; no priority, no fade (PoE2's, 0x1411a7a30 and 0x1411a7c50).
**Every flagged light takes PoE2's falloff** through the URP patch's hunk G: a point light
min(10, 0.2 k² W / (d k / M + 1)²) with its sharp core (channel 1) or the player's soft one (channel 0), its URP range
the cutoff M √(2 Σ|colour|); a spot (1 − d / range) × its linear cone. Effect lights never cast shadows (`Docs/Engineering.md`
§10). The older `EmissiveLightPool` (caps 4 / 8 / 12) and `PooledLight` are still in the code and go with L2's zone kinds.
*Check:* `PoE2LightRenderTests` (the falloff read back within 2 %), `ObjectLightsTests`, `LightGatherTests`;
`LightGather.WriteReport()` says of every light whether it is drawn and why not.

**L2. Sockets are mounts; the block holds the light.** A light-carrying prop keeps its `LightSocket_<kind>` empties
as named mounts; a block light's `bone_name` names one (or a rigged prefab's bone), and
the kind suffix picks no value. Light cues with no prop are light-only objects placed as doodads
by the zone generator. The player's light is PoE2's (`PlayerLight`, driven by `EnvironmentSettings`
from `player_light` and `camera.z_rotation`: 800 units × the light-radius stat, channel 0, 100 units above the feet).
**Still in use, to be replaced:** `ZoneLights`, `ZoneLightRig`, `LightKind` and `ZoneLightRigImporter` (the kind table in
`lighting_rig.json`) keep the culverts' test scenes lit until that rig is written as area
files and blocks; their lights carry no `ArpgLight`, so the gather leaves them to their own caps (12 / 24 / 32 by
`light_quality`, `budgets.md` §2). Nothing new is built on them. *Check:* `ZoneLights.Report()` for the zone kinds' rig;
`LightGather.WriteReport()` for blocks.

**L2a. Lights have no rendering layers in PoE2.** Its lights carry no layer key (`lights-keys.csv`), so a block light
reaches every renderer: no fill, rim or character-only light. `RenderLayers` (default 0,
hero 1, no glint 2, characters 3, air 4) stays for the zone kinds and the hero's older key and rim; the
game still puts every character on `characters` (`InTheGameEveryCharacterIsOnTheCharactersLayer`), and renderer
layers for other uses are the frame's, not this rule's.

**L3. Ambient baseline.** **No SSAO on any tier** (occlusion comes from the GI and the materials, as PoE2's does, which has no SSAO in the game view: reference §10.8.3): occlusion is the materials' textured AO, the kit's direct-light micro-shadowing (`shaders.md` SH8), bent normals, the key's and the player's light's shadows, and the GI's visibility (the radiance cascades on the defaults bundle). Baked AO in tiles (direction-free, C6). **The room's
ambient is the area's diffuse cube** (L5), times E + `gi_additional_env_light` and (1 − `gi_env_occlusion`), plus the screen-space GI where `screenspace_effects` is 2: PoE2 has
no static bake and no gradient ambient. Adaptive Probe Volumes can't be baked per rotated tile (our own reasoning, not verified); not
used. There is no `RoomBounce` (a bounce grid worked out at load gave every renderer a MaterialPropertyBlock, against C1) and
no soft second light under a fire (`BounceLights`' fake bounce): do not add either. The fire air
`BounceLights` also placed stays as `FireAir`.

**L4. Shadow setup (PoE2's: reference §9, client
0.5.5.10).** The sun is realtime (C6). PoE2's frame has **at most four shadow maps**,
quadrants of one 4,096 atlas at `shadow_type` High and 2,048 at Low, so **every map is S / 2** (2,048 on the defaults
bundle, 1,024 on Low), whatever the light's type; in URP the sun's map is the main-light map and the others URP's local
atlas at its high tier, both set by `RenderOptions` from the option (two textures where PoE2 has one).
- **Who gets a map** (`ShadowPickRule` in Core, run by the scene's `LightGather` after its gather; `lights.md`): of
  the dynamic lights with the shadow flag (a spot's `casts_shadow`, a point light's profile 42) and the sun while it
  casts, a stable sort puts the higher PoE2 type first (sun, point, spot) and then the higher score at a ±1-unit box
  round the camera's eye (the sun and a flagged point light score infinity; a spot its cone's measure, reference 19 §B.3), and
  the first four keep their map that frame. **No hysteresis, no fade, no per-light budget**, and the same on both
  bundles: a zone's lights keep their shadows on Low. Tiled point lights never have a map.
- **A profile-42 point light** casts as one downward spot of 179°, inner = outer (PoE2 draws one
  paraboloid of the hemisphere below; URP has none), its `shadow_scale` its own penumbra pair.
- **The sun's map** is PoE2's fit, refitted every frame (`SunShadowFit` in Core, `BoxLightFitter` and the box light's
  feature in `Presentation/Rendering/BoxLight/`; GGG's talk calls the fitted box the box light): the camera's
  frustum cut by the slab from the look-at target + `cam_min_offset` to + `cam_max_offset` (2 m above to 3 m below by
  default), boxed in the best of 16 turns of the light's basis about its direction (the smallest footprint on the
  ground), its centre floored to whole texels, its size never rounded, depth from the nearest point less `cam_extra_z`
  (10 m by default) to the farthest; `cinematic_mode` cuts the frustum's edges by `cam_near_percent` and
  `cam_far_percent` in one fixed light space. The area writes the keys each frame (`EnvironmentSettings`); a scene
  without an area takes PoE2's defaults. **A caster past the near plane casts nothing** (PoE2 never flattens casters
  onto it: the URP patch turns URP's clamping off). Past the box the taps clamp to its edge texels.
- **Bias**: PoE2's rasteriser bias only, slope 4 for every light and a constant of 0.0003 of the depth range for the
  sun (0 for spots and points), on 24-bit maps; no bias of URP's own along the light or the normal (`ArpgLight`'s and
  the fit's are 0). The receiver moves one texel toward the light along the surface's normal in the map's space (the
  sun's from the screen derivatives; inside URP's light loop, where none can be taken, along the depth axis),
  and a spot's receiver takes PoE2's bias before the divide.
- **The filter is PoE2's** (`shadows.ffx`:17-122): a blocker search of 7 reads on a unit hexagon sets the kernel to
  saturate(0.2 + `shadow_scale.w` × the deepest gap), then 7 comparison taps on the same hexagon, each clamped to the
  light's own rectangle. The sun's `shadow_scale` is the fit's (`penumbra_radius` over the box's sides, 1 / max(1e-5,
  `penumbra_dist`)); a spot's the constant (0.003, 0.003, 0.0025, 100000). URP's soft-shadow qualities are not used.
  A shader that reads the sun's shadow inside a loop defines `ARPG_SHADOWS_IN_LOOP` before its includes.
- **Clouds** darken the sun's shadow with PoE2's term (`clouds` keys, reference §9.7; our own noise), cleared round
  the player by the two fades; no area file, no clouds.
- **No realtime shadow fades by distance from the camera**, the sun's or a local light's, and every game camera keeps
  its local lights' casters to its far plane (PoE2 culls by each light's own frustum). URP is embedded and patched for
  all of it (`Tools/urp/README.md`: the box light's hunks and hunk H); scene and preview cameras keep URP's own fit.
- **The screen-space march** (reference §9.8): every tiled point light's only shadow, the
  player's light's among them (it has no map on either bundle). `ScreenSpaceShadowsFeature` runs after the
  depth prepass while `screenspace_effects` is not 0 (both bundles): the depth moments at the frame >> L (L from
  `screenspace_effects_resolution`, the frame size nearest 256, 512 or 1,024 lines), blurred at radius 2; then four
  levels, coarsest first, each a white-cleared sRGB RGBA texture, one multiplied draw per channel holding a light (the
  player's light channel 0, objects' lights 1), the two heaviest lights of the three nearest marched through a 100-unit
  slab, a depth-aware blur of radius 1 on the three coarse levels and a depth-aware upsample to the frame. A lit surface
  reads its light's channel at its own pixel (the URP patch's hunk I). A light of radius 50 units or less gets none.
  Photometric profiles shape a tiled light's throw on the finest level (PoE2's 256 × 60 format, our rows flat until
  profiles are authored). Nothing is set for it: a block's point light without the shadow flag is marched.
- **Shadow holes**: a bucket-8 material (a cut through the ground, an opening) carries the `ArpgShadowHole` pass
  (`Include/ShadowHole.hlsl`), drawn after the casters into every map, so the map is far where it covers, as PoE2's
  OverrideDepth step does. The list is the camera's cull. The material model's bucket-8 materials take it (`material-model.md`).
- **The counters** count the sun's map with the local ones (`shadowed_lights`, `shadow_maps`) and give PoE2's two rows,
  `tiled_lights` and `marched_lights` (`profiling.md` §2). GGG caps contribution to "two major light sources" per point. Soft over sharp: PoE's shadow
  and GI methods aim at soft penumbrae cheaply.

**L5. The area's two cubes: the room ambient and every reflection, no probes** (PoE2's: reference §7.2, §7.5, reference 19 §B;
client 0.5.5.10). PoE2 places no reflection probe and renders no cube at run time (its bake shaders ship
unused: `Docs/Reference/PoE2/rendering.md` §1.7). An area names a **diffuse cube** (32 a face, 6 mips, BC6H unsigned) and a **specular cube** (512 a face, 10 mips,
BC6H unsigned), scene-linear light with no rescale, faces in DDS order; every surface's ambient and reflection read them.
- **The bake** (`CubemapBake`, editor; `Art/Shaders/CubemapBake.compute` over `Include/CubemapOps.hlsl`): PoE2's converter
  (a lat-long image to a base cube of 512), mip builder (2 × 2 means), GGX filter (specular mip 0 the base, mip i at
  `GetMipRoughness`(512, i), so the surface's `GetRoughnessMipGGX` reads the mip filtered at its roughness:
  `CubeMipTests`) and diffuse filter (cosine-weighted irradiance, every mip), 10,000 Hammersley samples a texel, each
  reading the base mip its solid angle covers. The image's zenith is its top row, as in PoE2 (Unity's v runs the other way,
  so the converter turns it over). The diffuse cube's 8 × 8 mip rides beside it as an `AreaCubeAmbient` sub-asset. Our
  pixels, never PoE2's; each zone supplies its own lat-long image.
- **The binding** (`AreaEnvironment`, owned by `EnvironmentSettings`): the blend's **heaviest name** of each key binds
  one cube, as the client's consumer does (0x1411adb20 reads only each key's first name: **no cross-fade of cubes** between
  two areas, a switch where the other outweighs), an empty or missing name PoE2's black cube. Globals for our shaders:
  `_ArpgDiffuseCube`, `_ArpgSpecularCube`, `_ArpgCubeBrightness` (env_brightness, solid_specular_attenuation,
  water_specular_attenuation, gi_additional_env_light: 0x1411ae7b0's order), `_ArpgDirectLightEnvRatio`,
  `_ArpgEnvMapRotation` (PoE2's turn about z by `hor_angle` and about x by `vert_angle` times a fixed axis swap that is
  `PoE2Units.Direction`, so PoE2's cubes are in Unity's axes and ours bake in them: `CubeMaths.TurnLookup`),
  `_ArpgSpecularCubeSize` (the face width, three times: `lighting.ffx`:63), `_ArpgCubeEnabled`, `_ArpgEnvironmentOn` (1 while
  an area is applied) and `_ArpgEnvironmentGgx` (our GGX table, below).
- **Every lit surface sums them as PoE2's do** (the client's `renderer/lighting.ffx`:29-45,
  127-216 and `nodes/internalonly.ffx`:916-1019, `metadata/enginegraphs/base.fxgraph`'s order, build 0.5.5.10). The URP
  patch's hunk J (`ShaderLibrary/ArpgEnvironment.hlsl`, `Tools/urp/README.md`) puts it in `UniversalFragmentPBR`, so every
  Shader Graph Lit surface, `Game/Character`, the crypt's and URP's own Lit take it with no change of theirs: while
  `_ArpgEnvironmentOn` is 1, URP's probe and reflection are not read and the pixel's indirect is
  - ambient = diffuse cube(turn · n, mip 0) × (E + `gi_additional_env_light`) × diffuse colour × occlusion × (1 − `gi_env_occlusion`);
  - reflection = specular cube(turn · r, `GetRoughnessMipGGX`(face width, 1 − glossiness)) × (bias + scale × F0) × E ×
    (1 + `gi_additional_env_light`) × occlusion, no channel above 10 (`ClampSpecularLight`);
  - E = `env_brightness` + the lights' summed intensity at the pixel (colour × attenuation × shadow, no N·L: every URP light
    the loop lit, as PoE2's tiled and dynamic lights all run before the cube fragments) × `direct_light_env_ratio`.
  The `gi_additional_env_light` terms are the GI macro's, which every lit graph has but a NoGI one (`ARPG_NO_GI`);
  the occlusion is the material's times the cascades' open share, dimming the cube light only. Glossiness is
  URP's smoothness (1 − perceptual roughness). *Check:* `EnvironmentLightTests` (URP's Lit on a quad: the two cubes, the
  occlusion, the ratio under a light at right angles, the cap at 10, the switch off) to 2 %.
- **The GGX table** (`environment_ggx_sampler`): 64 × 64, red the split sum's bias and green its scale at (N·V, glossiness),
  as the client's `Art/2DArt/Lookup/environment_ggx.dds` (G16R16F), which we never copy. Ours is integrated by
  `Game.Core.EnvironmentGgx` with the method the client's table was made with, read off its texels:
  the client's GGX sample, Smith k = α / 2 and its own Fresnel fit, 1,024 Hammersley points, within 0.0008 of every client
  texel tried (`EnvironmentGgxTests`). Baked once to `Art/Shaders/Textures/T_EnvironmentGgx.asset` by
  `RenderOptionsSetup`, held by the frame order (so builds include it) and bound by `AreaEnvironment`.
- **URP's own shaders that don't light through `UniversalFragmentPBR`** (particles, VFX Graph, Simple Lit, Glacial Bloom's
  placeholder effects, the crypt's water) and every scene with no area get the diffuse cube as the scene's ambient probe
  (Custom mode, a least-squares fit of the kept texels over the probe's nine terms, turned by `env_map_rotation`) and the
  specular cube as the environment reflection, each times `env_brightness` (Unity clamps the reflection's
  multiplier to 1, the probe rings on a sharp cube, the reflection isn't turned).
- **No probes:** there is no `RoomReflections` and no probe per room in a generated zone, and C8's probe rule
  does not apply: do not add a reflection probe. SSR stays off. *Check:* `AreaEnvironmentTests`, `CubemapBakeTests`, the example
  `Scenes/Tech/PoE2LightsExample` (its area file names cubes baked from a test sky).

**L6. HDR and tonemap black point.** **The game has no tone curve**, as PoE2 has none: PoE2's own uber draws the output (`post-chain.md` PC3:
linear HDR × max(1, exposure), the two-lookup grade over l = max(R, G, B, 1), a hard clip at the SDR encode), and URP's
tonemapper, bloom, vignette and grading are out of the fallback profile and never run (`RenderOptionsSetup.ReplacedOverrides`;
`PostChainRenderTests`: 0.5 reads 188, 1.0 and above 255). The figures below are from URP's own post stack, measured when its Neutral tone curve was switched to none (`Docs/Studio/tech/perf_report_2026-11-18_tonemap_none_no_ssao.md`), at the
lighting test's valve and hall on every tier: the frame's lowest value unchanged, p1 and p5 down by at most 0.28
points, the near-black share up 1.2 to 3.9 points (Neutral lifted the darks about 6%), p99 up about 7 points; highlights
clip: anything at linear 1.0 or above reads **254** in the project's low-dynamic-range grading mode, one code under
white (URP's LDR LUT; HDR grading reads 255), where Neutral in that mode clamped first and topped
out at 208. To shoot a scene under another mode without rebuilding it, the harness's `-perf-tonemap none|neutral|aces`
(`profiling.md`). Diablo IV's open beta lifted blacks through a log-encoded LUT and fixed it. After any
grade change, check that the SDR output's darkest areas stay dark (a value histogram of a dark capture: p5 not lifted
above the grade's intent). Black-point and brightness calibration in the options later. *Check:* a histogram pair of a dark capture, before and after
(`technical-check.md`); `PostChainRenderTests`.

**L7. Screen-space GI is PoE2's own, on the Default bundle only; every zone must read with GI off.** PoE2's GI, ported
from its shaders, runs on the Default bundle at PoE2's options: the cascades trace every lit surface's second output
(direct diffuse × `gi_multiplier` + emission × 20), and every surface lighting through `UniversalFragmentPBR` reads the
atlas inside URP (the patch's hunk K). Low has none. The implementation and its measured cost are `radiance-cascades.md`.
The line a screen-space GI has to meet: a Render Graph feature (screen-space radiance cascades or a
horizon-based SSGI) at ≤ 2–3 ms on the recommended GPU or not shipped. An outside screen-space RC
cost 2 / 6 / 26 ms at Low / Medium / High. Paid add-ons exist.
Every zone must read with GI off. The ground for it (`Docs/Studio/research/lighting/README.md` finding 6,
`A_ggg_lighting.md` §2.4 and `B_radiance_cascades.md` §2.2 beside it): the "can't rely on it for level/effects design" slide is about **PoE1's**
screen-space GI of 2018 ("Not a default option" in a forward LDR renderer), not PoE2's, so it is not GGG's word on
PoE2. The rule still holds because PoE2's GI is still a player option ("Shadows" or "Shadows + Global Illumination",
which players report guides telling them to turn off for frame rate: `A_ggg_lighting.md` §2.4), and captured pairs of
PoE2 with its GI on and off show that with GI off it doesn't go black (`G_capture_measurements.md` §5). On the other side, Rogers says the real-time GI means "we can actually use it for all of our effects",
and the lighting study measured that a spell's light in PoE2 is the same with GI on and off, because spells
carry real lights (the README's "What the build's study corrected"). How far design may lean on GI beyond
that is open.

**L8. The area's fog is PoE2's screen-space fog** (`fog.md`). There is no volumetric haze in the renderer
(no `VolumetricLightFeature`, no half-size march over a Volume profile, no air layer's lights): an
area's fog is its `screenspace_fog` keys and the weather attachment its area file names, a full-screen quad material drawn
at a quarter of the size in bucket 19 or 20 on **both** bundles, lit by every light through its shadow map (no air
layer), thinned round PoE2's trailing ghost. URP's distance fog is off (PoE2 has none). The `VolumetricLight`
Volume type stays, drawing nothing, while the lighting test scenes and the older showcase still name it.
*Check:* `FogFrameTests` (the fog over a floor through the frame, Default and Low), `FogAreaSettingsTests`.

**L9. A zone's lighting definition is its area files, blended as PoE2 blends them.** (Reference §7.) The area files are `.env` files in PoE2's own format and keys
(`Assets/Game/Art/Areas/<zone>/`, UTF-8 JSON, trailing commas allowed); `AreaFileImporter` makes an `AreaFile`
of each, fails the import with the game reader's "at offset N", warns on every name the client registers nothing for
(the `fog` section, `player_light.shadows_enabled`...) and resolves the cube maps' and the grade's names to our
assets. At run time `EnvironmentSettings` (one a scene; PoE2's environment settings, `Game.Core.AreaSettings` being the
area layout's) loads the area's file over the defaults, takes the zone generator's regions (`AreaRegion`: tiles, layer,
blend tiles) and the timed overrides (`AddOverride` / `RemoveOverride`, fading at 1 / max(|s|, 1e-7)), and blends them
every frame in Core (`AreaMixer`, `AreaBlender`: PoE2's three modes and its rule for every type, the strings keeping two
names and weights). The schema is generated (`Tools/poe2/rendering_read/area/write_area_schema.py` from the reference's
`area-keys.csv`), never hand-edited. Applied here: the sun (`AreaSun`: φ, θ plus `delta`'s turn, desaturation,
multiplier, lightning, `shadows_enabled`), the post chain's area keys (PC4), the camera's near and far planes, the
player's light (`player_light`, L2) and `camera.z_rotation`, which turns the game camera's orbit
(`IsometricCamera.AreaYaw`) and the player's light's offset; every other key is read from
`EnvironmentSettings.Current` by its own part (shadows, cubes, GI, fog, water). *Check:* `AreaFileTests`, `AreaBlendTests`, `AreaMixerTests`, `AreaSunTests`, `EnvironmentSettingsTests`
(a walk across a region; no allocation a frame); `test_area_schema.py`, `test_area_files.py` (all 870 client files load).
