---
name: material-art
description: Tiling environment materials for the PoE2-style ARPG (stone walls, carved stone, tile floors, statues, metal, wood), built as Houdini 22 Copernicus graphs driven through headless hython. Covers story and reference, the 16-bit height chain, per-stone masks, edges, carvings, detail at falling scales, the review pass, grime masks, albedo, roughness, normal and AO, and judging a material rendered beside its reference. Use when making, changing or judging a tiling material.
---

# Material art

A tiling material is built height first: the form of every stone, chip and crack is made in one 16-bit height
chain, and colour, grime and roughness are then derived from what happened to that height. The method is Stan
Brown's, who made Path of Exile 2's environment materials, translated from Substance Designer to Copernicus. The
graphs are built and cooked headless with hython (a `copnet`, maps written with `rop_image`) and judged rendered.

## What the craft covers

- Tiling environment materials: stone walls, carved stone, tile floors, statues, metal, wood.
- The reusable utilities the graphs share: per-stone outputs, per-stone mixing masks, slope blur, the detail layer,
  colour variation.
- The maps a material ships: height, normal, AO, albedo, roughness (and metallic), packed as its format says.
- Presenting a material and judging it against its reference.

It leaves the rest to others. Shaders, shader layers and the material model are technical art's: this craft fills
the slots a graph has and never writes one. Choosing a zone's material set, laying ground per corner and placing
materials in a zone are environment art's.

## Where facts and rules live

This skill holds technique only. It points at facts and rules and never restates them.

- **PoE2's material formats and graphs**: the game repository's `Docs/Reference/PoE2/rendering/04-materials.md` and
  `04b-node-library.md`. Read the graph of the material being matched before building: which maps it takes, what
  each channel holds, and which layers the shader adds on top.
- **PoE2's materials, measured**: the PoE2 materials reading under `Docs/Reference/PoE2/` in the game repository.
  Every target number (texture size, texel density, tile repeat, colour, gloss, height range, normal strength,
  compression) comes from there, never from this skill or from his tutorials.
- **The rules this work must meet**: the rule records of the area "materials", which every session of this role is
  given.

## The method, in order

His course's chapter order is the method. Each step's detail is in the reference named.

1. **Story questions and reference.** Before any node: who built it and with what technology, who lives there, what
   traffic, which dirt or stains and why, kept or abandoned. Tie the material to the place: reuse the level's own
   stones and the lore. Collect reference for the far read and the close read, in labelled sections (bricks, shapes,
   colour, detail). Study scans at full resolution. Pick base colours from scan albedo, never by eye.
2. **Resolution.** Build the graph resolution-independent: every size, radius and blur in relative units, never in
   pixels. Cook it at twice the size the material ships at and reduce it to the shipped size at the end, so fine
   detail and the maps derived from the height are anti-aliased rather than stepped. Judge and measure only at the
   shipped size, after compression: detail that exists only above it is lost. When the cook at twice the size is not
   possible (an image size cap), cook at the shipped size and measure there. The shipped size of each material is in
   the PoE2 materials reading.
3. **Utilities.** Build the per-stone outputs, the per-stone mixing mask, the slope blur and the detail-layer macro
   as subnets or HDAs before the material (`references/copernicus.md`).
4. **Height first, in a 16-bit chain from 0.5.** Start from a float or 16-bit constant at 0.5, so every step can add
   or subtract and nothing steps. Lay one closed stone outline, then the macro zones with whole-stone selections,
   then per-stone height and tilt (`references/height-chain.md` §1-4).
5. **Per-stone IDs and the per-stone mask.** Every stone gets an ID; every effect is shifted and masked per stone with
   a fresh seed; every mask gets a floor and a cap.
6. **Edges.** Wrap the edge noise around each stone, then slope blur Min over a bevel of the mask. Make two variants
   and mix them per stone. Age with a very low slope blur of the height by its blurred self (§5).
7. **Carvings.** Cut the recess first, then carve inside it. Carvings sit low, stop at the mortar and at chipped
   edges, and each gets its own chipping pass (§6).
8. **Detail at falling scales.** Nine thin layers from large to small, each shifted and masked per stone; put each
   on too strong, then dial it back once all are in (§7).
9. **The review pass.** A full pass with fresh eyes over the whole chain. This is where the quality comes from (§8).
10. **Finishing the height.** Re-crunch the edges the blurs softened, give colour features a whisper of height, then
   auto-level last and blur slightly. Nothing downstream reads the height before it is final (§9).
11. **Grime masks.** Crevice, break-up and dust masks from the final height, AO and curvature. They feed colour and
    roughness, never the height or the normal (`references/colour-and-grime.md` §1).
