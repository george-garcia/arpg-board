# Generated images as an input

His conclusion from his 2022 experiments: generated images work best as inputs to a procedural, height-first graph,
not as the whole material. "there is a limit to using bitmaps this way."

## What to generate

- Grunges: "old grungey worn surface, black and white".
- Patterns and ornament: "medieval traditional pattern"; height-like patterns.
- Colour or height hints for a surface.

Ask for square-on, evenly lit, bare subjects. Bring the images into the graph with `file`.

## Choosing candidates

Choose for how well the image makes a material, not for beauty. Reject deep black gaps, flat or blank patches ("no
pixel information") and unnatural flow. Score candidates by measurement: dark fraction, flat fraction (local spread
over a small window) and seam energy. Repair a local fault with a masked re-generation rather than a re-roll.

## Tiling

Offset by half, inpaint a wide band over the seam cross, and composite the generated pixels only inside that mask so
the border stays exact. Inpainting runs outside Houdini: no COP does it. `smoothfill` can fill height only.

## Image to material

- **Colour**: keep it, with its per-pixel variation. A little baked AO in the colour can stay for games.
- **Normal**: keep it. Judge it with displacement off, one frequency band at a time.
- **Height**: rebuild it. "image-derived height is rarely good displacement." When it fails, model the forms
  procedurally (his wood wall: "a mask for the logs and flood-filled some rounded gradients") and keep the generated
  pixels for the surface.
- **Upscale before solving**, knowing the detail underneath is still the original resolution.

## Repairs

- Shadow holes: mask dark colour × low height, fill with offset copies of real texture plus a noise normal. Never
  leave them pure black.
- Flat patches: texture every flat blob in both colour and normal.
- Then run the material through the same height chain, grime, roughness and judging as any other.

His bar for these was "if you were to walk past this wall in a video game you probably wouldn't notice"; ours is the
game check in `judging.md`.
