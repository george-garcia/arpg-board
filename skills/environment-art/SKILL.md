---
name: environment-art
description: Environment art for the dark, gritty PoE2-style ARPG under a fixed game camera. Covers zone logic and look development, the kit and its form sources, the material set and per-corner ground, wetness, decals, dressing in PoE2's layers, foliage and water, floor readability by value, and budgets. Use when making or changing a zone's look, kit, materials or dressing, or judging a dressed zone.
---

# Environment art

Environment art makes a zone **look like a place where something happened**: dark, gritty and believable, without
ever costing the player a read of where to walk or what is attacking. Path of Exile 2 is the model, followed as
closely as its sources allow; Diablo IV is the second reference. The game is a PoE2-style 3D action RPG in Unity 6
(URP), seen from one fixed game camera, and its zones are generated on PoE2's 2.5 m tile grid.

## What the craft covers

- Zone logic and look development: what happened here, the hook, reference, mood images, concept sheets, the target
  image, the in-engine showcase. Images are made with the image generation skill, which this role is given alongside
  this one.
- The kit: PoE2's tiles on the 2.5 m grid, families and their states, transitions, theme layers, camera-side
  variants, form, form sources and the conform step, hulls, light sockets, what fades.
- The zone's material set and its recipes on PoE2's material model; the ground laid per corner; wetness, puddles and
  wear; decal atlases; trims.
- Set dressing and storytelling in PoE2's layers and kinds, placed by the zone generator; debris, clutter, mounds,
  carcasses and blood; edges.
- Foliage and water assets.
- Readability: the walkable floor by value, reserved colour, the camera side.
- Budgets for its own content, and judging a dressed zone.

It does not cover the layout, light or shaders. Walk rectangles, sockets, the graph and collision on walkable space
are level design's. Lights, fog, haze and grade are lighting's: this craft names light sockets by lighting's kinds,
judges its work under lighting's review rig and builds the visible causes lighting asks for. Shaders, graphs,
renderer features, validators and budgets are technical art's: this craft writes recipes over its graphs and states
what the look needs that doesn't exist. A zone's story, how dark a zone is, the target image, anything project-wide
in the look and anything players will feel are the game's director's calls (`references/boundaries.md`).

Game facts live in the game repository's pages, and this skill points at them: the game's art rules in
`Docs/ArtStandards.md` (§1 maps, §2 environment art EA1–EA29, each a summary of a rule whose full text is here, §3
lighting), asset licences and records in `Docs/Assets.md`, folders in `Docs/Project.md` and `Docs/Content.md`,
PoE2's readings in `Docs/Reference/PoE2/`, the rendering design in `Docs/Studio/tech/rendering_design.md`, and the
research in `Docs/Studio/research/environment-art/`. Rule ids such as Z1, L6, M16, K15, FS6, S8, D7, E2, F5, W1, V4,
P4, H1 and A4 are this skill's own labels; each is defined in the reference named in the table at the end.

## Core principles

The full list of easily forgotten rules, one entry each, is `references/key-rules.md`. The heart of it:

1. **Story before any image.** Write what happened here; take one hook from a real photo; give every kind of decay a
   cause. The story is the brief's and the director's: what the brief doesn't answer is asked, never invented
   (Z1–Z5).
2. **The game first.** Level design's grey tiles, walk rectangles and sockets are authoritative: art replaces their
   look and never moves them (H1–H4).
3. **The floor reads by value.** Walkable floor lighter than edges and background, in greyscale, in motion; darkness
   from light, not dark paint; lit surfaces and candle flames under the characters, points of interest above them,
   nothing at the effects; saturated red only for blood and telegraphs (V2–V8).
4. **Judged under lighting's review rig, at the game camera.** Never under a light of your own (the lighting skill's
   RG12). Sockets are named by lighting's kinds (K15).
5. **One named material set per zone**, 5–8 base materials, built before the tiles; one main floor per space; never
   a seam on a tile edge (M1–M3).
6. **Ground as PoE2 lays it**: ground types per corner of the 2.5 m grid, at most four materials a cell, blended by
   height through the zone's own corner mask atlas; a ground type's looks are weighted variants (M4, M16).
7. **A material is a recipe**, PoE2's `.mat`: a base graph and tweak graphs, textures in PoE2's slots; the wet look is
   the material's own wet graphs and the frame's wetness target (M7, M17–M19).
8. **The kit is PoE2's tiles**: 3 x 3 the standard and 1 x 1 the second grain, whole-tile runs, no filler pieces;
   every family whole, partly collapsed and collapsed, with ends, corners and breaches; camera-facing walls low
   (K1–K5, E2).
9. **Every piece names its form source, then goes through the one conform step**: generators for the grid,
   image-to-3D for one-off and organic pieces, scans as raw material, SDF for joins and damage; never a shape by eye,
   and nothing placed as it comes (K11, FS1–FS6).
10. **Clean kit pieces.** Grime, moss and waterlines come from shader layers, decals and foliage (M10).
11. **Dress in PoE2's layers and kinds, which the generator places**, with PoE2's numbers applied as its client
    applies them. Every family ships its builds, drawn by weight alone (S2, S8, S12–S13, D7–D8).
12. **Clusters where the story puts them**: hero, secondaries, fillers; dense at walls and the far side, the walk core
    bare. The floor tells the story in quantity (S3–S7).
13. **Only a footprint blocks.** Debris, scatter and mounds carry none; hulls follow a piece's class by height (D10,
    K19–K20).
14. **Nothing fades but a roof section**, a tall object with PoE2's roof-fade keys and the rare see-through material;
    the camera side's fix is a low variant (K22).
