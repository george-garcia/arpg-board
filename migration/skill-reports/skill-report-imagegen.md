# Skill rewrite report: imagegen

Old skill: `/tmp/claude-1000/s/031595021090/scratchpad/old-skills/.claude/skills/arpg-imagegen/`
New skill: `/home/george/dev/arpg-board/skills/imagegen/`
The prose gate (`python3 /home/george/dev/arpg-board/checks/prose_gate.py`) passes; it reports nothing under `skills/imagegen/`.
Every number in the old files was checked mechanically against the new skill: none is missing or changed.

## 1. What became of each old file

| Old file | Old bytes | What became of it | New file(s) (bytes) |
|---|---|---|---|
| `SKILL.md` | 16019 | Rewritten. §2 "How to call it" moved whole to `calling.md`. The nine "rules that hold for every recipe" are in SKILL.md in short and in `prompt-rules.md` in full with their evidence, same numbers 1–9; "the multi-view sheet's job has changed" moved to `prompt-rules.md`. The "Never" list is kept in full (8 lines). The fallback summary went to `fallbacks.md` | `SKILL.md` (11834), `references/calling.md` (2603), `references/prompt-rules.md` (4697) |
| `references/capabilities.md` | 8282 | Kept in full, same sections 1–9 and Re-test; tags replaced by plain words; test-folder ids (cap01…cap07) dropped because the work folder is git-ignored and not in the repository | `references/capabilities.md` (8462) |
| `references/consistency.md` | 5495 | Kept in full; the zone folder pointer now names the real worked example in the game repository; one pointer to ArtStandards EA24 added | `references/consistency.md` (6548) |
| `references/fallbacks.md` | 7973 | Kept in full; the "what is set up" statement taken from the old SKILL.md (later than this file) | `references/fallbacks.md` (8698) |
| `references/ledger.md` | 3543 | Kept in full; the lock is described as a record, not a line in a pass log | `references/ledger.md` (4494) |
| `references/licensing.md` | 4436 | Kept in full; Hunyuan3D row aligned with Docs/Assets.md §1a; a Meshy row added from the same page | `references/licensing.md` (5093) |
| `references/postprocess.md` | 7003 | Kept in full; `post.py gain`, `offset`, `composite`, `square` and `blender_views.py` options described from the tools' own usage text (the old file named them only in SKILL.md or in a test) | `references/postprocess.md` (8389) |
| `references/quality.md` | 5360 | Checklist kept in full with every threshold; judging kept as craft (blind, never the prompt, rubric, 8+, three rounds, a stall needs a structural change) | `references/quality.md` (6509) |
| `references/sources.md` | 5114 | Rewritten as a plain list of outside sources, one line each; the tag legend and the S/P/TC/U/H/B numbering are gone | `references/sources.md` (5323) |
| `references/recipes/mood-over-greybox.md` | 4786 | Kept in full | `references/recipes/mood-over-greybox.md` (5166) |
| `references/recipes/kit-concept-sheet.md` | 3953 | Kept in full | `references/recipes/kit-concept-sheet.md` (4132) |
| `references/recipes/image-to-3d-input.md` | 11994 | Kept in full; task ids replaced by "the method test"; the asset workbench removed (it is not in the repository) | `references/recipes/image-to-3d-input.md` (12428) |
| `references/recipes/multi-view-reference.md` | 6132 | Kept in full | `references/recipes/multi-view-reference.md` (6394) |
| `references/recipes/clutter-reference.md` | 3801 | Kept in full | `references/recipes/clutter-reference.md` (4030) |
| `references/recipes/tileable-texture.md` | 4594 | Kept in full; the two seam bars (1.1 here, 1.0 elsewhere) are both kept and the difference is stated | `references/recipes/tileable-texture.md` (5064) |
| `references/recipes/decal-atlas.md` | 3853 | Kept in full | `references/recipes/decal-atlas.md` (4005) |
| `references/recipes/foliage-card.md` | 3023 | Kept in full | `references/recipes/foliage-card.md` (3238) |
| `references/recipes/target-image.md` | 4586 | Kept in full; the lock and "show George" restated as whose call it is | `references/recipes/target-image.md` (5017) |

No file was dropped. No templates existed in the old skill, and none were added.

## 2. Belongs in a game page

Facts the new skill still carries because no game page holds them (or holds them only in a research note):

