# <Zone>: lighting targets

Written while the zone is a greybox, before any art exists. It informs the layout and the art and never changes
them: what the light needs from either is stated in §6 and §13, and is theirs to decide. Every number is a target
for the lighting, not a result.

**Zone:** <name> · **Brief:** `00_brief.md` @ <commit> · **Layout read:** @ <commit>, seeds <n, n>
· **Value plan:** draft / picked by the director

## 1. Mood line
One sentence, shared with audio: what the place feels like. Then the story time, the weather, and what happened
here (from the zone's brief alone; what it doesn't settle is the director's to say).

## 2. Place in the act
The zone before and the zone after, and how this one differs from each by hue, wetness and level. Its step on the
act's value arc (darker or brighter than each, and why), and the key device it has that they don't
(`reference-zones.md` §4a). What this zone saves for its set piece: where its strongest contrast and colour go.

## 3. References
Two or three paintings or film frames for the *light*, not the content. The PoE2 or Diablo IV zones this one
follows, from `reference-zones.md`, with the pattern taken from each. The director's PoE2 stills that apply.

## 4. The key
- **What it is:** sun, moon, or the zone's one dominant source. Its colour and `multiplier`, and how soft its shadows
  are (`penumbra_radius`, `penumbra_dist`); clouds over it or not (the `clouds` section; an area that leaves it out
  draws clouds at `clouds_intensity` 0.9).
- **Direction:** the area file's `directional_light` `phi` and `theta`, in world radians (PoE2's axes: x east, y north,
  z down; the light travels along (−cos θ sin φ, −sin θ sin φ, −cos φ), so φ π is straight down), with why (`rig.md`
  RG3, RG4): what it does to the tall masses' shadows, to the faces the camera sees and to characters. The game camera
  looks north-east (yaw 45°), so a key shining at the camera from the north-east at 65° up is φ 2.7053, θ 0.7854.
- **Evidence:** the comparison sheet of candidate directions on two seeds, with M2, M5 and M8 for each.
- **The director's call, if the options differ in look:** the two or three candidates, side by side.

## 5. Value plan
The bands the lighting will be measured against, in points (0–100, `metrics.md` §1), from the zone kind's starting
bands (`metrics.md` §2). Mark each *uncalibrated* until the director's pick confirms it.

| Measure | Band | From |
|---|---|---|
| Frame median (M1) | | |
| Frame spread, p95 minus p50 (M1) | | |
| Frame ceiling with no effect on screen, p99 (M1) | | |
| Floor median (M1) | | |
| Floor above edge (M2) | | |
| Floor near-black share (M3) | | |
| Frame near-black share (M3) | | |
| Lowest value and p5 on the darkest capture (M3) | | |
| Floor chroma and hue (M1 colour columns) | | |
| Player stands off, full size and thumbnail (M5) | | |
| Monster stands off (M5) | | |
| Telegraph colour difference, each vision (M6) | | |
| Beacon above everything else that isn't combat, by value or by chroma (M9) | | |
| Share over 90 with the effect stand-in (M4) | | |

Then a greyscale strip of the plan (floor, edge, background, character, source, beacon, effect) and the plan's
`bands.json` (`templates/bands.json`).

## 6. Light sources the layout and the kit should allow
Per space on the route (entry, each fight area, junctions, the set piece, the boss arena, the exit): what motivated
sources would light it and where they could stand: openings, shafts, torches, fires, lamps, glowing things. Each
line states a need: of the layout (somewhere for it, level design's decision) or of the kit (a prop with a
`LightSocket_` mount for its `Lights` block, environment art's decision); a light with no prop is a light-only
object, which lighting places itself (`templates/light_objects.json`). Name the kinds of source this zone uses,
each with its step on the ladder and the PoE2 lamps of its kind it follows (`rig.md` RG5a).

## 7. The way on
What lights the way on from each space's entry, the objective, each checkpoint and each side reward. The reserved
beacon hue. Which of these are level design's cues (`rig.md` RG11; RD10).

## 8. Palette
Dominant, secondary and accent hues of the light. The hues kept for telegraphs, blood, loot and beacons
(`Docs/ArtStandards.md` §2 EA3; the art bible's value band and palette when it exists).

## 9. Atmosphere
The area's screen-space fog (`atmosphere.md`): where it is thick and where thin (its `screenspace_fog` keys, and the
regions that change them), how it clears round the player (`ssf_disperse_radius`, `ssf_feathering`), the weather
attachment `area.player_environment_ao` names, and a low layer of mist where the zone has one (the fog's march A). The
fog draws on both bundles and every light lights it, so Low gets the same.

## 10. What must read where
Each fight area and the arena: what stands in it for the check (the stand-ins, `readability.md`), the hard spots
(the deepest walkable shadow, a fire behind the walk, wet floor, water, 8 m up-screen), and the telegraph set to
test. Water's look is the area file's `water` section, environment art's numbers, not a material: say what light it
should catch.

## 11. Budget, by bundle
From the frame's gather (`budget.md`; technical art's `lights.md` §4): the point lights the busiest view should hold
against the 256 a frame and the spots and shadow-flagged lights against the 31; which lights take a `usage_frequency`
above 0 and so drop on the Low bundle (its `light_quality` is 0); which lights ask for a shadow map, knowing the pick
keeps four a frame on both bundles. Of the lights, only `light_quality` and the maps' size (2,048 on the Default
bundle, 1,024 on Low: `shadow_type`) differ by bundle.

## 12. Colour keys
One small key per beat (entry, travel, set piece, boss, exit), made as paint-overs on game-camera greybox captures
with the image generation skill's `mood-over-greybox` recipe, each with its greyscale beside it. They are intent,
never decided looks; a target image is fixed only when the dressed zone is being lit (`workflow.md` PR4).

## 13. Questions
For the director (look calls), level design, environment art and technical art, each with what it holds up and,
once answered, the answer.
