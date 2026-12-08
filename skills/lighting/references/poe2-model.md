# The model: how GGG lights Path of Exile 2

Path of Exile 2 is the model for the look and the techniques: ideally the game uses the same techniques GGG uses for
PoE2. Our renderer is PoE2's, ported onto Unity 6.6 URP from the client's own code and files (build 0.5.5.10;
`Docs/Studio/tech/rendering_design.md` and its parts), so most "For us" lines below name what was built. PoE2's code,
formats, rules and numbers may be copied, its assets never (`Docs/Reference/PoE2Sources.md`). This file says what GGG
does, with its evidence, and what each fact means for a zone here.

**How each rule is evidenced.** A rule says in its own sentences where it comes from: GGG's own statement (the speaker
and the talk), a reading of the PoE2 client (the build), or something seen or measured in the shipped game or on a
capture. The "For us" line under a rule is ours: our own reasoning, not tested, unless it names a project rule or a
built system. Where the evidence is kept:
- The research on GGG's lighting, the video notes, the capture measurements and the reading of PoE2's own area settings:
  `Docs/Studio/research/lighting/` (`A_ggg_lighting.md`, `F_video_notes.md`, `G_capture_measurements.md`,
  `H_poe2_area_settings.md`).
- Technical art's study of the 2026 engine talk and its readings of the client's shaders:
  `Docs/Studio/research/technical-art/` (`E_exilecon_2026_x6.md`, `F_poe2_gi_shaders.md`, `G_poe2_renderer_shaders.md`).
- Technical art's reference of PoE2's rendering, read whole from the client 0.5.5.10, executable included:
  `Docs/Reference/PoE2/rendering.md` and its parts. The rendering design built on it:
  `Docs/Studio/tech/rendering_design.md` and its parts.

**The talks, cited below by speaker and year.** Alexander Sannikov, GGG's engine programmer: "Evolving Path of Exile's
Renderer" (ExileCon 2019), "Rendering Path of Exile 2" (ExileCon 2023) and "The Engine of Path of Exile" (ExileCon
2026). Jonathan Rogers of GGG: "The Trials of Game Engineering", an undated talk from PoE2's development. Rhys Abraham:
"Procedural World Generation in Path of Exile" (ExileCon 2019). Mark Roberts: "The Bosses and Monsters of Path of Exile
2" (ExileCon 2023) and "Two Decades of Path of Exile Boss Design" (ExileCon 2026).

PoE2's numbers may be copied, and a zone may take an area's setting numbers as content. Our area file is in PoE2's own
keys and units (technical art's `lighting-support.md` L9), so a copied value goes in as it stands and is checked on a
capture. The textures an area's file names stay assets and are never copied.

## What a zone's light is built from

**PM1. Five sources, the same in every zone.** The list comes from GGG's talks and the game's options; the area files
confirm three of the five as data.
1. one directional light per area, with shadow-mapped shadows (a player option is "Sun Shadow Quality");
2. local practical lights with visible sources: torches, braziers, candles, glowing things;
3. a light on the player, whose reach is the light radius stat;
4. effects and emissive surfaces, which light the scene through the GI when it is on, and effects carry real lights as
   well (a player option is "Number of Lights");
5. the area's environment settings: ambient from environment cube maps, fog, exposure, the grading texture.

PoE2's area files confirm the first, third and fifth as data: each area's file holds one directional light, a player
light, environment cube maps with a brightness, a screen-space fog, exposure and a grading texture (read from the area
files). The files' `fog` section is dead: the client registers none of its keys.
*For us:* the same five, built as PoE2's: the area file's `directional_light` (`rig.md` RG1), the objects' `Lights`
blocks (RG5; technical art's `lights.md` §3), the player's light (RG17; `lights.md` §4), effects' own blocks (the
effects craft's; the old effect light pool is being retired) and the rest of the area file: the cubes,
`screenspace_fog`, `camera.exposure` and `post_transform` (`grade.md` GR2; `templates/area.env`).

**PM2. Environment settings live in volumes that blend as the player crosses.** GGG's own statement: Rhys Abraham at
ExileCon 2019, a spoken answer with no slide. A volume holds "different environmental settings, different lighting
settings" and music, and they "blend between them as you walk in and out". They are switched by events too: "sometimes
even the lighting when a boss spawns". No sizes, blend distances or contents are given. That is how generated maps get
per-area looks without baking.
*For us:* built as PoE2's (technical art's `lighting-support.md` L9): a zone's look is its area file, layered over
PoE2's defaults and blended by PoE2's rule (`AreaBlender`, `AreaRegion`, `AreaMixer`, the markers `EnvironmentMarker`)
and applied by `EnvironmentSettings`; an event's look is a timed override (`AddOverride`). No Volume profile carries a
zone's look (`grade.md` GR2, GR3).

**PM3. Nothing between tiles is baked.** Tiles connect in any order, so their interaction can't be baked (GGG's own
statement: Sannikov 2019).
*For us:* technical art's `constraints.md` C6, and `rig.md` RG2.

