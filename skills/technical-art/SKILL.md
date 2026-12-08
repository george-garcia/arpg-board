---
name: technical-art
description: Technical art for the Unity 6 URP action RPG. Covers the shader and material library, layered ground, wetness, water, decals, effects in the frame, renderer features and pipeline settings, roof fade and outlines, lights, shadows, GI, fog and post, budgets, profiling, display bundles and import validation. Use when building or changing a rendering system, or checking art against measured budgets.
---

# Technical art

The systems every zone stands on, so that environment art, lighting and level design can reach the look Path of
Exile 2 has, on our hardware, in Unity 6 URP, with no graphics programmer. The craft covers both halves of the job
that Grinding Gear Games splits between engine programmers and a materials artist: the shaders, and the URP renderer
features under them. It also covers measuring: the budget sheet, the profiling harness, the import validators and the
technical check of a piece of art.

## What the craft covers

- The shader library and material model: recipes (`.amat`) over PoE2's graphs (`.agraph`), the generated
  combinations, the shared HLSL includes.
- Surfaces: the ground cell and its layers, wetness and puddles, the kit, decals, parallax and contact fades, water
  and liquids, ground scatter, noise mist.
- The frame: PoE2's 38 buckets and their order, effects in the frame, the post chain, the fog, the GI, lights and
  shadows, the area's two cubes.
- Readability: the roof fade, the see-through cut and the outline.
- Pipeline settings: one pipeline asset, one renderer, one quality level, and the display options in two bundles
  (Default and Low).
- Measuring: budgets per pass and bundle, the capture players and the harness, the validators and editor tools, and
  the technical check.

## Core principles

1. **Systems, not zones.** Build what every zone uses. A zone's own content (its material instances, layer sets,
   ground rules, area values and lights' numbers) is made on top of these systems, never inside them.
2. **PoE2 is the model.** The frame order, materials, ground, scatter, decals, water, fades, lights, shadows, GI, fog
   and post are PoE2's, read from its client and rebuilt on URP. Before designing anything, read how PoE2 does it
   (`Docs/Reference/PoE2/rendering.md` and its parts in the game repository). Its formats, rules, numbers and methods
   may be copied; its assets never. Where ours differs from PoE2, the reason is written down
   (`Docs/Reference/PoE2/rendering-ledger.md`).
3. **Judge only what can be measured.** A finding is a number against a budget line, a validator failure, or
   something broken on a bundle. How a thing looks is never a technical failure.
4. **Every number says how it was got:** measured or estimated, on which GPU, at which bundle (B1). GPU numbers come
   from release capture players, never the editor (P1). A budget is an estimate until it is calibrated on GTX
   1060-class hardware; an estimated line fails only when the estimate exceeds it by more than its stated margin
   (`budgets.md` B2).
5. **Stay inside the GPU Resident Drawer and the SRP Batcher.** No MaterialPropertyBlocks, no Animator above static
   meshes, no visibility callbacks on renderers; per-placement variety comes from a world-position hash (C1–C4).
6. **Every custom shader draws in every pass the pipeline runs:** DepthOnly and DepthNormals clipped exactly like the
   colour pass; ShadowCaster never dithered or faded, but for the roof fade (C9, C10).
7. **Few variants.** At most two Shader Feature keywords per shader and no Multi Compile of our own; options switch by
   a uniform branch or by material (C11).
8. **No tiers.** Every switch reads its display option through `FrameSwitches`, never a bundle's name or a quality
   level (`quality-tiers.md`).
9. **Every draw has a place in the frame:** one of PoE2's 38 buckets, ordered inside the bucket by effect order,
   never by distance (`water.md` §8a).
10. **Nothing direction-dependent is baked into a tile.** Zones are generated, tiles rotate and mirror: the sun is
    realtime, ground is projected in world XZ, and a flipped piece is a negative scale on its own renderer (C6–C8,
    C16, SH3).
11. **Check Unity's API against the 6.6 docs, the package source or the editor** before a rule rests on it. A name
    remembered is not a name verified.
12. **Everything is judged at the game camera,** 1080p output, on both bundles (R4).

The full list of easily forgotten rules, one entry each: `references/key-rules.md`.

## How to approach a piece of work

1. **Find PoE2's version first.** Read the reference page for the topic in `Docs/Reference/PoE2/rendering/`, then
   this skill's reference for the system as it stands in our code. If PoE2 does a thing, build it as PoE2 does.
2. **Build it as a system.** A system is complete when it has: its shader or graph with the maths in a shared
   include; its recipes or material templates; an example scene; tests (the maths mirrored in Core where it can be);
   a description a designer can use (`templates/system_sheet.md`); and its measured cost on each bundle.
3. **Write its acceptance tests before building:** numbered, and checkable at the game camera or in a tool (a
   capture pair, a number, a Frame Debugger count, a cost line on the budget sheet).
4. **Run the constraints over it:** the drawer and batcher, the depth and shadow passes, keywords and variants, the
   frame order, both bundles, a runtime bundle switch (`constraints.md`, `quality-tiers.md`).
