# Judging a lit zone: the rubric, the hard checks, and what lighting looks for in a layout and a dressed zone

## 1. The rubric

Judge from evidence, not from the lighting artist's reasoning, the lighting spec's own assessment or the image
prompts. A judge who has not seen how the lighting was reasoned gives the most honest score. The evidence is:

- the capture set (`templates/capture_sheet.md`): the lit captures at the dressed captures' game-camera positions
  (the play camera: yaw 45, 48.71° above the ground, 30° field of view, 21.4 m: `metrics.md` §1), for at least 2
  seeds, each with its greyscale, two-value and thumbnail views; the Low bundle beside the Default bundle (Low is the
  GI-off set, `screenspace_effects` 1; Default runs the GI), each frame with its `screenspace_effects` and
  `screenspace_effects_resolution` recorded; every fight area with the stand-ins and a fight running; one overview
  per seed; the fixed walk as a clip or as frames;
- `measurements.md` and `bands_check.txt` among the zone's validation files: the measurement tool's numbers for
  every capture, and each band's pass or fail;
- `light_counts.md`: `LightGather.WriteReport()` per capture point and bundle: tiled, dynamic and marched lights,
  the lights it dropped and why, and the four maps the pick kept;
- the zone's mood line and value plan (the targets §1 and §5, `templates/targets.md`), and the target image beside
  its capture;
- `glance.md`, hard check LH2's count, and the director's stills of PoE2 monsters inside the player's light
  (`Docs/Studio/research/lighting/frames/george_monsters_in_light_2/` in the game repository), which the fight
  frames are read beside;
- the hard-check results (§2) and the previous verdict, if any.

Score out of 10 and list every gap, ranked and actionable. A lit zone is good enough at **8 or more** with every hard
check (§2) passing and no line marked `NOT ASSESSED`.

| Category | Points | 0 | Full marks |
|---|---|---|---|
| **Reading the fight** | 0–4 | The player has to be searched for; monsters merge with the floor; a telegraph is missed or competes with decor; the walkable edge is unclear | The player is found at once in every capture and in the thumbnail (RD11); monsters read wherever they can stand, in shadow, at the far edge and in fog (RD12); telegraphs are unmistakable in greyscale and under each colour-vision view (RD14); the floor is one lit shape, lighter than its edges (RD3–RD5); effects don't swallow monsters (RD16) |
| **Guidance and hierarchy** | 0–2 | Can't tell where to go; decoration owns the brightest or most saturated pixels; pools with no source | After the fight the eye goes to the way on first (RD9); only gameplay and beacons hold the top of the range (RD1); every pool has a cause the player can see (RD7); small things on dark ground are findable (RD17) |
| **Mood, darkness and depth** | 0–2 | Flat and dim, or empty black where one walks; a different place from the mood line; fog over the play space; the same everywhere | Dark, with form still readable in shadow (RD4, RD6); the mood line and the target image, in play; planes separate with the play space clear (`atmosphere.md` AT1); a rhythm along the walk with one high point (RD8) |
| **Bundles and restraint** | 0–2 | The Low bundle hides something the Default bundle shows; bloom, fog or a colour cast is the first thing seen; GI off breaks the read | Low is plainer and loses nothing (RD19); the GI-off frames pass on their own (RD20); post is invisible as post (`grade.md` GR1); the black point is where the spec says (GR6) |

**Where the rows come from.** The lighting-craft research proposed thirteen rows scored 0 to 4, with five starred rows
that fail a zone on a 0 (`Docs/Studio/research/lighting/D_lighting_craft.md`). A zone is scored out of 10, so the
thirteen are grouped into four categories weighted by what a top-down fight needs most, and the five starred rows
became hard checks LH1–LH5 below. The grouping and the weights are our own; no source prescribes a lighting rubric.

**Scoring guidance:**
- Score what the captures and the numbers show, against the mood line and the target image. Score lower if the work
  regressed.
- A measured line the files don't hold is `NOT ASSESSED`, with why. It is never counted as met.
- **Monsters.** The standard: a monster inside the player's light reads as well as PoE2's do in the director's
  stills, a darker shape with a hard cast shadow on a lit floor (RD12); a monster outside the light may be dark.
  LH2's count is the hard check. Look as well: lay each fight frame beside those stills and say, by eye, whether a
  monster inside the light is found as fast, and name any body you had to search for. A monster row's M5 is a
  record; don't score on it.
- Every gap: where (seed, capture, coordinates), what's wrong, why (this skill's rule ID), and the fix.

## 2. Hard checks (any failure caps the score at 6 until fixed)

The evidence files are named as the zone's validation files hold them.

