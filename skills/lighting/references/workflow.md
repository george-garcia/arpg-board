# How a zone is lit: the order of work

Lighting does three kinds of work on a zone. It writes the zone's **targets** while the zone is still a greybox. It
**reads the layout and the dressed zone** for what the light will need from them. And it **lights the dressed
zone**. What each is made from, the order inside each, and what the finished lighting consists of are below.

## 1. What the work is made from

- The zone's brief (`Docs/Act 1 scenes/<zone>/00_brief.md`): the zone's story comes from it alone (`scope.md` §5).
- **The layout:** the level spec (beats, cues, checkpoints, arena), the zone's terrain files in PoE2's formats (its
  rooms with their points and sectors: what a light hangs on, since every load lays a new seed; `rig.md` RG11), a
  few seeds' layouts, game-camera captures with the 1.8 m figure, the NavMesh plan.
- **The dressing:** the art bible's value band and palette intent, environment art's kit description (its light
  sockets), the look-development images (mood images, the target image), the materials flagged wet or emissive, the
  dressed captures.
- **The rendering systems,** as technical art's references describe them: `lights.md` (blocks, falloff, the gather,
  the player's light, the pick of four maps, the screen-space march), `fog.md` (the area's fog march),
  `post-chain.md` (exposure, bloom, the grade, the vignette), `radiance-cascades.md` (PoE2's GI on the Default
  bundle; how to shoot a GI-off pair), `quality-tiers.md` (the options and the two bundles), `lighting-support.md`
  (L1–L9), `budgets.md`, `constraints.md`, `profiling.md`, `water.md`, `occlusion.md` (the roof fade, the
  outline); the capture and profiling harness. The design behind them is
  `Docs/Studio/tech/rendering_design.md` and its parts; where ours differs from PoE2 is
  `Docs/Studio/tech/rendering_differences.md`.
- **The game's rules:** `Docs/ArtStandards.md` §1 to §3, `Docs/Engineering.md` §5, §7, §9, §10.
- **The research:** `Docs/Studio/research/lighting/` (the notes on GGG's lighting, radiance cascades, URP, lighting
  craft and the game as it stood, `F_video_notes.md`, `G_capture_measurements.md`, `H_poe2_area_settings.md`, the
  frames) and the director's PoE2 captures (`sources.md`); technical art's two readings of PoE2's shaders
  (`Docs/Studio/research/technical-art/F_poe2_gi_shaders.md`, `G_poe2_renderer_shaders.md`), whose parts for
  lighting are in these references.

## 2. Targets, while the zone is a greybox

**PR1. Targets are written before any art exists.** Mood comes from lighting and colour first and the art is set up
to fit it (GGG's own account: `poe2-model.md` PM17), and a lighting artist's first pass happens at grey box: broad,
fast, to fix each space's focus and mood (a working lighting artist's method, from the craft research). The targets
(`templates/targets.md`) are an early output: they inform the layout and the art and never change them.

1. **Read** the zone's brief, the layout as it stands (the level spec, the terrain files with the rooms, points and
   sectors a light can hang on, a few seeds' layouts, the game-camera captures), and the reference zones that fit
   (`reference-zones.md`).
2. **Mood line and place in the act** (targets §1, §2). What the game's pages don't settle about time, weather and
   what happened here is the director's to say; don't invent story. Place the zone on its act's arc: darker or
   brighter than the zones either side and why, and the key device it has that they don't. The zones either side
   are read from their own lighting targets where they exist, never from their briefs' story; where they don't
   exist yet, the step is the director's to decide. PoE2's Act 5 steps its darkness with the story's geography and
   gives each neighbour its own key (`reference-zones.md` §1 pattern 11, §4a).
3. **Capture the greybox** at the layout's capture positions, under the review rig (`rig.md` RG12), for two seeds.
   These are the frames everything below is tried on.
4. **Try the key** (`rig.md` RG3): four or more directions and two heights on a fight area and a corridor run, with
   the stand-ins. Measure M2, M5 and M8. Keep the sheet.
5. **Write the value plan** (targets §5) from the zone kind's starting bands (`metrics.md` §2) and the mood. Where
   the zone should sit darker or brighter than its kind, say why.
6. **List the sources each space should allow** (targets §6). This is the part the layout and the kit act on, so it
   is concrete: which space, what kind of source, roughly where.
