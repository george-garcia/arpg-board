# The budget sheet

**Every line here is an estimate, not calibrated, unless it says measured.** The lines began as a research proposal
(`Docs/Studio/research/technical-art/D_performance_budgets.md`) and were adjusted as the systems were built; they are
re-based once a finished zone is captured on GTX 1060-class hardware. Estimates are fine: mark them, and recalibrate
when the hardware exists. Measured numbers from the development machines go in §6 with the GPU named.

**Where the rest lives** (paths in the game repository):

- What PoE2 does: `Docs/Reference/PoE2/rendering.md` and its parts in `Docs/Reference/PoE2/rendering/` (the options and
  their two bundles `06-quality-settings.md`, the lights `08-lights.md`, the shadow maps `09-shadows.md`, the particle
  caps `17-effects-in-the-frame.md`). "Reference §9.3" below is part 09's §9.3.
- What differs from PoE2 and why, and what each part measured or left not assessed: `Docs/Reference/PoE2/rendering-ledger.md`
  ("ledger §23c" below is its §23c, "Measured, and not assessed").
- The design: `Docs/Studio/tech/rendering_design/`, `01-frame.md` to `08-fades-outlines-effects.md`.
- The game's own rules: `Docs/Engineering.md` §5 (performance) and §10 (effects); `Docs/ArtStandards.md` §2 EA14
  (budgets by asset class).

**Two bundles, three old tiers.** The game has two bundles of display options, Default and Low (`quality-tiers.md`).
Rules, lines and measurements written when it had three tiers keep the names Low, Medium and High: there is no Medium
now, and the Default bundle is judged at the recommended GPU as High was (B2a, §1a).

## Rules

**B1. Every number says what it is.** Measured (harness CSV, which GPU, which tier, which build) or estimated (from
what, scaled how). A check report never mixes them without saying so. *Check:* every row in a
`tech/` report has a "basis" column.

**B2. Estimating min spec from the development machines.** GPU time at min spec ≈ GPU time measured × the GPU ratio, at the
same output size and tier. Ratios (our own reasoning from synthetic benchmarks, not verified on the hardware; game performance differs, so the
**conservative** end is used):

| Measured on | Ratio to GTX 1060 6 GB | Range seen | Used |
|---|---|---|---|
| RTX 5070 Ti (the main development machine) | ×3.3 – ×6.6 | PassMark / BestValueGPU | **×5** |
| RTX 3070 Ti (the second development machine) | ×2.6 – ×3.5 | PassMark / BestValueGPU | **×3** |

