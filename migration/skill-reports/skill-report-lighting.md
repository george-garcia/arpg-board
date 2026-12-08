# Skill rewrite report: lighting

Old skill: `/tmp/claude-1000/s/031595021090/scratchpad/old-skills/.claude/skills/arpg-lighting/` (read only; the same files are in the game repository at
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/`, without SKILL.md). New skill: `/home/george/dev/arpg-board/skills/lighting/`.

How it was done: SKILL.md, `scope.md`, `workflow.md`, `review.md`, `sources.md`, `rules-evidence.md` and every template
were written by hand. The ten other reference files (rig, readability, gi, metrics, poe2-model, reference-zones,
atmosphere, toolbox, budget, grade) were each rewritten by one of seven editors working in parallel under one brief
(keep every rule, check, number and piece of evidence; state origins in words; never change a number), each working
from the old file section by section and keeping notes. Every new file was then run through a checker that lists
leftover ids, tags and process words, compares every number in the old file against the new, and checks that every
rule label survives. Final state:

- **No rule label lost:** all 192 labels (RD1–RD22, RG1–RG19 and RG5a, GI1–GI24, AT1–AT9, GR1–GR11, LB1–LB7 and LB2a,
  TB1–TB16, PM1–PM31, PR1–PR6, LH1–LH11, M1–M14, LT1–LT18) are defined in the new skill, and every label any new file
  cites is defined somewhere in it.
- **No number lost:** the only numbers in old files that are absent from the new ones are parts of removed citations
  (section numbers of cited documents, ledger and spec ids, commit hashes, one task date).
- **Every "Check:" line kept:** rig 17 of 17, readability 22 of 22, gi 23 of 23, grade 11 of 11, budget 8 of 8,
  atmosphere 6 of 6, metrics 1 of 1.
- **Zero** decision ids, task ids, ledger ids, request or review-note ids, origin tags, bracket source codes, "George",
  gates, numbered passes or deleted places in the 26 new files. `python3 checks/prose_gate.py` passes.
- All 91 game-repository paths named in the new skill were checked to exist, except `Assets/Game/Art/Areas/<zone>/`,
  which no zone has made yet (the text says so).

## 1. What became of each old file

| Old file | Bytes | New file | Bytes | What changed |
|---|---|---|---|---|
| `references/atmosphere.md` | 11,673 | `references/atmosphere.md` | 12,676 | AT1 to AT9 kept (AT2, AT5, AT6 as retired labels saying what holds instead), 6 of 6 checks. |
| `references/budget.md` | 9,549 | `references/budget.md` | 9,836 | LB1 to LB7 and LB2a kept, 8 of 8 checks. Last section is now "What fails technical art's check". |
| `references/gi.md` | 40,461 | `references/gi.md` | 43,098 | GI1 to GI24 kept, 23 of 23 checks. §4 keeps the six options and why; who decided when is out. §6 keeps what lighting writes and what technical art needs to know. |
| `references/grade.md` | 17,083 | `references/grade.md` | 18,426 | GR1 to GR11 kept, 11 of 11 checks, with the HDR and calibration section and the grade section list. |
| `references/metrics.md` | 30,872 | `references/metrics.md` | 32,851 | M1 to M14, the bands table (verbatim, matches bands.json), how captures are taken, the review rig: all kept. |
| `references/poe2-model.md` | 31,242 | `references/poe2-model.md` | 34,135 | PM1 to PM31 kept; each now says in words whether it is GGG's statement (speaker and talk named), a client reading (build named) or seen in the shipped game. |
| `references/process.md` | 11,095 | `references/workflow.md` | 14,671 | Renamed. PR1 to PR6 kept; the 11-step order of the lighting pass kept whole with every check. Added from old SKILL.md: the inputs (§1) and what a finished lighting consists of (§5). Dropped: sessions, the Unity lock, gates, "when to stop and ask George" (the calls themselves are in scope.md §3). |
| `references/readability.md` | 53,444 | `references/readability.md` | 58,395 | RD1 to RD22, the stand-ins and the checklist kept, 22 of 22 checks. One paragraph added (level design's answer on the melee ring, from a review file in the game repo). |
| `references/reference-zones.md` | 21,664 | `references/reference-zones.md` | 23,564 | Every zone breakdown, table and area-file value kept. |
| `references/review.md` | 16,558 | `references/review.md` | 16,685 | Rubric, scoring guidance, hard checks LH1 to LH11, what to look for in a layout and a dressed zone, comparing two builds: all kept. Dropped: who the judge is as an agent, review-note filing and severities, exit rules, §6 the provenance check of origin tags. |
| `references/rig.md` | 52,132 | `references/rig.md` | 53,359 | RG1 to RG19 and RG5a kept, 17 of 17 checks. Citations, ids and attributions out. RG1 corrected to the code (a `directional_limited` is drawn as a box light). |
| `references/sources.md` | 26,251 | `references/sources.md` + `references/rules-evidence.md` | 19,221 + 6,177 | Rewritten as a plain list of outside sources with URLs, plus where our notes on them live, what was read from the PoE2 client and where it stands at 0.5.5.10, the script list, and the known gaps. §7 (evidence per rule LT1 to LT18) became `rules-evidence.md` with every bracket code turned into a named source. Dropped: the code legend, access levels, "taken in by task" columns, §5 the list of project documents, the decision-row list. |
| `references/toolbox.md` | 17,918 | `references/toolbox.md` | 18,849 | TB1 to TB16 kept; "Whose setting" kept as craft. TB1 corrected to the code (box lights). |
| `scripts/camera_scale.py` | 6,941 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/floor_control.py` | 5,268 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/glance.py` | 15,480 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/hdr_clip.py` | 8,147 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/measure.py` | 49,859 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/poe2_env_defaults.py` | 6,566 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/previews.py` | 5,468 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/read_env.py` | 104,016 | not copied | — | Stays in the game repository; see section 3. |
| `scripts/read_lights.py` | 11,014 | not copied | — | Stays in the game repository; see section 3. |
| `SKILL.md` | 21,981 | `SKILL.md` + `references/scope.md` | 11,812 + 9,346 | Rewritten as a 153-line craft overview. §5 "rules everyone forgets": every line kept in SKILL.md (two added: the ladder, and "numbers are starting values"). §1 (what lighting decides and never touches), §6 (what it needs from others), §7 (which statement wins, the director's calls), §8 (the split) became `references/scope.md` as plain statements of whose decision each thing is. §2 to §4 (jobs, inputs, deliverables) went to `references/workflow.md`. Dropped: "read CLAUDE.md first", the three jobs as a gated pipeline, the folder rule, the filing table, the origin-tag legend, the list of decision rows. |
| `templates/area.env` | 1,920 | `templates/area.env` | 1,920 | Copied byte for byte. |
| `templates/area_env.md` | 3,607 | `templates/area_env.md` | 3,654 | Kept. Ledger ids out; says the zone folder under Assets/Game/Art/Areas/ does not exist yet. |
| `templates/bands.json` | 929 | `templates/bands.json` | 963 | Values unchanged; "George" in the two description strings became "the director". |
| `templates/capture_sheet.md` | 5,006 | `templates/capture_sheet.md` | 4,965 | Kept. Commands now use the scripts' absolute path. |
| `templates/glance_reference.json` | 708 | `templates/glance_reference.json` | 725 | Values unchanged; description strings cleaned. |
| `templates/lighting_rig.json` | 7,629 | dropped | — | Dropped: the format is retired (its own header says "never write a new rig in this shape"). The game repository's copy is still read by a test, see section 4. |
| `templates/lighting_spec.md` | 6,633 | `templates/lighting_spec.md` | 6,650 | Kept, same 12 sections. "G2 approved", "technical requests filed", "when George approved it" out. |
| `templates/light_objects.json` | 1,463 | `templates/light_objects.json` | 1,489 | Values unchanged; one phrase of the description string cleaned. |
| `templates/object.lights.json` | 1,376 | `templates/object.lights.json` | 1,376 | Copied byte for byte. |
| `templates/review_checklist.md` | 3,708 | `templates/review_checklist.md` | 3,786 | Kept, all 14 steps and the every-round list. |
| `templates/targets.md` | 6,181 | `templates/targets.md` | 6,285 | Kept, same 13 sections. Status line and review-note wording out. |

New files with no old counterpart: `references/scope.md` (old SKILL.md §1, §6, §7, §8), `references/workflow.md` (old
process.md plus SKILL.md §3, §4), `references/rules-evidence.md` (old sources.md §7).

The new files are a few percent larger than the old ones where bracket codes became full paths and named sources, and
where each script's first mention carries its absolute path.

## 2. Belongs in a game page

The most important, first:

1. **`Docs/ArtStandards.md` §3 still points at the old skill and partly disagrees with it.** Its header says each
   rule's full text is in `.claude/skills/arpg-lighting/`, with evidence in `references/sources.md` §7 and "Done" in
   `process.md`. Those are now `skills/lighting/` in the board repository, `references/rules-evidence.md` and
   `references/workflow.md` §5. LT16 and LT17 also carry process wording ("a request, never an edit", "George approves
   at G3"). LT18's shares are out of date (see section 4, item 2).
2. **The ladder's PoE2 readings** (`rig.md` RG5a): a wall torch 2.00 of the player's light at its foot, a lantern 1.36,
   a floor candle 0.74, a floor candle cluster 2.09, with the heights and reaches behind them, and the census of
   PoE2's lamps (152 point lights in 150 files, none with `casts_shadow`). They exist only in the skill and in the
   Culverts' test's validation files. Target: `Docs/Reference/PoE2/rendering/08-lights.md`, then LT18 corrected from
   them.
3. **The value bands by kind of zone** (`metrics.md` §2, `templates/bands.json`) and **the review rig's values**
   (`metrics.md` §4). LT15 only points back at the skill; the numbers are the game's darkness targets (still
   uncalibrated). Target: `Docs/ArtStandards.md` §3.
4. **The source-kind table** (candle, torch, brazier, lantern, opening, glow, beacon, exit) and **the split of who
   decides what** between lighting, environment art, level design and technical art (`scope.md` §2, `toolbox.md`
   "Whose setting"). Target: `Docs/ArtStandards.md` §3, a line or two beside LT16 and LT18.
5. **What was read from the PoE2 client and where it stands at 0.5.5.10** (`sources.md`: 870 area files, 365 cube
   maps against the extract's 135, 2,329 lights in 2,107 object files, 1,248 lights decoded in 1,065 skeletons, which
   shader files were read for what). Target: `Docs/Reference/PoE2Sources.md` or `Docs/Reference/PoE2/rendering.md`.
6. **PoE2 readings held only in the skill:** which spells carry a light and the Orb of Storms block; melee attack
   distances and where melee monsters stand on a capture; the meteor rune's size and the 2023 boss demo's telegraph
   measurements; PoE2's checkpoint lights (27 objects, their block); hero heights by class; "517 of 531 area files name
   one cube for both". Targets are named per file below.

The full list, file by file, as each editor recorded it:

### From SKILL.md, `scope.md`, `workflow.md`, `review.md` and the templates

- The director's calls (`scope.md` §3) are stated in the skill as whose decision each is. If they are to bind every
  craft, a copy belongs in `Docs/Direction.md`.
- The rubric and hard checks LH1–LH11 (`review.md`) are craft and stay; `Docs/ArtStandards.md` §3 LT17 could name them.
- `templates/area_env.md`'s list of dead area keys (the whole `fog` section, `player_light.shadows_enabled`,
  `bloom_cutoff`, `bloom_intensity`, `ambient_occlusion_power`, `indirect_light_area`, `indirect_light_rampup`,
  `player_environment_ao2`, `water.wind_*`, `water_specular_attenuation`): a client reading. It is probably already in
  `Docs/Reference/PoE2/rendering/07-area-settings.md` or `tables/area-keys.csv`; not checked key by key, so kept.

### From `references/rig.md`

- The source-kind table (candle, torch, brazier, lantern, opening, glow, beacon, exit: block light and map per kind) is a
  game rule held only here. Target: `Docs/ArtStandards.md` §3 (beside LT18).
- The ladder's shares and their evidence (wall torch 2.00, lantern 1.36, floor candle 0.74, floor candle cluster 2.09; the
  version-1 figures 1.27, 0.93, 0.26, 0.91, 0.266; every torch 2.10, every brazier 2.72, church racks 1.61, every candle
  0.39; heights 1.38 m, 0.40 m, 2.51 m, 0.18 to 0.29 m, 6 to 17 cm; reaches 5.4 m, 7.2 m, 1.8 m, 3.6 m, 7.35 m). These are
  readings of PoE2's files that exist only in this file and the Culverts' test's validation files. Target:
  `Docs/Reference/PoE2/rendering/08-lights.md` (a section on PoE2's lamps by kind), with `Docs/ArtStandards.md` §3 LT18
  corrected from them (see "Could not resolve").
- The census of PoE2's lamps (150 files, 152 lights, all point lights, none with `casts_shadow`; 71 spots under
  `terrain/` as staged lights; the wall-to-floor ratio 6.09; the prison wall's luminance 0.046 against 0.038, 1.2 to 2.0
  times its floor). Target: `Docs/Reference/PoE2/rendering/08-lights.md`.
