# Performance: budgets at min spec, batching, instancing, shadows, the display bundles, profiling

Every craft keeps to the budgets. The budget sheet, the validators and the display options are technical art's;
environment art meets them for its own content. The numbers below are the proposals of technical art's research
(`Docs/Studio/research/technical-art/D_performance_budgets.md`) and the PoE2 measurements
(`Docs/Studio/research/environment-art/H_art_files.md`, from the earlier extract of build 0.5.5.8). Technical art's
budget sheet (the technical-art skill's `budgets.md`) wins wherever it differs.

**Target** (the game's director's decision): a GTX 1060 on the Low bundle, 1080p output, 60 fps, URP Forward+ with
the SRP Batcher and the GPU Resident Drawer. It was set with Low at 0.75 render scale with FSR1; the Low bundle now
draws at 1 / 1.7 a side with FSR 3, and what the two bundles are is the technical-art skill's `quality-tiers.md` §1.

## Rules

**P1. Every piece passes technical art's validators before it is placed.** The import validator reads the piece's
budget class and checks triangles, texture size, compression, mipmaps, Read/Write off and the cast-shadows flag on
clutter (the technical-art skill's `tools.md` T1, T2; the rule here is our own reasoning from technical art's
research). A piece with a failure doesn't ship, unless the art bible's departures section (§14) names the exception;
whether an exception stands is technical art's decision. *Check:* the zone's validation dump
(`<zone>/20_env/validation/validators.txt`) is clean (`review.md` A5).

**P2. Small dressing casts no shadow.** Clutter, debris pieces, decals, grass and crops never cast, and small props
under about 1 m cast none on either bundle. This is our own reasoning from the research's shadow-caster proposal
(≤ 300 on Low); PoE2 has a no-shadow material flag on 13 of the 219 materials its Act 1 meshes use (measured in the
extract; `H_art_files.md` §6.1). Where a mass needs a shadow but its mesh is heavy (a foliage-carded tree, a root
wall), give it a **shadow-only proxy**: PoE2 spends 6% of its tile triangles on shadow-only meshes (measured in the
extract). *Check:* the kit list's Shadows column; the profile's shadow-caster count.

**P3. Instance repeated pieces; never hand-merge whole tiles.** Repeated kit pieces, debris and clutter share meshes
and materials so the GPU Resident Drawer instances them; merged tiles can't be culled piece by piece (Unity's
documentation of the SRP Batcher and the GPU Resident Drawer). Keep one mesh per cell (`kit.md` K1), which is also
how PoE2 ships its tiles (measured in the extract). Keep dynamic batching off; share shadow-pass material settings
across a kit so shadow casters batch. **One instanced atlas per decal family** (the decal system is technical art's:
its `decals.md`). *Check:* the Frame Debugger on the showcase scene: repeated pieces draw instanced; no hand-merged
tile meshes in the kit list.

**P4. No dressing density and no LOD is an option: both bundles draw every piece at LOD0.** The game has two display
bundles, Low and Default, and no tiers. PoE2's `[DISPLAY]` options (client 0.5.5.10) hold no dressing, doodad, decal
or LOD setting, and ours copy it: the technical-art skill's `quality-tiers.md` §1 lists, as not options and the same
on every bundle, max LOD 0 (no PoE2 option drops a LOD, so Low has no max LOD 1) and every dressing piece shown (no
PoE2 option thins dressing). Nothing changes distance at a fixed zoom (the screen size of a piece barely varies,
`metrics.md` §1), so a piece ships LOD0 only, unless technical art's budget sheet asks for a LOD for another reason;
PoE2's Act 1 has one LOD everywhere (measured in the extract). Grass, crops, scatter, random doodads and decals keep
one density on both bundles: that is the game's director's decision, copying PoE2. A scatter layer's shadow is its
material's or a shadow pattern's (`ShadowDLP`), the same on both. If Low breaks its budget line at min spec, the fix
is the content's (fewer or cheaper pieces on every bundle, in the director's order: foliage shadows first, then
density), never a per-bundle cut. The old `tier=` tags carry no meaning (`DressingTiers` shows every piece and is
due to be removed).
*Check:* the showcase on Low and Default shows the same pieces, grass and crops; no prefab of the zone relies on a LOD1
for Low.