12. **Albedo.** A scan-picked base through colour variation driven by the height's own masks, a second
    height-independent component curbed per stone, story layers, and pixel-level variation (§2).
13. **Roughness.** A rough base, with dust, a little of the colour, and every story layer added; nothing pure black
    or white (§3).
14. **Normal and AO, presentation and judging.** Both straight from the height, every normal at one strength. Render
    on a displaced plane and a cylinder, coloured beside clay, then at the game's camera against the reference
    (`references/judging.md`).

## His principles

1. Height comes first; colour, grime and roughness are read off the finished height.
2. The height chain never passes through 8 bit, and starts from 0.5.
3. Keep every stone outline closed, so the per-stone IDs hold; outline anything pasted in.
4. Large-scale height is subtle: stones must not "pop out".
5. Many thin layers, large to small; tune the micro detail last.
6. Put each effect on too strong, then dial it back once everything is in.
7. Variance is the key: two or more variants of every effect, mixed per stone.
8. Shift every noise per stone, so no detail runs from one stone onto the next.
9. Every mask has a floor and a cap: no area dead smooth, none at full strength.
10. Blur non-uniformly, with a minimum softening everywhere.
11. Damage follows the stone: wrap the noise around each stone before carving its edges.
12. Rotate per-stone stamps only in 90° steps, so each keeps its distance to the edge.
13. Order is part of the look: fine noise goes upstream of the damage that should mark it; crisp cuts go after the
    blurs.
14. Set damage depth with Levels on the damaged copy, then blend Min (Max for recesses), not with opacity: it
    "has a better cutoff than just the opacity slider".
15. Blur crystal noise a little before warping or slope-blurring with it.
16. Take masks as late in the chain as possible, so they hug the warped edges.
17. Old carving is loose and soft but never melted.
18. Leave flat rest areas; remove busy detail where it shows "super obviously".
19. Balance melded, worn areas against a few edges "you could cut your finger on".
20. Judge low-value height in an exaggerated normal, and judge on lit geometry, far and close.
21. Colour has two components: one driven by the height, one independent of it but curbed per stone.
22. The albedo needs pixel-level variation; a flat block of one colour gives a fake away.
23. Every colour layer also goes into roughness; a colour feature gets a whisper of height.
24. "it's okay to have a rough material be rough."
25. A gradient or a growth layer only where the context explains it; keep focal carvings readable over it.
26. Check every transform's tiling; never scale a tiled pattern by a non-integer amount.
27. Bitmaps, scans and sculpts are fine inputs when good and fast; keep the final cutting in the graph.
28. Past a certain point, iterate in the game's context: "it may look great on a substance cube/sphere but terrible
    in-game".

## What the game's shader adds, so is never baked

A PoE2 material is a set of textures under a graph, and the graph can add layers of its own. Read the material's
graph in `04-materials.md` first, and leave out of the textures whatever a layer of it adds:

- **Dust** on up-facing surfaces, in occlusion and as noise can come from a dust layer of the shader. His dust node
  belongs in the texture only where the material's graph has no such layer.
- **Ground darkening**, a world-space gradient toward the floor, can come from a height-gradient layer on
  architecture. Never paint it into a tiling texture.
- **Light and mood**: no global light direction, vertical light gradient or scene colour cast in any map.
- **Relief for blending**: when the format packs a height for blending, not displacement, keep the full-detail
  height for the normal, and pack a remapped copy that still keeps the fine detail of the tops, not only a softened
  copy. Calibrate it to the reference's gradient as well as its range (`references/height-chain.md` §9).

What stays in the textures: the material's own story layers (sand, moss, drips) and the per-pixel variation.
Cavity darkening stays only where the reference has it: whether a gap or crack is dark or filled (sand-coloured,
say) is read from the reference material, never assumed.

## Portfolio and game

His renders are close-ups with displacement; the game sees a tiling texture from a high camera, compressed and
mipped. Where they disagree (relief amplitude, micro detail that dies in the mips), the measured PoE2 reading wins.
Which of his micro layers survive compression and mips is measured, never assumed.

## Which reference to read

| Need | Read |
|---|---|
| A Designer node or technique in Copernicus; the builds where no node exists | `references/copernicus.md` |
| The height chain step by step with his settings: base mask, zones, edges, carvings, the nine detail layers, the review pass, finishing; ornament and metal | `references/height-chain.md` |
| Grime masks, the albedo chain, story layers, roughness and metallic | `references/colour-and-grime.md` |
| Preview meshes, lights, clay, the game-camera render, what to look for | `references/judging.md` |
| Generated images as an input | `references/ai-input.md` |
| Where this craft comes from | `references/sources.md` |
