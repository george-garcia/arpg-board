# <Zone>: material set board

The zone's named material set (M1), built before the tiles and judged in the zone (M2). The board image is
`lookdev/material_set_board.png`; this file is its key. Build the board with
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/material_board.py` (Blender; to be moved into the game repo's Tools/):
each material on a 2.5 m tiled plane and a displaced 1 m slab, under the script's neutral sun, from the game camera,
beside the 1.8 m figure, plus a greyscale copy. That is a preview: the value column is read in the Unity showcase under
lighting's review rig (the skill's `references/boundaries.md` §2; the lighting skill's RG12).

| # | Material | Use (main floor / secondary ground / wall / rock / wood / metal / water edge) | Source (Megascans name, id and tier, K17; CC0 scan URL; Blender graph; generated: ledger row) | Texture set (sizes) | Texel density (px/m) | Variants (wet, dry, worn, mossy, burnt…) | Wet graphs (Puddles, WetBlend: M19) | Height range and curve (`Height_Center`, `Height_Steepness`: M18) | Value p5 / p50 / p95 (dry) | Value p50 wet | Recipe (`.amat`, its graphs: M17) |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Blends shown on the board (M3, M4)
| Pair | Blend (height window) | Where it happens in the zone |
|---|---|---|

## Checks
- [ ] One main floor per space, secondary grounds named (M3).
- [ ] Walkable floor materials sit above edge and blocker materials in value (V2) — numbers above.
- [ ] Every wet material darkens visibly when wet, by its own wet graphs or the frame's wetness target; dark albedos (p50 < ~50) flagged (M5, M19).
- [ ] Every texture's density within `references/metrics.md` §3; sizes within §5.
- [ ] Every generated, CC0 or Megascans source has its `Docs/Assets.md` row drafted (a Megascans one: id, tier, what
  changed; `references/kit.md` K17).