**P5. Profile the dressed zone at min-spec settings.** Record FrameTimingManager CPU and GPU ms and the
ProfilerRecorder counters (batches, SetPass, triangles, shadow casters, texture memory) on the dressed slice, at the
layout's capture points, on the Low bundle. The harness that does this is technical art's (the technical-art skill's
`profiling.md`). The budgets below are the research's proposals for Low in normal play, set at Low's earlier 810p
internal image; they are our working lines until the first zone is profiled on a GTX 1060.

| Counter | Budget |
|---|---|
| GPU, opaque environment (Forward+) | ≤ 4.0 ms |
| GPU, decals | ≤ 0.4 ms |
| GPU, main-light shadows (1 cascade) | ≤ 1.2 ms |
| Main-view environment triangles | ≤ 0.8–1.0 M (about 40–60k per 3 x 3-tile piece, 7.5 m, with its dressing) |
| Batches, all passes | ≤ 1,200 |
| SetPass calls | ≤ 150 main + ≤ 50 shadow |
| Shadow casters | ≤ 300 |
| Zone texture set (top mip dropped on Low) | ≤ 400 MB |
| Unique mesh/material pairs per 3 x 3-tile piece (7.5 m) | ≤ about 30 |

The technical-art skill's `budgets.md` holds the sheet these are checked against: its §1 the GPU lines per pass, its
§2 the counters, its §4 the lines per 7.5 m tile. Where a line there differs from this table (its shadow-caster line
does), the sheet's line is the one to meet.
*Check:* the zone's profile dump (`<zone>/20_env/validation/profile_low.txt`) is within every line (`review.md` A6);
a line over budget is fixed, or is an exception the art bible §14 names and technical art has agreed to.

**P6. Few materials per piece, many pieces per material.** A PoE2 doodad uses 1–2 distinct materials (measured in the
extract; `H_art_files.md` §3.3); kits share a texture set across variants (`materials-ground.md` M9). Each new recipe
must earn its SetPass call, and a new list of graphs is a combination of its own (its count, build time and memory are
on the budget sheet: `materials-ground.md` M17). *Check:* the kit list's material column: the zone's distinct material
count is in the art bible §5 and stays inside the SetPass budget.

**P7. Mind the transparent overdraw of foliage and water.** Cards are alpha-tested (cutout), never alpha-blended;
water and wet layers are opaque where they can be (`foliage-water.md` W3). Check the Rendering Debugger's overdraw
view on the densest foliage screen. The research's line is overdraw ≈ 2× average, 6× peak, shared with effects (the
technical-art skill's `budgets.md` §5 carries it). *Check:* an overdraw capture in the zone's validation folder.

## The display bundles (environment content)

| Setting | Low | Default |
|---|---|---|
| Dressing pieces (authored, random doodads, scatter, decals) | all | all |
| Grass and crop card density | 100% | 100% |
| Scatter and foliage shadows | the layer's material or its `ShadowDLP` | the same |
| Small-prop shadows (< 1 m) | off (P2: small dressing casts none) | off |
| LOD | LOD0 | LOD0 |
| Decals | PoE2's ground decal manager (the technical-art skill's `decals.md` §11) | the same |
| Parallax rubble | as technical art builds it (the technical-art skill's `decals.md`) | the same |

What the two bundles do move is technical art's options (the upscaler and render scale, the shadow atlas's size, the
GI: `screenspace_effects` 1 on Low, 2 on Default; the technical-art skill's `quality-tiers.md` §1), never the art.
Where an older zone document has notes per tier, read them per bundle: Low and Default.

Technical art's option table is binding. On parallax rubble, PoE2 found the height-only contact fade gives "90% ...
for 10% of the cost" of parallax with the fade (Alexander Sannikov, GGG's lead engine programmer, ExileCon 2026;
`dressing.md` D1 carries the evidence). It is evidence for which form of rubble is worth its cost on each bundle; that
choice is technical art's (`Docs/Studio/tech/technique_sheet_exilecon_2026.md`, row 3).