- PoE2's checkpoint lights (27 checkpoint objects each with a `point_light` block, `idle_off` to `idle_on`;
  `ezomytecheckpoint.ao` radius 400, colour 2.20 0.72 0.08, style 1; 8 waypoint glow objects).
  `Docs/Reference/PoE2/rendering/08-lights.md` does not mention checkpoints. Target: that page.
- PoE2's cubes: 517 of 531 area files name the same cube for diffuse and specular. The figure is not in
  `Docs/Reference/PoE2/rendering/07-area-settings.md` (it is in the research note
  `Docs/Studio/research/lighting/H_poe2_area_settings.md`). Target: `07-area-settings.md` §7.5.
- The `light_objects.json` feature table (`on`: room, point, sector, boss, transition, and what `cell` means for each)
  is the format `FeatureLights.Place` reads. Target: `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.3
  or `Docs/Reference/PoE2/zone-generation-design.md` §10.1.
- The player's light measured in PoE2 (29 points at the feet, 11 to 12 at 1.5 to 2 character heights, the 3-point
  ambient by 3.5 to 4; the Black Chambers' (0.92, 0.96, 1.0) at 1.91). The measurements are in
  `Docs/Studio/research/lighting/G_capture_measurements.md` §9; noted only.

### From `references/readability.md`

- **The beacon hue stand-in (a saturated blue until the game's own waypoints are designed)**, RD9: the director's call,
  held only here. `Docs/ArtStandards.md` §3 LT5 says "one hue is kept for beacons" without the blue.
- **Which PoE2 spells carry a light** (Orb of Storms median radius 500, Flame Wall 300 ending at 2.3 m, Solar Orb 100,
  Mana Tempest lights its caster; Spark, Arc, Lightning Bolt, Fireball, Comet, Ice Nova, Doryani's beam and fan carry
  none) and the orb's block (`storm_cloud/rig.ao`: colour (0.15, 0.21, 1.14), ending at 8.7 m), RD15 and the stand-ins
  table: a client reading; target `Docs/Reference/PoE2/rendering/08-lights.md`.
- **PoE2's melee attack distances** (the Drowned 5 to 6 or 7, basic skeletons 4 to 7, Rotten Wolf 6 to 9, every melee
  variety a median 5 to 11, in grid units; body sizes; unarmed `MaxAttackDistance` 8) and where its melee monsters
  stand on the capture (0.54 to 0.96 player heights, median 0.84): a client reading and a capture reading; target a
  page under `Docs/Reference/PoE2/` (monsters), today only in `Docs/Studio/research/lighting/`.
- **PoE2's meteor rune's size** (mesh 4.59 m across, the hit it warns of 2.8 to 3.1 m) and the telegraph measurements
  of the 2023 boss demo (bright side 14 to 69 over the ground, mark 13 to 56, a warning 1.6 to 2.7 s before its hit):
  target a PoE2 reference page on telegraphs (none exists; today in the lighting research note G).
- **The stand-in set itself** (the table and the values "as set in the Culverts' test"): once a scene kit builds it,
  its values are game facts; target `Docs/ArtStandards.md` §3 or the kit's own page.
- **Level design's rules for a ring view** (what passes, which views get a ring): they are level design's requirement
  and sit in no skill; they were in a review file only. I carried them into this file (see below); their home is
  level design's `review.md` §3.

### From `references/gi.md`

- The GI's required property and what was turned down for it (same-frame response; a one-frame lag is the line; a
  world-space GI smoothed over frames is not the answer; the paid screen-space GI assets are declined): kept in the intro,
  section 4 and the response test. Not found in `Docs/ArtStandards.md` or `Docs/Direction.md` (grep for "same frame");
  target `Docs/ArtStandards.md` §3.
- No SSAO on either bundle, the occlusion comes from the GI and the materials (GI7, section 1): technical art's
  `lighting-support.md` L3 holds it, but no game page was found saying it; target `Docs/ArtStandards.md` §3.
- No character has lights of its own (section 5, the glowing monster stand-in): target `Docs/ArtStandards.md` §3.
- PoE2's wall torch as the stand-in: its file (`walltorch01_light01.ao`), hung 1.4 m up and 0.4 m off its wall, and
  "152 point lights in 150 files" on the client 0.5.5.10: the only game-repo hit for the torch's file is
  `Docs/Studio/tech/rc_proof_check_r2.md`; target `Docs/Reference/PoE2/rendering/08-lights.md`.
- "PoE2's numbers, formats and methods may be copied, its assets never" (sections 1 and 5): target
  `Docs/Reference/PoE2Sources.md` (not checked whether it already says it).
- The proof-era Walk and Rig numbers under GI4 to GI21 are summaries of
  `Docs/Studio/tech/rc_stages_3_4_check_r1.md` §3 and the Culverts' `validation/gi_pair.md`; they stay in the skill as
  leads, and both source pages exist.

### From `references/metrics.md`

- **The value bands by kind of zone** (§2's table and the interior band's first calibration). `Docs/ArtStandards.md` §3
  LT15 only points back at this file's §2; the numbers exist nowhere else. They are the game's darkness targets, so
  they would sit in `Docs/ArtStandards.md` §3 (the method of measuring them stays here).
- **The review rig's values** (§4: key multiplier 1.21, phi 2.4435, theta 3.4034, cube grey 0.108, three to one). Only
  in the skill. Target: `Docs/ArtStandards.md` §3, or `Docs/Engineering.md` beside the capture harness.
- **PoE2's hero heights** (1.71 to 1.95 m by class, one body of 189 units, x0.9 to x1.03; the hero is 184 units in the
  director's capture). Only in the skill and in the research script
  `Docs/Studio/research/lighting/data/poe2_hero_heights.py`. Target: a page under `Docs/Reference/PoE2/`.
- **"PoE2 names one cube for both in 517 of the 531 files that name both"** (§4, reflection row). Not in
  `Docs/Reference/PoE2/rendering/07-area-settings.md` (grepped). Target: that page.
- **What the play camera sees beyond level design's table**: the ground about 18 m from the lens at the bottom of the
  screen and 32 m at the top corners; the top corners' ground about 28 m deep, so the far plane (30 m) draws the whole
  floor. Target: level design's `camera.md` §2, or `Docs/Studio/tech/rendering_design/01-frame.md`.
- **How a capture is taken for lighting** (both bundles from one scene, Low first, both GI options recorded beside each
  capture, PNG only, HDR10 frames converted first). Target: `Docs/Engineering.md` beside the capture harness, if the
  director wants capture rules in a game page; kept in full here.

### From `references/poe2-model.md`

The file is mostly a working summary of evidence that already lives in game pages (`Docs/Studio/research/lighting/`
A, F, G, H; `Docs/Reference/PoE2/rendering/`; `Docs/Studio/tech/rendering_design/`). Kept in full here; candidates to
move later:
- The "Who sets what" lines for the area file (the file is lighting's; its `water` section, `ground_scale`,
  `ground_scroll_*` are environment art's; the roof-fade and wind keys are lighting's). Found in
  `Docs/Studio/tech/rendering_design.md` only in passing; not in `Docs/ArtStandards.md` §3. Target: `Docs/ArtStandards.md`
  §3 (or the rendering design's part 4).
- The "For us" statements of what is built (PM1, PM2, PM4, PM6, PM8, PM9, PM15, PM16, PM28, PM31): they restate the
  rendering design and technical art's skill. Target: nothing to move; they could shrink to pointers once someone checks
  every class name and number against `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` and `05-gi-fog.md`.
  I kept them whole (the brief's "when in doubt, keep").
- PM31's torch, lantern, brazier and candle shares of the player's light (1.3, near 1, a quarter): held only in the
  Culverts' test file `validation/torch_ratio.md` and here. Target: `Docs/Reference/PoE2/rendering/08-lights.md`.
- PM11's list of PoE2's options page as captured (10 November 2026). Target:
  `Docs/Reference/PoE2/rendering/06-quality-settings.md`.

### From `references/reference-zones.md`

- §4a's last bullet, the floor-above-edge figures in points (13–22 in ten of twelve frames; 2.7; 7.8; 20), is
  "computed from" environment art's Act 5 study §5 and the computation exists only in the skill. Target:
  `Docs/Studio/research/lighting/G_capture_measurements.md` §7 (the studied frames).
- §4's Plaza row, the terrace's shadow stripes 27–31 against 48–55 in sun (about 1.8 to 1), "measured on our scale" on
  the study's terrace still: found in neither `G_capture_measurements.md` nor the Act 5 study. Target:
  `G_capture_measurements.md` §7.
- §4a's "2.3 times in median" (the step out of the Cisterns) is our own arithmetic on the table (32 / 14); kept, and
  marked as our reading.
- Everything else is a working summary of `Docs/Studio/research/lighting/G_capture_measurements.md`,
  `F_video_notes.md`, `H_poe2_area_settings.md` and `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md`;
  kept in full, nothing moved.

### From `references/atmosphere.md`

- AT9's rule that a rain zone needs wet characters, with its acceptance test (a capture of a character on the zone's
  wet ground): a game-wide look requirement held only here. Target: `Docs/ArtStandards.md` §3 (beside "One fixed look
  per zone").
- AT3's fact that the game camera clears to the scene's zone colour and that PoE2's own clear colour has not been read:
  it is in `Docs/Studio/tech/rendering_design/01-frame.md` (the differences table) but in no page a lighting artist
  would open. Target: technical art's `fog.md` or `post-chain.md`, or `Docs/ArtStandards.md` §3.
- The "PoE2's fog, read from its client" section is a working summary of
  `Docs/Reference/PoE2/rendering/11-fog-and-mist.md` (§11.1, §11.3, §11.5 checked); kept in full, not replaced. Its
  two lines from technical art's shader reading (fire thins fog to 1/(1 + heat); post "fogs" are darkness) are in
  `Docs/Studio/research/technical-art/G_poe2_renderer_shaders.md` §6.3 and were not found in the fog reference:
  target `11-fog-and-mist.md` or `12-post.md`.

### From `references/toolbox.md`

- TB8a's measurement (a scene with no area file reflects Unity's default sky: the culverts showcase floor read 8.5
  points where the light level should give 4.1). It exists only in the skill. Target: `Docs/Engineering.md` §7 (scenes
  built from code: a lit scene needs an area file), or a line in
  `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md`.
- TB16's ruling that the project upgrades to Unity 6.7 only when it ships final, not on the beta. Target:
  `Docs/Project.md`.
- The "Whose setting" table's split of the area file's keys (lighting: the lighting sections, the post keys, the
  roof-fade circles and the wind keys; environment art: `water`, `ground_scale`, `ground_scroll_*`). It is kept in the
  file as craft (whose decision each setting is), but the split itself is a project decision; a one-line copy belongs in
  `Docs/ArtStandards.md` §3.
- TB14's statement that the capture player is a release build with debug variants stripped, so the Rendering Debugger is
  not in it. Target: nothing to move if technical art's `profiling.md` already says it (not checked line by line).

### From `references/budget.md`

- None that exists only here: the file says itself that its table is a reading copy of technical art's `budgets.md` §1,
  §1a, §2 and `quality-tiers.md`, and those win.
- LB3's rule that a light a beacon, an exit or a fight's read depends on never carries a `usage_frequency` above 0 is
  craft and stays; a one-line copy could sit in `Docs/ArtStandards.md` §3 beside its rule that every zone reads on the
  Low bundle.

### From `references/grade.md`

- GR5's rule that a project-wide look switch (a tone curve, the grading mode, HDR output) is argued by lighting with
  captures, measured by technical art and decided by the director. Target: `Docs/ArtStandards.md` §3 (its rule that the
  post chain is PoE2's and project-wide), if it does not already say whose call it is.
- GR2's "Not joined yet": no generated scene hands `TerrainResult.EnvironmentAreas` to `EnvironmentSettings.SetRegions`.
  It is a state of the code (checked today: only the generator, its dump and its tests read `EnvironmentAreas`;
  hand-built scenes use `EnvironmentRegions`), not craft. Target: `Docs/Reference/PoE2/zone-generation-design.md` §10
  (what each other craft's files must change) or the rendering design's `04-area-lights-shadows.md` §4.10.
- GR2's deduction that zone generation's signed byte `EnvMargin` is the region's `blend_tiles` (the two readings'
  layouts match; no reader traced). Target: `Docs/Reference/PoE2/zone-generation/16-overlays-storeys-finish.md` §5.3, as
  an open read.
- GR5's measurements of what a tone curve does to a dark zone (a rig at a frame median of 8 points under Neutral reading
  0.8 under ACES; contrast +12 raising the near-black shares) live in the Culverts' test's files and here only.


## 3. Scripts

None was copied. All nine stay at `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/`, and the new skill names
them by that path, marked "(to be moved into the game repo's Tools/)" at the first mention in each file.

| Script | Bytes | Purpose | Still needed |
|---|---|---|---|
| `measure.py` | 49,859 | The capture measurements M1–M13 (`frame`, `pair`, `sequence`, `target`) and the check against a zone's `bands.json` | Yes: every measured rule and hard checks LH1, LH3–LH6, LH10 rest on it |
| `glance.py` | 15,480 | M14: packs 320-pixel greyscale thumbnails for fresh readers, scores their lists, compares the share found with PoE2's own (`templates/glance_reference.json`) | Yes: hard check LH2 |
| `floor_control.py` | 5,268 | A monster's box against the same box moved onto ground beside it, for a view with no monster-free twin | Yes, for that case only |
| `previews.py` | 5,468 | Greyscale, two-value, thumbnail and colour-vision views of a capture; labelled grids and contact sheets (the rotation sheet, LH9) | Yes: the readability checklist and LH9 |
| `hdr_clip.py` | 8,147 | Turns an HDR10 recording into the picture a player sees, averages a segment, reads the light an effect adds by distance | Yes, when reading the director's HDR recordings of PoE2 |
| `camera_scale.py` | 6,941 | The game camera as a pinhole: a figure's size on screen to world units, a screen point to ground distance | Yes: reading distances off PoE2 frames |
| `read_env.py` | 104,016 | Reads PoE2's area settings (and the cube maps and grading textures they name) from the installed client; marks defaults and dead keys | Yes: copying a reference zone's area numbers. `Tools/poe2/rendering_read/rest/measure_cubes.py` imports it from this folder |
| `read_lights.py` | 11,014 | Reads every PoE2 object's `Lights` block, or with `--ast` every skeleton's lights, from the installed client | Yes: the ladder's shares and a kind's PoE2 lamps |
| `poe2_env_defaults.py` | 6,566 | Reads the defaults the client's executable gives an area file's keys, by disassembly (capstone, pefile) | Rarely: the defaults are now in `Docs/Reference/PoE2/rendering/tables/area-keys.csv`. Keep for a new client build |

The Culverts' lighting test has its own scripts, already in the game repository under
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/` (`place.py`, `poe2_torch_ratio.py`, `poe2_reach.py`,
`make_variants.py`, `masks.py`, `extras.py` and others); the references point at them where a rule's evidence or check
uses one.

