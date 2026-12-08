# Recipe: kit-family concept sheet

**For:** the look of one kit family (a wall, a floor, a pier) and its states (whole, cracked, collapsed), to model
from. The family and its look are environment art's. Reference only.
**Status:** tested 25 Oct 2026, works (`Docs/Studio/research/imagegen/B_recipe_tests.md` §2.2). The recipe comes
from the image-generation research.

## Inputs (≤ 5)

1. **Image 1 = `materials_project`**: the zone's on-look mood image (materials, wear, light language; "do not copy
   its layout").
2. **Image 2 = `palette_value_project`**: the zone's concept art.

## Prompt structure

```
Use case: stylized-concept (game environment kit concept sheet, modelling reference only).
Input images: Image 1 = … materials, wear and lighting language; do not copy its layout. Image 2 = … palette only.
Primary request: ONE landscape kit concept sheet (1536x1024) of <family>: <N> pieces/states side by side in a single
row with wide gaps, each in the same three-quarter view from the front-left and slightly above, same lighting:
1 <STATE>: <piece, real size in metres, features>; 2 …; 3 …
All share the same <materials and trims> so they read as one family; the ends are clean straight vertical cuts so the
segments snap together.
Scale: a plain dark 1.8 m human silhouette beside each piece.
Background: plain neutral mid-grey, seamless. Lighting: even soft light from the upper left.
{{STYLE}}
Constraints: no labels, no text, no numbers, no arrows.
```

- **3–4 pieces per sheet** in one row. The research suggested 6–9; our choice of fewer is so that a row keeps every
  piece large at 1536 px. It is our reasoning, not a tested comparison.
- Give real sizes and the 1.8 m figure: the model held 4 m walls at ≈ 2.2x the figure (measured, within ~10%).
- States of the same piece: say "the same segment with …" so the family stays one design.

## Size

1536x1024 (exact). Wider sheets (2560x1440) need the API (`capabilities.md` §8).

## Post-processing

`post.py split <sheet> <dir> --bg auto` to crop each piece for Blender (its ledger line names the sheet as `parent`).

## How to judge

- **Family:** every piece shares brick, mortar, trims (plinth, coping) and wear; they read as one kit.
- **States:** each asked state is present and distinct (whole / cracked / collapsed), on the same base design.
- **Modular:** the ends are straight cuts that would snap together; nothing hangs off the ends.
- **Scale:** the 1.8 m figure against each piece matches the stated sizes (±10%).
- **Buildable:** the shapes can be modelled from this view (no hidden impossible geometry); fallen debris stays near
  the foot.
- **Look:** on the zone's style; values in the zone's albedo-to-lit range.
- **No copying:** no recognisable asset from another game; no text or labels.

## Failures and fixes

- Pieces too alike, or merging into a scene → fewer pieces, wider gaps, "on a plain background" (from the research).
- The view differs per piece → "each in the same view", one view only.
- Scale drifts → a figure beside every piece, sizes in metres.

## Test (25 Oct 2026, the brick culvert wall): works in 3 rounds (8.2)

- r1 **7.0**: one family, three states, but pilasters sticking out at the ends (not modular), the wall +15% against
  the figure, a diagonal collapse with no stub, rubble 2–3 m out, warm side light baked in.
- r2 **7.75**: "FLUSH ENDS: plinth, brickwork and coping stop in one vertical plane"; sizes **in figure terms** ("the
  top is 2.2 figure-heights high"); the figure touching the near end; flat neutral light. Modular, height within −5%;
  but the stub came out 1.55 m (+30%) over too short a run, and the brick too orange.
- r3 **8.2** (pass): the stub's height in figure terms ("as high as the figure's chest"), where the break falls, "dark
  desaturated soot-stained brick, occasional rust-red", a plinth of equal blocks.
- Rules from this: **give heights as multiples of the 1.8 m figure, not metres alone; ask for flush ends; flat neutral
  light on sheets.** An orthographic front view per state helps a modeller measure (the judge's suggestion, untested).
