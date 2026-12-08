# Recipe: locked target image

**For:** the image a build is judged against. Environment art or lighting may lock one for its own part of the look.
It is made from a real game-camera capture, so the judge compares like with like. Reference only; locked, never
edited.
**Status:** tested 25 Oct 2026, works: framing and geometry held; the relight removes old cast shadows
(`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.8). It comes from the studio's earlier target-image method, the
image-generation research and OpenAI's prompting guide.

## Inputs

1. **Image 1 = `edit_target`**: the current Unity game-camera capture, cropped to 3:2 and resized to **1536x1024**
   (the exact size comes back; a 1920x1080 input comes back at 1672x941: `capabilities.md` §3). Keep the uncropped
   capture too.
2. Optional **Image 2 = `palette_value_project`**: the zone's concept art or on-look mood ("palette, value and
   materials only; copy no object or layout").

## Prompt structure

```
Use case: precise-object-edit (locked target image: a real in-engine frame of our game, not concept art or a painting).
Input images: Image 1 = the current game-camera capture of our game: keep it exactly. Image 2 = … palette only.
Edit Image 1. Change only <the materials / the lighting / one named thing>:
- <surface> becomes <material>; …
- the lighting becomes <key light and its direction, practicals, colour temperatures>;
Keep exactly: the image size, camera angle and position, framing, horizon, every edge of <the walk, the kerbs, the
walls>, the <figure> (shape, size, position). Add no objects, no props, no new geometry, no UI, no text.
Do not change anything else.
```

- **One change per target** where possible (materials or lighting): OpenAI's guidance. Both at once worked in the
  test but moved the shadows.
- State every light source; a target lit from nowhere can't be built (from the research).
- Hold real proportions: the figure's size and position are invariants (rule 3).

## Post-processing

- If parts must stay pixel-identical (the HUD, the character), composite them back from the capture with a feathered
  mask (`post.py composite`), as OpenAI's guide advises.
- **Lock it:** record the target and the capture with their sha256, the prompt file and the date (`ledger.md` §2). A
  locked target is never edited or overwritten.
- A target is a look call. Whether it is on-look is the calling craft's judgment, and a target that many hours of
  work will be judged against is George's decision, taken before those hours are spent (rule 6).

## How to judge

- **Framing:** `check.py framing <capture> <target> <prefix>`: the capture's geometry edges (red) sit on the target's
  walls, kerbs and walk edges; the figure in place and the same size; edge_agreement ≥ 0.45 for a full re-material
  and relight (old cast shadows vanish and lower it), ≥ 0.85 for a one-thing edit.
- **Only the asked change:** the diff map is hot only where materials or light were asked to change; no new objects.
- **Buildable in URP:** every change is a material, a light, fog or a decal we can make; no painterly effect.
- **It reads as our game frame:** same camera and scale, a real-time look, the player readable.
- **Look:** on the zone's style; value band within the board's.

## Failures and fixes

- The image is repainted or slightly zoomed → a smaller change, restate the invariants, or composite (from the
  research).
- Lighting that can't be built → name the light sources (from the research).
- Shadows move with the relight (seen in the test) → accept for a lighting target; for a material-only target say
  "keep the lighting and every shadow exactly".

## Test (25 Oct 2026, Unity capture shot_06): works in 3 rounds (8.0)

- r1 **6.0**: framing held (0.47), but a walk segment at the top right became water behind a new kerb, a flat block
  top became a vertical brick face, the flat kerb strips became raised blocks, cobbles ~0.75 m, midtones crushed.
- r2 **7.1**: "every surface keeps its exact outline and its orientation (flat surfaces stay flat and horizontal)",
  each flat area named ("the top-middle one is the flat stone top of the wall, seen from above"), "it keeps running to
  the top-right edge, no new kerb across it", "midtones visible": every geometry fault fixed; but setts still ~0.8 m,
  hot warm highlights (p95 +11), a water channel added along a kerb.
- r3 **8.0** (pass): material scale as a **count** ("fourteen to sixteen setts across the walk"), "cold light only,
  nothing warm", "no channel and no drop face along the strips": small setts, highlights within 3 L* of the board,
  edge agreement 0.565. Left: the brick face read as square blocks (say "bricks twice as long as tall, running bond");
  one kerb kept a thin drop face; the setts measure ~0.4 m against the figure though the count was met.
- Rules from this: **name every surface's orientation; give material scale as a count across a known width; say which
  lights exist and that no others do.**