**The game repository still depends on the old skill folder.** Moving or deleting it needs these changed with it:
`Assets/Tests/EditorTools.Tests/ZoneLightsTests.cs` reads `.claude/skills/arpg-lighting/templates/lighting_rig.json`;
`Tools/poe2/rendering_read/rest/measure_cubes.py` imports `read_env.py` from `.claude/skills/arpg-lighting/scripts`;
`Tools/ci/unity_skip.py` (and its test) name `.claude/skills/arpg-lighting/templates/lighting_rig.json`;
`Tools/poe2/zone_generation_census.py` globs `.claude/skills/arpg-lighting/references/*.md`; and 93 pages under
`Docs/` mention the old skill by name.

## 4. Could not resolve, and contradictions

The ones that need a decision, first:

1. **`directional_limited` (box lights).** Old `rig.md` line 26 and old `toolbox.md` line 17 said a block's
   `directional_limited` "is read and not drawn". The code draws it (`BoxLightRule`, `BoxLightsFeature`;
   `Docs/Studio/tech/rendering_differences.md` row 4-D10; technical art's `lights.md` §7c): a directional light cut to
   its volume, sorted first by the pick of four maps. The new RG1 and TB1 state the current fact and say no zone rule
   has been tested with one. RG1's check still forbids a block from carrying one. Left as the old text: TB3 (the 31
   dynamic lights as "spots and shadow-flagged points"), TB6 and `budget.md` LB2 (the pick's order as sun, point, spot).
   Whether a zone may use a box light is open.
2. **`Docs/ArtStandards.md` §3 LT18 against `rig.md` RG5a.** The game page gives the first reading's shares (torches,
   lanterns and wall lamps "about the player's light", a single candle "about a quarter"). The skill gives the later
   reading at the falloff the client gives a placed light: about twice, about one and a third, about three quarters,
   and about twice for a cluster. The skill's numbers are kept unchanged; the game page needs correcting.
