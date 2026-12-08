# What the current setup can do (tested 25 Oct 2026)

The setup tested: Codex CLI 0.163.0, signed in with a ChatGPT plan, no API key. Codex's orchestrating model was
`gpt-6.1-sol` (its session log). Images come from Codex's built-in `image_gen` tool. Every test ran through
`Tools/imagegen/gen.py` in the game repository. The raw outputs, prompts and logs were kept in a git-ignored work
folder and are not in the repository; the write-up is `Docs/Studio/research/imagegen/B_recipe_tests.md` §1, with
copies of the images in `B_images/` beside it.

Unless a sentence says otherwise, every statement here was measured in that test. A Codex update can change any of
them: see "Re-test" at the end. Where a statement is OpenAI's own (its docs, or the image skill bundled with Codex) or
only our reading, the sentence says so.

## 1. The tool's interface

Codex quoted its tool's schema:

```ts
image_gen.imagegen({
  prompt: string,
  referenced_image_paths?: string[] | null,     // local files; at most 5 (hard error above 5)
  num_last_images_to_include?: number | null,   // images already in the conversation; at most 5
  transparent_background?: boolean,             // default false
})
```

- **No size, quality, model, seed, `n`, mask, output-format or compression parameter.** Everything else goes in the
  prompt.
- Outputs land in `~/.codex/generated_images/<thread id>/exec-<uuid>.png`. `gen.py` copies them into the work folder
  under versioned names. Never leave an asset only in Codex's folder (the bundled skill says the same).
- Codex itself may rewrite a prompt before calling the tool: its bundled skill tells it to "augment" prompts. `gen.py`
  tells it to pass the prompt verbatim and checks the exact call in Codex's session log
  (`~/.codex/sessions/.../rollout-*<thread>.jsonl`): verbatim in 18 of 18 logged calls.
- One call takes 37–97 s.

## 2. Model

- **Not reported.** The tool schema and Codex's instructions name no model. The PNG's C2PA manifest (chunk `caBX`)
  says `softwareAgent: ChatGPT`, `version: gpt-image`, signed by "OpenAI Media Service API".
- Its behaviour fits Images 2.5 rather than `gpt-image-2`: real alpha works, and OpenAI documents transparency as
  unsupported on `gpt-image-2` and supported on the 2.5 models; OpenAI also says 2.5 is rolling out to Codex. That the
  model is 2.5 is our inference. Treat the model as unknown and log it as "unreported".
