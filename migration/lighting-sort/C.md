# Lighting skill sort, part C

Files: SKILL.md, references/reference-zones.md, review.md, toolbox.md, workflow.md, rules-evidence.md, scope.md, sources.md, and all ten templates, in /home/george/dev/arpg-board/skills/lighting/. I read the skill and the game repo and changed neither. "AS" means /home/george/dev/ARPG/Docs/ArtStandards.md. Paths under "rendering/" are under /home/george/dev/ARPG/Docs/Reference/PoE2/.

## Summary

**Rows per kind, per file** (506 rows in all)

| File | Rows | poe2 | rule | craft | why | process |
|---|---|---|---|---|---|---|
| SKILL.md | 61 | 7 | 26 | 17 | 0 | 11 |
| references/reference-zones.md | 78 | 48 | 7 | 8 | 13 | 2 |
| references/review.md | 62 | 3 | 22 | 15 | 2 | 20 |
| references/toolbox.md | 77 | 31 | 31 | 11 | 2 | 2 |
| references/workflow.md | 47 | 5 | 6 | 27 | 0 | 9 |
| references/rules-evidence.md | 38 | 0 | 16 | 1 | 18 | 3 |
| references/scope.md | 33 | 3 | 14 | 4 | 1 | 11 |
| references/sources.md | 30 | 13 | 3 | 3 | 6 | 5 |
| templates/area.env | 4 | 3 | 0 | 1 | 0 | 0 |
| templates/area_env.md | 18 | 8 | 6 | 3 | 0 | 1 |
| templates/bands.json | 8 | 0 | 7 | 1 | 0 | 0 |
| templates/capture_sheet.md | 7 | 0 | 1 | 5 | 0 | 1 |
| templates/glance_reference.json | 2 | 0 | 0 | 1 | 1 | 0 |
| templates/light_objects.json | 4 | 2 | 1 | 1 | 0 | 0 |
| templates/lighting_spec.md | 11 | 4 | 1 | 4 | 0 | 2 |
| templates/object.lights.json | 3 | 2 | 0 | 1 | 0 | 0 |
| templates/review_checklist.md | 9 | 1 | 2 | 5 | 0 | 1 |
| templates/targets.md | 14 | 1 | 3 | 9 | 0 | 1 |
| **All** | **506** | **131** | **146** | **117** | **43** | **69** |

**Rule rows by how they could be enforced** (146): data check 79, measured 46, judged 21.

