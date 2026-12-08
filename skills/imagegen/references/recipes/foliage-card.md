# Recipe: foliage cards

**For:** alpha cards for plants (reeds, sedge, weeds, ivy strands) to put on crossed quads or bent card meshes. Can
ship.
**Status:** tested 25 Oct 2026, works (`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.7). The recipe comes from
the image-generation research.

## Inputs

None, or one board image as `palette_value_project`.

## Prompt structure (`--transparent`)

```
Use case: background-extraction (foliage card sheet for a game, real transparent background).
Primary request: ONE landscape image (1536x1024) of <N ≤ 5> separate foliage cards in a single row with clear gaps:
<plant> that grows <where>: 1 <variant, height in m>, 2 …
View: orthographic side view, each clump cut off flat at its base, no ground, no water, no soil.
Lighting: flat diffuse light from above, neutral and identical on all; no cast shadows, no rim light.
Colour: <muted palette words>; no bright greens.
Transparent background (real alpha), clean thin stems, no fringe, no backdrop. No text, no labels.
```

- **All variants in one image**, so they share one light (from the research).
- "cut off flat at its base" gives a clean bottom edge for the card's pivot (seen in the test).

## Size

1536x1024 for a row of 5 (≈ 300 px per card). Taller single cards: 1024x1536.

## Post-processing

1. `post.py alphafix <in> <out> --opaque 0.9 --dilate 8`.
2. `post.py split <out> <dir> --bg alpha`; an atlas if several plants share a material (`post.py atlas`).
3. In Unity: alpha-test (cutout) with "Mip Maps Preserve Coverage"; normals from the card mesh (spherical or bent),
   not from the painted image; the scene's light does the shading (from the research). The foliage material and its
   import settings are technical art's.

## How to judge

- **Isolation and base:** each card separate, a clean flat base, nothing cut off at the top.
- **Neutral, matching light** on every card; no cast shadow or rim light.
- **Alpha:** real; thin stems survive; no fringe on black, white, grey or green; stems still present at 1/4 size.
- **Silhouette:** each reads as the plant from the play camera's 48.7° (a clear, varied outline, not a blob).
- **Colour:** the asked muted palette; values below the characters'.
- **Variety:** the asked variants differ in height and shape.

## Failures and fixes

- Different light per card → generate them together (from the research).
- Thin stems lost → real alpha, not a key (from the research).
- Leaves crossing between cards → wider gaps; fewer per row.

## Test (25 Oct 2026, culvert reeds and sedge): works in 2 rounds (8.1)

- r1 **7.4**: neighbouring cards overlapped; seed heads on two cards (one asked); plumes on the plain reeds; L* p50
  37.7, as bright as the characters.
- r2 **8.1** (pass): "WIDE empty gaps; no leaf of one card may cross into another's space"; seed heads named on one
  card and refused on the others; "fewer and slightly broader blades"; `post.py gain 0.85` (L* p50 28.8).
- Fixed after the judge: `post.py split` now keeps only each piece's own alpha region (no neighbour slivers) and
  orders pieces left to right by rows; `alphafix` fills all transparent colour, not just 8 px.
- Left: heights run 10–25% tall (rescale on the card mesh).
