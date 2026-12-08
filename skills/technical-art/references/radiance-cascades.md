# PoE2's global illumination

The game's GI is **Path of Exile 2's, ported from its shader sources** (client build 0.5.5.10; its code may be copied,
its assets never): screen-space radiance cascades traced from a second colour output, gathered into an SH atlas that
every lit surface reads. The layout is PoE2's defaults, with no tunables of ours.

**Where the rest lives.** PoE2's own: reference §10 (`Docs/Reference/PoE2/rendering/10-global-illumination.md`). What
differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §21 (the port) and §23 (the macro by bucket, the
measurements). The design: `Docs/Studio/tech/rendering_design/05-gi-fog.md`.

## 1. What runs, in PoE2's order

- **The option:** the GI exists at `screenspace_effects` 2 only, the Default bundle (off on Low). `RenderOptions`
  switches `GiFeature` with it and, switched off, sets PoE2's GI-off values (`sh_probe_spacing` −1, `ssgi_intensity` 0).
  `screenspace_effects_resolution` (0 by default, 0 to 2 in the menu) picks the resolution shift Q from the frame's height
  (`GiLayout.ShiftFor`, the screen-space shadows' same rule): at 1080 lines Q 2, cascade 0's probes 16 px apart, the traced
  light and depth at a quarter, the gather every 2 px (PoE2's). At 2160 lines Q 3, the gather every 4 and one
  upscale. Option ≠ 0 also turns on the re-projector's view-space match.
- **The feature:** `Assets/Game/Presentation/Rendering/Gi/GiFeature.cs` on the one renderer (named `GlobalIllumination`),
  one `ScreenGi` per game camera (URP renders cameras apart), rebuilt when the frame size or Q changes. Three passes:
  1. **Before the opaques** (`GiPass`): the depth group's GI half (LinearizeDepth at frame >> Q: radial distance and its
     square, its mips; the Depth minmax mips at half size), then META-PASS GI: DepthMinmax, Reprojector, ColorResampler
     (into "Direct light tmp"), DirectLightPostProcess, MipBuilder, the blurs (light then depth, R 4 at every mip),
     GI Cascade 5 to 0, GI Sh, GI Sh Upscale at Q 3. Then the surfaces' uniforms, and this frame's **Gbuffer Direct
     Light** cleared and put in `ArpgGiTarget` for the colour passes.
  2. **After bucket 26** (`FrameOrder.GiReadEvent`, PoE2's "ColorResampler GI DirectLight"): the store, Gbuffer Direct
     Light copied into this frame's Reprojection Color, which the next frame re-projects. 27 to 31 draw after it.
  3. **At the camera's end**: the surfaces' read off for whatever draws next.
- **The kernels:** `Assets/Game/Art/Shaders/Gi/GiScreen.compute` (one kernel a client pass), its maths
  `Assets/Game/Art/Shaders/Include/GiMath.hlsl` (the client's includes under their own names; the conventions at its head:
  screen row 0 at the bottom, PoE2's depth 0 near and 1 far through `GiDepth`, Unity's column matrices, metres).
- **The constants** `GiConstants`, **the sizes** `GiLayout`: six cascades, 4 << i directions of 4
  sectors and 2 depth layers, band s'(1 + 0.6(4^i − 1)), steps of the probe spacing, P = (frame / dynamic width) × 2^i,
  every step blocking; the sky only at cascade 5, from the **specular** cube at mip 3, 20 samples a sector, × `env_map_intensity`;
  the gather's 128-bit mask, cascade 0 behind it, five cosine irradiances into (avg, x, y, n) in view space.
- **What the cascades trace** is the second output, not the picture: every lit surface's direct diffuse × `gi_multiplier`
  (10 by default) + its emission × 20, one frame late, with no memory (`GiFrameTests`). No ambient, specular or second bounce
  reaches it; the two multipliers make the bounce and the emissives strong.

## 2. How a surface reads it and writes for it

Nothing per graph: the URP patch's **hunk K** (`Tools/urp/README.md`) puts both in URP itself.
- **The read** (`Include/Gi.hlsl`, `GiReprojectLighting`, included by URP's `Lighting.hlsl`): `UniversalFragmentPBR` samples
  the atlas at the surface's world point (four probes by the position match against this frame's depth, a linear fetch a
  quadrant, no normal weight), evaluates it for the view-space normal with the normal map (Hazel's non-linear, or linear
  under `gi_self_lighting`), adds rgb × the diffuse colour, and multiplies the cube light's occlusion by the open share. So
  every Shader Graph Lit graph, URP's Lit and `Game/Character` read it with no node of their own (`SurfaceShaderGraphs` writes
  none). Skipped under `ARPG_BASIC_DYNAMIC_SHADOWS` and `ARPG_NO_GI`, and while `_GiSh.x` ≤ 0 (no GI on the camera).
- **The write** (`GiOutput`): the Shader Graph forward template and URP's Lit forward pass write SV_Target1 (SV_Target2 after
  rendering layers): the lights' direct diffuse summed in `UniversalFragmentPBR` × `gi_multiplier` + emission × 20, alpha the
  pixel's. `Character.shader` writes it itself. A shader that lights itself (URP's Unlit, Simple Lit, particles, VFX Graph)
  writes nothing there, and with the target bound that leaves it as the clear or the surface under it left it.
