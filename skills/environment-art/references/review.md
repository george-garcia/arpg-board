# Judging a dressed zone: the rubric, the hard checks, and what environment art checks in a layout and in a lit zone

## 1. The judge's rubric

The judge is independent: someone who has not made the work and is not given the artist's reasoning. The judge gets:
this rubric; the dressed captures from the game camera (the play camera, `metrics.md` §1: yaw 45, pitch 48.717°,
20.1 m from a look-at 1 m up with a 1.39 m lead-in, 30° FOV; the 1.8 m figure) at level design's greybox positions
for at least 2 seeds, each with its greyscale copy; one overview per seed; the locked target image beside the matching
capture; a 10-second walking clip per tile class; the hard-check results (§2); the previous verdict if any. The judge
does **not** get the artist's reasoning, the art bible's self-assessment or the image prompts.

| Category | Points | 0 | Full marks |
|---|---|---|---|
| **Readability and gameplay intact** | 0–3 | Floor and edges the same value; clutter or props in the walk core; camera-side masses hiding the player; telegraph-red in the dressing; edges unreadable | Walkable floor clearly lighter than edges and background in every capture and in greyscale (V2); clutter low-contrast (V6); walk cores bare, clusters against walls and on the far side (S6, S7); every walk edge reads through a visible change (E1); camera side low (E2); nothing environmental above the characters' brightest (V4) |
| **Materials and surfaces** | 0–3 | Raw tiling, seams on tile edges, flat single-texture ground, painted-in lighting, sparkling speculars, a generic material shared with unrelated zones | One main floor per space with blended secondary grounds and no seam on any tile edge (M3–M4); wetness and wear following the route, puddles in low spots (M5–M6); materials read as the zone's own (the director's note on his screenshots: not a plain floor, not reused walls); kit pieces clean with shader-driven grime and contact blends (M10); no specular crawl in motion (W6) |
| **Composition and story** | 0–2 | Props scattered evenly; no readable event; set pieces off the route; a family with too few builds, one shape everywhere | A reader with only the zone logic can say what happened in every capture (S5, Z1); clusters with hero, secondaries and fillers (S3); far-side masses frame the play space and the unreachable reads as unreachable (E3–E4); every family's builds varied enough that a repeat on one screen reads as a kit, not a copy (S8); the hook visible on the route (Z2, S9) |
| **Form and kit** | 0–2 | Blocky boxes, dead-straight lines, Lego-stacked bricks, one state per family, floating props | Silhouettes read in two values from the game camera and in plan (K9); no dead-straight long edges (K10); every family shows its states (K3); props seated with contact shadow or blend (D4, E6); the piece count and budgets inside `metrics.md` §5 |

**Scoring guidance for the judge:**
- Score what the captures and numbers show, against the target image; score lower if the work regressed.
- Every gap: where (seed, capture, coordinates), what's wrong, why (name this skill's rule), and the fix.
- A score of 8 or more is good. If two rounds pass without a full point gained, make one structural change instead
  of more polish. If the work still stalls, the question is the director's.

## 2. Hard checks (any failure caps the score at 6 until fixed)