| ID | Check | Evidence file |
|---|---|---|
| LH1 | The player stand-in stands off the ground by the zone's band in every fight-area capture, at full size and on the thumbnail (RD11, M5) | `bands_check.txt` |
| LH2 | Monsters inside the light are found at a glance as often as PoE2's own are. The glance count (M14) on every fight view's held monster rows, two fresh readers, group marks counted: the share found by every reader, and the share found by at least one, are each short of the reference's by less than one body (`templates/glance_reference.json`: PoE2's monsters inside the player's light, from the director's stills). A held row is a body with a material, whole in frame, on ground that light reaches (the player's pool or a zone light's). A body on unlit ground is listed and not held (RD12); so are the matte capsules, which are probes, and the capsule at the top edge (`readability.md`, "The stand-ins"). M5 on a monster row is a record and fails nothing (`metrics.md`, M5's notes). The count can show a problem and is not the last word: the fight frames are read beside the director's stills (§1), and whether monsters read well enough is in the end the director's eye | `glance.md`; `monsters.md` (the record) |
| LH3 | The telegraph stand-in passes on the darkest, lightest and wettest floor, in normal vision, greyscale, protan, deutan and tritan (RD14, M6) | the same |
| LH4 | Floor above edges by the band's gap in every capture; the floor's near-black share inside the band (RD3, RD4; M2, M3) | the same |
| LH5 | Bundle parity: no M5 row of the player's, M6 or M9 row passes on the Default bundle and fails on Low, or the reverse, with the two values more than a point apart (RD19, M11; the tolerance: `metrics.md` §1) | `pair_low_default.md` |
| LH6 | The GI-off capture set passes LH1–LH4 on its own (RD20). The GI runs at `screenspace_effects` 2 only, the Default bundle, so the GI-off set is the Low bundle's frames and the Default bundle's own pair shot at `-perf-option screenspace_effects=1` (technical art's `radiance-cascades.md` §3); LH6 fails whenever either does on it | `bands_check_gi_off.txt` |
| LH7 | Level design's Unity walk and occlusion check re-run on the lit scene unchanged: lighting added no collider and no camera-side mass | `unity_walk_<seed>.txt` |
| LH8 | At every capture point and in the juiced pack, on both bundles, `LightGather.WriteReport()` drops no light the zone needs (past 256 tiled or 31 dynamic, or a `usage_frequency` above the bundle's `light_quality`), the pick keeps the four maps the spec names, and no effect light asks for a shadow (`budget.md` LB1–LB4) | `light_counts.md` |
| LH9 | Rotation: one lit tile captured in all eight orientations (0 to 7, four mirrored) shows no light that changed (`rig.md` RG2), and every light-only object hangs on a named feature, not a seed's position (RG11) | the rotation captures and their sheet |
| LH10 | The black point after the final grade: the frame's lowest value and p5 on the zone's darkest capture match the value plan's row (the targets §5), which the lighting spec §6 restates and never loosens (`grade.md` GR6) | `measurements.md` |
| LH11 | Every number the rubric needs is in a file: no `NOT MEASURED` in any validation file, and every row of the value plan has its number, the floor's chroma and hue included | all of the above |

## 3. What lighting looks for in a layout and in a dressed zone

Lighting reads a layout and a dressed zone for what its own craft will need from them. It raises constraints and
never scores another craft's quality. A finding is serious only when it breaks a written rule (name it) or makes the
lighting impossible; everything else is a suggestion. The layout is level design's decision and the kit, its
materials and its dressing are environment art's: lighting states what it needs, where, and the measurement behind
it.

**A layout (the greybox).** Read with the zone's targets beside it.
- **Sources the layout allows.** Every fight area, every junction and the way on from each space has somewhere a
  motivated light can stand: an opening, a wall for a torch, a shaft, a fire, a glowing thing (the targets §6). A
  long dark stretch with nowhere for a source is a suggestion with the spot named; a fight area with none makes the
  lighting impossible, because RD6 and RD7 can't both be met there.
- **The key against the tall masses.** Tall masses stand north and east and the camera side is low (level design's
  `navigation.md` N9). Check each fight area and the route's longest runs against the zone's key direction: a tall mass
  that throws its whole shadow across a fight area on every seed is worth raising, with the direction that would
  free it.
- **Cues that will be lights.** Each guidance cue, checkpoint, exit and landmark the level spec asks to be lit has a
  place a light can go and isn't behind a camera-side mass, and a feature the light can hang on in every seed: a
  group-8 or group-3 point, a named room or a sector (`rig.md` RG11). A cue on the open floor of an untyped room has
  none; a checkpoint is a room's object on its `checkpointN` point, which the generator never adds.
- **Arenas.** The boss arena's long axis and entry leave room for a key that works from the fixed camera, and for
  the player's light to carry the fight where the key doesn't reach.
- **Roofs and covered runs.** A roofed or canopied stretch needs its own area layer (a region of the zone's area
  file, blended over the zone's) and light plan. Where the roof fades is technical art's system (its `occlusion.md`);
  its circle, `roof_fade_circle_dn`, `_lr` and `_up` in world units, is lighting's to set in the area file, and
  `roof_fade_circle_up` −10 is a switch, not a radius.
- **Water and height.** Water reflects the area's specular cube (there are no probes: technical art's
  `lighting-support.md` L5), and its look is the area file's `water` section, environment art's numbers; say what
  it should catch. A second floor level is worth flagging, because the fog's march C stands its layers on the
  player's feet until the scene height map exists (technical art's `fog.md` F4).

**A dressed zone.** Read the art bible's value band and palette, environment art's kit description (its light
sockets) and the dressed captures.
- **The value band can be lit.** Floor and edge albedo leave room for RD3 without flooding the zone: measure the
  dressed captures under the review rig (`rig.md` RG12). A floor material darker than its edges under neutral light
  breaks `Docs/ArtStandards.md` §2 EA3, and light can't fix it without breaking RD6. Dark albedo is the usual cause:
  a practitioner's working range is sRGB 60–240 for non-metals with nothing under 50, and a dark, saturated albedo
  makes every light look weak (from the lighting-craft talks in `Docs/Studio/research/lighting/F_video_notes.md`).
  The Rendering Debugger's Material Validation shows it (`toolbox.md` TB14).
- **Mounts.** Every light-carrying prop has a `LightSocket_` empty at its flame, a named mount its `Lights` block's
  `bone_name` names (technical art's `lighting-support.md` L2); the suffix picks no value, so a new name is no
  fault. Mounts exist where the targets asked for sources; each such prop has its `<object>.lights.json` beside it,
  environment art's prop with lighting's values (`templates/object.lights.json`).
- **Emissives.** Every emissive material is flagged, with its intended brightness, so lighting can pair it with a
  light (`rig.md` RG8). An emissive that nothing will light from is a suggestion.
- **Wet and glossy surfaces.** Wet floors in the walk core and water tiles: say where a highlight from a planned
  source will land on the route (RD18). The ground's wetness comes from the wetness target (`_ArpgWetnessTex`)
  alone; the old `_ArpgWetness` float is gone and nothing should ask for it.
- **Shadow casters.** Pieces that must shade the floor do cast, and small dressing doesn't (technical art's
  `constraints.md` C13).
- **No cards or sheets.** Shafts and mist are the area's screen-space fog (a low layer is the fog's march A:
  technical art's `fog.md` F3), on both bundles. There are no shaft cards and no mist sheets (`atmosphere.md` AT5,
  AT6), so the kit needs none.

## 4. Looking at your own work

Run `templates/review_checklist.md`, score the zone on §1, fix the top gaps. Look at the captures cold first: look at
each one before reading your own notes on it and say what it shows (a working lighting artist's habit, from the
craft research). The self-score is not evidence: a judge doesn't get it.

## 5. Comparing with another build of the zone

When the question is whether a zone is lit better than an earlier build of it (the Waterlogged Culverts lighting
test, `Docs/Act 1 scenes/waterlogged culverts/30_light_test/`, asked it against the old Culverts map), the two are
judged as unnamed sets:
- **Open the other build only after your own lighting is fixed,** and survey it from its files before choosing views
  (its lights, ambient, fog, volumes, camera: `LightTestScenes.Survey` in the test).
- **Match views by kind,** not by place: its roomiest fight space, its set piece, a passage, an entry, its exit.
- **The other build keeps its own light.** It gets the capture views and the same stand-ins by the same rules, and
  nothing of the new rig (no player's light). Say what had to change for the capture and is not its light.
- **The same tools make the same files for both,** under neutral names, with the key kept outside the folder the
  judge reads until the verdict is in.
- **Look at every frame of the other build on every bundle before it is judged.** In the test the old map's walls
  and props drew on Low and not on Medium or High (the display settings of the time), in a player built from the
  current project: a judge scored that as a lighting fault before it was caught, and the pair had to be re-made on
  Low alone and judged again.
- **The other build drifts while it waits.** By round 4 the old map's files had been retired out of the project,
  its walk-through tool's script with them: the tool became an object with a missing script, which the builder's
  test by component name no longer matched, and its body, a red capsule, stood in the first capture. Look at every
  frame of the other build again each round, beside the last round's.
- **A later round re-makes the pair whole.** The other build is captured and measured again with the round's own
  tools, even though nothing in it changed: the test's measure of a monster row changed between its rounds 2 and
  3, and a set measured the old way beside one measured the new way is not a pair. The letters are drawn again,
  and the earlier key leaves the folder before the judge reads it. The previous verdict goes to the judge with its
  letters matched to the new draw, **and without any header that names the key.**
- **When the stand-in set changes, say so to the judge and in every count.** Round 4's set held only bodies with a
  material, so its monster counts were not round 3's rows counted again. Both judges were told, and both still read
  the higher share of failing rows as a regression: a stricter set lowers a score on its own, and the report says
  which part of a drop is the set and which is the light.
- **A cap that light can't lift.** The test's capped score was 6.0 in all three rounds, held there by a hard check
  (the monster row) that no light may close under the game's look rules. When a cap is another decision's to lift,
  say whose it is and set out the conditions one by one; the look rules are the director's.
