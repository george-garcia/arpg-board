# Fallback routes (when the built-in tool isn't enough)

The recipes that work on the built-in Codex tool stay the default. The routes here come from the studio's tool-choice
research, `Docs/Studio/research/imagegen/B_tool_choice_report.md` in the game repository (its working notes are in
`tool_choice_notes/` beside it). Statements below about other tools, their licences, their settings and their prices
are that report's readings of vendor docs, community write-ups and press, not things we tested, unless the sentence
says we did.

Each route has a **trigger**: take the route only when the trigger is met, and name the trigger in the ledger line.

| Route | Trigger | First use |
|---|---|---|
| §1 Mesh first, then true ortho renders | multi-view views disagree on part sizes or depth after the counting rule (the valve stall), or any hero prop that will be modelled | multi-view-reference |
| §2 OpenAI API key | 2048 px or other exact sizes; a true pixel mask; more than 5 input images; generation at volume or unattended | textures at 2048, wide kit sheets, foliage at 2K |
| §3 Local depth/edge-controlled generation | the geometry must be exact beyond what prompting holds (a target that moved a wall after the orientation and count rules; edge agreement below the recipe's bar after 2 rounds) | target images, moods that must hold every edge |

**What is set up:** Meshy (on George's subscription) and Hunyuan3D-2mv, both used in the method test of 16 Nov 2026.
The API key and the local depth route are not set up. Each costs money or a large install, so each is George's
decision before anything is spent.

## 1. Multi-view: mesh first, then true orthographic renders

**This is now the route for every one-off modelled piece**, not a fallback: image-to-3D from four generated views
(`recipes/image-to-3d-input.md`; Meshy, or Hunyuan3D-2mv locally), the conform step, then renders of the conformed
mesh as the check. What follows is the route as first written on 25 Oct 2026, kept for its Blender-blockout variant
for a simple prop.

**Why:** generated views disagree with each other, and extra generated views "add no new information about unseen
surfaces" (the research, citing Polycount and HackerNoon). Our valve stalled at 6.8 for this reason: counts held, part
proportions and depth did not (`B_recipe_tests.md` §2.3). A mesh makes the views agree by construction.

**Steps** (from community and vendor sources through the research; untested by us as written):

1. Hero view, then front and side as separate edits conditioned on it, with flat, even lighting and a fixed camera
   distance. Meshy names harsh shadows and inconsistent distance as the main multi-view failures.
2. Either:
   - **Hunyuan3D-2mv** in ComfyUI: front, left, back, right views in, a rough mesh out; about 6 GB VRAM for shape.
     `Tools/hunyuan/` exists in the game repository from earlier work; check its state before installing anything
     new. Its licence excludes the EU, UK and South Korea and claims no rights in outputs; a blockout reference made
     in Texas is fine. The mesh is never shipped as it is: it is a modelling reference or, through the conform step,
     starting material (`Docs/Assets.md` §1a);
   - or a **Blender blockout** from the approved front and the brief's metres (what the valve test did, with a build
     script for the blockout).
3. Render true orthographic front, side and top views of the mesh in Blender
   (`Tools/imagegen/blender_views.py --shaded 1`), and the game view (48.7°, the play camera's angle) from the
   blockout's own camera.
4. Optional: repaint those renders as materials-only edits (one view at a time; the render as Image 1, an approved
   view as the materials reference). Untested as described: our one guided attempt had the approved painting beside
   the guide and the model followed the painting (`B_recipe_tests.md` §2.3); try the render **alone**, with the
   materials described in words, first.
5. Symmetric props (barrels, braziers): front and side are enough.

Fallback beyond that: MV-Adapter (six 768 px views, ~14 GB), whose weights' licence is unconfirmed: reference only.

## 2. OpenAI API key

**Trigger:** any of: an exact size the plan can't give (2048x2048 textures, 2560x1440 sheets and moods); a true pixel
mask; more than 5 input images (the API takes 16); unattended or high-volume runs. George's decision stands as: keep
the Codex path for now, and switch to a key if generation ever runs at volume unattended (`capabilities.md` §9).

**What it gives** (OpenAI's docs, through the research): `gpt-image-2.5-sunburst` (best for edits) and `-flare`;
sizes with edges a multiple of 16, up to 3840 px and 0.66–8.3 MP (above 2560x1440 is experimental); `quality` up to
`max`; `background: "transparent"`; masks (still guidance: composite for exact regions); up to 16 inputs; a Batch tier
at half the output rate. Sunburst at 1514 and Flare at 1481 lead Arena's image-edit board. The API's outputs come with
OpenAI's output IP indemnity, which consumer plans lack (it excludes modified or combined output).

**How:** George creates the key with a hard monthly spend cap and enters it himself; a key is never handled by
anyone else. A small direct script (not Codex's `scripts/image_gen.py`, which defaults to `gpt-image-2`) calls
generations and edits with an explicit model, size, quality, background and mask, and writes `gen.py`'s ledger fields
plus the model snapshot and `path_mode: "api"`. Read the first batch's usage before scaling: OpenAI publishes token
rates but no per-image price for 2.5.

**Not a fix for drift:** the API runs the same kind of model; walls that move in edits are normal for
instruction-edit models. For exact geometry use §3.

## 3. Local depth/edge-controlled generation (ComfyUI on the RTX 5070 Ti)

**Trigger:** the geometry must be exact beyond what prompting holds: a target image or mood that still moves a wall,
kerb or walk edge after the orientation and count rules (`prompt-rules.md` rules 8–9), or edge agreement below the
recipe's bar after two rounds; any masked fix that must leave every other pixel identical.

**How it works** (the research's design; untested by us): render the structure from the game camera in Unity (linear
depth, a line/edge pass, a flat-lit colour frame, pixel-aligned) and give it to the model as control input, not as a
prompt:

- **Qwen-Image-2512 + its Fun ControlNet Union** (Apache 2.0; canny, HED, depth, MLSD, inpaint; control scale
  0.70–0.95), or **Z-Image-Turbo** (6B, Apache 2.0, fits 16 GB) + its ControlNet Union 2.1 and tile ControlNet;
- depth at ~0.8–0.95 plus MLSD or canny from the render's edges (depth alone lets walls "breathe"; lines lock them);
- a target: image-to-image from the flat-lit greybox colour frame at ~0.5–0.75 denoise with the ControlNets on; score
  each seed's edges against the line pass (`check.py framing`) and keep only seeds that pass;
- masked fixes with the inpaint modes, composited back so unmasked pixels are identical; seeds and the saved workflow
  JSON make every frame reproducible;
- taste trails Sunburst. The bridge between the two is Sunburst for the look on a loose paint-over, then the local
  pass on exact geometry with that frame as a style input (untested); later a style LoRA on ~30 approved images
  (Z-Image Base or klein 4B Base, Apache).

**Setup notes** (from the research): a fresh ComfyUI install (Blackwell needs PyTorch on CUDA 12.8+), started with
`--disable-xformers`, SageAttention per model via KJNodes (the global flag blacks out Qwen). It is driven over
ComfyUI's HTTP API (`/prompt`, WebSocket, `/history`, `/view`), so it can be scripted. FLUX.2 [dev] needs ~70 GB RAM
and is non-commercial: don't. None of this is tested here; a camera-pass script and an A/B test (Sunburst against
local on one greybox) come first.

## 4. Other routes named in the research (not adopted)

- **Textures that ship:** CC0 scans first (Poly Haven, ambientCG: `Tools/assets/fetch.py` in the game repository
  already fetches them); generated albedos fill gaps. For map derivation, Substance Sampler (no CLI), DeepBump or
  Materialize (GPL tools) are alternatives to `derive_maps.py`. The quilting route here stays the default for
  generated albedos.
- **Hard-edged cut-outs:** BiRefNet (MIT) in ComfyUI; never RMBG-2.0 (CC BY-NC).
- **A second opinion for families with many references:** Gemini Nano Banana Pro (up to 14 references, $0.134 per 2K
  image). It needs a paid account, which is George's decision.
- **Not scriptable, by their terms or design:** ChatGPT web (its Selection brush is fine by hand for one hero frame),
  Midjourney, Substance Sampler's GUI.
