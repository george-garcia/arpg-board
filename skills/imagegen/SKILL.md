---
name: imagegen
description: Getting images from gpt-image through Codex's built-in image tool for look development and assets. Covers what the setup can and cannot do, how to call it, the recipes per image type (moods, kit sheets, image-to-3D views, textures, decals, foliage, targets), per-zone consistency, checks, post-processing, the ledger and licensing. Use when briefing, making or judging a generated image.
---

# Image generation

Claude can't paint. **gpt-image is the studio's concept artist and texture painter**, reached through Codex's built-in
image tool. The craft is briefing it, measuring and judging what comes back, and turning the results into game assets.
This skill is a tool used by environment art and lighting (later characters and effects). **It never decides a look.**

## What the craft covers

- What the setup can and cannot do, and what an API key would add.
- Calling it: one call, one image, through the game repository's `Tools/imagegen/gen.py`, every call logged.
- The recipe per image type: a mood over a greybox, a kit concept sheet, image-to-3D input views, a multi-view
  reference, a clutter reference, a tileable texture, a decal atlas, foliage cards, a locked target image.
- Consistency per zone: the style block, the reference board, the measured value band.
- The checks on every output, and how an image is judged.
- Post-processing: seams, de-lighting, PBR maps, alpha, splitting sheets, packing atlases.
- The ledger of generated files, licensing, copyright and disclosure.

What it leaves to others:

- **The look** is the calling craft's: materials, kit and dressing are environment art's, lights, fog and grade are
  lighting's. The style block writes that look down; this skill does not invent one. A target image, how dark a zone
  is, and anything project-wide in the look are George's calls.
- **Whether an output is on-look** is judged by the craft that asked for it, never by this skill.
- **Material templates, import rules and shaders** are technical art's. The **conform step** that turns an
  image-to-3D mesh into a kit piece is environment art's (`Docs/ArtStandards.md` EA29).
- **Money, accounts and keys** are George's: an API key, a paid tool, a large install. He enters every secret himself.

The game's own rules are in its pages and are not repeated here: generated art may ship, other games' screenshots are
reference only, PoE2's files never reach an image model, and secrets (`Docs/Direction.md`, "Standing rules"); the
licences, starting material and the record of every shipped file (`Docs/Assets.md` intro, §1, §1a, §2a, §5). The
research and tests behind this skill are in `Docs/Studio/research/imagegen/`.

## The setup in short (tested 25 Oct 2026; full results `references/capabilities.md`)

