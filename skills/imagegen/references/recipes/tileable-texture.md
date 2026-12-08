# Recipe: tileable texture (albedo → seamless → PBR maps → Unity)

**For:** a material's albedo (brick, flags, iron, plaster) that tiles, with height, normal and mask maps, judged on a
3x3 tile and from the game camera. Can ship.
**Status:** tested 25 Oct 2026: works with **local** seam repair (quilting); the model cannot repair its own seams
(`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.5). The recipe comes from the image-generation research and
from Scenario's texture guidance (albedo first, preview the tiling on a mesh, then the maps). Earlier Codex textures
made for the zones in October 2026 used the same flat orthographic prompt.

## Inputs

None, or one board image as `palette_value_project` (palette only).

## Prompt structure

```
Use case: tileable texture (game material albedo).
Primary request: ONE square image of a seamless tileable texture: a straight-on orthographic photograph of <material>,
covering exactly a <2 m x 2 m> area: <unit size, e.g. bricks about 22 cm long and 7 cm tall, so about 9 across and
26 courses>.
Lighting: flat, diffuse, overcast, even across the whole image; no cast shadows, no specular highlights, no vignette,
no perspective, no horizon.
Surface: uniform detail density edge to edge, no focal feature, no single standout <unit>; <wear spread evenly>.
Values: mid-dark, low contrast (this is an albedo).
Seamless: the left edge continues into the right edge and the top into the bottom.
No text, no logos, no border.
```

- Name the area and one known unit size (the texel scale); from the research.
- **Patterns:** a bond named in one word ("English bond") came back as running bond; described course by course with
  counts it came out right (rounds 1 and 2).

## Size

1254x1254 out (square). 2048 needs the API or an upscale.

## Post-processing (`postprocess.md` §1–3)

1. `post.py quilt <albedo> <seamless> --overlap 0.12 --size 1024` (seam repair; the real area shrinks by ~12%).
2. `check.py tile <seamless> <prefix>`: seam_score ≤ 1.1; look at `_offset.png` at full size. (The general checklist,
   `quality.md` row 6, and `postprocess.md` §1 ask ≤ 1.0. The two bars were written at different times and have not
   been reconciled; the test's quilted textures scored 0.87 and 0.96, under both.)
3. Optional `post.py delight` if a lighting gradient shows.
4. `derive_maps.py <seamless> <prefix> kind=<brick|floor|iron|wood> size=1024`.
5. **Unity check:** a test material on a wall and a 3x3 board, rendered from the game camera and straight on under
   two light angles, as the Culverts test did (`B_recipe_tests.md` §2.5). Use technical art's material template where one exists for the surface, plain URP Lit otherwise.
   Test assets go in `Assets/_to_delete/` (git-ignored) until the texture is judged fit to ship.

## How to judge

- **Tiling:** no seam line in the 3x3 or the offset view; seam_score ≤ 1.1; no standout feature that repeats in a grid.
- **Flat light:** no shadow direction or hot spot; in Unity the relief follows the light from both angles.
- **Scale:** the units read at the stated size (bricks ≈ 22 cm against the 1.8 m figure from the game camera).
- **Albedo values:** mid-dark, low contrast, inside the material's band (`consistency.md` §4).
- **Maps:** the normal map's relief matches the albedo (mortar recessed, faces raised); no seams in any map.
- **Look:** the material the brief asked for (pattern, colour, wear).

## Failures and fixes

- **Seam:** always, from the model (measured 1.47 and 2.07) → quilt. Don't ask the model to repaint the seam: it moves
  the courses (1.43 after), and compositing its repair ghosts.
- Perspective or a horizon → "orthographic, camera perpendicular" (from the research).
- Contrast too high → ask lower, clamp after (from the research).
- Baked highlights → de-light, or "overcast" (from the research).

## Test (25 Oct 2026, culvert brick): 2 rounds, 7.6

- r1 **6.0**: running bond (English bond asked), bricks 1.5x too large, seam 1.47 raw; local quilting 0.87 (the
  model's own seam repair 1.43, and compositing it ghosted); the maps inverted (mortar high and unoccluded) because
  `derive_maps.py kind=brick` reads saturation; in Unity the relief barely changed with the light.
- r2 **7.6**: English bond spelled out course by course ("one whole course of stretchers, then one of headers…, 24
  courses") came out right; "mortar only a little lighter" removed the bright grid; `derive_maps.py mortar=light
  strength=10` made the joints low and dark, and the relief follows the light in Unity; seam 0.96 after quilting.
- Left: the quilt cut breaks the bond's phase once per tile at the horizontal wrap (two stretcher-like courses stack,
  a pattern fault the seam score can't see); the joint mask misses ~8–10% of dark noisy bricks; bricks still ~1.15x
  (map the tile at ~1.75 m).
- Rules from this: describe a bond course by course with counts; check the bond across the wrap by eye in
  `_offset.png`; set the material's tiling from the measured unit size, not the prompt's area.