7. **The way on, palette, atmosphere, what must read where, budget** (targets §7–§11).
8. **Colour keys** (targets §12), one per beat, with the image generation skill's `mood-over-greybox` recipe over
   the greybox captures, each beside its greyscale. They show intent. They aren't decided looks, and study frames
   from other games never go to the image model as anything but style reference from the director's stills.
9. **Questions**, each with what it holds up: look questions are the director's (`scope.md` §3); what the layout
   or the kit must allow is level design's or environment art's decision (`scope.md` §2).

The targets are complete when every section of `templates/targets.md` is filled or marked open with whose answer
it needs, the value plan has its `bands.json` (`templates/bands.json`), and the key candidates are laid side by
side where they differ in look.

## 3. Reading the layout and the dressed zone

**PR2. A reading raises constraints from lighting's craft; it never scores another craft's work.** A finding is
serious only where a written rule is broken or the lighting becomes impossible. What to look for is in `review.md`
§3. Each finding says where, what is wrong, why (the rule's ID) and a proposed fix. Read the captures before the
spec, cold (a working lighting artist's habit, from the craft research).

For the dressed zone, also light the dressed captures' scene with the review rig and measure the value band: what
light can and can't fix is clearest from numbers (`review.md` §3).

## 4. Lighting the dressed zone

Inputs: the dressed zone, its art bible's value band and palette, the kit's light sockets and the
look-development images, the layout, the targets, technical art's references. A zone's lighting is data, PoE2's:
its area file (`templates/area.env`, PoE2's `.env` keys; `rig.md`) and its objects' `Lights` blocks
(`templates/object.lights.json` beside each prop; light-only objects on the layout's named features where
`templates/light_objects.json` hangs them: `rig.md` RG11), read by the zone's lit scene, never placed by hand in a
generated scene (`Docs/Engineering.md` §7; technical art's `lights.md` §3, `lighting-support.md` L9).

**PR3. The order of the work.** Start broad and work down; fewer lights pushed harder; keep the references open
(working lighting artists' method, from the craft research). Each step has its check before the next begins.

| # | Step | What is done | Check before moving on |
|---|---|---|---|
| 0 | Look at it unlit, and lock exposure | The dressed scene under the review rig, and in the Rendering Debugger's lighting-only view, at every capture point. Then all lights off, the area file's `camera.exposure` set (PoE2's chain has no tone curve: `grade.md` GR4), and the darkest value defined, **before** any light is tuned (from the craft talks in `Docs/Studio/research/lighting/F_video_notes.md`) | The value band holds under neutral light; if not, the materials are environment art's to change, not something light fixes (`review.md` §3). Exposure isn't touched again until step 6 |
| 0a | The scene's own lift | The area's two cubes, which light every surface before any light does: `environment_mapping`'s `env_brightness`, `direct_light_env_ratio` and `gi_additional_env_light` (default 0.3), and the cubes baked from lighting's image (`CubemapBake`; technical art's `lighting-support.md` L5) | A capture with every light off, `env_brightness` 0 and `gi_additional_env_light` 0 (or the cubes unbound) reads black on the floor: the additional term is added to the diffuse brightness apart from `env_brightness` (the URP patch's `ArpgEnvironmentLight`, `_ArpgCubeBrightness.w`); then the cubes back at their values, the darkest value read again |
| 1 | Key | The area file's `directional_light`: `phi` and `theta` at the targets' direction (world radians), colour, `multiplier`, `penumbra_*`; its shadow; the `clouds` section (an area that leaves it out draws clouds at `clouds_intensity` 0.9) | M8: where the lit floor is, per fight area and per seed; `rig.md` RG4 |
| 2 | Practicals, on the Low bundle | Each object's `Lights` block, mount by mount, under PoE2's falloff (radius M; `rig.md` RG7); light-only objects for the way on (RG11). No shadow flag yet (`rig.md` RG13) | RD6, RD7, RD9 on the Low bundle; `LightGather.WriteReport()`: no light the zone needs dropped, none past 256 tiled or 31 dynamic, and only `usage_frequency` 0 lights drawn on Low (`budget.md` LB1, LB3) |
| 3 | The player's light and the ambient | The area's `player_light` colour and intensity (the light itself is PoE2's: `rig.md` RG17); the cubes' brightness last and lowest: darkness from falloff, not from a dim wash. No fill, rim or character-only light: PoE2's lights have no layers | RD3, RD4, RD11 with the stand-ins |
| 4 | Fog and atmosphere | The area's `screenspace_fog` keys and the weather attachment `area.player_environment_ao` names (a Material Variant of technical art's template where the zone's marches differ; march A for a low layer of mist: technical art's `fog.md` F3). It draws on both bundles and every light lights it | AT1: contrast lowered behind characters, never on them; the same read on both bundles |
| 5 | Post | Bloom, which has no threshold: everything blooms by its brightness, so it follows the emissives' HDR values and `hdr_bloom_radius` (`grade.md` GR7). The vignette is PoE2's fixed one, not the zone's (GR9) | GR1: the checklist still passes with post off, and switching post off doesn't change the lighting much: post is the last fifth of the look, not the look (from the craft talks) |
| 6 | Grade | `post_transform.texture`, PoE2's 16³ grade (GR8), then a last trim of `camera.exposure`; a region's or marker's area layer for rooms that differ (GR2, GR3) | GR6: the black point, measured; GR8 |
| 7 | Shadows | Which lights ask for a map (a spot's `casts_shadow`, a point light's `profile` 42), by what they do for play; the pick keeps four a frame by type then score round the camera's eye, the same on both bundles; every other tiled light, the player's among them, is marched in screen space (`rig.md` RG14) | RG14; `budget.md` LB2; RD19 |
| 8 | The Low and Default sets | The full capture set (`templates/capture_sheet.md`): the Low bundle is the GI-off set (`screenspace_effects` 1); the Default bundle runs the GI | The readability checklist on the Low bundle first, then the Default bundle (`templates/review_checklist.md`) |
| 9 | Rotation | One lit tile, eight ways | LH9 |
| 10 | Write it down | The lighting spec, the area file, the blocks and `light_objects.json`, the validation files | Every hard check in `review.md` §2 has its evidence file |

**PR4. A target image is fixed before work that costs many hours, and choosing it is the director's call.** Make it
with the image generation skill's `target-image` recipe over a game-camera capture of the dressed zone, after step
3, when the key and the pools are roughly right: a target painted over a wrong rig sends the work the wrong way.

**PR5. Fix light before detail, and one thing at a time.** When a step's check fails, change the light at that
step, not something later that hides it (RD22). The lighting spec's revision log names each change and the
measurement that moved.

**PR6. A lit zone is then looked at from three other sides and judged.** Level design's check that the layout still
plays and that the fight reads; environment art's, that the kit still looks as it was made; technical art's check,
which measures cost against the budget (`budget.md`). Then a judge working only from the captures and the numbers
scores it on the rubric (`review.md` §1).

## 5. What a finished lighting consists of

| Piece | Contents |
|---|---|
| The targets | Early: mood, the value plan and its bands, the key's direction and why, palette, the sources the layout should allow, what must read where, the open questions and whose each is (`templates/targets.md`, `templates/bands.json`) |
| The lighting spec | The area file's keys and why, the blocks, fog, grade and exposure, the cubes and GI, the gather's report per bundle, the Low (GI-off) version, departures, a revision log (`templates/lighting_spec.md`) |
| The area file and the blocks | The zone lighting definition as data: `<zone>.env` in PoE2's keys (`templates/area.env`, `templates/area_env.md`; a zone's goes under `Assets/Game/Art/Areas/<zone>/`, a folder no zone has made yet), one `<object>.lights.json` a lit prop or light-only object (`templates/object.lights.json`; environment art's prop, lighting's values), and a zone's `light_objects.json` for light-only objects hung on the layout's named features (version 2, `rig.md` RG11). The retired `lighting_rig.json` format is never used for a zone's lights |
| The target image | Made with the image generation skill's `target-image` recipe over a game-camera capture (PR4) |
| The captures | The dressed captures re-shot lit at the same game-camera positions: target beside current; the Low and Default bundles (Default with GI on, and its GI-off pair at `screenspace_effects` 1), each recording `screenspace_effects` and `screenspace_effects_resolution`; greyscale and the other views; a fight running with the stand-ins; the overview (`templates/capture_sheet.md`) |
| The validation files | The measurement tool's numbers for every capture, as files a judge can read; the readability checklist filled in; `LightGather.WriteReport()` per bundle (`templates/review_checklist.md`) |

**A lit zone is good when:**
- the readability checklist passes on the Low bundle and on the Default bundle, with a fight running;
- every measurement is inside the zone's bands, or the departure is written down and argued;
- level design's, environment art's and technical art's checks of the lit zone find nothing that breaks one of
  their rules, and technical art's cost check passes;
- a judge working only from the captures and the numbers scores it 8 or more, with no line `NOT ASSESSED`.

How dark the zone is, its target image and anything project-wide in its look remain the director's calls
(`scope.md` §3).
