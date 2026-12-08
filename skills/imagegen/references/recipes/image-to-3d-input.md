# Recipe: image-to-3D input views of one piece

**For:** the four views (front, left, back, right) an image-to-3D tool turns into a high-poly source for a one-off
sculpted or organic piece: a hero prop, a root mass, a shrine, a sluice gate. The views are input, never shipped; the
tool's mesh is starting material that goes through the conform step (measured, rescaled, decimated, rebaked, its own
texture thrown away: `Docs/ArtStandards.md` EA29, `Docs/Assets.md` §1a and §2a). Grid kit comes from code generators
and rubble from scans, never from this recipe.
**Status:** tested 16 Nov 2026 on two pieces of the culvert method test: the valve wheel and the root mass, four views
each, both made into meshes by Meshy 7.1 and Hunyuan3D-2mv. The test's write-up, inputs and numbers are in the game
repository under `Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/` (`README.md` §2 the numbers, §3 the judges, §4 part by part; `inputs/` the views, prompts
and sidecars; `numbers/` the checks' JSON). Meshy is the tool in use; it is to be tested against Hunyuan3D again
before its subscription is renewed.
**Where it comes from:** that test; the modelling method
(`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2 and §4); the old multi-view recipe's rules
(`multi-view-reference.md`: front first, counts spelled out); Scenario's turnaround guidance (front first, then each
view from it).

## Where it sits

1. The approved concept: a concept or mood image of the piece that the calling craft has already judged on-look.
2. The card: the piece's sizes in metres (x wide as the front shows it, y deep, z tall) and **every named part's size**
   (a housing's width, a hub's diameter, a column's width) from the brief.
3. **This recipe:** the front, then three views from it, each checked.
4. The image-to-3D tool: Meshy's multi-image route (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/scripts/meshy_mv.py`, mesh only, no remesh, no texture) or
   Hunyuan3D-2mv (`hunyuan_mv.py` beside it). Both read `<name>_front.png`, `_left`, `_back`, `_right` from one
   folder, the front first.
5. The conform step, which is environment art's and takes the parts table from step 2 of the steps below.

## Steps

1. **The front, alone, square.** One call; Image 1 = the approved concept as the subject ("the same object; keep its
   design, parts, counts, proportions, materials and wear exactly"), or no image when the brief alone describes it
   (both of the test's fronts were text only). The prompt, in this order (the test's `inputs/prompts/*_front_v1.txt`):
   - the use: "input view for an image-to-3D model of one <kind> for a real-time dark action RPG";
   - the view and the isolation: "orthographic FRONT elevation, camera perpendicular, no perspective, the object
     centred with a generous margin on every side, plain flat neutral mid-grey seamless background, even soft overcast
     light from all sides, no cast shadow, no rim light, no fog, no text"; "the whole object visible, nothing cropped,
     nothing in front of it, nothing behind it"; and "a square image" (`capabilities.md` §3: the aspect comes from the
     prompt; unasked, the test's fronts came back 1536x1024 and 1122x1402);
   - the object: real sizes in metres, **every count spelled out with positions** (rule 4: "EXACTLY SIX spokes, 60
     degrees apart, at 12, 2, 4, 6, 8 and 10 o'clock"), every named part with its size;
   - **where the object ends.** Never "runs to the bottom of the image": a part cut by the frame is a part cut off the
     mesh. The test's wheel prompt asked its column to run to the bottom edge; the model stopped it 12 px short (a
     1.2 % margin, the least of the eight views). That the wording caused it is our reading;
   - for organic pieces, forms that taper and hang under their weight; no hair-fine fringes. Meshy turned the roots'
     rootlet fringe into planar slivers that read as paper, and Hunyuan3D's thick untapered roots read as tentacles
     (the test's judges, README §3). This is our reasoning from the judges' remarks, not yet tested as a prompt;
   - `{{STYLE}}`, the zone's block, for materials and wear only.
   - **No human figure, no scale object, nothing else in the image.** The tool would model a figure as part of the
     piece; scale comes from the card's metres at the conform's fit, never from the image. In the test the first wheel
     front asked for a 1.8 m figure and OpenAI's moderation refused it; the same prompt run again was accepted
     (`wheel_front_v1.txt` and `_v2.txt` are the same text), so the figure as the cause is the test's reading, not
     proven. That accepted front came back 1536x1024 and was cropped to the 1024 px square the tools got.
2. **Settle the front before any other view:** count every part; run the checks below that read one image (framing on
   the frame, plain background); then **measure the named parts against the card** (`check.py parts`, below). The
   other views copy the front's proportions and both mesh tools keep them (README §4: the wheel's housing, drawn
   2.0 m wide where the brief says 1.4, came through both meshes). A part off by more than 10 % is not fixed by more
   words (rule 9: three tries in Oct 2026 failed); its table goes with the views to the conform step, which rescales
   that part before decimating. Regenerate the front only for what prompts do hold: a count, a missing part, a crop,
   light or background.
3. **Left, back and right, each its own call, in parallel**, Image 1 = the approved front as the subject (the test's
   `*_left_v1.txt`, `_back_v1.txt`, `_right_v1.txt`):
   - "Show the SAME object from the LEFT side (the camera has moved 90 degrees to the object's own left): rotate the
     camera only, do not redesign anything; same materials, same wear, same counts, same scale (the object's height is
     exactly the same as in Image 1), same plain flat neutral mid-grey seamless background, same even soft overcast
     light from all sides, no cast shadow", then the view and isolation words of step 1, again;
   - **what the view shows, from left to right**, with depths in metres and as a share of the front's width: the side
     views' "what this view shows" lines held the wheel's edge-on band and the roots' flat back where they were asked
     for. Directions are the object's own: in the left view its front faces image-left (Hunyuan3D's convention, which
     the test's scripts used for both tools, sending front, left, back, right in that order); the back view is the
     front's outline mirrored left to right;
   - one change at a time on a redo (rule 7), repeating the invariants.
4. **Check the set** (below) and look at the four side by side at full size.
5. **What the set consists of:** the four PNGs named `<name>_<view>.png` with their sidecars, the views check's JSON,
   and the parts table, kept together in the piece's folder. These are what the conform step needs.

**No top view:** the image-to-3D tools don't take one (Meshy's multi-image route and Hunyuan3D-2mv take front, left,
back and right). **One view** instead of four suits a piece whose back is plain or never seen (the modelling-method
write-up: "one clean evenly lit view"); that is untested here.

## Size

Square, 1254x1254 (any square the plan gives; `capabilities.md` §3). Views of different square sizes still compare:
the checks measure each as a fraction of its own canvas, and both tools took the test's mixed 1024, 1254 and 1402 px
views.

## Checks

The pass bars in rows 2, 3, 5 and 7 are our own, set from this one test, and uncalibrated.

| # | Check | How | Pass |
|---|---|---|---|
| 1 | **Counts** | count every counted part in every view where it shows (`quality.md` row 1) | every count as the card |
| 2 | **One object, alone, whole** | look; `check.py views` prints each view's `margin_pct` | no figure, text, ground, shadow or second object; margin ≥ 1 % of the frame on every side (the test's least was 1.17 %) |
| 3 | **Even light, plain ground** | look: no cast shadow, no hot highlight, no rim light, no fog; `check.py views` prints each border's `background_spread` (luma s.d.) | none seen; spread ≤ 0.03 (the test's eight views: 0.0025–0.0035). Meshy names harsh shadows as a main cause of multi-view failure (`fallbacks.md` §1) |
| 4 | **Orthographic** | look: parallel edges stay parallel, no top face in a front view | none |
| 5 | **The views agree** | `python Tools/imagegen/check.py views <front> <left> <back> <right> --dims X Y Z --json <name>_views_check.json` | height spread across the four ≤ 2 %; width front against back ≤ 3 %; depth left against right ≤ 5 % (the test: 0.5 / 0.0 / -3.6 % on the wheel, 1.0 / -1.6 / -3.4 % on the roots; `numbers/*_views_check.json`) |
| 6 | **Against the card** | the same command's `card` block: the front's drawn tall-over-wide against z/x, the sides' tall-over-deep against z/y | within 15 % (the tool's bar) |
| 7 | **Parts against the brief** | a parts file (`{"fit": {"axis": "x", "metres": 4.5}, "parts": [{"name": "housing", "box": [x0, y0, x1, y1], "w": 1.4, "h": null}]}`, boxes read off the full-size front), then `python Tools/imagegen/check.py parts <front> <parts.json> <out_prefix>`: each part's drawn metres at the fit and how far off, and an overlay (drawn box red, the brief's size green on the same centre) | within 10 %; a part past it is not a redo: its row goes to the conform step, which rescales it (step 2) |
| 8 | **No copied asset** | `quality.md` row 10 | as there |

