# The light budget: what lighting may spend, how it is counted, what fails the check

Each line's number is technical art's decision, because a line is a cost and its technical check measures it. Lighting
spends the line, may spend less in a zone on its own, and argues for raising one only with a measured reason (LB7). The
numbers live in technical art's `budgets.md` §1 and §2 and `quality-tiers.md` (the display options and their two
bundles). The table below is a reading copy; where it and those files differ, those files win.

There are no quality tiers. The game has two bundles of display options, **Default** (PoE2's PC defaults) and **Low**
(PoE2's Steam Deck block with Water Detail Low), and every switch reads the option that gates it, never a bundle's name
(technical art's `quality-tiers.md` §1). For lighting the two differ in one thing: GI runs at `screenspace_effects` 2
(Default) and not at 1 (Low), which runs everything else (the Shimmer, wetness, the screen-space shadows, the fog). "GI
off" means `screenspace_effects` below 2, the Low bundle. Lights and shadows are the same on both, except that
`light_quality` drops a light whose `usage_frequency` is above it (2 on Default, 0 on Low).

## The lines, per frame

| Line | Default | Low | Where it comes from |
|---|---|---|---|
| Tiled point lights (a point light with no shadow flag) | 256 less the dynamic lights, in the order they came | the same | `LightGather` (PoE2's gather, 0x1411a7a30, 0x1411a7c50; technical art's `lights.md` §4); `budgets.md` §2. URP holds one buffer of 256, so the dynamic list is counted first. The harness's `tiled_lights` |
| Dynamic lights (spots and shadow-flagged point lights) | 31 | the same | the same; `LightGather.DynamicCount` |
| Lights the option drops | `usage_frequency` above 2 | `usage_frequency` above 0 | `light_quality`, 2 on Default and 0 on Low (0x1411a9c5d; `quality-tiers.md` §1) |
| Shadow maps | 4 a frame, the sun's among them, each S / 2: 2,048 of a 4,096 atlas | 4, each 1,024 of a 2,048 atlas | `shadow_type` High and Low; PoE2's pick by type (sun, point, spot) then score round the camera's eye, no hysteresis, no fade (technical art's `lighting-support.md` L4; `budgets.md` §2). A spot is 1 map, a profile-42 point light 1 (one downward spot of 179°) |
| The player's light | no map: PoE2's screen-space march on channel 0 | the same | as PoE2; `quality-tiers.md` Q10 |
| Marched lights (the screen-space shadows) | every tiled point light over 50 units of radius, at most 64 a channel | the same | `ScreenSpaceShadowsFeature` at `screenspace_effects` 1 and 2 (`lights.md` §7b). The harness's `marched_lights` |
| Shadow casters in view | 700, plus 1 per monster | the same | `budgets.md` §2 |

There is **no cap per screen, no priority and no fade** (PoE2 has none, and the game takes PoE2's way). What a screen of
lights costs is judged by the frame's milliseconds, never by a count (`budgets.md` §2).

GPU lines a lit frame touches (`budgets.md` §1, Low at min spec; §1a, Default at the recommended GPU): the sun's map 1.2
ms (1.5 worst); the other maps 0.3 (1.0 worst); the screen-space shadows at most 1.0 (measured 26 Nov 2026: +0.24 ms in
the juiced pack on the RTX 5070 Ti, 0.71 at the recommended GPU); the fog at most 1.0 on each bundle (measured +0.07 on
Low, 0.34 at min spec, and +0.16 on Default, 0.47 at the recommended GPU); post 1.2; GI on Default only, at most 3.0
with a target of 2.0. The local maps' and the frame's costs under PoE2's pick are NOT ASSESSED until the whole frame is
measured again under it.

## Rules

**LB1. Count lights per frame, from the gather.** Every line is per frame of the game camera's view. A rig is specified
with its worst capture point named and its counts there, per bundle (our own reasoning, not a rule read from PoE2: the
lines are per view, so lights are counted per frame of that view, not per zone).
*Check:* the zone's validation file `light_counts.md` has, for each capture point and bundle, the tiled, dynamic and
marched lights and the shadowed lights and their maps, read from the scene's `LightGather.WriteReport()` (a line a
light: tiled, dynamic, or why it is off) and the harness's `tiled_lights`, `marched_lights`, `shadowed_lights` and
`shadow_maps` rows (technical art's `profiling.md` §2).

**LB2. Shadowed lights are counted in maps: four a frame, the sun's first** (read from the client 0.5.5.10, the pick at
0x1411a8022-0x1411a8287; `Docs/Reference/PoE2/rendering/09-shadows.md` §9.3). A spot asks with `casts_shadow`, a point
light with `profile` 42; of those in view and the sun while it casts, the first four by type (sun, point, spot) then
score at the camera's eye keep their map that frame, and every other has none, the same frame and on both bundles. A
fifth flagged light near the eye takes a map from a farther one with no fade. A shadowed light also spends the
shadow-caster and triangle lines, because everything in its frustum is drawn again.
*Check:* the lighting spec §7 (`templates/lighting_spec.md`) lists the flagged lights per space and, at each capture
point, which keep a map (`LightGather`'s `ShadowedCount`, `ArpgLight.Picked`); the technical check's shadow-caster and
triangle counters at the worst point.

**LB2a. The player's light has no shadow map, on either bundle: its shadow is PoE2's screen-space march** (the
director's decision, taking PoE2's way; in the client 0.5.5.10 the light has no shadow flag, 0x1411ad2d2-ef; technical
art's `quality-tiers.md` Q10). The march shadows it on channel 0 with its `dist_threshold` of 130 units, at
`screenspace_effects` 1 and 2. It spends none of the four maps. This replaces an earlier rule that it cast a map on
every tier, and the downward spot Low used for it (`PlayerLightTiers`, retired). That shadow's findings (the fade band,
the bias, the map size) were about URP's map and lose their subject. One reading carries over as a row to re-check: in
the Waterlogged Culverts lighting test (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`) a pack monster in the
player's pool was told from the floor by its own cast shadow (round 3, batches `tune10`, `tune11`).
*Check:* the zone's `light_counts.md` shows the player's light marched and not mapped; a pack monster in the player's
pool reads against the band on both bundles (the reading the Culverts' test takes again under the march); technical
art's `PlayerLightShadowTests`.

**LB3. Light for the Low bundle first: the same lights and shadows, no GI.** An option changes settings, never assets
(technical art's `quality-tiers.md` Q1), so the rig is one rig on both bundles. Low draws every light and map Default
does, except a light whose `usage_frequency` is above 0, and it has no GI. The zone is lit to pass at
`screenspace_effects` below 2 first; Default then adds the GI and whatever lights carry a `usage_frequency` of 1 or 2,
which are given only to lights no read depends on.
*Check:* the Low capture set passes the readability checklist before the Default one is judged; no light a beacon, an
exit or a fight's read depends on has a `usage_frequency` above 0.

**LB4. Effect lights never cast shadows, and nothing takes a zone light's place but the lists' ends.** An effect's light
is its own `Lights` block in the same gather (technical art's `lighting-support.md` L1; `Docs/Engineering.md` §10), so
it competes for the 256 and the 31 in the order the lights came, and for nothing else. A fight that fills the lists
drops the lights handed in last.
*Check:* a juiced-pack capture on each bundle with every effect stand-in firing: the gather's report has every fixed
source in view tiled or dynamic, and none past 256 or past 31.

**LB5. A light the gather drops is a decision, written down.** The gather drops a light past 256 or 31, above
`light_quality`, black, or out of the game camera's view, and its report says which (technical art's `lights.md` §3).
Lighting checks that report: a light dropped past a list's end, or a light a read depends on dropped on Low by its
`usage_frequency`, is a gap in the rig, not the gather's problem.
*Check:* `LightGather.WriteReport()` at each capture point and seed: no "past 256" or "past 31"; RD9 and RD11 still pass
on Low where `usage_frequency` drops lights.

**LB6. Overlap is where the cost is.** In Forward+ a light costs roughly the pixels inside its range times one light
evaluation, and overlapping ranges add up per pixel (our own reasoning from how Forward+ shades, not measured). A point
light's range is its cutoff, M √(2 Σ|colour|) (technical art's `lights.md` §4), so its median radius and its colour set
its cost: trim the radius (`rig.md` RG7) before dropping a light.
*Check:* the Rendering Debugger's lighting-complexity view at the worst capture point; `toolbox.md` TB14.

**LB7. A line is raised only with a number.** The line is technical art's. Lighting states the need: the capture point,
the bundle, what the extra light or map does for play, and its measured cost (`Tools/perf/compare.py`).
*Check:* the acceptance test for the higher line is a harness run, not a look.

## What fails technical art's check

Technical art's check of a lit zone (its `technical-check.md` §1) fails on these numbers:

- A list over its end (256 tiled, 31 dynamic) or more than four maps, measured.
- The shadow, screen-space-shadow, fog, GI and post GPU lines over budget at the bundle's own hardware by more than 20%;
  the juiced pack under its frame-rate floor.
- GI running at `screenspace_effects` below 2.
- A feature that breaks on Low, or a bundle switch at run time that breaks anything.
- The black-point pair (technical art's `lighting-support.md` L6).

It never fails on how the zone looks. A failure names the number and the fix; the fix is made in the rig and the numbers
are measured again.
