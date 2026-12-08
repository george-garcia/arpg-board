# Post-processing

Tools, in the game repository: `Tools/imagegen/post.py`, `Tools/imagegen/derive_maps.py`,
`Tools/imagegen/blender_views.py`. They need numpy and Pillow only (Blender for the views). Every step is written into
the output's sidecar `.json` `postprocess` list and the ledger.

## 1. Seamless textures

The built-in tool returns a 1254x1254 square that does **not** tile (measured seam score 1.89).

1. **Quilt it** (the default): `post.py quilt <albedo.png> <out.png> --overlap 0.12 --size 1024`. Each edge is joined
   onto the opposite one along the least-difference cut (image quilting, Efros and Freeman 2001), so the seam runs
   along mortar and gaps. `--overlap auto` picks the overlap per axis with the lowest cut error; it was not better than
   12% on our bricks (1.1 against 0.96), so 12% stays the default. It crops `overlap` (12%) off each axis, so the
   texture's real-world size shrinks by that share: a "2 m" generation becomes ≈ 1.76 m. Set the material's tiling
   from the measured brick size, not the prompt's area. Measured: seam score 0.87 and 0.96 on two bricks, no visible
   line at full size.
2. **Don't ask the model to fix the seam.** Offsetting 50% and asking it to repaint the centre cross (with the cross
   as a magenta guide image) repainted the *whole* image and moved the courses: its own result still had a seam
   (1.43), and compositing its band onto the original ghosted. On the API path a true mask might do better: untested.
3. Check: `check.py tile <out> <prefix>`: seam_score ≤ 1.0, then look at `_offset.png` and `_3x3.png` at full size for
   lines and for one standout feature that repeats.

`post.py offset` and `post.py composite` are the tools of that failed model-repair route (the 50% roll with its band
images, and the feathered take of only the band from a repaired image). `composite` stays useful for putting an exact
region of an edit back over its original (`capabilities.md` §7).

## 2. Removing baked lighting

- Ask for flat, overcast, shadowless light first (OpenAI's prompting guidance). It mostly works for textures: the
  brick albedo showed no light direction under two light angles in Unity.
- If a gradient or hot spot remains: `post.py delight <in> <out> --radius 0.125` divides by a wrap-around blur and
  restores the mean. It also flattens real large-scale colour variation: use `--strength 0.5` and compare. This step
  is our reasoning; the test did not need it.

## 3. PBR maps

- `python Tools/imagegen/derive_maps.py <albedo> <out_prefix> kind=brick|floor|iron|wood size=1024` writes
  `_Albedo`, `_Height` (16-bit), `_Normal` (OpenGL, tileable) and `_Mask` (R metal, G occlusion, B unused,
  A smoothness). Run it on the **seamless** albedo (its blurs wrap, so the maps tile).
- For dark (soot) brick with lighter mortar add `mortar=light strength=10` (joints = pixels lighter and greyer than
  their surroundings). The plain `kind=brick` reads saturation and sank dark bricks below the mortar. Measured in
  round 1: mortar height 0.44 against the darkest brick's 0.36, occlusion inverted, relief that barely changed with
  the light. Round 2 with `mortar=light`: 0.44 against 0.58, joints darkest, and the relief follows the light from
  either side in Unity. Check the maps by eye (joints low and dark) before building a material.
- In URP Lit: `_BaseMap` = Albedo (sRGB), `_BumpMap` = Normal (texture type Normal map), `_MetallicGlossMap` = Mask
  (linear; smoothness from its alpha), `_OcclusionMap` = Mask (G). The project's material templates are technical
  art's: where a template exists for the surface, use it instead of plain URP Lit.
- For better maps (a real height, occlusion from geometry), bake in Blender from a displaced plane, or use a licensed
  tool such as Substance Sampler's Image to Material. Buying a tool is George's decision.

## 4. Alpha

- **Real alpha** (`--transparent`): `post.py alphafix <in> <out> --opaque 0.9 --dilate 8`: interiors (≈ 0.99) become 1;
  colour is spread 8 px outward into transparent pixels so mipmaps don't halo (our reasoning, from the
  image-generation research). Since the foliage test, `alphafix` fills all transparent colour, not only the 8 px.