**Rule rows by what the game says today** (146): same 115, differs 9, missing 22. (The 131 poe2 rows: same 75, differs 6, missing 50. Most of the missing ones are measurements of PoE2 captures that exist only in the research notes. No Reference/PoE2 page covers PoE2's look as captured.)

**The ten most important rows where the skill and a game page differ**

1. **SKILL.md, RG8 (poe2)**. Skill: "An emissive lights nothing without a light." Game: rendering/10-global-illumination.md §10.5.1 and rendering_design/05-gi-fog.md: the GI target takes emission × 20, so on the Default bundle (GI on) an emissive does light its surroundings.
2. **templates/bands.json, floor_minus_edge_min (rule)**. Skill: Floor median at least **6.0 points** above the edge median (interior). Game: AS §2 EA3: floor p50 at least **10% above** the edge p50 in greyscale (a ratio, not points).
3. **templates/area_env.md, camera (rule)**. Skill: "The planes stay the game's (0.75 m, 30 m)." Game: rendering_design/01-frame.md (test TheCameraTakesTheAreaPlanes): an area's near_plane and far_plane set the camera (e.g. 50 and 2,000 units give 0.5 m and 20 m), and the defaults apply only when the keys are absent. The skill's own lighting_spec.md also lets a zone set them.
4. **toolbox.md TB10 (rule)**. Skill: "URP's SSR runs until the water's own reflection ray retires it." Game: rendering_design/01-frame.md retires URP's SSR in D1 (1-L2), while rendering-ledger R-567 keeps it as a stand-in on every bundle. The skill's own reference-zones.md §7 says SSR is off.
5. **toolbox.md TB6 (rule)**. Skill: A spot's shadow-map near plane is its **distance_threshold**, clamped to [0.1, 10] m. Game: rendering/09-shadows.md §9.5: PoE2's spot near plane is **0.1 × the range**, from every caller.
6. **toolbox.md TB3 (rule)**. Skill: Our gather turns on at most **31 dynamic** lights and **256 less those** as tiled lights (one URP buffer of 256). Game: AS LT10 and rendering/08-lights.md §8.5: PoE2 keeps **256 tiled plus 31 dynamic** in separate lists. rendering_differences.md 4-D07 only says that "the 256 cap matches".
7. **toolbox.md TB12 (poe2)**. Skill: ssf_layer_count **up to 10**; ssf_feathering **0 to 1**. Game: rendering/11-fog-and-mist.md §11.2: in PoE2's files ssf_layer_count runs **0 / 6 / 20** and ssf_feathering **0 / 0.55 / 2**. The skill's 10 is our march C's clamp (rendering_design/05-gi-fog.md).
8. **reference-zones.md intro (rule)**. Skill: Study frames are "never in the game, **never to the image model**". Game: Docs/Direction.md: screenshots of other games (PoE2 included) **may go to image models** as quality and style reference.
9. **rules-evidence.md LT18 (rule)**. Skill: The ladder: main light the sun, moon or player; small flames and lamps are marks; points of interest bright themselves. Game: AS LT18 adds that sky light through an opening is the only fixed light that may match or beat the player's, that a big open fire gives a local pool, and the shares: lamps about the player's light, a mass of candles about **twice**, a single candle about **a quarter**.
10. **sources.md, objects' lights (poe2)**. Skill: **2,329 lights in 2,107 files** on client 0.5.5.10. Game: rendering/08-lights.md §8.4: **2,333 lights in 2,111 files**. The difference is 4 lights in the old one-line form; rendering-ledger R-081 explains it.

Other differences are in the tables: area-keys.csv has 148 rows, not 149 (sources.md); water_specular_attenuation is registered but unread, not dead (area_env.md); hdr_bloom_intensity is unread (area.env); AS LT6 adds the monster clause that rules-evidence.md LT6 leaves out; AS §1 and EA10 do not hold "tall masses north and east" (review.md §3).

Three process rows also differ from a game page, so I flagged them in their Home column: the skill's "lit zone is good when" (SKILL.md, workflow.md §5, rules-evidence.md LT17) has the other crafts' checks, where AS LT17 has "no blocking note is open" and "George approves at G3". Two craft rows (RD21 and RD22, judge in play and light before detail) are held today as the game rule AS LT8.

## SKILL.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Frontmatter description | The skill covers a zone's targets, area file, Lights blocks, fog, post, grade, GI, light budget, readability and measuring captures against bands. | craft | skill | – | – |
| Intro, para 1 | Lighting makes a zone dark, gritty and frightening while the player still reads the fight: hero, attacker, telegraph, way on. | rule | lighting rules page | judged | missing (no game page states the mood goal; Docs/ArtStandards.md §3 starts at readability) |
| Intro, para 1 | PoE2 is the model for the look and techniques; Diablo IV and other top-down games are second. | rule | lighting rules page | judged | missing (Docs/Direction.md names PoE2 as baseline but no lighting page ranks Diablo IV second) |
| Intro, para 1 | The game is Unity 6, URP 17.6, Forward+, patched to draw PoE2's frame; its lights, shadows, GI, fog and post are PoE2's. | rule | lighting rules page (today Docs/Studio/tech/rendering_design.md) | data check | same: Docs/Studio/tech/rendering_design.md and its parts |
| Intro, para 1 | Every rule says where it comes from and how to check it. | craft | skill | – | – |
| What the craft covers, bullet 1 | Targets are written while the zone is a greybox: mood, value plan and bands, key direction, palette, sources to allow. | craft | skill | – | – |
| What the craft covers, bullet 2 | A zone's lighting is data: the area file in PoE2's .env keys, objects' Lights block values, light-only objects on named features. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16 |
| What the craft covers, bullets 3-4, 6-7 | The craft covers fog, post, grade, black point, readability on both bundles, measuring and judging, and what light needs from layout and dressing. | craft | skill | – | – |
| What the craft covers, bullet 5 | The gather holds 256 point lights and 31 dynamic; four shadow maps a frame. | poe2 | rendering/08-lights.md §8.5; 09-shadows.md §9.3 | – | same: 08-lights.md §8.5 (256; 32 records, first empty) and 09-shadows.md §9.3 (31 dynamic, first 4) |
| What it does not cover | Geometry, materials, walk rectangles, sockets, shaders, pipeline settings, bundle values and the gather's limits belong to other crafts; lighting states needs, never edits. | process | drop | – | – |
| Director's calls | How dark a zone is, the key where options differ, a target image, time of day, weather and project-wide look are the director's calls. | process | drop | – | – |
| Images | Colour keys and target images are made with the image generation skill given alongside this one. | process | drop | – | – |
| Where game facts live | Game facts live in the game repo pages (ArtStandards §3, Reference/PoE2/rendering, rendering_design, research); rule ids are this skill's labels. | process | drop | – | – |
| Core principles, bullet 1 | Every zone reads on the Low bundle, which is GI off (screenspace_effects 1). | rule | lighting rules page; LT1 | measured | same: Docs/ArtStandards.md LT1 |
| Core principles, bullet 1 | PoE2's GI is a player option (the Default bundle); the fog and the four shadow maps run on both bundles. | poe2 | rendering/06-quality-settings.md §6.1, §6.2 | – | same: 06-quality-settings.md §6.1 (screenspace_effects 2 default, 1 on Steam Deck) |
| Core principles, bullet 2 (RG2) | Nothing direction-dependent rides on a tile; the key's direction is the zone's; a tile carries only lights that survive rotation. | rule | lighting rules page; LT9 | data check | same: Docs/ArtStandards.md LT9 |
| Most forgotten (RD1) | Gameplay owns the brightest and most saturated pixels: telegraphs, then characters, then the way on, then loot; decoration never outranks them. | rule | lighting rules page; LT2 | measured | same: Docs/ArtStandards.md LT2 |
| Most forgotten (RD3, RD4) | The floor is one band, lighter than its edges; darkness lives off the floor. | rule | lighting rules page; LT3 | measured | same: Docs/ArtStandards.md LT3 (and §2 EA3: floor p50 at least 10% above edge p50) |
| Most forgotten (RD6, RD7) | Dark is pools with visible sources, not a dim wash. | rule | lighting rules page; LT4 | judged | same: Docs/ArtStandards.md LT4 |
| Most forgotten (RD9) | The way on is the brightest thing that isn't combat. | rule | lighting rules page; LT5 | measured | same: Docs/ArtStandards.md LT5 |
| Most forgotten (RD10) | Level design places a lit cue; lighting builds it and may not outshine it. | rule | lighting rules page | measured | missing (Docs/ArtStandards.md LT5 has the way on and the beacon hue, not "may not outshine the cue") |
| Most forgotten (RD11, RD12) | Characters separate from the floor by the zone's own light and shadow, never their own light; checked from the game camera, deepest shadow, top of screen. | rule | lighting rules page; LT6 | measured | same: Docs/ArtStandards.md LT6 (without the deepest-shadow and top-of-screen spots) |
| Most forgotten (RD12 tail) | A monster the light doesn't reach may be hard to see; a zone is never brightened for far monsters; a monster's glow is identity, not light. | rule | lighting rules page; LT6 | judged | same: Docs/ArtStandards.md LT6 last sentence |
| Most forgotten (RD19, RD20) | The same information on both bundles, and the zone reads with GI off. | rule | lighting rules page; LT1 | measured | same: Docs/ArtStandards.md LT1 |
| Most forgotten (RD21) | Judged in play, in greyscale, with a fight running, never from a beauty shot. | craft | skill (note: Docs/ArtStandards.md LT8 holds it today as a game rule) | – | – |
| Most forgotten (RD22) | Change light before detail. | craft | skill (note: Docs/ArtStandards.md LT8 cites RD22) | – | – |
| Most forgotten (RG17) | The player carries a light, and a dark zone is lit against it at its base value. | rule | lighting rules page | measured | same: Docs/ArtStandards.md §3 "Ruled in the same review", the player's light |
| Most forgotten (RG17, LB2a) | The player's light has no shadow map on either bundle; its shadow is PoE2's screen-space march. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §3, the player's light casts its shadow with no map (D-798 "1d") |
| Most forgotten (LB2a) | PoE2's player light has no shadow map; it is shadowed only by the screen-space march on channel 0. | poe2 | rendering/08-lights.md §8.3; 09-shadows.md §9.8 | – | same: 08-lights.md §8.3, 09-shadows.md §9.8 |
| Most forgotten (RD14) | A warning of an imminent hit reads by value and shape; a lingering hazard may read by colour. | rule | lighting rules page; LT7 | measured | same: Docs/ArtStandards.md LT7 |
| Most forgotten (RG7) | A point light's radius is its median radius; its colour sets its reach, cutoff M √(2 Σ\|colour\|). | poe2 | rendering/08-lights.md §8.2 | – | same: 08-lights.md §8.2 |
| Most forgotten (RG8) | An emissive lights nothing without a light. | poe2 | rendering/10-global-illumination.md §10.5.1 | – | differs: 10-global-illumination.md §10.5.1 and rendering_design/05-gi-fog.md: the GI target takes emission × 20, so with GI on (Default) an emissive lights its surroundings |
| Most forgotten (RG6) | Every light is an object's Lights block or the player's. | rule | lighting rules page; LT10 | data check | same: Docs/ArtStandards.md LT10, LT16 |
| Most forgotten (RG15) | Effect lights never cast shadows. | rule | lighting rules page; LT10 | data check | same: Docs/ArtStandards.md LT10 |
| Most forgotten (AT1) | Fog lowers contrast behind characters, never on them. | rule | lighting rules page; LT12 | measured | same: Docs/ArtStandards.md LT12 |
| Most forgotten (AT4) | The fog is the area's screen-space fog, on both bundles. | rule | lighting rules page; LT12 | data check | same: Docs/ArtStandards.md LT12 |
| Most forgotten (GR1) | Post goes on last. | craft | skill | – | – |
| Most forgotten (GR6) | The black point is measured after every grade change. | rule | lighting rules page; LT14 | measured | same: Docs/ArtStandards.md LT14 |
| Most forgotten (LB1) | Read the gather's report: usage_frequency against light_quality decides what is drawn. | craft | skill | – | – |
| Most forgotten (LB1, LB2) | The gather keeps 256 point lights and 31 dynamic; four shadow maps a frame, by type then score. | poe2 | rendering/08-lights.md §8.5; 09-shadows.md §9.3 | – | same: 09-shadows.md §9.3 |
| Most forgotten (metrics) | Measure, don't only describe; a number a judge needs must be in a file. | craft | skill | – | – |
| Most forgotten (RG5a) | A map's main light is the sun, the moon or the player; small flames light their foot at PoE2's share of the player's light; points of interest are bright themselves. | rule | lighting rules page; LT18 | measured | same: Docs/ArtStandards.md LT18 |
| Most forgotten (metrics §2) | Numbers are starting values; every value band is uncalibrated until measured from the director's "right darkness" stills and confirmed by his pick of a value plan. | rule | lighting rules page; LT15 | judged | same: Docs/ArtStandards.md LT15 and §3 header ("uncalibrated until George picks a value plan") |
| Approach step 1 | Look PoE2 up first: the fitting reference zone, how GGG does the thing; read the client before measuring a still. | craft | skill | – | – |
| Approach step 1 | A PoE2 area file's own numbers may be copied as content; its textures never. | rule | lighting rules page | data check | same: Docs/Reference/PoE2Sources.md "The order and the copying rule"; Docs/Direction.md |
| Approach step 2 (PR1) | Targets while a greybox: mood line, place on the act's arc, key at four or more directions and two heights, value plan and bands.json, sources, way on, palette, colour keys. | craft | skill | – | – |
| Approach step 3 (PR2) | Read the layout and dressed zone for what light needs: a motivated source per fight area, key against tall masses, mounts, a floor the band can be lit on. | craft | skill | – | – |
| Approach step 4 (PR3, PR5) | Light the dressed zone in order (unlit and exposure, cubes, key, practicals, player light, fog, post, grade, maps, capture sets, rotation, write-up); fix light before detail. | craft | skill | – | – |
| Approach step 5 | Measure every capture against bands, run the checklist with a fight on Low first then Default, and self-score on the rubric. | craft | skill | – | – |
| Approach, closing para | A zone's lighting is data, never lights placed by hand in a generated scene. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16 |
| Approach, closing para | Start from the templates (targets, bands.json, lighting_spec, area.env, object.lights.json, light_objects.json, capture_sheet, review_checklist, glance_reference). | craft | skill | – | – |
| Approach, camera | Everything is judged at the game camera. | craft | skill | – | – |
| Approach, camera | PoE2's game camera: yaw 45°, 48.71° above the ground, 30° field of view, 21.4 m. | poe2 | rendering.md §1.2 (camera) | – | same: rendering.md (48.717° down, 30°, 21.4 m: D-596); rendering_design/01-frame.md |
| Approach, camera | Look calls and GPU numbers are judged on Windows players. | process | drop | – | – |
| How to judge, bullet 1 | A lit zone is good when the readability checklist passes on Low and on Default, with a fight running. | process | drop (note: Docs/ArtStandards.md LT17 holds it today) | – | – |
| How to judge, bullet 2 | Every measurement is inside the zone's bands, or the departure is written down and argued. | process | drop (note: Docs/ArtStandards.md LT17 holds it today) | – | – |
| How to judge, bullet 3 | Every hard check LH1-LH11 passes (player and monsters off the ground, telegraph, floor over edges, bundles agree, GI-off, walk, gather, rotation, black point, numbers in files). | process | drop (the checks themselves: review.md §2 rows) | – | – |
| How to judge, bullet 4 | A judge working only from captures and numbers scores 8 or more of 10, with no line NOT ASSESSED. | process | drop (note: Docs/ArtStandards.md LT17 holds it today) | – | – |
| How to judge, closing | Any failed hard check caps the score at 6; score what captures and numbers show, never the reasoning. | process | drop | – | – |
| Measuring scripts | The measuring scripts and PoE2 readers live at the game repo's .claude/skills/arpg-lighting/scripts/ (to move to Tools/), run with python3 -I. | process | drop | – | – |
| Which reference to read | A table of which reference file covers what. | craft | skill | – | – |

## references/reference-zones.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Use reference zones when writing targets: pick zones whose pattern fits, name the pattern taken from each, never copy a zone. | craft | skill | – | – |
| Intro | Values are display points 0-100 from our own measurements; distances in character heights (ch: PoE2's hero 1.71 to 1.95 m by class, about 1.8 m). | craft | skill | – | – |
| Intro | PoE2's hero is 1.71 to 1.95 m tall by class, about 1.8 m. | poe2 | player/01-character.md | – | missing (no Reference/PoE2 page gives the classes' heights; research data/poe2_hero_heights.py only) |
| Intro | Study frames are study material: never in the game, never to the image model. | rule | lighting rules page | judged | differs: Docs/Direction.md lets screenshots of other games go to image models as quality and style reference |
| Intro | A zone may copy PoE2's own area-setting numbers as content. | rule | lighting rules page | data check | same: Docs/Reference/PoE2Sources.md "The order and the copying rule" |
| How far to trust each source | Trust per source: director's stills good to a point; HDR10 run medians to a point; Act 5 stills ratios (luma ×2.55); ExileCon never under 6 points; Olofsson blacks +4; Diablo IV order only. | why | LT15 (value bands); research G_capture_measurements.md §8 | – | – |
| How far to trust: Olofsson | Olofsson's 2019 shots use the shipped camera: the manor parquet gives a 29-32° field of view and 48.7-49.0° down. | poe2 | rendering.md §1.2 (camera) | – | same: rendering.md (48.717°, 30°) |
| §1 pattern 1 | A pool of light travels with the player in every dark zone: Black Chambers about 29 at the feet, 11-12 at 1.5-2 ch, 3-point ambient by 3.5-4 ch. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 1 | Act 5: 17-27 within 1 ch, half by 1-2 ch, a quarter by 2-4; by day the fall-off is about 1.15 to 1. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 1 | The player light's colour and strength are the area file's; its size is 800 units of median radius times the light-radius stat, under PoE2's falloff. | poe2 | rendering/08-lights.md §8.3 | – | same: 08-lights.md §8.3 (800 × max(0.5, (1 + L/100) × t)) |
| §1 pattern 2 | Black is for what can't be walked: voids 0 to 0.5 points; walkable floor away from every light 2.5-5. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 3 | Practical lights are sparse small markers: none or one per screen in night exteriors; a lantern's pool about 3 ch across. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 4 | The key changes per zone; day zones are back-lit, shadows toward the viewer about 1.5 ch; the median day sun is 33° up. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 4 | In the area files 79 of 101 campaign directions throw shadows down-screen (PM27). | poe2 | rendering/07-area-settings.md | – | missing (area-keys.csv gives phi and theta min/median/max, not this count) |
| §1 pattern 5 | Characters aren't brighter than the floor: player median equals lit floor; separation is highlights, hue, cast shadow, back key; on pale floors monsters are darker. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 6 | One saturated blue for waypoints and checkpoints only; a checkpoint's pool no brighter than the ground; a waypoint's core is; exits are warm-lit openings. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 7 | Effects rise in 1-4 frames; a strike is over in about 200 ms; light reaches 1.5 ch (strike), 2 (detonation), 3.5 (large nova). | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 7 | Few spells carry a light in PoE2's files (Orb of Storms, Flame Wall, Solar Orb; Doryani's beam and fan none). | poe2 | rendering/08-lights.md §8.4, §8.6 | – | missing (08-lights.md counts lights by folder; names none of these spells) |
| §1 pattern 8 | A boss arena gets its own light; a fight changes hue or device, not exposure (cool to red in 0.7 s); fire stays on an arena's edge, never its floor. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 9 | A warning is brighter than its floor; a lingering hazard is the floor's value in another hue; contrast flips: 38 on 11, 20 on 40. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 10 | Colour is kept for gameplay: dark zones' floors nearly grey; strongest colours are spells, fire, blood and the beacons' blue. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §1 pattern 11 | An act's zones differ by light and darkness follows the story: Act 5 medians 23, 21, 14, then 32; GGG's Roberts stated both intents. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §2 intro | The four stills are the director's statement of the right darkness; how dark a zone is is his call. | why | LT15 (value bands from his stills) | – | – |
| §2 table, Mausoleum (1_8) | Area file: blue key level 1.21, 86° up; exposure 1; env_brightness 0.2. | poe2 | rendering/07-area-settings.md | – | missing (research H_poe2_area_settings.md §3 only) |
| §2 table, Black Chambers (3_17, inferred) | Area file: no key (multiplier 0); exposure 1; env_brightness 0.25. | poe2 | rendering/07-area-settings.md | – | missing (research H only) |
| §2 table, Clearfell night (1_2) | Area file: moon level 0.35; exposure 1; env_brightness 1. | poe2 | rendering/07-area-settings.md | – | missing (research H only) |
| §2 table, Ziggurat Encampment (3_town) | Area file: sun level 3.53; exposure 1; env_brightness 0.75. | poe2 | rendering/07-area-settings.md | – | missing (research H only) |
| §2 table, measured rows | Frame median/p95/p99, floor/edge, near black, floor chroma, player stands off (24.8-30.9) for the four stills, e.g. tomb 4.0/20.7/34.2, floor 9.5, edge 1.6. | why | LT15 and metrics §2 bands; research G §2 | – | – |
| §2 table, what lights it | Tomb: cool shaft, warm candle clusters (bright end 66); Black Chambers: strips, waypoint 63, player light; Clearfell: moon and player light; Ziggurat: low sun. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §2 table, pattern to take | A pattern to take from each still (cool shaft interior, no-key zone, night without practicals at 6-7 points, day floor at 45 in sun). | craft | skill | – | – |
| §2 closing (PM25) | Darkness is set by how much light reaches the floor, not by exposure: the darkest still has a key, the brightest interior none. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (07-area-settings.md has exposure but not this reading) |
| §3 Black Chambers | One practical in two mountings (cyan-white strips, small white lamps); one saturated blue beacon colour. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §3 Black Chambers, density | Room chains pass 4-8 strips per 10 s (one every 2.5-6 ch, 5-11 m); open halls 0-2, only the player's light for 10-20 ch (20-40 m). | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §3 Black Chambers, speed | The player runs at PoE2's base speed, 4.0 m/s, 2.0-2.2 ch a second; character.ot base_speed 37. | poe2 | player/01-character.md | – | same: player/01-character.md (base_speed 37); monsters/03-actors-and-projectiles.md (37 → 4.0 m/s) |
| §3 Black Chambers | Outside a room is pure black with a hard edge at wall tops; no fog in the travel rooms. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §3 Black Chambers, arena | Cool and even before the fight (median 7-10), red within 0.7 s, back over about 3 s; effects add +6 to +16 inside 0.5 ch, under +2 past 1.5 ch. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §3 measured frames | Interior medians 4-9, lit floor 15 (4-26), surround 0-6. | why | LT15 / metrics §2 interior band | – | – |
| §4 Oriath Harbour | Night, rain: one key from screen left, 1 ch shadows; few lanterns (pool 0.17 of frame); unlit cobbles 9-10, in key 27, one pool 50. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Slums of Theopolis | Weak soft key; warm lanterns, pool about 3 ch (25 within 1 ch, 5-6 at 3-4); burning house lifts street to 43; street 17-22. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 The Orphanage | Fire and burning debris ring the yard's edge, never its floor; floor about 2.4 times the roof edge. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 The Cisterns | No key and no torch in nine minutes; daylight grate pools (lit cells 43, bright end 76), up to three in view, 0.4-0.5 frame apart; away 1-5; drops 0.4. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 The Cisterns, what to take | The Cisterns are the nearest PoE2 reference for the Waterlogged Culverts. | rule | the Culverts' lighting targets (lighting rules page, zone section) | judged | same: Docs/Act 1 scenes/waterlogged culverts/30_light_test/targets.md (names the Cisterns as its model) |
| §4 Foul Oubliette | The arena is the one lit floor in a black room: grate pools on pale brick, floor 27-34. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Twilight Watchpost | A ring of fire closes the arena; floor 16-20 before the fight; warnings 38 on a floor at 11. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Plaza of Patrons | The act's first daylight; balustrade shadow comb 27-31 against 48-55 in sun, about 1.8 to 1; court 16-26. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Garden ruin | Low sun from behind; paving in sun 33-44, in shadow 17 (2-2.6 to 1); in full sun effects barely outrank the floor. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Den of Pleasure | No key, red ambient; red-orange globe lamps that barely light; floor 12-17, walls 8.5; a pale pool follows the player. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Showman's stage | Follow spotlights on player (24-26 at centre, 3 ch across) and boss; footlights light nothing; boards 8.5-10; fog as an attack. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Promenade of Heroes | Low sun from behind; paving 29-33 in sun, 23 in shade (1.3-1.5 to 1); monsters and blood darker than a pale floor. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 Colossus court | Daylight, nothing added; paving 30-40; warnings go dark and red on a bright floor (20 on 40). | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4 table, "What to take" column | A pattern to take from each Act 5 zone for a target. | craft | skill | – | – |
| §4a sequence table | Play-area p50: Harbour 23, Slums 21, Cisterns 14, Plaza 32 (luma 0-255); floor over edge 1.4-2.9, 2.4-5.0, 3.9-5.1, 1.6-1.8 times. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4a quote | "We wanted to make sure the start of this act is, like, super dark" (Roberts, ExileCon 2026, machine transcript); its later end "quite lively". | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4a quote | Darkness follows Oriath's geography: the Cisterns run under the rampart, "so when you come out you're in daylight". | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4a arc not a ramp | Our reading: the darkest zone comes just before the brightest; the largest step, 2.3 times in median, is the climb out of the Cisterns. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4a neighbours | No two neighbours share a key device; rain in one zone of four, few raining areas in the game (Roberts). | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4a story spot | A zone's brightest floor can be its story spot: the Fallen Sister's cottage at 83 against street floors 57-75. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §4a floors clear of edges | Floors stand 13-22 points above edges in ten of twelve frames; 2.7 on the dimmest stair; 7.8 and 20 on the Plaza. | why | metrics §2 floor-minus-edge band (LT3) | – | – |
| §4a "For a zone's targets" | The targets §2 names the zone's step on its act's arc and the key device that sets it apart (PR1). | craft | skill | – | – |
| §5 Olofsson 2019 | Five Act 1 recipes: moonlit Riverbank, Clearfell fire (pool to yard level by 1-1.5 ch), sourceless forest, manor candles 3-6 ch apart (median 7, floor 21), overcast Hunting Grounds. | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §5 Riverbank | Wet-mud highlights hold most of the Riverbank's brightest 1%: the case RD18 guards against. | why | RD18 (wet highlights never outrank gameplay; LT2) | – | – |
| §6 Diablo IV 2020 pre-alpha | Frame medians 2-8, floor 4-15; torches 10-16 ch apart, gone in 3.5 ch; a dim pool travels with the player. | why | value bands (LT15) and RG17; research F/G | – | – |
| §6 Diablo IV shipped (Marra) | Overcast floors 29-41, chroma 5-8; player 6-12 off the ground by day; night floor 14-23, edges 2-4; key upper right, shadows 0.55-1 ch. | why | value bands and RD11 (LT6); research G §7 | – | – |
| §6 Diablo IV, one artist per zone | One artist was the lighting point of contact for a whole zone, setting its day and night look. | why | research notes (F_video_notes.md) | – | – |
| §6 Diablo IV art direction | Diablo IV's art direction on darkness and value is in the video notes and environment art's readability rules. | why | research notes | – | – |
| §6 Diablo II: Resurrected | Interior medians 6-10, floor 19-29; ambient multiplied by a direct-light mask, so unlit ground is black; it bakes nothing. | why | RG17 (the player's light shows the dungeon); research F | – | – |
| §6 No Rest for the Wicked | No travelling player pool; night medians 0.4-0.6 with 62-76% near black, floor under player 20-33; wet floor to 90; lava 67-86. | why | research notes (F, G §7) | – | – |
| §7 Culverts | Start from the Cisterns and the tomb: no torch-lined walls; grate pools by day or moon, a cool key through an opening, a beacon at the way on, rare warm practicals. | rule | the Culverts' lighting targets (lighting rules page, zone section) | judged | same: Docs/Act 1 scenes/waterlogged culverts/30_light_test/targets.md (names the Cisterns as its model) |
| §7 Culverts, water | Water reflects the area's specular cube and the lights' highlights; URP's screen-space reflections are off. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/01-frame.md retires URP SSR (but rendering-ledger R-567 keeps it as a stand-in on every bundle) |
| §7 Culverts, water section | The water's look is the area file's water section, environment art's numbers; lighting's part is the cube image and the pools' lights. | process | drop | – | – |
| §7 Culverts, RD18 | Check wet-floor highlights against RD18 first; the 2019 Riverbank is the cautionary frame. | craft | skill | – | – |
| §7 Act 5 additions, pools | A fight area still joins its pools across its walk core (RD5). | rule | lighting rules page; LT3 | measured | same: Docs/ArtStandards.md LT3 (floor is one band) |
| §7 Act 5 additions, pools | The Culverts lighting test found islands of light read as broken floor. | why | RD5 (LT3) | – | – |
| §7 Act 5 additions | The route reads as a chain of patterned pools with the walk dark between, for travel. | craft | skill | – | – |
| §7 Act 5 additions, amber | Some pools are amber: an opening's colour can say what lies above it. | craft | skill | – | – |
| §7 Act 5 additions, pits | The Cisterns' pits are dark and glossy: 10-14 against a walk at 51-56 under a grate (luma). | poe2 | no page yet (today research G_capture_measurements.md / environment-art I_exilecon_2026_x3.md) | – | missing (research notes only) |
| §7 Act 5 additions, grates | The visible grate is environment art's kit piece with LightSocket_ mounts that its Lights block names by bone_name; lighting states the need. | process | drop | – | – |
| §7 Act 5 additions, vault opening | An opening high in a vault stays a light-only object (RG11). | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16 (light-only objects for lights with no prop) |

## references/review.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| §1 intro | Judge from evidence, not the artist's reasoning, the spec's self-assessment or the image prompts; a judge who hasn't seen the reasoning scores most honestly. | process | drop | – | – |
| §1 evidence, capture set | The capture set: lit captures at the dressed positions for at least 2 seeds, grey, two-value and thumbnail views, Low beside Default with options recorded, fights with stand-ins, overview, walk. | craft | skill | – | – |
| §1 evidence, files | The judge reads measurements.md, bands_check.txt, light_counts.md, the mood line and value plan, the target image, glance.md beside the director's monster stills, hard-check results. | process | drop | – | – |
| §1 scoring | Score out of 10, list every gap ranked; good enough at 8 or more with every hard check passing and no NOT ASSESSED. | process | drop (note: Docs/ArtStandards.md LT17 holds it today) | – | – |
| §1 rubric, Reading the fight | 0-4 points: player found at once (RD11), monsters read anywhere (RD12), telegraphs in greyscale and colour-vision views (RD14), floor one lit shape (RD3-RD5). | process | drop | – | – |
| §1 rubric, Reading the fight (RD16) | Effects don't swallow monsters. | rule | lighting rules page | measured | missing (Docs/ArtStandards.md §3 cites no RD16) |
| §1 rubric, Guidance and hierarchy | 0-2 points: eye goes to the way on first (RD9); only gameplay and beacons hold the top (RD1); every pool has a visible cause (RD7). | process | drop | – | – |
| §1 rubric, Guidance (RD17) | Small things on dark ground are findable. | rule | lighting rules page | measured | missing (Docs/ArtStandards.md §3 cites no RD17) |
| §1 rubric, Mood, darkness and depth | 0-2 points: dark with form readable (RD4, RD6), the mood line and target image in play, planes separate (AT1), a rhythm with one high point (RD8). | process | drop | – | – |
| §1 rubric, Bundles and restraint | 0-2 points: Low plainer and loses nothing (RD19), GI-off passes (RD20), post invisible as post (GR1), black point as specified (GR6). | process | drop | – | – |
| §1 where the rows come from | Research proposed thirteen rows scored 0-4 with five starred; grouped into four weighted categories, starred rows became LH1-LH5; the weights are our own. | why | the rubric (process: drop with it); research D_lighting_craft.md | – | – |
| §1 scoring guidance | Score what captures and numbers show against the mood line and target; lower if regressed; an unmeasured line is NOT ASSESSED, never met. | process | drop | – | – |
| §1 monsters standard | A monster inside the player's light reads as well as PoE2's in the director's stills: a darker shape with a hard cast shadow on a lit floor; outside the light it may be dark. | rule | lighting rules page; LT6 | judged | same: Docs/ArtStandards.md LT6 (held to it where light reaches it), without the director's-stills yardstick |
| §1 monsters, look | Lay each fight frame beside the director's stills and name any body you had to search for; a monster row's M5 is a record, not scored. | craft | skill | – | – |
| §1 every gap | Every gap gives where (seed, capture, coordinates), what, why (rule ID) and the fix. | process | drop | – | – |
| §2 intro | Any hard-check failure caps the score at 6 until fixed. | process | drop | – | – |
| §2 LH1 | The player stand-in stands off the ground by the zone's band in every fight-area capture, full size and thumbnail (RD11, M5). | rule | lighting rules page; LT6 (band: LT15) | measured | same: Docs/ArtStandards.md LT6 |
| §2 LH2 | Monsters inside the light are found at a glance as often as PoE2's: two fresh readers' shares each short of the reference by less than one body. | rule | lighting rules page | measured | missing (no game page holds the glance-count standard) |
| §2 LH2, method | A held row is a body with a material, whole in frame, on lit ground; bodies on unlit ground, matte capsules and the top-edge capsule are listed, not held. | craft | skill | – | – |
| §2 LH2, last word | The count can show a problem but whether monsters read well enough is in the end the director's eye. | process | drop | – | – |
| §2 LH3 | The telegraph stand-in passes on the darkest, lightest and wettest floor, in normal vision, greyscale, protan, deutan and tritan (RD14, M6). | rule | lighting rules page; LT7 | measured | same: Docs/ArtStandards.md LT7 (without the three floors) |
| §2 LH4 | Floor above edges by the band's gap in every capture; the floor's near-black share inside the band (RD3, RD4). | rule | lighting rules page; LT3 | measured | same: Docs/ArtStandards.md LT3 |
| §2 LH5 | Bundle parity: no player M5, M6 or M9 row passes on one bundle and fails on the other with values more than a point apart. | rule | lighting rules page; LT1 | measured | same: Docs/ArtStandards.md LT1 (RD19), without the one-point tolerance |
| §2 LH6 | The GI-off capture set (Low, and Default at screenspace_effects=1) passes LH1-LH4 on its own (RD20). | rule | lighting rules page; LT1 | measured | same: Docs/ArtStandards.md LT1 |
| §2 LH6 | PoE2's GI runs at screenspace_effects 2 only. | poe2 | rendering/10-global-illumination.md §10.9; 06-quality-settings.md | – | same: rendering.md ("GI itself runs only at screenspace_effects 2") |
| §2 LH7 | Level design's walk and occlusion check re-runs unchanged on the lit scene: lighting added no collider and no camera-side mass. | rule | lighting rules page | data check | missing |
| §2 LH8 | On both bundles the gather drops no light the zone needs (past 256 tiled or 31 dynamic, or usage_frequency above light_quality), keeps the spec's four maps, no effect light asks a shadow. | rule | lighting rules page; LT10 | measured | same: Docs/ArtStandards.md LT10 |
| §2 LH9 (RG2) | One lit tile captured in all eight orientations (0 to 7, four mirrored) shows no light that changed. | rule | lighting rules page; LT9 | measured | same: Docs/ArtStandards.md LT9 |
| §2 LH9 (RG11) | Every light-only object hangs on a named feature, not a seed's position. | rule | lighting rules page | data check | missing (Docs/ArtStandards.md LT16 names light-only objects, not where they hang) |
| §2 LH10 | After the final grade, the lowest value and p5 on the darkest capture match the value plan's row; the lighting spec never loosens it (GR6). | rule | lighting rules page; LT14 | measured | same: Docs/ArtStandards.md LT14 |
| §2 LH11 | Every number the rubric needs is in a file: no NOT MEASURED, every value-plan row has its number, floor chroma and hue included. | process | drop | – | – |
| §3 intro | Lighting reads a layout and a dressed zone for its own needs, never scores another craft; a finding is serious only if it breaks a written rule or makes lighting impossible. | process | drop | – | – |
| §3 layout, sources | Every fight area, junction and way on needs somewhere a motivated light can stand; a fight area with none makes RD6 and RD7 impossible together. | craft | skill | – | – |
| §3 layout, tall masses | Tall masses stand north and east and the camera side is low (level design's N9). | rule | level design's rules (Docs/ArtStandards.md §1) | data check | differs: Docs/ArtStandards.md §1 and EA10 hold the low camera-side wall, not "tall masses north and east" |
| §3 layout, tall masses | Check each fight area and the longest runs against the key; a mass that shades a whole fight area on every seed is worth raising, with the direction that frees it. | craft | skill | – | – |
| §3 layout, cues | Each lit cue, checkpoint, exit and landmark needs a place for a light, not behind a camera-side mass, and a feature to hang on in every seed. | craft | skill | – | – |
| §3 layout, cues | A light hangs on a group-8 or group-3 point, a named room or a sector; a checkpoint is a room's object on its checkpointN point, which the generator never adds. | poe2 | zone-generation-design/a2-formats.md; zone-generation pages | – | same: zone-generation-design/a2-formats.md (checkpoint → group 8 "checkpointN") |
| §3 layout, arenas | The arena's long axis and entry leave room for a key from the fixed camera, and for the player's light to carry the fight. | craft | skill | – | – |
| §3 layout, roofs | A roofed stretch needs its own area layer (a region blended over the zone's) and light plan. | craft | skill | – | – |
| §3 layout, roofs | Where the roof fades is technical art's system; its circle radii are lighting's to set in the area file. | process | drop | – | – |
| §3 layout, roofs | roof_fade_circle_dn, _lr, _up are in world units; roof_fade_circle_up −10 is a switch, not a radius. | poe2 | rendering/16-fades-and-outlines.md | – | same: 16-fades-and-outlines.md; rendering-ledger R-472 |
| §3 layout, water | Water reflects the area's specular cube (no probes); its look is the water section, environment art's; say what it should catch. | craft | skill | – | – |
| §3 layout, height | Flag a second floor level: the fog's march C stands its layers on the player's feet until the scene height map exists. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/05-gi-fog.md (march C's floor plane is the player's feet, R-663) |
| §3 dressed zone, value band | Floor and edge albedo leave room for RD3; a floor darker than its edges under neutral light breaks EA3 and light can't fix it. | rule | environment art rules; EA3 | measured | same: Docs/ArtStandards.md §2 EA3 |
| §3 dressed zone, albedo | A practitioner's working range is sRGB 60-240 for non-metals with nothing under 50; dark saturated albedo makes every light look weak. | craft | skill | – | – |
| §3 dressed zone, albedo | Material Validation in the Rendering Debugger shows dark albedo (TB14). | craft | skill | – | – |
| §3 dressed zone, mounts | Every light-carrying prop has a LightSocket_ empty at its flame that its block's bone_name names; the suffix picks no value. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §2 EA27 (written LightSocket_<kind>) |
| §3 dressed zone, mounts | Each such prop has its <object>.lights.json beside it: environment art's prop, lighting's values. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16 |
| §3 dressed zone, emissives | Every emissive material is flagged with its intended brightness so lighting can pair it with a light. | process | drop | – | – |
| §3 dressed zone, wet | Say where a highlight from a planned source will land on the route (RD18). | craft | skill | – | – |
| §3 dressed zone, wet | Ground wetness comes from the wetness target _ArpgWetnessTex alone; the old _ArpgWetness float is gone. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/06-water.md (_ArpgWetness retires) |
| §3 dressed zone, casters | Pieces that must shade the floor cast; small dressing doesn't (C13). | rule | environment art rules | data check | same: Docs/ArtStandards.md §2 ("small dressing casts no shadow") |
| §3 dressed zone, no cards | Shafts and mist are the area's screen-space fog on both bundles; no shaft cards and no mist sheets (AT5, AT6). | rule | lighting rules page; LT12 | data check | same: rendering_design/05-gi-fog.md (shaft cards and mist sheets retire); Docs/ArtStandards.md LT12 |
| §4 own work | Run the checklist, score on §1, fix the top gaps; look at each capture cold before reading your notes on it. | craft | skill | – | – |
| §4 own work | The self-score is not evidence: a judge doesn't get it. | process | drop | – | – |
| §5 comparing builds | Two builds are judged as unnamed sets; open the other build only after your own lighting is fixed. | process | drop | – | – |
| §5 comparing builds | Survey the other build from its files; match views by kind not place; it keeps its own light and gets the same stand-ins. | craft | skill | – | – |
| §5 comparing builds | The same tools make the same files for both under neutral names, the key kept outside the judge's folder until the verdict. | process | drop | – | – |
| §5 comparing builds | Look at every frame of the other build on every bundle each round: the old map's walls drew on Low only, and a retired script left a red capsule. | craft | skill | – | – |
| §5 comparing builds | A later round re-makes the pair whole with the round's tools, letters drawn again, the previous verdict given without the key. | process | drop | – | – |
| §5 comparing builds | When the stand-in set changes, say so to the judge and in every count; a stricter set lowers a score on its own. | process | drop | – | – |
| §5 comparing builds, cap | The test's score was capped at 6.0 in three rounds by a monster row no light may close under the look rules; say whose cap it is. | why | LH2 / LT6 (the monster standard); process part dropped | – | – |

## references/toolbox.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Unity 6000.6.5f1, URP 17.6.0, Forward+; URP embedded and patched to draw PoE2's frame (hunks listed in Tools/urp/README.md). | rule | lighting rules page (today rendering design) | data check | same: ARPG AGENTS.md (6000.6.5f1); Docs/Studio/tech/rendering_design.md |
| Intro | Where a hunk replaces URP's own behaviour the hunk wins; Unity names were checked against the installed 17.6.0 packages. | craft | skill | – | – |
| Intro | There are no quality tiers: two bundles of display options, Default and Low, and every switch reads its option. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §3 header (D-798 "1a"); rendering_design/03-device-options-post.md |
| TB1 | A zone's lights are its area's sun (directional_light) and its objects' Lights blocks: point_light or spot_light; directional_limited is read and not drawn; no area lights. | rule | lighting rules page; LT10 | data check | same: Docs/ArtStandards.md LT10, LT16; rendering_design/04-area-lights-shadows.md (types point, spot, sun) |
| TB1 | In PoE2 a directional_limited light is built as a directional light of type 4 with a box. | poe2 | rendering/08-lights.md §8.4 | – | same: 08-lights.md §8.4 (the skill's "not drawn" is ours, not PoE2's) |
| TB1 | A light's strength is its colour, linear and unbounded; there is no physical unit and no lux to match. | poe2 | rendering/08-lights.md §8.2 | – | same: 08-lights.md §8.2 ("scene-linear RGB with no unit") |
| TB1 | A block is in PoE2's units: 1 unit = 1 cm, positions from the object or bone with z down ([0, 0, -125] is 1.25 m up), radians. | poe2 | rendering/08-lights.md §8.4; rendering.md (units) | – | same: 08-lights.md §8.4 (z negative is up); rendering.md |
| TB2 | Point falloff min(10, 0.2 k² W / (d k / M + 1)²), M the radius, k 100 on channel 1 (objects) and 7.07 on channel 0 (the player). | poe2 | rendering/08-lights.md §8.2 | – | same: 08-lights.md §8.2 |
| TB2 | It reads about 0.2 of its colour at M, falls as 0.2 (M / d)², never above 10 times colour, stops at M √(2(\|r\|+\|g\|+\|b\|)), 2.45 M for white. | poe2 | rendering/08-lights.md §8.2 | – | same: 08-lights.md §8.2 (0.2 at k 100; 0.15 at k 7.07) |
| TB2 | A spot is linear in distance to its radius (range) and linear across its cone from penumbra (inner half-angle) to umbra (outer). | poe2 | rendering/08-lights.md §8.2 | – | same: 08-lights.md §8.2 |
| TB2 | A light the game has not flagged (scene-view, older scenes) keeps URP's 1/d² trimmed at Range. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/04-area-lights-shadows.md (attenuation.y 0 = URP's own falloff for scene-view and preview lights) |
| TB2 | PoE2LightRenderTests reads both falloffs back within 2 %. | why | TB2 (our falloff is PoE2's) | – | – |
| TB3 | PoE2's gather: lights in the order they came, dropped above light_quality, black or out of view; no cap per screen, priority or fade. | poe2 | rendering/08-lights.md §8.5 | – | same: 08-lights.md §8.5 |
| TB3 | Ours: one URP buffer of 256; LightGather turns on at most 31 dynamic lights and 256 less those as tiled point lights. | rule | lighting rules page; LT10 | data check | differs: 08-lights.md §8.5 and Docs/ArtStandards.md LT10 give PoE2's 256 tiled plus 31 dynamic (separate lists); rendering_differences.md 4-D07 says only "the 256 cap matches" |
| TB3 | A light costs roughly the pixels inside its range times one evaluation, and overlaps add up (our reasoning, not measured). | craft | skill | – | – |
| TB3 | The camera's planes are 0.75 m and 30 m of view depth; they cull surfaces, not lights; the gather keeps a light while its range's bounds meet the view. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/01-frame.md (near 0.75 m, far 30 m); 08-lights.md §8.5 (box culling) |
| TB4 | PoE2's lights have no cookie key. | poe2 | rendering/08-lights.md (tables/lights-keys.csv) | – | same: lights-keys.csv |
| TB4 | The area's clouds section darkens the sun's shadow with a noise term, scrolled and cleared round the player; clouds_intensity defaults to 0.9. | poe2 | rendering/09-shadows.md §9.7 | – | same: 09-shadows.md §9.7; area-keys.csv (0.9) |
| TB4 | Our cloud noise is ours, not PoE2's texture. | rule | lighting rules page | data check | same: Docs/Direction.md (PoE2's files never reach the build) |
| TB4 | A block light's profile picks a row (profile − 1) of the 256 × 60 photometric profiles, shaping a tiled light on the finest screen-space shadow level. | poe2 | rendering/08-lights.md §8.2 | – | same: 08-lights.md §8.2 |
| TB4 | Our profile rows are ours, flat until lighting authors them; row 42 is reserved as a point light's shadow flag. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/04-area-lights-shadows.md §H |
| TB5 | The sun's map: one orthographic map, S / 2 of shadow_type (2,048 on Default, 1,024 on Low), refitted every frame, no cascades, no fade. | poe2 | rendering/09-shadows.md §9.4; 06-quality-settings.md | – | same: 06-quality-settings.md (S 4096 on High, 2048 otherwise); 09-shadows.md §9.4 |
| TB5 | The fit covers the view cut by the slab from the look-at + cam_min_offset to + cam_max_offset, best of 16 turns, depth from cam_extra_z. | poe2 | rendering/09-shadows.md §9.4 | – | same: 09-shadows.md §9.4 |
| TB5 | penumbra_radius and penumbra_dist set PoE2's 7-tap hexagon filter with a blocker search; shadows_enabled turns it on; cinematic_mode uses cam_near_percent, cam_far_percent. | poe2 | rendering/09-shadows.md §9.4, §9.6 | – | same: 09-shadows.md §9.4, §9.6 |
| TB5 | Bias is PoE2's rasteriser bias (slope 4, constant 0.0003 of the depth range) and a one-texel normal offset; URP's bias, cascades and soft-shadow qualities are not used. | poe2 | rendering/09-shadows.md §9.3 step 6 | – | same: 09-shadows.md §9.3 step 6 (sun and directional_limited only) |
| TB5 | A caster past the near plane casts nothing. | poe2 | rendering/09-shadows.md §9.4 | – | missing (09-shadows.md says cam_extra_z pulls the near plane back, not that casters past it cast nothing) |
| TB6 | A spot asks for a map with casts_shadow, a point light with profile 42; the first four by type (sun, point, spot) then score round the camera's eye keep a map. | poe2 | rendering/09-shadows.md §9.3 | – | same: 09-shadows.md §9.3 (08-lights.md §8.5 differs from it: directional_limited first, "focus point") |
| TB6 | The pick is the same on both bundles, with no hysteresis and no fade. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §3 ("the pick of four maps the same on both bundles", D-798 "1e") |
| TB6 | Each map is S / 2 at URP's high tier with no URP bias; a spot's near plane is its distance_threshold (Unity keeps it in [0.1, 10] m). | rule | lighting rules page (today rendering design) | data check | differs: 09-shadows.md §9.5: PoE2's spot map near plane is 0.1 × the range from every caller |
| TB6 | A profile-42 point light casts as one downward spot of 179°, inner and outer equal. | rule | lighting rules page (today rendering design) | data check | same: rendering_differences.md 4-D09 |
| TB6 | PoE2's mapped point light has one paraboloid map over the hemisphere below. | poe2 | rendering/09-shadows.md §9.5 | – | same: 09-shadows.md §9.5 |
| TB6 | URP's local atlas of S holds the three local maps beside the sun's (shadow_atlas_scale 1, shadow_maps_dropped 0). | rule | lighting rules page (today technical art's budgets) | measured | missing (technical art's budgets.md §2 only, a skill file) |
| TB6, march | Every other light's shadow is the screen-space march on both bundles: tiled point lights over 50 units of radius, player channel 0, objects channel 1, at most 64 a channel. | poe2 | rendering/09-shadows.md §9.8 | – | same: 09-shadows.md §9.8; rendering_design/04-area-lights-shadows.md ScreenSpaceShadowsTests |
| TB6, march | The player's light has no map, as in PoE2. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §3 (no map, D-798 "1d") |
| TB6, holes | A bucket-8 material (a cut, an opening) carries ArpgShadowHole, so a map is far where it covers. | rule | lighting rules page (today rendering design) | data check | same: rendering_differences.md 4-D21; 09-shadows.md §9.3 (OverrideDepth) |
| TB6a | Retired: URP's bias is not used (shadowBias and shadowNormalBias 0); the wide downward spot retired with the player light's map. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/04-area-lights-shadows.md (raster bias row) |
| TB7 | PoE2's lights carry no layer key. | poe2 | rendering/08-lights.md (tables/lights-keys.csv) | – | same: Docs/ArtStandards.md LT6; lights-keys.csv |
| TB7 | A block light reaches every renderer: no fill, rim or character-only light. | rule | lighting rules page; LT6 | data check | same: Docs/ArtStandards.md LT6 |
| TB7 | A light's Culling Mask does nothing in Forward+. | craft | skill | – | – |
| TB7 | RenderLayers (default 0, hero 1, no glint 2, characters 3, air 4) stays for the retiring zone kinds only; nothing reads the air bit. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/04-area-lights-shadows.md (light layers retire) |
| TB8 | Ambient and reflections are the area's two cubes: one diffuse (32 a face), one specular (512 a face); in a blend the heaviest name binds, so cubes switch, never cross-fade. | poe2 | rendering/07-area-settings.md §7.2, §7.4, §7.5 | – | same: 07-area-settings.md §7.4, §7.5 |
| TB8 | Ambient = diffuse cube × (E + gi_additional_env_light 0.3) × diffuse × occlusion × (1 − gi_env_occlusion); reflection = specular × E × (1 + gi_additional_env_light); E = env_brightness + lights × direct_light_env_ratio. | poe2 | rendering/07-area-settings.md §7.2; 10-global-illumination.md §10.8.2 | – | same: 07-area-settings.md §7.2 (E); area-keys.csv |
| TB8 | hor_angle and vert_angle turn the cubes; solid_specular_attenuation scales reflection; water_specular_attenuation is dead. | poe2 | rendering/07-area-settings.md §7.2 | – | same: area-keys.csv; rendering_design/06-water.md (no reader) |
| TB8 | The cubes are ours, baked by CubemapBake from a lat-long HDR image the zone supplies, never PoE2's pixels. | rule | lighting rules page | data check | same: Docs/Direction.md (PoE2's files never reach the build) |
| TB8 | URP shaders not lighting through UniversalFragmentPBR take the diffuse cube as ambient probe and the specular as reflection, × env_brightness. | rule | lighting rules page (today rendering design) | data check | same: rendering_differences.md 4-D15 |
| TB8 | No gradient ambient, no zone RenderSettings ambient, no RoomBounce, BounceLights or RoomReflections, no baked probes: nothing can be baked for a runtime layout. | rule | lighting rules page | data check | same: rendering_design/04-area-lights-shadows.md (retired) |
| TB8a | With no area file a scene reflects Unity's default sky: the Culverts showcase floor read 8.5 points where its light should give 4.1 (11 Nov 2026). | why | TB8a (a lit scene has an area file) | – | – |
| TB8a | A lit scene has an area file; an empty or missing cube name binds PoE2's black cube. | rule | lighting rules page | data check | same: rendering_design/04-area-lights-shadows.md (empty: black cube) |
| TB8a | The review rig answers this with a flat cube at the ambient's grey. | craft | skill | – | – |
| TB9 | Retired: no SSAO on any bundle (director's decision); occlusion is the materials' AO, the contact shadow, the shadows and the GI's visibility. | rule | lighting rules page | data check | same: rendering_design/04-area-lights-shadows.md (no SSAO, D-689) |
| TB10 | No reflection probes; every reflection is the area's specular cube; URP's SSR runs until the water's own reflection ray retires it. | rule | lighting rules page (today rendering design) | data check | differs: rendering_design/01-frame.md retires URP SSR in D1 (1-L2); rendering-ledger R-567 keeps it as a stand-in; reference-zones.md §7 says it is off |
| TB11 | Retired: URP's distance fog is off in every scene (PoE2 has none); the area's fog is its screen-space fog. | rule | lighting rules page; LT12 | data check | same: rendering_design/05-gi-fog.md (5-D11) |
| TB12 | The fog is PoE2's screen-space fog: ssf_color linear, ssf_color_alpha per unit (median 0.07), ssf_layer_count up to 10, ssf_feathering 0 to 1. | poe2 | rendering/11-fog-and-mist.md §11.2 | – | differs: 11-fog-and-mist.md §11.2: alpha median 0.07 agrees, but files run ssf_layer_count 0/6/20 and ssf_feathering 0/0.55/2 (our march C clamps layers 0..10) |
| TB12 | The keys drive the weather attachment player_environment_ao names: a full-screen quad at a quarter size in bucket 19 (march A) or 20 (march C), on both bundles. | poe2 | rendering/11-fog-and-mist.md §11.1-§11.3 | – | same: 11-fog-and-mist.md |
| TB12 | March C's layers stand on the player's feet until the scene's height map exists. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/05-gi-fog.md (R-663) |
| TB12 | Start from WA_ScreenspaceFogEnv_Template and give a zone's prefab a Material Variant where values are the zone's. | craft | skill | – | – |
| TB12 | Every light lights the fog, with the area's two cubes and an ambient colour; no air layer and no lights_haze. | rule | lighting rules page; LT12 | data check | same: rendering_design/05-gi-fog.md |
| TB12 | The fog thins round PoE2's trailing ghost of the player. | poe2 | rendering/11-fog-and-mist.md §11.4 | – | same: 11-fog-and-mist.md §11.4 |
| TB12 | Retired: the VolumetricLight haze and presets, URP's distance fog, shaft cards and mist sheets. | rule | lighting rules page; LT12 | data check | same: rendering_design/05-gi-fog.md |
| TB12 | The whole fog section of PoE2's area files is dead: the client registers none of its keys. | poe2 | rendering/07-area-settings.md §7.1, §7.6 | – | same: 07-area-settings.md; rendering-ledger R-072 |
| TB13 | Post is PoE2's chain driven by the area file; no Volume draws any of it; Volume overrides' values move into the area file. | rule | lighting rules page; LT13 | data check | same: Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md |
| TB13 | Order: Shimmer, SMAA ULTRA (off under FSR), desaturation mask, FSR 3, bloom, the uber, then NIS or the upscaler's copy and the UI; nothing temporal but FSR 3. | poe2 | rendering/12-post.md §12.1 | – | same: 12-post.md §12.1 |
| TB13 | The uber: colour × max(1, camera.exposure) (default 0.99), bloom added, no tone curve, grade, dither in SDR only, fixed vignette 1.0 centre, 0.15 corner. | poe2 | rendering/12-post.md §12.9 | – | same: 12-post.md §12.9; area-keys.csv (0.99) |
| TB13 | No tone curve (linear HDR, a clip at 1): the director's decision, as PoE2. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §3 ("None", George, 17 Nov 2026, D-689) |
| TB13 | Bloom has no threshold: hdr_bloom_cutoff 0, intensity = exposure × 0.3 × bloom_strength, hdr_bloom_radius default 1; original_intensity 1. | poe2 | rendering/12-post.md §12.8 | – | same: 12-post.md §12.8 |
| TB13 | The grade is the area's post_transform 16³ lookups, two blended by area weight, sRGB-decoded, hue kept by l = max(R, G, B, 1). | poe2 | rendering/12-post.md; 07-area-settings.md §7.5 | – | same: 12-post.md; rendering.md |
| TB13 | Where a value applies is the area blend's regions and markers, not the camera's volumeTrigger. | rule | lighting rules page; LT13 | data check | same: Docs/ArtStandards.md LT13 |
| TB13 | SMAA ULTRA; NIS at UltraQuality (1.0) with dynamic resolution on Default; FSR 3 at Balanced (1 / 1.7) on Low; HDR output off by default. | poe2 | rendering/06-quality-settings.md §6.1 | – | same: 06-quality-settings.md §6.1 (defaults and Steam Deck block) |
| TB14 | The Rendering Debugger works in the editor and development builds only, not the capture player; its views and what each is for. | craft | skill | – | – |
| TB14 | LightGather.WriteReport(), the Frame Debugger, Render Graph Viewer; block lights are made at runtime, so edit the block, never the Light. | craft | skill | – | – |
| TB14 | URP has no histogram, waveform, vectorscope or light meter: scopes come from captures. | craft | skill | – | – |
| TB15 | The capture player: a release build, one bundle a run (-perf-tier), 1920×1080, fixed points or -perf-at, -Shots, -perf-tierswitch, -perf-option. | craft | skill | – | – |
| TB15 | Its CSV counts tiled, marched and shadowed lights and maps; a capture records screenspace_effects and its resolution; a new scene must be added and built. | craft | skill | – | – |
| Whose setting table | Which area-file sections and values lighting, environment art and technical art each set. | process | drop | – | – |
| Whose setting, closing | Each column is that craft's decision; the split of the area file is the director's; lighting states needs with an acceptance test. | process | drop | – | – |
| TB16 | The project upgrades to Unity 6.7 when it ships final, not on the beta (the director's call); an upgrade re-applies the URP patch. | rule | project rules (Docs/Project.md) | data check | missing (no game page states it) |
| TB16 table | What 6.7 would change for lighting (GTAO, Surface Cache GI, AgX, Light Falloff Mode) and how sure each is. | craft | skill | – | – |

## references/workflow.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Lighting does three kinds of work on a zone: targets at greybox, reading the layout and dressed zone, and lighting the dressed zone. | craft | skill | – | – |
| §1 brief | The zone's story comes from its brief alone (Docs/Act 1 scenes/<zone>/00_brief.md). | rule | lighting rules page | judged | missing (no game page says the story comes from the brief alone; Docs/ArtStandards.md §2 EA2 asks George what the docs don't settle) |
| §1 inputs | Inputs: the layout (level spec, terrain files, seeds, game-camera captures with the 1.8 m figure, NavMesh), the dressing, technical art's references, the game's rules, the research. | craft | skill | – | – |
| §1 inputs, layout | Every load lays a new seed, so a light hangs on the rooms' points and sectors (RG11). | rule | lighting rules page | data check | missing (Docs/ArtStandards.md LT16 doesn't say lights hang on named features) |
| PR1 | Targets are written before any art exists; they inform the layout and the art and never change them. | craft | skill | – | – |
| PR1 | GGG's own account: mood comes from lighting and colour first and the art is set up to fit it (PM17). | poe2 | no page yet (talks; today research A_ggg_lighting.md) | – | missing (research only) |
| PR1 | A lighting artist's first pass happens at greybox: broad, fast, to fix each space's focus and mood. | craft | skill | – | – |
| PR1 step 1 | Read the brief, the layout as it stands and the reference zones that fit. | craft | skill | – | – |
| PR1 step 2 | Mood line and place on the act's arc: darker or brighter than its neighbours and why, and the key device they lack; read neighbours from their targets, never their briefs. | craft | skill | – | – |
| PR1 step 2 | What the pages don't settle about time, weather and history is the director's to say; where neighbours have no targets, the step is his. | process | drop | – | – |
| PR1 step 3 | Capture the greybox at the layout's capture positions under the review rig, for two seeds. | craft | skill | – | – |
| PR1 step 4 | Try the key at four or more directions and two heights on a fight area and a corridor, with the stand-ins; measure M2, M5 and M8; keep the sheet. | craft | skill | – | – |
| PR1 step 5 | Write the value plan from the zone kind's starting bands and the mood; say why where the zone sits darker or brighter. | craft | skill | – | – |
| PR1 step 6 | List the sources each space should allow, concretely: which space, what kind, roughly where. | craft | skill | – | – |
| PR1 steps 7-8 | The way on, palette, atmosphere, what must read where, budget; colour keys per beat with mood-over-greybox, each beside its greyscale. | craft | skill | – | – |
| PR1 step 8 | Study frames from other games never go to the image model except as style reference from the director's stills. | rule | lighting rules page | judged | same: Docs/Direction.md (screenshots may be style reference) |
| PR1 step 9 | Questions, each with what it holds up: look questions are the director's; what the layout or kit must allow is theirs. | process | drop | – | – |
| PR1 closing | Targets are complete when every section is filled or marked open with whose answer, the plan has its bands.json, and key candidates are side by side. | process | drop | – | – |
| PR2 | A reading raises constraints, never scores another craft; serious only where a written rule breaks or lighting becomes impossible; each finding gives where, what, why, fix. | process | drop | – | – |
| PR2 | Read the captures before the spec, cold; light the dressed captures with the review rig and measure the value band. | craft | skill | – | – |
| §4 intro | A zone's lighting is data, PoE2's: its area file and its objects' Lights blocks, read by the lit scene, never placed by hand in a generated scene. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16; Docs/Engineering.md §7 |
| PR3 | Start broad and work down; fewer lights pushed harder; keep references open; each step has its check before the next. | craft | skill | – | – |
| PR3 step 0 | Look at it unlit under the review rig, then set camera.exposure and define the darkest value before tuning any light; exposure isn't touched until step 6. | craft | skill | – | – |
| PR3 step 0 | PoE2's post chain has no tone curve. | poe2 | rendering/12-post.md §12.9 | – | same: 12-post.md §12.9 |
| PR3 step 0, check | If the value band fails under neutral light, the materials are environment art's to change, not light's. | process | drop | – | – |
| PR3 step 0a | The cubes light every surface before any light; with all lights off, env_brightness 0 and gi_additional_env_light 0 the floor reads black; then read the darkest value again. | craft | skill | – | – |
| PR3 step 0a | gi_additional_env_light (default 0.3) is added to the diffuse brightness apart from env_brightness. | poe2 | rendering/07-area-settings.md §7.2 | – | same: area-keys.csv (cube_brightness.w, default 0.3) |
| PR3 step 1 | Key: directional_light phi and theta at the targets' direction, colour, multiplier, penumbra, shadow, clouds; check M8 per fight area and seed. | craft | skill | – | – |
| PR3 step 1 | An area that leaves out the clouds section draws clouds at clouds_intensity 0.9. | poe2 | rendering/09-shadows.md §9.7; tables/area-keys.csv | – | same: area-keys.csv |
| PR3 step 2 | Practicals on the Low bundle, mount by mount, under PoE2's falloff; no shadow flag yet; check RD6, RD7, RD9 and the gather report. | craft | skill | – | – |
| PR3 step 2, check | On Low only usage_frequency 0 lights are drawn; none past 256 tiled or 31 dynamic. | poe2 | rendering/08-lights.md §8.5; 06-quality-settings.md (Low light_quality 0) | – | same: 06-quality-settings.md §6.1 (Steam Deck light_quality 0); 08-lights.md §8.5 |
| PR3 step 3 | The player's light and ambient: player_light colour and intensity; the cubes' brightness last and lowest: darkness from falloff, not a dim wash; check RD3, RD4, RD11. | craft | skill | – | – |
| PR3 step 3 | No fill, rim or character-only light: PoE2's lights have no layers. | rule | lighting rules page; LT6 | data check | same: Docs/ArtStandards.md LT6 |
| PR3 step 4 | Fog: the screenspace_fog keys and the weather attachment (march A for a low mist); check AT1 and the same read on both bundles. | craft | skill | – | – |
| PR3 step 5 | Post: bloom follows the emissives' HDR values and hdr_bloom_radius; the vignette is PoE2's fixed one; post is the last fifth of the look; the checklist passes with post off. | craft | skill | – | – |
| PR3 step 6 | Grade: post_transform.texture, then a last exposure trim; region or marker layers for rooms that differ; measure the black point. | craft | skill | – | – |
| PR3 step 7 | Choose which lights ask for a map by what they do for play; every other tiled light, the player's among them, is marched. | craft | skill | – | – |
| PR3 step 8 | Capture the full Low (GI-off) and Default sets; run the checklist on Low first, then Default. | craft | skill | – | – |
| PR3 steps 9-10 | Rotation: one lit tile, eight ways; write the spec, area file, blocks, light_objects.json and validation files. | craft | skill | – | – |
| PR4 | A target image is fixed before work costing many hours, made over a game-camera capture after step 3; choosing it is the director's call. | process | drop | – | – |
| PR4 | A target painted over a wrong rig sends the work the wrong way. | craft | skill | – | – |
| PR5 | Fix light before detail, one thing at a time; change the light at the failing step, not later; the spec's log names each change and the measurement that moved. | craft | skill | – | – |
| PR6 | A lit zone is then checked by level design, environment art and technical art (cost against budget), then judged on the rubric. | process | drop | – | – |
| §5 table | What a finished lighting consists of: targets, lighting spec, area file and blocks, target image, captures, validation files. | craft | skill | – | – |
| §5 table, area file | A zone's area file goes under Assets/Game/Art/Areas/<zone>/, a folder no zone has made yet; light_objects.json is version 2; lighting_rig.json is retired. | rule | lighting rules page | data check | same: rendering_design/04-area-lights-shadows.md (lighting_rig.json rewritten to .env) |
| §5 "good when" | A lit zone is good when the checklist passes on both bundles with a fight, measurements are inside bands or argued, other crafts find no broken rule, cost passes, judge 8+. | process | drop (note: Docs/ArtStandards.md LT17 holds it today, with "no blocking note" and G3 approval) | – | – |
| §5 closing | How dark the zone is, its target image and anything project-wide in its look remain the director's calls. | process | drop | – | – |

## references/rules-evidence.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | ArtStandards §3 holds LT1-LT18 in summary; full text and checks are in this skill; numbers stay in metrics.md, uncalibrated. | process | drop | – | – |
| Intro | Changing one of these rules is the director's call, with what changes, why and its evidence. | process | drop | – | – |
| LT1 rule | Every zone reads on the Low bundle (GI-off, screenspace_effects 1); GI the one addition; fog on both bundles; lights keep their shadows on Low. | rule | lighting rules page; LT1 | measured | same: Docs/ArtStandards.md LT1 |
| LT1 evidence | PoE2's GI is a player option and its floors measure the same with it off; D2R's settings never change what a player sees; technical art's L7. | why | LT1 | – | – |
| LT2 rule | Gameplay owns the brightest and most saturated pixels: telegraphs, characters, way on, loot. | rule | lighting rules page; LT2 | measured | same: Docs/ArtStandards.md LT2 |
| LT2 evidence | Riot's "Clarity in League" and VFX guide; a boss's effects hold 91-99% of the brightest 1% in the director's stills. | why | LT2 | – | – |
| LT3 rule | On the lit frame the floor is one band, lighter than its edges; darkness lives off the floor. | rule | lighting rules page; LT3 | measured | same: Docs/ArtStandards.md LT3 |
| LT3 evidence | EA3 re-checked after lighting; the target stills: up to 27% of the frame near black, at most 4% of the floor. | why | LT3 | – | – |
| LT4 rule | Dark is pools with visible sources, never a dim wash; the zone doesn't look the same everywhere. | rule | lighting rules page; LT4 | judged | same: Docs/ArtStandards.md LT4 |
| LT4 evidence | Vivian Yen's and Adam Alexander's accounts; GGG's lead level designer on placing "lights in a very organized fashion". | why | LT4 | – | – |
| LT5 rule | The way on is the brightest thing that isn't combat; one hue is kept for beacons. | rule | lighting rules page; LT5 | measured | same: Docs/ArtStandards.md LT5 |
| LT5 evidence | Level design's N6; a PoE2 waypoint at 63 points against 34 for everything else. | why | LT5 | – | – |
| LT6 rule | Characters separate by the light that reaches them and its shadow, from the game camera; no light of their own: no rim or fill. | rule | lighting rules page; LT6 | measured | differs: Docs/ArtStandards.md LT6 adds that a monster is held to this only where light reaches it, and its glow is identity |
| LT6 evidence | The player stands 25-31 points off the ground in all four target stills. | why | LT6 | – | – |
| LT7 rule | A warning of an imminent hit reads by value and shape, in greyscale and simulated CVD; a lingering hazard may read by colour. | rule | lighting rules page; LT7 | measured | same: Docs/ArtStandards.md LT7 |
| LT7 evidence | Game accessibility guidelines; Riot's VFX guide; PoE2's 2023 boss demo, measured. | why | LT7 | – | – |
| LT8 rule | A lit zone is judged in play, in greyscale, at the game camera, with a fight running. | craft | skill (note: Docs/ArtStandards.md LT8 holds it today as a game rule) | – | – |
| LT8 evidence | GGG's Sunken City looked good in a still and failed in play; the press reaction to Diablo IV's 2022 stills. | why | LT8 (craft: judge in play) | – | – |
| LT9 rule | One key per zone, its direction the zone's; nothing direction-dependent rides on a tile. | rule | lighting rules page; LT9 | data check | same: Docs/ArtStandards.md LT9 |
| LT9 evidence | Technical art's C6; PoE2's area files hold one directional light each. | why | LT9 | – | – |
| LT10 rule | Every light is an object's Lights block, drawn by the one gather; effect lights cast no shadows; lights that ask for a map are chosen by what they do for play. | rule | lighting rules page; LT10 | data check | same: Docs/ArtStandards.md LT10 |
| LT10 evidence | Engineering §10; PoE2's gather (256 tiled, 31 dynamic, no cap or priority) and its pick of four maps. | why | LT10 | – | – |
| LT11 rule | An emissive, its bloom and its light are authored as one set. | rule | lighting rules page; LT11 | data check | same: Docs/ArtStandards.md LT11 |
| LT11 evidence | URP: an emissive lights nothing without a light (C_unity_urp_lighting.md §6). | why | LT11 | – | – |
| LT12 rule | Fog lowers contrast behind characters, never on them; the area's screen-space fog, on both bundles. | rule | lighting rules page; LT12 | measured | same: Docs/ArtStandards.md LT12 |
| LT12 evidence | Vivian Yen's lighting pass; level design's C4; PoE2's fog (technical art's fog.md). | why | LT12 | – | – |
| LT13 rule | A zone's look is its area file, with region or marker layers for rooms that differ, exposure fixed per area; the post chain is PoE2's, project-wide. | rule | lighting rules page; LT13 | data check | same: Docs/ArtStandards.md LT13 |
| LT13 evidence | GGG's environment volumes; PoE2's area files and their blend. | why | LT13 | – | – |
| LT14 rule | The black point is measured after every grade change. | rule | lighting rules page; LT14 | measured | same: Docs/ArtStandards.md LT14 |
| LT14 evidence | Diablo IV's lifted blacks ("Peeling Back the Varnish"); technical art's L6. | why | LT14 | – | – |
| LT15 rule | Value bands per kind of zone come from the director's "right darkness" stills and are confirmed by his pick of a value plan. | rule | lighting rules page; LT15 | judged | same: Docs/ArtStandards.md LT15 |
| LT15 evidence | The four PoE2 stills he named, measured. | why | LT15 | – | – |
| LT16 rule | A zone's lighting is data (area file, Lights blocks, light-only objects); what lighting needs from another craft is a need, never an edit. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16 |
| LT16 evidence | Scenes are built from code (Engineering §7); zones are generated; PoE2's own split (PM31). | why | LT16 | – | – |
| LT17 rule | A lit zone is good when the checklist passes on both bundles with a fight, measurements in bands or argued, other crafts find no broken rule, cost passes, judge 8+. | process | drop (note: differs from Docs/ArtStandards.md LT17: no blocking note open and George's G3 approval) | – | – |
| LT17 evidence | Our own definition; a line that could not be measured is never counted as met. | why | LT17 (process) | – | – |
| LT18 rule | The ladder: a map's main light is the sun, moon or player; small flames and lamps are marks; points of interest are bright themselves. | rule | lighting rules page; LT18 | measured | differs: Docs/ArtStandards.md LT18 also says sky light is the only fixed light that may beat the player's, a big fire gives a pool, and gives the shares (lamps about 1×, candle mass about 2×, one candle about ¼) |
| LT18 evidence | The director's ruling on eleven PoE2 stills; the shares and reaches since read from PoE2's own lamps. | why | LT18 | – | – |

## references/scope.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| §1 | Lighting decides lights, fog and atmosphere, post and grade, readability of player, monsters and telegraphs, and how the light budget is spent. | process | drop | – | – |
| §1 in files | Lighting's files are the zone's area file (PoE2's .env key set, with region and marker layers) and the values of its objects' Lights blocks and light_objects.json. | process | drop | – | – |
| §1 loaders | The loaders are built: AreaFileReader, AreaBlender, EnvironmentSettings for the area; ObjectLights and LightGather for the blocks. | rule | lighting rules page (today rendering design) | data check | same: rendering_design/04-area-lights-shadows.md; templates/area_env.md |
| §1 | A zone's Volume profile does not carry the look: PoE2's post chain reads the area file. | rule | lighting rules page; LT13 | data check | same: Docs/ArtStandards.md LT13 |
| §2 table | Whose decision: geometry and materials environment art's; water and ground keys environment art's values in lighting's file; walk and cues level design's; shaders and bundles technical art's. | process | drop | – | – |
| §2 needs table | What lighting needs from another craft is stated as a need (piece, place, rule, measurement, acceptance test), never an edit; until it exists, mark the gap. | process | drop | – | – |
| §2 lights on a prop | Environment art's prop carries its <object>.lights.json with lighting's values; its LightSocket_ empties are named mounts the bone_name names; the suffix picks nothing. | rule | lighting rules page | data check | same: rendering_design/04-area-lights-shadows.md §4.6; Docs/ArtStandards.md §2 EA27 (written LightSocket_<kind>) |
| §2 lights not on a prop | Lights with no prop are light-only objects: a room's or tile's own objects, or light_objects.json rows hung on named features; a checkpoint's light is its object's block. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16 (light-only objects), without where they hang |
| §2 basic light | "Basic light" while a zone is dressed is a neutral review rig lighting supplies once; the lit zone replaces it. | process | drop | – | – |
| §2 lit cues | Level design places the cue; lighting builds the light and may not outshine it (RD10). | rule | lighting rules page | measured | missing (Docs/ArtStandards.md LT5 lacks "may not outshine") |
| §2 light budget | PoE2's budget has no per-screen cap: one gather of 256 point lights and 31 dynamic, gated by usage_frequency against light_quality, and four maps a frame by type and score. | poe2 | rendering/08-lights.md §8.5; 09-shadows.md §9.3 | – | same: 08-lights.md §8.5; 09-shadows.md §9.3 |
| §2 light budget | The limits are technical art's; lighting spends them and reads the gather's report. | process | drop | – | – |
| §2 project-wide switches | A change to the post chain, HDR output or a calibration screen: lighting proposes with captures, technical art checks, the director decides (GR5). | process | drop | – | – |
| §3 | Director's calls: how dark, the key where options differ, a target image, time and weather, anything project-wide, the player's light's range, strength and colour, rule changes. | process | drop | – | – |
| §3 | Anything paid, needing an account, a package, the Unity version or render pipeline is the director's; lighting never invents story. | process | drop | – | – |
| §4 bullet 1 | Every zone reads on the Low bundle (GI off, screenspace_effects 1); GI is an addition; fog and the four maps run on both bundles. | rule | lighting rules page; LT1 | measured | same: Docs/ArtStandards.md LT1 |
| §4 bullet 1 | PoE2's GI is a player option (screenspace_effects 2, the Default bundle). | poe2 | rendering/06-quality-settings.md §6.1 | – | same: 06-quality-settings.md §6.1 |
| §4 bullet 2 | Nothing direction-dependent rides on a tile; tiles are rotated and flipped and zones generated at runtime. | rule | lighting rules page; LT9 | data check | same: Docs/ArtStandards.md LT9 |
| §4 bullet 3 | A dark zone is lit against the player's own light at the light-radius stat's base value; the zone's own lights are its objects' blocks and mood. | rule | lighting rules page | measured | same: Docs/ArtStandards.md §3 "The player's light" (RG17) |
| §4 bullet 3 | The player's light is PoE2's: 800 units of median radius at the base, the area's player_light colour × intensity × 0.5, no shadow map. | poe2 | rendering/08-lights.md §8.3 | – | same: 08-lights.md §8.3 |
| §5 older lighting | The game's older lighting is not a model: AreaMood and CandleFlames are showcase code; LightBudget, RoomBounce, BounceLights are gone; HazePresets inert; never copy their values. | rule | lighting rules page | judged | same: rendering_design/04-area-lights-shadows.md (these retire) |
| §5 older lighting | DaylightToggle (F8) stays useful for judging a look in play; open an old map only after the new lighting is done. | craft | skill | – | – |
| §5 assets | No asset from another game goes into ours; PoE2's numbers, formats, rules and methods may; no texture, cubemap, LUT, model or effect is copied, traced, shipped or given to an image model. | rule | lighting rules page | data check | same: Docs/Reference/PoE2Sources.md; Docs/Direction.md |
| §5 area numbers | A copied area-setting value is in GGG's units; it is turned into ours and checked on a capture like any other value. | craft | skill | – | – |
| §5 look PoE2 up | Look PoE2 up before measuring a still or asking for a capture; name the file and build that answered, or say a source had nothing. | craft | skill | – | – |
| §5 look PoE2 up | The PoE2 monster table once held a distance lighting had measured by eye. | why | the look-it-up craft row | – | – |
| §5 readers | The client is read with Tools/poe2/poe2_client.py; lighting's readers read_env.py and read_lights.py read it by default and print its build. | process | drop | – | – |
| §5 extract | The earlier extract of build 0.5.5.8 is no longer a source; a reading on it stands only while its file is unchanged; its art/ is mostly not PoE2's. | rule | PoE2 sourcing rules (Docs/Reference/PoE2Sources.md) | judged | same: Docs/Reference/PoE2Sources.md (D-805) |
| §5 images | Images are made with the image generation skill; the director's PoE2 stills may be style reference; a video frame only when no still shows the thing. | rule | lighting rules page | judged | same: Docs/Direction.md (screenshots only), without the video-frame rule |
| §5 story | The zone's story comes from its brief alone; no other zone's brief answers for it; Story.md, Act1.md, Act1Zones.md are retired, never an input. | rule | lighting rules page | judged | missing (no game page says the brief alone, or retires those files) |
| §6 which wins | Where they disagree: the director's answer, then the game's pages, then this skill's rules, then the research notes. | process | drop | – | – |
| §6 | No rule is attributed to GGG or Blizzard unless a source says it; a rule drawn from the captures takes its direction from his choice of them and its numbers from measuring them. | craft | skill | – | – |
| §6 numbers | Every value band is uncalibrated until measured from the director's stills and confirmed or moved by his pick of a value plan. | rule | lighting rules page; LT15 | judged | same: Docs/ArtStandards.md LT15 |

## references/sources.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Each sentence says whose statement a thing is; quotes are verbatim; machine-transcribed and press-only quotes are marked weaker. | craft | skill | – | – |
| Intro | PoE2's formats, rules, numbers and methods may be copied; its assets never. | rule | lighting rules page | data check | same: Docs/Reference/PoE2Sources.md |
| Where our notes are | The list of research notes (A to I, VIDEOS.md, frames, data), technical art's and environment art's notes, Reference/PoE2/rendering, rendering design, zone-generation. | process | drop | – | – |
| Where our notes are | PoE2's rendering was read whole from client 0.5.5.10, executable included; a unit is a centimetre. | poe2 | rendering.md | – | same: rendering.md (build 0.5.5.10) |
| GGG sources | Sannikov's, Olofsson's, Abraham's, Rogers', Roberts' talks; the Blake and Fabian interview; GGG forum posts; demo clips; ArtStation pages; player guides. | why | research notes (A_ggg_lighting.md and others) | – | – |
| Client: area settings | 870 .env files and their grading textures; T10 re-read because the client holds all 365 cube maps where the extract held 135. | poe2 | rendering/07-area-settings.md | – | same: PoE2Sources.md (870); rendering-census.csv (135 of 365) |
| Client: area keys | The keys' meanings, types and defaults are the client's registration, area-keys.csv, 149 rows. | poe2 | rendering/07-area-settings.md (tables/area-keys.csv) | – | differs: tables/area-keys.csv holds 148 rows (149 lines with the header) |
| Client: textures | Cube maps and grading lookups are assets: never copied, traced, shipped or given to an image model. | rule | lighting rules page | data check | same: Docs/Direction.md; Docs/Reference/PoE2Sources.md |
| Client: data tables | MonsterVarieties gave the attack distances; Characters the classes' object files; both differ in bytes between 0.5.5.8 and 0.5.5.10 but read the same. | poe2 | monsters/01-varieties.md; player/01-character.md | – | missing (no Reference page records that these columns read the same across builds) |
| Client: shaders | renderer/*.ffx are UTF-16 (convert a copy before searching); byte-identical between 0.5.5.8 and 0.5.5.10. | poe2 | rendering/05-shaders.md | – | missing (05-shaders.md does not compare the two builds) |
| Client: shaders | shadows.ffx, utilitynodes.ffx, lighting.ffx (four mapped lights an object; tiled lights' four channels; the falloff); screenspaceshadows.hlsl (64 lights a channel, two a pixel). | poe2 | rendering/08-lights.md; 09-shadows.md | – | same: 09-shadows.md §9.8 (64 a channel); 08-lights.md §8.2, §8.5 |
| Client: objects' lights | Every Lights block: 2,321 lights in 2,100 files on the extract, 2,329 in 2,107 on client 0.5.5.10. | poe2 | rendering/08-lights.md §8.4 | – | differs: 08-lights.md §8.4 counts 2,333 lights in 2,111 files (it adds 4 one-line lights; the ledger R-081 gives 2,329 in 2,107 counting only light = "…") |
| Client: objects' lights | The torches, lanterns, lamps, sconces, braziers and candles are all point lights with no casts_shadow: 152 lights in 150 files. | poe2 | rendering/08-lights.md §8.4 | – | same: rendering-ledger R-010i |
| Client: skeletons | read_lights.py --ast decodes 1,248 lights in 1,065 skeletons against the 1,252 in 1,068 the count bytes give; Doryani's orb rig carries a light. | poe2 | rendering/08-lights.md §8.6 | – | same: 08-lights.md §8.6 and rendering-ledger R-008i (1,252 in 1,068) |
| Client: defaults | The defaults the executable gives area keys were read by disassembly with poe2_env_defaults.py. | process | drop | – | – |
| Extract | Build 0.5.5.8's extract is no longer kept; where the client contradicts a rule, the rule is rewritten from the client with the file named. | process | drop | – | – |
| Director's captures | Four "right darkness" stills, GI on/off sets, the options page, boss effects, an 11 min 20 s Black Chambers run, two GI clips, monster stills; not in the repository. | why | LT15 and the value bands; research G, VIDEOS.md | – | – |
| Path of Building | Path of Building for PoE2 (v0.23.1) for formulas; RePoE's export only as a cross-check. | process | drop | – | – |
| Blizzard sources | Mueller, Gao, Aikman, Todisco, D2R and D3 talks, "Peeling Back the Varnish", D4 quarterly update, TechRadar, Marra's pages, Inven Global interview. | why | research notes (D_lighting_craft.md, F_video_notes.md) | – | – |
| Other games and craft | Riot's clarity writing, Keyser and Chamberlin, Vivian Yen, Adam Alexander, Hartel, Sánchez, accessibility guidelines, Angstadt, No Rest for the Wicked, V Rising, Hades. | why | research notes (D_lighting_craft.md) | – | – |
| Other games, licences | Schneidereit's and Marra's pages are all rights reserved and NoAI: study material only, nothing to the game or an image model. | rule | lighting rules page | judged | same: Docs/Direction.md (no copyrighted assets) |
| Unity sources | URP 17.6 manual and source, Grange's talk, the Tonemapping reference, a Discussions thread, Unity 6.7 beta docs. | why | research notes (C_unity_urp_lighting.md) | – | – |
| Tools | The capture harness and LightGather.WriteReport(); the scripts measure.py, glance.py, floor_control.py, previews.py, hdr_clip.py, camera_scale.py, read_env.py, read_lights.py, poe2_env_defaults.py. | craft | skill | – | – |
| Tools | The scripts live in the game repo's .claude/skills/arpg-lighting/scripts/ (to move to Tools/), run with python3 -I (NumPy, Pillow, DaltonLens). | process | drop | – | – |
| Known gaps | Nothing public describes PoE2's fog, volumetrics or tonemapper; the client shows how they work. | poe2 | rendering/11-fog-and-mist.md; 12-post.md | – | same: 11-fog-and-mist.md, 12-post.md |
| Known gaps | How PoE2's GI is applied in a forward renderer is not published; every surface samples the GI atlas itself in the forward pass. | poe2 | rendering/10-global-illumination.md §10.1 | – | same: 10-global-illumination.md §10.1 (in the forward colour pass) |
| Known gaps | From the executable: GI probe spacing 16 px at 1080 lines at screenspace_effects_resolution 0; thickness_angle 50 units; bloom cutoff 0; shadow atlas 4,096 default, 2,048 Low, each map half. | poe2 | rendering/10-global-illumination.md; 06-quality-settings.md; 12-post.md | – | same: rendering_differences.md 5-D22 (s 16 at 1080); 06-quality-settings.md (4096 / 2048); area-keys.csv (50, 0) |
| Known gaps | PoE2's costs in milliseconds are in no file; ours are measured on our frame. | poe2 | rendering.md | – | missing (no Reference/PoE2 page states it) |
| Known gaps | No Rest for the Wicked's day-to-night change is unseen (about 90 real minutes a day). | why | research notes | – | – |
| Known gaps | Unity 6.7 is not released; what the skill says about it is from beta documentation and one staff thread. | craft | skill | – | – |

## templates/area.env

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Whole file | A template holding every area key lighting writes, at its default. | craft | skill | – | – |
| Values | Defaults: sun colour 1 1 1, multiplier 1, phi 2.356194, theta 5.497787, cam_extra_z 1000, offsets −200/300; player light 1 1 0.7, intensity 1, penumbra 0.628319; exposure 0.99; wind 3.141593, 500. | poe2 | rendering/07-area-settings.md (tables/area-keys.csv) | – | same: area-keys.csv, every key checked |
| Values | Cube and GI defaults: env_brightness 1, direct_light_env_ratio 0, gi_additional_env_light 0.3, solid_specular_attenuation 0.3; thickness_angle 50, gi_multiplier 10; fog 0.5 grey, alpha 0.5, layers 8, 30, 40, 1000, 0; clouds 0.5, 0.9, 800. | poe2 | rendering/07-area-settings.md (tables/area-keys.csv) | – | same: area-keys.csv |
| post_processing.hdr_bloom_intensity | The template writes hdr_bloom_intensity 1. | poe2 | rendering/12-post.md §12.8 | – | differs: area-keys.csv and 12-post.md: the slot is registered and loaded, but no code reads it (bloom intensity is exposure × 0.3 × bloom_strength) |

## templates/area_env.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | A zone's lighting is its area file plus its objects' Lights blocks; the older lighting_rig.json format is retired. | rule | lighting rules page; LT16 | data check | same: Docs/ArtStandards.md LT16; rendering_design/04-area-lights-shadows.md §4.6 |
| Format | JSON with PoE2's sections, keys and units (1 unit = 1 cm, radians, linear colour), read by AreaFileReader. | rule | lighting rules page; LT13 | data check | same: rendering_design/04-area-lights-shadows.md |
| Format | The client's rule: only registered keys are read; a key left out runs its registration default (gi_multiplier 10, gi_additional_env_light 0.3, clouds_intensity 0.9). | poe2 | rendering/07-area-settings.md §7.1 | – | same: 07-area-settings.md §7.1; area-keys.csv |
| Format | Delete what the zone doesn't change, so the file says only what differs, as PoE2's do. | craft | skill | – | – |
| Where it lives | A zone's file goes under Assets/Game/Art/Areas/<zone>/ (AreaFileImporter, .env), its cubes in Cubemaps/ in Git LFS; no zone has one yet. | rule | lighting rules page | data check | same: rendering_design/05-gi-fog.md (Assets/Game/Art/Areas/<zone>/) |
| Where it lives | Regions and markers blend areas by PoE2's rule (AreaBlender, AreaRegion, AreaMixer, EnvironmentMarker); EnvironmentSettings applies the result. | rule | lighting rules page; LT13 | data check | same: Docs/ArtStandards.md LT13; rendering_design/04-area-lights-shadows.md |
| Where it lives | Example: Docs/Studio/tech/examples/poe2_lights_example.env and Assets/Scenes/Tech/PoE2LightsExample.unity. | craft | skill | – | – |
| Whose section | The file and every template section are lighting's; the water section and ground_scale, ground_scroll_* are environment art's values in the same file. | process | drop | – | – |
| Whose section | roof_fade_circle_up −10 is a switch, not a radius; the area keys never write the wind target. | poe2 | rendering/16-fades-and-outlines.md; 17-effects-in-the-frame.md | – | same: rendering-ledger R-472; rendering_design/08-fades-outlines-effects.md |
| Never copy | Never copy a dead key: the whole fog section, player_light.shadows_enabled, bloom_cutoff, bloom_intensity, ambient_occlusion_power, indirect_light_area, indirect_light_rampup, player_environment_ao2, water.wind_*. | poe2 | rendering/07-area-settings.md §7.6 | – | same: 07-area-settings.md; rendering-ledger R-072 |
| Never copy | water_specular_attenuation is listed as a dead key. | poe2 | rendering/07-area-settings.md §7.2 | – | differs: area-keys.csv and 07-area-settings.md: it is registered (packed into cube_brightness.z), only no shader reads it |
| Never copy | Never copy a texture or cube map of PoE2's: a zone's cubes are baked by CubemapBake, its grade LUT made by us. | rule | lighting rules page | data check | same: Docs/Direction.md; rendering_differences.md 3-D12 (our own 16³ LUTs) |
| Table: directional_light | The zone's one sun or moon: colour × multiplier (off at ≤ 1e-5); x east, y north, z down; travel (−cos θ sin φ, −sin θ sin φ, −cos φ); φ π straight down. | poe2 | rendering/09-shadows.md §9.4; 07-area-settings.md | – | same: 09-shadows.md §9.4 step 6; area-keys.csv (exists above 1e-5) |
| Table: player_light | The player's light: colour and intensity × 0.5, 800 units of median radius at the stat's base. | poe2 | rendering/08-lights.md §8.3 | – | same: 08-lights.md §8.3 |
| Table: environment_mapping | One diffuse and one specular cube (empty: black, the switch off) and the cube keys. | poe2 | rendering/07-area-settings.md §7.5 | – | same: rendering_design/04-area-lights-shadows.md (empty: black_cube.dds) |
| Table: camera | exposure (× max(1, e)); the planes stay the game's (0.75 m, 30 m). | rule | lighting rules page | data check | differs: rendering_design/01-frame.md TheCameraTakesTheAreaPlanes: an area's near_plane and far_plane set the camera (absent keys give 0.75 m and 30 m); templates/lighting_spec.md also lets a zone set them |
| Table: post | Bloom has no threshold; the zone's grade is a 16³ lookup. | poe2 | rendering/12-post.md | – | same: 12-post.md |
| Table: rules column | Each section names the skill rules that govern it (RG1-RG4, RG13, RG17, GI2, GI3, GI13, GI15, AT4, RG18, GR4-GR8, RG2). | craft | skill | – | – |

## templates/bands.json

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| _about | A zone's value plan as numbers for measure.py --bands; a key that is absent is not checked. | craft | skill | – | – |
| status | The bands are uncalibrated starting values from the director's PoE2 target stills; his pick of a value plan confirms or moves them. | rule | lighting rules page; LT15 | judged | same: Docs/ArtStandards.md LT15 |
| frame_p50, floor_p50 | Interior: frame median 3.5-6.0 points; floor median 8.0-18.0. | rule | data: bands.json per zone (lighting rules page for the kind's starting band) | measured | missing (no game page or game data holds the interior bands; Docs/ArtStandards.md §3 keeps numbers in the skill) |
| floor_minus_edge_min | Interior: floor median at least 6.0 points above the edge median. | rule | data: bands.json per zone | measured | differs: Docs/ArtStandards.md §2 EA3: floor p50 at least 10% above edge p50 (a ratio, not 6 points) |
| near_black_floor_max, over_90_max | Interior: at most 0.05 of the floor near black; at most 0.01 of the frame over 90. | rule | data: bands.json per zone | measured | missing |
| player, figure, monster | Player stands off at least 20.0 (13.0 on the thumbnail); a figure 15.0; a monster's lit ground at least 8.0. | rule | data: bands.json per zone | measured | missing |
| telegraph | Telegraph stands off at least 15.0, over texture 2.5, colour difference ΔE at least 20.0 (12.0 under CVD). | rule | data: bands.json per zone | measured | missing |
| beacon, decor | Beacon value gap and chroma gap at least 15.0; decoration's share of the top at most 0.5. | rule | data: bands.json per zone | measured | missing |

## templates/capture_sheet.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Header | A capture sheet records scene, build, seeds, 1920×1080 PNG HUD off, display setting, and each frame's bundle, screenspace_effects and its resolution. | craft | skill | – | – |
| §1 capture points | Points at the dressed captures' game-camera positions: entry, fight area, deepest shadow, passage, grey, reach (each warm lamp alone), hook, walk every 0.5 s, overview per seed. | craft | skill | – | – |
| §2 the set | Per point: Low, Default, Default GI-off, Low without fight, Low without post, target; each with grey, two-value, thumb and three colour-vision views. | craft | skill | – | – |
| §2 bundles | Every bundle's frame is the same scene with that bundle's options; nothing in the zone's files differs by bundle; the zone's lights keep their shadows on Low. | rule | lighting rules page; LT1 | data check | same: Docs/ArtStandards.md LT1 and §3 ("a zone's lights keep their shadows on Low") |
| §3 regions | Floor and edge regions come from the layout's walk rectangles for the seed, not where the light falls; monster_rows say how each box is read. | craft | skill | – | – |
| §4 what was run | The measure.py, glance.py commands, with the scripts folder at .claude/skills/arpg-lighting/scripts/. | craft | skill | – | – |
| §5 files a judge reads | The judge reads captures and validation files, the targets §1 and §5, the target image and the previous verdict; never the self-score or the image prompts. | process | drop | – | – |

## templates/glance_reference.json

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| _about | Of PoE2's monsters inside the player's light (director's stills of 14 Nov 2026), on 320-px greyscale thumbnails, two readers: of 27, every reader found 13, at least one 21. | why | LH2 (the glance-count standard) | – | – |
| _about | Made with glance.py's brief, width 320, margin 0.25 and two readers: change any of them and make it again. | craft | skill | – | – |

## templates/light_objects.json

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| _about | A zone's light-only objects (version 2) hang on named features: room, point (group 8, 3, 10), sector, boss, transition; never a seed's position. | rule | lighting rules page | data check | missing (Docs/ArtStandards.md LT16 doesn't say where they hang; the Culverts test's light_objects.md describes FeatureLights) |
| _about | cell is in subtile cells (23 a tile, 10.87 cm); a room's frame is W × 23 by H × 23; angle is radians from +x towards +y. | poe2 | zone-generation.md | – | same: zone-generation.md (a tile is 250 units, 23 subtile cells) |
| _about | Point groups: 8 for default, entranceN, checkpointN, telepad; 3 for a locator such as ARPG/Landmark. | poe2 | zone-generation-design/a2-formats.md | – | same: zone-generation-design/a2-formats.md |
| _about | A light that belongs to a room or kit piece is better one of its own objects (.armobj or .tmd, environment art's files); a checkpoint's is its object's block. | craft | skill | – | – |

## templates/lighting_spec.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Where the spec and the area file, blocks and light_objects.json differ, the files are what the game reads and the spec is wrong. | process | drop | – | – |
| §1 sections | The spec records the key, cubes, GI, player light, camera, roof fade and wind, and which lights ask for a map and why. | craft | skill | – | – |
| §1 GI | gi_env_occlusion above 0 lets the sky reach the cascades; at 1 the flat cube diffuse is gone on the Low bundle too. | poe2 | rendering/10-global-illumination.md §10.3 | – | same: area-keys.csv (the diffuse cube multiplied down by gi_env_occlusion) |
| §1 camera | near_plane and far_plane default to 75 and 3,000 units; nothing farther than the far plane draws. | poe2 | rendering.md §1.2; tables/area-keys.csv | – | same: area-keys.csv (75, 3000) |
| §1 shadow maps | The pick keeps four a frame: the sun, then point lights, then spots, each by score round the camera's eye, on both bundles; maps 2,048 / 1,024. | poe2 | rendering/09-shadows.md §9.3 | – | same: 09-shadows.md §9.3 |
| §2-§5 | Tables for blocks (mount, colour, radius, cutoff, style, shadow flag, usage_frequency, emissive, ladder step), light-only objects, the way on, fog. | craft | skill | – | – |
| §6 area layers | A region is laid by the generator's pass 23: a record, a sector's EnvironmentSector, a zone=N room, a graph's EnvironmentOverride; or a marker. | poe2 | zone-generation/01-pipeline.md | – | same: zone-generation/01-pipeline.md (pass 23, environment overrides) |
| §6 post | hdr_bloom_cutoff stays 0: bloom has no threshold; the vignette is PoE2's fixed one, no key. | rule | lighting rules page | data check | same: rendering_design/03-device-options-post.md (GR7, GR9) |
| §7-§10 | Budget use at the worst point, the Low bundle's look, measurements against bands, the capture set. | craft | skill | – | – |
| §11 departures | Departures from ArtStandards §3 or the skill's rules, each with its reason; known issues; the target image. | process | drop | – | – |
| §12 revision log | A log of round, date, change, measurement moved, self-score. | craft | skill | – | – |

## templates/object.lights.json

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Whole file | An example Lights block: a flickering point light on LightSocket_flame (colour 1.4 1.1 0.5, radius 350, style 1) and a shadowed down spot (radius 1400, umbra 0.4363). | craft | skill | – | – |
| Format | A block is a list of lights with keys, named states (default_state) and animations whose LightStateEventType events switch states between time and end_time. | poe2 | rendering/08-lights.md §8.4 | – | same: 08-lights.md §8.4 |
| Values | radius 350 and style_speed 6 are PoE2's median values. | poe2 | rendering/08-lights.md §8.4 | – | same: 08-lights.md §8.4 (radius 0 / 350 / 5,314; style_speed median 6) |

## templates/review_checklist.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Run with gameplay live, at the game camera, Low first then Default, each from a fresh start; evidence is a file; a step not run is NOT ASSESSED, never a pass. | craft | skill | – | – |
| Steps 1-3 | Player and monsters found in greyscale (M5, M14); walkable area one light shape (M2, M8); way on and fight read in the thumbnail. | craft | skill | – | – |
| Steps 4-7 | Telegraph on darkest, lightest, wettest floor in each vision (M6); player in deepest shadow; ranged monster 5.5 m up-screen and top edge in fog; item on darkest ground. | craft | skill | – | – |
| Steps 8-12 | Exit brightest non-combat (M9); no decoration outranks gameplay (M7); every effect at once (M4, M5); black point (M3); bundles against each other. | craft | skill | – | – |
| Step 13 (RG10) | No style string that strobes, nothing that pops, on the fixed walk. | rule | lighting rules page | measured | missing (Docs/ArtStandards.md §3 has no flicker rule) |
| Step 14 (GR11) | Steps 1 and 4 again at the dimmest display setting the captures are judged at. | rule | lighting rules page | measured | missing (Docs/ArtStandards.md §3 has no display-setting rule) |
| Also every round | Each warm kind's reach against the ladder; every opening's pool clear of tall blockers; every needed light tiled or dynamic and lighting a drawn surface. | craft | skill | – | – |
| Also every round | The hovered or locked object's outline is PoE2's, its colour × 20, drawn in buckets 29 and 30. | poe2 | rendering/16-fades-and-outlines.md | – | same: 16-fades-and-outlines.md (× 20); rendering_design/08 (buckets 29, 30) |
| Result | Steps failed with fix, departures with argument, a self-score by category that a judge doesn't get. | process | drop | – | – |

## templates/targets.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Targets are written at greybox before any art; they inform layout and art and never change them; every number is a target, not a result. | craft | skill | – | – |
| §1-§3 | Mood line shared with audio; place in the act (neighbours, value arc, key device, what the set piece saves); light references and PoE2 zones followed. | craft | skill | – | – |
| §4 key | The key's colour, multiplier, softness, clouds, direction in phi and theta with why, the comparison sheet, the director's call where options differ. | craft | skill | – | – |
| §4 key, axes | PoE2's axes: x east, y north, z down; the light travels along (−cos θ sin φ, −sin θ sin φ, −cos φ); φ π is straight down. | poe2 | rendering/09-shadows.md §9.4 | – | same: 09-shadows.md §9.4 step 6 |
| §4 key, example | The camera looks north-east (yaw 45°), so a key shining at the camera from the north-east at 65° up is φ 2.7053, θ 0.7854. | craft | skill | – | – |
| §5 value plan | Bands in points from the kind's starting bands; each marked uncalibrated until the director's pick confirms it; then a greyscale strip and bands.json. | craft | skill | – | – |
| §6 sources | Per space, the motivated sources and where; each line a need of the layout or the kit; each kind with its ladder step and the PoE2 lamps it follows. | craft | skill | – | – |
| §7 way on | The reserved beacon hue; which lights are level design's cues. | craft | skill | – | – |
| §8 palette | Hues kept for telegraphs, blood, loot and beacons (EA3). | rule | lighting rules page; LT5 | judged | same: Docs/ArtStandards.md §2 EA3 (saturated red only for blood and telegraphs); LT5 (beacon hue) |
| §9 atmosphere | The fog draws on both bundles and every light lights it, so Low gets the same. | rule | lighting rules page; LT12 | data check | same: Docs/ArtStandards.md LT12 |
| §10 what must read where | Stand-ins and hard spots per fight area; water's look is the water section, environment art's numbers. | craft | skill | – | – |
| §11 budget | Low's light_quality is 0, so usage_frequency above 0 drops on Low; only light_quality and map size (2,048 Default, 1,024 Low) differ by bundle. | rule | lighting rules page | data check | same: Docs/ArtStandards.md §3 (D-798 "1a", "1e"); 06-quality-settings.md (Steam Deck block) |
| §12 colour keys | One key per beat as paint-overs with mood-over-greybox, each beside its greyscale; intent, never decided looks. | craft | skill | – | – |
| §13 questions | Questions for the director, level design, environment art and technical art, each with what it holds up. | process | drop | – | – |

