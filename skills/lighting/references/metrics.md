# Metrics: the camera, the measurements, the bands, how captures are taken

Measure, don't only describe. URP has no histogram, waveform or light meter (`toolbox.md` TB14), so scopes come from
captures: `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/measure.py` (to be moved into the game repo's
Tools/) reads a capture as displayed and writes numbers that a judge working only from the captures and the numbers
can read. It never decides a look. How dark a zone is is the director's call; the zone's bands (the targets §5,
`templates/targets.md`) say what passes, and the director's PoE2 stills say where the bands start.

## 1. The scale, the camera and the measures

**The value scale.** A pixel's sRGB is linearised, weighted to Rec. 709 relative luminance and put back through the
sRGB curve: 0 is black, 100 is white, 50 is the grey a monitor shows for sRGB 128. One step is a "point". It is the
same scale as environment art's `value_band.py` (its 0–255 luma divided by 2.55), so the two tools agree: they were
checked on the same stills. The director's dark target stills have frame medians of 4 to 5 points, which is sRGB 10 to
13 in 255.

**The camera** is the play camera, PoE2's own (the numbers are level design's `camera.md` §1 and §2): yaw 45°
(south-west of the player, looking north-east), **48.71° above the ground, a 30° vertical field of view, 21.4 m from
the eye to its look-at on the ground 0.5 m toward the camera from the feet**. The game's camera looks at the player's
transform, 1 m up, so the same view there is 20.1 m with a 1.39 m lead-in (our own geometry, worked with
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/camera_scale.py` (to be moved into the game repo's Tools/)
and level design's `camera_frame.py`). It sees about 20.7 m across at the player and 16.2 m deep (9.5 m ahead, 6.7 m
behind); the feet stand 53% up the screen. The ground is about 18 m from the lens at the bottom of the screen and 32 m
at the top corners. The camera's planes are PoE2's, 0.75 m and 30 m (the area's `camera.near_plane` 75 and `far_plane`
3000 units; `Docs/Studio/tech/rendering_design/01-frame.md`), and the far plane cuts by depth along the view: the top
corners' ground lies about 28 m deep, so the whole floor in view draws (our own geometry). The plane culls surfaces,
not lights: a light is kept while its range's bounds meet the view (`LightGather`'s view test), so what matters is
whether a surface it reaches is drawn, read in the gather's report and on the capture; area layers blend by the
player's position, not by depth. Every capture that is judged is from this camera at 1920×1080. A capture's camera is
checked before it is measured by its own settings, written beside it, and by the feet standing 53% up the screen.

**The yardstick is PoE2's hero, never ours.** Today's hero model is temporary and the heroes are to be about PoE2's
size, so its height gives wrong data. PoE2's heroes are **1.71 to 1.95 m** by class at the tile's scale (read from the
client's class bodies and scales: one body of 189 units, Ranger and Huntress ×0.9 up to Warrior ×1.03;
`Docs/Studio/research/lighting/data/poe2_hero_heights.py`). The hero in the director's PoE2 capture
`unearth_dark.mp4`, headgear on, is 184 units through this camera (measured on its frames, 178 to 189;
`camera_scale.py`), and at this camera a 1.84 m figure is 11.35% of the screen's height, as the capture's 11.3%. A
"character height" (ch) read off a PoE2 frame is that frame's hero: turn it into metres with that hero's class height
when it is known, else at 1.8 m (the classes' median, 1.78). A size or distance measured off our own captures is
measured against a stand-in of known size (the 1.8 m figure, a marker post, the 2.5 m cell), not against today's hero
model.

The captures of the Waterlogged Culverts lighting test (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`) were
taken at the earlier camera, 57°, 45°, 11.5 m, through round 5; since round 6 they are at this one, and round 5's are
compared with them only through numbers that don't depend on the view.