## Shadows

**PM4. PoE2 shadows its lights two ways: at most four lights a frame in shadow maps, and its tiled point lights in
screen space.**
**What GGG has said.** Rogers: "every single light in the game" has dynamic shadows, in screen space, because from a
top-down camera the occluders that matter are on screen. The contact edge is drawn sharp at full resolution and the wide
penumbra on cheap low mips; each point takes shadowed light from at most "two major light sources" however many lights
are on screen (Sannikov 2019).
**What the client shows.** Read from the client's shaders (`shaders/renderer/lighting.ffx`, `shadows.ffx`,
`nodes/utilitynodes.ffx`, `screenspaceshadows.hlsl`) and from its executable, read whole for the rendering design;
client 0.5.5.10 (`Docs/Reference/PoE2/rendering/08-lights.md`, `09-shadows.md`;
`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md`):
- **Mapped lights.** At most **four shadow maps a frame**, picked by type (sun, then point, then spot) and then by score
  round the camera's eye, with no hysteresis and no fade; each map is S / 2 of the `shadow_type` atlas S (4,096 on the
  Default bundle, 2,048 on Low), the same pick on both bundles. A spot asks for a map with `casts_shadow`; a point light
  asks with `profile` 42 (three in the client) and has one paraboloid map facing world +z, down, lighting the hemisphere
  below it. The sun's map is PoE2's orthographic fit of the ground round the camera (PM6). The filter looks for the
  blocker first and then takes seven taps, so the edge narrows at contact (PM5).
- **Tiled point lights.** Every other point light shades in its 64-pixel screen tile with no map: each reads one of four
  channels of the screen-space shadow march (`ApplyPointLights`), which shadows each pixel, a channel at a time, from
  the two lights that weigh most there, gives no shadow to a light whose radius is under 50 units (full by 80), treats
  everything on screen as 100 units thick and fades out over the outer fifth of the screen. Channel 0 is the player's
  light, channel 1 every object's.
- **The player's light has no shadow map.** It carries no shadow flag (0x1411ad2d2-ef), so the pick never weighs it; its
  shadow is the march's channel 0 (`09-shadows.md` §9.8; technical art's `lights.md` §4, §7b). The area files'
  `player_light.shadows_enabled` is registered by nothing. This replaces this file's earlier reading, which was our own
  guess, that the player's light was a mapped point light.
- **The rest of the renderer** (technical art's reading of the renderer's shaders, and `09-shadows.md`): the sun has one
  map, no cascades, no distance fade; the tiles are 64 pixels with no cap a tile; 1 unit is 1 cm
  (`Docs/Reference/PoE2/rendering.md` §1.2); a point light ends at about 2.45 times its median radius for white
  (`rig.md` RG7).

