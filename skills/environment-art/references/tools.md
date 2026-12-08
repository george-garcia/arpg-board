# The craft's scripts

The scripts are in the game repository at `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/` (to be moved into the game repo's Tools/). None is part of this
skill. Each is named here with what it does; the rule it serves is in the reference named. Validators, fades and
budgets are technical art's tools, not these.

| Script | What it does | Rules |
|---|---|---|
| `kit/parts.py`, `kit/culvert.py` | The generator library: a parts API that lays a kit piece out as named parts with exact boxes on the 2.5 m module, in pure Python with no Blender, and the culvert family's generator on it. Tests in `kit/tests/` | `form-sources.md` FS2 |
| `kit/conform_step.py` (Blender), `kit/conform_checks.py` | The conform step for any form source, and its numbers in pure Python so they are tested (texel density, slivers, part sizes against the brief, triangle ratio, the sliver repair). Tests in `kit/tests/` | `form-sources.md` FS6; `kit.md` K12 |
| `camera_worksheet.py` | The camera numbers: what the play camera shows of the ground, of each face direction and of small detail, at the min-spec render resolution and at the output resolutions. Re-run when the camera changes | `metrics.md` §1–§2 |
| `value_band.py` | The value checks: Rec.709 luma percentiles of marked regions in captures, target images, boards and concept sheets, with a CSV and a greyscale copy. With `--masks` it reads each capture's floor, edge and background mask (cast from the camera by the scene builder) and fails A4's 10% split | `readability.md` V1–V4; `review.md` A4 |
| `game_camera_preview.py` (Blender) | A piece at the game camera beside the 1.8 m figure, with two-value game and plan silhouettes, at each allowed rotation, and its triangle, size, part and material counts | `kit.md` K9, K10 |
| `silhouette_diff.py` | Two such previews compared: overlap, changed pixels, none moved more than 1 px. Tests in `tests/` | `form-sources.md` FS6 |
| `material_board.py` (Blender) | The material set board: every material of a zone's set side by side under a neutral sun, from the game camera beside the figure, with a greyscale copy. A preview only: the value band is read in the Unity showcase under lighting's review rig | `materials-ground.md` M1, M2 |
| `corner_masks.py` | The zone's corner mask atlas for its per-corner floor, in PoE2's layout: our own eroded masks measured against PoE2's, held to `GroundCornerAtlas.Check` line for line, with PoE2's chooser, sampler and lerps ported. `--sheet` lays fields of cells and lone corners; `--stats` prints the measures. Tests in `tests/` | `materials-ground.md` M16 "The corner atlas" |
| `variant_masks.py` | The mask atlas of an earlier variant floor that no floor reads now. Kept only for the noise and PNG helpers `corner_masks.py` takes from it. Tests in `tests/` | — |
| `dress_seed.py` | The dressing checker over the zone generator's own placements; it places nothing, because the generator does. It checks the spec of a zone's environment terrain folder (S8's builds a class ships, K3's broken states within 25% of a set's weight, D10's footprints and K20's hulls, PoE2's numbers for the `.ddt` and `.dct`, C4 and C11) and each seed's dump from `terrain make-dressing <zone> --lay` or `terrain lay --dump` (every piece a build of a family, every hulled build stamped, random doodads apart by their clear radius and spacing, no group-8 point under a walk hull, C5's authored pieces a screen). `--report` shows every layer per seed and per screen, each family's placements and broken share, and the mirrored share. Tests in `tests/` | `dressing.md` S8, S12–S13, D7–D10; `kit.md` K3, K20; `review.md` A2, A11 |
| `poe2_hulls.py` | PoE2's walk and projectile hulls on its dressing builds, by size, height, kind and layer, from the `.ao` files under a `metadata/terrain/` that `Tools/poe2/poe2_client.py --out` wrote, joined with the dressing survey's `builds.csv`: the evidence for K20. Tests in `tests/` | `kit.md` K20 |
| `clip_checks.py` | A walking clip's frames, for testing a feature against its clip test: one-frame glints, wet beside a dry twin over the whole frame, aligned strips for the eye. Check the recording camera's anti-aliasing first | `foliage-water.md` W6 |
| `floor_checks.py` | A walking clip's frames put back onto the floor, for testing a ground feature: pixels with no ground colour, the walk laid flat as a top-down picture, and what the route's wear changed, a splat texel at a time | `materials-ground.md` M6 |

`clip_checks.py` and `floor_checks.py` read the frames that technical art's clip recorder leaves
(`Tools/perf/make_clips.ps1`, run on Windows, where look calls and performance are judged).
