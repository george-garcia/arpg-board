# PoE2's screen-space fog

Built from the client's own shader code and graphs (build
0.5.5.10; its code may be copied, its assets never).

**Where the rest lives.** PoE2's own: reference §11 (`Docs/Reference/PoE2/rendering/11-fog-and-mist.md`), and for the
trailing ghost the later client reads `19-stage-d2-reads.md` in that folder ("reference 19" below). What differs from
PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §22. The design:
`Docs/Studio/tech/rendering_design/05-gi-fog.md` (§5.2's fog rows and §5.3 C to E).

## F1. What PoE2's area fog is

- **No distance, height or post fog.** `ENABLE_FOG` is read by no shader, the area files' `fog` section is dead, the post
  chain has none (reference §11.1). URP's distance fog is off in every scene and builder (the lighting test scenes still
  keep theirs).
- **An area's fog is a material on a full-screen quad**: the area file's `area.player_environment_ao` names a weather
  attachment (an `.ao` that follows the player), whose one render pass is a fog material parented on
  `ScreenspaceQuad.fxgraph` (clip xy = mesh xy × 2 − 1, the near plane) and a fog graph (reference §11.3).
- **Drawn at a quarter of the render size** in bucket 19 (DownScaledAlphaBlend: march A) or 20 (DownScaledAddablend: march
  C), then upsampled depth-aware: `FrameOrderFeature`'s Downscaled pass, every frame, **on both bundles** (PASS Downscaled is
  always built, frame-passes.csv 10.2). The fog's draws have no GI macro: they neither write nor read the GI.
- **Lit by the lights**: each layer's light is the shadow-mapped lights integrated over the layer's segment through their
  maps (PoE2's `IntegrateShadowMap`, 7 samples), every other light at the segment's start unshadowed, the area's two cubes at
  mip 10 × the ambient's alpha, plus an ambient colour. **Every light lights the fog**: there is no air layer.
- **Thinned round the player**: the clearing is centred on PoE2's `PlayerTrailingGhost`, an exponential lag of the player
  (xy e^(−10 dt), z e^(−0.1 dt), snapping past 2,000 units: reference 19 §A.3).

## F2. Our files

| PoE2 | Ours |
|---|---|
| `ScreenspaceFogFlatRaymarchGroup` + `screenspacefogflat.fxgraph` (march A, 111 materials) | `Include/ScreenspaceFog.hlsl` `FogFlat`; `Art/Shaders/Fog/ScreenspaceFogFlat.shader` (`Game/Fog/Screenspace Fog Flat`) |
| `screenspacefogflat_alphablend.fxgraph` (bucket 17) | a material of the same shader in bucket 17: `M_ScreenspaceFogFlat_AlphaBlend_Template` |
| `ScreenspaceFog` / `RaymarchFogColor` + `screenspacefogenv.fxgraph`, `screenspacefog.fxgraph` (march C) | `FogLayers`, `ScreenspaceFog`; `Fog/ScreenspaceFog.shader` (`Game/Fog/Screenspace Fog`), `_Wiring` 1 (env: the area's keys) or 0 (the material's) |
| `GetIntegralOmniLight`, `GetIntegralTotalLightIntensity`, `GetTotalPointLightsIntensity`, `GetTotalEnvLight`, `IntegrateShadowMap` | `FogLight`, `FogSunShadow`, `FogLocalShadow`, `FogEnvLight` |
| `GetFogLayerColor`, `SampleFlowingTexMip2`, `ApplyCylinderFade`, `WindParams`, `WindVector`, `GetBayerNoise16` | `FogLayerColour`, `FogSampleFlowing`, `FogCylinderFade`, `FogWindParams`, `FogWindVector`, `FogBayer16` |
| `ScreenspaceQuad.fxgraph` | `ScreenspaceQuadPosition` (z 1 − 1e-6 under reversed Z) |
| `screenspace_fog` keys → `ssf_*` pass uniforms (0x1411ebdc0) | `Presentation/Rendering/Fog/FogAreaSettings` → `_SsfLayerCountThicknessTurbulence`, `_SsfColor`, `_SsfDisperseRadiusFeathering` (metres, m/s) |
| `PlayerTrailingGhost`, `LocalPlayerPosition` | `Core/World/Lighting/TrailingGhost`, `_FogGhost`, `_FogPlayerPosition` |
| the weather attachment `.ao` (`FixedMesh` + `RenderPasses`, `cannot_be_disabled`) | `Fog/WeatherAttachment` on a prefab: `Mesh_ScreenspaceQuad` (bounds never cull) + a MeshRenderer whose materials are the passes; spawned by `EnvironmentSettings` from the area file's name (`AreaAttachment`, the importer resolves it); a `NavMeshModifier` set to ignore it keeps it out of every NavMesh bake, since a bake that collects every render mesh would voxelise the never-culled quad's 100 km bounds and never end (`WeatherAttachmentNavMeshTests`) |
| `BakedFog` textures, flow maps, `noise_sampler` | ours, generated: `T_FogLayers` (density in blue), `T_FogFlow`, and `_ArpgFogNoise` made at run time |

The templates (`Art/Shaders/Fog/M_*_Template.mat`, `WA_ScreenspaceFogEnv_Template.prefab`) are written by
`Editor/Rendering/FogMaterials` (ARPG > Tech Art > Build Fog Templates) with the graphs' defaults through `PoE2Units`
(`FogMaterials.FlatDefaults`, `FogDefaults`).

## F3. How a zone gets its fog

1. The zone's area file sets its `screenspace_fog` section (PoE2's keys and units: `ssf_color` linear, `ssf_color_alpha`
   per unit as PoE2's files write it, median 0.07; `ssf_layer_count` ≤ 10; `ssf_thickness` units; `ssf_turbulence`
   units a second; `ssf_disperse_radius` units; `ssf_feathering`, the density removed at the player: 0 none, 1 empty).
