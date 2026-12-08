# Decals and parallax rubble

What it is for: decals with no hard line, in atlas families, and depth-faded parallax rubble that blocks nothing.
Decals laid with the level, scattered by the generator or dropped by events are
PoE2's **ground decals** (§11), and effects' ground marks are PoE2's **graph decals** (§12). §1 to §9 hold the parallax
rubble patch and the projector decals; the projectors are still in the project, used by nothing and due to come out.
There is no depth-reading decal quad (`SG_DecalMesh`, `MeshDecalBatch`, `LightLift`): the Surface FX example, the
technical showcase and the culverts' test slice lay their decals as ground decals. Do not bring the quad back.
Rules it follows: SH1–SH2, SH9–SH10, C1, C9–C10, C13 (`shaders.md`, `constraints.md`). Water, mist and the effect lights: `water.md`.

Where the rest lives:

- PoE2's decals as read from the client: `Docs/Reference/PoE2/rendering/15-decals.md` (§15.1 to §15.8) and
  `Docs/Reference/PoE2/rendering/21-stage-d3g-reads.md` (§21.1 to §21.4); "reference §15.4" below is the first, "reference §21.2" the second.
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §31 and §38.
- The design: `Docs/Studio/tech/rendering_design/07-ground-grass-decals.md`.

## 1. What it is

**Decals** are ground decals (§11) and graph decals (§12). The graph decal `ContactProjectiveDecal` is GGG's contact
decal: it reads the depth buffer under each pixel and lands where the real ground is, so it "never sharply appears, never
sharply disappears".

**Projector decals** (URP Decal Projectors on `SG_DecalProjector`) are built but used by nothing (PoE2 has none either: §10): under the one-cascade
shadow setup URP lights screen-space projectors with the wrong shadow (§5). The
renderer's Decals feature stays on Screen Space (`Docs/Studio/tech/render_setup_proposal.md` §7), and there is no
need for DBuffer either: every decal is a mesh, as PoE2's are. **Decals placed with the level** (grime, stains, blood) are
meshes built on the surface under them, as PoE2's are (§11); a mark over moving or unknown geometry is an effect's graph
decal (§12).

