# Indirect light: what each bundle has, designing for GI off, and PoE2's GI

The director wants PoE2's technique where it can be had: the screen-space version, with light that responds in the same
frame. The game's GI is **PoE2's own screen-space radiance cascades, ported from the client's shaders** (build
0.5.5.10), on the Default bundle at PoE2's options: `screenspace_effects` 2, `screenspace_effects_resolution` 0 (16 px
probes at 1080 lines) and the gather every 2 px. The Low bundle (`screenspace_effects` 1) has none. The earlier proof of
the technique (cascades on the old High tier, at probes 4 px apart and the gather every 4: "4 and 4" below) is retired,
and with PoE2's own GI on the Default bundle the older rule that a screen-space GI was only a stretch goal for High no
longer holds. How the GI is built is technical art's `radiance-cascades.md`; its design is
`Docs/Studio/tech/rendering_design/05-gi-fog.md`; the room ambient and reflections are technical art's
`lighting-support.md` L3 and L5. This file holds the rules a zone keeps under PoE2's GI (§3, §3a), the look criteria for
a zone's GI pair (§5) and what lighting writes in the area file's `global_illumination` and `environment_mapping`
sections (§6); building the GI stays technical art's.

Say **"screen-space radiance cascades"**, never just "radiance cascades": what PoE2 ships and what Sannikov showed in
2026 are different techniques with different costs (`poe2-model.md` PM9, PM14).

## 1. What each bundle has

"GI off" means `screenspace_effects` below 2, which is the Low bundle; a capture's GI-off pair on the Default bundle is
shot at the capture player's `-perf-option screenspace_effects=1`, a Windows capture, because look calls and GPU numbers
are judged on Windows players (technical art's `radiance-cascades.md` §3). Every switch reads an option, never a
bundle's name (technical art's `quality-tiers.md` §1).

| Layer | Default (`screenspace_effects` 2) | Low (`screenspace_effects` 1) |
|---|---|---|
| Room ambient | The area's diffuse cube × (E + `gi_additional_env_light`) × the diffuse colour × occlusion × (1 − `gi_env_occlusion`), E = `env_brightness` + the lights' summed intensity at the pixel × `direct_light_env_ratio` (technical art's `lighting-support.md` L3, L5) | The same |
| Reflections | The area's specular cube at the surface's roughness, × E (1 + `gi_additional_env_light`) × occlusion, capped at 10 | The same |
| Occlusion | The material's textured AO and bent normals, times the cascades' open share on the cube light | The material's alone |
| Shadowed contact | The four maps a frame, the screen-space march of the tiled point lights and the player's light, the bent-normal contact shadow per light | The same (smaller maps: `shadow_type` Low) |
| Bounce and emissive light | The cascades: every lit surface's direct diffuse × `gi_multiplier` + its emission × 20, one frame late; the sky only above `gi_env_occlusion` 0 | None |
| Effects' light | Their own lights (their objects' `Lights` blocks), and what their pixels feed the cascades | Their own lights |

