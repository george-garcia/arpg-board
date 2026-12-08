# <Zone>: environment-art self-review checklist (round <N>)

Run before the work is judged (`references/review.md` §4). Paste numbers, not ticks alone.

## Hard checks (`references/review.md` §2; any failure caps the judge at 6)
- [ ] A1 Unity walk re-run on every dressed seed: every leg PathComplete — `validation/unity_walk_<seed>.txt`
- [ ] A2 Walk cores unchanged; no collider on walkable space (dressing overlay) — `validation/walk_overlay_<seed>.png`
- [ ] A3 Camera-side occlusion ≤ the greybox's figure (feet hidden ≤ 5%) — same reports
- [ ] A4 Value split: walkable floor p50 above edge p50 by ≥ 10% in every capture, under the review rig — `validation/value_band.csv`
- [ ] A5 Technical art's validators: no failure — `validation/validators.txt`
- [ ] A6 Budgets at min-spec settings — `validation/profile_low.txt`
- [ ] A7 Every shipped generated, CC0 or library-derived file has its `Docs/Assets.md` row
- [ ] A7 No copied asset (the image generation skill's quality check 6) on every generated image that ships
- [ ] A8 Every piece beside its concept at the game camera, with its two-value silhouette — `captures/pieces/`
- [ ] A9 Every piece's conform report: tris in class, texel reached or the miss in the kit list, slivers stripped, brief-sized parts within 15 %; generators' `problems` empty
- [ ] A10 No source texture on any shipped piece; every material from the zone's set (M14)
- [ ] A11 Broken states within 25% on every dressed seed; every family's builds inside its class's count — `dress_seed.py --terrain`

## Craft checks (self-score on the rubric before the judge)
- [ ] Zone logic, hook and decay causes written before the concepts (Z1–Z3)
- [ ] Material set board built and judged in the zone (M1–M2)
- [ ] Every piece names its form source and went through the conform step (K11; `form-sources.md` FS1, FS6)
- [ ] Every pairwise comparison judged in both orders, the mean reported (`review.md` §5)
- [ ] Every family ships its states; broken share in the sweep ≤ 25% (K3)
- [ ] Clusters have a hero, secondaries and fillers, and a story line each (S1–S3)
- [ ] Greyscale captures: environment inside the band, characters above lit surfaces and candle flames; only points of interest and lamps their kind's row lets read above the characters; nothing at the effects (V1–V4)
- [ ] Target beside current at every judge position (`captures/target_vs_current_<n>.png`)

Self-score: Readability __/3 · Materials __/3 · Composition and story __/2 · Form and kit __/2 = __/10 (the judge never sees this)
