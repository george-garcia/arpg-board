# Consistency: style block, reference board, value band

gpt-image has no seed (OpenAI's API reference) and its outputs vary run to run (OpenAI's prompting guide).
Consistency comes from fixed inputs: the same words, the same reference images, the same measured numbers, every call.

## 1. Where it lives

One folder per zone, inside the zone's folder in the game repository (`Docs/Act 1 scenes/<zone>/`). The zone's look
is environment art's to state, so the style block and the board are environment art's; lighting reads them.

```
style_v1.txt        the style block (versioned: a change makes style_v2; old outputs keep their version in the ledger)
board/              the reference board images, each named by role: b<N>_<what>.png (project), q<N>_<what>.png (other game)
board.md            one line per board image: file, source, role it may take, date added; the measured value band
```

A worked example is in the game repository: the Waterlogged Culverts' environment-art test,
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/lookdev/imagegen/` (`style_v1.txt`, `board/`, `board.md`, its
prompts and its call log).

## 2. The style block

- 60–100 words, pasted **verbatim** into every prompt through `{{STYLE}}` (`gen.py --style-file`). OpenAI's prompting
  guide: "build one reusable reference, repeat its defining traits in every prompt".
- **Qualities only:** the realism level, the materials and their wear, the lighting model (key, fill, practicals,
  haze), the palette in words, the value statement ("mostly low-key; brightest only at light sources and wet
  highlights"), and "no text, no logos, no UI". This list is our own reasoning.
- **Never** a game, franchise, studio or artist name. This is our own guard against copying.
- It describes the zone's look as the calling craft and George set it. This skill doesn't invent a look.
- Example (the Waterlogged Culverts recipe test, style_v1, 25 Oct 2026; it gave on-palette moods and sheets):

> a real-time 3D frame from a dark, grounded action RPG, physically based materials, heavy realistic wear.
> Soot-darkened brown-grey brick with deep crumbling lime mortar, dressed grey stone kerbs, riveted iron gone
> rust-brown, wet stone catching thin specular edges, green-black damp and moss only in joints and at the waterline,
> deep teal water. Light: dark overall; cold blue-white daylight shafts from grates high above; small warm orange
> candle and lantern pools; cool bounce off the water; light haze. Values mostly low-key, brightest only at light
> sources and wet highlights. Muted, desaturated palette apart from the teal water and the warm flames. No text, no
> logos, no UI.

- Recipes that make neutral references (textures, decal masks, foliage cards, orthographic views, clutter sheets) take
  only the **material** words from the block, not its lighting: those need flat light. This is our reasoning; in the
  tests, flat-lit prompts without the block gave clean references.

## 3. The reference board

- 6–12 images per zone, each with a **role** it may take: `palette_value`, `materials`, `lighting_quality`,
  `camera_layout`, `subject`. Feed 1–3 per call, each with its role written in the prompt. OpenAI's prompting guide:
  a style image given a specific job works better than "in this style".
- **Project images first:** outputs already judged on-look, and the zone's concept art
  (`Docs/Act 1 scenes/<zone>/`). The concept art is reference, not a game asset (`Docs/Direction.md`, "Standing
  rules"; the earlier concept art in the zone folders was itself generated).
- **Other games' screenshots** (PoE2 or Diablo IV captures) are allowed as quality and style reference
  (`Docs/Direction.md`, "Standing rules"), with these limits:
  - at most **one** per call, role `lighting_quality` only: "copy its lighting model and density of surface detail,
    never any object, layout or prop from it";
  - **crop out the HUD, minimap, labels and names** before use (in the test, the first PoE2 crop still held two NPC
    name labels and was recropped);
  - never the subject role; never PoE2's extracted files, from the client or any dump of it: screenshots are the only
    PoE2 image an image model sees;
  - replace them with on-look project images as soon as there are enough, so outputs converge on our own look. This
    is our reasoning, from the image-generation research.
- Video frames with watermarks or "NOT FINAL" banners are poor references (low resolution, text): skip them. Seen on
  the Diablo IV frames in `Docs/Studio/research/level-design/frames/` (640x360 with a banner).
- Inputs count against the 5-image limit (`capabilities.md` §6): the edit target plus up to 4 references.

## 4. Value band and palette

- Measure the board, don't guess: `python Tools/imagegen/check.py value <img> --board <b1> <b2> ...` gives CIELAB L*
  p5/p50/p95, mean chroma and a 6-colour palette, plus the output's deltas from the board. Write the band in
  `board.md`.
- Crop black borders and text panels out of board images first: they drag the band down. In the test, the Culverts
  concept map's black surround put 25% of its pixels at L* 0.
- Separate bands for **lit images** (moods, targets) and **albedos** (textures, decals): an albedo is lighter and
  flatter than a lit frame. Our reasoning.
- The Culverts recipe test's band (lit, from the two project images, 25 Oct 2026): L* p5 ≈ 0, **p50 ≈ 11**,
  **p95 ≈ 50**, chroma ≈ 8. The tolerance used was p50 ±6, p95 ±15. The tolerance is uncalibrated: it was set from one
  case, where the mood's p95 came out 13 below the board because it had fewer bright candles, and the judge read that
  as on-look.
- A brick albedo measured L* p50 ≈ 30, p95 ≈ 53, so the albedo band for soot-dark brick is about p50 25–35. This comes
  from one test and is uncalibrated; the material's real band is a matter for technical art's material rules.
- A board of photographs can read brighter than the zone is meant to be; the worked example's `board.md` (§1) records
  such a case and how its tolerance was read.

## 5. Lock what works

When the calling craft judges an output on-look, add it to the board (role `palette_value` or `materials`) and note it
in `board.md`. On-look project images then lead every later call. Our reasoning, in line with OpenAI's "build one
reusable reference".