5. **Measure it.** Build the capture player, run the harness at the capture points and the juiced pack, and compare
   with the budget sheet (`profiling.md`, `budgets.md`). A feature's cost is a run with it minus a run without.
6. **A change to the pipeline asset, the post chain or tone mapping changes the look of the whole game.** Show it
   with before and after captures at the game camera.

The game camera is PoE2's: yaw 45°, 48.717° down, 30° field of view, 21.4 m from a look-at point on the ground
0.51 m toward the camera from the feet. Every tool poses it through `GameCameraPose` (`tools.md` T7). Measurements
dated before 17 Nov 2026 were taken at an older camera (57°, 45°, 11.5 m).

## How to judge the result

A technical check fails only on numbers (`references/technical-check.md`):

- a budget line exceeded on the min-spec estimate: GPU or CPU ms per pass, draw calls, SetPass, triangles, VRAM,
  shadow casters, lights per screen, shader variants;
- a validator failure;
- a feature that breaks on Low: pink, missing, invisible or flickering;
- a bundle switch at run time that breaks anything.

A failure names the number, the budget line, the capture and the fix, and says whether the fix lies in the art, the
layout, a shader or a setting. A line that only placeholder content breaks (the old Showcase scene, the juiced pack's
placeholder monsters) is a warning, once real content is measured within the same line. Look notes are suggestions.

## Where the code lives (game repository)

- Surface graphs are written by `Assets/Game/Editor/VfxGraphs/SurfaceShaderGraphs.cs`; their maths is in
  `Assets/Game/Art/Shaders/Include/`.
- Render settings: `Assets/Settings/` (one pipeline asset `PC_RPAsset`, one renderer `PC_Renderer`),
  `ProjectSettings/QualitySettings.asset` (one level, `Default`); the frame order, GI and fog in
  `Assets/Game/Presentation/Rendering/`.
- Lights: `Assets/Game/Presentation/Rendering/Lights/` (`ArpgLight`, `ObjectLights`, `LightGather`, `PlayerLight`)
  over the Core rules in `Assets/Game/Core/World/Lighting/`.
- The harness: `Assets/Game/Diagnostics/` (assembly `Game.Diagnostics`, compiled only into capture players and the
  editor); the capture builds `Assets/Game/Editor/Profiling/CapturePlayerBuild.cs` (release, and development for
  memory snapshots and Profiler frames), with `MemorySnapshotReport.cs` and `ProfileCaptureReport.cs` beside it; the
  scripts in `Tools/perf/`.
- URP is embedded and patched: a new editor or URP version goes through `Tools/urp/` first (`Tools/urp/README.md`).

## Which reference to read

| For | Read |
|---|---|
| The easily forgotten rules, one entry each | `references/key-rules.md` |
| Budgets per pass and bundle, the worst case, how estimates scale | `references/budgets.md` |
| Batching, the drawer, tile rotation, depth passes, keywords, shadows | `references/constraints.md` |
| Any shader: the library, includes, templates | `references/shaders.md` |
| A new surface: recipes, graphs, PoE2's merge, the generated combinations | `references/material-model.md` |
| The ground system | `references/ground.md` |
| The kit template and micro-shadowing; weathering by world height | `references/kit.md` |
| Ground decals, graph decals, parallax rubble | `references/decals.md` |
| PoE2's parallax and contact fades on any mesh | `references/contact-fade.md` |
| Water and liquids, the flow solve, noise mist, pooled effect lights, the ocean family and the other water extras | `references/water.md` |
| Ground scatter (PoE2's doodad layers): patterns, binding to ground, placement, the renderer (PoE2's doodad manager on one BatchRendererGroup) | `references/scatter.md` |
| The roof fade, the see-through cut and the outline; why there are no silhouettes or occluder fade | `references/occlusion.md` |
| Effects in the frame: keys, depth write, fades, sort, caps, spawn limits, wind, burn and walkability targets, particle culling, debug views | `references/effects.md` |
| Lights: `Lights` blocks, the falloff in URP's light loop, the gather of 256, the player's light, box lights | `references/lights.md` |
| Ambient, shadows, the area's cubes and their bake, the tonemap check | `references/lighting-support.md` |
| PoE2's GI: its passes, the second output, how surfaces read it, cost | `references/radiance-cascades.md` |
| PoE2's screen-space fog | `references/fog.md` |
| The post chain: SMAA, bloom, the uber, NIS, FSR 3, DLSS, XeSS, Reflex, mip bias, dynamic resolution | `references/post-chain.md` |
| The display options and their two bundles, what each option moves | `references/quality-tiers.md` |
| Validators, the dressing builder, the Texture2DArray builder, variant logging; derived pieces (T9); dressing types at run time (T10) | `references/tools.md` |
| The harness, capture points, the juiced pack, the CSV, the Memory Profiler and Profile Analyzer | `references/profiling.md` |
| The technical check: what is measured, the hard checks, placeholder content | `references/technical-check.md` |
| The outside sources this skill draws on | `references/sources.md` |

Templates: `templates/technical_check.md` (the report of a technical check), `templates/system_sheet.md` (the
description of one system: what it is for, where it lives, how to use it, its measured cost).