- **Alpha-tested cards** (foliage): the mip chain thins alpha. Check the 1/4 previews from `check.py alpha`; in Unity
  enable "Mip Maps Preserve Coverage" with the card's cutoff (Unity's texture importer). Our reasoning, not tested.
- **Greyscale masks** (decals): `post.py mask2alpha <mask> <out> --stretch [--color #rrggbb]`. The mask becomes alpha;
  the colour comes from the decal material's tint or a flat colour. `--stretch` sets the levels so the cores reach
  full strength (measured: alpha p90 0.58 → 0.73, p99 0.84 → 0.99). Without a colour it writes white RGB, because the
  mask left in RGB would give dark fringes under a tint. This is the route that works for decals
  (`recipes/decal-atlas.md`).
- Chroma key: not needed (real alpha works, `capabilities.md` §4).

## 5. Sheets into pieces, pieces into atlases

- `post.py split <sheet> <out_dir> [--bg alpha|auto]` cuts a sheet into pieces by connected components (alpha, or
  difference from the background colour) and writes `piece_NN.png` and `pieces.json` (rects), in reading order (left
  to right by rows). Each piece keeps only its own alpha region, so no sliver of a neighbour comes with it. Wide gaps
  in the prompt make this clean (8 of 8 decals split cleanly).
- `post.py atlas <out.png> <pieces...> --size 1024|2048 --pad 12` shelf-packs the pieces into a power-of-two atlas at
  the largest scale that fits, 12 px apart and off the border (96% scale, against 81% with the first packer), and
  writes `<out>.json` with UV rects (u, v, w, h; v from the bottom, Unity's convention).
- `post.py square <in> <out> --size 1024` resizes to a power-of-two square.
- Kit and clutter sheets used only as modelling reference are split for Blender's reference images; each piece keeps
  its parent sheet's id in its ledger line.

## 6. Multi-view references into Blender

Blocking a piece out by eye from its views is for a rare simple prop only. A one-off piece's views go to an
image-to-3D tool (`recipes/image-to-3d-input.md`), and steps 4–5 below then check its conformed mesh instead of a
blockout.

1. Load the views as reference images (front on the XZ plane looking +Y, side from -X, top from +Z).
2. Scale the front view to the stated real size (one known dimension, e.g. the wheel's 1.4 m).
3. Block out from the silhouettes. **Where views disagree, trust the front** (the approved view); **where the front
   disagrees with the brief's metres, the brief wins** in the blockout, and the gap is noted. Measured on the valve:
   the model drew the base plate at ~0.51 of the wheel's width when 0.64 was asked, twice, even with the fraction in
   the prompt; a true plan view came out 16% shallower than the side view. Part proportions inside one object are not
   reliable.
4. Render the blockout's silhouettes from the same cameras:
   `blender -b --factory-startup --python Tools/imagegen/blender_views.py -- <out_prefix> --build <blockout.py>`
   (or open the .blend first). It writes `<prefix>_front/side/top/game.png`. Options: `--views front,side,top,game`,
   `--res 1024`, `--shaded 1` (a grey studio-lit render to use as a geometry guide image). The game view is
   orthographic at yaw 45°, pitch 48.717°, the play camera's angle.
5. `check.py silhouette <view.png> <prefix>_<view>.png <cmp>` per view: IoU and aspect; the overlay shows where the
   blockout or the generated view is off.

## 7. Where outputs go

- Generation and post-processing work: `Tools/imagegen/work/<zone>/<recipe>/` (git-ignored; versioned names
  `<asset_id>_v<K>.png`; never overwrite).
- Reference images worth keeping: the zone's folder under `Docs/Act 1 scenes/<zone>/`, as PNG (the repository keeps
  PNG in Git LFS).
- Shipping textures, decals and cards: `Assets/Game/Art/...` as `Docs/Project.md` ("Generated assets") lays it out and
  as technical art's import rules require, with the ledger row (`ledger.md` §3) added together with the file.
- Never leave a file only in `~/.codex/generated_images/`; `gen.py` copies every output.