An estimated line is a block only when the estimate exceeds it by more than **20%** (the ratio's own uncertainty);
between 0 and 20% over is a warning with the fix named. CPU time is not scaled (the development machines' CPUs are far faster than the
i5-8400 class too, so CPU lines are checked against the 200-monster stress test's budget and the juiced pack instead).
*Check:* `Tools/perf/compare.py --gpu-scale 5` reproduces the report.

**B2a. Medium and High are judged at the recommended GPU.** The RTX 2060 class is promised 60 fps at 1080p on
High; no hardware is promised on Medium, so Medium is held to the card that plays
High, where it must cost no more than High does. Ratios, read the same way as B2's (our own reasoning from benchmark sites, not verified on the hardware; the conservative end):

| Measured on | Ratio to RTX 2060 6 GB | Range seen | Used |
|---|---|---|---|
| RTX 5070 Ti (the main development machine) | ×2.2 – ×3.7 | PassMark's figures ×2.3; BestValueGPU ×3.7; two game averages ×2.2 and ×3.2 | **×3** |
| RTX 3070 Ti (the second development machine) | not looked up | B2's two ratios, 3 ÷ (5 ÷ 3) | **×1.8** |

So the recommended card is taken as 5 ÷ 3 ≈ 1.7 times the min-spec card, for 1.8 times the pixels (1080p native
against Low's 0.75 scale): a pixel on High may cost about what a pixel on Low does. The 20% margin and the rest of B2
apply unchanged. *Check:* `Tools/perf/compare.py --gpu-scale 5 --gpu-scale-recommended 3` scales Low's rows by the
first and Medium's and High's by the second.

**B3. Counters don't scale.** Draw calls, SetPass, triangles, shadow casters, lights and VRAM are the same on any GPU,
so they block on the measured value directly (our own reasoning, not verified). *Check:* the CSV's counter rows against §2.
Neither an estimate (B2) nor a counter blocks on a line that only placeholder content breaks: the placeholder
Showcase scene and the juiced pack's placeholder monsters (`technical-check.md` §1).

**B4. Medians and percentiles, never averages.** A line is met when the **median** is within it; p95 and p99 are
reported, and the worst case is judged on p99 (Unity's profiling guide measures ms, not average fps).

**B5. Milestones by share of frames** (Gears 5 held each milestone to a share of frames, 70 / 80 / 90 / 99% at its Visuals 1, 2, 3 and
Blitz milestones; the mapping to ours is our own reasoning, not verified): at min-spec estimate, the share
of frames within 16.7 ms must be ≥ 70% at "presentable", ≥ 90% at "shippable", ≥ 99% at release; the juiced pack must
hold median ≥ 50 fps and p99 ≥ 40 fps at every milestone (our own reasoning, not verified). The CSV's `within_16_7ms` column is that share.

## 1. GPU frame time, the Low bundle, 1080p output at 1 / 1.7 scale with FSR, 60 fps (ms, estimated)

The Low bundle is PoE2's Steam Deck block: FSR at Balanced, 1 / 1.7 a side, drawn by AMD's
FSR 3, and no dynamic resolution. The lines below were set when Low drew at 0.75 scale with
FSR 1; what the frame's passes cost at the bundle's own scale is still to be measured in release capture players
(NOT ASSESSED where a capture could not run).

| Pass | Normal | Worst case | Notes |
|---|---|---|---|
| Depth / depth-normals prepass | 0.8 | 1.0 | one prepass shared by priming and decals (to verify, C9); depth only on Low and Medium (no tier has SSAO), with normals on High for SSR |
| Main-light shadows (1 cascade) | 1.2 | 1.5 | PoE2's sun map on every bundle (the box light's feature, `lighting-support.md` L4): one orthographic map of S / 2 (2,048 on the defaults, 1,024 on Low) refitted each frame over the view's slab round the camera's target, PoE2's 7-tap filter, no fade by distance. The one measurement on file (`Docs/Act 1 scenes/waterlogged culverts/tech/box_light_check_r2.md` §4) was of the sheared box this fit replaced; PoE2's fit is **NOT ASSESSED**: its frame has not been captured |
| Additional-light shadows | 0.3 | 1.0 | a zone's nearest lights' shadows, kept on Low as PoE2's are (§2). The player's light has no map (its shadow is the screen-space march, the row below); **every measurement here was taken when it had one, and stands for what a shadowed local light costs on Low.** Measured 12 Nov 2026 with the player's light a shadowed point light: 0.30 ms in the Culverts' fight views with eight monsters, nearly all of it what Low's surfaces pay for reading a local shadow at all; about 1.7 ms in the juiced pack, whose sixty placeholder monsters (12,000 to 25,000 triangles, no LODs) are redrawn into the light's faces. The worst-case line is that pack estimated at PoE2's monster size (median about 7,000 triangles), and it is measured again with the game's own monsters. Measured 14 Nov 2026 on the Culverts' lit slice: 0.40 with the point light's six maps, and none of the three cheaper ways first proposed passed. **As one downward spot** (175°, no fade band, one 1024 map), **measured 15 Nov 2026** (`Docs/Act 1 scenes/waterlogged culverts/tech/light_check_r3.md`): **0.28** on the slice's fourteen views and **0.29** on the eight fight views, ten and eight interleaved rounds: **passes**; one scene, the valve chamber, read 0.37 in its rounds' median. **Measured in the juiced pack** (the proving ground, as built against a second player with Low's local shadows off, `profiling.md` P8; `Docs/Studio/tech/perf_report_2026-11-15_player_light_low_spot.md`): **1.32 ms** at min spec, the median of ten interleaved rounds (1.10 to 1.62), where the point light read 1.63 in six rounds taken alongside; `light_check_r2.md`'s juiced frame was 4.75 ms and is 4.6 to 4.8 here. About 0.94 of it is drawing the sixty placeholder monsters into the one map and 0.23 reading it; at PoE2's monster size the pack estimates at **0.5 to 0.8**, inside the worst-case line (our own reasoning from the triangle counts, not verified, as the earlier estimate of 0.8 to 1.0 was) |
| Screen-space shadows (`ScreenSpaceShadowsFeature`: PoE2's march of the tiled point lights, both bundles) | ≤ 1.0 at min spec, estimated | ≤ 1.0 at the recommended GPU | **Measured 26 Nov 2026** (ledger §23c: release player, five interleaved rounds, the Default bundle against `-perf-option screenspace_effects=0`, RTX 5070 Ti): the proving ground's juiced pack **+0.24 (0.71)**, the Showcase +0.24 (0.72; −0.02 to +0.78 by round), the Culverts greybox +0.02: **passes**. Low's own (the march at FSR's render size) is not taken apart; it is under the Default bundle's. How it is built (reference §9.8): the moments at the frame >> L, four levels of one draw a channel holding a light, two depth-aware blurs on the three coarse levels and an upsample to the frame; the surfaces' read is one bilinear tap a tiled light. Its cost is measured with the frame's on both bundles; the line is set from that measurement |
| Opaque environment (Forward+) | 4.0 | 4.0 | ground ≈ 60% of pixels: its share ≤ 2.0 |
| Skinned characters and monsters | 0.8 | 2.0 | |
| Decals | 0.4 | 0.5 | |
| Transparent VFX, particles, VFX lights | 2.0 | 5.0 | Engineering §10's per-effect classes |
| Post (bloom, grade, AA, upscale) | 1.2 | 1.2 | PoE2's chain (`post-chain.md`): SMAA ULTRA, the desaturation mask, bloom, the uber and NIS. **Measured 25 Nov 2026** (release capture player, RTX 5070 Ti, 1080p, interleaved rounds, the run as shipped against `-perf-features-off PostChain`, which puts URP's own minimal post, its LUT pass and uber, in its place): +0.04 ms on the defaults (Showcase's six points, three rounds; the juiced pack +0.02), ±0 on Low (two rounds; the juiced pack −0.07): inside the rounds' spread, so the chain costs what URP's own post did, about 0.2 ms at min spec (×5). The whole frame: Low 1.33 ms (worst view 2.10), the defaults 2.51 (worst 3.79), the juiced pack 1.01 and 1.96 |
| UI | 0.4 | 0.8 | |
| **Total** | **≤ 13.3** (11.1 + 20% spare) | **≤ 20** (17.0 + spare) | |

**The frame order's own steps** (PoE2's frame, `water.md` §8a): two full-size copies
round the water, the R32 reprojection depth copy, the quarter depth, the
quarter colour of buckets 19 and 20 and its two depth-aware upsamples, the Shimmer buffer and composite. Estimated
by bandwidth at 1080p × 0.75 on a GTX 1060-class card at about 0.4 to 0.6 ms on Low, inside the Transparent and Post
lines until measured; NOT ASSESSED by capture: it is still to be measured in release capture players.

**System lines inside those passes** (estimated starting values; each system's own file gives its measurement):

| System | Line (Low) | Pass |
|---|---|---|
| Layered ground, 4 layers, puddles on | ≤ 1.6 ms full screen | opaque |
| Kit template (accumulation, hash, waterline) | ≤ 1.0 ms | opaque — measured: ≈ 0.2 ms Low / 0.4 ms High for a full screen of kit, estimated from the RTX 5070 Ti (`kit.md` §7) |
| Kit's triplanar mode and weathering by height (pieces derived from scans, image-to-3D and SDF: `kit.md` §10, `shaders.md` SH15) | inside the kit line's 1.0 ms | opaque — estimated from the ground's measured cost per sample (SH15): a full screen of derived pieces ≈ 0.3–0.5 ms at one layer, ≈ 0.5–0.7 at two; the weathering +0.02–0.05; not measured: the mode and the weathering are planned, not built |
| AO micro-shadowing term | ≤ 0.1 ms over the ground and kit lines | opaque |
| Roof fade (PoE2's dissolve in a roof's own shader, every pass; `occlusion.md` O3) and the see-through cut (O1) | ≤ 0.1 ms with 3 roofs fading | opaque — not measured: no zone has a roof yet (ledger §33c); a faded roof counts as drawn (it is never culled) |
| Outlines (buckets 29 and 30: the hovered and the locked object's meshes twice more; `occlusion.md` O4) | ≤ 0.1 ms | after bucket 28 — not measured yet (ledger §33c) |
| Water (no refraction on Low) | ≤ 0.4 ms at 30% of the screen | transparent — measured: ≤ 0.09 ms Low / ≤ 0.14 ms High at ~5–15% of the screen, estimated (`water.md` §6); re-measured 18 Nov 2026 at PoE2's camera with the layers re-seeded: 0.005 + 0.156 × the water's screen share ms on Low, 0.26 ms at 30% at min spec (`Docs/Studio/tech/flow_reseed_check_r1.md`); **PoE2's engine water** (Low's cut trace and foam): 0.005 + 0.226 × share on Low, **0.36 ms at 30% at min spec**, an upper bound; the bay alone scales to 0.41 (`Docs/Studio/tech/engine_water_check_r1.md`); **PoE2's shore term** from the map's distance to the shore: nothing over the build before it on Low (B − A −0.013 to +0.000 ms, the medians of five rounds), the water 0.003 + 0.223 × share, **0.35 ms at 30% at min spec**, the bay alone 0.38 (`Docs/Studio/tech/shore_distance_check_r1.md`); **Low's foam squeezed to High's cover**: nothing over the build before it on Low (B − A +0.000 ms at the bay, −0.006 to +0.012 at the other views, the medians of five rounds), the line as the shore term's check measured it (`Docs/Studio/tech/low_foam_check_r1.md`); **High, on a quiet machine** (each view at its floor rounds): PoE2's shore term nothing over the build before it (B − A −0.008 to +0.006 ms), the water 0.005 + 0.616 × share, 0.19 ms at 30% on the RTX 5070 Ti, **0.57 ms at 30% at the recommended GPU**: inside High's frame total if the line is Low's alone (the reading taken, provisional); 43% over if it binds High too, as §1a's "§1's lines are the content's lines on every tier" reads; which reading holds is an open question (`Docs/Studio/tech/shore_distance_check_r1.md`, the note under §3); **PoE2's still water**: the still path cheaper than the flowing one at every view (S − B −0.003 to −0.019 ms on Low, −0.056 at the bay on High), **about 0.18 ms at 30% at min spec on Low**; the choice's branch costs the flowing water +0.000 to +0.004 ms on Low (+0.002 at the bay), **0.37 ms at 30% at min spec**, the bay alone 0.40, at the line (`Docs/Studio/tech/still_water_check_r1.md`) |
| PoE2's water extras (`water.md` §13): the ocean family's tile sections (BreakingOceanWaves and its wetness twin), the ocean meshes (CrashingOceanWaves, FloodWave, OpenOceanWaves, EndGameMap_OceanWater), uvwater, the rocky coast, the minimap water, the minor wetness graphs | inside the water line (≤ 0.4 ms at 30% of the screen) | transparent (buckets 15, 16) and the Wetness pass (4) — **measured 29 Nov 2026** (release capture player, RTX 5070 Ti, the water extras example at its two views, five interleaved rounds of the scene against `-Hide <group>`, the median of the rounds of each scene's mean over its views): **the ocean's 18 sections (112 m², at most about a third of the frame) +0.073 ms on Low, 0.37 ms at min spec**, +0.252 on the Default bundle, 0.76 at the recommended GPU; the four ocean meshes (25 m²) +0.016 Low / +0.053 Default; the rocky coast's 13 border sections +0.008 / +0.060; uvwater (one 6 m² grid) +0.005 / +0.006; the minimap water (one section) +0.001 / +0.011; the four wetness graphs +0.002 / −0.001 (noise). Low inside its line; the Default bundle's ocean over 0.4 at the recommended GPU if the line binds it too, the same open question as the engine water's in the row above. CPU: within the noise on the main thread; the ocean field on the grid path 131 ms on a worker at area load for a 40 × 40-tile area, the tile-map path's 23 ms, the flood map 15 ms (.NET 8 Release, the same Core code; Unity's runtime slower) |
| Noise mist (the floor sheet; still in the lighting test scenes, due to be removed) | ≤ 0.3 ms at 30% of the screen | transparent — measured: ≤ 0.04 ms, within noise (`water.md` §6) |
| PoE2's screen-space fog (the area's weather attachment: march C up to 10 layers, or march A, a quarter of the render size, buckets 19 and 20; `fog.md`), on both bundles | ≤ 1.0 ms at min spec on Low, ≤ 1.0 ms at the recommended GPU on the Default bundle | **Measured 26 Nov 2026** (ledger §23c): PoE2's lights example (the template attachment, march C, `screenspace_fog` at alpha 0.07), six views, five interleaved rounds against `-perf-hide WA_ScreenspaceFogEnv_Template`, RTX 5070 Ti: the Default bundle **+0.16 (0.47 at the recommended GPU)**, Low **+0.07 (0.34 at min spec)**: **passes** both |
| Parallax rubble patch | ≤ 0.15 ms per 4×4 m patch | transparent — measured: ≤ 0.04 ms Low / ≤ 0.075 ms High; re-measured 10 Nov 2026 at a view aimed at the patch: ≤ 0.05 ms Low / ≤ 0.07 ms High, the march itself below the noise; re-measured 11 Nov 2026 with the fade alone as the default and the quad on the floor: the default patch ≤ 0.03 ms Low / ≤ 0.04 ms High, a patch that asks for the march ≤ 0.03 ms Low / ≤ 0.09 ms High, estimated (`decals.md` §7) |
| Parallax contact fade on a mesh (`SG_ParallaxContactFade`) | ≤ 0.15 ms a piece of about 5 m across | transparent — measured 18 Nov 2026 (`contact-fade.md` §7): a 5 m mound at the defaults (3 + 2 steps), scene mean +0.006 ms Low and High, **≤ 0.03 ms at min spec** (≤ 0.13 at the view aimed at it), +1 draw; High from two quiet rounds only, to be re-taken on a quiet machine |
| Height contact fade on a mesh (`SG_HeightContactFade`) | ≤ 0.15 ms a piece of about 5 m across | transparent — measured 18 Nov 2026: the same mound, scene mean +0.008 ms Low, +0.002 ms High, **≤ 0.04 ms at min spec** (≤ 0.10 aimed), +1 draw |
| UV-space parallax on a mesh (`SG_ParallaxUvSpace`) | ≤ 0.15 ms a piece of about 4 × 4 m of surface | opaque — measured 18 Nov 2026: a 2.5 × 1 × 1 m block at the defaults (8 + 2 steps), scene mean +0.008 ms Low, +0.000 ms High, **≤ 0.04 ms at min spec** (≤ 0.14 aimed, at the runs' noise), +3 draws (colour, depth, shadow) |
| Ground scatter (instanced, no shadows from small pieces, the same on every tier) | ≤ 0.3 ms for a screen of scatter | opaque — measured 18 Nov 2026 (`scatter.md` §8): +0.037 ms Low on the RTX 5070 Ti, **0.19 ms at min spec**, and within the noise on High, for 120 to 242 pieces of 60 triangles in view; re-measured with the variants: +0.032 ms Low, **0.16 ms at min spec**, for up to 111 pieces; a run with it minus a run with `-Hide GroundScatter` (`perf_budgets.json` costs). Wind and push: nothing measurable (a run minus one with `-perf-wind off`); but a waving field of 1,016 reeds on the kit template measures **0.38 ms at the recommended GPU on High**, over the line, and 0.28 ms at min spec on Low (`scatter.md` §8) |
| PoE2's rain ripples on the ground (`RainAdd_Ground` in every material's slot, flag 16; `ground.md` §10) | inside the layered ground's 1.6 ms | opaque — measured 29 Nov 2026 (RTX 5070 Ti, median of five interleaved rounds at the chasm example's view, its floor with the graph on every material against the scatter example's same floor and view without): **+0.017 ms Low, 0.09 ms at min spec**; +0.045 ms on the Default bundle, 0.14 ms at the recommended GPU; no counter moves |
| A chasm (`ChasmObject`: PoE2's ground blend on its own material copy, `HeightMapProject`, the `CutOut` hole; `scatter.md` §12) | ≤ 0.1 ms a chasm on screen | opaque (the hole bucket 8) — measured 29 Nov 2026 (the same rounds, the scene against `-Hide Chasm`): within the noise on both bundles (−0.002 ms Low, −0.005 Default), **+8 draws and SetPass, +1,152 triangles, +2 shadow casters** for our placeholder bowl of 32 segments; +0.013 / +0.017 ms of main-thread CPU (noise level). Its clear circle refuses tries, so it can only lower the scatter's count |
| A box light (`directional_limited`: URP's light loop cut to its volume, `BoxLightsFeature`'s atlas a quadrant of S / 2 for each picked one; `lights.md` §7c) | ≤ 0.1 ms a casting box light in view | opaque + shadows — measured 29 Nov 2026 (RTX 5070 Ti, the area and device example's six views, two interleaved rounds, the scene against `-Hide BoxLight`): **+0.012 ms Low, 0.06 ms at min spec**; +0.035 ms on the Default bundle, 0.11 ms at the recommended GPU; +2 draws; **+16 MB of render textures on Low, +64 MB on Default** (the atlas, S² of 24-bit depth while one box light casts) |
| PASS DoF (two quarter-size layers and four blurs, the uber's recombine; `post-chain.md` PC11; only where an area sets `dof_enabled` and the scene raises the byte) | ≤ 0.1 ms | post — measured 29 Nov 2026 (the same rounds, against `-Hide DepthOfField`): **+0.014 ms Low, 0.07 ms at min spec**; +0.021 ms Default, 0.07 at the recommended GPU; +5 draws; +4 MB of render textures |
| PASS GameplayEffects' stages (`post-chain.md` PC12: the decay map, the overlay, the darkness sphere, the map shroud, in the Shimmer's composite) | ≤ 0.3 ms with every stage on | post — measured 29 Nov 2026 (the same rounds, the four against `-Hide Decay,Shroud,Sphere,Overlay`, the worst case of every stage on and the decay covering the whole view): **+0.018 ms Low, 0.10 ms at min spec**; **+0.097 ms Default, 0.30 at the recommended GPU**, of which the decay map +0.017 / +0.081; no counter moves |
| Decals, 200 of one family | ≤ 0.2 ms | transparent (mesh decals) — measured: ≤ 0.22 ms Low, a warning, with ~100 overlapping in view (`decals.md` §7) |
| Ground decals, one bucket at its cap (400 triangles; PoE2's decal manager) | ≤ 0.1 ms | transparent, bucket 13 — measured 28 Nov 2026 on the RTX 5070 Ti: +0.026 ms Low, +0.054 ms Default for a 7.5 m cell laid full; +0.007 / +0.023 ms for a cluster of 7 (`decals.md` §11); one draw and one SetPass a live bucket |
| Pooled emissive lights | ≤ 0.3 ms for 4 VFX lights | opaque (Forward+ cost) — measured: ≤ 0.15 ms (`water.md` §6) |
| The zone's own lights (`ZoneLights`) | ≤ 0.9 ms for 12 on screen (the pooled line's rate per light) | opaque (Forward+ cost) — measured 11 Nov 2026: ≤ 0.14 ms for twelve, ≤ 0.17 ms with four pooled lights beside them, estimated from the RTX 5070 Ti on a plain-Lit floor (`lights.md` §5) |

## 1a. GPU frame time, the Default bundle, 1080p native, 60 fps at the recommended GPU (ms, estimated, B2a)

The Default bundle is PoE2's PC defaults: NIS at UltraQuality (the full size), GI
at `screenspace_effects` 2, the 4,096 atlas. There is no Medium tier now; the Medium column below is what was set and
measured when there was one.

**The total is Low's: ≤ 13.3 normal, ≤ 20 worst case,** judged on measured GPU ms × 3 from the RTX 5070 Ti. No
pass-by-pass table is set above Low: no dressed zone has been captured, and B2a's arithmetic says a pixel on High may
cost about what a pixel on Low does, so §1's lines are the content's lines on every tier. What Medium and High add
over Low each has a line of its own, checked as a run with it minus a run without (`profiling.md` §1). A line is
judged on a scene: the median, over at least three interleaved rounds, of the mean of its capture points
(`compare.py --cost-of <name> --with <a> --without <b> --rounds <n>`); the view-by-view figures under it say where the
cost is and carry no verdict, because a difference of two runs holds both runs' noise:

| What the tier adds | Medium | High | Measured 12 Nov 2026 (RTX 5070 Ti, median of five interleaved rounds; × 3 in brackets) |
|---|---|---|---|
| ~~Ambient occlusion~~ (`ScreenSpaceAmbientOcclusion`) | **none** | **none** | **There is no SSAO on any tier or bundle:** occlusion comes from GI and materials, so do not add it back. What it cost when it was removed, in the Culverts' lighting test (valve and hall, seed 0, ten interleaved rounds, `Docs/Studio/tech/perf_report_2026-11-18_tonemap_none_no_ssao.md`): Medium +0.10 (0.31), High +0.11 to +0.12 (0.32 to 0.36), and 4 draws, 4 SetPass and 14 MB (Medium) and 18 MB (High) of render textures a frame. Measured 12 Nov 2026 in the placeholder scenes: Medium +0.15 to +0.17 (0.44 to 0.50), High +0.18 to +0.28 (0.53 to 0.83). The 0.6 and 0.9 its lines held are freed and belong to no other feature |
| ~~The volumetric haze~~ (`VolumetricLight`) | **none** | **none** | **There is no volumetric haze:** PoE2's screen-space fog stands in its place, a line of §1 (every bundle). What it cost when it was removed: the Showcase Medium +0.52 (1.56), High +0.43 (1.29) |
| PoE2's GI (`GlobalIllumination`: the Default bundle as it is minus `-perf-option screenspace_effects=1`; the Default bundle only) | not on Low: `screenspace_effects` 1, the surfaces' read a uniform branch on `_GiSh` | **≤ 3.0 (target 2.0), a rule** | **PoE2's own GI, ported; first measured over its line:** release player, five interleaved rounds against `-perf-option screenspace_effects=1` on the RTX 5070 Ti: the proving ground **+0.57 (1.70)**, the Showcase **+1.76 (5.29)**, the level-design test `WC_LDTEST2_s0` **+1.78 (5.35)**, each view +0.93 to +2.99 (ledger §21c). Over the 3.0 line in two of three scenes then; **re-measured 26 Nov 2026 with PoE2's screen-space fog in the frame in place of the haze** (ledger §23c, five interleaved rounds, the Default bundle, `-perf-gi-read off` between it and `screenspace_effects=1`): the proving ground **+0.47 (1.41)**, the Showcase **+0.37 (1.10;** −0.54 to +1.21 by round, the placeholder scene's noise), the Culverts greybox **+0.47 (1.42)**: **within the line and its 2.0 target**. Nearly all of it is the passes (+0.46, +0.51, +0.47); the surfaces' read is inside the rounds' spread (+0.01, +0.05). The first run's +1.76 and +1.78 are not reproduced: the frame round the GI changed between the two runs (the haze went; the greybox's GI-off frame 2.38 → 0.51 ms), and why the GI's own figure fell with it is not known. The proof-era cascades this GI replaced were measured too (`Docs/Studio/tech/rc_stages_3_4_check_r1.md`, `Docs/Studio/tech/rc_proof_check_r1.md`); their figures say nothing about this one |
| Screen-space reflections (`ScreenSpaceReflection`, High only) | not on Medium | ≤ 1.3 | +0.18 in the Showcase (0.53), +0.42 in the technical showcase (1.26) |
| Local-light shadows (`LocalLightShadows`: the tier as it is against `-perf-local-shadows off`, which takes away the maps and leaves the surfaces reading an empty atlas: `profiling.md` P8) | ≤ 0.6 | ≤ 1.2 | the light-kinds example, by view: no shadowed light in view, +0.01 to +0.02 (0.03 to 0.07) on Medium and +0.04 to +0.07 (0.11 to 0.22) on High; two shadowed spots, 2 maps: +0.04 (0.11) and +0.22 (0.66); six lights, 11 maps, over both caps: +0.14 (0.41, at half size) and +0.34 (1.01). High's two maps cost six times Medium's same two; both tiers ask for the same soft filter, and the reason was not found. **The player's light, when it had a map** (the Culverts' lit fight views, six and sixteen rounds): on Medium its six maps at 512 cost +0.01 (0.03; −0.01 over the sixteen), and with two shadowed spots beside it, Medium's cap, +0.04 (0.11); High as it is, the player's light at 1024 with the grates or window, +0.09 (0.27; 0.11 over the sixteen) |

How the lines were set (our own reasoning, not verified): the three features' lines are what the tier setup cost in the
placeholder scenes when they were set, the larger of the two scenes rounded up (ambient occlusion's line was set the same way and is freed), so a zone's lighting may spend what the setup already
spends, and no more while the line stands (the lighting skill carries the same rule). The shadow line is 0.3 ms a shadowed light,
the rate §1's row held for Low's one spot, times the tier's cap. Together they are 2.2 ms of Medium's frame and 4.1
of High's. The whole High frame of the Showcase is about 6 ms at the recommended GPU today, so nothing is near the
total; the lines are re-based with the totals when a dressed zone is captured. Single views in single rounds moved
by up to ± 0.3 ms on High while something else used the card
(`Docs/Studio/tech/perf_report_2026-11-12_light_counters.md` §4), which is why a line is judged on rounds and on the
scene's mean, never on one view of one run. Medium's shadow line stays 0.6 with its cap at three lights (§2): the
player's light and two spots measure 0.11 (`Docs/Studio/tech/perf_report_2026-11-12_player_shadow.md`).

**Medium has no hardware of its own** (B2a): it is read at the recommended GPU against these lines, and a Medium
frame that costs more than the High frame of the same view is a fault in the tier table, whatever the lines say.

## 2. Counters (release player, measured directly, B3)

| Counter (CSV metric) | Normal | Worst case | Notes |
|---|---|---|---|
| Draw calls, all passes (`draw_calls`) | ≤ 1,200 | ≤ 1,800 | Unity 6.6 reports draw calls, not "batches" (`profiling.md` §2) |
| SetPass calls (`setpass`) | ≤ 200 | ≤ 250 | the SRP Batcher makes SetPass the number to police |
| Triangles, all passes (`triangles`) | ≤ 1.5 M | ≤ 2.5 M | includes shadow re-draws |
| Shadow casters (`shadow_casters`) | ≤ 700 on every tier | + 1 per monster | small dressing never casts. One line for every tier: local lights cast on Low too, and Medium's key casts over the same 24 m at the same map size as High's, its three shadowed local lights within High's four. A point light counts a caster once for each of its faces that sees it: with a shadow map of six faces the player's light took the Culverts' fight views from 19–22 to 55–63, and the juiced pack on Low from 228 to 527; as one downward spot on Low, 435 |
| PoE2's lights a frame: tiled point lights (`LightGather.TiledCount`, the CSV's `tiled_lights`) and dynamic lights (`LightGather.DynamicCount`) | ≤ 31 dynamic, and tiled ≤ 256 less the dynamic lights (URP's one buffer of 256), on every bundle | the same | PoE2's gather (0x1411a7a30, 0x1411a7c50; `lights.md` §4): the lists stop there, in the order the lights came, and `usage_frequency` above `light_quality` drops a light; **no per-screen cap**, no priority, no fade. What a screen of lights costs is judged by the frame's milliseconds above, never by a count. The two rows below are the older zone light kinds' (`ZoneLights`) and the effect pool's (`EmissiveLightPool`), both still in use in the Culverts and due to be replaced by PoE2's object blocks; they hold while those are in use |
| Visible realtime lights, the zone's own (`visible_own_lights`: URP's count of the view, `profiling.md` P7; `own_lights_lit` is `ZoneLights`' own count beside it) | ≤ 12 (Low), ≤ 24 (Medium), ≤ 32 (High) | the same | a zone's lighting spends the cap. `ZoneLights` holds a screen to it, lowest priority first (`lights.md` §4). Medium's 24 stands on a measurement: 23 of the zone's own lights on one screen measure 0.05 ms on the RTX 5070 Ti on Medium (`lights.md` §5), about 0.15 ms at the recommended GPU |
| Visible realtime lights, effect lights (`visible_pooled_lights`; `pooled_lights_lit` is the pool's own count, which includes lights it holds off screen) | ≤ 4 (Low), ≤ 8 (Medium), ≤ 12 (High) | the same | **on top of the zone's own, on every tier.** High's 32 never included effect lights, as Low's "12 + 4" spells out: a screen on High may hold 32 + 12. `EmissiveLightPool` holds them (L1) |
| Other realtime lights in view (`visible_other_lights`) | no line: reported | | what is neither: a light placed by hand (L2 allows none in a zone), a second directional light, the player's own light. The player's light is one light on every tier and has no line of its own here; its shadow is the screen-space march (§1), never one of the maps below |
| Shadowed lights (`shadowed_lights`, the sun's included) and the maps they use (`shadow_maps`) | ≤ 4 lights and 4 maps on every bundle, the sun's among them, each S / 2 | the same | PoE2's pick (0x1411a8022-0x1411a8287, reference §9.3): of the lights with the shadow flag and the sun, the first four by type then score keep a map that frame; a spot is 1 map and so is a profile-42 point light (drawn as one downward spot, where PoE2 gives it one paraboloid map); no hysteresis and no per-screen cap beyond the four. A zone's lights cast on Low as PoE2's do. **The player's light has no map:** PoE2's screen-space march on channel 0 is its shadow (`quality-tiers.md` Q10). What `shadowed_lights` and `shadow_maps` count, and which captures are judged against `before_the_shadow_pick`: the `_lights` note of `Tools/perf/perf_budgets.json` |
| The shadow atlas (`shadow_atlas_scale`, `shadow_maps_dropped`) | 1 and 0 on every bundle | the same | when the maps asked for don't fit the atlas URP divides every map's resolution by this factor and drops the ones then too small to use: one light too many makes all of them coarser (URP 17.6.0 `AdditionalLightsShadowAtlasLayout`). PoE2's atlas holds its four maps in quadrants, so URP's local atlas of S holds the three local maps of S / 2 beside the sun's own map at full size on either bundle (`LightCountersTests.MoreMapsThanTheAtlasHoldsAtFullSizeAreShrunk`: four fit, six are halved) |
| VRAM in use (`vram_mb`: the Memory Profiler's "Graphics (Estimated)" from a snapshot of the development capture player, `profiling.md` P5, P6, §6; a release player can't be snapshotted) | ≤ 3,000 MB Low, ≤ 5,000 MB High | | of which textures (`textures_mb`: every texture type but render textures) ≤ 1,000 MB on Low. No Medium line is set: Medium is reported, never judged |
| The area's two cubes (`AreaEnvironment`, `lighting-support.md` L5) | one specular cube 2.0 MB and one diffuse cube 8 KB bound (BC6H: 512² × 6 a face at 1 byte a texel, the chain × 4/3; 32² × 6 likewise), the same on both bundles; no pass, no probe, no capture at load | | the asset sizes the example's bake wrote (`TestSky_specular.asset` 4.2 MB of hex, 2.1 MB of pixels), measured; the frame's cost of reading them is the surfaces' read's, not assessed on its own (ledger §20c), and URP's reflection path reads one cube where reflection probes read up to two |
| Render textures (`render_textures_mb`) | ≤ 250 MB Low | | |
| Shader variants per project shader | warn over 32, fail over 128 fragment variants per pass on the one renderer (**measured 28 Nov 2026**, release capture player: on one renderer a Lit Shader Graph's ForwardLit is 32, the mesh decal 48, VFX Graph lit outputs 128; the limits follow the count of renderers, since each renderer compiles its own set) | | variant log `Logs/ShaderVariants.txt` (`tools.md` T5); our own keywords stay at ≤ 2 Shader Features per shader (C11) |

## 3. CPU (the development machine, editor; Engineering §5)

The 200-monster stress test's 4 ms simulation budget stays the CPU limit. The juiced pack adds
`cpu_main_ms` and `cpu_render_ms` medians: ≤ 11 / ≤ 8 ms normal, ≤ 18 / ≤ 12 ms worst case on the min-spec CPU
(estimated; the development machine's CPU numbers are reported, not scaled).

Parts with no GPU cost of their own (measured 29 Nov 2026): the corruption marker and the quest-flag rows (the area mixer's blend
on the CPU: the example against `-Hide CorruptionMarker` moved GPU time by −0.002 / +0.001 ms and main-thread CPU by +0.009 / +0.012 ms,
noise); the top-down roof ray (the same probes along another ray); the preload groups (their assets warmed once, as the regions are set);
`renderer_type` (a second start only when the option names another API). **Texture streaming:** its own cost is one budget a frame (inside
the CPU noise); what it saves is NOT ASSESSED: no texture of the game's is house-suffixed under the zones' folder yet, so none streams
(only the example's two). **The back ends** (the same example, Direct3D 12 as built against `-Api d3d11` and `-Api vulkan`, one round):
Low 0.648 / 0.874 / 0.730 ms of GPU (Direct3D 11 runs NIS where FSR 3 needs Direct3D 12, as PoE2's apply does), Default 1.322 / 1.198 /
1.772; the render thread 0.60 / 0.18 / 0.34 ms on Low and 0.79 / 0.21 / 0.38 on Default; all three draw the same picture. With Vulkan in the build's API list the capture player builds in 17.6 min from a cold shader cache
and weighs 1,109 MB (1,097 MB on 11 Nov 2026 with two APIs).

More parts with no GPU cost of their own (estimated, each inside the lines above): the roof fade's cylinder
test (a handful of multiplies per probe, 3 to 7 probes, for objects whose box missed: `RoofFadeProbes.HitsCylinder`); PASS Burn's second
sub-pass (a frustum test a registered bucket-35 renderer a frame; the client's data puts no material in bucket 35, so nothing is drawn); the
outline's NPC test (one branch); the footstep's material (`FootstepMaterial.At`: one rectangle test a sub graph, one sub graph a zone); the
`.ao` doodad layer (an ordinary layer once imported: the ground scatter's line); a sub graph's shared material (its own graphs' cost in
the floor's shader: none shipped). The clear circle's rebuild is one chunk's placement job per chunk it touches, once (the scatter's
ordinary chunk build, as when the window moves).

## 4. Per asset

Triangle, texture and texel budgets by class live in `Docs/ArtStandards.md` §2 EA14 and the environment-art skill;
the validators (`tools.md`) read them. Per 7.5 m tile with its dressing: ≤ 40–60k triangles,
≤ about 30 unique mesh/material pairs.

## 5. Effects

Engineering §10 is binding. Cost classes per effect at min spec: S ≤ 0.05 ms, M ≤ 0.15 ms, L ≤ 0.4 ms, Ultimate
≤ 1.0 ms; effect lights cast no shadows; transparent overdraw averages ≤ 2×, peaks ≤ 6×.

PoE2's particle caps (reference §17.3; `effects.md` EF4), estimated lines, not cut-offs in our engine: every live VFX system's capacity summed
≤ 599,186 particles (PoE2's pool of 112-byte records, 64 MiB), live VFX instances ≤ 26,214 (the emitter records it uploads a frame), bone-chain
emitters' bones ≤ 26,214's twin 65,536; one system ≤ 8,192 (≤ 1,638 persistent), which `EffectFrameTests` holds for every shared layer. Not
measured yet: no scene of ours comes near them (four shared layers of 4,096); the first dressed zone's capture counts them with the VFX memory.

The dynamic culling's buffers (`effects.md` EF9), always resident, in the VRAM line: PoE2's main tile list 16 MiB and meta 128 KiB, the
persistent list 64 KiB and meta 8 KiB, and ours, the two admit lists beside them, 16 MiB + 64 KiB, and the particle groups' table
(131,072 records of six uints, 3 MiB): about 35.3 MiB. The resolve (262,144 and 16,384 threads), the group passes (64 threads a held block)
and the update's step are a cost line of their own, not measured yet.

## 6. Measured

Baseline captures from the harness, newest first. Fill from `Tools/perf/out/` reports. The capture players are
Windows (DirectX) builds: GPU budgets are measured on Windows, which is also why a row can carry Windows' own count of video memory. **The rows dated 17 Nov 2026
and later were taken at PoE2's camera** (`GameCameraPose`, about 350 m² of flat ground in frame; `tools.md` T7);
**every row before them at the old camera** (57°, 45° FOV, 11.5 m: about 270 m²). A row is compared with one at the
other camera only through a run of both on one build: `camera_check_r2` did, and found GPU time unmoved
(−5% to +3%) and the dense placeholder Showcase's counters up 5 to 11% (`Docs/Studio/tech/camera_check_r2.md` §4.1).

| Date | Build | GPU | Tier | Scene / point | GPU ms median (p99) | Min-spec estimate (B2) | Draw calls | SetPass | Tris | Shadow casters | VRAM MB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 29 Nov 2026 | release capture player with the area, light and device parts in (box lights, DoF, the gameplay stages, the corruption marker, `renderer_type` with Vulkan in the build) | RTX 5070 Ti | Low / Default bundle | area and device example, six views (`-At`, no NavMesh), two interleaved rounds each of the scene and the scene less each part | GPU 0.648 / 1.322 as built (frame 1.22 Low); box light +0.012 / +0.035, DoF +0.014 / +0.021, the stages +0.018 / +0.097, the marker within the noise | +0.06 / +0.07 / +0.10 ms on Low; +0.11 / +0.07 / +0.30 at the recommended GPU on Default | 55 / 56 (+2 box light, +5 DoF) | 51 / 52 | 2.9 k | 1 | render textures 189 / 412 (+16 / +64 the box atlas) |
| 29 Nov 2026 | release capture player with the water extras in | RTX 5070 Ti | Low / Default bundle | water extras example, views at (10, 6) and (6, 9), five interleaved rounds of the scene and of the scene less each of its six groups | 0.728 / 1.600 as built (frame 1.387 / 1.629); the ocean +0.073 / +0.252, the ocean meshes +0.016 / +0.053, the rocky coast +0.008 / +0.060, uvwater +0.005 / +0.006, the minimap water +0.001 / +0.011, the wetness graphs +0.002 / −0.001 | 3.6 ms on Low; the ocean 0.37; 4.8 at the recommended GPU on Default, the ocean 0.76 | 134 / 135 (the ocean +36: 18 sections and their wetness) | 68 / 69 | 91.3 k (the ocean +41.5 k) | — | — |
| 29 Nov 2026 | release capture player with the ground and fade extras in (rain ripples, the chasm, the clear circle) | RTX 5070 Ti | Low / Default bundle | chasm example, view at (6, 5), five interleaved rounds each of the scene, the scene with `-Hide Chasm` and the scatter example at the same view | 1.064 / 1.428 frame (GPU 0.661 / 1.389) as built; the chasm within the noise, the rain +0.017 / +0.045 | +0.09 ms on Low for the rain; +0.14 at the recommended GPU on Default | 161 / 162 (+8 the chasm) | 58 / 59 (+8) | 12.2 k (+1,152) | 46 (+2) | render textures 170 / 344 |
| 25 Nov 2026 | release capture player on one asset and one renderer (PoE2's options, PoE2's frame order with its full-size copies, SSR on every bundle) | RTX 5070 Ti | Low / Default bundle | Showcase (6 points), two Low rounds | 1.13 and 1.10 / 2.27 (worst view 1.94 and 1.87 / 3.69) | 5.7 ms on Low (worst 9.7, inside 13.3 and 20); 6.8 at the recommended GPU on Default (worst 11.1) | 435 / 452 (max 1,441 / 1,543) | 201 / 186 | 6.86 M / 7.59 M | 300 / 310 (max 1,146 / 1,244) | render textures 72 / 413 |
| 25 Nov 2026 | the same | RTX 5070 Ti | Low / Default bundle | juiced pack (proving ground), two Low rounds | 1.03 and 1.04 / 1.97 | 5.2 ms on Low; 5.9 at the recommended GPU on Default | 1,536 / 1,738 | 812 / 625 | 7.05 M / 7.33 M | 727 / 866 | render textures 244 / 322 |
| 18 Nov 2026 | capture player at PoE2's camera, the ground scatter in | RTX 5070 Ti | Low / High | ground scatter example (9 views; 242 pieces in 32 draws), with the scatter minus without, three interleaved rounds | +0.037 / −0.012 (noise) | +0.19 ms on Low; −0.04 at the recommended GPU | +46 (+22 to +64) | +2 | +14.4 k to +29.0 k | +0 | — |
| 18 Nov 2026 | capture player at PoE2's camera, the scatter bound to the ground's variants | RTX 5070 Ti | Low / High | ground scatter example (9 views; 111 pieces in 33 draws: swords on one silt variant, planks on the other), with the scatter minus without, three interleaved rounds | +0.032 / +0.015 (noise) | +0.16 ms on Low; +0.05 at the recommended GPU | +40 (+0 to +66) | +4 (+0 to +6) | +0 to +11.6 k | +0 | — |
| 20 Nov 2026 | capture player at PoE2's camera, the scatter's wind and push in | RTX 5070 Ti | Low / High | ground scatter wind example (8 views; 1,016 waving reeds in 32 draws): as shipped minus `-perf-wind off`, and minus `-Hide GroundScatter`, five interleaved rounds | wind: +0.002 / −0.005 (noise); field: +0.056 / +0.128 | wind: +0.01 ms on Low; field: 0.28 ms on Low, **0.38 ms** at the recommended GPU on High (over 0.3) | — | — | — | +0 | — |
| 17 Nov 2026 | capture players of commit `231eed27` at PoE2's camera, the box light on every tier (`Docs/Studio/tech/camera_check_r2.md`) | RTX 5070 Ti | Low / Medium / High | Showcase (6 points) | 0.81 / 1.65 / 1.90 (worst view 1.17 / 3.34 / 3.68) | 4.1 ms on Low; 5.0 / 5.7 at the recommended GPU | 281 / 643 / 646 | 200 / 280 / 284 | 2.80 M / 10.68 M / 10.65 M | 118 / 475 / 473 | 951 / 1,002 / 1,103 (textures 778) |
| 17 Nov 2026 | the same | RTX 5070 Ti | Low / Medium / High | technical showcase s0 (6 points, 6 named views) | 0.16 / 0.38 / 0.79 (worst 0.20 / 0.45 / 0.98) | 0.8 ms on Low; 1.1 / 2.4 at the recommended GPU | 17 / 24 / 30 | 11 / 16 / 22 | 6.3 k / 7.4 k / 8.2 k | 3.3 | 81 / 121 / 248 (textures 43 / 48 / 58) |
| 17 Nov 2026 | the same | RTX 5070 Ti | Low / Medium / High | Culverts greybox s0 (6 points) | 0.08 / 0.20 / 0.56 | 0.4 ms on Low; 0.6 / 1.7 at the recommended GPU | 11 / 16 / 25 | 5 / 10 / 17 | 1.9 k / 1.9 k / 2.5 k | 2.8 | 42 / 76 / 193 (textures 4) |
| 17 Nov 2026 | the same | RTX 5070 Ti | Low / Medium / High | juiced pack | 1.02 / 1.36 / 1.59 (p99 1.48 / 1.73 / 1.98) | 5.1 ms on Low; 4.1 / 4.8 at the recommended GPU | 1,758 / 2,094 / 2,330 | 752 / 984 / 1,050 | 7.0 M / 8.9 M / 9.6 M | 518 / 915 / 1,140 | 824 / 868 / 905 (textures 547) |
| 12 Nov 2026 | capture players of the lighting test's fight views with the player's light shadowed by a map | RTX 5070 Ti | Low / Medium / High | the Culverts' lit slice: hall and valve views, plain and with four effects, both seeds; the frame with no local shadow → with the player's light's (on High, the tier as it is) | 0.74 → 0.80 / 1.19 → 1.21, and 1.23 at Medium's cap / 1.62 → 1.71 | Low 3.7 → 4.0 ms at min spec (the juiced pack 4.1 → 5.8); 3.6 → 3.6 (3.7 at the cap) / 4.9 → 5.1 ms at the recommended GPU | Medium 154–166 → 194–209 (207–225 at the cap) | Medium 82–85 → 97–103 (104–109) | Medium 0.80–0.93 M → 0.91–1.09 M (1.02–1.22 M) | Medium 19–22 → 55–63 (68–79) | — (render textures: Medium 115 → 119, 123 at the cap) |
| 12 Nov 2026 | capture player of the lighting test's scenes | RTX 5070 Ti | Low / Medium / High | the Culverts' lit slice: 18 views on Low and High, Medium's own 4 (the lighting test's stand-ins: eight placeholder zombies in the fight views) | 0.38–0.58 / 0.94–0.95 / 0.98–1.33 (p99 ≤ 1.76 / 1.65 / 2.9) | 2.9 ms on Low; 2.9 / 4.0 ms at the recommended GPU on Medium / High | ≤ 161 / 163 / 228 | ≤ 83 / 85 / 114 | ≤ 0.93 M / 0.92 M / 1.22 M | ≤ 22 / 22 / 77 | 209 / 251 / 355 (textures 82 / 87 / 97), the development player |
| 12 Nov 2026 | capture player | RTX 5070 Ti | Low / Medium / High | light-kinds example, room D's known rig: 10 own lights, 3 pooled and 2 shadowed spots in view (URP's count: 0 / 2 / 2 shadowed lights and maps) | 0.12 / 0.30 / 0.86 (p99 0.29 / 0.50 / 1.11) | 0.6 ms on Low; 0.9 / 2.6 ms at the recommended GPU on Medium / High | 9 / 18 / 24 | 6 / 14 / 20 | 2.0 k / 3.0 k / 3.0 k | 2 / 6 / 6 | — |
| 11 Nov 2026 | capture player | RTX 5070 Ti | Low / Medium / High | light-kinds example, room A: 12 own lights and the pool in view | 0.13 / 0.30 / 0.71 (p99 0.30 / 0.69 / 2.35) | 0.66 ms on Low | 14 / 19 / 25 | 8 / 14 / 20 | 6.3 k | 3 | — |
| 11 Nov 2026 | capture player, each tier on its own renderer | RTX 5070 Ti | Low / Medium / High | Showcase (6 points) | 0.67 / 1.60 / 1.87 (p99 0.84 / 1.86 / 2.14) | 3.4 ms on Low | 210 / 579 / 584 | 149 / 253 / 257 | 2.0 M / 9.6 M / 9.6 M | 61 / 426 / 424 | 949 / 1,002 / 1,103 (textures 778 on each; render textures 65 / 118 / 219) |
| 11 Nov 2026 | capture player, each tier on its own renderer | RTX 5070 Ti | Low / Medium / High | technical showcase s0 (6 points) | 0.16 / 0.39 / 0.81 (p99 0.18 / 0.41 / 0.86) | 0.8 ms on Low | 16 / 23 / 29 | 11 / 16 / 22 | 6.4 k / 7.5 k / 8.1 k | 3.7 | 81 / 121 / 248 (textures 43 / 48 / 58) |
| 11 Nov 2026 | capture player, each tier on its own renderer | RTX 5070 Ti | Low / Medium / High | Culverts greybox s0 (6 points) | 0.07 / 0.21 / 0.57 (p99 0.10 / 0.23 / 0.61) | 0.4 ms on Low | 11 / 16 / 23 | 5 / 10 / 16 | 1.9 k / 1.9 k / 2.5 k | 2.8 | 42 / 76 / 163 (textures 4) |
| 11 Nov 2026 | capture player, each tier on its own renderer | RTX 5070 Ti | Low / Medium / High | juiced pack | 0.70 / 1.41 / 1.53 (p99 0.88 / 1.70 / 1.80) | 3.5 ms on Low | 1,258 / 2,040 / 2,244 | 630 / 970 / 992 | 5.5 M / 9.7 M / 10.1 M | 265 / 1,090 / 1,202 | 823 / 868 / 906 (textures 548) |
| 11 Nov 2026 | development capture player (memory only) | RTX 5070 Ti | Low / Medium / High | Showcase (snapshot after 6 points) | — | — | — | — | — | — | 1,014 / 1,091 / 1,103 (textures 778 on each; Windows 1,090 / 1,170 / 1,195) |
| 11 Nov 2026 | development capture player (memory only) | RTX 5070 Ti | Low / Medium / High | juiced pack (snapshot at the fight's end) | — | — | — | — | — | — | 837 / 880 / 906 (textures 548; Windows' peak 884 / 921 / 948) |
| 11 Nov 2026 | development capture player (memory only) | RTX 5070 Ti | Low / Medium / High | technical showcase s0 (snapshot after its views) | — | — | — | — | — | — | 170 / 248 / 248 (textures 58; Windows 222 / 298 / 298) |
| 11 Nov 2026 | development capture player (memory only) | RTX 5070 Ti | Low / Medium / High | Culverts greybox s0 (snapshot after 6 points) | — | — | — | — | — | — | 98 / 162 / 163 (textures 4; Windows 144 / 206 / 208) |
| 25 Oct 2026 | capture player | RTX 5070 Ti | High | Showcase (6 points) | 2.20 (3.1) | 11.0 ms | 704 | 326 | 11.3 M | 552 | — |
| 25 Oct 2026 | capture player | RTX 5070 Ti | High | juiced pack | 1.47 (2.5) | 7.4 ms | 1,594 | 631 | 7.2 M | 1,222 | — |
| 25 Oct 2026 | capture player | RTX 5070 Ti | Low | Showcase (6 points) | 1.10 (1.95) | 5.5 ms | 254 | 174 | 2.5 M | 98 | — |
| 25 Oct 2026 | capture player | RTX 5070 Ti | Low | Culverts greybox (6 points) | 0.36 (1.3) | 1.8 ms | 26 | 16 | < 0.01 M | 6 | — |
| 25 Oct 2026 | capture player | RTX 5070 Ti | Low | juiced pack | 0.71 (1.3) | 3.5 ms | 695 | 308 | 3.1 M | 241 | — |
| 25 Oct 2026 | capture player | RTX 5070 Ti | Low / High | ground example, ground's extra over plain Lit | +0.02–0.04 / +0.03–0.07 | +0.10–0.21 / +0.17–0.36 ms | 20 (6 BRG) | — | — | — | — |
| 26 Oct 2026 | capture player | RTX 5070 Ti | Low / High | surface FX example, all six systems' extra (p0–p3) | +0.025–0.079 / +0.029–0.153 | +0.13–0.40 / +0.15–0.77 ms | +4–7 | +3–5 | +0.4 k | 0 | — |
| 26 Oct 2026 | capture player | RTX 5070 Ti | Low | technical showcase s0 (9 views, all systems, 594 dressing pieces) | 0.47 (0.65) | 2.35 ms | 27 (10 BRG) | 22 | 6.6 k | 3.9 | — |
| 26 Oct 2026 | capture player | RTX 5070 Ti | High | technical showcase s0 (9 views) | 0.76 (1.00) | 3.8 ms | 30 (13 BRG) | 22 | 7.9 k | 3.9 | — |
| 26 Oct 2026 | capture player | RTX 5070 Ti | Low / High | showcase: dressing's extra (594 pieces) | ≤ 0.01 / ≤ 0.01 (noise) | ≤ 0.05 ms | +2.5 | 0 | +1.5 k / +2.9 k | +1.5 | — |
| 26 Oct 2026 | capture player | RTX 5070 Ti | Low / High | Culverts greybox s0 (6 points) | 0.34 / 0.56 | 1.7 / 2.9 ms | 20–25 | 15–16 | 2.5 k | 2–3 | — |

The 11 Nov 2026 rows marked "each tier on its own renderer" (`Docs/Studio/tech/perf_report_2026-11-11_tier_pass.md`): the mean of the points' medians over two rounds interleaved with the build before it; the VRAM column from that build's development player. The memory-only rows under them are the build before it, the same morning. The 25 Oct 2026 rows of the Showcase, the Culverts greybox and the juiced pack: the settings before the render-setup proposal, placeholder maps (not a dressed zone); each row the mean of the points' medians over two rounds. The same runs with the proposal: `Docs/Studio/tech/render_setup_proposal.md` §4. VRAM (11 Nov 2026 rows; `Docs/Studio/tech/perf_report_2026-11-11_vram.md`): the Memory Profiler 1.2.0's "Graphics (Estimated)" from one snapshot per scene and tier, megabytes of 1,024² bytes, measured (B1: Unity's estimate of its graphics resources, not a reading of the card); "Windows" is the same run's dedicated video memory as Windows counts it for the player, the release player's within 1 MB of it. Placeholder maps and monsters, so these are the load today, not a dressed zone's. The rows before 11 Nov have no VRAM number: their builds are gone, and a snapshot can't be taken after the fact.