- The built-in tool takes only a prompt, up to **5** input images, and `transparent_background`. No size, quality,
  model, seed or mask parameter. The model is unreported (the PNG's C2PA manifest says "ChatGPT / gpt-image").
- Size follows the aspect named in the prompt, at about 1.57 MP: **1536x1024 and 1024x1536 come back exact**; any
  square is **1254x1254**; 16:9 is 1666x944. Nothing larger, and no prompt wording recovers resolution: the cap is
  the plan's account path.
- **Real alpha** with `transparent_background: true` (interiors at about 0.99: clamp them). No chroma key needed.
- An edit **keeps framing and geometry** when the change is narrow; the whole image is re-encoded.
- A mask can only be given as an extra image: it guides, it doesn't bind. Composite for exact regions.
- The Codex path stays while generation is one reviewed asset at a time. OpenAI calls API keys "the right default
  for automation", so generation at volume or unattended needs a key (`capabilities.md` §8–§9).

## Core principles

These hold for every recipe. Each rule's evidence is in `references/prompt-rules.md` under the same number.

1. **Say what the image is for and what stays.** Lead with the use; for an edit, list what must stay identical and
   what changes, then "Do not change anything else."
2. **Targets and moods are real in-engine frames of our game**, never "concept art", a painting or a cinematic.
3. **Hold real proportions.** Real sizes in metres and a 1.8 m figure for scale. Image-to-3D input views are the
   exception: no figure, their scale is the card's metres.
4. **Exact counts need exact words** ("EXACTLY SIX spokes, 60 degrees apart, at 12, 2, 4, 6, 8 and 10 o'clock").
   Count the parts in every output.
5. **A camera change needs a camera example and its consequences**: a game-camera capture as "camera angle only",
   plus what the tilt makes visible. An angle in words alone is ignored.
6. **A target comes before work that costs many hours.** It is a look call, and it is George's.
7. **One change per edit round**; feed the last output back as the input; repeat the invariants every round.
8. **Name orientations, sizes as counts, and the light rig**: flat or vertical for each surface, material scale as a
   count across a known width, heights as multiples of the 1.8 m figure, every light source named and no others.
9. **Don't trust part proportions inside one object.** Counts follow the prompt; the relative size of parts does not.
   Measure the parts; the brief's metres win.

One more from the tests: the model can't repair a seam or measure its own work. Seams, maps, alpha clean-up,
splitting, packing and every measurement are done locally by the tools.

## How to approach a piece of work

1. **Know what the image is for** and pick its recipe (below). The recipe says the inputs, the prompt structure, the
   size, the post-processing and how to judge.
2. **Use the zone's style block and reference board** (`references/consistency.md`). If the zone has none, the look
   has not been stated yet: that comes first, and it is not this skill's to make up.
3. **Prepare the inputs**: a capture cropped to 3:2 and resized to 1536x1024; board images cropped of borders, HUD and
   labels; each input given one role and a number.
4. **Write the prompt file** from the recipe's structure, with `{{STYLE}}` where the style block goes, and call
   `gen.py` (`references/calling.md`). Independent images run in parallel.
5. **Measure** with `Tools/imagegen/check.py`, then have it **judged blind** (below). Change one thing a round, at most
   three rounds. A stall needs a structural change, not more words: a different route in the recipe, or a fallback
   route (`references/fallbacks.md`).
6. **Post-process** what will be used (`references/postprocess.md`), decide **reference only** or **ships**, and keep
   the ledger (`references/ledger.md`). What ships comes only from paid or plan-covered hosted output or Apache- or
   MIT-licensed local tools, and is disclosed on Steam (`references/licensing.md`).

## Recipes (`references/recipes/`)

| Recipe | For | Tested (blind judge, out of 10) |
|---|---|---|
| `mood-over-greybox.md` | look development over a level-design capture | works: 7.4 → 8.5 in 2 rounds |
| `kit-concept-sheet.md` | a kit family's look and states, to model from | works: 7.0 → 7.75 → 8.2 in 3 rounds |
| `image-to-3d-input.md` | the front, left, back and right views an image-to-3D tool makes a piece's high source from, and their checks | works (16 Nov 2026): views agree within 0.5–3.6 %; parts don't hold the brief, so they are measured and rescaled in the conform |
| `multi-view-reference.md` | the check of a modelled piece against its views' cameras; a modelling reference only for a rare simple prop | stalled at 6.8 as a modelling reference: part proportions don't follow the brief |
| `clutter-reference.md` | walk-over debris to model or decal, top-down and from the game camera | stalled at 7.1: the top-down works; the game-camera view should be a render of the models |
| `tileable-texture.md` | an albedo, made seamless, PBR maps, Unity check | usable: 6.0 → 7.6 in 2 rounds; seams and maps are fixed locally |
| `decal-atlas.md` | grime, streaks, stains packed in an atlas | works as greyscale masks: 7.4 → 8.2 |
| `foliage-card.md` | alpha cards for plants | works: 7.4 → 8.1 |
| `target-image.md` | a locked target the build is judged against | works: 6.0 → 7.1 → 8.0 in 3 rounds |

Moods, kit sheets, views, clutter references and targets are reference only. Textures, decals and foliage cards can
ship.

## How to judge the result

Every output goes through the checks that apply to its recipe (`references/quality.md`):

1. **Fit for purpose**: the right view, scale, isolation, part counts and size.
2. **Framing kept** (edits and moods): the source's edges drawn over the output, structural edge agreement.
3. **Only the asked change**: the difference map against the intended region.
4. **Value band and palette** against the zone's board.
5. **Artefacts**: melted or fused geometry, repeated motifs, text, watermark-like marks, alpha fringe, baked light.
6. **No copied asset**: no logo, glyph, UI fragment or recognisable unique prop or character from another game; dHash
   distance to every input above 10.
7. **The decision**: reference only, ships, or rejected.

Then it is **judged blind**: by a reader who gets the output, the inputs it must be compared with, the recipe's "How
to judge" section and the check numbers, and **never the prompt**. The judge scores out of 10 and ranks every gap. 8
or more passes.

## Never

- Never add, read, print or ask for an API key. Whether to use the API path is George's decision, and he enters a
  key himself.
- Never feed PoE2's extracted files to the model; never name a game, franchise or artist in a prompt; never give an
  other-game screenshot the subject role.
- Never let a generated image ship without a check pass and a ledger row.
- Never overwrite an output or a locked target; iterations make new versions.
- Never drop an image-to-3D mesh in as it is. Meshy, Hunyuan3D and other image-to-3D tools may take our images; the
  meshes they make are starting material, reworked through the conform step (`Docs/Assets.md` §1a).
- Never put a non-commercial model or tool (FLUX [dev], Qwen-Image-2.1, RMBG-2.0, SUPIR and the like) in a workflow
  whose output ships (`references/licensing.md`).
- Never take the model's word for a size, a count, a seam or an alpha: measure it.
- Never call a target or a mood on-look from inside this skill: the craft that asked for it judges that, and a target
  is George's decision.

## Which reference to read for what

| For | Read |
|---|---|
| What the tool takes and returns: interface, model, sizes, alpha, edits, inputs, masks; what the API adds; the terms | `references/capabilities.md` |
| The `gen.py` call, prompt files, input numbering, what it writes, where work files go | `references/calling.md` |
| The nine prompt rules with their evidence; the multi-view sheet's changed job | `references/prompt-rules.md` |
| One image type: inputs, prompt structure, size, post-processing, how to judge, failures, its test | `references/recipes/<recipe>.md` |
| The style block, the reference board, the value band, locking what works | `references/consistency.md` |
| The checklist with thresholds, blind judging and its rubric, the guard against copied assets | `references/quality.md` |
| Seams, de-lighting, PBR maps, alpha, sheets and atlases, views into Blender, where outputs go | `references/postprocess.md` |
| The work log's fields, input roles, a locked target's record, the row for a shipped file | `references/ledger.md` |
| What may make an image that ships, copyright, Steam's disclosure rule, rights in inputs | `references/licensing.md` |
| When the built-in tool isn't enough: mesh first, an API key, local depth and edge control | `references/fallbacks.md` |
| Where the rules come from | `references/sources.md` |
