# Calling the tool

One call makes one image. Every call goes through `Tools/imagegen/gen.py` in the game repository, on a machine where
the Codex CLI is installed and signed in. It uses and reads no API key.

```
python Tools/imagegen/gen.py --out Tools/imagegen/work/<zone>/<recipe> --name <asset_id> \
    --prompt-file <prompt.txt> --style-file <zone style_vN.txt> \
    --image <capture.png>=camera_layout --image <board image>=palette_value [--transparent] [--recipe <slug>] \
    [--n 1] [--timeout 900]
```

## What it does

- It runs `codex exec` read-only and tells Codex to call `image_gen` once with the prompt **verbatim**.
- It copies the result to `<out>/<asset_id>_v<K>.png`. It never overwrites: K is the next free number.
- It writes the sidecar `<asset_id>_v<K>.json` (the prompt, the inputs with their hashes and roles, the size, the
  alpha, the Codex thread, the exact tool call, `prompt_verbatim`) and appends one line to
  `<out>/../imagegen_log.jsonl`. The fields are in `ledger.md` §1.
- It imports Pillow before anything else, so a missing Pillow fails before a generation is spent. The tools need
  numpy and Pillow (`blender_views.py` runs inside Blender).

## Prompt files and the style block

- Prompt files live beside the outputs (`<out>/prompts/` or the work folder's `prompts/`), versioned (`_v1`, `_v2`).
- `{{STYLE}}` in a prompt is replaced by the zone's style block (`consistency.md` §2), given with `--style-file`. A
  prompt that has `{{STYLE}}` and no style file stops the call. The block's version is logged.

## Input images

- Inputs are given as `--image <path>=<role>`, at most 5 (`capabilities.md` §6). The roles are listed in `ledger.md`
  §1.
- They are numbered in the order given. The prompt says "Image 1 = …, Image 2 = …" with **one job each**: OpenAI's
  prompting guide says a reference image given a specific job works better than "in this style".

## Running several

Runs are independent: launch several in parallel, one per asset. Each takes about 40–100 s.

## Where files go

- Work outputs go to `Tools/imagegen/work/` (git-ignored).
- What ships moves into `Assets/` through post-processing and the ledger (`postprocess.md` §7, `ledger.md` §3).
- A reference image worth keeping (a mood, a sheet, a target) goes into the zone's folder under
  `Docs/Act 1 scenes/<zone>/`, beside the zone's style block and board.
- Outputs keep versioned names, are never overwritten, and never stay only in Codex's folder.

## The checks' tests

`python Tools/imagegen/test_check.py` runs the tests of `check.py` (they need numpy and Pillow).