PoE2's own frames are read through the same camera, as a pinhole: `camera_scale.py` turns a figure's height on screen
into world units and a point on screen into ground distance in figure heights, and the `added` command of
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/hdr_clip.py` (to be moved into the game repo's Tools/)
uses it. The research's distances that were read flat before the pinhole existed were re-read where the frame is at
hand (the capture measurements note, `Docs/Studio/research/lighting/G_capture_measurements.md`, §9): from the ExileCon
streams a distance comes out about 0.7 of what the video notes (`F_video_notes.md` beside it) wrote; from the
director's Black Chambers clip the rings and reaches stand.

**Regions.** A measure needs to know what is where: `floor`, `edge`, `player`, `monster`, `telegraph`, `effect`,
`beacon`, `source`, `loot`, `background`, and `hud` (left out of everything). They come from `regions.json` (boxes or
polygons in fractions of the frame) or from masks the capture harness renders. Floor and edge regions are drawn from
level design's walk rectangles, not from where the light falls. The header of `measure.py` documents the file.

| ID | Measure | How | Answers |
|---|---|---|---|
| M1 | Value percentiles (p1, p5, p25, p50, p75, p95, p99) of the frame and of each region; each region's chroma and hue | histogram; CIELAB for colour | how dark; whether the value plan is met; how grey and how cool |
| M2 | Floor against edge | floor p50 minus edge p50 | RD3; `Docs/ArtStandards.md` §2 EA3 |
| M3 | Near black | share of pixels under 2 points, in the frame and on the floor; the frame's lowest value | RD4; the black point (GR6) |
| M4 | Near white | share over 98 points, and over 90 | bloom discipline; headroom (RD15) |
| M5 | Figure against ground, per player, monster, loot and beacon region | the figure's light side (its p95 above the ground's median) or dark side (the ground's median above its p5), whichever is larger, against a ring round it; again on a 320-pixel thumbnail | RD11, RD12, RD17 |
| M6 | Telegraph against ground | M5's bright side, plus the CIELAB colour difference (delta E) between the telegraph's *mark* (the quarter of its box that differs most from the ground, so a thin line counts) and the ground, in normal vision, greyscale, protan, deutan and tritan (DaltonLens: Viénot 1999 and Brettel 1997, full severity); and the same for the ground's own texture, to compare with | RD14 |
| M7 | Who owns the top | which regions hold the brightest 1% and the most saturated 1% of pixels | RD1, RD18 |
| M8 | Two-value read | threshold midway between floor and edge medians; lit share of the floor; lit regions on it | RD5 |
| M9 | Beacon rank | a beacon's p95 against the p99 of everything that isn't combat and isn't another beacon, and the same for chroma: it may win on either | RD9 |
| M10 | Pools | peaks of the blurred frame 8 points or more above its median; count and spacing | RD6 |
| M11 | Pair | two frames of one view (the Low and Default bundles; Low is GI off, `screenspace_effects` 1 against 2): the difference of every number; share of pixels that moved more than 5 points | RD19, RD20 |
| M12 | Target match | value and hue histograms of a capture against its target image | the mood row of the rubric (`review.md`) |
| M13 | Sequence | mean value per frame of the fixed walk; frame-to-frame change; pools per frame; with regions, each layer's p50, p95 and per-pixel change per frame; with `--baseline`, the light a candidate adds and its response timing (`gi.md` §5) | RD8, RG10, GI9 |
| M14 | Glance count (`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/glance.py` (to be moved into the game repo's Tools/)) | fresh readers are given each fight view's 320-pixel greyscale thumbnail and nothing else, and list every body they see with its place; the lists are scored against the regions file | RD11, RD12: level design's requirement holds a monster to "found at a glance"; hard check LH2 (`review.md`) |

**What the measures can't do.** M5 reads a box's tails, so a loose box over a busy floor flatters the figure: keep
boxes tight, or use masks. M7 is only meaningful with full masks or generous boxes: with a few sample boxes most of
the top lands in "unmarked". With no fight on screen M7's decor share counts the player's own pool on the floor and an
exit's daylight as decor, so it reads 60 to 70% in a travel view that has no decoration in it (a judge's note in the
Culverts' test, round 3): read it on fight frames. M2 assumes the edge is solid surround: an edge region over lava,
fog or lit mist is expected to read above the floor and is named as such in the targets (RD3). M10 counts bright
blobs, which includes a lit floor patch as well as a lamp. A measurement supports the eye; it doesn't replace judging
in play (RD21).

**Did the measures separate readable from unreadable?** The first use of a measure is to test it on frames our
research notes already call readable or not (the craft research's first test:
`Docs/Studio/research/lighting/D_lighting_craft.md`, "What to test first"). The result is in the capture measurements
note §6, and it changed three things:
- **M5 holds on clean stills and not on video.** On the director's PoE2 stills it puts his one hard case (a fire
  behind the figure: 11.5 and 16.0) clear of his four targets (24.8 to 31.5). On video frames a readable player
  measures anywhere from 6 to 70, because of resolution, bitrate and what stands beside the figure. So M5's band comes
  from the director's stills and applies to our own captures; video frames carry no M5 rule.
- **M9 gained chroma,** because PoE2's checkpoints win on saturation while sitting lower in value than the zone's
  lights.
- **M6 was changed after its first real use.** Comparing a telegraph box's median colour with the floor missed PoE2's
  thin rune circles altogether. It now reads the mark's pixels. On PoE2's 2023 boss demo that separates warnings (mark
  delta E 22–81, 2.6 or more times the floor's own texture) from lingering hazards (median 18, about the floor's
  texture). The telegraph row's starting values are the lowest any PoE2 warning measured.
- **M7 and M8 need masks** from the capture harness before a band rests on them; with boxes they are a record.
- **M5 misleads on monsters in both directions, so M14 is read beside it** (the Culverts' test, rounds 3 and 4; level
  design's reading of the stand-ins). A clean dark capsule on a lighter floor scored 9 and was the clearest thing in
  frame; a textured body on a grate's hard grid scored 17 to 20 and dissolved on the thumbnail, and on soft pools,
  where it is plainer to the eye, it scored 14. M5 on a monster row is a tracking number and a record
  (`readability.md`, "The stand-ins"); M14 is the count of what a reader who has seen nothing else finds. It is a
  model's glance, not a person's.
- **M5 does not tell a monster from the floor it stands on** (the director's PoE2 stills of monsters inside the
  player's light, and of the same zone with none; the capture measurements note §7,
  `Docs/Studio/research/lighting/data/monsters_with_and_without.py`). A box with a pale monster in it scores a median
  26.3; the same box on an empty still, at the same place relative to the player, scores 26.7, and 126 of 141 empty
  boxes score 15 or more. Inside the player's light M5 reads the pool: its fall-off across the box and the floor's
  bright seams. PoE2's own dark monsters with no effect score 10.0 to 36.7, two of five under 15. So a monster row's
  M5 is evidence of nothing by itself, in either direction, and the band on it (15) rests on nothing. **The director's
  ruling:** the hard check is the glance count (M14, below) with his eye and a judge's beside it, and a monster row's
  M5 is a record that fails nothing (`measure.py --bands` prints it as a REC line). What a monster does change in its
  box is the dark end and the colour: p5 falls from about 11.5 to 2, p50 by 8 to 13 points, and a pale or red body's
  colour stands 13.5 off the ground's where the floor's own stands 4. Two candidates stood: the box against the same
  box on a capture with no monster in it (a twin capture: ours to make for any view; not adopted; the melee ring now
  stands at PoE2's distance, so the two can be laid side by side: the test's `validation/ring_twin.md`), and the
  glance count, which the director chose. The first control tried was
  `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/floor_control.py` (to be moved into the game repo's
  Tools/), the box moved onto ground beside the monster; it understates the floor, because a neighbouring place lies
  farther from the pool's centre, and is kept only for views that have no twin.
- **M14 is hard check LH2, held against PoE2's own share.** The director's ruling is the glance count with his eye and
  a judge's beside it (the capture measurements note §7, `Docs/Studio/research/lighting/data/glance_george/`,
  `templates/glance_reference.json`). The reference: on the director's stills of PoE2 monsters inside the player's
  light, two fresh readers both found 13 of the 27 with no effect on them (48%) and at least one found 21 (78%), group
  marks counted; on seven stills with no monster they listed nothing but the player in four, and a statue or broken
  pots in three. A zone passes when its held bodies' share on each line is short of the reference's by less than one
  body. The Culverts' test slice scored 43 and 46 of 52 (83% and 88%), the old map 20 and 20 of 23. What the count is
  worth:
  - A pack standing close is marked as a group, so the readers' brief asks for the number of bodies in it and the mark
    counts for that many. Body by body, PoE2's share read 9 and 13 of 27.
  - Two pairs of readers differ. A first pair, on a brief without the group number, found 10 and 18 of the same 27
    body by body, and 21 and 22 of the old map's 23 where the second pair found 20 and 20. So a set within a few
    bodies of the reference is not told apart from it, and the reference's share is a floor that catches a zone whose
    monsters are lost, never the mark of a good one.
  - A statue is listed as a figure.
  - The reference's monsters stand at melee distance, 0.6 to 2.6 player heights from the player, where the light is
    brightest. The stand-in set's melee ring stands there (`readability.md`, "The stand-ins"), so a zone's count is
    read on it beside the pack.
  - **Bodies standing close share a point.** The scorer lets a point count for every body whose grown box it lies in;
    the ring's projected boxes overlap, and a point between two touching bodies counted for both (36 of 36 where one
    body to a point gives 25 of 36: the test's `validation/glance_ring.md`). Until the scorer is changed and the
    reference read again, read a ring or a tight pack one body to a point as well.
  - The reference was made with the brief in `glance.py`, a 320-pixel thumbnail, a margin of a quarter and two
    readers: change any of them and make it again on the director's stills.

  The count can show a problem and is never the last word: a judge working only from the captures and the numbers
  reads the fight frames beside the director's PoE2 stills, and the director looks at them himself.
- **A monster row's ring is not where its light is read** (the Culverts' test, round 4). Once the player's light cast
  its shadow (then a shadow map on every tier; now PoE2's screen-space march on both bundles, on which this has yet to
  be measured again), a body 3 m from the player threw its own shadow into the ring round its box, and the ring's
  median fell under the lit floor's 8 points: the measure called a body inside the player's light "on unlit ground". A
  body the set places inside the light radius is marked so in the regions file (`in_player_light`) and held whatever
  its ring reads.
- **M9 no longer ranks a beacon against another beacon** (the Culverts' test, round 2). An exit and the checkpoint
  beside it are both the way on, and each counted as the other's rival: brightening the exit's daylight took the
  checkpoint's gap from 15 to 1. An exit lit by an opening is ranked by its pool on the floor, the pool's whole
  radius, or its own spill counts against it.
- **A pair has a tolerance of one point** (the same test). Two tiers' frames of a row nothing changed differed by up
  to a point (anti-aliasing, and the screen-space occlusion the High tier then had, since taken off every bundle), so
  a value that close to its band lands either side of it. The two bundles differ in their upscaler as well (NIS at
  full size on Default, FSR 3 at 1 / 1.7 on Low: technical art's `quality-tiers.md` §1), so the point stands until a
  bundle pair is measured. A row differs between bundles when it passes on one and fails on the other with the two
  values more than a point apart; closer than that it is "at the line", listed and not failed.
- **The two-value view is cut at M8's threshold, not at Otsu's** (the same test, round 3). The `views` command of
  `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/previews.py` (to be moved into the game repo's Tools/)
  cuts at Otsu's threshold of the whole frame unless it is given one, and a fight frame holds a telegraph at 70
  points: the cut lands far above the floor, and the view shows where the brightest things are, not the lit floor. Two
  judges read "three islands" from views cut that way. Pass `--threshold` with the midpoint of the play floor's and
  the edge's medians, and write the cut beside the view; both builds of a pair get the same rule.

A measure that doesn't separate carries no rule.

## 2. The value bands, by kind of zone

**Every band is uncalibrated.** The director named four PoE2 stills as the right darkness: the candle-lit tomb and the
Black Chambers for interiors, Clearfell at night, the Ziggurat Encampment by day. The starting bands below are their
measured values, widened a little because one or two stills per kind is thin evidence (the widening is our own
judgment, not tested). His pick among three value plans in the Culverts' test confirms or moves the interior band,
because the stills were measured on PoE2's materials and post, and ours differed (our post is now PoE2's chain and our
materials PoE2's model). Full tables, the method and every frame are in the capture measurements note.

**The interior band's first calibration.** Of the three value plans lit on the Culverts greybox the director picked
plan B. As measured there once his other rulings of that day were in the rig, over eight views on Low: frame median
5.7 (3.9 to 7.8 by view), 20% of the frame near black, play floor 9.1 (8.0 to 11.2), edge 1.5, 4% of the play floor
near black. So the floor rows stand as they were, at their low end, and **for a view that is nearly all floor the
frame median's band reaches 8**, not 6 (the mean is inside 6). This is one zone on placeholder surfaces: lighting the
dressed slice measures it again, and the other kinds of zone are still uncalibrated.

| Measure (points) | Interior | Night exterior | Day exterior or town | Boss arena |
|---|---|---|---|---|
| The director's PoE2 stills (frame p50) | tomb 4.0; Black Chambers 5.0 | Clearfell 4.4 (two more of his: 4.2, 5.1) | Ziggurat 20.5 | Doryani's arena 7.8–9.6 |
| Frame median | 3.5–6 | 3.5–6 | 17–26 | 7–10 |
| Frame spread, p95 minus p50 | 14–21 | 10–15 | 30–45 | 12–17 |
| Frame p99, no effect on screen | under 40 | under 30 (36 with a waypoint in view) | under 80 | under 40 |
| Floor median | 8–18 | 5.5–9 | 30–50 in sun; 8–12 in shade | 13–23 |
| Floor above edge | 6 or more | 1.5 or more, and EA3's 10% | 20 or more in sun | 5 or more |
| Floor near-black share | 5% at most | 5% at most | 0 | 1% at most |
| Frame near-black share | 12–30% | 5–20% | under 5% | under 2% |
| Lowest value; p5 | 0; 0.4–1.1 | 0; 1.1–1.5 | 0; 2.7 | 0; 3.7–4.4 |
| Floor chroma; hue | about 5; cool (240–290°) | about 5; cool (275°) | about 17; warm (100°) | about 6; cool (230–255°) |
| Player stands off (thumbnail) | 20 or more (13) | 20 or more (13) | 20 or more (13) | 20 or more (13) |
| Monster stands off, where light reaches it (RD12) | 15 or more | 15 or more | 15 or more | 15 or more |
| Telegraph: bright side over the ground; mark's delta E; the same in greyscale and each colour-vision view; mark over the ground's texture | 15; 20; 12; 2.5 times | the same | the same | the same |
| Beacon above others' p99: value, or chroma | 15 or more, or 15 of chroma | the same | not measured | not measured |
| With a large effect: frame p99; share over 90 | not measured | not measured | not measured | 83–85; under 1% |

What the stills show beyond the bands (all measured on the stills and studied frames; the capture measurements note):
- **Interiors and night frames have the same median; the floor is what differs.** A torch-lit hall's floor sits at
  10–16 points, a night clearing's at 6–8.
- **The player stood 25–31 points off the ground in all four targets,** light on dark, and 17–24 on a thumbnail: the
  starting bands are set below the lowest of those.
- **Colour is at the sources.** Floors are nearly grey and cool; candles are warm (hue about 65°), a waypoint is the
  most saturated thing in frame (chroma about 30 against 5 on the floor).
- **By day the sunlit floor is about five times the shaded floor** (45.8 against 9.6 points).
- **In dark zones the brightest floor is under the player:** PoE2's player light puts about 27 points at the feet
  where the zone's ambient is 3 (seen on PoE2 gameplay footage: the gameplay zones part of the video notes). The
  stills' floor boxes avoid it, so the floor bands describe the floor away from the player. The player's base light is
  assumed on top of them (`rig.md` RG17), and its pool is measured apart from the bands.
- **PoE2's Act 5 sets its floors well clear of their edges** (measured by environment art on ExileCon 2026's Act 5
  gameplay stream: `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md` §5; `reference-zones.md` §4a). From
  environment art's boxes on twelve stream frames, in points: the night zones' floors stand 2.7 to 22 above their
  edges (13 or more in six of seven), the Cisterns' 16 to 17, the Plaza's 7.8 on shaded paving and 20 in sun. The
  night-exterior row asks for 1.5 or more. This is evidence for when the director's pick calibrates that row, not a
  change to it: a broadcast encode, boxes drawn by eye on lit floor near the action, and luma taken on gamma-encoded
  values.

`templates/bands.json` holds the interior column in the form `measure.py --bands` reads. The player has keys of its
own there (`player_stands_off_min`, `player_thumb_stands_off_min`): until the test's judges caught it, the player was
checked against the monsters' 15.

**The floor rows are read on the play floor** (found in the Culverts' test). The stills' floor values came from boxes
drawn by eye on lit floor near the action. A mask of every walkable pixel in view reads lower: on the test's plan B
the whole floor's median is 6.1 to 7.8 points where the floor within 2.5 to 6.5 m of the player is 7.7 to 9.2. So a
capture with masks carries a `floor_play` layer (that ring, clear of the player's own pool), and `measure.py --bands`
reads the floor rows from it when it is there. **The frame median depends on how much of the frame is void:** the
director's interior stills are 15 to 27% near black, and a view that is nearly all floor reads 2 to 4 points higher at
the same floor level. Compare a frame median only between views with a like share of void, and say the share beside
it.

**Masks can be projected from the layout** until the capture harness renders them (the harness is technical art's
system; lighting states the need with an acceptance test that is a capture or a number). The capture camera's pose is
known exactly, so the test projects level design's walk cells, blockers and water and each stand-in into every capture
with a small depth buffer (`masks.py` in `Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/`; `profile.py`
beside it reads the floor in rings round a point, which is how a pool is measured). A zone's lighting can use the same
two scripts on its own layout files. A water cell is also written as a layer of its own (for RD18), and a layout that
marks no edge (the old map's, in the test) takes every square metre within 3 m of its walk as edge (`oldmap.py` in the
same folder).

**Masks project through the batch's camera** (found in the Culverts' test). The capture harness stands every shot at
the play camera (`Assets/Game/Presentation/Rendering/GameCameraPose.cs`, PoE2's camera), whatever camera the scene
carries, so a projected mask is right only at that pose. The test's batch `reach2` was shot there and read through the
test's older camera: every ring was misplaced, worst at the frame's edges, and one source's foot ring fell on a
parapet's top, which read like a hidden foot. The test's whole set read the same way until its round 6: through the
old camera the play floor read 3 to 5 points low and its near-black share 11 to 17%, where the right masks read 2 to
8%. So every batch file names the camera it was shot at (`"camera"`; the test's `lt_common.py`, `POSES` and
`CAPTURE_POSE`), and before a batch's numbers are read, its floor and edge masks are laid over one frame of it: a mask
whose edges miss the frame's walls is a camera or a layout that moved, and no ring of it is read. *Check:* the overlay
frame beside the numbers it vouches for (the test's `mask_overlay.py`;
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/captures/reach/reach_lantern_masks_*.jpg`).