2. It names its attachment in `area.player_environment_ao`: a prefab path (as a cube's name resolves). Start from
   `WA_ScreenspaceFogEnv_Template`; give the zone's own prefab a Material Variant of a template when the material's values
   (march A's heights, colours and winds, or march C's ambient) are the zone's own. A flat layer of mist low over the floor
   is march A (`M_ScreenspaceFogFlat_Template`, its heights in metres above world 0, as PoE2's are absolute).
3. Nothing else: no Volume, no distance fog, no light layer. The fog shows on both bundles.

## F4. Units and the conventions taken

- Unity metres, y up. PoE2's ground xy is Unity's xz, so positions on the ground, velocities and the wind need no turn.
- March A's densities are unitless (a layer's path over the slab / N); march C's are **per unit as PoE2's materials write
  them**, the shader multiplying the path in metres by 100 (`kFogUnitsPerMetre`).
- The scene point is the prepass depth's copy at the full-size texel the quarter pixel stands for (4p + 2, the
  Downsampled Depth's own pick); a material in a full-size bucket reads its own texel.
- March C stands its layers on **the player's feet** as the floor plane, a stand-in for a scene height map.
- `WindParams` reads the burn map and `WindVector` the area's wind (`_ArpgWindVector` (cos a, 0, sin a, I), its ground direction .xz), both through `Include/WorldSpaceTargets.hlsl` (`effects.md` EF8); with no burn map bound `WindParams` is velocity 0 and opacity 1, and with no area `WindVector` is 0.

## F5. Tests

`FogMarchTests` (GPU: march A's T = Π exp(−ρ·fade·ratio), march C's exp(−a × path × 100), the clamp to 10),
`FogAreaSettingsTests` (the registration's defaults through `PoE2Units`, two client files' sections, the ghost, the attachment),
`FogMaterialDefaultsTests` (the templates against `Tools/poe2/fixtures/fog_material_defaults.json`, their buckets, the
quad's bounds), `FogFrameTests` (the fog drawn through the frame on both bundles), `TrailingGhostTests` (Core), and by
hand `Tools/poe2/rendering_read/gi/test_fog_defaults.py` (the fixture re-read from the client) and `test_gi_env_keys.py`.

## F6. Cost

**Measured 26 Nov 2026** (ledger §23c): PoE2's lights example (the template attachment, march C, the
`screenspace_fog` alpha 0.07), six views, five interleaved rounds of the release capture player against
`-perf-hide WA_ScreenspaceFogEnv_Template` (`Tools/perf/run_capture.ps1 -Scenes PoE2LightsExample -Points 0 -At "..." -Hide ...`, on Windows in PowerShell 7, where the
DirectX player and the GPU budgets are measured; the
example has no NavMesh, so its views are `-At` points), RTX 5070 Ti: the Default bundle **+0.16 ms** (0.47 at the recommended
GPU), Low **+0.07** (0.34 at min spec): both within `budgets.md`'s 1.0 ms line. A zone's own attachment, with march A or more
layers, is measured the same way on its first area file.
