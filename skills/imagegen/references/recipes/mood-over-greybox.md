# Recipe: mood image over a greybox capture

**For:** look development. A level-design capture is repainted as a finished frame of the zone, so that the look can
be agreed before anything is built. Environment art uses it for materials and dressing, lighting for the light.
Reference only; never shipped.
**Status:** tested 25 Oct 2026, works (`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.1). The method comes
from the image-generation research and OpenAI's prompting guide.

## Inputs (≤ 5)

1. **Image 1 = `camera_layout`**: a greybox capture from the game camera, with the 1.8 m figure, **cropped to 3:2 and
   resized to 1536x1024** first (that size comes back exact, `capabilities.md` §3). The game camera is PoE2's: yaw
   45°, pitch 48.717°, 30° field of view, 20.1 m from a look-at 1 m up with a 1.39 m lead-in (`IsometricCamera` in
   `Assets/Game/Presentation/Camera/`; the client's numbers are in `Docs/Reference/PoE2/rendering.md`, "The camera").
   Captures taken at the 57° camera before 17 Nov 2026 are records, not inputs. Blender greybox shots (flat colours,
   soft shadows) work.
2. **Image 2 = `palette_value_project`**: the zone's concept art or an on-look mood (cropped: no black surround, no
   text).
3. Optional **Image 3 = `quality_lighting_<game>_screenshot`**: one other-game screenshot, HUD cropped
   (`consistency.md` §3).

## Prompt structure

```
Use case: stylized-concept (mood image over a greybox, reference only).
Input images: Image 1 = the greybox capture …: it fixes the camera, framing, horizon and every block's position, size
and silhouette; keep them exactly. Image 2 = … palette, value range and materials only. Image 3 = a quality and
lighting reference only: copy its lighting model and density of surface detail, never any object, layout or prop.
Primary request: repaint Image 1 as a finished in-game frame of <the place>, same image size and aspect (1536x1024).
What each block is: <block by position and colour> = <what it becomes>; … the orange capsule = the player (same size
and position); the red capsules = <monsters>, same sizes and positions.
{{STYLE}}
Constraints: same camera angle, same horizon, same block positions and sizes, same figure positions and heights; the
walk keeps its width; no new walls or objects on the walk; no UI, text or logos.
```

- **Name every block by its position and colour** ("the tall dark block at top-left = a vaulted brick wall"). The model
  keeps blocks it is told about (in the test, all blocks were kept).
- Say "a finished in-game frame", never "concept art" (rule 2).

## Size and settings

1536x1024 in, 1536x1024 out. No transparency.

## Post-processing

None. An on-look mood is kept with the zone's look-development files and added to the board (`consistency.md` §5).

## How to judge

- **Framing:** `check.py framing <capture> <mood> <prefix>`. In `_edges.png` the capture's block edges (red) lie on the
  mood's walls, kerbs and walk edges; figures within about their own width of their place. edge_agreement ≥ 0.6.
- **Layout kept:** no block merged, dropped or added; the walk keeps its width; nothing new stands on the walk.
- **It reads as our game:** a real-time game frame, not a painting; the player and monsters readable against the floor.
- **Look:** on the zone's style (materials, light sources, palette); `check.py value --board`: L* p50 within ±6 of the
  board.
- **No copying:** nothing from the other-game screenshot (no prop, no layout); `check.py similar` > 10 to every input.
- **Buildable:** every light source and material could exist in URP (no light from nowhere).

## Failures and fixes

Fixes without a test note come from the image-generation research, not from our own runs.

- The camera drifts or re-frames → tighten the invariants, shrink the change, retry the same input.
- Blocks merged or dropped → describe each block by position.
- The capsules become extra characters or move → name each figure and say "same size and position" (in the test they
  were kept, one shifted by about half its width).
- Something from the screenshot appears → drop that reference.

## Test (25 Oct 2026, Waterlogged Culverts, greybox shot_06): works in 2 rounds

- r1 **7.4**: edge agreement 0.65; layout kept, but the wall mass's flat top became a vertical arched face, the
  figures were dark on a glittering floor, and warm reflections had no source.
- r2 **8.5** (pass): block orientations spelled out ("its flat top, seen from above, stays a flat capped top; only its
  front face carries the arch"); the player "the most readable figure, lighter cloak, cool rim light"; monsters
  "duller with clear limbs"; a **named light rig** (cold shafts from a grate off-frame top right; warm light only from
  named candles, each with its pool under it); "damp, not flooded"; "still water, no surf". Edge agreement 0.76.
- Left for a round 3: highlights 14 L* under the board (too few warm points), monsters close to the floor's value,
  two candles placed on the walk's kerb.
- Rules from this: **say each block's orientation, not only what it is; name every light source; say which figure must
  read first.**