**The walk is measured in tiles as well as whole** (the Culverts' test, round 2; `walk.py` among the test's scripts).
The frame's mean barely moves when one light pops, so M13 also reads the frame as 16 by 9 tiles and takes each tile's
largest change from one frame to the next. A tile that jumps on Default and not on Low is the GI's; one that jumps on
both is a shadow map changing hands (the four maps go by type and score with no hysteresis, the same on both bundles:
technical art's `lighting-support.md` L4) or something the camera passed. In the test (then on tiers) every jump (10
to 17 points) was the player's own light passing a stand-in at arm's length.

## 3. How captures are taken, and how they are judged

**Taken.** With technical art's capture player, a release build, one bundle per run, 1920×1080, vsync off, at fixed
points (technical art's `profiling.md` P1–P3 and §4; the commands are there, not copied here). For a lit zone:
- the points are the dressed captures' positions (`templates/capture_sheet.md`), plus the hard spots;
- **Both bundles every round, from the one scene:** the bundle is switched by its options
  (`RenderOptions.ApplyBundle`), never by a scene of its own. Shadows go by the same pick on both (at most four maps
  by type and score), and Low's `light_quality` 0 drops every light whose `usage_frequency` is above 0, so Low's frame
  differs only where the options say (technical art's `quality-tiers.md` §1);
- **Low first** (GI off: `screenspace_effects` 1), then Default (GI on: `screenspace_effects` 2 at
  `screenspace_effects_resolution` 0); every capture records both options beside it, because the resolution option
  silently changes the GI's history (at 0 PoE2's reprojector is world-only);
- the HUD off; the stand-ins placed; one set with the fight running and one without;
- the scene's camera has post-processing on, so PoE2's post chain runs (every built scene's game camera has it:
  `CameraSetupTests`), and the zone's area file is applied (`EnvironmentSettings`). A scene with no area file takes
  PoE2's defaults: no grade, the default exposure and bloom, black cubes;
- a new scene has to be added to the capture player's scene list and the player rebuilt (`toolbox.md` TB15);
- PNG, never JPEG, for anything measured. The tool takes 8-bit display images only: a frame grabbed from an HDR10
  recording is PQ-encoded and reads grey and lifted until it is converted to sRGB (the capture measurements note §7
  has the conversion used for the director's Black Chambers clip). Values before the chain's encode (an EXR from the
  capture player) need an addition to it. The capture player is technical art's system: lighting states the need with
  an acceptance test that is a capture or a number. Until then every measure is on the displayed frame.
- Each capture gets its views:
  `python3 -I /home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/previews.py views <capture> --out captures/views`
  (`_grey`, `_two_value`, `_thumb`, `_protan`, `_deutan`, `_tritan`, `_dim`).

**Judged.** As files, on an sRGB display in a dim room, and in play in the editor, with a timed override of the area
(`AddOverride` / `RemoveOverride`: `grade.md` GR2) for a quick dark-against-bright look. `DaylightToggle` and
`HazePresets`, which swap values or profiles, are to be rewritten as such overrides
(`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.2); in the code they still swap. A dark still on a
bright page is judged harder than the game in play (GR11), so look at captures full screen on black. Until the game
has a calibration screen (it comes later, with the game's UI), step 14 of the review checklist
(`templates/review_checklist.md`) uses the `_dim` view, the capture at 70% of its display values, as a stand-in for a
dim monitor (the 70% is our own guess, not tested).

**Video frames are weaker evidence than stills.** A stream's compression lifts and bands dark values; the capture
measurements note gives each video's resolution and bitrate and keeps video frames out of the bands. The director's
own PoE2 stills are the calibration set; video frames show patterns (where sources are, how a fight reads).

## 4. The review rig

The neutral rig lighting supplies for every zone (`rig.md` RG12). Its values are set once, in the Culverts' test, by
what they must produce on a matte mid-grey floor (sRGB 128), and recorded here. A zone's light is its area file
(`grade.md` GR2), so the rig is an area file's values:

| Part | Value |
|---|---|
| Key | `directional_light`: colour white, `multiplier` 1.21 (the URP intensity the test set; `AreaSun` writes colour × multiplier to the light through `PoE2Units.LightColour`); 50° up and 30° off the camera's view, from behind the camera and a little to its left, so both wall faces the camera sees take light, one more than the other: `phi` 2.4435 (π/2 + 50°), `theta` 3.4034 in world radians (PoE2's axes, x east, y north, z down; the camera at yaw 45° looks north-east; the two angles are our own geometry) |
| Ambient | The area's diffuse cube, a uniform neutral grey of 0.108 in linear light (about sRGB 93): three to one against the key; `env_brightness` 1, `direct_light_env_ratio` 0 and `gi_additional_env_light` 0, so every surface's ambient is the cube's grey times its albedo (technical art's `lighting-support.md` L5; that a uniform cube's irradiance is its grey is our own reasoning) |
| Reflection | The same cube as the specular cube, so a reflection carries the ambient's own grey; PoE2 names one cube for both in 517 of the 531 files that name both. No probe: the area's cubes are every reflection |
| Fog, grade, bloom | No `screenspace_fog`, no `post_transform.texture`, `camera.exposure` at its default; its captures run with `bloom_strength` 0. PoE2's fixed vignette stays (`grade.md` GR9). The zone's fog is its own, set when the dressed zone is lit (`atmosphere.md`) |
| Shadows | The key's map only |

*Set in the Culverts' test on 11 Nov 2026, before the area store:* on a matte sRGB 128 floor patch in the Culverts
showcase the rig read 49.8 points in the key's light and 17 to 18 in its shadow (the test's batch `plans`, capture
`review_az30`). The first draft's azimuth, 135°, was wrong: from there both wall faces the camera sees are in shadow
and the far wall shades the floor, which is a back key, not a review light. Under this rig technical art's placeholder
floor reads 24 points and its wall tops 9, where a mid-grey reads 50: about sRGB 62 and 22, under the working range
for albedo (`review.md` §3). The first build (`Assets/Game/Editor/Zones/CulvertsTestSlice.cs` `ReviewRig` and
`ReviewProbe`, cube `CM_WC_ReviewRigReflection.asset`) is URP's own light, flat ambient and one Custom probe, which
URP reads only while no area is applied; the area file above replaces it, and the 49.8 and 17 to 18 have yet to be
measured again on it.
