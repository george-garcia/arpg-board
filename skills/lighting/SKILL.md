---
name: lighting
description: Lighting for the dark, gritty PoE2-style ARPG under a fixed game camera: a zone's targets (mood, value plan, the key's direction), its area file in PoE2's keys and its objects' Lights blocks, fog, post and grade, GI, the light budget, readability of the player, monsters, telegraphs and the way on, and measuring captures against bands. Use when setting targets for, lighting or judging a zone.
---

# Lighting

Lighting decides where the light is and where it isn't, so that a zone is **dark, gritty and frightening, and the
player still reads the fight**: the hero, what is attacking, the telegraph, the way on. Path of Exile 2 is the model
for the look and the techniques; Diablo IV and other top-down games are second. The game is a PoE2-style 3D action
RPG in Unity 6 (URP 17.6, Forward+, patched to draw PoE2's frame), and its lights, shadows, GI, fog and post are
PoE2's own, read from the client and rebuilt on URP. Every rule says where it comes from and how to check it.

## What the craft covers

- A zone's **lighting targets**, written while the zone is a greybox: mood, the value plan and its bands, the key's
  direction, the palette, the light sources the layout and the kit should allow.
- The zone's **lighting as data**: the area file in PoE2's `.env` keys (the sun, the player's light, the cubes and
  GI keys, fog, clouds, exposure, bloom and grade, roof-fade radii and wind), the values of its objects' `Lights`
  blocks, and light-only objects hung on the layout's named features.
- **Fog and atmosphere, post and grade,** the black point.
- **Readability** of the player, monsters, telegraphs and the way on, in a fight, on both display bundles.
- **Spending the light budget:** the gather of 256 point lights and 31 dynamic, the four shadow maps a frame.
- **Measuring** captures against the zone's bands, and **judging** a lit zone.
- What the light needs from a layout and from a dressed zone (`references/review.md` §3).

It does not cover geometry and materials (environment art's decisions), walk rectangles, sockets, the graph or where
a cue goes (level design's), or shaders, renderer features, pipeline settings, the display options and their two
bundles' values and the gather's limits (technical art's). What lighting needs from them it states as a need with
its measurement; it never makes the change itself. How dark a zone is, the key's direction where the options differ
in look, a target image, time of day and weather, and anything project-wide in the look are the **director's
calls**: lighting brings knowledge, options, captures and numbers. The full split is in `references/scope.md`.

Images this craft makes (colour keys, a target image) are made with the image generation skill, which this role is
given alongside this one.

Game facts live in the game repository's pages, and this skill points at them: the game's lighting rules in summary
in `Docs/ArtStandards.md` §3 (LT1–LT18; their full text and checks are here), PoE2's rendering as read from the
client in `Docs/Reference/PoE2/rendering.md` and its parts, our rendering's design in
`Docs/Studio/tech/rendering_design.md`, the research in `Docs/Studio/research/lighting/`. Rule ids such as RD3,
RG7, GI12, AT4, GR6, LB2, TB5, PM27, PR3, M5 and LH9 are this skill's own labels; each is defined in the reference
named in the table at the end.

## Core principles

Two things hold for every zone, whatever the look:

- **It reads on the Low bundle, which is global illumination off** (`screenspace_effects` 1). PoE2's GI is a player
  option (the Default bundle) and an addition to a zone that already works; the fog and the four shadow maps run on
  both bundles.
- **Nothing direction-dependent rides on a tile.** Tiles are rotated and mirrored and zones are generated at
  runtime: the key's direction is the zone's, and a tile carries only lights that survive rotation (RG2).

The rules most often forgotten, one line each (details in the references):

- **Gameplay owns the brightest and most saturated pixels:** telegraphs, then characters, then the way on, then
  loot. Decoration never outranks them (RD1).
- **The floor is one band, lighter than its edges, and darkness lives off the floor** (RD3, RD4).
- **Dark is pools with visible sources, not a dim wash** (RD6, RD7).
- **The way on is the brightest thing that isn't combat** (RD9). Level design places a lit cue; lighting builds it
  and may not outshine it (RD10).
- **Characters separate from the floor by the zone's own light and shadow, never by a light of their own, checked
  from the game camera, in the deepest shadow and at the top of the screen** (RD11, RD12). **A monster the light doesn't reach may be hard to see:** a zone is never brightened so
  that far monsters read, and a monster's own glow is its identity, not its light.
- **The same information on both bundles** (RD19), and **the zone reads with GI off** (the Low bundle; RD20).
- **Judged in play, in greyscale, with a fight running, never from a beauty shot** (RD21).
- **Change light before detail** (RD22).
- **The player carries a light, and a dark zone is lit against it at its base value** (RG17). It has no shadow map
  on either bundle: its shadow is PoE2's screen-space march (LB2a).
- **A warning of an imminent hit reads by value and shape; a lingering hazard may read by colour** (RD14).
- **A point light's `radius` is its median radius; its colour sets its reach** (PoE2's falloff, cutoff
  M √(2 Σ|colour|): RG7). **An emissive lights nothing without a light** (RG8).
- **Every light is an object's `Lights` block or the player's** (RG6); **effect lights never cast shadows** (RG15).
- **Fog lowers contrast behind characters, never on them** (AT1); it is the area's screen-space fog, on both
  bundles (AT4).
- **Post goes on last; the black point is measured after every grade change** (GR1, GR6).
- **Read the gather's report:** 256 point lights, 31 dynamic, `usage_frequency` against `light_quality` (LB1);
  **four shadow maps a frame**, by type then score (LB2).
- **Measure, don't only describe** (`metrics.md`). A number a judge needs must be in a file.
- **A map's main light is the sun, the moon or the player.** Small flames and lamps are marks that light their foot
  at PoE2's share of the player's light; points of interest are bright themselves (the ladder, RG5a).
- **Numbers are starting values.** Every value band is uncalibrated until measured from the director's "right
  darkness" PoE2 stills and confirmed or moved by his pick of a value plan (`metrics.md` §2).

## How to approach a piece of work

Full steps and checks: `references/workflow.md`. In short:

1. **Look PoE2 up first.** The reference zone that fits (`reference-zones.md`), its area file's own numbers (they
   may be copied as content, its textures never), how GGG does the thing (`poe2-model.md`). Read the client before
   measuring a still.
2. **Targets, while the zone is a greybox** (PR1): the mood line and the zone's place on its act's arc, the key
   tried at four or more directions and two heights with the stand-ins, the value plan and its `bands.json`, the
   sources each space should allow, the way on, palette, atmosphere, colour keys.
3. **Read the layout and the dressed zone** for what the light will need (PR2; `review.md` §3): somewhere for a
   motivated source in every fight area, the key against the tall masses, mounts on props, a floor the value band
   can be lit on.
4. **Light the dressed zone in order** (PR3): look at it unlit and lock exposure; the cubes' own lift; the key;
   practicals on the Low bundle; the player's light and the ambient; fog; post; grade; which lights ask for a
   shadow map; the Low and Default capture sets; the rotation check; write it down. Each step has a check before
   the next begins. Fix light before detail, one thing at a time (PR5).
5. **Measure every capture** against the zone's bands (`metrics.md`), run the readability checklist with a fight
   running on Low first and then Default (`templates/review_checklist.md`), and score the zone yourself on the
   rubric before anyone else does.

A zone's lighting is data, never lights placed by hand in a generated scene. Start from `templates/targets.md`,
`templates/bands.json`, `templates/lighting_spec.md`, `templates/area.env` (explained in `templates/area_env.md`),
`templates/object.lights.json`, `templates/light_objects.json`, `templates/capture_sheet.md` and
`templates/review_checklist.md`; `templates/glance_reference.json` is the glance count's PoE2 reference.

Everything is judged at the game camera, PoE2's: yaw 45°, 48.71° above the ground, 30° field of view, 21.4 m
(`metrics.md` §1). Look calls and GPU numbers are judged on Windows players.

## How to judge the result

A lit zone is good when:

- the readability checklist passes on the Low bundle and on the Default bundle, with a fight running;
- every measurement is inside the zone's bands, or the departure is written down and argued;
- every hard check LH1–LH11 passes (`references/review.md` §2): the player and monsters stand off the ground, the
  telegraph reads in every vision, the floor sits above its edges, the bundles agree, the GI-off set passes on its
  own, the walk is unchanged, the gather drops nothing the zone needs, one lit tile reads the same in all eight
  orientations, the black point is where the value plan says, and every number is in a file;
- a judge working only from the captures and the numbers scores it 8 or more out of 10 on the rubric in
  `references/review.md` §1, with no line `NOT ASSESSED`.

Any failed hard check caps the score at 6. Score what the captures and numbers show, never the reasoning.

## The measuring scripts

The capture measurements, the glance count, the preview views and the PoE2 readers are scripts in the game
repository at `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/` (to be moved into the game repo's Tools/), run with `python3 -I`. `references/sources.md`
("Tools the craft uses") lists each with what it does; `references/metrics.md` says how each measurement is taken.

## Which reference to read for what

| For | Read |
|---|---|
| What lighting decides, what it leaves to other crafts, the director's calls, what is and isn't a source | `references/scope.md` |
| The order of work, its inputs, what a finished lighting consists of (PR rules) | `references/workflow.md` |
| The camera, the measurements M1–M14, the value bands by kind of zone, how captures are taken, the review rig | `references/metrics.md` |
| How GGG lights PoE2 (PM rules) | `references/poe2-model.md` |
| Shipped zones broken down and measured, each beside its area file | `references/reference-zones.md` |
| The key, practical lights and the ladder, light-only objects, which lights cast shadows, the player's light, clouds (RG rules) | `references/rig.md` |
| What the light must let the player read; the stand-ins; the checklist (RD rules) | `references/readability.md` |
| The zone's fog (AT rules) | `references/atmosphere.md` |
| Exposure, bloom, the grade, the black point, HDR and calibration (GR rules) | `references/grade.md` |
| Indirect light on each bundle, designing for GI off, PoE2's GI (GI rules) | `references/gi.md` |
| What lighting may spend, how it is counted, what fails technical art's check (LB rules) | `references/budget.md` |
| A Unity setting, a debug view, whose setting it is, what Unity 6.7 changes (TB rules) | `references/toolbox.md` |
| The rubric, the hard checks LH1–LH11, what to look for in a layout and a dressed zone, comparing two builds | `references/review.md` |
| The evidence behind each of the game's lighting rules LT1–LT18 | `references/rules-evidence.md` |
| Where the rules come from | `references/sources.md` |
