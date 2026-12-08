# The toolbox: URP 17.6, patched to draw PoE2's frame, from the lighting artist's seat

Unity 6000.6.5f1, URP 17.6.0, Forward+. URP is embedded and patched so it draws PoE2's frame (`Tools/urp/README.md`
lists the patch's hunks by letter; the rendering design is `Docs/Studio/tech/rendering_design.md` and its parts; client
0.5.5.10). Where a hunk replaces URP's own behaviour the hunk wins, and the rule says so. The Unity names here were
first taken from Unity's manual and URP's source, and every name was then checked against the installed 17.6.0 packages
(`Docs/Studio/research/lighting/F_video_notes.md`, appendix "URP 17.6 and the project, checked"). What the game's own
systems do is in technical art's `lights.md`, `fog.md`, `post-chain.md`, `quality-tiers.md`, `radiance-cascades.md` and
`lighting-support.md`. Unless a rule says otherwise, what it states was read from the package source, the PoE2 client or
a project file.

There are no quality tiers: two bundles of display options, **Default** and **Low**, and every switch reads its option
(technical art's `quality-tiers.md` §1). Nothing here depends on Unity 6.7 (TB16).

## Lights

**TB1. A zone's lights are its area's sun and its objects' `Lights` blocks** (technical art's `lights.md` §3; the
design's `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.3 F). A block light is `point_light` or
`spot_light`; `directional_limited` is read and not drawn. The sun is the area file's `directional_light` (`AreaSun`).
Area lights don't exist for a zone built at runtime. A light's strength is in its colour, linear and unbounded, and
there is no physical unit, so there is no lux to match against a reference: a light's level is what the area's exposure
and grade make of it. A block is written in PoE2's units: 1 unit = 1 cm, positions from the object or bone with z down
(`[0, 0, -125]` is 1.25 m up), radians.

**TB2. A block light's falloff is PoE2's** (read from the client 0.5.5.10, `renderer/lighting.ffx`; drawn by the URP
patch's hunk G; technical art's `lighting-support.md` L1). A point light: min(10, 0.2 k² W / (d k / M + 1)²), M its
median radius (the block's `radius`), k 100 on channel 1 (every object's light: a sharp core) and 7.07 on channel 0 (the
player's: a soft core). It reads about 0.2 of its colour at M, falls as 0.2 (M / d)² past it, never above 10 times its
colour near the source, and stops at its cutoff M √(2(|r| + |g| + |b|)), 2.45 M for white, which is its URP range. A
spot: linear in distance to its `radius` (its range) and linear across its cone, from `penumbra` (the inner half-angle)
to `umbra` (the outer). A light the game has not flagged (a scene-view light, an older scene's) keeps URP's 1/d² trimmed
at Range. `PoE2LightRenderTests` reads both back within 2 %.

**TB3. What a light costs, and which are drawn.** URP keeps one buffer of 256 lights. The scene's `LightGather` turns
on, each frame, at most 31 dynamic lights (spots and shadow-flagged points) and 256 less those tiled point lights, in
the order they came, and drops a light above `light_quality`, black or out of the game camera's view (technical art's
`lights.md` §4). No cap per screen, priority or fade: a light out of view is off. A light costs roughly the pixels
inside its range times one evaluation, and overlaps add up (our own reasoning from how Forward+ shades, not measured).
The camera's planes are 0.75 m and 30 m of view depth (the design's `Docs/Studio/tech/rendering_design/01-frame.md`):
they cull surfaces, not lights; the gather keeps a light while its range's bounds meet the view.

**TB4. No cookies: the sun has the cloud term and a tiled light its photometric profile**
(`Docs/Reference/PoE2/rendering/tables/lights-keys.csv` holds no cookie key; the design's `04-area-lights-shadows.md`
§4.2). The area's `clouds` section darkens the sun's shadow with PoE2's noise term, scrolled and cleared round the
player (`clouds_intensity` defaults to 0.9, so an area that leaves the section out draws clouds; the noise itself is
ours, not PoE2's texture). A block light's `profile` picks a row of the photometric profiles (256 × 60, row profile −
1), which shapes a tiled light's throw on the finest screen-space shadow level; the rows are ours, flat until lighting
authors them, and 42 is reserved as a point light's shadow flag.

## Shadows

**TB5. The sun's shadow is PoE2's fitted map** (read from the client 0.5.5.10,
`Docs/Reference/PoE2/rendering/09-shadows.md` §9.4; technical art's `lighting-support.md` L4). One orthographic map of S
/ 2 of `shadow_type` (2,048 on Default, 1,024 on Low), refitted every frame over the camera's view cut by the slab from
the look-at target + `cam_min_offset` to + `cam_max_offset`, boxed in the best of 16 turns, depth from `cam_extra_z`
before the nearest point; no cascades and no fade by distance. `penumbra_radius` and `penumbra_dist` set its filter
(PoE2's 7-tap hexagon with a blocker search), `shadows_enabled` turns it on, `cinematic_mode` and `cam_near_percent`,
`cam_far_percent` fix the fit in one light space. Its bias is PoE2's rasteriser bias (slope 4, a constant of 0.0003 of
the depth range) and a one-texel offset along the normal; URP's bias, cascades and soft-shadow qualities are not used. A
caster past the near plane casts nothing.

**TB6. The other maps: four a frame by PoE2's pick** (read from the client as TB5; technical art's `lights.md` §7a). A
spot asks with `casts_shadow`, a point light with `profile` 42; of those in view and the sun, the first four by type
(sun, point, spot) then score round the camera's eye keep a map that frame, the same on both bundles, with no hysteresis
and no fade. Each map is S / 2 at URP's high tier with no bias of URP's own; a spot's near plane is its
`distance_threshold` (Unity keeps it in [0.1, 10] m) and its `shadow_scale` PoE2's constant; a profile-42 point light
casts as one downward spot of 179° with inner and outer equal (PoE2's is a paraboloid map over the hemisphere below; URP
has none, and its spot stops at 179°). URP's local atlas of S holds the three local maps beside the sun's
(`shadow_atlas_scale` 1, `shadow_maps_dropped` 0: technical art's `budgets.md` §2).
- **Every other light's shadow is the screen-space march** (`Docs/Reference/PoE2/rendering/09-shadows.md` §9.8):
  `ScreenSpaceShadowsFeature`, after the depth prepass while `screenspace_effects` is not 0 (both bundles), marches
  every tiled point light over 50 units of radius toward its light, the player's light on channel 0 and objects' on
  channel 1, at most 64 a channel; a surface reads its light's channel through hunk I. The player's light has no map, as
  in PoE2 (technical art's `quality-tiers.md` Q10). Nothing to set but the block: a point light without the shadow flag
  is marched.
- **Shadow holes:** a bucket-8 material (a cut through the ground, an opening) carries `ArpgShadowHole`, so a map is far
  where it covers.

**TB6a. Retired.** URP's bias is not used (TB5, TB6: `shadowBias` and `shadowNormalBias` 0, PoE2's rasteriser bias), and
the wide downward spot it was measured on retired with the player's light's map (`budget.md` LB2a).

## Layers

**TB7. Lights have no rendering layers** (PoE2's lights carry no layer key, `lights-keys.csv`; technical art's
`lighting-support.md` L2a). A block light reaches every renderer: no fill, rim or character-only light. A light's
Culling Mask does nothing in Forward+ either. `RenderLayers` (default 0, hero 1, no glint 2, characters 3, air 4) stays
for the retiring zone kinds only, and nothing reads the air bit any more.

## Ambient, occlusion, reflections

**TB8. Ambient and reflections are the area's two cubes** (read from the client 0.5.5.10,
`Docs/Reference/PoE2/rendering/07-area-settings.md` §7.2, §7.5; technical art's `lighting-support.md` L5). The area's
`environment_mapping` names one diffuse cube (32 a face) and one specular cube (512 a face); in a blend each key's
heaviest name binds, so cubes switch and never cross-fade. Every surface lighting through `UniversalFragmentPBR` sums
them through hunk J: ambient = the diffuse cube × (E + `gi_additional_env_light`, default 0.3) × the diffuse colour ×
occlusion × (1 − `gi_env_occlusion`); reflection = the specular cube at the roughness's mip × E × (1 +
`gi_additional_env_light`), no channel above 10; E = `env_brightness` + the lights' summed intensity at the pixel ×
`direct_light_env_ratio`. `hor_angle` and `vert_angle` turn the cubes; `solid_specular_attenuation` scales the
reflection; `water_specular_attenuation` is dead (packed into `cube_brightness.z` and read by no shader). The cubes are
ours, baked by `CubemapBake` (ARPG editor) from a lat-long HDR image the zone supplies, never PoE2's pixels: its cube
maps are assets, and assets are never copied. URP's own shaders that don't light through `UniversalFragmentPBR`
(particles, VFX Graph, Simple Lit) take the diffuse cube as the scene's ambient probe and the specular as its
reflection, each × `env_brightness`. No gradient ambient, no `RenderSettings` ambient set by a zone, no `RoomBounce`,
`BounceLights` fake bounce or `RoomReflections` (all retired), and no baked probe system: nothing can be baked for a
layout that doesn't exist until runtime.

**TB8a. A scene with no area file reflects Unity's default sky** (measured in the Waterlogged Culverts lighting test,
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`, on 11 Nov 2026). With no area applied (`_ArpgEnvironmentOn` 0)
URP's own ambient and reflection are read, and a scene built from an empty scene keeps the default skybox as its
reflection source, so every glossy or wet surface shows a sky: technical art's culverts showcase floor read 8.5 points
with the light at a level that should give 4.1. A lit scene has an area file; an empty or missing cube name binds PoE2's
black cube. The review rig's answer is a flat cube at the ambient's grey (`rig.md` RG12, `metrics.md` §4).

**TB9. Retired.** No SSAO on any bundle (the director's decision: occlusion comes from the GI and the materials, as
PoE2's does); occlusion is the materials' AO, the per-light contact shadow, the shadows and the GI's visibility
(technical art's `lighting-support.md` L3).

**TB10. Retired.** There are no reflection probes; every reflection is the area's specular cube (TB8). URP's SSR runs
until the water's own reflection ray retires it; lighting sets nothing for it.

**TB11. Retired.** URP's distance fog is off in every scene (PoE2 has none); the area's fog is its screen-space fog
(TB12).

## Atmosphere

**TB12. The fog is PoE2's screen-space fog, lit by every light** (read from the client 0.5.5.10,
`Docs/Reference/PoE2/rendering/11-fog-and-mist.md`; technical art's `fog.md`). The area file's `screenspace_fog` keys
(`ssf_color` linear, `ssf_color_alpha` per unit, median 0.07, `ssf_layer_count` up to 10, `ssf_thickness` units,
`ssf_turbulence` units a second, `ssf_disperse_radius` units, `ssf_feathering` 0 to 1, the density removed at the
player) drive the material of the weather attachment that the area's `player_environment_ao` names: a full-screen quad,
drawn at a quarter of the render size in bucket 19 (march A, a flat layer, heights in metres above world 0) or 20 (march
C, its layers standing on the player's feet until the scene's height map exists), on both bundles. Start from
`WA_ScreenspaceFogEnv_Template`, and give a zone's own prefab a Material Variant where the material's values are the
zone's. Every light lights it (the mapped ones through their maps, the rest unshadowed), with the area's two cubes and
an ambient colour: **no air layer and no `lights_haze`**. It thins round PoE2's trailing ghost of the player. Retired:
the `VolumetricLight` haze and its presets, URP's distance fog, shaft cards and mist sheets. The whole `fog` section of
PoE2's area files is dead (the client registers none of its keys). Cost: `budget.md`.

## Post

**TB13. Post is PoE2's chain, driven by the area file; no Volume draws any of it** (read from the client 0.5.5.10,
`Docs/Reference/PoE2/rendering/12-post.md`; technical art's `post-chain.md`).
- **The order:** the Shimmer, URP's SMAA at ULTRA (off under FSR), the desaturation mask, FSR 3 where it runs, bloom,
  the uber, then NIS or the upscaler's copy and the UI. TAA is gone (hunk E): nothing temporal runs but FSR 3.
- **The uber:** colour × max(1, `camera.exposure`) (default 0.99; exposure reaches the post pass × 0.3), bloom added, no
  tone curve (linear HDR, a clip at 1: the director's decision, as PoE2), the grade, a dither in SDR only, PoE2's fixed
  vignette (1.0 at the centre, 0.15 at a corner: not a zone's), the output encode.
- **Bloom has no threshold:** `hdr_bloom_cutoff` 0, intensity = exposure × 0.3 × the `bloom_strength` option,
  `hdr_bloom_radius` (default 1) weighing its levels; `original_intensity` 1. Everything blooms in proportion to its
  brightness.
- **The grade** is the area's `post_transform` texture as 16³ lookups, two blended by the area weight, sRGB-decoded, the
  hue kept by l = max(R, G, B, 1). URP's grading mode and LUT size no longer matter.
- **What a Volume no longer does:** a zone's profile's Bloom, Vignette, Tonemapping, ColorAdjustments and ColorLookup no
  longer draw (`RenderOptionsSetup.ReplacedOverrides`); their values move into the area file. Where a value applies is
  the area blend's regions and markers (`grade.md`), not the camera's `volumeTrigger`.
- **Anti-aliasing and scale:** SMAA ULTRA; NIS at UltraQuality (1.0) on Default, with dynamic resolution on; AMD's FSR 3
  at Balanced (1 / 1.7) on Low (technical art's `quality-tiers.md` §1). The colour buffer is HDR; HDR output is the
  `hdr` option, off by default.

## Measuring and debugging

**TB14. The Rendering Debugger works in the editor and in development builds only.** It is not in the capture player,
which is a release build with debug variants stripped. Use it in play mode in the editor (Window > Analysis > Rendering
Debugger, or Left Ctrl + Backspace in play).

| View | Where | Use |
|---|---|---|
| Lighting Without Normal Maps, Lighting With Normal Maps | Lighting > Lighting Debug Mode | Light only, on neutral materials: the value structure without albedo |
| Global Illumination, Main Light, Additional Lights, Emission switches | Lighting > Lighting Features | One layer of the rig at a time (`gi.md` GI3; `rig.md` RG8) |
| Main Light Shadow Map and Additional Lights Shadow Map overlays | Rendering > Map Overlays | How the four maps are used |
| LightingComplexity | Material > Material Override | Lights per screen area: overlap (`rig.md` RG7; `budget.md` LB6) |
| Material Validation (albedo under a minimum in red, over a maximum in blue) | Material | Is the scene dark because of light, or because of dark albedo |
| Pixel Validation, values outside a range | Rendering | A clip view of the final colour |
| Post-processing Disabled | Rendering | `grade.md` GR1 |
| Detailed Stats | Display Stats, play mode | Milliseconds per rendering step |

Also: the scene's `LightGather.WriteReport()` (every light: tiled, dynamic, or why it is off), the Frame Debugger and
the Render Graph Viewer (which passes ran). The Light Explorer lists the lights, but a block's lights are made at run
time: edit the block, never the Light. **URP has no histogram, waveform, vectorscope or light meter**: scopes come from
captures (`metrics.md`).

**TB15. The capture player** (technical art's `profiling.md`): a release build, one bundle a run
(`-perf-tier Default|Low`; an old "High" or "Medium" runs the defaults), 1920×1080, at fixed points from the game
camera, or at `-perf-at x:z` in a scene with no NavMesh; `-Shots` saves a PNG a point, `-perf-tierswitch` a Low to
Default to Low set, and `-perf-option key=value` sets one option for a run (`screenspace_effects=1` is the GI-off frame
on Default's other options). Facts that matter to lighting:
- its CSV counts the lights: `tiled_lights`, `marched_lights`, `shadowed_lights` and `shadow_maps` (the sun's included),
  `shadow_atlas_scale`, `shadow_maps_dropped`, and URP's `visible_*` rows;
- a capture records `screenspace_effects` and `screenspace_effects_resolution` with it;
- a new scene (such as a lit test scene) has to be added to its scene list and built.

## Whose setting

| Lighting sets, in the zone's data | Environment art sets | Technical art sets; lighting states the need |
|---|---|---|
| The area file's lighting sections (`templates/area.env`): `directional_light`, `clouds`, `player_light`, `environment_mapping`, `global_illumination`, `screenspace_fog` and the fog object `player_environment_ao`, the post keys (`camera.exposure`, `hdr_bloom_*`, `post_transform`), `roof_fade_circle_dn`, `_lr`, `_up`, `wind_direction_angle`, `wind_intensity` | The area file's `water` section and `ground_scale`, `ground_scroll_*` | The one pipeline asset and renderer, their features and the URP patch; the bundles' options and `shadow_type`'s sizes |
| The values of every object's `Lights` block (`templates/object.lights.json`) and the light-only objects (`templates/light_objects.json`) | The prop, its mounts (`LightSocket_` empties, bones) and where it stands | The gather, the pick, the march, the falloff, the fog's shaders and templates, `CubemapBake`, the capture player |
| The zone's cube images, grade lookups, photometric rows and fog attachment's material values | | Rendering-layer bits; the camera's planes |

Each column is that craft's decision. The split of the area file between lighting and environment art is the director's
decision. Where lighting needs something in the right-hand column changed, it is technical art's system: lighting states
the need with an acceptance test that is a capture or a number.

## Unity 6.7 (not released)

**TB16.** The project upgrades when 6.7 ships final, not on the beta (the director's call). This file is written for
6.6, and an upgrade re-applies the URP patch (`Tools/urp/README.md`). What 6.7 would change, from its beta documentation
and one Unity staff thread:

| 6.7 | What changes for lighting | How sure |
|---|---|---|
| Ambient occlusion as a Volume override, with GTAO | Nothing: the game has no SSAO (TB9) | Documented in the 6000.7 manual |
| Surface Cache GI | Nothing: the game's GI is PoE2's (`gi.md`) | Beta |
| AgX tonemapping | Nothing: the chain has no tone curve (TB13) | **Unconfirmed:** one staff post |
| A Light Falloff Mode (inverse-squared or quadratic, project-wide) | Only lights the game has not flagged: block lights draw PoE2's falloff (TB2) | **Unconfirmed:** the same staff post; not in 17.6 |