3. **The melee ring's distance** (`readability.md`, the stand-ins): the old file says 1.7 m, "proposed until level
   design answers". The answer exists in
   `Docs/Act 1 scenes/waterlogged culverts/reviews/lighting_standins_level-design_r2.md`: agreed at 1.4 m; the capture
   was later re-read at 1.5 m. The new file keeps every 1.7 m statement as what the test built and adds a short
   paragraph with the answer. This is the one place a new file says more than the old one. The distance needs the
   director's word.
4. **The player's light's radius:** `poe2-model.md` PM28 and PM22 say the base is PoE2's 800 units of median radius,
   "not fitted", while the Culverts' test's `validation/torch_ratio.md` §8 says the client's 800-unit radius "is not
   the median radius the pool shows" and keeps a fitted 2.40 m. Both kept as the old files had them.
5. **`grade.md` GR5's numbers against the file it cites.** The old text: a rig at a frame median of 8 points under
   Neutral read 0.8 under ACES; contrast +12 took the near-black share from 9% to 15% (frame) and 2% to 6% (play
   floor). The Culverts' `validation/look_calls.md` today shows 9.2 / 7.4 / 1.2 / 0.8 and 4% to 10%, 1% to 4%. The old
   numbers are copied unchanged; they may be from an earlier round.
6. **Old SKILL.md §5, "Characters separate by rim and fill"** against RD11 ("never by a light of their own"), LT6 and
   step 3 of the lighting order ("no fill, rim or character-only light"). The SKILL.md line now uses RD11's wording.
7. **Three readings the Culverts' re-test was to make** (the lamps derived again under PoE2's falloff, the flame's hue
   under PoE2's chain, the player's pool's rings on the real light; also the monster ring under the marched shadow and
   the review rig's 49.8 and 17 to 18): no file shows they were made, so the new text says each has still to be read.
8. **Environment art's rule ids** (its `readability.md` V9, E7, V-rules) could not be checked: the new
   environment-art skill has no reference files yet. They are stated as plain facts with no id. **`arpg-vfx`** has no
   new skill either; written as "visual effects".

Also from my own files: old `review.md` line 81 cited "ledger L-33" for "a checkpoint is a room's object on its
`checkpointN` point, which the generator never adds". Row L-33 of the zone-generation ledger is about a generator bug
(two checkpoint markers), so the id was dropped and the statement kept; worth a second look. Old `review.md` line 78
and old `rig.md` line 61 cited "Tall masses stand north and east" to the level designer's `metrics.md` §1 and to
ArtStandards §1; neither holds it now, so the new files point at level design's `navigation.md` N9 (and `camera.md`
for the camera's numbers). Old `sources.md` named `SPEC-008` for the light radius stat;
`Docs/Specs/itemization/SPEC-008-affix-pools.md` only says light radius is to be added later, so no pointer is given
and the references say "a character stat (game design's)". The level-design `camera.md` gives the look-at as 0.51 m
toward the camera; `metrics.md` here says 0.5 m (kept).

The full list, file by file:

### From `references/rig.md`

- **Old line 26, RG1: "A block's `directional_limited` is read and not drawn (design 4-D10)".** Out of date.
  `Docs/Studio/tech/rendering_differences.md` (row 4-D10) and technical art's `lights.md` §7c say it is now drawn as
  a box light (a directional light cut to its volume, with a map, never the scene's main light). The new text states
  the current fact, says no rule here has been tested with a box light in a zone, and keeps RG1's check unchanged
  ("no block a `directional_limited`"). Whether a zone may use a box light, and so whether that check should stay, is
  open. The old `toolbox.md` line 17 carries the same out-of-date sentence.
- **Old lines 207-208 and 243-254 against `Docs/ArtStandards.md` §3 LT18.** The game page still gives the version-1
  shares ("torches, lanterns and wall lamps about the player's light ... a single candle about a quarter"); this file
  gives the later ones (about twice, about one and a third, about three quarters, about twice for a cluster). The new
  file keeps this file's numbers unchanged. The game page needs correcting.
- **Old lines 61-62: "Tall masses stand north and east and the camera side is low (ArtStandards §1)".**
  `Docs/ArtStandards.md` §1 does not say this (only EA10 in §2 touches the camera side). The new text points at level
  design's `navigation.md` N9, which states it.
- **Old lines 59-60: the camera is cited to "the level designer's `metrics.md` §1".** In the new level-design skill
  the camera (48.71°) is in `camera.md`; `metrics.md` §1 is the hero. The new text points at `camera.md`.
- **Old line 391: "(DATA: ledger L-33 ...)" for checkpoints lighting themselves.** Row L-33 of
  `Docs/Reference/PoE2/zone-generation-ledger.md` is about a generator bug (two checkpoint markers), not about lights.
  The citation is dropped; the rule and its client reading (27 checkpoint objects) are kept.
- **Old lines 464-465: "Light radius is a character stat (PROJECT: SPEC-008 Q2.2; task `ra87`)".**
  `Docs/Specs/itemization/SPEC-008-affix-pools.md` only records that light radius is to be added later; I found no
  game page that specifies the stat. The new text says "a character stat (game design's)" with no pointer.
- **Old lines 276-277, 337-338, 494-496: three readings "the culverts' re-test (`c4qa`)" was to make** (the lamps
  derived again under PoE2's falloff; the flame's hue under PoE2's chain; the player's pool's rings on the real light).
  I could not tell whether they were made. The new text says each "has still to be" read.
- **Old lines 233-235: step 2's "about 3 m" and the candles' "a metre or two"** are readings by eye awaiting
  lighting's own measurement (task `h8p4`). The new text says the measurement has not been made; not confirmed.
- **RG14 and RG16 craft attributions.** The old text cites only "[D R17]" and "[D R7]" (the lighting research's own
  proposed rules). The research table gives R17's sources as Vivian Yen (Ratloop Games Canada) and Riot's VALORANT
  clarity post, which the new text names; I did not check that those sources state the rule in these words.
- **RG17: "The player's light's range, strength and colour are the director's call."** This sentence is not in the old
  `rig.md`; it is added from the old SKILL.md's list of the director's calls, as the brief asks. It sits beside "a zone
  that tints it says why in its spec", which the old file has.
- The intro's old pointer "design part 4, §4.6" (the list of what changes in lighting's files) is not carried; §4.3
  (the formats) is.

### From `references/readability.md`

- **Melee ring distance: 1.7 m, 1.4 m or 1.5 m (old lines 390, 427 to 431, 493 to 495).** The old file says the ring
  is PROPOSED "until the level designer answers" and that the 1.7 m question "is asked of the level designer". The
  pointed file (`Docs/Act 1 scenes/waterlogged culverts/reviews/lighting_standins_level-design_r2.md`, "Your answers")
  holds the answer: agreed, at 1.4 m instead of 1.7 m, held once the views are shot again; plus rules for when a ring
  view passes and which views carry a ring. The old file never took it in, and after the answer the capture's median
  was re-read at 1.5 m (old lines 421 to 426). The test's ring is built at 1.7 m (`make_variants.py`,
  `validation/ring_twin.md`). I kept every 1.7 m statement as a description of what the test built, replaced the
  "proposed until answered" status with what the answer says, and added a short paragraph "Level design's answer on
  the ring" taken from that file. **This is the one place the new file says more than the old one. The director
  should confirm the distance (1.4 as agreed, or 1.5 as re-read).**
- **"Effects are 'lit, not glowing' (Engineering §10)" (old line 272).** `Docs/Engineering.md` §10 no longer says
  it: it now has each effect element "lit or unlit as PoE2's are" (57% of PoE2's effect draws unlit). I dropped the
  premise, kept RD15's rule and evidence, and stated what §10 says now. If the headroom rule was meant to follow from
  "lit, not glowing", its reasoning needs a look.
- **"Engineering §10's bloom and lifetime limits" (old lines 305 to 306).** §10 holds no bloom limit and no lifetime
  limit today (the words do not occur in it). Pointer dropped; RD16 keeps Riot as its evidence.
- **"rendering design part 8, G6" (old line 152).** No G6 in `Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md`.
  Dropped; technical art's `occlusion.md` O5 carries the fact (no character silhouettes).
- **Level design's C4 (old line 172).** The new level-design C4 is about far-side pack points; the "ranged monsters
  visible 8 m up-screen" number is in level design's `review.md` §3, which cites C4. I cite both.
- **"On High 13 of 40 where 17 of 38 did" (old lines 214, RD12) and RD19's round 3 story.** Evidence from when a
  High tier existed; kept as written. RD19 now says the player's light "then had a shadow map on the High tier alone"
  (from the decision row it cited).
- **The glance scorer's overlap (old line 446, a task id).** Whether it was changed is unknown; `glance.py`'s usage
  text still counts a point for every box it lies in, and level design's answer accepts that count for ring views. I
  stated that.
- **Environment art's `readability.md` (old lines 35, 97, 363, 370).** The new environment-art skill has no reference
  files yet, so I wrote "environment art's readability rules" with no file name. Old line 97's "environment art's
  video notes §10" resolved to Steven, GGG's lead map designer, in a 2025 interview (from the level-design research
  notes).