- **Which passes bind it** (`FrameOrder.BindsGiTarget`): URP's opaque pass, and the frame order's 12, 13, 14, 17, 21 to 26 and
  29 to 31; not the water's 15 and 16 (PoE2 binds them and writes (0, 0, 0, 0) through their alpha blend, which leaves the
  target as it stood: the same picture), not the quarter-size 19 and 20, not the NoGI 27 and 28.
- **The GI macro goes by the bucket alone** (reference §10.5.1): PoE2's shader builder refuses eleven
  blend modes, 4, 19, 20, 27, 28 and 32 to 37 (`FrameOrder.HasGi`), and no lighting model (the "model" it tests is a field
  written only as 1). A bucket is a material's, not a shader's, so the frame order sets the rule for each bucket's pass as
  the global `_ArpgGiPass` (`FrameOrder.GiPassOf`, `Include/GiPass.hlsl`): 0 the macro (read the atlas and
  `gi_additional_env_light`, write the direct light), 1 none (neither), 2 the multiplicative 14 and 23 (read, and write 1, which
  their (Zero, SrcColor) leaves as it stood). URP's own passes leave it 0. A shader never drawn with the macro (the fog's
  marches) defines `ARPG_NO_GI` instead.
- **An unlit material's GI light** is PoE2's `FullBrightDirectLight`, (albedo + emissive) × albedo.a × 20: the Shader Graph
  Unlit target writes it (`GiOutputFullBright`, the URP patch's hunk L; the template `SG_Unlit`), so an unlit effect in 13, 17,
  21, 22, 24 or 25 lights its surroundings through the GI as PoE2's do. URP's own Unlit, Simple Lit and particle shaders and VFX
  Graph write nothing (their materials are placeholder effects'): an effect shader that is to light its surroundings
  writes `GiOutputFullBright`.
- **A new lit surface** needs nothing: if it lights through `UniversalFragmentPBR` it reads and writes the GI.

## 3. Bundles and options

| Bundle | `screenspace_effects` | GI | What the surfaces get |
|---|---|---|---|
| Default | 2 (Q from `screenspace_effects_resolution` 0: 16 px probes at 1080 lines) | on | the cascades' bounce and open share |
| Low | 1 | off | `_GiSh` −1: the cube light with the material's occlusion alone, as PoE2's GI-off |

The capture harness reads an option's cost by `-perf-option screenspace_effects=1` against the bundle (`Tools/perf/run_capture.ps1 -Option`; the captures run on Windows in PowerShell 7, because the DirectX player, the GPU budgets and the look calls are measured there).
There is no `-perf-rc-layout` switch: the layout has no tunables.

## 4. Area keys

`GiAreaSettings` (owned by `EnvironmentSettings`) applies the area file's `global_illumination` group through `PoE2Units` and
hands `GiFeature.Area` a `GiArea`: `thickness_angle` (the slab, 50 units = 0.5 m), `gi_multiplier`, `gi_self_lighting`,
`env_map_intensity` = (`env_brightness` + `gi_additional_env_light`) × `gi_env_occlusion`, the specular cube and
`env_map_rotation`. With no area (the proving ground): `GiArea.None`, PoE2's registration defaults and no sky.

## 5. Tests

`GiLayoutTests` (Q, sizes, bands, steps, P, the depth mapping), `GiTargetsTests` (every target's format and size, rebuilt only on
frame size or Q), `GiKernelTests` (the blur's weights, the gather's five irradiances into (avg, x / 4, y / 4, (n − avg) / 2), the
surface read's two evaluations through the atlas's quadrants, the re-projector's 0.01 rule), `GiFrameTests` (the second output's
diffuse × 10 and emission × 20 on URP's Lit; one frame late and no memory; the sky only above an intensity of 0; the rule by
bucket: a lit surface in 23 leaves the target as it stood, one in 28 reads no GI where one in 17 does, the Unlit template
writes colour × alpha × 20), `FrameOrderTests` (`HasGi` and `GiPassOf` over the 38 buckets), `GiAreaSettingsTests`, `UrpPatchTests` (hunk K), `FrameOrderTests`.

## 6. Cost

**Measured 26 Nov 2026 on the frame with the screen-space fog** (ledger §23c: release player, five interleaved rounds, the Default
bundle as shipped, with `-perf-gi-read off` and at `-perf-option screenspace_effects=1`, RTX 5070 Ti): the proving ground **+0.47
ms** (1.41 at the recommended GPU), the Showcase **+0.37** (1.10; its rounds spread −0.54 to +1.21), the old culverts greybox **+0.47**
(1.42): **within the 3.0 ms line and its 2.0 target** (`budgets.md` §1a). **Nearly all of it is the passes** (+0.46 to +0.51), whose
work the frame size fixes; the surfaces' read (`-perf-gi-read off`, `GiFeature.SurfaceRead`) is inside the rounds' spread. Earlier
figures of +1.76 and +1.78, over the line, were taken on a frame that still drew a volumetric haze and are not reproduced.

## 7. Differences from PoE2 kept (ledger §21b)

The URP hooks (hunk K), a uniform branch for `SELF_LIGHTING`, each mip its own texture with the six
mips read, the dynamic size equal to the frame's (URP reallocates on a render-scale change), DirectLightPostProcess's
stages copying, the GI macro as a pass-wide value rather than a compiled macro (a bucket is a material's), URP's own unlit and particle
shaders writing nothing. The water's 15 and 16 unbound is no difference (above).