The height check catches only a gross error: every view fills its frame top to bottom, which is why heights agree so
well (README §2). The card's ratios (6) and the parts (7) are the checks of scale and proportion.

## How to judge

A blind judge gets the four views, the approved concept, the card's sizes and parts, the numbers of checks 5–7 and
this section, never the prompts (`quality.md` §2):

- **Fit for the tool:** one object, whole, centred, on a plain flat ground, evenly lit, orthographic, no figure or text.
- **One object in four views:** the same design, counts, materials and wear in each; the back mirrors the front; the
  sides' depths agree with each other.
- **Against the brief:** the counts, the card's ratios, and which parts are off and by how much (expected: say it,
  don't fail the set for it; the conform rescales).
- **Look:** materials and wear as the zone's style block; nothing recognisable from another game.

## Failures and fixes (seen in the test unless marked)

- **A refusal by OpenAI's moderation** (the wheel's first front, with a figure asked): run again without the figure.
- **Parts drawn at their own proportions.** The wheel's front at the 4.5 m fit: housing 1.94 m wide (brief 1.4, +39 %),
  hub 1.03 m (brief 0.7, +47 %), column 1.20 m (brief 0.7, +72 %) (`numbers/wheel_front_parts.json`). Every part came
  out larger relative to the wheel. Fix: measure them (check 7) and rescale in the conform step; never trust a mesh's
  part sizes.