**Parallax rubble** (`SG_ParallaxRubble`) is a patch of brick-fall or gravel that sinks into the floor and blocks nothing
(for piles, mounds and walls with their own shape, PoE2's surfaces on any mesh are `contact-fade.md`; the patch is
the height contact fade's floor-quad case there, its gaps opened by the real distance to the floor):
a quad lying on the floor, no depth write and no depth test. Two parts, and the first does most of the work (SH10). **The height contact fade**, on both bundles: the gaps between stones open onto the real ground by the patch's
height map, its edge sinks the stones into the floor with a little noise, and anything standing in front (a wall, a
raised floor) fades it out by depth. **The parallax march**, only for a patch whose material asks for it
(`Steps`, 0 by default): a ray stepped from the stones' top down through
the height map to the floor, so the stones stand up and shift against their gaps as the view moves, in the material's own
steps on both bundles (no option scales them, as PoE2's `ParallaxDecal` takes its steps from the material). The march is the
part that costs (one sample per step), and GGG now says the fade alone "gets us 90% there for 10% of the cost".
A default patch is the fade alone on both bundles, which is GGG's cheaper technique.

## 2. The parts

| Part | Where | Notes |
|---|---|---|
| Projector decal (used by nothing) | `Include/DecalProjector.hlsl` → `SG_DecalProjector` (URP Decal target: albedo, normal, smoothness/metal/AO; angle fade) | `SurfaceShaderGraphs.BuildDecalProjector` |
| Parallax rubble | `Include/ParallaxRubble.hlsl` → `SG_ParallaxRubble` (Lit, transparent, ZTest Always, no depth write) | `SurfaceShaderGraphs.BuildRubble` |
| Shared | `Include/SceneDepth.hlsl` (scene position and normal from the depth buffer; the frame's flags `_ArpgFrame`), with `WorldHash`, `GroundNoise`, `Wetness` | one owner function each (SH1) |
| Templates | `Art/Materials/SurfaceFx/M_DecalProjector_Template` (instancing on), `M_Rubble_Template` | `Editor/SurfaceFx/SurfaceFxMaterials` makes variants |
| Tier switches | none: a marched patch's steps are its material's own on both bundles | the capture harness can override them for an A/B (`-perf-rubble-steps`, §7) |
| Test textures | `Art/SurfaceFx/Generated/T_DecalTest_Atlas`, `_Normal` (8 cells drawn in code: silt stain, grime, boot prints, drag marks, crack, moss, rust streak, blood) | placeholders for real atlases |
| Rubble test set | `Art/SurfaceFx/Sets/GLS_RubbleTest` (CC0 PolyHaven Mossy Cobblestone, packed like a ground layer) | stand-in for a brick-fall set |
| Example | `Assets/Scenes/Tech/SurfaceFxExample` (ARPG > Tech Art > Build Surface FX Example Scene): groups `Decals`, `Projectors` (off by default), `Rubble` | 200 ground decals of the example atlas's `stain` group (its 1.05 m spacing thins them) and three of its `moss` over a 3 cm step and two wall feet, on the floor's own triangles; rust and blood projectors; two 4 × 4 m brick-falls: `BrickFall_4x4`, the default (the fade alone), at a wall foot, and `BrickFall_4x4_Marched` (`Steps` 12) in the open floor beside it |

## 3. How to use it

**Decals:** §11 (ground decals: the atlas, the material, the placements) and §12 (graph decals). A decal atlas keeps an
8-texel transparent border round every cell. One pitfall carried over from the depth-reading quad: separate transparent
renderers cost a draw call each, even under the GPU Resident Drawer, because Unity sorts transparent renderers one by one
(measured: 105 decals, +105 draws; as one batch, +1). A ground decal bucket is one mesh and one draw (§11).

**Rubble:** a Material Variant of `M_Rubble_Template` pointed at a layer set's slice (`_SurfaceA`, `_SurfaceB`,
`_SurfaceLayer`, the same packing as the ground and kit). Lay the quad (or a patch mesh with UVs 0–1 across it) **on
the floor it covers**, like a decal: one placing rule for every patch, marched or not (§5). Keep patches
outside the walk core; real meshes only for stones that block or need a silhouette.

**A new variant draws the fade alone, the same picture on both bundles.** The march is asked for per patch:
set `Steps` on that patch's own variant (the example's is 12; 6 drew the same picture on 0.25 m stones, §7), and it
marches in those steps on both bundles. Hold it for the patch that earns it (a pile by a boss
door): GGG's reason for holding parallax back is that it spreads to every surface, not one patch's cost (SH10).

| Property | Range | Meaning | Default |
|---|---|---|---|
| SurfaceA, SurfaceB, SurfaceLayer | arrays, slice | the rubble's surface (height in A's alpha) | — |
| TilingMetres | 0.25–8 m | metres per repeat, on world XZ | 2.5 |
| Height | 0.02–0.6 m | the stones' height above the floor, and so above the quad: how far the fade's depth test and a march reach up | 0.25 |
| Steps | 0–24 | 0, the default, is the fade alone; above 0 the patch asks for the march: that many parallax steps, on both bundles | 0 |
| EdgeFade | 0.01–0.5 of the patch | how far in from the edge the stones sink into the floor | 0.15 |
| GapFade | 0.01–0.5 of the height | the lowest share of the height that turns see-through, onto the real ground | 0.12 |
| DepthFade | 0.01–0.5 m | how softly the patch fades behind something nearer | 0.1 |
| NormalStrength, Tint, Wetness, Porosity | | as the ground's | 1, white, 0, 0.6 |