- Against that inference: an open Codex issue (#28723, since 16 June 2026) and a community thread report that the plan
  path labels its outputs `gpt-image-2-codex` at `size=auto`, returns the same ~1.5 MP sizes we measured (1254x1254,
  1672x941), and "hardcodes gpt-image-2" rather than the 2.5 models. OpenAI has not replied there. These are community
  reports, known to us through the tool-choice research. Our real alpha contradicts the gpt-image-2 part; the size cap
  matches exactly. Either way **no prompt wording recovers the resolution**: it is the account path, not the model.
- Every output carries C2PA metadata (measured: in 151 of 151 past outputs) and, per OpenAI, an invisible watermark.

## 3. Size

The output size is chosen by the model from the aspect the prompt asks for, at about **1.57 megapixels**. Measured on
the test's outputs plus all 151 outputs of 18–22 Oct 2026 in Codex's `generated_images` folder:

| Asked for (in the prompt) | Got |
|---|---|
| 1536x1024 (3:2) | **1536x1024**, exact |
| 1024x1536 (2:3) | **1024x1536**, exact |
| any square (1024 or 2048 or "4K") | **1254x1254** |
| 1920x1088 (16:9) | 1666x944 |
| 3072x2048 | 1536x1024 |
| an edit of a 1920x1080 input | 1672x941 |
| other aspects seen in the folder | 2172x724 (3:1), 1448x1086 (4:3), 887x1774, 1774x887 |

- **Use 1536x1024 or 1024x1536 when the size matters** (target images, a mood over a capture): they come back exact.
  Prepare inputs at that size (crop the capture to 3:2 first: `recipes/target-image.md`).
- Squares are 1254x1254: resize to 1024 (or upscale to 2048) in post. No output above ~1.6 MP is possible.

## 4. Transparency

- `transparent_background: true` gives a **real RGBA PNG** with clean alpha: on the test's valve wheel 56% fully
  transparent, 41.6% opaque, 1.1% soft edge, edges free of fringe on black, white, grey and green.
- Interiors sit at alpha ≈ 0.99 (251–253), not 1.0: clamp with `post.py alphafix` before alpha blending.
- A chroma key (green background, keyed out) is therefore not needed. That route, described in a community write-up,
  stays as a fallback only.
- Tested on a single prop, a decal sheet and a foliage strip: real alpha every time (3 of 3).

## 5. Edits

- An edit of a game-camera capture that changes one thing (the floor's material) **keeps framing and geometry**:
  structural edge agreement 0.91 (`check.py framing`; an unrelated image scores 0.16), walls, kerbs, the figure and
  its shadow unmoved, mean difference outside the floor under 0.02.
- A 1920x1080 input comes back at 1672x941 (same aspect, smaller); a 1536x1024 input comes back at 1536x1024.
- Edits re-encode the whole image: pixels outside the changed area differ slightly (mean ≈ 0.01). Composite onto the
  original where pixels must stay identical (OpenAI's prompting guide gives the same advice).
- A full re-material and re-light of a capture (the target-image recipe) holds the walls, kerbs and figure but drops
  the old cast shadows: edge agreement 0.47–0.65.

## 6. Several input images

- **At most 5** `referenced_image_paths`; 6 or more is a hard error and no image is made (16 refused, 8 refused).
- With 5 numbered inputs, all 5 were used, in order, with their colours and shapes.
- So: one image to keep (the capture or the approved view) plus at most 4 references.

## 7. Masks

- **No mask parameter.**
- A mask passed as a second image (magenta = the only area to change) works as **guidance**: the change landed in the
  region (a drain grate) and the rest stayed (mean difference 0.01 outside), but the object overran the region's edge
  and did not fill it.
- For an exact region, composite: take only the masked area from the edit with a feathered mask (`post.py composite`).
  This fails when the model has repainted the whole image and moved things (the texture seam test: ghosting):
  `postprocess.md` §1.

## 8. What the API path would add (not set up)

According to OpenAI's docs and Codex's bundled skill, the API (`OPENAI_API_KEY`, billed separately under OpenAI's
Business Terms) or Codex's bundled `scripts/image_gen.py` adds:

- exact sizes up to 3840 px on a side (multiples of 16, up to 8.3 MP): 2048x2048 textures, 2560x1440 sheets;
- `quality` (`low` … `max` on 2.5) and a chosen model (Flare for speed, Sunburst for precise edits);
- a real mask (PNG alpha, same size as the input; still guidance, not a hard edge);
- up to 16 input images; `n` up to 10 variants per call; `output_format` and compression.

**What needs it:** textures at 2048 without upscaling; 2560-wide kit sheets; more than 5 references per call; true
masked edits; unattended or high-volume runs. **What doesn't:** six of the eight recipes tested on 25 Oct 2026 reach a
usable result on the current plan at 1.57 MP; the two stalls are model limits a key doesn't obviously fix
(`B_recipe_tests.md` §3). When to switch, and how: `fallbacks.md` §2. Adding a key is George's decision, and he
enters it himself.

## 9. The terms

OpenAI's consumer Terms of Use forbid "automatically or programmatically extract[ing] data or Output", while Codex
documents `codex exec` for scripted, non-interactive runs, and `gen.py` runs `codex exec`. OpenAI's own Codex
non-interactive docs add that **"API keys are the right default for automation"**, and say to treat `auth.json` like
a password (https://learn.chatgpt.com/docs/non-interactive-mode, read through the tool-choice research).

This is George's decision, and it stands as: keep the Codex path for now, and **switch to an API key if generation
ever runs at volume unattended** (`fallbacks.md` §2). Until then, keep runs to what a person would do by hand: one
asset at a time, each reviewed, every call logged. Never use third-party wrappers that reuse the ChatGPT login outside
Codex.

## Re-test

After a Codex update, re-run the six probes (`Docs/Studio/research/imagegen/B_recipe_tests.md` §1 has the questions
and results; the probe prompts were in the git-ignored work folder and are not in the repository) and update this
file and its date.
