# Licensing, copyright and disclosure

This file comes from the studio's tool-choice research, `Docs/Studio/research/imagegen/B_tool_choice_report.md` in the
game repository (its section "Only Apache, MIT and paid-API outputs belong in the shipped build"; its own sources are
linked there). Unless a sentence says otherwise, every statement about a licence, a ruling or a platform rule below is
that report's reading of its sources, not something we verified again. It is research, not legal advice. The game's
licence rules are in `Docs/Assets.md` §1 and `Docs/Direction.md` ("Standing rules"), and anything new is George's
decision.

## 1. What may make an image that ships

**Rule:** a shipped image may come only from a paid or plan-covered hosted service, or from Apache- or MIT-licensed
local models and tools. **One non-commercial component anywhere in a workflow taints everything it produces.**

| Component | Licence | For shipped assets |
|---|---|---|
| OpenAI (Codex built-in tool, API) | Rights in output assigned to the user (consumer Terms and business Services Agreement); output indemnity only for API / Enterprise / Edu, not consumer plans | Yes |
| Google Gemini API | Google claims no ownership; SynthID watermark; indemnity only on Vertex AI | Yes |
| Qwen-Image, 2512, Edit-2509/2511, Layered | Apache 2.0 | Yes |
| Qwen-Image-2512 and Z-Image Fun ControlNet Unions | Apache 2.0 | Yes |
| Z-Image-Turbo; FLUX.2 [klein] 4B and 4B Base | Apache 2.0 | Yes |
| BiRefNet; SeedVR2 | MIT; Apache 2.0 | Yes |
| DeepBump, Materialize | GPL-3.0 tool code (covers the code, not the textures) | Yes, used as tools |
| SDXL | CreativeML Open RAIL++-M | Read the licence text first |
| FLUX.1 / FLUX.2 [dev], Fill/Depth/Canny/Redux/Kontext [dev], klein 9B | FLUX Non-Commercial | **No**, without a BFL licence |
| Qwen-Image-2.1 | Qwen Research License | **No** (tempting: native RGBA, masks, 2K) |
| RMBG-2.0; SUPIR; 4x-UltraSharp; Ubisoft CHORD | CC BY-NC 4.0; non-commercial; CC BY-NC-SA 4.0; research-only | **No** |
| Hunyuan3D-2mv | Excludes the EU, UK and South Korea by territory; claims no rights in outputs | Its meshes are starting material only, reworked through the conform step, never shipped as they are (`Docs/Assets.md` §1a, which also records the ruling that it may be used) |
| Midjourney | Users own assets; public by default below Pro; automation banned | Not in the pipeline (manual only) |

Before a new model or tool enters a workflow, it is added here with its licence and source. Whether it is allowed is
George's decision, and once allowed it belongs in `Docs/Assets.md`'s licence rules.

## 2. Copyright

- The US Copyright Office: "the mere provision of prompts" does not make AI output protectable; human-authored
  content perceptible in the output, and creative selection, arrangement or modification, can be. *Thaler v.
  Perlmutter*: cert denied 2 March 2026.
- So a raw generated texture shipped unchanged can be lifted from the build and reused by anyone. Hand-painted fixes,
  compositing, and George's own sketches as inputs earn thin protection. **The ledger records the human steps** for
  every shipped file (`ledger.md`: `postprocess` and the `Docs/Assets.md` row).
- OpenAI bars using output "to develop models that compete with OpenAI": train any style LoRA on local outputs only.

## 3. Steam's AI-disclosure rule

- Valve's 16 January 2026 clarification: disclosure covers AI content that "ships with your game, and is consumed by
  players", plus marketing materials; behind-the-scenes efficiency tools are excluded.
- For us: **textures, decals and foliage cards that ship (the tileable-texture, decal-atlas and foliage-card recipes)
  must be disclosed**, and so must any AI art in capsules or trailers. Moods, kit sheets, multi-views, image-to-3D
  input views, clutter references and targets are reference only and are not disclosed content.
- Steam's Pre-Generated category also promises no "illegal or infringing content": the guard against copied assets
  (`quality.md` §3) protects that promise. Keep the `Docs/Assets.md` §5 rows complete, so the disclosure form can be
  filled from them.
- Accurate disclosure is the cheaper defence: the Indie Game Awards rescinded Clair Obscur's awards over shipped AI
  textures after a no-AI affirmation.
- EU AI Act Art. 50 targets providers' machine marking and deepfake labelling; leave C2PA and SynthID marks intact.

## 4. Inputs

- Every service requires the user to hold rights to uploaded inputs. Other games' screenshots stay in the
  `lighting_quality` role only (`consistency.md` §3); never image-to-image or edits from other games' frames, or from
  PoE2's extracted files, for anything that ships.
- On a ChatGPT plan, conversations may train OpenAI's models unless training is turned off in data controls:
  unreleased greybox captures pass through the built-in tool, so whether to turn it off is George's setting to choose.
