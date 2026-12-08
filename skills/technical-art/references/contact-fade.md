# Contact-fade surfaces on any mesh

What it is for: doing exactly what PoE2 does with parallax occlusion mapping, the technique sheet's rows 7, 8 and 9
(`Docs/Studio/tech/technique_sheet_poe2_ground_parallax.md`). It is built; §6 lists what is built differently from PoE2.
The report with every number and still ("the report" below): `Docs/Studio/tech/perf_report_2026-11-18_contact_fade.md`.

Where the rest lives (in the game repository):
- PoE2's contact fades as the client has them (formulas, graph defaults, material counts): `Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`
  §16.5 ("reference §16.5" below); their nodes: `Docs/Reference/PoE2/rendering/04b-node-library.md`.
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §24 (the material model, which holds the
  contact-fade graphs).
- The design: `Docs/Studio/tech/rendering_design/02-materials.md`.

## 1. What it is for

Three surfaces PoE2 puts on meshes that lie on the ground, copied from its own nodes and graphs in the extracted client files
(client 0.5.5.8; files in §4). They work on **any mesh with UVs and tangents**, not only a floor quad:

- **UV-space parallax** (`SG_ParallaxUvSpace`, opaque): the surface marched in the mesh's own UV space, so bricks on a
  plinth, steps on a stair or a hedge's leaves stand up and slide against each other as the view moves. PoE2: 41
  environment materials (walls, stairs, hedges, gold piles) by the old extract's count, 178 in the client (§6).
- **Parallax contact fade** (`SG_ParallaxContactFade`, transparent): the same march, then the surface fades by how far
  the scene lies behind the point the march found, so a pile or a mound melts into the ground it sits on with no
  intersection line. PoE2: 98 materials (piles, mounds, rubble dirt, roots, moss, slag; the `_pxf` suffix), Red Vale's
  rust-pile mounds among them, by the old extract's count; 292 in the client.
- **Height contact fade** (`SG_HeightContactFade`, transparent): no march; the fade alone, by the distance to the scene
  under the surface less the height map's depth, so the low parts of the height map dissolve into the ground first.
  PoE2: 28 materials (biomass, coin piles, snow, sand; `_hcf`) by the old extract's count; 63 in the client.

None of them changes a mesh's outline: a parallax surface's silhouette is its mesh's (`shaders.md` SH10). The
floor-quad rubble patch (`SG_ParallaxRubble`, `decals.md`) is the height contact fade's floor-quad case (§4).

## 2. Where it lives