*For us:* built as PoE2's (technical art's `lighting-support.md` L4, `lights.md` §7a, §7b): the pick (`ShadowPickRule`,
run by `LightGather`), the sun's fit (`SunShadowFit`), the 7-tap read through the URP patch's hunk H, and the
screen-space march (`ScreenSpaceShadowsFeature`, hunk I) on both bundles. URP has no paraboloid map, so a profile-42
point light casts as one downward 179° spot. A zone's lights keep their maps on Low. The player's light is marched,
never mapped, on both bundles: the earlier rules that gave the player's light a map on every tier and a downward spot on
Low are superseded (`budget.md` LB2a). What we keep from GGG as craft: contact first, soft away from contact, and no
more than two strong shadowed lights reaching any one spot (`rig.md` RG14, RG16).

**PM5. Contact is a shadow's job.** Shadows show where things touch the ground and their movement is the "dark and
gritty" feel; a uniform blur is wrong because the penumbra is thinnest at contact (Sannikov 2019). Dark zones need
shadowed local light: point-light shadows were built for Delve and couldn't be turned off there (Sannikov 2019, and
GGG's 2018 forum preview of PoE1's GI and point-light shadows).
*For us:* judge shadows where characters and props meet the floor, at the game camera, on both bundles. There is no
screen-space ambient occlusion on either: contact comes from the key's map, the pick's other maps (a zone's lights keep
theirs on Low), the screen-space march of the tiled point lights and the player's light (both bundles), and the
bent-normal contact shadow per light (PM8).

**PM6. The box light fits the sun's shadow map to the ground.** A skewed projection (a parallelepiped) whose footprint
on the ground stays a square whatever the light's direction: the same memory, sharper shadows (Sannikov 2026, with the
talk's frames). In the client it is not a light type of its own: it is the sun's orthographic fit, with the `cam_*` fit
keys of the area's `directional_light` and a cinematic fit (read from the client 0.5.5.10: `09-shadows.md` §9.4).
*For us:* built: `SunShadowFit` and `SunShadowFeature` (GGG's own name for the fitted box kept), the same on both
bundles. Lighting sets the sun's angles and fit keys in the area file (`rig.md` RG1 to RG4); a caster past `cam_extra_z`
casts nothing, as in PoE2.

**PM7. Many very bright shadow-casting lights in one view was PoE2's own performance bug** (GGG's patch notes for
0.1.1).
*For us:* the pick's four maps a frame are PoE2's own cap (PM4), whatever the zone places; `budget.md` LB2.

**PM8. Small-scale shadow comes from the material.** Ambient-occlusion maps and bent normals give normal-map detail a
self-shadow in direct light, nearly free (Sannikov 2023).
*For us:* built as PoE2's: the bent-normal contact shadow per light, through the URP patch's hook 1 in every lit
surface's light loop (`Docs/Studio/tech/rendering_design/02-materials.md`; technical art's `shaders.md` SH8). Lighting
checks that a raking key shows it.

## Global illumination, as shipped