| Fact | Where it is in the skill | Page I would put it in |
|---|---|---|
| What may make an image that ships: only paid or plan-covered hosted output, or Apache/MIT local models; the per-model licence table (Qwen, Z-Image, FLUX, RMBG-2.0, SUPIR, SDXL, Midjourney, Gemini…) | `references/licensing.md` §1 | `Docs/Assets.md` §1 (Licences). Today it is only in the research report `Docs/Studio/research/imagegen/B_tool_choice_report.md` |
| Steam's AI disclosure: shipped generated textures, decals and foliage cards must be disclosed; references are not | `references/licensing.md` §3 | `Docs/Assets.md` (intro or §5), or `Docs/Direction.md` "Standing rules" |
| The form of a `Docs/Assets.md` §5 row for a generated image (what the Source URL column holds; prompts of shipped files copied to `Tools/imagegen/prompts/<zone>/`) | `references/ledger.md` §3 | `Docs/Assets.md` §5 (as §2a does for derived pieces). The `Tools/imagegen/prompts/` folder does not exist yet |
| The standing decision: keep the Codex plan path; switch to an API key if generation runs at volume unattended; one reviewed asset at a time | `references/capabilities.md` §9, `fallbacks.md` §2 | `Docs/Direction.md` "Standing rules" (today only in `B_recipe_tests.md` §4) |
| Meshy is the image-to-3D tool in use, to be tested against Hunyuan3D again before its subscription renews | `recipes/image-to-3d-input.md` status, `fallbacks.md` | `Docs/Assets.md` §1a |
| A zone's look-development files: `style_vN.txt`, `board/` (b<N>_ project, q<N>_ other game), `board.md` | `references/consistency.md` §1 | `Docs/Content.md` or `Docs/Project.md` (wherever the zone folder layout under `Docs/Act 1 scenes/<zone>/` ends up being described; no page describes it today) |
| The Culverts' measured value bands: lit p50 ≈ 11, p95 ≈ 50, chroma ≈ 8 (uncalibrated tolerance ±6 / ±15); soot-dark brick albedo p50 25–35 (one test) | `references/consistency.md` §4 | the zone's own art page (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/art_bible.md`) or the value rules of `Docs/ArtStandards.md` |
| Capability details not in the research write-up: the other aspect sizes seen (2172x724, 1448x1086, 887x1774, 1774x887), the C2PA chunk name, Codex issue #28723 | `references/capabilities.md` §2–3 | `Docs/Studio/research/imagegen/B_recipe_tests.md` §1 |

Stale things I saw in game pages while checking pointers (not changed; read-only):
- `Tools/README.md`'s imagegen paragraph still names `.claude/skills/arpg-imagegen` and the bridge, and still describes `Tools/studio/workbench.py`, which is not in the repository.
- `Tools/imagegen/check.py`'s usage text for `tile` describes an older seam score ("mean jump … 1.0 = invisible, > 1.5 = a seam") than its code (wrap jump over the 90th percentile of line-to-line jumps, which is what the skill says); its `alpha` usage text omits the green preview the code writes.
- The tools' docstrings name "skill arpg-imagegen" and cite a decision number.

## 3. Scripts

The old skill has no `scripts/` folder, and `/home/george/dev/ARPG/.claude/skills/arpg-imagegen/scripts/` does not exist. The tools are already in the game repository under `Tools/imagegen/`, so the skill refers to them by repository path and no "(to be moved…)" mark was needed.

| Script | Purpose | Still needed |
|---|---|---|
| `Tools/imagegen/gen.py` | One gpt-image call through `codex exec`, prompt verbatim, versioned output, sidecar JSON and `imagegen_log.jsonl` | Yes (every call) |
| `Tools/imagegen/check.py` | The checks: `framing`, `value`, `tile`, `alpha`, `silhouette`, `similar`, `views`, `parts` | Yes |
| `Tools/imagegen/test_check.py` | Tests of check.py | Yes |
| `Tools/imagegen/post.py` | `quilt`, `offset`, `composite`, `delight`, `square`, `alphafix`, `gain`, `mask2alpha`, `split`, `atlas` | Yes (`offset` only serves the failed model-repair route) |
| `Tools/imagegen/derive_maps.py` | Height, normal and mask maps from one seamless albedo | Yes |
| `Tools/imagegen/blender_views.py` | Silhouette or shaded renders of a mesh from the views' cameras and the game camera, in Blender | Yes (the check of any modelled piece) |
| `Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/scripts/meshy_mv.py`, `hunyuan_mv.py` | Send four views to Meshy / Hunyuan3D-2mv | Yes, and they sit in a test folder: candidates to move into `Tools/meshy/` and `Tools/hunyuan/` |

Codex is installed on this Linux machine (`~/.local/bin/codex`), and gen.py looks for `codex` first. The capability numbers were all measured on the Windows desktop on 25 Oct 2026; the six probes have not been re-run here, and the probe prompts were in the git-ignored work folder, which is not on this machine.

## 4. Could not resolve, and contradictions

Citations whose rule I could not fully recover:
- **The stall rule.** Old `quality.md` line 34 and `SKILL.md` line 158 say only "the stall rules are PIPELINE §6's". The deleted page is gone, so the skill keeps what the old files themselves state (8 or more passes, at most three rounds, a stall needs one structural change) and describes a stall by the tests' own examples (6.7 → 6.8, 7.0 → 7.1). The exact definition of a stall is not recovered.
- **"The rows of 20–22 Oct 2026"** (old `ledger.md` line 46, `sources.md` line 27): `Docs/Assets.md` §5 has no generated-image rows today. The row format is kept from the old example; the pointer is dropped.
- **Environment art's files** (old cites `kit.md` K18, `metrics.md` §1, `form-sources.md`, `materials-ground.md` M14, `review.md` A10): the environment art skill is not in `arpg-board/skills/` yet, so the skill says "environment art's conform step" in words and points at `Docs/ArtStandards.md` EA29 and `Docs/Assets.md` §1a/§2a. The cross-references can be restored once that skill exists.

Contradictions between old files:
- **Seam score bar:** `quality.md` line 16 and `postprocess.md` line 21 say seam_score ≤ 1.0; `recipes/tileable-texture.md` lines 34 and 42 say ≤ 1.1. Both numbers are kept, and the recipe says they have not been reconciled.
- **Status lines against test sections:** mood (line 5 "works in one round", line 55 "works in 2 rounds"), kit sheet (line 5 "one round", line 50 "3 rounds"), target (line 5 "one round", line 50 "3 rounds"), foliage (line 4 "one round", line 44 "2 rounds"), multi-view (line 11 "works after two rounds", line 54 "stalled at 6.8"). The new status lines say "works" or "stalled" without a round count; the test sections keep their counts.
- **What is set up:** `fallbacks.md` line 6 "None of them is set up yet"; `SKILL.md` line 129 "Meshy and Hunyuan3D are set up". The later statement is used.
- **"Eight recipes":** the tests of 25 Oct 2026 covered eight; the skill now has nine (image-to-3D input was added on 16 Nov). The skill says "six of the eight recipes tested on 25 Oct 2026".

Contradictions between the old skill and a game page:
- **Hunyuan3D meshes:** old `licensing.md` line 25 ("Reference meshes only") and `fallbacks.md` line 31 ("a modelling reference, never shipped as-is") against `Docs/Assets.md` §1a (generated meshes are starting material, reworked through the conform step) and its line 691 (a conformed Meshy wheel ships). The skill follows `Docs/Assets.md`.
- **The asset workbench:** old `image-to-3d-input.md` lines 15, 70, 91 and 130 lean on `Tools/studio/workbench.py`; it is not in the repository. "The approved concept" is now "a concept the calling craft has judged on-look", and "within 15 % (the workbench's size_tolerance)" is "the tool's bar" (check.py's own 15.0).
- **Camera:** the old mood recipe's "20.1 m from a look-at 1 m up with a 1.39 m lead-in" and technical art's "21.4 m from a look-at on the ground 0.51 m toward the camera" are the same eye in two parametrisations (level design's `camera.md` §1 shows the conversion). Not a contradiction; the numbers are kept and the recipe points at `IsometricCamera` and `Docs/Reference/PoE2/rendering.md`.

Small editorial calls worth knowing:
- A Meshy row was added to the licensing table, from `Docs/Assets.md` §1a; the old table had none although Meshy is the tool in use.
- "ComfyUI portable or desktop build" became "a fresh ComfyUI install" (the portable build is Windows-only). "A blockout reference made in Texas is fine" is kept.
- `build_valve_v2.py` (old `fallbacks.md` line 32) is not in the repository; the sentence now says "with a build script for the blockout".

## 5. Dropped as process

- "Read CLAUDE.md first", "then Docs/Studio/PIPELINE.md (§6 judges, §8 which rule wins)", and every later pointer to either.
- The origin-tag legend and every tag (DEV, OBSERVED, COMMUNITY, INFERRED, PROJECT), the [S#], [P#], [TC], [A], [U], [H], B § citations. Their meaning is now in the sentence.
- Decision numbers, task ids and dated attributions ("George, 25 Oct 2026", and so on). The decisions themselves are stated plainly as George's.
- "Preloaded by environment art and lighting", the trigger-word list, "the specialist who preloads this skill".
- "George decides at the gate", "needs George's go-ahead", "stalled: needs George", "then report": restated as whose decision a thing is (a target, money, keys, a new tool).
- "A fresh judge agent (clean context, never a fork)": kept as blind judging by a reader who has not seen the prompt.
- "A line in the zone's pass log (20_env/ or 30_light/) … who approved it": kept as the lock's record and whose call it is.
- "Owned by environment art" as a write permission on `<zone>/20_env/lookdev/imagegen/`: kept as "the zone's look is environment art's to state".
- "In the same commit": kept as "together with the file", which is `Docs/Assets.md`'s own rule.
- "Hand on" as a step: kept as what a finished view set consists of.
- The bridge, "a cloud session has no way to it on Linux", the bridge's Python and Pillow note.
- "If George approves it" for a new tool: kept as George's decision.

Nothing in that list carried a craft rule, number or check that is not still in the skill.

## 6. Counts

- Old: 18 files, 109947 bytes (1,414 lines).
- New: 20 files, 122124 bytes. Two files are new by splitting the old SKILL.md: `references/calling.md` and `references/prompt-rules.md`. SKILL.md is 155 lines.