| Part | Path |
|---|---|
| Shader Graphs | `Assets/Game/Art/Shaders/Surface/SG_ParallaxUvSpace`, `SG_ParallaxContactFade`, `SG_HeightContactFade` (written by `Assets/Game/Editor/VfxGraphs/SurfaceShaderGraphs.cs` `BuildContactFades`; ARPG > Tech Art > Build Contact Fade Shader Graphs) |
| Shared include | `Assets/Game/Art/Shaders/Include/ContactFade.hlsl` (the frame, the march, the depth distance, PoE2's SmoothStep, both fades; `ParallaxRubble.hlsl` calls its height contact fade) |
| Material templates | `Assets/Game/Art/Materials/SurfaceFx/M_ParallaxUvSpace_Template`, `M_ParallaxContactFade_Template`, `M_HeightContactFade_Template` (`SurfaceFxMaterials.Kind`; made on first use from the graphs' defaults) |
| Example | `Assets/Scenes/Tech/SurfaceFxExample`, group `ContactFade`: `Mound_ParallaxContactFade` (a 5 m mound, 0.55 m tall, its rim sunk 4 cm, at (4, 0, 11)), `Mound_HeightContactFade` (the same mound on the raised tile, at (11.25, 0.03, 11.25)), `Block_ParallaxUvSpace` (a 2.5 × 1 × 1 m block, at (3.75, 0, 15.6)); meshes from `SurfaceFxMeshes.Mound` and `Block` |
| Tests | `Assets/Tests/EditorTools.Tests/ContactFadeSurfacesTests.cs` (§8) |

## 3. How to use it

1. **Pick the surface** by what the piece needs: the fade alone (`HeightContactFade`) by default, as in PoE2's census
   the fade alone is the larger group and `shaders.md` SH10 says; the march with the fade
   (`ParallaxContactFade`) for a pile whose relief must move with the view; the opaque march (`ParallaxUvSpace`) for a
   wall, stair or plinth that blocks and casts.
2. **Make a Material Variant** of its template (`SurfaceFxMaterials.Variant(name, Kind.<surface>)`) and set only what
   the piece needs: `_SurfaceA`, `_SurfaceB`, `_SurfaceLayer` (a layer set's slice, the same packing as the ground
   and kit: A albedo RGB + height in alpha, B normal XY in the mesh's tangent space, AO, smoothness) and `_UvScale`
   (texture repeats per unit of the mesh's UV). Every other value is PoE2's median until the piece needs another.
3. **The mesh** needs UVs and tangents (Unity's importer computes tangents by default; a mesh built in code calls
   `RecalculateTangents`). Mirrored UVs work: the bitangent's sign comes with the mesh.
4. **A contact-fade piece** is laid with its foot a little into the floor (the example mound's rim is 4 cm under it),
   like PoE2's mounds: the floor cuts it, and the fade hides the cut. It casts no shadow and blocks nothing; a piece
   that must block or cast is a real mesh on the kit or the opaque parallax.
5. **Steps** are the material's own on every tier, as PoE2's: Low marches as High does. Raise them only on a
   piece whose relief is deep or seen at a low angle, and measure it.

**`SG_ParallaxUvSpace`** (PoE2's `ParallaxUvSpace`; defaults: the median of its 178 environment materials in the client,
build 0.5.5.10, `Docs/Studio/tech/data/poe2_material_census/`)

| Property | Range | Meaning | Default |
|---|---|---|---|
| SurfaceA, SurfaceB, SurfaceLayer | arrays, slice | the surface (height in A's alpha: 1 the top of the relief) | — |
| UvScale | 0.01–16 | repeats per unit of mesh UV | 1 |
| Depth | 0.0001–1 m | the relief's depth from height 1 to height 0, times the object's scale | 0.12 (PoE2's 12 units) |
| Offset | 0–1 | where the mesh sits in the relief: 0 at its top, 1 at its bottom | 0.5 |
| LinSteps, RefSteps | 1–10, 0–5 | linear steps down the relief, then chord refinements | 8, 2 |
| NormalStrength, Tint, Wetness, Porosity | | as the rubble's (`decals.md` §3) | 1, white, 0, 0.6 |

**`SG_ParallaxContactFade`** (PoE2's `ParallaxUvSpaceContactFade`; defaults: the median of its 292 in the client)

| Property | Range | Meaning | Default |
|---|---|---|---|
| SurfaceA, SurfaceB, SurfaceLayer, UvScale | | as above | —, 1 |
| DepthRange | 0.0001–3 m | the relief's depth, times the object's scale | 0.11 (11 units) |
| Offset | 0–1 | as above | 0.5 (the most common; the median is 0.415) |
| LinSteps, RefSteps | 0–10 | as above | 4, 2 |
| VertexColorDepth, VertexColorOffset | 0–1 | how far the mesh's vertex colour green scales the depth and the offset (paint green 0 at an edge to flatten it there) | 0 (off, PoE2's default) |
| FadeDist | 0.001–1 m | the fade's length: the marched point's distance to the scene behind it, along the normal, at which it is half opaque with Center 0.5 | 0.033 (3.3 units) |
| Center, Contrast | 0–1 | PoE2's SmoothStep on the fade: Contrast 0 leaves it linear, 1 is a hard step at Center | 0.5, 0 |
| NormalStrength, Tint, Wetness, Porosity | | as above | 1, white, 0, 0.6 |

**`SG_HeightContactFade`** (PoE2's `HeightContactFade`; defaults: the median of its 63 in the client)

| Property | Range | Meaning | Default |
|---|---|---|---|
| SurfaceA, SurfaceB, SurfaceLayer, UvScale | | as above | —, 1 |
| DepthRange | 0.0001–4 m | how deep under the surface its height map reaches: a texel at height h is opaque once the scene lies more than DepthRange × (1 − h) under it; not scaled by the object, as PoE2's isn't | 0.07 (7 units) |
| FadeDist | 0.001–1 m | the fade's length past that | 0.05 (5 units) |
| NormalStrength, Tint, Wetness, Porosity | | as above | 1, white, 0, 0.6 |

## 4. PoE2's maths, as built

Read in the extracted client files (client 0.5.5.8, extracted 11 Nov 2026; UTF-16 files read through a converting reader;
the formulas and numbers are copied, never the code text): `shaders/renderer/nodes/utilitynodes.ffx` GetScreenspaceTangentFrame (2866),
FixModelTBN (3780) and SmoothStep (2553); `nodes/effects.ffx` UvSpaceRaymarchChord and ParallaxUvSpace (3524–3584)
and DepthDistance (169–195); the graphs `metadata/effects/graphs/general/parallax/parallaxuvspace.fxgraph`,
`parallaxuvspacecontactfade.fxgraph` and `general/heightcontactfade.fxgraph`. One PoE2 unit is about 1 cm.

- **The frame** (FixModelTBN): the mesh's tangent and bitangent, each stretched to how far the surface moves per unit
  of UV, solved from the pixel's screen derivatives (dP = T du + B dv); the normal row scaled to the relief's depth.
  Unity's bitangent already runs along +v, so PoE2's flip of its second row (its V runs down) is left out.
- **The march** (UvSpaceRaymarchChord): the view ray into UV space through the frame's inverse, from height 1, shifted
  back by Offset so the mesh lies at height 1 − Offset; LinSteps equal steps, then RefSteps chord steps between the
  last point above the height map and the first below; LinSteps + RefSteps + 2 samples in all. The marched point is
  on the pixel's own line of sight.
- **The depth distance** (DepthDistance): the scene's distance from the camera through that pixel less the point's;
  the pixel is discarded where it is negative (the scene in front).
- **The parallax contact fade:** alpha × saturate(SmoothStep(Center, Contrast, distance × saturate(−view · normal) /
  FadeDist)), the distance taken from the marched point and the normal the mesh's own.
- **The height contact fade:** alpha × saturate((distance × −(view · normal) − DepthRange + DepthRange × height) /
  FadeDist), from the mesh's surface.
- **The rubble patch is the height contact fade's floor-quad case:** the stones' top lies `Height` above the quad, so
  the distance under that top is `Height` plus however far the scene under the quad lies below it (along the floor's
  normal), with DepthRange = `Height` and FadeDist = `GapFade` × `Height`. On a flat floor it is the lowest
  `GapFade` of the height that turns see-through, the same picture as the rubble's own gap fade gave (measured: no pixel
  of either example patch moved by more than 8 levels of 255, report §3); where the floor under a patch drops away its
  stones hold, and where it rises into them they fade.

## 5. Rules it follows

- SH1: Shader Graph for every lit surface, the maths in one include; every graph built by code.
- C9: the opaque parallax has DepthOnly, DepthNormals and ShadowCaster passes that run the same march, so it clips and
  shades alike in each; the transparent fades write no depth and need no prepass beyond the depth texture depth
  priming renders on every tier.
- C10: the opaque parallax's shadow pass is neither dithered nor faded; the fades cast no shadow.
- C11: no keywords of our own; one material on every tier, steps as the material says.
- C1–C3: no property blocks; the opaque parallax stays in the GPU Resident Drawer; a transparent fade is one draw per
  renderer (Unity sorts transparents one by one, `decals.md` §3), so fades are meant in tens on a screen, not hundreds.
- SH9: the transparent graphs blend plainly ("preserve specular" off).
- Draw order: the fades share the rubble's queue (transparent −50: PoE2's bucket 13 at the ground's effect order 0), after
  the opaque ground and before the decals (−49, effect order 1), as PoE2 draws them (`water.md` §8a).

## 6. Built differently

- **The contact fade is lit at the mesh's surface, not at the marched point.** PoE2's contact-fade graph moves the
  lit and shadowed position to the marched point; Shader Graph's Lit target lights the position it interpolates and
  takes no new one. The colour, normal and fade come from the marched point; the light and shadow from the mesh's
  surface, at most `DepthRange` away (10 cm by default). PoE2's opaque `ParallaxUvSpace` graph lights the mesh's
  surface too (its marched position is wired to nothing), so the opaque surface is as PoE2's.
- **No stencil test.** PoE2's fades skip pixels marked 8 in the stencil, the cutout mark its bucket 8 writes, so a fade
  never draws over a hole cut in the ground (reference §16.5). These three graphs test no stencil.
- **Defaults are PoE2's census medians, not its graph defaults.** The graphs' own defaults (Depth 100 units, 1 m; 4 + 1
  or 2 + 0 steps; Fade dist 0.1 or 1 unit) are placeholders no material keeps; the medians are what GGG's artists set.
  Both are in the report §1. **The medians are the client's, read 28 Nov 2026**: the report's medians (41, 98 and
  28 materials) were counted over the old extract's `art/`, mostly not PoE2's; the client's (178, 292 and 63, build
  0.5.5.10) moved Depth 0.1 → 0.12 m, Depth range 0.1 → 0.11 m, the fade's linear steps 3 → 4 and Fade dist 0.03 →
  0.033 m, and the height fade's Depth range 0.083 → 0.07 m and Fade dist 0.02 → 0.05 m. The costs in §7 were measured
  at the old defaults; one more linear step adds one height sample a pixel to the marched fade (§7's 5 + 2 + 1 become
  6 + 2 + 1), within its line by the same estimate. Recipes (`.amat` over `Parallax/*` and `General/HeightContactFade`)
  take the graphs' own defaults, read from the client, as PoE2's materials do.
- **Textures come from a layer set's slice**, as the ground's, kit's and rubble's do, instead of loose textures, so a
  piece can share its zone's sets; the height is A's alpha.

## 7. Cost per tier (measured)

Measured 18 Nov 2026 on the RTX 5070 Ti, release capture player, 1080p, `Scenes/Tech/SurfaceFxExample`; a piece's
cost is the scene as built minus a run with it hidden (`-perf-hide`); views aimed at each piece and the harness's four
spread points; 600 frames a view. Low: three interleaved rounds; High: two (a third ran while another batch
Unity used the machine and was dropped). Min-spec estimate × 5 (`budgets.md` B2): estimated.
Report §4.

| Piece | Low: scene mean (aimed views) | High: scene mean (aimed views) | Min-spec estimate, scene mean (aimed) | Samples a pixel | Draws, SetPass, triangles | Line (`budgets.md` §1) |
|---|---|---|---|---|---|---|
| Parallax contact fade, the 5 m mound | +0.006 (+0.012 to +0.025) | +0.006 (+0.010 to +0.014) | ≤ 0.03 (≤ 0.13) | 5 height + 2 + 1 depth | +1, +1, +1,488 | ≤ 0.15 per piece: within |
| Height contact fade, the 5 m mound | +0.008 (+0.015 to +0.020) | +0.002 (+0.003 to +0.008) | ≤ 0.04 (≤ 0.10) | 2 + 1 depth | +1, +1 to +2, +1,488 | ≤ 0.15 per piece: within |
| UV-space parallax, the 2.5 m block | +0.008 (+0.013 to +0.028) | +0.000 (+0.002 to +0.006) | ≤ 0.04 (≤ 0.14) | 12 height + 2 | +3, +3, +36 (colour, depth, shadow) | ≤ 0.15 per piece: within |
| Noise between rounds, those views | ≤ 0.036 | ≤ 0.017 | | | | |

Medium was not measured: it draws the same materials with the same steps. Variants: no keywords of our own;
URP's own per pass.

## 8. Tests and evidence

- `ContactFadeSurfacesTests` (EditMode, renders on Low and High): the three graphs compile with PoE2's medians as
  their defaults; the opaque one has DepthOnly, DepthNormals and ShadowCaster passes; **the march puts a relief 0.3 m
  deep at the screen row the camera's own projection predicts**, with Offset 0 and 0.5, within 2 pixels at 1280 × 720
  (a sign, scale or frame error moves it by 10 or more); **both fades melt a dome into the floor**, opaque at its crown
  and within 30% of the floor's own colour 3 cm above it. `RubbleDefaultsTests` still pass.
- Stills at the game camera, Low and High, the runtime tier switch, and the rubble before and after:
  `Docs/Studio/tech/captures/contact_fade/`.

## 9. Known limits

- Lit at the mesh's surface (§6): a deep relief on a steep face may catch a shadow edge a few centimetres off.
- At grazing angles the march slides far across the UV, as PoE2's does; a piece seen edge-on wants its relief shallow
  or its vertex-colour multipliers painted at the edge.
- Overlapping transparent pieces sort by renderer, not by pixel.
- The masked contact fade (the technique sheet's row 10) is not one of these three graphs: it is a separate A/B against
  the kit's foot blend.
- High's cost stands on two rounds, not three (§7).