**PM9. PoE2 ships screen-space radiance cascades, worked out from nothing every frame.** No history, no denoiser, no
lag: "lights react immediately", an effect lights the level on the frame it lands and stops on the frame it ends
(Sannikov 2026). It gives diffuse bounce, light from emissive surfaces and effects, and the game's ambient occlusion
from one pass (the same talk's slides). The breakdown's last slide, "Textured AO", is the finished picture with the
textures multiplied back, not a separate occlusion buffer (seen on the talk's frames).
- Its in-game debug view shows **four cascades, 0 to 3**, in that scene; cascade 0 alone looks like short-range ambient
  occlusion (seen on the talk's frames of the debug view).
- **One indirect bounce, and no next event estimation** (the talk's slides). The pass doesn't sample light sources; it
  gathers what is already in the frame. So a light with no lit or emissive pixels on screen adds nothing (our own
  reasoning from the slides, and technical art's; GGG has not said it).
- **"1ms..2ms" is given as a budget**, on no named GPU (a slide of the 2026 talk). The paper's 3 ms on a GTX 1050 is the
  only developer-published cost tied to a card; a press benchmark on an RTX 4070 converts to about 1.25 ms (the
  benchmark is the press's measurement; the conversion from frame rates is our own).
- **The layout is published as structure only.** In his research renderer's slides each cascade is "2x smaller than the
  previous one", and each probe holds radiance and an occlusion bitmask in a screen-space image (Sannikov 2023, a
  slide). That each next cascade has a quarter of the probes, twice the directions and the next distance band is our own
  reading of his 2D slides, not something he states. His 2023 research demo shows six cascades; the 2026 in-game view
  four.
- **Effects carry real, shadow-casting lights, and those do the lighting.** Measured in the shipped game, in one room
  with two spells: a spell's pool beyond its own body is the same with GI on and off (the director's two PoE2 clips,
  measured). In Rogers' fireball pair each fireball's own pool is the same with GI on and off; the GI adds the second
  bounce, which lifts the cave walls from about 0.4% to 4–6%, "a little bit subtle" (his words; the readings are ours
  from a soft video frame, so ratios only).
- **Not published:** probe spacing and directions, band lengths, whether it reads this frame's colour or the last one's,
  how particles feed it, and specular in the shipped game. **How it is applied in a forward renderer is not published
  either:** the 2019 "Details" slide says only "Integrates with forward LDR pipeline of an existing engine". The
  radiance cascades research note's hope that the slides hold the answer is wrong.
- **The client's shaders answer most of that** (technical art's reading of the GI in the client's shaders, build
  0.5.5.8): six cascades, cascade 0 with 4 screen directions in 4 elevation sectors and 2 depth layers a probe, the
  directions doubling to 128; the trace gathers a second target that every material writes in its colour pass (its lit
  diffuse times the area's multiplier, plus its emissive times 20), and particles write into it too; one frame late,
  with no fade; every surface samples the GI's atlas itself in the forward pass; specular from the cascades is
  disconnected in this build. What the shaders left out, the executable gives (client 0.5.5.10:
  `Docs/Reference/PoE2/rendering/10-global-illumination.md`; `Docs/Studio/tech/rendering_design/05-gi-fog.md` §5.3): at
  `screenspace_effects_resolution` 0, PoE2's default, cascade 0's probes are 16 px apart at 1080 lines and the gather
  runs every 2 px; the multiplier and the slab are area keys (PM30). What that means for placing lights and emissives:
  `gi.md` §3a.

*For us:* PoE2's own GI, ported from its shaders (technical art's `radiance-cascades.md`), on the Default bundle at
PoE2's options; none on Low. `gi.md` holds the rules.

**PM10. It can't see what is off screen or hidden, and it handles very small lights badly.** GGG's own statements:
Sannikov 2023, and Sannikov 2026: "single pixel lights are still a bit problematic", "screen space artifacts".
*For us:* `gi.md` GI4–GI6: a screen-space GI imposes rules on a zone.

**PM11. It is a player option, and the game is built to be played without it.** Seen in the shipped game: the options
page in the director's PoE2 captures (captured 10 November 2026; listed in `Docs/Studio/research/lighting/VIDEOS.md`
part 3) has **Lighting** (Shadows, or Shadows + Global Illumination), **Shadow + GI Quality**, **Sun Shadow Quality**,
**Number of Lights**, **Bloom** (a slider), **Water Detail Level**, and under Display **HDR**, **Scene Brightness** and
**UI Brightness**. Fan settings guides tell players to turn the GI off for frame rate.
*For us:* the same options in PoE2's own keys (`screenspace_effects`, `screenspace_effects_resolution`, `shadow_type`,
`light_quality`, `bloom_strength`, `water_detail` and the rest: technical art's `quality-tiers.md` §1), offered as two
bundles, Default and Low. The GI runs at `screenspace_effects` 2 only, so every zone reads with `screenspace_effects`
below 2, the Low bundle (RD20).

**PM12. What PoE2 loses with GI off: occlusion beside the play space, not the floor.** GGG has never said. The
director's three like-for-like sets of PoE2 captures, measured, are the only evidence: with GI off the walkable floor's
median doesn't move (9.6 against 9.5 points in the tomb, 16.2 against 16.2 in the Black Chambers, 6.9 against 6.5 in
Clearfell at night), while the unlit surround gets **brighter** (edge medians 1.9 against 1.6, 5.8 against 2.9, 7.3
against 5.0) and the share of the frame near black falls by a fifth to a half. So the shipped GI's largest visible
effect in these scenes is the ambient occlusion it adds; with it off the game falls back to a flatter ambient. Number of
Lights on Low changed nothing measurable in the three views. Spell light is the same with GI on and off: in the
director's two clips of one room a fire wall and a lightning orb add the same light to the floor in both modes, to
within a point or two, and cast the same shadows. A fourth scene, the same result for the baseline.
- This corrects an earlier reading. The 2023 talk's on and off frames show black shadows without GI (shadowed ground
  about 19% against 1%); that is a demo with the ambient removed, and the shipped "Shadows" setting doesn't go black.
  Environment art's rule that a zone reads without GI repeats the demo's reading. GGG's 2018 preview of PoE1's GI shows
  the same sign as the director's pairs: its occlusion darkens the surround (measured on the preview's frames).