**Projector decals** (used by nothing, §5): a Material Variant of `M_DecalProjector_Template` per family
(instancing on: URP's decal system draws a family in one instanced call per material); each projector picks its cell
with its UV scale and offset (`SurfaceFxMaterials.ProjectorCell`). Draw distance 25 m, fade 0.9, angle fade 50–70°.

## 4. Draw order and passes

Rubble and the contact fades draw first, at the ground's effect order (`FrameOrder.GroundOrder`, 0), and the decals over them
(`DecalOrder`, 1), in PoE2's bucket 13 before the frame's first copy; then the water in its own pass, and the mist with the effects
(`FrameOrderSetup`; PoE2's order, `water.md` §8a: its decal graph sets effect order 1, its rubble and dirt
piles 0). None writes depth or casts a shadow; none needs a prepass beyond the depth texture that depth
priming already renders on both bundles. Every graph uses plain alpha blending: URP's default "preserve specular" mode
adds specular and emission at full strength whatever the alpha, which puts hard-edged sheens and glows round soft decals
and pools.

## 5. Built differently

- **Projectors are not used.** With one main-light cascade, URP defines `REQUIRES_VERTEX_SHADOW_COORD_INTERPOLATOR` and the screen-space decal pass takes its shadow
  coordinate from the projector box's **vertices**, not from the floor it lands on (`ShaderLibrary/Shadows.hlsl` line 17–18, `Editor/ShaderGraph/Includes/ShaderPassDecal.hlsl` `InitializeInputData`).
  Every screen-space projector comes out shadowed: the example's blood read (8, 0, 0) under the key light, (74, 23, 26)
  with that light's shadows off. Meshes whose vertices lie on the surface they draw are unaffected.
  - **DBuffer decals are lit correctly** (the floor's own pass lights them): (72, 19, 26), glossy blood
    (`captures/surfacefx/projector_screenspace_vs_dbuffer.jpg`). DBuffer needs the depth-normals prepass; SSAO is on no tier, so DBuffer would
    add the normals to the prepass itself. Switching the renderer's Decals feature to DBuffer changes the shared render setup,
    and nothing needs it: the feature stays on Screen Space (`Docs/Studio/tech/render_setup_proposal.md` §7).
  - **Ground decals and graph decals do everything**: correct shadows, both bundles, no prepass. Glossy blood is the decal
    material's own smoothness (it is a lit surface), so it is glossy on both bundles.
- **One decal technique on both bundles**, not DBuffer on one and screen space on the other: the bundles share one
  renderer, and the screen-space path has the shadow bug above. Low therefore shows albedo,
  normal and smoothness with no prepass of its own.
- **Rubble lives in the transparent queue** rather than as a decal, so it can fade by depth, open its gaps and, when
  asked, march; by default it is the same material with the fade only.
- **The rubble's quad lies on the floor, not at the stones' top**. A quad
  `Height` above the floor suits the march, but drawn without the march the whole picture hangs that
  high, 15 pixels at 1080p for 0.25 m stones. So the pixel is where the view ray meets the floor, and a march starts
  one slide back, where that ray came through the stones' top. A patch without the march sits where it lies (measured:
  the flat picture moved 15 pixels down the screen); inside a marched patch the picture is the same as with the quad at the
  top, ray for ray (measured against the 10 Nov 2026 still: best match at no shift, a mean 1.2 levels of 255 apart).
  Only a marched patch's edge band moved: it lies on the floor with the rest, so its
  stones don't draw over the foot of a wall behind them, and stones that must stand against a wall are real meshes.
  The fix is in the shader and the placing rule together, so there is one placing rule: on the floor.
  Report: `Docs/Studio/tech/perf_report_2026-11-11_rubble_default.md` §3.

## 6. Costs

Samples per pixel: projector 2 plus URP's decal pass; rubble 1 depth + 2 for
the fade, on every patch; a patch that asks for the march adds one more per step (the example's 12,
four fifths of that patch's samples). Decals and rubble are ALU-light; the cost is fill (overdraw where decals overlap).
Measured: §7 (rubble, projectors) and §11 (ground decals).

## 7. Measured cost per tier

These runs were taken on the three tiers of the time (Low, Medium, High), when a marched patch's steps were scaled by tier:
none on Low, half on Medium, all on High. The game now has two bundles (Low and Default) and the steps are the material's
own on both, so read the Medium and High columns as the march at 6 and 12 steps and the Low column as the fade alone.
The captures run on Windows (§9).

Measured 26 Oct 2026 on the RTX 5070 Ti, release capture player, 1080p, `Scenes/Tech/SurfaceFxExample`, four capture
points; a system's extra is the full scene minus a run with its group hidden (`-perf-hide`). Report:
`Docs/Studio/tech/perf_report_2026-10-26_surfacefx.md`.

| System | Low extra (ms, p0–p3) | High extra (ms) | Draws | Min-spec estimate (× 5) | Line (`budgets.md` §1) |
|---|---|---|---|---|---|
| The depth-reading decal quads (gone; kept as the measure of transparent quads overlapping), 203 in two batches (~100 in view at p2, overlapping) | +0.001–0.043 | +0.000–0.091 | +1–2 | ≤ 0.22 Low, ≤ 0.46 High | ≤ 0.2 for 200 of one family (Low): **over by 10%, a warning** (B2) |
| Parallax rubble, one 4 × 4 m patch | +0.000–0.008 | +0.000–0.015 | +0–1 | ≤ 0.04 Low, ≤ 0.075 High | ≤ 0.15 per patch |
| Projectors, 12 (screen space; mis-shadowed) | +0.000–0.009 | ≈ 0 | +0–2 | ≤ 0.05 | — |
| DBuffer instead of screen space | −0.004–+0.008 | −0.029–+0.005 | +3–10, SetPass +3–5 | ≈ 0 | not adopted (§5) |
| Noise, the same run twice | ±0.005 | ±0.012 | | | |

The quads' cost was fill: at p2 about a hundred overlapping quads covered much of the screen. Thinner families (the
example was denser than a dressed zone should be) or smaller quads stay inside the line. Ground decals: §11's cost.

**The rubble's march, on and off** (re-measured 10 Nov 2026, the same GPU, player kind, output and scene;
three interleaved rounds of 600 frames; a view aimed at the patch, `-perf-at 11.6:20.3`, and the spread point that
sees it). Report, stills and clips: `Docs/Studio/tech/perf_report_2026-11-10_rubble_march.md`,
`Docs/Studio/tech/captures/rubble_march/`.

