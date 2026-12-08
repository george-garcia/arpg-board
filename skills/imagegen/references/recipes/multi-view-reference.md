# Recipe: multi-view reference of one hero prop

**Its job has changed** (`prompt-rules.md`, "The multi-view sheet's job"). Blocking a piece out by eye from these
views, one script per piece, is retired, bar a rare simple prop. A one-off piece's views are now **image-to-3D
input**: `image-to-3d-input.md` (front, left, back, right; no top; no figure). What stays here is the **check**: steps
4–5's renders from the views' cameras and `check.py silhouette`, now run on the conformed mesh of any piece, and the
lessons below (counts, part proportions, the game view's camera).

**For:** modelling a simple hero prop in Blender: front, side, top and the game view, consistent enough to block out
from, then checked by rendering the blockout's silhouettes from the same cameras. Reference only.
**Status:** tested 25 Oct 2026. Counts and the game view were fixed in two rounds (the part count in the front view;
the game view, then at 57°), but as a modelling reference it stalled at 6.8
(`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.3). The recipe comes from the image-generation research and
from Scenario's turnaround guidance (front first, then each view from it; grid sheets).

## Steps

1. **Front elevation alone** (square, 1254x1254). Image 1 = `materials_project` (concept art, "copy no object").
   "orthographic front elevation, no perspective, centred with margin, plain neutral mid-grey seamless background,
   even overcast light, no cast shadow", real sizes in metres, and **every count spelled out** ("EXACTLY SIX straight
   spokes, 60 degrees apart, at 12, 2, 4, 6, 8 and 10 o'clock"; "exactly four corner bolts"). **Settle it** (count
   every part) before going on.
2. **Each other view as its own call**, Image 1 = the approved front (`subject_front_approved`):
   - side: "the SAME object … orthographic SIDE elevation from the right; rotate the camera only; do not redesign",
     then **list what the view shows from left to right** (plate edge-on, housing, stem, wheel edge-on) and "same
     scale: the wheel's edge-on height equals its diameter in Image 1";
   - top: Image 2 = the approved side; list what shows from bottom (wall) to top; "depths match Image 2";
   - game view: Image 2 = a game-camera capture as `camera_angle_project` ("camera angle only, copy nothing else") and
     **what the tilt makes visible** ("the floor fills most of the image; the wheel's circle is a strongly squashed
     ellipse; the tops of the housing and plate are visible"), plus a 1.8 m figure.
3. Optional: one 2x2 sheet (front, side, top, three-quarter) from the approved front in a single call: more
   self-consistent within the sheet, smaller per view (~600 px). Generate both and keep the better (in the test both
   were usable).
4. Block out in Blender (`postprocess.md` §6): scale from one known size, **trust the front where views disagree**.
5. Render the blockout's silhouettes (`Tools/imagegen/blender_views.py`) and compare (`check.py silhouette`).

## Size

1254x1254 per view (squares); the game view 1536x1024. 2048 sheets need the API.

## How to judge

- **Part counts** match the brief in every view where they show (spokes, bolts, plates).
- **Proportions agree across views:** height in front = height in side (±5%); width in front = width in top (±5%);
  depth in side = depth in top (±7%) (measure the silhouette bounding boxes).
- **Orthographic** views show no perspective (parallel edges stay parallel; no visible top face in a front view).
- **Game view:** the camera really looks down ~49° (the play camera's 48.7°; the floor dominant, the circle a
  squashed ellipse, tops visible); the figure gives the stated scale.
- **Blockout fit:** silhouette IoU ≥ 0.7 per view, aspect within 5%; the overlay shows no missing part.
- **Look:** materials and wear as the brief; nothing recognisable from another game.

## Failures and fixes (seen in the test unless marked)

- **Wrong count** ("six spokes" → five): spell the count out with positions; count every output.
- **The angle in words ignored** ("57°" on 25 Oct 2026 came back as the top-down sheet, or at eye level) → a camera
  example image plus what the tilt shows.
- **Views disagree on a part's size** (the plate: 0.73 m wide in front, ~0.88 m in top, taller in side) → trust the
  front; or regenerate the disagreeing view with the measured size in metres.
- Perspective sneaks into an orthographic view (the top view showed a little rim thickness) → "camera perpendicular,
  no perspective"; or model from front and side only (the second fix is from the research, untested).

## Test (25 Oct 2026, the culvert valve wheel): stalled at 6.8

- Front: r1 five spokes (fail); r2 six (the counting rule fixed it); r3 with the plate and housing sizes as fractions
  of the wheel: the plate stayed ~0.51 of the wheel's width (asked 0.64); r4, the structural change, painted over a
  shaded blockout render as a geometry guide with the approved front as the materials image: the model followed the
  approved front's proportions and ignored the guide.
- Side, top, 2x2 sheet: consistent heights (1.1%). The first top view was really three-quarter (front faces visible);
  asked again for a true plan (r2) it is a plan, but 16% shallower than the side view.
- Game view: r1 eye level (fail); r2 with a camera capture and "what the tilt shows": steep, six spokes, but on a
  different wall facing from the blockout's camera.
- Blockout (Blender): silhouette IoU front 0.83, side 0.81, top 0.71–0.80; the overlays found the plate mismatch.
- Judge: r1 **6.7**, r2 **6.8** (a stall). The judge also found the brief's own plate (0.9 x 1.1 m) too big for the
  wheel: its corners poke past the rim. George's decision on it: keep the drawn size, about 0.72 x 0.95 m; the valve's
  blockout takes that plate.
- **The next route when views stall is mesh first** (`fallbacks.md` §1): a Hunyuan3D-2mv or Blender mesh, then true
  orthographic renders, so the views agree by construction.
- Rules from this: count parts; never trust part proportions inside one object (measure each part, not only the
  bounding box); the brief's metres win in the blockout; take depth from the side view; name the wall and its facing
  in the game view so it matches the blockout's camera. Untested next steps: the guide image alone (no painted image
  beside it), or a true mask on the API path.