*For us:* with `screenspace_effects` below 2 our surfaces take the area's diffuse cube with the material's occlusion
alone, as PoE2's GI-off does (`radiance-cascades.md` §3), so the GI-off zone needs a cube ambient set low enough and its
own sources of occlusion (`gi.md` GI2).

**PM13. GGG has not said whether design may lean on the GI.** This is our own reading of two GGG statements. The 2019
slide said level and effects design "can't rely on it"; that slide is about **PoE1's** earlier GI (Sannikov 2019).
Rogers, in an undated talk from PoE2's development, said that because it is recalculated every frame "we can actually
use it for all of our effects" (from a machine transcript): that says it can be used, not that effects depend on it. It
is still a toggle.
*For us:* technical art's `lighting-support.md` L7 holds the rule that every zone reads with GI off; it stands on PM11,
not on the 2019 slide.

**PM14. The world-space "sparse" radiance cascades are not in PoE2.** About 5 ms a frame and hardware ray tracing in his
research renderer; "almost production ready" apart from that (Sannikov 2026).
*For us:* not a candidate inside our budget; `gi.md` lists it for completeness.

## Fog, grade and sharpness

**PM15. Nothing public describes PoE2's fog, volumetrics or tonemapper; its client does.** The research found no
statement from GGG; the client was read by technical art, its shaders and its executable (client 0.5.5.10:
`Docs/Reference/PoE2/rendering/11-fog-and-mist.md`, `12-post.md`; the design is
`Docs/Studio/tech/rendering_design/03-device-options-post.md` and `05-gi-fog.md`). No tone curve: colour × max(1,
`camera.exposure`) (default 0.99), bloom with no threshold (`hdr_bloom_cutoff` 0, its intensity exposure × 0.3 × the
`bloom_strength` option), the area's grade as two 16³ lookups blended by the area weight, a fixed vignette and a hard
clip at the SDR encode (`grade.md` GR4 to GR9). Area fog is a material on a full-screen quad carried by the weather
attachment the area's `player_environment_ao` names, layers marched from the eye to the scene and lit by the lights
through their shadow maps, thinned round the player; light shafts are that march's shadowed light, as no graph in the
client places PoE2's `LightShaft` node (`atmosphere.md`, PoE2's fog). No area file sets a distance fog that draws: the
`fog` section is registered by nothing. Seen in GGG's footage: distance dissolving into cool fog while the play area
stays clear, and haze and shafts in big interiors (`reference-zones.md`). Fog that covers a fight is taken away: 0.1.1
made the Strongbox fog fade once the waves had spawned (GGG's patch notes for 0.1.1).
*For us:* built as PoE2's (technical art's `post-chain.md`, `fog.md`): `grade.md` for the chain, `atmosphere.md` AT1 and
AT4 for the fog.