- **Not square** when the prompt didn't ask (1536x1024, 1122x1402): ask for a square image.
- **A part nearly cut by the frame** (the column asked to run to the bottom edge): say where the object ends.
- **Hard-surface detail melted** in Hunyuan3D's wheel (domed hub, uneven bolts) and not in Meshy's: that is the tool's
  doing, not the views', and one reason Meshy is the tool in use.

## Test (16 Nov 2026, the culvert method test)

- Wheel: two calls for the front (≈ 2 min, the first refused), then three views in parallel (≈ 1 min). Roots: one call
  for the front (67 s), three views in parallel (≈ 1 min). Each call 49–66 s (the sidecars, `inputs/sidecars/`).
- Agreement (re-measured by `check.py views`, which matches the test's own `view_agreement.json` within 0.4 points):
  wheel height 0.5 %, width 0.0 %, depth -3.6 %; roots 1.0 %, -1.6 %, -3.4 %. Both sets pass checks 2–5.
- Meshy 7.1: 36.5 s and 40.0 s, 20 credits each; Hunyuan3D-2mv: 162 s and 159 s, 5.7 GB peak VRAM (README §2).
- The meshes, judged blind in both orders: wheel Meshy 6.25, Hunyuan3D 5.5; roots Meshy 5.5, Hunyuan3D 5.25
  (inconclusive) (README §3). Those score the meshes after the conform, not the views.
- Not tested: one view instead of four; a set made from an approved concept as Image 1; the organic prompt points
  (taper, no fringes); a parts redo by a masked edit.
