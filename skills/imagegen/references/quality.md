# Quality checks

Every output goes through the checks that apply to its recipe before anything is built from it. The numbers come from
`Tools/imagegen/check.py` in the game repository; the eye decides, with the images the tool writes. Thresholds
described as "set from our first tests" are uncalibrated: they came from the capability probes and recipe tests of
25 Oct 2026 (`Docs/Studio/research/imagegen/B_recipe_tests.md` §1–2) and should be tightened as evidence grows.

## 1. The checklist (per image)

| # | Check | How | Pass |
|---|---|---|---|
| 1 | **Fit for purpose** | look: the right view (orthographic, top-down, the 48.7° game camera), isolation, gaps; count every part the prompt counted; check the size (`gen.py` prints it) | every count right; the size as `capabilities.md` §3 predicts |
| 2 | **Framing kept** (moods, targets, any edit of a capture) | `check.py framing <source> <output> <prefix>`: writes `_edges.png` (the source's edges in red over the output), `_ghost.png` (50/50), `_diff.png`; prints `edge_agreement` | the red lines sit on the output's walls, kerbs, figures; edge_agreement ≥ 0.6 for a re-material, ≥ 0.85 for a narrow edit; < 0.3 = re-framed, reject. These bars were set from our first tests: a narrow edit measured 0.91, a mood 0.65, a re-lit target 0.47, an unrelated image 0.16 |
| 3 | **Only the asked change** | the `_diff.png` heat map; with `--region <mask>` the share of change outside the region | heat only where the change was asked; outside-region mean difference ≲ 0.02 (re-encoding noise measured at ~0.01) |
| 4 | **Value band, palette** | `check.py value <output> --board <board images>` | lit images: L* p50 within ±6 of the board, p95 within ±15; albedos in the material's band (`consistency.md` §4) |
| 5 | **Artefacts** | look at full size and at 1/4: melted or fused geometry, repeated motifs, extra or missing parts, text, watermark-like marks, baked cast shadows or highlights in references that must be flat | none that would be modelled or shipped |
| 6 | **Tiling** (textures) | `check.py tile <img> <prefix>`: `_3x3.png`, `_offset.png` (the wrap seams moved to a centre cross), `seam_score` | seam_score ≤ 1.0 and no line in `_offset.png` at full size. The score is the jump across the wrap over the 90th percentile of the image's own line-to-line jumps, so mortar lines don't count. Measured: raw 1.47 and 2.07, the model's repaint 1.43, quilted 0.87 and 0.96 |
| 7 | **Alpha** (cut-outs, decals, foliage) | `check.py alpha <img> <prefix>`: % transparent, opaque and semi, the fringe colour, previews on black, white, grey and green at full and 1/4 size | no fringe or halo on any background; no painted checkerboard (a failure OpenAI's prompting guide names); interiors clamped to 1 before blending (`post.py alphafix`) |
| 8 | **Silhouettes** (multi-view) | `check.py silhouette <view> <blockout render> <prefix>` per view | IoU ≥ 0.7 per view and aspect within 5% (measured on the valve: 0.84 / 0.82 / 0.71, aspects within 3%) |
| 8a | **Image-to-3D views** (`recipes/image-to-3d-input.md`) | `check.py views <front> <left> <back> <right> --dims X Y Z`: margins, plain ground, agreement across the four, the card's ratios; `check.py parts <front> <parts.json> <prefix>`: named parts in metres against the brief | the recipe's "Checks" table (bars set from the method test of 16 Nov 2026, uncalibrated) |
| 9 | **Scale** | real sizes in the prompt; the 1.8 m figure (never in image-to-3D views: their scale is the card's, 8a); texel density (a 2 m texture tile = 2 m in Unity) | the figure-to-object ratio matches the stated sizes within ~10% |
| 10 | **No copied asset** | look for logos, glyphs, UI fragments, names, recognisable unique props or characters; `check.py similar <output> <every input>` (dHash Hamming distance) | nothing recognisable; every distance > 10 (an output and its own edit target score lower: that's expected, not a copy) |

Then the **decision**, written in the sidecar `.json` (`verdict`) and the work log: *reference only*, *ships* (then the
ledger, `ledger.md` §3) or *rejected* (with the reason).

## 2. Judging

- An image is **judged blind**: by a reader with a clean view, who did not write the prompt and has not seen the
  reasoning behind it. The judge gets the output; the inputs it is compared with (the capture, the approved front
  view, the board); the recipe file's **"How to judge"** section; the check numbers and images. The judge **never sees
  the prompt**, so the image is judged, not the wording of the intent.
- The judge returns a score out of 10 and every gap, ranked and actionable. Fractional scores are allowed.
- Rubric for an image (our own, adapted from the judge of the studio's earlier target-image method): fit for purpose
  (0–3); fidelity to the fixed inputs: framing, design, counts (0–3); look: value, palette, materials, on the zone's
  style (0–3); defects (0–1).
- 8 or more passes. Each round's prompt aims at the previous verdict's ranked gaps, one change at a time, for at most
  three rounds. A stall (a round that barely moves the score: 6.7 → 6.8 and 7.0 → 7.1 in the tests) needs one
  structural change: a different route in the recipe or a fallback route (`fallbacks.md`), not more words.
- Judging blind against the recipe's own checks worked in the tests: the judges found real faults the author had
  missed (the inverted maps, the RGB fringe in the decal atlas, the brief's plate not fitting the wheel, split
  slivers). Their verdicts are in `Docs/Studio/research/imagegen/B_judges/`.
- The verdict is kept beside the output: `<asset_id>_v<K>_judge.md`.
- In the tests the judges had no image library, so their own measurements were by eye (about ±5 px); the check numbers
  came from `check.py`.

## 3. The guard against copied assets

Nothing we make may copy a specific asset, character or logo from another game (`Docs/Direction.md`, "Standing
rules"). The guard below is our own reasoning; no source we read documents automated detection:

- no game, franchise or artist names in any prompt (the style block describes qualities);
- other-game screenshots get the `lighting_quality` role only, at most one per call, HUD and labels cropped;
- the dHash check against every input; the eye check for logos, glyphs and unique props;
- every input kept in the ledger (hash, source, role), so provenance can be audited;
- the earlier concept art in the zone folders was itself generated: it is reference, not a game asset.