**PM16. The picture is kept sharp.** No temporal anti-aliasing, because the game is too dynamic; no motion blur on
movement, because it costs clarity (Sannikov 2023 and 2026). The client's shaders agree: SMAA 1x, and temporal
anti-aliasing only under the FSR 3 upscaler (technical art's reading of the renderer's shaders; `toolbox.md` TB13).
*For us:* built as PoE2's (technical art's `post-chain.md` PC1, PC8): TAA is gone (the URP patch's hunk E), the game
camera runs SMAA ULTRA, and FSR 3 or NIS upscale; motion blur stays off. A capture is judged as it ships, with no
temporal smoothing.

**PM17. Mood comes from lighting and colour first, and the art is set up to fit it.** GGG's environment artists Blake
and Fabian, in an interview: Act 1 "dark and gothic and dreary", Act 2 bright. Acts differ by hue and wetness more than
by exposure (measured on stills from GGG artists' portfolio pages).
*For us:* the targets (`templates/targets.md`) are written before the art exists (`workflow.md` PR1).

## What the lighting artist does at GGG

**PM18. The job, in GGG's words:** "real-time, atmospheric lighting" for levels, a consistent look across areas and
trailers, lighting that is "efficient", "impactful" and supports the narrative, and "optimized lighting performance"
(GGG's 2018 job posting for a game lighting artist). In 2019 one artist relit more than 400 PoE1 levels in three months
by building pipelines, not by hand: scene lighting, cube maps, reflection captures, post-processing and grading tables
(the artist's own portfolio text, medium confidence).
*For us:* lights and looks are data, never hand tuning in a scene: the zone's area file and its objects' `Lights` blocks
(`rig.md`; `templates/area.env`, `templates/object.lights.json`).

**PM19. Light level is a readability tool the game director uses directly.** The Sunken City was dark, brown on brown
under red-pink light; it looked good in a still and failed in play, and detail didn't fix it. Neutral, much brighter
light did (told by GGG's environment artists Blake and Fabian in an interview). Walkable against unwalkable is fixed by
value, after the look exists.
*For us:* RD21, RD22, RD3.

**PM20. Lights give rhythm and cues.** A map that "looked the same everywhere" was fixed by lights placed "in a very
organized fashion"; "a suspicious light" marks a breakable wall; a first-contact beat has one brightest thing (GGG's own
statements: its lead map designer in an interview, the "Return of the Ancients" reveal, and the ExileCon 2019
storytelling talk).
*For us:* RD8, RD9, RD10.

**PM21. Effects stay readable.** Explosions are kept short so monsters under them can be seen (Erik Olofsson, "Building
the World of Path of Exile 2", ExileCon 2019); 0.1.1 cut clutter so skills read (GGG's patch notes).
*For us:* RD15, RD16.

## What the area files show

Read from PoE2's 870 area settings files (the installed client, build 0.5.5.10; every table but the cube maps' came out
the same as on the earlier extract of build 0.5.5.8, no longer kept as a source) by
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/read_env.py` (to be moved into the game repo's Tools/); the
numbers in PM25 to PM30 are that reading unless a rule says otherwise. The keys' meanings, types and defaults are the
client's own registration (149 rows in `Docs/Reference/PoE2/rendering/tables/area-keys.csv`, the registered ones in
`AreaSchema`), not read from their names, and our area file takes them in PoE2's units (technical art's
`lighting-support.md` L9).
**Keys a file may write that do nothing** (the client registers none of them): the whole `fog` section,
`player_light.shadows_enabled`, `bloom_cutoff`, `bloom_intensity`, `player_environment_ao2`; the `water` block's three
wind keys and `water_specular_attenuation`; `ambient_occlusion_power`, `indirect_light_area`, `indirect_light_rampup`.
**Who sets what:** the file is lighting's; its `water` section and `ground_scale`, `ground_scroll_*` are environment
art's numbers; `roof_fade_circle_dn`, `_lr`, `_up` and `wind_direction_angle`, `wind_intensity` are lighting's.
`roof_fade_circle_up` −10 is a switch, not a radius, and no area key writes the wind target.

**PM25. Darkness is set with light levels, never with exposure.** The camera's exposure is 1 in 423 of the 437 PoE2 area
definitions that set it, and in the areas of all four of the director's PoE2 stills. The key's level carries day and
night: its median is about four times higher by day than at night, and 102 of 442 areas have no key at all (the Black
Chambers among them). Read from the area files.
*For us:* the area file's `camera.exposure` stays at PoE2's default (0.99, which the chain reads as max(1, e)) unless
the director says otherwise, and a zone's darkness is built from its lights (`grade.md` GR4).

**PM26. Grades are trims.** The 172 grading textures are small lookup volumes that leave black at black and white at
white in over nine in ten, with a median contrast of 1.04 and saturation of 1.05 and hue shifts of about 2°; 82 areas
share one. Read from the area files and the grading textures they name.
*For us:* the look is made by the lights; the grade is a small last step, the area's `post_transform` as two 16³ lookups
(`grade.md` GR1, GR8).

**PM27. The key is low and comes from the far side.** Outdoors the key's median height is about 33°, and for an
interior's shaft about 67°. In 79 of 101 campaign directions the shadows fall into the lower half of the screen, toward
the camera, most often down and to the right; straight up-screen happens once. The angles are read from the area files;
the convention that turns an angle into a direction on screen is our own reading, medium confidence, not confirmed.
Layouts that can generate turned ship one settings file per orientation, so the key keeps its direction against the
camera.
*For us:* evidence for `rig.md` RG3's far-side and far-side-flank rows, now written as the sun's `phi` and `theta` in
world radians (PoE2's axes); test it, don't copy it. Our game camera's yaw is fixed at 45° unless an area turns it
(`camera.z_rotation`).

**PM28. The player's light barely tracks the zone's darkness.** Where it is set, its strength runs from about 1.0 to 1.9
(median 1.44): about 1.6 where the key is off, 1.0 to 1.3 in daylight. Its colour follows the key's hue. At night it is
about three times the moon (read from the area files). The client's schema for the section has three keys: colour
(default 1, 1, 0.7), intensity (default 1.0) and penumbra (default 0.628) (read from `PathOfExile.exe` 0.5.5.10 by
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/poe2_env_defaults.py` (to be moved into the game repo's
Tools/)). `player_light.shadows_enabled`, switched off in 51 files (most of them hideouts and login screens), is
registered by nothing and does nothing. The files hold no radius: the executable does, 800 units of median radius, 100
units above the feet and offset toward the camera's side, on the soft channel 0 with no shadow map (client 0.5.5.10:
`Docs/Reference/PoE2/rendering/08-lights.md`, `09-shadows.md`; technical art's `lights.md` §4).
*For us:* PoE2's own light, built (`PlayerLightMath`): 800 units × max(0.5, (1 + `virtual_light_radius_+%` / 100) × the
blindness ramp), the area's `player_light` colour × intensity × 0.5, marched on channel 0 on both bundles. This is the
evidence behind the rule that a dark zone is lit against the player's light at its base value (`rig.md` RG17). The
player's light's range, strength and colour are the director's call.

**PM29. A variant is a small override of its area, and "dark" is not night.** A `_boss` file usually changes only the
music; where it changes light, the ambient and key drop to about half, and a `_boss_defeat` file brings the key back up
about twice over and warmer. The `_dark` and `_abyss` files are one green encounter look laid over an area: ambient
halved, fog green and much thicker, key down to 0.6–0.8. Read from the area files.
*For us:* a boss's or an event's look is an override of the zone's area file, as PoE2's variants are: a region's file
layered over the zone's, or a timed override that fades in and out (`EnvironmentSettings.AddOverride`; technical art's
`lighting-support.md` L9). Not a second zone file to keep in step.

**PM30. The GI is tuned per area.** An area's file carries a GI multiplier (460 of 870 files; 0 to 15, median 2) and a
thickness value (479 files; median 50 units), and 93 files set how much the GI occludes the cube map's light (median 1).
An unset key takes the client's registration default: `gi_multiplier` 10, `thickness_angle` 50, `gi_env_occlusion` 0
(`Docs/Studio/tech/rendering_design/05-gi-fog.md` §5.3). The occlusion-power key, in 20 older files and none in the
campaign, is registered by nothing. Read from the area files and the client's registration (`tables/area-keys.csv`).
*For us:* the zone's area file holds its `global_illumination` keys and always writes `gi_multiplier`, since the default
of 10 is five times the files' median (`gi.md` GI15; technical art's `radiance-cascades.md` §4).