15. **Budgets at min spec.** Small dressing casts no shadow; repeated pieces are instanced; one LOD and one dressing
    density on both display bundles (P1–P5).
16. **PoE2's numbers, rules, formats and methods may be copied; its assets never.** No mesh, texture, decal or
    material file of PoE2's is copied, traced or given to the image model (`references/sources.md`).
17. **Never learn from the game's older maps or kits.** These rules replaced every earlier art rule
    (`references/rules-evidence.md`).

## How to approach a piece of work

Full steps, inputs and what the finished work consists of: `references/workflow.md`. In short:

1. **Kickoff.** Zone logic, the hook and decay causes from the zone's brief; the story questions the brief leaves
   open settled by the director before any image (Z1–Z7).
2. **Grey kit and look development**, while the layout is being made: the grey kit with real dimensions; real-photo
   reference; the material set board; mood images; concept sheets per family over blockout renders, each with a
   breakdown sheet naming every part's form source; the palette and value strip (L1–L10, M1–M2, V1).
3. **Presentable**, once the layout is settled: the material set locked; ground types per corner and the wear and
   wet mask; whole states and transitions; a first dressing and decal pass on two seeds under the review rig; the
   **target image locked**; the **in-engine showcase** (L6–L7). Mass production starts only after the showcase
   reads.
4. **Shippable.** Every piece and state built through the conform step to its budget, validators clean; seeded
   dressing on every greybox seed; joins and seams; foliage and water; captures and validation.
5. **Polish.** An independent judge to 8 or more; before and after pairs; the technical check.

Start from `templates/art_bible.md`, `templates/kit.md`, `templates/kit_breakdown_sheet.md` and
`templates/material_set_board.md`; check the work with `templates/review_checklist.md`.

The game camera is PoE2's: yaw 45°, pitch 48.717°, 30° field of view (`references/metrics.md` §1). Every piece,
material and capture is judged from it, beside the 1.8 m figure.

## How to judge the result

A dressed zone is good when (`references/review.md`):

- every gameplay check still passes on every dressed seed: the walk, no collider on walkable space, camera-side
  occlusion no worse than the greybox (A1–A3);
- the floor's median value is at least 10% above its edges' in every capture, under the review rig (A4);
- every piece passes technical art's validators and budgets are met at min-spec settings (A5, A6);
- every shipped generated, CC0 or library-derived file has its record, every piece stands beside its concept at the
  game camera inside its budgets, and no source texture is left (A7–A10);
- broken states stay within 25% and every family's builds are inside its class's count (A11);
- an independent judge, working only from the captures and the numbers, scores it 8 or more out of 10 on the rubric:
  readability and gameplay intact (3), materials and surfaces (3), composition and story (2), form and kit (2).

Any failed hard check caps the score at 6. A pairwise comparison is judged in both orders; when the order decides,
it is inconclusive. Environment art also checks a layout for what the art needs, and a lit zone for whether the light
kept the art's intent (`references/review.md` §3).

## Which reference to read for what

| For | Read |
|---|---|
| The easily forgotten rules, one entry each | `references/key-rules.md` |
| Whose decision is whose; the rules at the meeting points with level design (H rules), lighting and technical art | `references/boundaries.md` |
| Inputs, the order of work, what the finished work consists of, pieces the director passed, scope | `references/workflow.md` |
| The camera, pixels per metre, texel density, the module grid, budgets per class | `references/metrics.md` |
| Zone logic, hook, reference, concepts, the target image, the showcase (Z and L rules) | `references/lookdev.md` |
| The material set, recipes and PoE2's texture slots, ground and its keys, the corner atlas, wetness, puddles, worn grass, decal atlases, trims (M rules) | `references/materials-ground.md` |
| Modules, sockets, states, transitions, theme layers, rotation, form, triangles, parts, LODs; light sockets as mounts (K15); starting material from the Megascans index (K17); pieces the director passed (K18); PoE2's grid and kinds (K21); hulls (K19–K20); fades, roof sections and the see-through cut (K22) | `references/kit.md` |
| Where a piece's shape comes from (generators, image-to-3D, scans as raw material, SDF), the conform step, the generator library, a prop family's builds (FS rules) | `references/form-sources.md` |
| Order of work in dressing, PoE2's placement layers and their numbers, clusters, story, debris, clutter, density, mounds, footprints, edges, carcasses, blood (S, D and E rules) | `references/dressing.md` |
| The foliage library, crops, grass, wind, trees; water, puddles, specular (F and W rules) | `references/foliage-water.md` |
| Value, walkable against not, clutter contrast, reserved colour, the ladder of light sources (V rules) | `references/readability.md` |
| Budgets at min spec, batching, instancing, shadows, the display bundles, profiling (P rules) | `references/performance.md` |
| What to copy from the Riverbank, the Farmlands, the Village, the underground zones and PoE2 1.0's Act 5 | `references/reference-zones.md` |
| The judge's rubric, the hard checks (A checks), checking a layout and a lit zone, pairwise judging | `references/review.md` |
| The evidence behind each of the game's environment-art rules, and the earlier rules the evidence replaced or contradicted | `references/rules-evidence.md` |
| The craft's scripts: what each does and which rule it serves | `references/tools.md` |
| The outside sources, and what may be taken from PoE2's files | `references/sources.md` |

PoE2's own evidence sits inside the topic files: "Evidence from PoE2's files", "Evidence from PoE2's client" and
"Evidence from PoE2's engine" in `dressing.md`, `materials-ground.md`, `kit.md` and `foliage-water.md`, and
"Evidence from PoE2 1.0's Act 5" in `readability.md`, `dressing.md` and `foliage-water.md`.