- **Stand-ins table, Effect light row (old line 398).** The old row had unescaped pipes in "M √(2 Σ|colour|)", which
  broke the table into seven columns. Escaped; no value changed.
- **`bands.json` key `monster_lit_ground_min` (old line 197)** and **hard check LH2**: kept as cited; LH2 exists in
  the new `review.md`. I did not check the new `templates/bands.json` (not written yet).
- **Added paragraph.** I put a five-line "whose decision is whose" paragraph under the intro, built only from
  statements already in the old file and the brief.

### From `references/gi.md`

- Old line 419 cites ledger row R-427 for "`water_specular_attenuation` is dead". R-427 is the three water wind keys;
  the row that says this key does nothing is R-434. The fact is right and is kept (without an id).
- Old line 8, "D-798 supersedes D-095's GI on High only": read as "the older rule that screen-space GI was only a
  High-tier stretch goal no longer holds" (intro), and option 6 of section 4 says the pooled lights are no longer used.
  If the director meant something narrower by "on High only", the intro sentence needs his eye.
- Old lines 258 and 396-397: "the floor's near-black share ... passed the 5% band in six views". GI20's wording means it
  went over the band in six views of 39; line 396's "passed its 5% band in six views" beside "passed the surround line in
  every view" reads as if it met the band. Kept as written in both places; the Culverts' `lighting_spec.md` §8 holds the
  argument.
- The intro says the GI "responds in the same frame" while GI18 and the response test accept one frame of lag (PoE2's GI
  traces last frame's second output). Both are in the old file; kept, with "one frame is the line itself, not a
  tolerance on it".
- Old line 21 says the GI-off pair is "a Windows capture (CLAUDE.md §7)". Restated with the reason from technical
  art's `radiance-cascades.md` §3 (look calls and GPU numbers are judged on Windows players).
- Old line 329, "(R-528)": the reason given in the new text (the resolution option other than 0 turns on the
  re-projector's view-space match, so it changes the GI's history) is taken from technical art's `radiance-cascades.md`
  §1 and the ledger row; the old file gave no reason.
- The research note behind section 3a (`Docs/Studio/research/technical-art/F_poe2_gi_shaders.md`) read build 0.5.5.8,
  while the port and the area-key defaults are from 0.5.5.10. Both build numbers are kept where each applies.
- `sources.md` §4 and `review.md` §1 are cited by section number on the assumption that the new files keep the old
  numbering.

### From `references/metrics.md`

- **Old line 16** cites the camera's numbers to the level designer's `metrics.md` §1 column E. In the new level-design
  skill they are in `camera.md` §1 and §2 (its `metrics.md` §1 is "The hero"), so the new file points there. That file
  says the look-at is 0.51 m toward the camera; old metrics.md says 0.5 m. Kept 0.5 m (no number changed).
- **Old lines 21 to 23** (32 m to the top corners, 28 m deep) against level design's `camera.md` "the eye's 29.0 m to
  the top edge's ground": probably three different measures (corner distance, corner depth, top edge's centre). Not
  checked; kept as written.
- **Old line 75** says the test of the measures "changed three things" and then lists eleven bullets. Kept as written.
- **Old lines 136 and 305** point at task c4qa for re-measuring (the monster ring under the marched player shadow; the
  review rig's 49.8 and 17 to 18 on the area file). The Culverts' test's own files (`area/README.md`,
  `lighting_spec.md`) still say that work rebuilds and captures the test, so the new text says "has yet to be measured
  again". If it has been done since, those two sentences need the new numbers.
- **Old line 268** says the capture measurements note §1 has the HDR10 conversion. §1 (Method) does not; the conversion
  for the Black Chambers run is in its §7 (and §5.1 for the spell clip). The new file points at §7.
- **Old line 275** says `DaylightToggle` and `HazePresets` "are rewritten as such overrides (rendering design part 4,
  §4.6)". The design names them in §4.2 (its map: "rewrite as timed overrides"), not §4.6, and both classes in
  `Assets/Game/Presentation/Rendering/` still swap a light's values and volume profiles. The new file says they are to
  be rewritten, points at §4.2, and says the code still swaps.
- **Old line 299**: the batch `plans` has no folder under the test's `captures/` any more, so it is named as a batch
  and not given as a path.
