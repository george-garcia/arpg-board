# The ledger

Two records, both required. The game's rule is that every generated file that ships is recorded in `Docs/Assets.md`
§5 (`Docs/Direction.md`, "Standing rules"); the work log below is what makes that row possible to write.

## 1. The work log (every call, automatic)

`Tools/imagegen/gen.py` writes, per output:

- `<out>/<asset_id>_v<K>.png` and `<asset_id>_v<K>.json` beside it;
- one line in `<out>/../imagegen_log.jsonl`.

Fields (JSON):

```json
{"asset_id": "wc_brick_albedo_v1", "file": "Tools/imagegen/work/skilltest/r5_texture/wc_brick_albedo_v1.png",
 "sha256": "…", "type": "tileable-texture", "status": "reference_only", "date": "2026-10-25",
 "tool": "Codex built-in image_gen via Tools/imagegen/gen.py", "path_mode": "builtin",
 "model": "unreported (C2PA: ChatGPT / gpt-image)", "codex_cli": "codex-cli 0.163.0",
 "codex_thread": "01a1…", "codex_source": "~/.codex/generated_images/01a1…/exec-….png",
 "settings": {"size_out": "1254x1254", "mode": "RGB", "transparent_background": false, "alpha": null},
 "style_block": "style_v1", "prompt_file": "…/prompts/r5_texture_v1.txt", "prompt_sha256": "…", "prompt": "…",
 "inputs": [{"file": "…", "sha256": "…", "role": "palette_value_project"}],
 "tool_calls": ["const r = await tools.image_gen__imagegen({prompt: …})"], "prompt_verbatim": true,
 "seconds": 60, "postprocess": [], "checks": {}, "verdict": ""}
```

Filled in by hand (or by script) as the image moves on:

- `postprocess`: each step with its arguments, e.g. `"post.py quilt --overlap 0.12 --size 1024"`,
  `"derive_maps.py kind=brick size=1024"`;
- `checks`: the numbers from `check.py` (`edge_agreement`, `seam_score`, `L_p50`, `iou`…);
- `verdict` and `status`: `reference_only`, `locked_target`, `ships`, `rejected`;
- `parent`: the sheet or approved view it came from (e.g. a crop of a kit sheet, a side view made from the front).

**Input roles** (always one of): `camera_layout`, `edit_target`, `subject_<project|approved>`,
`palette_value_project`, `materials_project`, `quality_lighting_<game>_screenshot`, `camera_angle_project`,
`mask_guidance`. The source (project, or which game's screenshot) is part of the role, so provenance can be audited.

When a fallback route is taken (`fallbacks.md`), the ledger line names the trigger that was met. On the API path the
line also carries the model snapshot and `path_mode: "api"`.

## 2. A locked target

A target never changes after it is locked; iterations make new versions. The lock is a record, kept with the zone's
look-development files, of: the target file and its sha256, the source capture and its sha256, the prompt file, the
date, and whose call it was. Whether a target is on-look is the calling craft's judgment (environment art or
lighting), and a target that many hours of work will be judged against is George's decision. These rules come from
the studio's earlier target-image method and the image-generation research.

## 3. `Docs/Assets.md` §5 (what ships)

One row per shipped generated file or set, added together with the file (that page's own rule for every asset). Use
the table's existing columns:

| Asset | Source URL | Author | Licence | Credit needed | Used in | Added |
|---|---|---|---|---|---|---|
| Waterlogged Culverts brick wall (`Act1/WaterloggedCulverts/WCT_Brick_*`) | generated: Codex built-in image_gen (model unreported), 25 Oct 2026, recipe tileable-texture; prompt `Tools/imagegen/prompts/…` (sha256 …); inputs: none; post: post.py quilt 0.12 → 1024, derive_maps.py kind=brick | Codex (ChatGPT) for George | Ours (generated) | No | Drain kit walls | 25 Oct 2026 |

That row is an example of the format, not a row in the page.

- **Source URL** column: "generated:" + tool + model ("unreported") + date + recipe + prompt file + input images +
  the post-processing that made it.
- If an input was another game's screenshot, say so in the row ("inputs: … 1 PoE 2 screenshot, lighting reference
  only").
- Prompts of shipped files are kept in the repository: copy the prompt file from the work folder to
  `Tools/imagegen/prompts/<zone>/` together with the file, because the work folder is git-ignored. That folder does
  not exist in the game repository yet.
- The row records the human steps (the post-processing, any hand fix, any of our own images among the inputs): that
  is what copyright protection of a shipped file rests on (`licensing.md` §2), and what Steam's disclosure form is
  filled from (`licensing.md` §3).