| ID | Check | Evidence |
|---|---|---|
| A1 | Level design's Unity walk re-run on every dressed seed: every leg and branch PathComplete | `unity_walk_<seed>.txt` |
| A2 | No collider on walkable space; walk-over clutter has none; colliding dressing outside the walk rectangles | `walk_overlay_<seed>.png`; `dress_seed.py` over each seed's dump (every hull stamped, no group-8 point under one) |
| A3 | Camera-side occlusion no worse than the greybox (feet hidden ≤ 5% of route points) | the same walk reports |
| A4 | Value split: floor p50 above edge p50 by ≥ 10% in every judge capture (V2), under lighting's review rig, which every capture names; no capture of the dressed zone before it is lit shows a zone's own key (the lighting skill's RG12) | `value_band.csv` |
| A5 | Technical art's validators pass on every piece | `validators.txt` |
| A6 | Budgets met at min-spec settings (`performance.md` P5) | `profile_low.txt` |
| A7 | Every shipped generated, CC0 or library-derived file has its `Docs/Assets.md` row (a Megascans piece: listing id, tier, what changed; `kit.md` K17; a piece the director passed: its `ledger.md` row with the mesh generator's licence, and its prompts kept, K18; a derived piece: `Docs/Assets.md` §2a); every generated image passed the image generation skill's check 6 (no copied asset) | the change to `Docs/Assets.md` |
| A8 | Every piece beside its concept at the game camera: its render from the game camera (the figure beside it) next to its concept or the concept the director passed, and its two-value silhouette; a piece built from a scan or SDF also beside its target silhouette (`form-sources.md` FS4–FS5) | `captures/pieces/<piece>_beside_concept.png` |
| A9 | Every piece inside its budgets: its conform report (`form-sources.md` FS6) shows triangles inside its class (`metrics.md` §5), `texel_ok` or a miss written in the kit list, slivers stripped, and every part the brief sizes within 15 %; a generator piece's `problems` list empty | the conform `.json` beside each `.blend`; the generator library's test output |
| A10 | No source texture left: no shipped piece carries a texture from its scan or image-to-3D source; every material on it is an instance from the zone's set (M14) | the conform reports' `material`; technical art's validators, once they check it |
| A11 | The broken states within 25% on every dressed seed; every family's builds inside its class's count; builds drawn by weight alone, free to repeat on one screen (`dressing.md` S8; `kit.md` K3) | `dress_seed.py --terrain` (the spec) and its report per seed |

The evidence files are kept in the zone's environment validation folder (`<zone>/20_env/validation/`). `dress_seed.py`
is `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/dress_seed.py` (to be moved into the game repo's Tools/).

## 3. What environment art checks in a layout, in a lit zone, and in technical art's features

A finding is a **fault to be fixed** when the other work breaks a written rule (name it) or makes the art impossible.
Everything else is a suggestion. A change to the layout is level design's decision; a change to lights, fog or grade
is lighting's; a change to a shader, graph or feature is technical art's.

**In a layout** (the greybox and its asset list):
- Every row of the asset list is buildable: dimensions fit the module grid (K1) or say why not; heights per side;
  states listed; collision class (`Docs/ArtStandards.md` §1's classes).
- Camera-side requirements are consistent with the kit: a camera-side wall over 1 m with no fade (a roof section or
  one of K22's fades) cannot be built to the rules and is a fault (E2; the level-design skill's N9).
- Walk edges are placed where an art edge can exist: a walk rectangle edge with no wall, bank, kerb or water beside it
  in an outdoor map gets a suggestion for what forms it (E1).
- Room and band shapes leave space for far-side masses and foreground framing (E3, E5).
- Transitions between edge types or tilesets are asked for as tiles (K8), not left as raw seams.
- Story slots: every beat the zone logic needs has a socket or room in the layout (Z1, S9).

**In a lit zone**, that the light keeps the art's intent:
- The zone's value band (V1) holds in the lit captures: floor above edges, background darkest, nothing environmental
  above the characters: no lit surface or candle flame over them, only points of interest and lamps the kind's row
  lets read above, nothing at the effects (V2, V4). The floor over its edges in the lit frame is lighting's hard
  check LH4 (`Docs/ArtStandards.md` §2 EA3): read its `bands_check.txt` and the captures, and note any view where it fails
  or where it passes by a means that breaks the art (a fill on the walls, a floor washed flat).
- Materials read as authored: wet surfaces catch highlights in the walk core; dry surfaces don't look wet; no material
  looks lit or glowing in shadow (the test from Sannikov's 2019 renderer talk; V3).
- Every light socket placed on a prop is used or consciously skipped, its object's `Lights` block naming it
  (`boundaries.md` §2, `kit.md` K15); no mist sheet or shaft card stands in the zone (K16: the fog is the area's).
- Fog and grade don't flatten the floor-edge split or hide the hook.

**In technical art's features** (the roof fade, the see-through cut, the graphs and materials built for what the look
needs): each meets its acceptance test, and none changes how a material reads at the game camera. A graph or template
that changes the look is technical art's to fix, never something to work around silently. There are no occluder fades
or reveals to check: PoE2 has none and neither do we (`kit.md` K22).

## 4. Scoring your own work first

Run `templates/review_checklist.md`, score the work on §1 and fix the top gaps. The self-score is recorded in the
checklist; the judge never sees it.

## 5. Pairwise judging: both orders, every time

When two versions compete (two methods, two tools, two revisions of a piece), the comparison is run **twice, by
independent judges, once in each order**, and the result is the mean of both runs. In our method test the judges
preferred the version they saw second in **5 of 6** pairwise runs
(`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md` §3); vision judges flip about 26 % of
pairwise verdicts with the order (the modelling-methods research,
`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §5). A result where the order decided each run is
reported as **inconclusive**, never as a win. Write both orders' scores and the mean, as the method test's table does
(`form-sources.md` FS7). A single scored capture against the rubric (§1) needs no second order; a revision scored
worse than the one before it is reverted.