- **`templates/bands.json` against the table**: every key that has a row matches the interior column exactly
  (3.5 to 6, 8 to 18, 6, 5%, 20 and 13, 15, 15 / 20 / 12 / 2.5, 15 and 15). Three keys have no row in the table:
  `over_90_max` 0.01 (the table's "share over 90: under 1%" is given only for a boss arena with a large effect, and
  says "not measured" for interiors), `monster_lit_ground_min` 8.0 (the text's "lit floor's 8 points") and
  `decor_top_share_max` 0.5. Nothing was added to the file for them.
- **Old lines 30 to 32** mark the hero heights as read from the client. The script's own header adds that the class
  scale applying to the whole hero is inferred from its name and the shared skeleton, and that the game was not run.
  The new file keeps the old wording ("read from the client's class bodies and scales").
- **Old line 109** quotes the director's "we can do a and c". The options a and c are not listed in the old file; the
  rule around it (the glance count, with his eye and a judge's beside it) is stated.
- The file names `hard check LH2` as living in `review.md`; that holds only if the new `review.md` keeps the label.

### From `references/poe2-model.md`

- Old line 180: "Environment art's `readability.md` V9 repeats the demo's reading". The new environment-art skill has
  no `readability.md` yet (only `workflow.md` exists there), so the id could not be checked. The new text says
  "Environment art's rule that a zone reads without GI repeats the demo's reading" with no id. Whoever rewrites
  environment art's readability rules should correct that rule (it quotes the PoE1 slide and the 2023 demo).
- Old lines 321 to 323 and 329: "a lead, re-read on the rebuilt lights" and "The culverts' lamps are re-derived under
  PoE2's falloff (re-test ...)". The old wording does not say whether the re-test has run. The test's own
  `30_light_test/area/README.md` says the scenes are "not yet in a scene" on the rebuilt lights, so I wrote both as
  still to do ("to be read again", "when the test is run again on the rebuilt lights"). Correct if the re-test has run.
- Old line 352: "light radius is a stat (SPEC-008 Q2.2; game design's ...)". `Docs/Specs/itemization/SPEC-008-affix-pools.md`
  says the light radius item lines are dropped "until light radius exists", and the only code that reads it is
  `PlayerLightMath` (`virtual_light_radius_+%`). I kept the old claim ("light radius is a stat, a game design
  matter") without the spec pointer; whether the stat exists yet as a gameplay stat is game design's to say.
- Old lines 31 to 32: "the effect light pool retires, R-598". The ledger row is still a build row (retire once the
  Culverts' lights are in blocks), so the new text says "is being retired".
- Contradiction worth knowing (not in this file's numbers): `torch_ratio.md` section 8 (version 2) says the client's
  800-unit radius "is not the median radius the pool shows" and keeps a fitted 2.40 m, while PM28 and PM22 (old lines
  290 to 293, 353) say the base is PoE2's 800 units of median radius, "not fitted". PM31 already calls the torch ratios
  a lead for that reason; I left both as the old file had them.
- Old line 13: the speaker's role for Jonathan Rogers differs between sources (technical director in the research
  note, "game director" in PM19's heading). I wrote "Jonathan Rogers of GGG" and left PM19's heading as it was.
- Attributions I added from `A_ggg_lighting.md`'s own source table where the old text gave only a bracket code
  (PM5 the 2018 forum preview, PM7 and PM15 and PM21 the 0.1.1 patch notes, PM17 and PM19 the Blake and Fabian
  interview, PM18 the 2018 job posting, PM20 the lead map designer's interview, the "Return of the Ancients" reveal and
  the 2019 storytelling talk, PM21 Olofsson's 2019 talk, PM23 a Diablo IV lighting artist's page). Check if any reads
  wrong.

### From `references/reference-zones.md`

- Old line 72: the tomb's area file "(PROJECT: George, 11 Nov 2026; the brief had named `1_9`)". Restated as "the
  director named the zone; `1_9` had been assumed first". `H_poe2_area_settings.md` §3.2 ("Which tomb is the
  still?") was not re-read to confirm how the identification was made.
- Old line 178: "environment art's `readability.md`". The new environment-art skill has no reference files yet
  (`/home/george/dev/arpg-board/skills/environment-art/references/` is empty), so the file name could not be checked;
  written as "environment art's readability rules".
- Old line 213: environment art's rule id "E7" (grates as kit pieces with `LightSocket_` mounts). Same reason: the id
  could not be checked, so the id is dropped and the fact stated ("environment art's kit description, its light
  sockets").
- Old line 148: "`process.md` job 1, step 2" is written as "`workflow.md` PR1" (step 2 sat under PR1 in the old
  file). If the workflow editor gives that step its own label, this pointer should follow it.
- Old line 200: "URP's screen-space reflections retire with part 6's water ray" is stated as the present fact "URP's
  screen-space reflections are off" (technical art's `lighting-support.md` L5: "SSR stays off").
- Old line 5 dated the pinhole re-read (17 Nov 2026); the date is dropped as it does not bear on trusting the numbers.
  The first readings it replaced are all still given beside the re-read values.

### From `references/atmosphere.md`

- Old lines 44–45 against technical art's new `fog.md` F4: lighting says march C stands on "the scene height map at
  mip 3, the player's feet where no map is bound"; technical art's F4 says march C stands on "the player's feet as the
  floor plane, a stand-in for a scene height map". The shader (`Assets/Game/Art/Shaders/Include/ScreenspaceFog.hlsl`,
  `ArpgSceneHeightAt(rayDst.xz, 3.0, _FogFloorHeight)`) agrees with lighting's wording, which is kept; technical
  art's F4 looks one step behind.
- Old line 22 against technical art's `fog.md` F1: lighting says URP's distance fog is off "in every scene and
  builder"; F1 adds "(the lighting test scenes still keep theirs)". Lighting's wording kept.
- Old lines 51–53: the lead "one lamp lighting a dense haze filled a quarter of the frame with orange" cites the
  Culverts' test's `validation/look_calls.md`. That file holds the haze captures' numbers but not the sentence; the
  sentence is in the test's `targets.md` (line 189). The pointer is kept as the old file had it.
- Old lines 30–32: "blocker tops about ten metres from the lens" cites `round3_trims.md` §1; the section holds the p5
  of 0.0 and the trials, but the "ten metres" wording was not found in it. Kept as written.
- Old line 89: "lighting files it as a technical request" (wet characters). Restated as a need that goes to technical
  art with its acceptance capture. Whether wet character materials are technical art's or a character artist's
  decision is not stated anywhere I could find; the old text sent it to technical art, so the new text does.
- Old lines 70 and 114: "`arpg-vfx`'s". There is no vfx skill in the new board yet; written as "visual effects".
- Old line 7: "[A §2.5]" is `Docs/Studio/research/lighting/A_ggg_lighting.md` §2.5, which says no statement from
  Sannikov or GGG on how PoE2 renders fog or volumetric light was found; stated so.
- AT2, AT5 and AT6 are retired rules. Their labels are kept with what replaced each, so other files' references still
  land; the original rule texts were already gone from the old file.

### From `references/toolbox.md`

- **Old line 17 (TB1): "`directional_limited` is read and not drawn".** This is contradicted by the game's pages:
  `Docs/Studio/tech/rendering_differences.md` row 4-D10 says the box light was built on 29 Nov 2026 (drawn as a URP
  additional directional light cut to its volume, the URP patch's hunk P, shadowed from its own atlas, picked first by
  the four-map pick), and the new technical-art skill's `lights.md` §7c describes it (a dynamic light, 8 slots). I kept
  the old sentence unchanged so the files written in parallel agree, and did not rewrite craft on my own. If the
  correction is wanted it touches TB1, TB3 (old lines 32 to 34: the 31 dynamic lights are "spots and shadow-flagged
  points"), TB6 (old line 58: the pick's order "sun, point, spot") and `budget.md`'s table and LB2.
- Old lines 3 to 4: "`Tools/urp/README.md`, hunks A to K". The README now lists hunks beyond K (P, Q and R among them).
  I wrote "lists the patch's hunks by letter" and kept each hunk letter a rule names (E, G, I, J).
- Old line 92 (TB8): "`water_specular_attenuation` is dead (R-427)". The ledger's R-427 is about three wind keys; the
  row that says this is R-434 ("does nothing in this build, packed into `cube_brightness.z`, read by no shader"). The
  fact is kept with R-434's reason. R-434 also says `solid_specular_attenuation` acts only on the Phong branch, where
  TB8 says it "scales the reflection": left as the old text has it.
- Old line 60 (TB6) names the spot's key `distance_threshold` (PoE2's name, in
  `Docs/Reference/PoE2/rendering/tables/lights-keys.csv`); `budget.md` LB2a (old line 60 there) and technical art's
  `lights.md` call it `dist_threshold`. Each file is left as written.
- Old lines 106 to 107 (TB9) describe occlusion as "the materials' AO, the per-light contact shadow, the shadows and the
  GI's visibility" and cite `lighting-support.md` L3; L3 in the new technical-art skill words the list differently
  (textured AO, the kit's direct-light micro-shadowing, bent normals, the key's and the player's light's shadows, the
  GI's visibility). Kept as written.
- Old line 81 (TB7): "`RenderLayers` ... stays for the retiring zone kinds only". `RenderLayers.cs` and `ZoneLights.cs`
  are still in `Assets/Game/Presentation/Rendering/`, so the sentence stands today; it goes stale when they are deleted.
- Old lines 72 to 74, 106 to 115 (the four "Retired" rules): each cited the design's part 4 §4.6 or part 5 §5.6 only as
  where the retirement was listed for lighting's files; those sections are lists of other crafts' files to change, so no
  pointer is kept.

### From `references/budget.md`

- Old lines 24, 48 to 53 (the shadow-map row and LB2): the pick is given as "by type (sun, point, spot)" with "the sun's
  first". The new technical-art skill's `lights.md` §7c says a box light (`directional_limited`) is a dynamic light, is
  sorted first by the pick (type 4) and takes its map from its own atlas. Kept as the old text has it; see the same
  contradiction in the toolbox notes (TB1).
- Old line 60 (LB2a): "`dist_threshold` of 130 units". PoE2's key in `lights-keys.csv` is `distance_threshold` (the old
  `toolbox.md` TB6 uses that name); technical art's `lights.md` uses `dist_threshold`. Kept as written.
- Old lines 35 to 37: "The local maps' and the frame's costs under PoE2's pick are NOT ASSESSED until the rendering
  intake re-takes the frame (ledger R-001)". The ledger's later R-001 rows say the frame and the GI were measured since
  ("measured in D2g for the frame and the GI"), with the march's own line and the water read left. I kept "NOT ASSESSED
  until the whole frame is measured again under it" and could not tell from the ledger whether the local maps' line has
  been measured; technical art's `budgets.md` §1 is the place to read it.
- Old lines 67 to 68 (LB2a's check): "the culverts' re-test (`c4qa`) reads a pack monster in the player's pool on both
  bundles against the band". I could not tell whether that reading has been taken (the test folder's
  `validation/water.md` and `gi_pair.md` name the re-test; no file there is about the pack monster in the pool under the
  march). The check is kept as a reading to take on both bundles.
- Old line 100: the heading cited technical art's `review.md` §1. That file is `technical-check.md` in the new
  technical-art skill; its §1 holds the hard checks (R1: GPU lines within +20%; R2: the light caps; R3: the juiced pack;
  R6: the bundle switch). The five items of the old list are kept as written.

### From `references/grade.md`

- **Old lines 87 to 92 (GR5), numbers against the cited file.** The old text says a rig "tuned under URP's Neutral to a
  frame median of 8 points read 0.8 under ACES" and that contrast +12 "took the frame's near-black share from 9% to 15%
  and the play floor's from 2% to 6%". The cited
  `Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/look_calls.md` (Call 5, the valve view) today shows
  frame medians 9.2 (Neutral, no grade), 7.4 (Neutral, graded), 1.2 (ACES, no grade), 0.8 (ACES, graded), and for the
  grade a near-black share of 4% to 10% on the frame and 1% to 4% on the play floor. The old numbers are copied
  unchanged; they may come from an earlier capture round. "Neutral lifted the darks by 0.2 to 0.5 points on the play
  floor" agrees with `validation/tonemap_none.md` §3 (play floor median −0.36, range −0.51 to −0.19).
- Old lines 125 to 126 (GR7's check): "the outline's rim ... (rendering design part 8, §16.7)". §16.7 is a section of
  the reference, `Docs/Reference/PoE2/rendering/16-fades-and-outlines.md` ("Outlines: how they are drawn": the rim at ×
  20 in bucket 30), not of the design; the design's `08-fades-outlines-effects.md` §8.6 is where lighting's check of the
  rim is asked for. I pointed at the reference's §16.7.
- Old line 131: "Saturated red stays for blood and telegraphs (ArtStandards §2 EA3)". Checked: EA3 in
  `Docs/ArtStandards.md` §2 is "Floor lighter than edges, by value" and its last line is "saturated red only for blood
  and telegraphs". Kept.
- Old lines 6 to 7: "a zone sets only its area file's `camera.exposure`, `post_processing` and `post_transform` keys".
  Kept as written; `toolbox.md`'s table names the post keys as `camera.exposure`, `hdr_bloom_*` and `post_transform`
  (the `hdr_bloom_*` keys sit in the `post_processing` section of `area-keys.csv`, so the two agree).
- Old line 13: "[D R13]" is the craft research's own rule 13 ("Post goes on last and stays restrained"), drawn from Adam
  Alexander's interview and Riot's style guide. Restated as "our own craft research states it as ...".
- Old lines 134 to 135: "[TA-G] §6 item 4" and the other [TA-G] citations are technical art's reading of the client's
  renderer shaders; the legend does not give that note's build (the shaders are byte-identical between 0.5.5.8 and
  0.5.5.10 by the old sources file), so the new text says "technical art's reading of the client's renderer shaders"
  without a build.


### One sentence added in `references/reference-zones.md`

- §2 opens with "These four stills are the director's statement of the right darkness: how dark a zone is is the
  director's call." The old heading said "George's four targets"; the sentence states whose decision the darkness is,
  as the brief asks. Remove it if unwanted.

## 5. Dropped as process

Nothing of craft went with these. In short:

- **Reading orders and session rules:** "Read CLAUDE.md first, then PIPELINE.md", "preload arpg-imagegen" (now: images
  are made with the image generation skill, which this role is given alongside this one), "each is its own session,
  started from the producer's card", the Unity lock.
- **The pipeline as a process:** pass 1, pass 2 and pass 3, gates G1 to G3, "George approves at G3", "nothing you write
  approves your own work", three rounds of judging then the director, exit rules, the producer presenting a gate.
  Kept: the order of work, what each step is made from, each step's check, and what a finished lighting consists of.
- **Filing and folders:** "you write only in `<zone>/30_light/`", review-note files and their naming, severities
  (BLOCKING, SUGGESTION), change requests (CR), technical requests (TR), "every handoff file gets a task", "a
  Handoffs list", answering each note Fixed, Declined or Escalated. Kept: whose decision each thing is and what
  lighting must state to that craft (the piece, the place, the rule, the measurement, an acceptance test).
- **"Write the code yourself and file it as your own task"** (old SKILL.md §6): replaced by "game code outside
  technical art's rendering systems is written under `Docs/Engineering.md`".
- **Who the judge is as an agent** ("a fresh agent, never a fork", the judge's card). Kept: judge from the captures
  and the numbers only, what the evidence is, the rubric, the hard checks, NOT ASSESSED.
- **How to ask the director** ("ask in plain prose, several questions at once, as the studio's rules say"). Kept:
  which calls are his, and that a look question is put with captures and numbers, options side by side.
- **Citations and attributions:** every decision id (D-…), task id, ledger id (R-…, L-…, O-…), design-difference id
  (4-D10 and the like), rebuild stage id (D2b …), "look call N", "brief §N", "E gap N", review-note ids (LE-…, SI-…),
  "(George, date)", the director's quoted words. Each rule is stated plainly; where a decision changed an earlier
  one, only the rule in force is stated.
- **Origin tags and their legend** (DEV, DATA, OBSERVED, COMMUNITY, CRAFT, INFERRED, PROJECT, PROPOSED) and bracket
  codes ([A §2.7], [D:S19], [G] §5, [H], [X3], [TA-F], [R], [RD], [ZG]). Each sentence now says in words whose
  statement it is; every INFERRED and PROPOSED stays visible as "our own reasoning, not tested" or similar.
- **The skill's own upkeep:** `review.md` §6 (the provenance check of 20 random rules against their tags), the list
  of the director's decision rows, "the skill's diary of his rulings retired", access levels and "taken in by task"
  columns in the old sources file.
- **Windows-era paths:** the director's Videos folder and the extract's `C:\Users\...` path; "George's extract" is
  now "the earlier extract of build 0.5.5.8 (no longer kept as a source)". `python -I` became `python3 -I`. Kept,
  with the reason: look calls and GPU numbers are judged on Windows players.
- **`templates/lighting_rig.json`:** a retired format.

File by file:

### From `references/rig.md`

- "PROJECT: D-798 (3), design G3" on who writes the area file: kept as "the area file is lighting's; its water and
  ground keys are environment art's values".
- "built in D2 to D2h", "built in D2b / D2c / D2d", "answering studio/TR-010", "technical art's answer to studio/TR-003",
  the hand-over "H-L, ledger L-41, task `ze6p`": stage ids, request ids and task ids only.
- "brief §0 rule 5", "brief §2 gaps 8, 9", "gap 11", "gap 12", "design review item 3, option b": citations only.
- "lighting asks for the row by review note or change request" (RG2's masked row, RG11's object row): restated as
  whose file it is and what lighting states.
- "The request to environment art is then for the visible cause": restated as what lighting needs from environment art.
- "A block's hand-over carries what the prop's maker needs (... LE-1, LE-3, LE-7)": the list is kept under "What the
  prop's maker needs to know about a block".
- Review-note ids LE-4, LE-6, LE3-1 and "answered 18 Nov 2026, task `h29u`": ids only; the findings are kept.
- RG5a: "task `cp33` ... his words and the session's readings are in that task's Outcome. He answered 'yes' to the four
  steps as put to him": the ruling is stated plainly as the director's.
- All decision ids (D-495, D-596, D-631, D-640, D-689, D-711, D-716, D-727, D-728, D-730, D-731, D-737, D-738, D-798),
  ledger ids (R-330, R-617), task ids and dates of rulings. Where a decision changed an earlier one, only the rule in
  force is stated (a zone's lights keep their maps on Low; the player's light has no map on either bundle).
- "(task `h8p4`, after the producer commits the stills)".
- RG12: "G2 should be judged under a known one", "Pass 3 replaces it", "never appears in a G2 capture": restated
  without gate or pass numbers.
- RG17: "which replaces D-631's map on every tier and the Low downward spot of `changes/CR-002.md` and
  `quality-tiers.md` Q10's first form": the history of superseded forms.
- RG6, RG9, RG19: "(m7ar, 29 Nov 2026; design part 4, §4.6)" and "look call 6, D-798 (2)"; the labels stay as retired,
  with what holds instead.
- No rule was pure process, so no label is missing.

### From `references/readability.md`

- "Sources are numbered in `sources.md`" (replaced by: each rule names its evidence; `sources.md` lists the studies).
- "E gap 14", "E gap 15", "brief §0 rule 4", "brief §2 gap 13", "brief §6.1 item 7", "PIPELINE §6", "look call 6",
  "design review item 7, option b", "D-798 1b / 1d / 1e / (2)", "D-631", "D-488", "D-596 and D-643", "R-364",
  "studio/TR-003, TR-007, TR-011", "D4", "6-D15" (all citations; the rules stay).
- Task ids: xp3v, fhn8, hu2x, hq59, n7f6, ta3w, cme5, m29k, jv5e, f5fr, jgf9.
- The director's quoted words (RD12 on the Mausoleum stills; the ring-distance request) and their dates: restated
  as his calls.
- "It goes to the level designer as a review note" (RD9), "A change to where a cue stands is a change request to
  level design" (RD10), "the request goes to technical art and environment art" (RD18): restated as whose decision it
  is and what lighting states.
- "The level designer agreed the set on 12 Nov 2026, as owner of the combat-readability veto" and the pointer to the
  round 1 review file; the note ids SI-2, SQ-2, SQ-4, SQ-9, LV-1; "This is the row the veto is ruled on"; "not part of
  the veto": restated as level design's requirement.
- "The glance itself stays the veto reviewer's own, and George's at the gate": restated as the count standing beside
  the eye of level design and of the director.
- "a real G3 without it isn't ready": restated as "a dressed zone's lighting is not finished without it".
- "is a blocking gap" (RD19): restated as "fails the zone until it is fixed".
- "the pass includes the fixed walk as a clip" (RD21): "the capture set includes".
- "Melee ring (from 15 Nov 2026 ...)", "Telegraph, strip (from the first zone pass on)" (now "from the first dressed
  zone on"), and every date that only dated a ruling, a task or a re-reading.
- "fresh agents" in the glance count: "fresh readers, who have seen nothing else of the zone".

### From `references/gi.md`

- Who ruled what and when, with decision ids: D-798 ("1b", "1c"), D-704, D-717, D-095, D-689, D-532, D-593, D-711,
  D-730, D-636. Each rule is stated plainly where it applied.
- Task ids: eg6n, aex6, z2sz, sj8h, b24r, x5d8, c4qa, zn5b, m7ar.
- Ledger ids R-362, R-363, R-364, R-427, R-528, R-598, R-637, R-644, R-649 and the design difference 5-D14; rebuild
  stage ids D2, D2e, D2f, D2g, D3a.
- Section 4's "and who decided": the dates and the tasks of the director's pick and of the proof's adoption on High.
  Kept: the six options, each one's state and why, and the property that chose between them.
- Section 6's "The hand-back is done" paragraph (who handed the proof's feature to whom, which task rewrote this file).
  Kept: what lighting writes in the area file, which captures a zone takes, that the GI is technical art's system and
  what lighting states to it, and that the Culverts' pair must be shot again.
- Section 5, "Who rules": the `judge` agent "never a fork". Kept: marks are numbers; the two things judged by eye go
  to a judge working only from the captures and the numbers, with what that judge is given.
- GI14's "named together in the review note" and GI16's "lighting asks for the trim ... the request names the effect":
  restated as whose decision it is and what lighting states.
- All origin tags and bracket codes; timestamps of the video clips.
- Dates of rulings. Three dates are kept because they date measurements: 19 Nov 2026 (technical art's walk and the rig
  pair, both on the proof-era cascades; twice) and 11 Nov 2026 (the director's recorded PoE2 spell pair).

### From `references/metrics.md`

- Decision ids and their attributions: D-596, D-643 (the play camera is PoE2's), D-631 and D-798 "1d" and "1e" (the
  player's shadow, the shadow pick), D-689 (screen-space occlusion removed). The facts are stated.
- Task ids: x82g, x5d8, m29k, qv5x, cme5, jv5e, c4qa, xp3v, f5hy, d9rn, h29u; "studio/TR-007" (masks from the harness)
  and "brief §6.1 item 7" (EXR before the encode) became "technical art's system; lighting states the need with an
  acceptance test"; review note id LE3-1; ledger row R-528 (its reason is stated instead).
- Dates that only dated rulings or tasks (10, 11, 14, 17, 18 and 19 Nov 2026). One date kept: 11 Nov 2026 on the
  review rig's measurement, because it says the numbers predate the area store.
- "approved by George" on the review rig; "George looks at the gate" (now "the director looks at them himself");
  "the level designer's veto" (now "level design's requirement"); "pass 3" (now "lighting the dressed slice / zone");
  "A zone pass can use" (now "A zone's lighting can use"); "the judge's mood row" (now the rubric's mood row in
  `review.md`); the quote marks and attributions on the director's words ("the right darkness", "B", "we can do a and
  c").
- Origin tags (PROJECT, DATA, OBSERVED, INFERRED) and bracket codes ([G], [F], [X3], "track D §H.1"), each restated in
  words; every INFERRED stays visible ("our own geometry", "our own judgment, not tested", "our own guess, not
  tested", "our own reasoning").
- "with `arpg-ui`" became "with the game's UI".

### From `references/poe2-model.md`

- Decision ids and their quoted parts: D-798 with "1a" to "1e" and "(3)", D-599, D-532, D-593, D-631, D-716; the
  design-difference id 4-D09; O-178; Q10; CR-002. The rules they carried are stated plainly.
- Ledger ids R-331, R-332, R-362, R-363, R-427, R-434, R-472, R-507, R-598 (each fact kept: "registered by nothing",
  "a switch, not a radius", and so on).
- Stage ids of the rendering rebuild (D1c, D1d, D2, D2b, D2c, D2d, D2g, D2h) and the task ids beside them.
- Task ids on readings and re-tests, and "(George, date)" attributions on rulings (PM25, PM28, PM31, PM22, PM23).
- The sentence that sources are numbered in `sources.md` with its list of codes, and the DEV / DATA / INFERRED tag
  convention; replaced by plain statements of origin in each rule and a short list of where the evidence is kept.
- Dates of rulings and of readings (the builds 0.5.5.10 and 0.5.5.8 are kept instead). One date kept: the options page
  capture of 10 November 2026 (PM11), because an options page changes with patches.
- Video timestamps and frame file names.
- "superseded" pointers to the old tier rules' ids (kept as one plain sentence in PM4).

### From `references/reference-zones.md`

- Old line 9: "(George, 14 Nov 2026)" as the authority for copying area-setting numbers; the rule is kept and points
  at `Docs/Reference/PoE2Sources.md` ("The order and the copying rule"), which holds it.
- Old line 214: "(`rig.md` RG11; TR-003), and the request is for the visible grate": the request id is dropped; kept
  as "the visible grate is environment art's ... what lighting states to environment art is the need for the visible
  grate".
- Old line 201: "(6-D15)" on the water section's numbers being environment art's: id dropped, the split of decisions
  kept.
- Old lines 132–142: the "DEV:" tags and video timestamps on Roberts' quotes; the quotes stay verbatim, attributed
  once above the list to Mark Roberts at ExileCon 2026 (machine transcript). "INFERRED" on "the arc is not a ramp" is
  kept as "our own reading of the table, not something GGG said".
- Frame ids of the Act 5 study's stills (four places in §4) became "a still in the Act 5 study".
- Nothing else in this file was process.

### From `references/atmosphere.md`

- The stage and task that built the fog ("the rendering rewrite's D2h (task `mn2q`, 26 Nov 2026)"), and "built in D2h".
- On AT2, AT5, AT6: "(m7ar, 29 Nov 2026; design part 5, §5.6)", the task that retired them.
- Decision, look-call and ledger ids: D-798 "1g", 5-D11, 5-D15, 5-D16, 1-D17, R-331, R-657, R-659, R-663, O-178, D3d.
  The fact each carried is stated (both bundles; a quarter of the render size; no air layer; distance fog off; the
  attachment swaps at 0.5; the player's feet where no height map is bound; no graph places `LightShaft`).
- AT1: "(PROJECT: the level designer's `review.md` §3, C4)" became a plain pointer to level design's `review.md` §3,
  which holds the 8 m line.
- AT1's check: "a Windows capture: CLAUDE.md §7" became the reason (the capture players are Windows DirectX players).
- AT7's check: "the judge's restraint row" became the rubric's "Bundles and restraint" row (`review.md`), scored by a
  judge working only from the captures and the numbers.
- AT9: "(PROJECT: George, 11 Nov 2026, design review item 4)" became "the director's ruling for the whole game
  (`Docs/ArtStandards.md` §3)", which lists it. "lighting files it as a technical request" and "the wet-characters
  request" became a stated need with its acceptance test.
- Origin tags (CRAFT, DEV, DATA, PROJECT, INFERRED) became names: Vivian Yen (Ratloop Games Canada) and Adam Alexander
  (Hardsuit Labs) for AT1 and AT7; Blizzard's "Peeling Back the Varnish" for Diablo IV's volumetrics; Mark Roberts at
  ExileCon 2026 for the rain quotes (timestamps dropped, "machine transcript" kept); "by our own reasoning, not
  tested" for the encounter-darkening line.

### From `references/toolbox.md`

- Intro: "Track C wrote the first version"; "technical art's hand-overs"; the tag legend sentence ("DATA means ..."),
  restated as one plain sentence saying where the file's facts were read from.
- All decision, ledger, design-difference and stage ids, and the task ids beside them: D-798 "1a", "1d", (2), (3);
  D-689; D-532; R-617, R-427, R-598, R-576, R-331, R-332, R-016, R-580, R-528; 4-D09, 4-D10, 4-D15, 4-D16, 4-D17, 4-D21,
  5-D09, 5-D11; D1c, D1d, D2b, D2c, D2d, D2e, D2f, D2h; `mf39`, `an8c`, `y37f`, `ya35`, `j586`, `mn2q`, `wx6c`, `vv94`,
  `k6ka`, `m7ar`; "look call 6"; "design G3"; "studio/TR-013". The rule each one backed is stated plainly in its place.
- "Whose setting": the third column's heading "lighting asks by request" became "lighting states the need"; the line
  under the table lost "he approved on 11 Nov 2026 (SKILL §8)" and keeps that the split of the area file is the
  director's decision.
- TB16: "George will upgrade ... (10 Nov 2026)" became "the project upgrades when 6.7 ships final, not on the beta (the
  director's call)"; "The skill is written for 6.6" became "This file is written for 6.6".
- The retirement dates of TB6a, TB9, TB10, TB11 (29 Nov 2026) and the task that made them.

### From `references/budget.md`

- Intro: "its technical check blocks on it", "asks by technical request ... to raise one", "(PROJECT: George, 10 Nov
  2026, brief §2 gaps 6 and 7)". Kept: each line's number is technical art's, lighting spends it and may spend less, and
  a line is raised only with a measured reason.
- Ids: D-798 "1a", "1d", "1e", (2); D-631; "look call 4"; ledger R-611, R-620, R-001; 4-D09; "built in D2c, `an8c`",
  "built in D2d, task `y37f`"; tasks `f5fr`, `y3nq`, `uhy3`, `c4qa`; technical art's `changes/CR-002.md`; the dates of
  the rulings (23 Nov, 12 and 13 Nov 2026).
- LB2a: "This replaces George's rule of 12 and 13 Nov 2026 ..." became "This replaces an earlier rule that it cast a map
  on every tier, and the downward spot Low used for it (`PlayerLightTiers`, retired)".
- LB7: "Ask to raise a line only with a number. A request names ..." became "A line is raised only with a number. The
  line is technical art's. Lighting states the need: ..."; its check "the request's acceptance test" became "the
  acceptance test for the higher line".
- Last section: the heading's "(PIPELINE §2; its `review.md` §1)"; "It never blocks ... A block names the number and the
  fix; lighting fixes it in the rig and the check re-runs" became "It never fails on how the zone looks. A failure names
  the number and the fix; the fix is made in the rig and the numbers are measured again".

### From `references/grade.md`

- Ids and their dates: D-491, D-689, D-693, D-798 (3), D-532; R-580, R-332, R-016, R-385, R-331, R-407, R-579; 3-D12;
  "look call 8-L1"; "built in D2, `f2g6`, and D3c, `u9br`"; "Since D1c (`wx6c`, 25 Nov 2026)"; tasks `ze6p`, `x5d8`,
  `k6ka`, `v8de`; "the hand-over H-L item 3"; "(told in both intakes' inboxes)"; "George, 11 Nov 2026" three times;
  "George, 17 Nov 2026".
- GR1: "The judge's restraint row" became "A judge working only from the captures and the numbers scores the rubric's
  restraint row (`review.md`)".
- GR2: "the `zone=N` tags ..., a graph's `EnvironmentOverride` and the sectors in a room are level design's files, asked
  for by review note" became "... are level design's: lighting states which room, sector or sub graph needs which
  environment". The date on "Not joined yet (29 Nov 2026)" went, since the statement was checked against the code today.
- GR5: "lighting's proposal with captures, technical art's check ..., and George's approval" became "argued by lighting
  with captures, measured by technical art for black point and cost, and decided by the director". "D-693's switch and
  `k6ka` are superseded by the chain" went; the fact (URP's grading mode and LUT size no longer matter) stays.
- GR7: "(`arpg-vfx`'s hand-over)" became "(what an effect's maker needs to know)".
- GR10: "the fix is a request to technical art with the capture; the camera's settings aren't lighting's" became "the
  camera's settings are technical art's: lighting states the need with the capture".
- GR11 and the calibration section: "parked ..., the screen for `arpg-ui`" and "the screen is `arpg-ui`'s (`v8de`)"
  became "both are parked in `Docs/PARKING_LOT.md`" and "the screen itself is UI work".


## 6. Counts

- Old: 34 files, 613,842 bytes: SKILL.md, 13 references, 11 templates (401,083 bytes of prose and
  data) and 9 scripts (212,759 bytes).
- New: 26 files, 414,914 bytes: SKILL.md (153 lines, description 394 characters), 15 references, 10
  templates. No scripts.
- Rule labels: 192 defined, none lost. "Check:" lines: 88 old, 88 new.
- Editors' working notes, one per reference file, with the old line numbers behind every item above:
  `/tmp/claude-1000/s/031595021090/scratchpad/lighting-work/notes-*.md`. The shared brief and the checker are `/tmp/claude-1000/s/031595021090/scratchpad/lighting-work/brief.md` and `/tmp/claude-1000/s/031595021090/scratchpad/lighting-work/check.py`.
