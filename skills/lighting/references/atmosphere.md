# Atmosphere: the zone's fog

Atmosphere is not a light, but it changes how every light reads. A zone's atmosphere is **PoE2's screen-space fog**,
ported from the client's code (build 0.5.5.10): the area file's `screenspace_fog` keys and the weather attachment its
`area.player_environment_ao` names, drawn on both bundles and lit by every light (ours is technical art's `fog.md`; the
design is `Docs/Studio/tech/rendering_design/05-gi-fog.md`; the reading of the client is
`Docs/Reference/PoE2/rendering/11-fog-and-mist.md`, "the fog reference" below). Nothing public describes PoE2's fog: no
statement from GGG on how it renders fog or volumetric light was found
(`Docs/Studio/research/lighting/A_ggg_lighting.md` §2.5). The client's shaders and executable show how it works (below),
its area files show which keys an area sets (`Docs/Studio/research/lighting/H_poe2_area_settings.md` §2), and the
footage shows the result (`reference-zones.md`).

## Rules

**AT1. Fog serves separation first, mood second.** Dense at the outskirts and in the distance, thin in the play space.
It lowers contrast *behind* characters, never *on* them. This is practitioners' method: Vivian Yen's account of a
lighting pass at Ratloop Games Canada, and Adam Alexander, a lighting artist at Hardsuit Labs. Fog never hides the far
side of a fight area: a ranged monster 8 m up-screen stays readable (level design's `review.md` §3 holds the same line
for the dressed and lit zone). PoE2's own form of the rule is the clearing round the player: `ssf_disperse_radius` and
`ssf_feathering` thin the fog round the trailing ghost (AT4).
*Check:* M5 for a monster stand-in 8 m up-screen passes with the fog on (RD12); M2 with the fog on and with its
attachment hidden (the capture player's `-perf-hide <attachment>`; the capture players are Windows DirectX players, so
this is a Windows capture): the fog may narrow the floor-edge gap by less than the band allows.

**AT2. Retired.** URP's distance fog is off in every scene and builder (technical art's `fog.md` F1), as PoE2 has none:
no shader reads its fog macro and the area files' `fog` section is dead (the fog reference §11.1). The far ground is
seated by the zone's screen-space fog (AT4), whose march runs from the eye to the scene behind each pixel.

**AT3. The background is the camera's clear colour, not the fog's.** The camera background no longer takes a fog colour:
the game camera clears to the scene's zone colour (the scene builder's, `SceneBuilder.Lighting.cs`; PoE2's own clear
colour has not been read from the client). Where it shows, it is the zone's darkest large area of colour and sets how
black the unreachable looks. Most of the black round a play space is geometry, not background: in the Waterlogged
Culverts lighting test (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`) it was blocker tops about ten metres
from the lens, and lifting the background left the darkest capture's p5 at 0.0
(`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/round3_trims.md` §1). Find out what the dark area is
made of before choosing what lifts it (`rig.md` RG9).
*Check:* M1 on an edge region that shows only background: its value is the zone's planned black (`grade.md` GR6).

**AT4. The haze is the zone's screen-space fog: lit by every light, on both bundles** (read from the client 0.5.5.10:
the fog reference §11.2 to §11.4; ours is technical art's `fog.md` F1 to F4).
- **What sets it.** The area file's `screenspace_fog` keys, PoE2's units: `ssf_color` (linear), `ssf_color_alpha` (per
  unit, as PoE2's files write it; median 0.07), `ssf_layer_count` (at most 10), `ssf_thickness` (units),
  `ssf_turbulence` (units a second), `ssf_disperse_radius` (units) and `ssf_feathering` (the density taken away at the
  player: 0 none, 1 empty). They are values a fog material may pick up, not a fog of their own: the fog is the material
  on the full-screen quad of the weather attachment `area.player_environment_ao` names (start from
  `WA_ScreenspaceFogEnv_Template`; a zone's own values go in a Material Variant of a template, beside its area file:
  `fog.md` F3).
- **Two marches.** March C (`Game/Fog/Screenspace Fog`, bucket 20) stacks up to ten layers on the scene height map at
  mip 3, the player's feet where no map is bound, so it lies in the low ground and follows the floor. March A
  (`Game/Fog/Screenspace Fog Flat`, bucket 19) is a flat slab between two absolute heights in metres, cut into layers: a
  layer of mist low over a floor. Both draw at a quarter of the render size and are upsampled depth-aware.
- **Lit by every light.** Each layer takes the shadow-mapped lights (the sun and the pick's other three) integrated
  along it through their maps, so the key's shafts and shadows show in the fog; every tiled point light at the segment's
  start, unshadowed; the area's two cubes times the ambient's alpha; and an ambient colour. There is no air layer: no
  `lights_haze` list and no air rendering layer exist, and a lamp lights the fog wherever the fog is. In the Culverts'
  test one lamp lighting a dense haze filled a quarter of the frame with orange
  (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/look_calls.md`; measured on an earlier haze system
  that is gone, so it is a lead, not a measurement of this fog): keep the fog thin where lamps hang over the play space,
  by its density and the clearing, never by taking lights out of it.