**PM31. Lights on props are in the object files, not the area files:** `Lights` blocks with a colour, a radius, a
penumbra and whether they cast a shadow, 2,333 lights in 2,111 files on the client 0.5.5.10 (2,217 point, 102 spot, 10
`directional_limited`; three point lights with `profile` 42), about 970 of the files terrain pieces (counted by
`Tools/poe2/rendering_read/area/test_lights_blocks.py`). A second set is in the objects' skeletons (`.ast`), authored in
the art tool, which an object's `disable_mesh_lights` turns off; effects carry few of either: three of twenty-two
Sorceress spells (read from the client's files by
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/read_lights.py` (to be moved into the game repo's Tools/)).
A prop's point light shades with the same falloff as the player's light (`renderer/lighting.ffx`,
`ComputePointLightParamsNew`) on the sharp channel 1, its colour carrying its strength: a wall torch 1.38 m up lights
the floor at its foot about 1.3 times what the player's light gives the feet; torches, lanterns and braziers sit near 1,
candles near a quarter. Those ratios were read from PoE2's files for the Waterlogged Culverts lighting test
(`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/torch_ratio.md`) when the player light's radius was
fitted to its measured pool, before the executable gave it: a lead, to be read again on the rebuilt lights.
*For us:* the same split, built as PoE2's (technical art's `lights.md` §3): the zone's look in the area file, and each
light-carrying prop's block in `<object>.lights.json` in PoE2's keys and units, its values lighting's (`rig.md` RG5;
`templates/object.lights.json`). A light with no prop is a light-only object. Our lights take the shares of PoE2's
lights of their name, which PoE2's own block values give by construction under the same falloff; a capture against the
player's light at the same foot checks it (`rig.md` RG5a). The Culverts' test's lamps are re-derived under PoE2's
falloff when the test is run again on the rebuilt lights.

## Boss arenas

**PM24. An arena is a lit, low-saturation island in a dark surround, and its warnings are brighter than its floor.**
Five of the seven arenas in Roberts' 2023 demo are lit islands: floor medians of 6–25 points, surrounds of 1.4–5.
Warnings of an imminent hit stand 14–69 points over the floor and keep their colour difference in greyscale; lingering
hazards sit at the floor's value and read by hue; a warning's hue is sometimes the floor's own family (measured on
frames of the demo). A phase may relight the whole arena, by hue or by adding light. Three of the attacks shown have no
ground marking: the boss's body is the warning. GGG states no rule on any of this, and no lighting role appears in its
boss pipeline: arenas are environment art's and level design's, and effect lights are switched on and off as events on
an attack's timeline (Roberts, ExileCon 2026). A volume's look may also be switched when a boss spawns (PM2). (An
earlier reading from a five-minute promo, that warnings are often no brighter than the floor, was corrected by the full
talk.)
*For us:* the arena's floor is kept grey and its palette narrow so a warning's hue has no rival (`grade.md` GR8); RD14
asks for value and shape, which is what PoE2's own warnings do.

## Light as a mechanic

**PM22. Light radius is a stat in PoE2.** It sets how far around the character is lit "in dark areas" and how far the
map is revealed; it comes on items and passives in steps of 5 to 20% and on uniques by 10 to 50% (from a site built from
game data, not from GGG). Each area's file sets the player light's colour and strength (read from the area files).
*For us:* light radius is a stat, a game design matter, driving PoE2's player light (PM28): its base is PoE2's 800
units, not fitted. A dark zone is lit against it at its base value (`rig.md` RG17).

## Day, night and weather

**PM23. One fixed look per area, as far as anyone has said.** No developer statement on a day and night cycle or dynamic
weather was found; the same place may ship in two states for the story (GGG's talks and interviews, and stills of the
game). Diablo IV, by contrast, authors a day and a night base look per zone (a Diablo IV lighting artist's own
description of the work).
*For us:* one fixed look per zone; time of day and weather are the director's call (`atmosphere.md` AT9).
