# Recipe: decal atlas (grime, streaks, stains)

**For:** flat surface decals (water streaks, tide marks, grime, rust runs, silt fans, spatters, wet patches) packed in
one atlas with alpha. Can ship.
**Status:** tested 25 Oct 2026: **greyscale masks** work (round 2); colour cut-outs with real alpha read as lumpy
objects, not stains (round 1) (`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.6). The recipe comes from the
image-generation research; the decals made for the zones on 22 Oct 2026 were greyscale masks too.

## Route: greyscale masks (the default)

No inputs. Square sheet.

```
Use case: stylized-concept (decal mask sheet for a game: greyscale masks that become decal alpha).
Primary request: ONE square sheet of <N ≤ 8> separate greyscale decal masks on a pure black background, laid out in a
4 x 2 grid with wide black gaps, each fully inside its cell. White = full decal strength, black = none, soft greys
between. Flat, two-dimensional stains seen straight on: no relief, no lighting, no shading, no 3D form.
1 <shape and how it fades>; 2 …
Edges: soft, natural, fading to black; organic shapes, no hard outlines. Pure black background (#000000) everywhere
outside the masks. No colour, no text, no numbers, no frames.
```

- "Flat, two-dimensional … no relief, no shading, no 3D form" is what turns objects into stains (seen in the test).
- Colour comes from the decal material (a tint per decal, or a flat colour in `mask2alpha --color`), so one mask serves
  several surfaces.

## Alternative: colour with real alpha

`--transparent` and "transparent background, soft edges, no drop shadow". Real alpha, no fringe, but the stains came
out as thick 3D clumps with dark outlines (round 1). Use it only for decals that are objects (a leaf, a paper).

## Size

1254x1254; ~280 px per decal in a 4x2 grid. For larger decals, fewer per sheet.

## Post-processing

1. `post.py mask2alpha <sheet> <rgba> [--color #rrggbb]`.
2. `post.py split <rgba> <dir> --bg alpha` (8 of 8 split cleanly in the test).
3. `post.py atlas <atlas.png> <dir>/piece_*.png --size 1024|2048` → the atlas and a JSON of UV rects.
4. `post.py alphafix` if it was a colour cut-out.

## How to judge

- **Flat stains:** no relief, shading, outlines or 3D form; they would lie flat on a wall or floor.
- **Soft alpha:** edges fade; no hard cut, halo or fringe on black, white, grey and green (`check.py alpha` previews),
  at full and 1/4 size; no painted checkerboard.
- **Isolation:** each decal fully inside its cell; none touching (the split count equals the asked count).
- **Variety and fit:** each asked type is present and recognisable as what it is; shapes suit their use (streaks run
  down, tide marks are horizontal bands).
- **In context:** on the target surface from the game camera, the decal's value sits close to the surface's (grime
  darkens, it doesn't glow). From the research.

## Failures and fixes

- Stains look like objects → the mask route.
- Decals touch → wider gaps, fewer per sheet; cut by connected components (from the research).
- Fringe → real alpha or masks, never a painted background.

## Test (25 Oct 2026, culvert decals): works in 2 rounds (8.2)

- Colour cut-outs with real alpha (the first try) read as lumpy objects, so the masks route was judged.
- r1 **7.4**: faint alpha (p90 0.58); #2 not branching; #6 veined like lightning; #7 spots too big; the atlas at 81%
  scale with 4 px gaps.
- r2 **8.2** (pass): "LONG … one trunk splitting into two or three branches", "a soft smooth fan … no veins", "many
  SMALL spots (1–3% of the cell)", "each core solid bright white"; `mask2alpha --stretch` (p90 0.73, p99 0.99); the
  atlas repacked at 96% with 12 px padding.
- Fixed after the judge: `mask2alpha` without a colour now writes white RGB (the mask in RGB would give dark fringes
  under a tint).
- Left: no in-context capture on the brick from the game camera (take one before a decal ships); a shared bubbly
  micro-texture inside several masks.