- **Thinned round the player** at PoE2's `PlayerTrailingGhost`, an exponential lag of the player (`TrailingGhost`).
- **Blends with the area file.** The `ssf_` keys blend across regions like every key; the attachment does not
  cross-fade: it swaps where the other side's weight passes 0.5, as the client's does.
- **Wind.** The fog drifts with the area's wind (`wind_direction_angle`, `wind_intensity`: lighting's keys) and the burn
  map's (`WindParams`: technical art's `fog.md` F4).
*Check:* `FogFrameTests` and `FogAreaSettingsTests` (technical art's tests); a capture at native size on each bundle
shows no crawl in the fog (its dither is PoE2's 16-step Bayer, and nothing temporal averages it: TAA is gone); M5 inside
the clearing with the fog on.

**AT5. Retired.** The fog draws on both bundles, and PoE2's shafts are the fog's march through the shadowed lights, not
a pass of their own (no graph places PoE2's `LightShaft` node), so Low needs no shaft stand-in. A zone that reads and
holds its mood with the fog thin is AT7's check.

**AT6. Retired.** Shaft cards and mist sheets are gone, with `SG_NoiseMist` and `M_Mist_*`. Mist is the zone's fog
attachment, its values lighting's (AT4, AT8), or an effect's fog card, which is visual effects' to make; there is
nothing for environment art to author.

**AT7. Fog and particles go in last, and little.** They can't rescue a weak composition, and artists overdo them (Adam
Alexander's advice). Diablo IV lights its air with volumetrics that the lights really light (Blizzard's "Peeling Back
the Varnish: The Graphics of Diablo IV"); PoE2's fog is lit the same way on both bundles (AT4), which is the reason to
prefer the zone's fog over sprite dust.
*Check:* the rubric's "Bundles and restraint" row (`review.md`), scored by a judge working only from the captures and
the numbers; a capture with the attachment hidden must already score on mood.

**AT8. Mist lies low and stays under gameplay.** A layer of mist is march A low over the floor, or march C at a small
`ssf_thickness` (AT4). It may veil the ground, never a telegraph: a ground warning under mist is checked like one on a
wet floor.
*Check:* M6 with the telegraph stand-in under the zone's densest fog.

**AT9. Atmosphere carries the zone's weather and time as one fixed look.** One look per zone, with no day and night or
weather states: the director's ruling for the whole game (`Docs/ArtStandards.md` §3). Rain, fireflies and the like are
effects that ride on the look, not states of the area file. **Rain is spent sparingly, and it wets everything, the
characters too.** In PoE2's Act 5 only the first zone rains, at night, and its ground is wet throughout to match
(environment art's Act 5 study, `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md` §2.1). GGG says it has few
raining areas, and that rain needed "wet versions of all the monster textures": play-testing the area, "why does it look
so weird, why all the monsters look strange … it's because they were all dry" (Mark Roberts at ExileCon 2026, from a
machine transcript). Under one light a dry figure's highlights don't match the ground's. Characters' materials aren't
lighting's decision: a rain zone's targets name the need for wet characters, and it goes to technical art as a need with
an acceptance test that is a capture of a character standing on the zone's wet ground. The ground's wetness is the
frame's wetness target (`_ArpgWetnessTex`: technical art's `water.md`; `Docs/Studio/tech/rendering_design/06-water.md`),
never a float set for a mood.
*Check:* the targets §1 (`templates/targets.md`) states the time and weather; nothing in the area file switches by time.
In a rain zone, the targets §9 lists the need for wet characters, and the fight captures show the characters' highlights
beside the ground's.

## PoE2's fog, read from its client

Read whole from the client 0.5.5.10 (the fog reference); how ours is built is technical art's `fog.md`. Each line is a
reading of the client unless it says otherwise.

- **No distance, height or post fog.** No shader reads `ENABLE_FOG`; the area files' `fog` section (ten keys in 52
  files) is registered by nothing; the post chain has none (the fog reference §11.1).
- **An area's fog is a material on a full-screen quad**, carried by the weather attachment the area's
  `player_environment_ao` names, which follows the player and turns with the wind. The ray is always the eye to the
  opaque scene at that pixel; the quad only decides which pixels run (the fog reference §11.3).
- **March A** (`screenspacefogflat`, 111 materials, the most used): a slab between two world heights in N layers, its
  values the material's, the area's colour and clearing only when the material's "Use env settings" is on. **March C**
  (`screenspacefogenv` and four others): layers stacked from the terrain's height at the pixel, at most ten, wired to
  the area's three layer keys and colour; Act I's riverbank, crypt, clearfell, hunting ground, tomb and village road use
  the env wiring (the fog reference §11.3).
- **Light shafts are the fog's**, not a pass: march C integrates the shadow-mapped lights along each layer, so the sun's
  shafts and shadows show in it. The `LightShaft` node exists and no graph places it; the volumetric grid is effect
  smoke and does not run (the fog reference §11.5).
- **Fire thins fog,** to an opacity of 1/(1 + heat), and pushes it by the burn map's wind (technical art's reading of
  PoE2's renderer shaders, `Docs/Studio/research/technical-art/G_poe2_renderer_shaders.md` §6.3): ours through
  `WindParams` (`fog.md` F4). An effect's look, for visual effects and technical art; nothing in a zone's area file.
- **Post "fogs" are darkness.** The league ritual and Azmeri effects multiply the frame toward black by world masks
  rebuilt from depth (the same reading, §6.3). *For us*, by our own reasoning, not tested: an encounter's darkening,
  like PoE2's `_dark` looks (`poe2-model.md` PM29), is an override of the zone's area file (a region or a timed
  override: technical art's `lighting-support.md` L9), or a need stated to technical art for a masked darkening pass; it
  is not a change to the fog.

## What each bundle gets

| Tool | Low | Default |
|---|---|---|
| The zone's screen-space fog (march A or C on its attachment) | yes | yes |
| Distance fog, the volumetric haze, shaft cards, mist sheets | retired | retired |

The fog is drawn by PASS Downscaled, which no option switches. Cost: about 0.16 ms on the Default bundle and 0.07 on Low
for the template attachment (`fog.md` F6); a zone's own attachment is measured on its first area file. The bundles are
technical art's (`quality-tiers.md` §1).

## What a zone's atmosphere section holds (the lighting spec §5, `templates/lighting_spec.md`)

The area file's `screenspace_fog` keys, each with its reason (AT4); the attachment `area.player_environment_ao` names,
and its material values where they are the zone's own (march A's heights, colours and winds, or march C's ambient); the
clearing (`ssf_disperse_radius`, `ssf_feathering`) against the fight areas' sizes; the wind keys; and a capture pair
with the attachment shown and hidden, on each bundle.
