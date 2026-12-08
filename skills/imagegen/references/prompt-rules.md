# The rules that hold for every recipe

Nine rules, numbered as the recipes cite them ("rule 4"). Each says where it comes from: OpenAI's own guidance, our
tests of 25 Oct 2026 on the Waterlogged Culverts (`Docs/Studio/research/imagegen/B_recipe_tests.md` §2 in the game
repository), the environment-art method test of 16 Nov 2026
(`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md`), or the studio's earlier target-image
method, whose rules survive only here.

1. **Say what the image is for and what stays.** Lead with the use. For an edit, list what must stay identical
   (camera, framing, layout, lighting, the character's body) and what changes, then "Do not change anything else."
   This is OpenAI's prompting guidance, and it was the first rule of the earlier target-image method.

2. **Targets and moods are real in-engine frames of our game**, never "concept art", a painting or a cinematic. From
   the earlier target-image method: a build can only be judged against a frame it could produce.

3. **Hold real proportions.** Give real sizes in metres and a 1.8 m figure for scale; the figure from the capture
   keeps its size and position. From the earlier target-image method; in the kit-sheet test the stated scale held.
   **Not in image-to-3D input views:** the tool would model the figure, so they carry no figure and take their scale
   from the card's metres (`recipes/image-to-3d-input.md`). In the method test the first wheel front, which asked for
   a figure, was refused by OpenAI's moderation; that the figure caused the refusal is unproven.

4. **Exact counts need exact words.** "Six spokes" gave five; "EXACTLY SIX spokes, 60 degrees apart, at 12, 2, 4, 6,
   8 and 10 o'clock" gave six (the valve wheel, rounds 1 and 2). Count the parts in every output.

5. **A camera change needs a camera example and its consequences.** An angle in words alone ("seen at 57°", the play
   camera before 17 Nov 2026) returned the top-down view unchanged, 2 times of 2. Adding a game-camera capture as
   "camera angle only", plus what the tilt makes visible (foreshortening, the tops of things, the floor receding),
   worked 2 times of 3; the third, an edit that had to keep every piece's design, barely tilted.

6. **A target comes before work that costs many hours.** It is a look call, and it is George's: he sees the target
   before the hours are spent. From the earlier target-image method.

7. **One change per edit round.** Feed the last output back as the input and repeat the invariants every round.
   OpenAI's prompting guidance.

8. **Name orientations, sizes as counts, and the light rig.** Say whether each surface is flat or vertical and keep
   it. Give material scale as a count across a known width ("fourteen to sixteen setts across the walk") and heights
   as multiples of the 1.8 m figure. Name every light source and say no others exist. In our tests these moved the
   mood, target and kit images from about 7 to 8 and above.

9. **Don't trust part proportions inside one object.** Counts follow the prompt; the relative size of parts (a plate
   behind a wheel) did not, in three tries on the valve (fractions in the text, then a blockout guide image). Measure
   the parts; the brief's metres win in Blender.

The tests' own conclusions (what moved scores most, and what the model can't do so the tools do it) are in
`B_recipe_tests.md` §3.

## The multi-view sheet's job

The multi-view sheet was a **modelling reference**: views drawn so that a piece could be blocked out in Blender by
eye, one script per piece. That use is retired, bar a rare simple prop. The studio's modelling method is now a form
source followed by one conform step for every piece (`Docs/ArtStandards.md` EA29; the method is written up in
`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2 and §4). Under it the generated views have two jobs:

- **Input.** For a one-off sculpted or organic piece, its four views (front, left, back, right; no top) are what the
  image-to-3D tool makes the high-poly source from (`recipes/image-to-3d-input.md`). The views are input, never
  shipped, and the mesh goes through the conform step.
- **Check.** For any piece, whatever its form source (image-to-3D, a code generator, recut scans), the views are what
  its conformed mesh is rendered against from the same cameras (`Tools/imagegen/blender_views.py`,
  `check.py silhouette`), and the card's metres and named parts are what both are measured against
  (`check.py views --dims`, `check.py parts`).

The image model draws counts and look well and part proportions badly (rule 9), so a view is never the measure of a
part: the brief's metres are.