No SSAO on either (technical art's L3). No gradient ambient, no `RenderSettings` ambient, no `RoomBounce`, no
`BounceLights`' fake bounce, no `RoomReflections` or per-room probes: all are retired (L3, L5). The cubes are ours,
baked by `CubemapBake` from the zone's image, never PoE2's pixels: PoE2's numbers, formats and methods may be copied,
its assets never. Cost on the Default bundle: +0.37 to +0.47 ms on the RTX 5070 Ti, 1.10 to 1.42 at the recommended GPU,
against technical art's `budgets.md` 3.0 line and its 2.0 target (`radiance-cascades.md` §6).

## 2. Designing for GI off

**GI1. Direct light carries the zone; bounce only improves it.** Paths, exits, fight spaces and monsters read with the
key, the practicals, their shadows, ambient and occlusion alone. This is a rule of the project (technical art's L7;
`poe2-model.md` PM11). GI is used for three things only: filling shadow with coloured bounce, grounding, and letting
bright things light what is round them. Never for the key of a space, never to make a path visible. The limit to those
three uses is our own reasoning from how GGG lights PoE2, not tested.
*Check:* RD20: the GI-off capture set passes the hard checks on its own.

**GI2. With GI off the ambient is the cube's, and occlusion has to come from somewhere.** PoE2 itself shows this: with
its GI off the floor doesn't move, the unlit surround gets brighter and less of the frame is near black (measured on the
director's PoE2 capture pairs: `Docs/Studio/research/lighting/G_capture_measurements.md` §5; `poe2-model.md` PM12). Our
GI-off is PoE2's: the area's diffuse cube with the material's occlusion alone (`radiance-cascades.md` §3). So the GI-off
zone needs two things (our own reasoning from that measurement, not tested beyond the round below):
- a cube ambient low enough that the surround still falls away from the floor (RD3, RD4): a dark cube for a dark zone, a
  low `env_brightness`, and `direct_light_env_ratio`, which lifts the ambient only where lights already reach and so
  keeps the surround dark round each pool. The cube's directions hold floors and tops, walls and undersides apart, as
  the retired gradient did. `gi_env_occlusion` at 1 takes the flat cube diffuse away on both bundles (read from the
  client 0.5.5.10: it is a plain uniform, not under the GI macro), so an area at 1 has no ambient on Low at all;
- its own grounding: the materials' own AO and bent normals, the key's shadow, the screen-space march of the tiled point
  lights and the player's light, and the bent-normal contact shadow per light (both bundles). Neither bundle has
  screen-space ambient occlusion (§1).

*Check:* M2 and M3 on the GI-off frames (Low, and the Default bundle at `screenspace_effects` 1): the floor-edge gap and
the frame's near-black share inside the zone's bands.
**Measured on the Waterlogged Culverts lighting test** (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`; its
round 6, `Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/tonemap_none.md` §5): taking SSAO off moved
the play floor's rows by a tenth of a point at most and the frame's by a quarter. On placeholder surfaces lit mostly by
direct light it grounded almost nothing; the dressed slice, with the kit's own AO, is the real check.

**GI3. Indirect light in layers, each of which can be switched off** (our own reasoning, not tested): the area's cube
ambient (`env_brightness`, `direct_light_env_ratio`, `gi_additional_env_light`), then the material's occlusion, then the
cascades at `screenspace_effects` 2. The zone must read at every step down. A large fire's bounce is the cascades'
(GI13), not a second light placed under it.
*Check:* the GI-off pair at `-perf-option screenspace_effects=1`; the cube's terms by their area keys (an override of
the zone's file at `env_brightness` 0 and `gi_additional_env_light` 0, which the patch adds to the diffuse brightness
apart from `env_brightness`, then `direct_light_env_ratio` 0); captures of each step for the zone's darkest fight area.

## 3. The rules a screen-space GI puts on a zone

These apply to any screen-space GI, PoE2's included. They were written before the technique was chosen, so their cost to
the art was known first; the limits themselves are GGG's own statements (`poe2-model.md` PM9, PM10). Sannikov's own demo
clips show each one (`Docs/Studio/research/lighting/F_video_notes.md`, the GI clips part, rows S1 to S11). **They are
the rules of the Default bundle's GI.** The **Walk** and **Rig** lines under a rule say what technical art's walk (19
Nov 2026: `Docs/Studio/tech/rc_stages_3_4_check_r1.md` §3) and lighting's rig pair on the Culverts' test (19 Nov 2026:
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/gi_pair.md`) measured **on the proof-era cascades, at 4
and 4 with no multiplier**, before PoE2's own replaced them. Those lines are measurements unless they say otherwise. The
technique is the same family, but PoE2's traces direct diffuse × `gi_multiplier` and emission × 20 where the proof
traced the whole picture, so its bounce and emissives are much stronger: the numbers are leads until the zone's pair is
shot again on the rebuilt frame. The Culverts' pair on file (`gi_pair.md`, `gi_pair.json`) is still the proof-era one.

**GI4. Light must be on screen to count.** A brazier just outside the frame gives nothing, and its bounce appears as it
scrolls in: in Sannikov's July 2018 clip an alcove goes from warm orange to near black in 0.4 seconds as its emitter
slides mostly off the frame, and only the floor beside the sliver still in view keeps light. Place a bounce source and
the surface that receives it so both sit inside the camera's view from the walk; never rely on a hidden source to fill a
visible wall.
*Check:* walk a light across each screen edge; nothing a fight area's read depends on changes as it leaves.
**Walk: confirmed.** Case 1's four exits move the fight floor's added light by 0.36 at most and never in a step over
0.28: the loss is graceful and nothing pops.

**GI5. Emissive area, not emissive points.** A light the size of a torch flame or a glowing pool resolves; a spark of a
few pixels is the stated failure (Sannikov, in his 2026 engine talk: "single pixel lights are still a bit problematic").
So every small bright source keeps a real light, and big emissive surfaces (lava, a glowing pool, a large spell) are
what the GI is for.
*Check:* every source under about 0.3 m across has a light in its object's `Lights` block (technical art's `lights.md`
§3).
**Walk: confirmed.** The 2 cm spark adds nothing (its ring's largest step 0.03, no crawl). The test rig kept a light on
every small source (candle, lantern, wall lamp, beacon), and with the cascades on their reach views' floors moved by
−0.03 to −0.28 (`gi_pair.md` §2): their pools are their own lights', as the rule wants.

**GI6. Occluders the camera can't see don't shadow the bounce.** The camera sees floors and wall tops. A wall's hidden
face and anything under an overhang are unknown to it, so bounce can leak through a thin wall or vanish behind a tall
prop. Thick walls hide most of it; overlapping levels are the risk.
*Check:* §5's thin-wall and pillar cases (4, 5).
**Walk: confirmed, with its cost measured.** The thin wall's dark side darkens (−0.28, and −0.49 turned): no light
through it. **What the frame cuts off or hides cannot block:** under the arch the floor reads 0.33 too open (case 4c,
inside its ±1.0), since the camera sees the beam and not that its legs join it, and the opacity sweep's remaining misses
sit where the frame cuts the walls off. So an arch, a bridge or an overhang the walk passes under shows a third of a
point of bounce under it that a closed room would not: never place a fight area's read on the dark under one.

**GI7. One occlusion, not two.** The GI pass supplies the near-field occlusion, so there is no screen-space ambient
occlusion on either bundle; material occlusion stays (PoE2's own occlusion comes out of its GI pass: `poe2-model.md`
PM9). **PoE2 has no screen-space ambient occlusion in the game view**, as technical art read in the client's shaders
(`Docs/Reference/PoE2/rendering/10-global-illumination.md` §10.8.3; the earlier shader notes,
`Docs/Studio/research/technical-art/G_poe2_renderer_shaders.md` §2 and §6 item 20, and `F_poe2_gi_shaders.md` §9): its
occluded light is the GI's visibility, the material's textured AO, bent normals and the screen-space shadows. Our SSAO
was dropped for the same reason: the game's occlusion comes from the GI and the materials. That is a project-wide call
on the look, the director's.
*Check:* a corner capture on the Default bundle and at `screenspace_effects` 1: no double darkening, and no corner that
only the GI grounds (GI1).
**Settled.** Neither bundle has SSAO, so the cascades' open share is the only screen-space occlusion, on the Default
bundle; there is nothing to darken twice.

**GI8. One source of spell light: the effect's own.** PoE2 lights a spell's surroundings with the spell's own light, the
same with GI on and off (measured on the director's recorded spell pair: §5). Ours does the same: an effect carries its
own lights in its object's `Lights` block, which the effect's maker writes (the older effect light pool,
`EmissiveLightPool`, retires once the blocks replace it), gathered like every other light on both bundles, and its
pixels feed the cascades on the Default bundle (GI13). There is no pooled light to scale per bundle.
*Check:* M1 on the floor region under the effect stand-in on both bundles: within the band of each other.
**Walk: changed into a rule. Effects light walls, not open floor.** An effect's glow bounces onto the walls it faces and
adds next to nothing to the open floor round it (`Docs/Studio/tech/rc_proof_stage2_part2.md` §3): case 7's flash puts
0.29 of a point on the floor 1 m away, under the half point that has a timing. **So an effect that should pool light on
the floor carries its own light on both bundles**, as PoE2's spells carry real lights (§5), and the cascades don't light
the floor a second time. **Rig:** the effect views with their own lights on moved the play floor by −0.02 to +0.05 with
the cascades on (`gi_pair.md` §2), inside this rule's band.

**GI9. Judge response as well as stills.** PoE2's GI has no lag. Anything that accumulates over frames is judged on a
fast effect, frame by frame (§5).
*Check:* the response test (§5): a bounce at most one frame behind its source, on and off.
**Walk: confirmed.** No history and no fade; the flash and the carried torch put under half a point on the floor, so
neither has a timing to fail.

**GI10. An effect's bounce reaches about a quarter to half a screen, and stops at what stands in its way** (seen in
GGG's 2018 preview clip of PoE1's GI and point-light shadows). Size effects and the gaps between pools knowing that.
*Check:* §5's spell flash (case 7) and the response test.
**Walk: confirmed, read in float.** In the black room the glowing monster's light falls from about 1e-3 to 1e-5 over 350
to 700 px from it and nothing cuts it off; an 8-bit capture loses it at 211 to 518 px. Judge reach on the float read or
a lifted view, not the bare capture.

**GI11. Soft is the look.** This family of GI gives soft indirect shadows; don't write a spec that needs crisp ones.

## 3a. Placing lights and emissives in a game lit PoE2's way

Technical art read PoE2's GI from its client's shaders (build 0.5.5.8:
`Docs/Studio/research/technical-art/F_poe2_gi_shaders.md`, "the shader reading" below), and the game's GI is the port of
those shaders from build 0.5.5.10 (technical art's `radiance-cascades.md`). What follows is what those numbers mean for
placing lights and emissives, from the reading's part for lighting (its §13). They describe PoE2's GI, which is ours on
the Default bundle; the **Walk** and **Rig** lines are §3's leads. GI1 stands either way: every zone reads with
`screenspace_effects` below 2. In each rule, the fact about PoE2's GI is read from the shaders, at the section of the
shader reading named; what it means for a zone is our own reasoning from that fact (the reading's §13 item named), not
tested unless a Walk or Rig line says so.

**GI12. The GI sees lit pixels, not lights.** A light gives bounce only through the surfaces it lights on screen; where
the light sits doesn't matter to the GI, and a light whose lit surfaces are off screen gives nothing (read from the
shaders: §5, §8.1; our reasoning from it: §13 item 1). GI4 is the same limit seen from the zone's side.
*Check:* GI4's check; §5's case 1. **Walk: confirmed** with GI4.

**GI13. An emissive feeds the GI twenty times its value; a lit surface `gi_multiplier` times its light.** Every surface
writes a second target in its colour pass: its lit direct diffuse × the area's `gi_multiplier`, plus its emission × 20,
one frame late, with no ambient, specular or second bounce in it (read from the shaders: §8.1; built so in ours:
`radiance-cascades.md` §1, §2; `GiFrameTests`). An unlit material in buckets 13, 17, 21, 22, 24 or 25 writes PoE2's
full-bright light, (albedo + emissive) × alpha × 20 (the `SG_Unlit` template), so an unlit glow lights its surroundings
too. So an emissive at e feeds the GI like a white surface under a light of 20e / `gi_multiplier`: at the registration
default of 10 an emissive at 0.5 matches a white surface in full light, at the files' median of 2 an emissive at 0.1
does (our reasoning: §13 item 2). An emissive's value is a lighting control as well as a bloom one, and a bright
emissive decal or pool will light a room. The material's emission is environment art's decision; its strength against
the zone's lights is lighting's to judge.
*Check:* on the Default bundle, the floor round each emissive at its material's value against `screenspace_effects` 1
(M1, added); none outshines the way on (RD9).
**Rig: passed on the proof** (emissives at 2.0 for the flames and 1.5 for the beacon, each source alone in its reach
view: the floor's median moved by −0.03 to −0.28, the beacon's own view by −0.23; `gi_pair.md` §2). The proof traced the
whole picture at no multiplier; under PoE2's × 20 the same emissives feed the GI far harder, so this has to be measured
again on the rebuilt frame.

**GI14. Size on screen times brightness is the dial, not range.** The cascades reach across the whole screen and have no
falloff setting: light thins with distance only because the source looks smaller from farther away. To make an emissive
light less far, make it smaller or dimmer (read from the shaders: §4, §8.1; our reasoning: §13 item 3). This is GI10's
reach seen from the source's side.
*Check:* each GI-carrying emissive's size and value are named together when lighting states what it needs of one (the
material and its size are environment art's decisions; lighting states the need and the measurement); a pool that
reaches too far is fixed on its material or its size, not in the zone's area file.

**GI15. Dark albedo bounces little, so in a dark zone the emissives carry the GI. The zone sets its
`global_illumination` keys.** A lit surface sends on its albedo times its light times `gi_multiplier`; a dark, gritty
floor returns a few percent. PoE2's answer is the per-area multiplier, turned up where the key is weak (median 3 at
night, 2 by day, 1 indoors, read from PoE2's area files: `Docs/Studio/research/lighting/H_poe2_area_settings.md`;
`poe2-model.md` PM30). It lifts lit surfaces' bounce only, not emissives' (read from the shaders: §8.1; our reasoning:
§13 item 4). As built (`GiAreaSettings`; `radiance-cascades.md` §4), the area file's `global_illumination` section holds
these keys, with the defaults the client 0.5.5.10 registers (`Docs/Studio/tech/rendering_design/05-gi-fog.md` §5.3):
- `gi_multiplier`: the lit surfaces' feed. **An unset key takes the registration default of 10**, five times the files'
  median of 2 (460 files; 0 to 15), so **a zone always writes it**;
- `thickness_angle`: the slab every depth sample stands for, 50 units (0.5 m) by default (GI21);
- `gi_env_occlusion` (0 to 1, default 0, median 1 in the 93 files that set it): the sky reaches the cascades only above
  0 (GI19), and the flat cube diffuse is scaled by (1 − it) on both bundles (GI2);
- `gi_self_lighting` (default off): the probe's own pixel as its initial radiance, and the linear evaluation;
- in `environment_mapping`, `gi_additional_env_light` (default 0.3), which adds to the cube light and the sky.

Dead, registered by nothing: `ambient_occlusion_power`, `indirect_light_area`, `indirect_light_rampup`.
*Check:* the zone's area file writes `gi_multiplier`, `thickness_angle` and `gi_env_occlusion`, and the lighting spec
(`templates/lighting_spec.md`) says why from a GI-on and GI-off pair of the zone's darkest fight area.
**Rig (proof-era, a lead):** the proof's cascades had no multiplier and acted as 1, PoE2's own median for the zone's
kind: of its interiors with no sun 1 (16 files; 1 to 6) and of its interiors with a sun 1 (read from PoE2's area files:
`H_poe2_area_settings.md` §4, tables T5a and T5b). In the darkest fight area they moved the play floor by 0.00 and −0.10
and the walls no light reaches by 0.00, and added light only to walls a lamp or the player's light already lit (+1.23 in
seed 1; `gi_pair.md` §3). A multiplier over 1 scales exactly that, the lit surfaces' bounce: it lifts the surround round
each pool, which §5's look criterion and RG17 keep dark, and buys nothing on a floor no light reaches. The Culverts'
area file (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/area/waterlogged_culverts_test.env`) writes its own
value, and the pair has to be shot again on it; a zone that wants more than its kind's median argues it from its own
pair.

**GI16. An effect's bounce is trimmed on the effect.** PoE2 scales what each effect feeds the GI (0 to 2, a colour, or
an override). An effect that looks right but floods the room, or one that should light more than it glows, is fixed on
the effect, not by changing the zone (read from the shaders: §8.2; our reasoning: §13 item 5). The effect is its
maker's; lighting states the need for the trim, naming the effect and what it measured.
*Check:* no zone's rig is changed to make up for one effect's bounce; the stated need names the effect.

**GI17. Effects light what is behind them on screen.** A spell in the air lights the floor under it as if it lay on that
floor; over a pit or a far backdrop its light lands far away or nowhere near. Effects that carry GI stay close to the
ground or to the walls they should light (read from the shaders: §8.4; our reasoning: §13 item 6).
*Check:* §5's spell flash (case 7), and the same orb shot over a drop.

**GI18. One frame late, no fade: flicker in an emissive is flicker in the room.** A one-frame flash lights the scene on
the next frame, for one frame; nothing smooths it (read from the shaders: §8.3; our reasoning: §13 item 7). A light's
style string (`rig.md` RG10) flickers the room through its pool and its emissive flickers it again through the GI: the
bound on flicker holds for both. A one-frame lag is the director's call (§5).
*Check:* the response test (§5); the floor's `pixel_step_p95` under a light with a style string other than 0 and its
flickering emissive, on the Default bundle.
**Walk: confirmed** with GI9 (one frame late, nothing smoothed). No light in the test rig flickered, so the second check
has not been run.

**GI19. Off screen is the cube map, and it must match the zone.** What the GI can't see comes from the area's cubes. A
cube that matches the zone (a dark cave, an overcast sky) is what stops bounce popping at the screen's edge. With the
flat ambient turned down (`gi_env_occlusion` toward 1), PoE2's usual setting where an area sets it, the cube light
reaches surfaces only where geometry lets it: open floor is brighter than the foot of a wall or the underside of an arch
(read from the shaders: §6.3, §9; our reasoning: §13 item 8). As built: the sky enters only cascade 5, from the
**specular** cube at mip 3, 20 samples a sector, × `env_map_intensity` = (`env_brightness` + `gi_additional_env_light`)
× `gi_env_occlusion`, so at the default `gi_env_occlusion` 0 no sky enters the GI (`radiance-cascades.md` §1, §4). Each
key binds one diffuse and one specular cube, the blend's heaviest name, with no cross-fade between areas (technical
art's L5). The cubes are the zone's look data, baked by `CubemapBake` from the zone's own image, set dark for an
underground zone (`toolbox.md` TB8a is the same lesson for reflections).
*Check:* a walk past each screen edge on the Default bundle; GI2's floor-edge gap on the GI-on frames.
**Walk: confirmed on the proof** (its sky was the ambient probe six ways): case 1 showed no pop at any edge. **Rig:**
the floor's gap over its edge held or widened on the GI-on frames: five views that missed the gap's band by under a
quarter of a point with GI off passed with it on (`gi_pair.md` §4).

**GI20. Occlusion follows ambient.** The GI's occlusion, its open share, dims the cube light and nothing else (technical
art's L5). In a zone lit mostly by direct lights it shows little; in an ambient-led zone it does most of the grounding.
The black point in a corner is the cube ambient times this occlusion times the material's own AO (read from the shaders:
§9; our reasoning: §13 item 9). So a corner too black or too grey with the GI on is trimmed at the area's cube terms
(`env_brightness`, `direct_light_env_ratio`, the cube's image: lighting's), not the grade (`grade.md` GR6). They are the
same on both bundles: a trim for the GI-on frame shows on Low too, where the open share is 1.
*Check:* GR6's black point read on the darkest capture with the GI on and with it off.
**Rig (proof-era, a lead):** with the cascades on, the void fell by up to 0.81 of a point and the walls no light reaches
by up to 0.79; nothing in the frame brightened but walls a light already reached. The occlusion also took the dimmest
floor, about 2.3 points at the edge of the player's light 4 to 6 m from the feet, under the near-black line: the floor's
near-black share rose by up to 2.2 points of share and passed the 5% band in six views of 39 (`gi_pair.md` §4). The
Culverts' darkest capture kept its p5 (1.1 against 1.1). The floor is placeholder at a quarter of mid grey; the dressed
slice measures it again.

**GI21. Only what the depth buffer holds can block.** Particles, transparent surfaces and anything faded out for the
camera don't shadow the GI. Thin opaque things do, as slabs of the area's thickness: a high thickness gives rails and
bars broad indirect shadows, a low one lets light under walls. It is one number per area (read from the shaders: §5; our
reasoning: §13 item 10; `poe2-model.md` PM30). GI6 is the same limit; a roof faded for the camera blocks nothing where
it is faded out.
*Check:* a pillar, an arch and a thin wall at the zone's `thickness_angle` on the Default bundle (§5's cases 4 and 5).
**Walk: confirmed** with GI6: what the depth buffer doesn't hold doesn't block (the arch's floor, the frame's cut
edges). The slab is the area's `thickness_angle` (default 50 units, 0.5 m; GI15), no longer one game-wide setting.

**GI22. Indirect light is soft by construction: ask direct lights for shape.** Cascade 0 has 4 directions, and a
source's light arrives as a blur the size of the cascade that covers its distance. Tiny bright sources are averaged in,
not lost, but never give a crisp indirect shadow (read from the shaders: §4, §5; our reasoning: §13 item 11). This is
GI11 from the files. GI5 still stands: a small source isn't lost to the GI, but it gives no shape, so it keeps a light
of its own where its light should read.
*Check:* GI11's: no spec asks the GI for a crisp shadow.

**GI23. No reflections from the GI.** The cascades' specular is written but disconnected in this build, so wet floors
and metal get highlights from the cube map and from real lights only. A spell that should glint in water needs a light
(read from the shaders: §7.4; our reasoning: §13 item 12).
*Check:* on a wet-floor capture under an effect stand-in, the glint comes from a light (it goes with the light switched
off in the Rendering Debugger).
**By construction:** our cascades feed the surfaces' diffuse only (through their occlusion and emission;
`radiance-cascades.md` §2), so the rule holds as PoE2's does.

**GI24. Some materials opt out.** Materials on PoE2's "basic" shadow path get no bounce and full ambient (read from the
shaders: §7.3; our reasoning: §13 item 13). And PoE2's shader builder gives the GI by a material's blend mode alone:
buckets 4, 19, 20, 27, 28 and 32 to 37 get none, the multiplicative 14 and 23 read it and leave the target as it stood
(read from the client 0.5.5.10: `Docs/Reference/PoE2/rendering/10-global-illumination.md` §10.5.1; ours
`FrameOrder.HasGi`, `GiPassOf`; `radiance-cascades.md` §2). Which of ours sit on the basic path or in a NoGI bucket is
technical art's decision; lighting names any that read wrong, lit flat beside a bounced neighbour.
*Check:* a GI-on capture of the zone shows no flat-lit patch beside bounced neighbours.
**Built:** every surface lighting through URP's `UniversalFragmentPBR` reads the atlas and writes the second output (the
URP patch's hunk K), URP's own Lit included; `ARPG_BASIC_DYNAMIC_SHADOWS` and `ARPG_NO_GI` opt out, as the fog's marches
do. URP's Unlit, Simple Lit, particle shaders and VFX Graph write nothing: they are the placeholder effects', and an
effect's own shader writes PoE2's full-bright light once it is built.

## 4. The options, and which the game uses

Six options were set out, and they combine (`Docs/Studio/research/lighting/B_radiance_cascades.md` §3.6). What chose
between them is the property the director asked of the GI: same-frame response. A world-space GI smoothed over frames is
not the answer, and the two paid screen-space GI assets are declined.

| Option | State |
|---|---|
| 1. Screen-space radiance cascades | **Built as PoE2's own**, ported from the client's shaders, on the Default bundle at PoE2's options. It began as a proof of the technique on the old High tier at 4 and 4; those cascades are retired |
| 2. Adapt the one URP port found (`alexmalyutindev/unity-urp-radiance-cascades`, MIT, one author, URP 17.3) | Read as the proof's reference; superseded by the port of PoE2's own shaders |
| 3. Buy a screen-space GI asset | Declined: the director's call |
| 4. The free screen-space GI (`jiaozi158`, MIT) | Accumulates over frames, so it fails the same-frame property |
| 5. Unity 6.7's Surface Cache GI | World-space, diffuse only, smoothed over frames, no published cost: not the answer to the same-frame response asked of the GI. Nothing in this skill depends on 6.7 |
| 6. Pooled lights in place of GI | Not used any more: Low has no GI and no pool; effects carry their own lights on both bundles (GI8) |

One technique from outside the list, which is technical art's to weigh and not a GI: Diablo II: Resurrected masks its
ambient by where direct lights reach, in screen space, so unlit ground goes black (Kevin Todisco, GDC 2022, with
pseudocode on a slide). PoE2's `direct_light_env_ratio` does a milder form of it in the cube ambient (GI2), the opposite
of a flat ambient with GI off (`poe2-model.md` PM12), and it leans on the player's light.

The proof passed its acceptance walk (`Docs/Studio/tech/rc_proof_check_r1.md`, `rc_proof_check_r2.md`; on the game's own
path `rc_stages_3_4_check_r1.md`); the port's tests are technical art's (`radiance-cascades.md` §5), and its cost is
within the 3.0 ms line (§1).

## 5. The tests a zone's GI pair takes

The proof's acceptance walk was run with tools that were retired with the proof's cascades; the port is held by
technical art's tests (`radiance-cascades.md` §5). What a zone keeps is the walk's cases, shot on its own frames where a
rule's check names them, the response test and the look criteria.

**How a pair is shot.** The Default bundle, 1920 × 1080, the game camera as it ships (SMAA ULTRA, no TAA: TAA is gone),
PNG frames (a JPEG's blocks sit on a dark gradient: technical art's `profiling.md`), 30 a second. Each case is a pair
from one clip or position: GI off (`-perf-option screenspace_effects=1`) and on. Every capture records
`screenspace_effects` and `screenspace_effects_resolution`, because the second silently changes the GI's history (other
than 0 it turns on the re-projector's view-space match). Effects carry their own lights in both (GI8). Regions are boxes
or masks in a regions file, as `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/measure.py` (to be moved into
the game repo's Tools/) takes them; "added" is GI on minus GI off on the same frame, in points on `measure.py`'s scale.
Commands: `measure.py pair <off> <on>` for a still, `measure.py sequence <on frames> --baseline <off frames>` for a clip
(its per-layer `added_p50`, `added_largest_step`, `pixel_step_p95` and response timings), `Tools/perf/sparkle.py` for a
pan and, for banding, `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/previews.py` (to be moved into the
game repo's Tools/) as `previews.py views --lift 8`.

**The stand-ins.** The torch: a point light in a light-only object's `Lights` block at PoE2's wall torch's own values
(`metadata/terrain/maps/bastille/doodads/walltorch01_light01.ao`, copied in PoE2's keys and units, as PoE2's numbers may
be), on a wall 1.4 m up and 0.4 m off it, where PoE2's wall torch hangs; every PoE2 torch and lamp is a point light (152
in 150 files on the client 0.5.5.10: `sources.md`). The glowing monster: an emissive body with no light of its own
(no character has lights of its own, as in PoE2: a monster's glow is its identity, not its light). The spell: an
emissive orb half a metre up, with no light during the response test. The pillar: the test kit's 1 × 5 × 1 m pillar. The
arch: two pillars 2.5 m apart in the clear joined by a beam 1 m deep and 0.6 m thick whose underside is 3 m up. The thin
wall: 0.15 m thick, 3 m high, 5 m long.

**The cases.** Each has marks; every mark is a number against a line. The lines are our own working numbers, not
calibrated on a shipped zone: they were set from PoE2's pairs, the zone's bands and the technique's stated limits.

| # | Case | Set-up | Marks |
|---|---|---|---|
| 1 | A light scrolling off each screen edge | The camera follows the player away from the torch at run speed (3.9 m/s) until it leaves by each of the four edges. `floor_play`: the floor of the screen's middle half, beyond 2 m of the torch; `floor_near`: the floor within 2 m of it while in view | **a)** `floor_play`'s added p50 within ±1.0 point at every frame (GI1). **b)** On both regions, `added_largest_step` no more than a quarter of that region's largest added value, or 0.5 point if larger: the loss is graceful (GI4) |
| 2 | A single-pixel spark | An emissive sphere 2 cm across with no light, still for 2 s, then drifting at 0.5 m/s. `floor_ring`: the floor 0.5 to 2 m round its path | **a)** `added_largest_step` at most 0.5 point. **b)** `pixel_step_p95` at most 1.0 point over GI off's. Its bounce may be absent (GI5) |
| 3 | A slow pan; a one-pixel jitter | A pan at 1 m/s for 4 s; ten positions each shot again with the camera moved by one pixel. Crops: plain floor, a wall foot, the arch's floor | **a)** `sparkle.py`'s top-1% change on each crop at most 2 luma levels over GI off's. **b)** Every region's added p50 differs between the two shots of a position by at most 0.5 point. **c)** Held still for 30 frames: `pixel_step_p95` at most 0.5 point over GI off's |
| 4 | The player behind a pillar, and under the arch | `player` box; `pillar_foot`: a 0.5 m band round its base; `under_arch`: the floor between the arch's posts | **a)** The player's `stands_off` and `thumb_stands_off` (M5) fall by at most 1.0 point. **b)** `pillar_foot`'s added p50 at most +0.5. **c)** `under_arch`'s added p50 within ±1.0 (GI6) |
| 5 | A thin wall lit on one side | The torch 1 m from one face, 1.5 m up; shot with the lit face toward the camera and turned 180°. `dark_side`: the floor 0 to 1.5 m from the other face's foot | `dark_side`'s added p50 at most +0.5 in both turns (GI6). Darker is allowed |
| 6 | A wall top next to a lit floor | A kit wall along the edge of a lit pool. `wall_top`; `floor_lit` | `wall_top`'s added p50 at most +1.0 and its p95 at most +2.0 |
| 7 | A spell flash of a few frames | The response test's flash | As the response test |
| 8 | A black room with one emissive | Every light off, the player's light included, the cube ambient at 0 (an override at `env_brightness` 0 and `gi_additional_env_light` 0), the glowing monster still in the middle; 30 frames. `near_floor`: 1 to 3 m from it; `far_floor`: beyond half a screen | **a)** `far_floor`'s p95 at most 1.0 point. **b)** `pixel_step_p95` on both at most 0.5 point. **c)** No step contour in the falloff on `previews.py views --lift 8` (by eye) |
| 9 | A fully lit room | The key, every block light, the torch, the player's light, and an effect with its own light flashing | **a)** The frame's p95 added at most +1.0. **b)** The near-white share (over 98) and over-90 share rise by at most 0.001. **c)** The floor's p50 within ±1.0 |

**The response test.** A 0.2-second spell flash (six frames at 30 a second: the orb with no light) and the torch carried
by the player at run speed across a fixed floor box. `measure.py sequence <GI-on frames> --baseline <GI-off frames>`
with `floor_near` (the floor 1 m from the orb, or the box on the torch's path):
- **the flash**, against `--reference effect:p95`: `floor_near`'s rise and fall lag at most **one frame** each, and its
  residue after the fall at most 0.25 point. PoE2's GI traces last frame's second output, and a one-frame lag is the
  director's call: one frame is the line itself, not a tolerance on it. Two frames is something accumulating, which the
  same-frame property rules out (§4). A bounce under half a point has no timing, and passes;
- **the torch**, against `--reference floor:p50@baseline`: the added light's centroid lag at most one frame, and its
  residue after the fall at most 0.25 point.

**By number, and by eye.** Every mark above is a number against a line: whoever shoots the pair measures it and writes
pass or fail for each. Two things are by eye: case 8's banding, and the readability checklist's eye rows. They go to a
judge working only from the captures and the numbers (`review.md` §1): this section as the rubric, the GI-off and GI-on
captures side by side and their lifted views, and nothing else.

**The look criteria: what GI must add to a zone that already reads without it.** From the director's PoE2 capture pairs
(`G_capture_measurements.md` §5), the GI is doing PoE2's job when, against the GI-off frame of the same view:
- the walkable floor's median moves by **no more than 1.0 point** either way (PoE2: 0.03 to 0.38). A point is the
  smallest step this skill tunes a zone by, and about two and a half times PoE2's largest move in those pairs;
- the unlit surround gets darker, not brighter (PoE2: edge medians fall by 15 to 50%);
- the share of the frame near black rises (PoE2: by a quarter to more than double) without the floor's near-black share
  passing its band;
- nothing the readability checklist passed with GI off fails with it on.

**What "the unlit surround" is.** This reading of the criterion is lighting's own, reasoned from the proof-era
measurements named here and not yet tested on PoE2's own GI. Beside a torch at PoE2's strength the walk's dim walls (L*
under 10 with GI off) gained +0.19 to +0.34 (`rc_stages_3_4_check_r1.md` §3, W2), and over 39 views of the light test
(`gi_pair.md`) **the walls no light reaches fell or held in every view** (−0.79 to 0.00), while only walls a lamp, the
key or the player's light already lit gained (up to +2.0, on 0.2% of a view's wall pixels). That is GI1's third use,
letting bright things light what is round them, not the surround getting lighter. So the criterion reads:
- **the unlit surround is the walls the GI-off frame leaves under 10 points** (`measure.py`'s scale; the edge layer
  split by the GI-off frame's own value), and **its median may not rise by more than half a point** in any view. Half a
  point is the capture's own repeatability: two GI-on captures of the same build differed on a wall median by up to 0.41
  in an effect view and 0.28 in a quiet one (`gi_pair.md` §5), so a line at exactly 0 fails on noise;
- **walls a light reaches are not the surround.** Their bounce is checked where any bright decoration is, by RD1 and RD9
  (GI13's check), not by this line;
- **over a zone's whole capture set the unlit surround falls**, as PoE2's pairs fall (edge medians −15 to −50%).

The proof's rig pair (19 Nov 2026) passed the surround line in every view; the floor's near-black share passed its 5%
band in six views (GI20), which the Culverts' test argues in `Docs/Act 1 scenes/waterlogged
culverts/30_light_test/lighting_spec.md` §8. Both have to be read again on the rebuilt frame.

**What PoE2's GI adds to an effect's light: nothing measurable.** The director recorded a fire wall and a lightning orb
in PoE2, in one dark room, with GI off and on (11 Nov 2026; measured in `G_capture_measurements.md` §5.1). The light
each spell adds to the floor is the same in both to within a point or two at every distance, with no wider tail, and the
spell casts the same shadows in both: PoE2's spells carry real, shadow-casting lights. So our GI is **not** required to
widen an effect's pool, and one that visibly does is doing more than PoE2's. (GGG's 2018 preview of PoE1's earlier GI
shows the opposite, a fire trail that lights a wall only with GI on. On our reading that was a game whose effects had no
lights of their own.) The numbers to match for a spell's own light, with GI or without, are from the same measurement:
about 8 points at half to one character height, 3 to 4 at one to one and a half, nothing past three. These are the
corrected distances: the first reading's were about 1.4 times too long.

**Cost.** Technical art's: within the 3.0 ms line on the recommended GPU, flat across scenes (`radiance-cascades.md`
§6). If a zone's cost moves with the number of effects, something other than the cascades is being measured.

## 6. What lighting writes

Building the GI, its tests and its cost are technical art's. The zone's area keys, its cubes' images, the look criteria
and the reading of the surround (§5) are lighting's.

A zone's area file (`templates/area.env`) holds its `global_illumination` keys (GI15) and its `environment_mapping`
section: the diffuse and specular cube names (cubes baked by `CubemapBake` from the zone's own image), `env_brightness`,
`direct_light_env_ratio`, `hor_angle` and `vert_angle`, `solid_specular_attenuation` and `gi_additional_env_light`
(default 0.3); `water_specular_attenuation` is dead. Lighting the dressed zone captures the Default bundle and its
GI-off pair at `-perf-option screenspace_effects=1`, and the Low bundle on its own (`RenderOptions.ApplyBundle`;
technical art's `quality-tiers.md` §1).

The GI is technical art's system: where a zone's pair shows a fault of the GI itself (a material lit flat beside bounced
neighbours, GI24; a cost that moves with the number of effects, §5), lighting states the need with an acceptance test
that is a capture or a number.

**Not yet measured on PoE2's own GI.** The Walk and Rig lines of §3 and §3a and the surround reading of §5 were measured
on the proof-era cascades. The Culverts' GI pair (`Docs/Act 1 scenes/waterlogged
culverts/30_light_test/validation/gi_pair.md`, `gi_pair.json`) has to be shot again on the rebuilt frame before any of
those numbers is relied on.