| Rubble | Low extra (ms) | Medium extra (ms) | High extra (ms) | Min-spec estimate (× 5) | Line |
|---|---|---|---|---|---|
| One 4 × 4 m patch, the steps of the time by tier (0 / 6 / 12) | +0.006–0.010 | +0.013–0.014 | +0.013–0.014 | ≤ 0.05 Low, ≤ 0.07 High | ≤ 0.15 per patch: within |
| The same patch, the fade alone (`-perf-rubble-steps 0`) | +0.007–0.010 | +0.011–0.012 | +0.011–0.012 | ≤ 0.05 Low, ≤ 0.06 High | within |
| The march alone, one patch | 0 | +0.002 | +0.002–0.003 | ≤ 0.015 | below the noise |
| The march alone, rubble over the whole screen (the patch × 10) | 0 | +0.016–0.022 | +0.030–0.042 | 0.08–0.11 Medium, 0.15–0.21 High | no line: a ceiling, not a dressing |
| Noise between rounds | ≤ 0.004 | ≤ 0.006 | ≤ 0.007 | | |

One patch's march can't be told from noise, and Low did not march in these runs, so min spec's cost and picture were the
same either way. Over a whole screen the fade alone is about three quarters of the marched cost on High, not GGG's tenth: here the
patch is mostly a lit transparent surface over the floor, which the march doesn't change. In the stills 6 steps draws
what 12 does on these 0.25 m stones (0.3% of the patch's pixels differ by more than 8 levels of 255), while the fade
alone differs from both on 21% of them. So the fade alone is the default,
and the march is asked for per patch.

**The default patch and the marched example** (measured 11 Nov 2026, with the default at 0 steps
and the quad on the floor; the same GPU, player kind, output and scene; three interleaved rounds of 600 frames;
views aimed at each patch and between them, `-perf-at 11.6:20.3`, `4.4:19.4`, `8:19.5`, and the spread point that
sees both; a patch's cost is the scene as built minus a run with that patch hidden). Report, stills and clips:
`Docs/Studio/tech/perf_report_2026-11-11_rubble_default.md`, `Docs/Studio/tech/captures/rubble_default/`.

| Rubble, one 4 × 4 m patch | Low extra (ms) | Medium extra (ms) | High extra (ms) | Min-spec estimate (× 5) | Line |
|---|---|---|---|---|---|
| The default, the fade alone (`BrickFall_4x4`) | +0.003–0.005 | +0.006–0.008 | +0.005–0.008 | ≤ 0.03 Low, ≤ 0.04 High | ≤ 0.15 per patch: within |
| The marched example (`BrickFall_4x4_Marched`, `Steps` 12: 0 / 6 / 12 by tier) | +0.002–0.006 | +0.010–0.015 | +0.011–0.017 | ≤ 0.03 Low, ≤ 0.09 High | within |
| Noise between rounds, those views | ≤ 0.009 | ≤ 0.003 | ≤ 0.006 | | |

A patch is +1 draw call; the two example materials add one SetPass between them. The default patch is one picture on
Medium and High (no pixel more than 1 level of 255 apart) and the same patch on Low at its render scale. The two
patches lie in different places and fill different shares of a view, so the gap between their costs is not the
march's: that is the A/B above.

## 8. Checks and evidence (`Docs/Studio/tech/captures/surfacefx/`)

- **A decal shows no hard line across a 3 cm step and a wall foot** (SH9). The example lays its ground decals over both
  (§2). The stills here are of the depth-reading quad: `decal_across_3cm_step.jpg` (the silt stain runs
  across the step's riser, the thin dark diagonal, with no edge of its own), `decal_field_game_camera.jpg` (the field,
  the wall-foot stains, the cells varying per placement).
- **200 decals of one family cost at most 2 draws** (harness counters, `-perf-hide Decals`). A ground decal bucket is one
  draw (§11); the quads, first built as separate renderers, cost +105 draws for 105 decals in view (§3).
- **Low needs no prepass of its own** for decals: `tier_low_all_systems.jpg`.
- **Projectors:** `projector_screenspace_vs_dbuffer.jpg`.
- **Rubble:** `rubble_brickfall_wall_foot.jpg` (the patch's edge breaks into the floor; the setts' joints open onto the
  real ground; Low shows it flat in `tier_low_all_systems.jpg`; both taken with the quad at the stones' top).
  The march on and off, per tier: `../rubble_march/stills_game_camera_by_tier.jpg` and its clips (§7). With the quad on
  the floor: `../rubble_default/stills_wall_foot_default_by_tier.jpg` (the default patch on the floor at a wall foot,
  each tier, beside 10 Nov's), `stills_marched_by_tier.jpg` (the marched example as the tiers of the time drew it: flat
  on Low, marched on Medium and High), `stills_wall_foot_marched_before_after.jpg` and the walk clip
  `tr006_rubble_walk_High.mp4`, `_Low.mp4`.
- **Clips** (26 Oct 2026, `Docs/Studio/tech/captures/clips/`): the check for a decal is every decal turning 360° over
  the step and the wall foot, edges soft at every rotation, no seam across the step (`tr005_decals_rotating_*`, of the
  quad); for rubble, a walk past it with no aliased edge (`tr006_rubble_walk_*`).

## 9. Known limits

- PoE2 has no projectors (§10). Ours and URP's Decals renderer feature are still in the project, used by nothing and due
  to come out.
- The projector shadow bug is URP's; it is reported to Unity with the two source lines above. After every URP upgrade,
  re-run the A/B (`run_capture.ps1 -Decals dbuffer|screenspace`, the example's `Projectors` group on) and re-check it.
  The bug matters only to projectors; the A/B stays while they are in the project. The capture is a Windows one: the
  capture scripts under `Tools/perf/` are PowerShell 7, and the DirectX players and the GPU budgets are measured there.
- The rubble patch is a quad; curved or sloped rubble needs a patch mesh on the slope (the march is along world up).
- A marched patch's edge is approximate: the stones' height is scaled by the edge mask where
  the pixel is, not where the ray lands. Nothing shows of it at the example's edge fade of 0.15.
- The example's marched patch lies in open floor; a marched patch at a wall foot is checked with
  `-perf-rubble-steps 12` on the default one (`stills_wall_foot_marched_before_after.jpg`).

## 10. What PoE2 does

The record is the reference, read from the client 0.5.5.10: §15.1 (the kinds), §15.2 to §15.6 (ground decals: the data,
the manager, the mesh, the shader, depth and sorting), §15.7 (the blend-mode table), §15.8 (graph decals) and §21 (the
mesh builder, the adds and the depth bias on the device). What this file takes from it:

- **PoE2 has no projector and no deferred decal pass.** Every decal is a mesh drawn in the normal forward material
  path (`shader_group` "Material", one of the ordinary lighting models), so it is lit and shadowed per pixel like any
  other surface. The renderer's `renderer/decals.ffx` is an empty declarations block, and no decal node writes a decal
  buffer that a later surface reads. So ours: every decal is a mesh; no screen-space projector and no DBuffer. Blood,
  grime, scorch and gameplay decals are all meshes in PoE2, so nothing of ours needs DBuffer.
- **PoE2's main kind is a mesh built on the surface, depth-tested** (its level and blood decals; ours: §11). It is
  geometry that lies on the ground, needs no depth read and is lit where it lies. Our own reasoning, not measured: hidden
  pixels are rejected by the depth test instead of shaded and faded, which is the fill the depth-reading quads were
  warned on (§7). The tiny negative depth bias its graph names (−5 × 10⁻⁶, slope 0) is no bias at all on the device (Direct3D
  truncates it to 0), and its mesh is the ground's triangles kept whole in the decal's own rotated rectangle (reference §21.2, §21.3).
- **Its effect decals read depth** (`ContactProjectiveDecal`, or `HeightTerrainProject` on the terrain's height map;
  ours: §12) and are **lit at the reconstructed ground point**: the graph writes the depth-projected position into the
  surface's world position (`WorldPos` at `PixelInit`), which the lighting and the shadow-map lookup then read. Ours
  does the same (§12, "Lit where it lands").
- **Its parallax decals** march a height map along the view ray (`ParallaxDecal`, marked "expensive", a set number of
  steps, halving the step when it passes below the surface) and move the pixel's world position to the hit, so they are
  lit at the marched point.

**Readings kept here that the reference does not hold** (from client build 0.5.5.8 unless a build is named; methods
only, no line of GGG's code or any asset copied):

- **The files.** The `.ffx`, `.fxgraph`, `.mat`, `.atlas`, `.dct`
  and `.ao` files are UTF-16 text, mostly with a byte-order mark (`.mat` files are sometimes plain UTF-8).
- **A level decal's light.** It is lit at its own vertices, which lie on the ground: the same per-pixel lighting and
  shadow-map lookup as the ground (`renderer/lighting.ffx`, `ShadowMap` at `surface_data.world_pos`). Its vertex normal
  is set to up (`UpNormal`) and the tangent frame built from it, so it shades as an up-facing surface with its own
  normal map.
- **What uses the effect decals.** Every effect laid on the ground: cracks, scorches, impact marks (`grd_decal_r.mat`,
  `impact_decal_02_r.mat`, `decal_scorch_01_r.mat`), shockwave rings, the player's indicator (`misc/player_indicator`).
  `Fade dist` is 50 by default, 25 on an impact crack. Files read:
  `metadata/effects/graphs/general/contactprojectivedecal.fxgraph`, `heightterrainproject.fxgraph`;
  `metadata/effects/environment/act4_four/g4_2_2/bombs/mat/explode/grd_decal_r.mat`; `shaders/renderer/nodes/utilitynodes.ffx`
  (`NormalProjection`, `DecalUvToWorldMatrix`). The parallax decals looked at (30 materials) are all effects, pets and
  town portals: craters, cracks, pets' footprints (`metadata/effects/graphs/general/parallaxdecal.fxgraph`).
- **Blend modes and GI.** Decal materials pick a blend mode by graph: plain alpha with no depth write
  (`Decal_Alphablend.fxgraph`, `ForceNoZWriteAlphaBlend`), multiply over what is under it for grime
  (`BackgroundMultiplicitiveBlend`, the beach's `grungedecal.fxgraph`), or alpha with no GI (`ForceAlphaBlendNoGI`,
  `AlphaBlendNoGI`, PoE2's blood set 19). Every forward surface also writes its direct light and normal into the GI's
  targets, weighted by its alpha; a multiply decal writes white (no change), and a no-GI decal is left out
  (`shaders/renderer/nodes/internalonly.ffx`, the pixel output's GI branch; `utilitynodes.ffx` `IsBlendModeNoGI`).
- **Blood is lit and glossy**: `SpecGlossPbrMaterial` with a normal-gloss-AO map (`metadata/materials/environment/bloodopaque.fxgraph`;
  `art/textures/misc/pbrblooddecals/blood_basic_clrc.mat`, which adds world-space grit noise to its alpha; checked in the
  client 0.5.5.10, it chains its own graph, `ForceNoZWriteAlphaBlend`, `DielectricSpecGloss`, `ZBias`, two
  `AddGrittyness_Albedo_TexInit` and `Alpha_SmoothStep_PreLight`, among others).
- **Atlas groups, by example.** `bloodsplat`, `greensplat`, `zomb_splat` in
  `bloodnew.atlas`; `bloodslash`, `bloodsplash`, `bloodstreak` in `pbrblooddecals.atlas`; both blood atlases have a
  `minimum_placement_distance` of 105, about 1.05 m. In the two scatter lists read
  (`metadata/terrain/gallows/act3/3_16/decals.dct`, `act1/1_3/decals.dct`) sizes run 50–200, about 0.5–2 m; the reference
  has the whole range (§15.2).
- **Decals from animations, by example** (`DecalEvents` in a monster's `.ao`): blood from a death is 80, about 0.8 m,
  fading in over 0.2 s; from a flinch 50, 0.1 s (`metadata/monsters/rhoas/male1/male1.ao`). Those time values are what
  `OutputDecalData` carries per vertex.

## 11. Ground decals: PoE2's decal manager

**What it is.** Every decal that lies on the ground, laid with the level (grime, stains, cracks), scattered by the zone's
generator or dropped by an animation event (blood, footprints, scorches), is a **ground decal**: PoE2's decal manager, ported
whole (reference §15.2 to §15.6 and §21; client 0.5.5.10). The decal's mesh is **the ground's own triangles** under its rectangle, kept whole, lifted 1 mm,
drawn depth-tested with no depth write in its material's bucket; the pixel cuts it to its atlas cell. It follows the ground
exactly because it is the ground. It does not go onto walls or props, and it never moves, fades out or is removed.
Everything here is read from the client's code and files unless marked.

| Part | Where | Notes |
|---|---|---|
| The atlas file | `*.atlas` text, PoE2's grammar; `Game.Core.DecalAtlasFile` reads it, `DecalAtlasImporter` imports it as a `DecalAtlas` | `Tools/poe2/poe2_decal_atlas.py` is the reader's Python twin, held to the client's 67 files |
| The atlas's material | a recipe with `"draw": "decal"`: `Engine/base`, `Engine/decal`, the material's graphs (PoE2's list, 0x1413c33a0) | `Engine/decal` is `decal.fxgraph`: effect order 1, no culling, no depth write, the cell clip, the fade-in |
| The manager | `Game.Core.GroundDecals` (records, grid, spacing, window, caps, lock), `Game.Presentation.GroundDecalManager` (the meshes and draws) | one a zone; `ZoneFinish.Decals` |
| The mesh builder | `Game.Core.GroundDecalMesh`, PoE2's 0x142ae7a80 operation for operation | `GroundDecalMeshTests.TheClientsOwnBytes` holds it to the client's bytes |
| The ground | `Game.Core.GroundSurface`: the floor's triangles by 2.5 m tile square | `SceneHeightMap.SurfaceOf`; the scene height map is drawn from the same triangles |
| A hand-built scene's list | `GroundDecalPlacements` beside the manager: the floor meshes named one by one, and the decals | PoE2's tile-authored decals |
| A generated zone's | `ZoneFinish` adds `TerrainResult.Decals` (pass 35 step 9) with the cells the generator drew; `DecalAtlasSet` names the atlases | the generator needs `DecalAtlasSet.Catalog` as its `FinishCatalog` (the seam with zone generation) |
| Events | `Game.Core.DecalEvent`, `DecalEvents.Place`, `GroundDecalManager.AddEvent` | PoE2's `DecalEvents` keys and draws; the event data comes with the monsters and the effects |
| Example | `Assets/Scenes/Tech/GroundExample`'s corner square: a cluster (`GroundExampleScene.DecalView`), one over the masked tiles, a cell laid full (`DenseDecalView`) | `Assets/Game/Art/SurfaceFx/Decals/Example_GroundDecals.atlas`, `R_Example_GroundDecal.amat` |

**How to use it.**

- **An atlas** is one texture, one material and named cells, in PoE2's text format:
  line 1 `version 2`; line 2 the material's project path in quotes (a decal recipe); line 3 the texture's `W H` in pixels;
  an optional `minimum_placement_distance N` in world units (centimetres; PoE2's blood atlases use 105); then one cell a line,
  `name x y w h` or `name x y size` for a square, in pixels **from the image's top-left**. Cells that share a name are one
  **group**: a decal names a group and the manager draws one of its cells at random when the decal is added. Keep a
  transparent border round each cell (a cell is cut hard at its rectangle).
- **The material** is a recipe (`material-model.md`) with `"draw": "decal"` and a base graph (`Materials/DielectricSpecGlossBN`
  and the rest), plus the graph that names its bucket, as PoE2's atlases do: `General/ForceNoZWriteAlphaBlend` or
  `General/Decal_Alphablend` (bucket 13: before the water, which covers it), `General/ForceAlpha` (17: after the water, on top
  of it), `General/ForceMultiply` (23: grime that darkens), `General/ForceAlphaTest` and `General/ForceAlphaTestWithShadow` (11
  and 9: cut-outs), `General/ForceAlphaBlendNoGI` (28). Effect order 1 comes from `Engine/decal`; `General/MoveToBack` makes it 3.
- **Size is a half-extent** in metres (PoE2's `size`, world units there): the cell's shorter side spans 2 × size, the longer is
  stretched by the cell's aspect. The turn is a yaw.
- **The picture's lay is PoE2's**: at yaw 0 the cell's right edge lies to the west and its bottom row to the south, so seen from
  above an unflipped decal reads mirrored left to right, and a flipped one reads true. Flip what must read true.
- **In a hand-built scene** add `GroundDecalManager` and `GroundDecalPlacements` to one object: `Floors` the floor tiles' mesh
  filters (never a wall, a prop or the decals' own meshes), `Ground` the floor's rectangle, and the list. It shows in the
  editor without playing.
- **In a generated zone** the decals are the terrain files' (a room's decal lines, a master file's `Decals` list); `ZoneFinish`
  takes a `DecalAtlasSet` naming each atlas by the path those files write.
- **From code** (blood on a hit, a footprint): `ZoneFinish.Decals.Add(atlas, group, position, size, yaw, fadeIn)`, or
  `AddEvent` with a `DecalEvent` for PoE2's event rules (a random turn and up to 10 cm of jitter unless the event says no).

**The rules, PoE2's.**

- The map is cut in **7.5 m cells**; a cell holds one **bucket an atlas**. An atlas's spacing refuses a decal nearer than it to
  one already in its bucket: the only thinning there is, and it stops at a cell's edge. Blood under a fight piles up to one
  splat a 1.05 m, not one a hit.
- Only the **5 × 5 cells** round the game camera's target hold meshes. A cell entering rebuilds its decals in the order they
  were added, so a decal with a fade-in fades in again when its cell returns; scatter and level decals have none.
- A bucket's mesh holds **1,200 vertices, 400 triangles**. The decal that meets the cap is drawn in part and later ones not at
  all; their records are kept. Nothing is ever removed: a ground decal lasts until the zone unloads.
- A **town or hideout locks** the manager once its level's decals are in: nothing more is added there.
- **No depth bias**: PoE2's graph names −0.000005, which Direct3D truncates to 0 units (reference §21.2). The 1 mm lift and the
  LessEqual test are all that keep a decal off the ground, there and here.

**Measured (28 Nov 2026, the example floor: 0.94 m quads, 14 triangles a tile square, which is PoE2's median ground density,
reference §21.1).** A decal costs every ground triangle its rectangle touches: a blood splat of half-extent 0.65 m about 12 to
13 triangles; one of half-extent 1.4 m 30. A 7.5 m cell laid full of
blood at the atlas's spacing (49 splats) asks for more than a bucket holds: 31 draw whole, the 32nd in part, 17 not at all
(`GroundExampleScene.DenseDecals`). A floor much denser than this shows fewer decals a cell; decals that
must all show want a larger spacing or a second atlas (a second bucket). Draws: one a live bucket that has triangles.

**Cost in the release capture player** (28 Nov 2026; RTX 5070 Ti, 1080p, `GroundExample`'s corner square at the game camera,
300 frames a view, five interleaved rounds as shipped against `-Hide GroundDecals`, the median of the rounds; the machine
was not quiet (four other Unity runs were on it), and the rounds agree but for one outlier):

| View | Low (FSR 1 / 1.7) | Default | Draws |
|---|---|---|---|
| The cluster: 7 decals in one bucket, 111 triangles | GPU **+0.007 ms** (0.696 against 0.688) | GPU **+0.023 ms** (1.563 against 1.543) | +1 draw, +1 SetPass |
| A cell laid full: one bucket at its cap, 400 triangles, 31 splats and a part filling much of the view | GPU **+0.026 ms** (0.699 against 0.672) | GPU **+0.054 ms** (1.551 against 1.497) | +1 draw, +1 SetPass |

CPU main thread: inside the rounds' spread on both (−0.04 to +0.02 ms). Against the Decals line's 0.4 ms (`budgets.md` §1) a
bucket at its cap is a fifteenth on Low. At min spec these are estimates (B2).

**Differences from PoE2 kept:** the ground is our floor meshes' triangles by tile
square, a triangle listed in every square its bounds touch, where PoE2 walks each tile's ground mesh (and the shapes of its
normal mesh that carry a flag we have no name for); the uv stays PoE2's in the mesh and is turned to Unity's rows (1 − v) at
the pixel; a mesh is uploaded when it changes, not every frame; a mesh's bounds are its own vertices'; the draws of whole
numbers are Unity's random where PoE2 uses its shared generator.

**Tests.** Core: `DecalAtlasFileTests`, `GroundDecalsTests`, `GroundDecalMeshTests` (the client's own bytes), `GroundSurfaceTests`,
`DecalEventDefaultsTests`. EditorTools: `GroundDecalShaderTests`, `FrameOrderTests.TheDecalRecipesTakeTheirBuckets`. Python:
`Tools/poe2/rendering_read/decals/test_atlas_against_client.py`.

## 12. Graph decals: PoE2's effect decals as graphs

PoE2's second family is an ordinary mesh whose material graph re-projects it (reference §15.8). Each is a graph of the material
model, named as PoE2's, placed after a base graph in a recipe (`draw` `mesh_object`). They are the effects' ground marks:
anything laid by a skill is a graph decal, never a ground decal.

| Graph | What the pixel does | Built |
|---|---|---|
| `General/ContactProjectiveDecal` | depth test off; the scene's point under the pixel, in the mesh's uv frame; uv += d.xy × saturate(d.z × 10⁴ a metre); alpha × (1 − saturate(d.z / `Fade dist`)), 0.5 m | yes; lit where it lands (below) |
| `General/ContactRenderProjectiveDecal` | the same at UVSetup, always on the scene's point, fading on \|d.z\| | yes; lit where it lands (below) |
| `General/ParallaxDecal`, `Parallax/ParallaxDecal_Scaleable` | PoE2's march through a height mask: steps + 1 iterations, the step halved on a miss, the point pushed max(4 cm, step) outside colour passes; height 0.4 m, 5 steps | yes; the steps are the material's on both bundles |
| `General/ParallaxDecalFade` | `ParallaxRaymarch` with a vertex-colour mask and a radial emissive (not a contact fade: so the client's file reads) | yes, without PoE2's custom depth |
| `General/HeightTerrainProject` | a vertex stage: the vertex stands on the scene height map | yes, its fade by walkability over the walkability field (`ArpgSceneColliders`, `effects.md`); its curve parameter waits for curves |
| `General/ContactZBias` | 0.5 m along the view in depth and shadow passes; (noise − 0.4) × 0.5 m in colour | the numbers, in `Game.Core.ContactZBias`; inert in a shader until a combination can write depth |
| `General/Decal_Alphablend`, `General/EffectOrderDecals` | no stage: bucket 13 and/or effect order 1, so a mesh sorts with the ground decals | yes |

**Lit where it lands**: every combination hands its surface's final `world_pos` to the URP patch's hook 3
(`ArpgSetLitPosition` in `SurfaceData.hlsl`'s `ArpgSurfaceOutputs`), and the Lit forward pass lights a pixel a graph moved at that
point (its view direction, sun shadow coordinate and the light loop's position), as PoE2 lights the struct's `world_pos`; a surface no
graph moved is unchanged bit for bit. So a projective decal is lit and shadowed at the depth point it snapped to and a parallax decal at
its march's end, never at its quad.

**Which side d.z > 0 is: the scene in front of the mesh's pixel** (settled on the first effect decal drawn,
`GraphDecalCapture`, captures in `Docs/Studio/tech/captures/graph_decals/`). A `ContactProjectiveDecal` quad sunk under the floor lands
on the floor in front of it, and a box standing in it keeps its colour above the 0.5 m fade though the decal draws with no depth
test: the projection reaches only the box's lowest half metre, PoE2's contact. The other sign would draw every ground mark over what
stands in it. So an effect lays its mark's mesh at or just under the ground, never floating over it (floating, the mark draws on its
own quad with no fade). `GraphDecalFrameTests` holds both on both bundles.

**Not built yet, and what each needs**: custom depth (Shader Graph has no depth output); curve parameters.

Shared maths: `Include/GraphDecals.hlsl`. Core twins and tests: `ContactProjectiveDecal`, `ParallaxDecal`, `ContactZBias` and
their `...Tests`. Example recipes: `Assets/Game/Art/Materials/SurfaceFx/Recipes/R_Example_<Graph>.amat`
(`GroundDecalShaderTests.TheGraphDecalRecipesBuildIntoShadersInTheirBuckets` compiles each).
