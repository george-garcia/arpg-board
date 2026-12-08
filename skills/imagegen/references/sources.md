# Sources

The outside sources this skill's rules draw on, one line each. In the references a sentence says in plain words
whether a statement is OpenAI's own, was measured in our tests, comes from the research's reading of other sources, or
is our own reasoning. A quote is verbatim from the source named in its sentence.

Our own evidence is in the game repository: the image-generation research
(`Docs/Studio/research/imagegen/A_image_generation.md`, research date 25 Oct 2026), the capability probes and recipe
tests (`Docs/Studio/research/imagegen/B_recipe_tests.md`, with `B_images/` and the blind judges' verdicts in
`B_judges/`), the tool-choice research (`Docs/Studio/research/imagegen/B_tool_choice_report.md` and
`tool_choice_notes/`), the environment-art method test of 16 Nov 2026
(`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md`) and the modelling-method write-up
(`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md`).

## OpenAI

- "Image generation" guide (models, sizes, quality, transparency, masks, limits): https://developers.openai.com/api/docs/guides/image-generation
- "Image prompting", the GPT Image 2.5 prompting guide (prompt structure, edit invariants, multi-image roles, consistency, failure modes, compositing): https://developers.openai.com/api/docs/guides/image-prompting.md
- Codex's bundled `imagegen` skill, `~/.codex/skills/.system/imagegen/SKILL.md` (the same as openai/codex `codex-rs/skills/src/assets/samples/imagegen/SKILL.md`): built-in against CLI mode, save paths, prompt schema. Read in full from the local copy, 25 Oct 2026
- "Introducing ChatGPT Images 2.5", 8 Sep 2026 (Flare and Sunburst, the rollout to Codex, C2PA and the watermark): https://openai.com/index/introducing-chatgpt-images-2-5/
- OpenAI Terms of Use, effective 1 Jan 2026 (output ownership, the "programmatically extract" clause): https://openai.com/policies/terms-of-use/
- Codex CLI docs (`codex exec`, image input): https://learn.chatgpt.com/docs/codex/cli.md
- Codex non-interactive mode docs ("API keys are the right default for automation"): https://learn.chatgpt.com/docs/non-interactive-mode (read through the tool-choice research)
- Create image edit API reference (model ids, 16 inputs, mask rules, no seed): https://developers.openai.com/api/reference/cli/resources/images/methods/edit/index.md

## Vendors, papers and community write-ups

- D. Vaughan, "Codex CLI Visual Workflows…", 4 Jun 2026 (the chroma-key route, plan limits): https://codex.danielvaughan.com/2026/06/04/codex-cli-visual-workflows-image-input-gpt-image-2-generation-asset-pipelines-v0137/
- Scenario, "Generate Character Turnarounds" (front first, then other views; grid sheets; proportion drift): https://help.scenario.com/en/articles/generate-character-turnarounds/
- Scenario, "AI texture generation" (albedo first, preview the tiling on a mesh, then the maps): https://www.scenario.com/blog/ai-texture-generation
- A. Efros and W. Freeman, "Image Quilting for Texture Synthesis and Transfer", SIGGRAPH 2001: the least-error boundary cut between overlapping patches that `post.py quilt` uses. A known paper, not re-read when the tool was written
- Adobe Substance 3D Sampler, "Image to Material" (map derivation, de-lighting): https://experienceleague.adobe.com/en/docs/substance-3d-sampler/using/filters/tools/image-to-material

## Known only through the tool-choice research

The report links its own sources; we did not read these again.

- The open Codex issue #28723 (since 16 June 2026) and a community thread on the plan path's model label and size cap
- Meshy's guidance on multi-view input (harsh shadows and inconsistent camera distance as the main failures); Polycount and HackerNoon on generated views
- The licences of the local models and tools in `licensing.md` §1 (Qwen-Image and its ControlNet Unions, Z-Image, FLUX, BiRefNet, SeedVR2, DeepBump, Materialize, SDXL, RMBG-2.0, SUPIR, 4x-UltraSharp, Ubisoft CHORD, Hunyuan3D-2mv, MV-Adapter) and Midjourney's and Google's terms
- Arena's image-edit leaderboard (Sunburst 1514, Flare 1481); Google's Gemini image pricing
- The US Copyright Office's position on AI output; *Thaler v. Perlmutter* (cert denied 2 March 2026)
- Valve's clarification of Steam's AI-disclosure rule, 16 January 2026; the Indie Game Awards' rescinding of Clair Obscur's awards
- The EU AI Act, Art. 50
- ComfyUI setup notes for Blackwell cards

## The studio's own earlier method

- The earlier target-image method (retired): real in-engine frames, invariants, real proportions, the target seen by George before long work. Its rules survive only in this skill (`prompt-rules.md` rules 1–3 and 6, `recipes/target-image.md`, the judge's rubric in `quality.md` §2)
- The generated textures, clutter sheets and decal masks made for the zones on 20–22 Oct 2026, before this skill: the evidence that greyscale decal masks and flat orthographic texture prompts worked. Their rows are no longer in `Docs/Assets.md` §5

## Tools the craft uses

- The game repository's `Tools/imagegen/`: `gen.py`, `check.py` (tests in `test_check.py`), `post.py`, `derive_maps.py`, `blender_views.py`
- The Codex CLI with its built-in `image_gen` tool; Blender; Meshy and Hunyuan3D-2mv for image-to-3D (the method test's `scripts/meshy_mv.py` and `hunyuan_mv.py`)
