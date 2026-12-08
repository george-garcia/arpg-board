# Recipe: walk-over clutter reference

**For:** small floor debris (bricks, pipe, plank, rope, bones, silt) to model as clutter meshes or use as decals: a
top-down sheet to model from, and the same pieces from the game camera to check that they read. Reference only.
**Status:** tested 25 Oct 2026: the top-down sheet works in one round; the game-camera view needs round 2's camera
example and still stalls (`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.4). The recipe comes from the
image-generation research.

## Inputs and prompts

**A. Top-down sheet** (square). Image 1 = `palette_value_project` or `materials_project` (concept art, "copy no
object").

```
Use case: stylized-concept (walk-over clutter reference for modelling, reference only).
Primary request: ONE square reference sheet, top-down orthographic view straight down, of 9 separate pieces of small
walk-over floor debris for <place>, in a 3 x 3 grid, each isolated with wide gaps and no overlap: 1 …, 2 …, … 9 ….
Real-world scale: the largest piece (<x>) is <n> cm long; a brick is 22 cm.
Background: plain flat neutral mid-grey, seamless. Lighting: flat even light, no cast shadows, no highlights.
Materials as in Image 1: <materials>. Muted, dark values. No text, no labels, no numbers.
```

**B. Game-camera view** (square). Image 1 = the approved top-down sheet (`subject_project`: "keep each piece's design,
part count, materials and colours; do not redesign"); **Image 2 = a game-camera greybox capture**
(`camera_angle_project`: "camera angle only; copy nothing else"). Say what the tilt does: "every piece is now
foreshortened: flat pieces look shorter top-to-bottom; the sides and thickness of the bricks, pipe and plank show; the
floor recedes towards the top"; "faint contact shadows falling down-right".

## Size

1254x1254 each.

## Post-processing

`post.py split <sheet> <dir> --bg auto` → one crop per piece, for Blender reference or for `post.py mask2alpha` and
decal use.

## How to judge

- **Isolation:** 9 pieces, none touching, wide gaps (the split finds 9).
- **Scale:** relative sizes match the stated ones (a brick 22 cm against a plank 60 cm).
- **Flat light** on the top-down sheet: no cast shadows or hot highlights that would be baked into a texture.
- **Game view:** really tilted (foreshortening, sides visible), the same pieces as the top-down sheet (designs, counts,
  colours), in the same grid order.
- **Readability at game scale:** downsample to ~64 px per piece: each still reads as what it is (from the research).
- **Values** sit below the characters' (clutter must not out-shine gameplay): dark, muted (from the research).
- **No copying.**

## Failures and fixes

- The game view asked for in words ("57°", the camera then) came back identical to the top-down sheet (round 1) → add
  the game-camera capture and the foreshortening words (round 2: tilted).
- Items touch, or lighting is baked → "evenly spaced, no overlap", "no cast shadow" (from the research).

## Test (25 Oct 2026, culvert debris): stalled at 7.1

- Top-down: r1 nine isolated pieces, flat light, but small pieces 3–4x too large (cup, finger bones, rivets) and bright
  bones; r2 with **every size as a fraction of a brick** ("10 cm, half a brick"): better (cup 2.5x, bones 1.5x), but
  the plank shrank to 44 cm and the rivets stayed 3x. Bones and tin still bright (L* p95 ~60).
- Game view: r1 "57°" alone came back top-down; r2 with the camera capture: tilted (made from the r1 sheet); r3 from
  the r2 sheet: the same pieces, hardly any foreshortening.
- Judge: r1 **7.0**, r2 **7.1** (a stall; three rounds of the game view).
- Rules from this: sizes as multiples of one reference object, checked per piece; ask for dark stained bones and dull
  tin by name. **For the game-camera read, render the modelled pieces from the game camera in Blender or Unity
  instead**: an edit that keeps the designs barely tilts, one that tilts redraws the designs. That last rule is our
  reasoning from the stall, not a tested route.
