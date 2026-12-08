# Lights: PoE2's object lights, its falloff, the frame's gather and the player's light

**Where the rest lives.** PoE2's own lights: reference §8 (`Docs/Reference/PoE2/rendering/08-lights.md`), its shadows
reference §9 (`Docs/Reference/PoE2/rendering/09-shadows.md`), and the later client reads in the same folder
(`19-stage-d2-reads.md`, "reference 19" below, and `20-stage-d2b-reads.md`); all client 0.5.5.10. What differs from PoE2
and why: `Docs/Reference/PoE2/rendering-ledger.md` §16 to §18. The design:
`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` (§4.2 to §4.5).

What it is for: a falloff finite at its source (PoE2's, on every light the game flags) and lights that are not on a prop
(an object that carries only a `Lights` block). Rules: `lighting-support.md` L1, L2, L9. No zone scene uses it yet (the
culverts' rig is still the zone kinds in the second half of this file), so a zone's frame is unchanged until one does.
The pick of four shadow maps is §7a, the screen-space march §7b, box lights §7c.

## 1. What it is for

Every new light is PoE2's: **an object's `Lights` block** (a lamp, a brazier, an effect's glow,
a light with no prop), or **the player's light**, which the area drives. A block light becomes a URP light with an
`ArpgLight` beside it, which writes the light the way PoE2's shaders read it, and **the patched URP light loop draws
PoE2's falloff** for it: a point light finite at its source and capped at 10 × its colour, reaching 2.45 median radii
for white; a spot linear in distance and in its cone. **One gather a frame** draws at most 256 point lights in the
order they came and 31 others, with no per-screen cap, priority or fade (PoE2 has none, so do not add one). A light the
game has not flagged (an older scene's, a scene-view light) keeps URP's own falloff.

## 2. Where it lives

| Part | Path |
|---|---|
| The block's format and reader, PoE2's keys and defaults | `Assets/Game/Core/World/Lighting/LightsBlock.cs`, `LightsBlockReader.cs` |
| A light's live record: states, turns, events, `on_death`, the random start | `Core/World/Lighting/LightLive.cs` |
| Style strings | `Core/World/Lighting/LightStyle.cs` |
| The falloff, the C# mirror of the shader | `Core/World/Lighting/PoE2LightFalloff.cs` |
| The gather's rule (256 tiled, 31 dynamic, quality, black, view) | `Core/World/Lighting/LightGatherRule.cs` |
| The player's light's maths | `Core/World/Lighting/PlayerLightMath.cs` |
| The PoE2 head beside a URP light | `Assets/Game/Presentation/Rendering/Lights/ArpgLight.cs` |
| An object's lights from its block | `Presentation/Rendering/Lights/ObjectLights.cs` |
| The frame's gather and its report, one a scene: it steps every block handed to it, then gathers | `Presentation/Rendering/Lights/LightGather.cs` |
| The player's light, driven by the area | `Presentation/Rendering/Lights/PlayerLight.cs`, through `EnvironmentSettings.SetPlayerLight` |
| The falloff in URP | the URP patch's hunk G (`Tools/urp/README.md`): `Runtime/PunctualLightFalloff.cs`, `UniversalRenderPipelineCore.cs`, `ShaderLibrary/RealtimeLights.hlsl` |
| Tests | Core: `PointFalloffTests`, `LightStyleTests`, `LightStateTests`, `LightsBlockTests`, `PlayerLightTests`, `LightGatherTests`; EditorTools: `PoE2LightRenderTests` (a render readback), `ObjectLightsTests`, `UrpPatchTests`; Python: `Tools/poe2/rendering_read/area/test_lights_blocks.py` |

## 3. How to use it

1. **Write the block** beside the object's prefab as `<object>.lights.json`. PoE2's keys and units: world units (1 = 1 cm), positions from the object or bone with **z down**
   (`[0, 0, -125]` is 1.25 m up), radians, linear colour. A vector is a JSON array or PoE2's own `"x y z"` string, so a
   value read from a PoE2 file goes in as it stands. The shape:
   `{ "disable_mesh_lights": false, "lights": [ { "light": "point_light", "bone_name": "LightSocket_flame",
   "usage_frequency": 0, "randomise_start_time": true, "style_speed": 6, "states": [ { "state": "lit",
   "default_state": true, "colour": [1.4, 1.1, 0.5], "position": [0, 0, -20], "radius": 350, "style": 1 },
   { "state": "out", "radius": 350 } ] } ], "animations": [ { "name": "open", "events": [ { "type":
   "LightStateEventType", "time": 0.19, "end_time": 0.42, "state_name": "lit" } ] } ] }`.
   Every state starts from PoE2's defaults, never from the state before it (black, straight down, `penumbra_dist` 0.5,
   `penumbra_radius` 0.01). A point light's `radius` is its **median radius** M: it reads about 0.2 of its colour at M
   and stops at M √(2 Σ|colour|). A spot's `radius` is its range, `umbra` its outer and `penumbra` its inner half-angle.
   `profile` 42 makes a point light ask for a shadow; a spot asks with `casts_shadow` (the pick of four draws them: §7a).
2. **Put `ObjectLights` on the object** with the block's TextAsset and the scene's `LightGather` (one a scene, its
   `View` the game camera; `ObjectLights.Set(block, gather)` from a builder); it makes the lights on their mounts when the object
   is built (a mount is the bone or empty `bone_name` names; `LightSocket_` empties stay as named mounts; an unknown
   name logs "Light has invalid bone name" and rides the object). A light-only object is an empty with only this.
3. **Game code turns states:** `ObjectLights.SetState(name, seconds)`, `Death(revive, seconds)` (a light with an
   `on_death` state turns to it), `AnimationEvents(animation, from, to, speed)` for an animated object.
4. **The player's light:** `EnvironmentSettings.SetPlayerLight(torch, gather)`; game code sets
   `EnvironmentSettings.PlayerLight`'s `LightRadiusPercent`, `Blinded` and `Alive` (a gameplay stat and two gameplay states).
5. **Read the report:** the scene's `LightGather.WriteReport()`: a line of totals, then one line a light: its path, kind, and
   `tiled`, `dynamic` or why it is off (`usage_frequency` above `light_quality`, black, out of view, past 256, past 31,
   past the 8 box-light slots).

## 4. What it does each frame

- **Step** (`LightGather.Update`, the scene's one loop over the objects handed to it): every block light moves its state turn and its style; its place,
  axis, colour × brightness and radius go to its URP light. A point light's URP range is its cutoff radius, so a dim
  style letter shortens its reach as PoE2's does.
- **Gather** (`LightGather.LateUpdate`, after every other script and the camera's follow): every `ArpgLight` handed to
  it, in the order it came; a point light with no shadow flag whose `usage_frequency` is not above the `light_quality` option
  (2 in PoE2's defaults, 0 on Low), not black and whose box meets the game camera's view is tiled, at most 256; a spot or a
  shadow-flagged point light that is not black and in view is dynamic, at most 31; every other is switched off for the
  frame. URP keeps all of them in one buffer of 256, so the dynamic list is counted first and the tiled list takes the
  places left (PoE2 keeps the two apart). URP's Forward+ bins and shades what is on.
- **Draw:** the patch reads the light's code from its attenuation's y: channel + 1 for a point (0 the player's soft
  core, 1 every object's sharp one), −1 for a spot, 0 URP's own. A directional light is never read as one (its
  default attenuation's y of 1 is not a code: `AnExtraDirectionalLightKeepsAttenuationOne`).
- **The player's light** (`EnvironmentSettings.Step` and its `LateUpdate`): 800 units of median radius × the stat and
  the blindness ramp, the area's colour × intensity × 0.5 turning red over a second on death, 100 units above the feet
  and 22.5 and 83.5 units toward the camera's side, turned with `camera.z_rotation`; channel 0, `dist_threshold` 130. Its
  shadow is PoE2's screen-space march on channel 0 (§7b), never a map: it has no shadow flag
  (0x1411ad2d2-ef), so the pick never weighs it.

## 5. Cost

**Not measured:** no zone scene carries a block or an area file yet, so a capture would measure nothing new; take the
step's frame cost, with the shadows, at the first zone whose lights are blocks (the culverts). The gather walks every
`ArpgLight` once a frame and allocates nothing (`ArchitectureTests`); the falloff
adds one branch to URP's light loop and the arithmetic of reference §8.2 for the lights the game flags.

## 6. Evidence: how each part is checked

| What | Evidence |
|---|---|
| PoE2's point falloff drawn by URP, both channels, within 2 % | `PoE2LightRenderTests.APointLightOnTheFloorReadsPoE2sFalloff` (a float readback along a line from the light's foot to 4.5 m) |
| PoE2's spot falloff | `ASpotIsLinearInDistanceAndCone` |
| URP's own falloff unchanged for an unflagged light; a second directional light not read as a code | `ALightTheGameHasNotFlaggedKeepsUrpsOwnFalloff`, `AnExtraDirectionalLightKeepsAttenuationOne`; `BoxLightRenderTests` still pass |
| A block's lights on their mounts in PoE2's units; a state turn over its window; the code cleared when a light goes | `ObjectLightsTests` |
| 256 in order, the quality byte, the view | `ObjectLightsTests.TheGatherTakesPointLightsInOrderUpTo256AndDropsByQualityAndView`, `LightGatherTests` |
| The player's light from the area | `ObjectLightsTests.TheAreaDrivesThePlayersLight`, `PlayerLightTests` |
| Our reader takes every key the client uses; the client's counts | `test_lights_blocks.py` (2,333 lights in 2,111 files: 2,217 point, 102 spot, 10 `directional_limited`, 4 one-line; 3 profile-42 points) |

## 7. Known limits

- The screen-space shadows are §7b, the shadow pick and what is not built §7a, box lights §7c.

## 7c. Box lights: `directional_limited`

- **What it is** (reference 19 §Q2, 0x1412b1cc0, client 0.5.5.10; Core's `BoxLightRule`): a directional light inside its own
  orthographic view. Its `direction` is three radians: a0 turns the box's footprint about the vertical, a1 and a2 give the travel
  D = (cos a2 sin a1, sin a2 sin a1, cos a1), all turned by the object; the volume starts at origin = position − D × (size.z ÷ D.z),
  runs far = size.z ÷ D.z along D and is size.x by size.y across, so its far face stands on the light's place and it reaches size.z
  above it. A tilted one lights the floor on its source side of the place only.
- **Who draws it:** `ObjectLights` makes a URP directional light with an `ArpgLight` of kind `DirectionalLimited`; `ArpgLight.SetBox`
  turns it to the travel and hands its volume, map view, projection and `shadow_scale` (r, r, 0, 1 ÷ max(1e-5, d) of its penumbra pair)
  to the URP patch's `ArpgBoxLights` slot (8 slots; hunk P). URP's light loop cuts it to its volume per pixel (`ArpgBoxLight`, where
  PoE2 cuts a draw) and reads its map.
- **The gather and the pick:** a box light is a dynamic light (no quality test), in view when its volume's bounds meet the view; the
  pick sorts it first (type 4) and scores it +∞ when the ±1-unit box round the eye touches its volume, else −∞ (0x1412b2e80).
- **The map:** `BoxLightsFeature` (`Presentation/Rendering/BoxLight/`, before URP's shadows): an atlas of the `shadow_type` size S, a
  quadrant of S / 2 a picked light (at most four), the casters the camera's cull through their ShadowCaster pass with the sun's
  constant bias and slope 4 (types 3 and 4), read by PoE2's 7-tap hexagon (hunk H's `ArpgShadowTaps`). A caster outside the camera's
  view casts nothing into it, and the ground scatter's instanced batch never casts.
- **Never** the scene's main light: `RenderSettings.sun` is the area's sun in every scene that has a box light.
- **Evidence:** `BoxLightRuleTests` (Core: the client's example, the volume, the score), `ObjectLightsTests` (a block's box light),
  `AreaDeviceFrameTests.ABoxLightLightsItsVolumeOnlyAndShadowsInsideIt` (render readback, both bundles); the example is
  `Assets/Scenes/Tech/AreaDeviceExample.unity` (`BoxLight`). Cost: `budgets.md` §6.

## 7b. The screen-space march

- **Who is marched:** every light the gather keeps tiled (a point light with no shadow flag), in the gather's order,
  into its channel's list (`ScreenSpaceShadowLights`, at most 64 a channel): the player's light on channel 0, an
  object's on 1. Each record is the light's position, `dist_threshold` (units), forward direction, photometric
  `profile`, colour and **median radius** (0x1412b4390). The light reads its channel through the URP patch's hunk I
  (`ArpgLight` sets `ArpgScreenSpaceShadows`; a flagged light, with its map, reads none). A light the game marches that is
  no block light (the scene builder's torch over the player) takes `MarchedLight` (channel 0, 130 units, radius 800).
- **The pass:** `ScreenSpaceShadowsFeature` on the one renderer (`RenderOptionsSetup` installs it), its draws in
  `Hidden/Game/ScreenSpaceShadows`, its rules in Core's `ScreenSpaceShadowRule` (the level pick, the weight, the pick of
  the lights marched, the bands, the slab) mirrored by the shader; `lighting-support.md` L4 describes the steps.
- **The example:** `Assets/Scenes/Tech/PoE2LightsExample.unity` (ARPG > Tech Art > Build PoE2 Lights Example Scene): an
  area file, four lamps' blocks, a shadowed spot and a profile-42 brazier, the gather, the four-map pick and the march
  (`PoE2LightsExamplePlayTests`). The light-kinds example below stays while the zone kinds are in use.
- **Evidence:** `ScreenSpaceShadowRuleTests` (Core), `ScreenSpaceShadowsTests` and `ShadowHoleTests` (render readback, both
  bundles), `PlayerLightShadowTests`, `LightCountersTests`. **Cost: not measured.**

## 7a. The shadow pick

- **Who keeps a map:** `LightGather.Gather` ends with PoE2's pick (`ShadowPickRule`, 0x1411a8022-0x1411a8287): the
  dynamic lights with the shadow flag and the gather's `Sun` while it casts, sorted by type (sun, point, spot) then score
  at a ±1-unit box round the camera's eye (the eye, not the target: the camera setter stores its fifth argument, the eye,
  at +0x240, 0x1411b311e); the first four keep `Light.shadows`, every other light the gather holds has none, the same
  frame and on both bundles. `ShadowedCount` and `ArpgLight.Picked` report it. The area hands its sun to the gather
  (`EnvironmentSettings.SetPlayerLight`).
- **A spot's score** (0x1412b34c0, reference 19 §B.3): Q the nearest point of its axis segment to the eye, r = √2 R tan(umbra)
  (|Q − P| / R)²; inside r it scores R − |eye − P|, else r − |eye − Q|.
- **Each light's map:** S / 2 at URP's high tier, no bias of URP's own (`shadowBias` and `shadowNormalBias` 0, the
  pipeline's settings off), a spot's near plane its `dist_threshold` (Unity keeps it in [0.1, 10] m); PoE2's
  `shadow_scale` through the URP patch's `ArpgShadows` (a spot's constant; a profile-42 point light's own pair, which
  casts as one downward spot of 179°). Evidence: `ObjectLightsTests.TheShadowPickKeepsFourMapsByTypeThenScoreTheSunFirst`,
  `AProfile42PointLightCastsAsOneDownwardSpotWithPoE2sShadowScale`, `ShadowPickTests`.
- **Not built:** a script's fixed two-state mix (0x142891c50); the
  older inline event form (`animation = "<name>"`, 2 uses in the client); skeleton lights in meshes (a block light
  names a bone instead). Events are applied at the frame (no sub-steps inside one animation update).
- **The zone kinds below are still in use** and go once the culverts' rig is written as area files and blocks,
  with `EmissiveLightPool`, `PooledLight`, `ZoneLightRig`, `LightKind` and the importer.
  Until then they keep the culverts' test scenes lit, and their lights carry no `ArpgLight`, so the gather leaves
  them to their own caps.

---

# Still in use, to be replaced: the zone kinds, the socket spawner and the cap

This system stays in use until the culverts' lights are PoE2 blocks; it maps to no PoE2 element, so nothing new is
built on it. New work uses the blocks above.

Rule: `lighting-support.md` L2. The measurements behind §5:
`Docs/Studio/tech/perf_report_2026-11-11_light_kinds.md`.

## 1. What it is for

A zone's fixed lights, from data. The zone's `lighting_rig.json` holds a **kind table**, one row per
socket kind (`torch`, `brazier`, `opening`, `beacon`...). After a zone is generated, the spawner finds every
`LightSocket_<kind>` empty and gives it the light its kind has in the table: the zone's **own** light, which no spell
can take, or, for a kind marked pooled, a light from the scene's effect pool. Each frame it keeps the own lights on
one screen inside the tier's cap, dropping the lowest priority first and never a beacon, fading every change so
nothing pops, and it can say of every socket whether it is lit or culled, and why. It also names the rendering
layers, with one that every character is on, so a rim light can light figures and add nothing to the floor.

It never places a light that isn't in the table, never casts a shadow (§7), never touches a material, and never decides a value: every number is the table's.

## 2. Where it lives

| Part | Path |
|---|---|
| The spawner and the per-frame cap, fades and flicker | `Assets/Game/Presentation/Rendering/ZoneLights.cs` |
| A kind (one table row) and a zone's rig asset | `Presentation/Rendering/LightKind.cs`, `ZoneLightRig.cs` |
| The rendering layers and the two calls that use them | `Presentation/Rendering/RenderLayers.cs` |
| The rules (rank, share of the cap, fade, flicker), pure and tested | `Assets/Game/Core/World/Lighting/ZoneLightMath.cs` |
| The importer, `lighting_rig.json` to the rig asset | `Assets/Game/Editor/Rendering/ZoneLightRigImporter.cs` (ARPG > Tech Art > Import Light Rig) |
| The example scene and its builder | `Assets/Scenes/Tech/LightKindsExample.unity`, `Editor/Rendering/LightKindsExampleScene.cs` (ARPG > Tech Art > Build Light Kinds Example Scene) |
| The example rig file and its asset | `Docs/Studio/tech/examples/light_rig_example.json`, `Assets/Game/Art/Rendering/Lights/Rig_LightKindsExample.asset` |
| Where every character is put on the characters' layer | `Assets/Game/Bootstrap/GameBootstrap.cs` (the player, each monster as it is made), `Presentation/Equipment/EquipmentVisuals.cs` (what the hero holds) |
| Tests | `Assets/Tests/Core.Tests/ZoneLightMathTests.cs`, `EditorTools.Tests/ZoneLightsTests.cs`, `Performance.Tests/ZoneLightsPlayTests.cs` |
| Harness | CSV metrics `own_lights_in_view`, `own_lights_lit`, `own_lights_culled`, `pooled_lights_lit`, and URP's own count of the same view (`visible_own_lights`, `visible_pooled_lights`, `shadowed_lights`, `shadow_maps`...: `profiling.md` §2); the report per view in `Tools/perf/out/lights/`; clip plan `Tools/perf/clips_light_kinds.json` |

## 3. How to use it

1. **Write the kind table** in the zone's `lighting_rig.json`, in the shape of the lighting skill's
   `lighting_rig.json` template (a test reads the template, so the two can't drift apart).
   Only `kinds` and `caps.own_lights_per_screen` are read; nothing reads the rest of the file here (§7).
2. **Import it:** ARPG > Tech Art > Import Light Rig, or without the editor open
   on the Linux desktop through a Unity slot, `python3 Tools/ci/unity_slots.py run -- <Unity> -batchmode -quit -projectPath <folder> -executeMethod Game.EditorTools.ZoneLightRigImporter.ImportFromCommandLine -light-rig <json> -light-rig-out <asset>` (`Docs/Project.md`, "Batch Unity on the desktop").
   A row with a field missing or wrong stops the import and names the kind and the field; the asset is then left as
   it was. Import again after every change: the JSON is the source, the asset is never edited by hand.
   Where a zone's rig asset lives is not settled; the lighting test scenes import into `Assets/Scenes/Light/`.
3. **Hand it to the scene's `ZoneLights`** with the game camera and the effect pool (`Set`), and call `Spawn(zone)`
   once the zone stands. A scene built by editor code sets `SpawnOnStart(zone)` instead, so the lights are made when
   the scene starts and a change to the table shows on the next play run. No light is ever saved in a scene.
4. **Read the report:** `ZoneLights.Report()`, or, from a capture run, `Tools/perf/out/lights/<label>_<tier>_<scene>_<point>.txt`
   (one per capture view). A line of totals, then one line per socket: its path under the zone, its kind, `lit`,
   `culled`, `off`, `pooled` or `no light`, and the reason. This is the culled list a light-budget check reads.

**A kind's fields** (the JSON's names; all are required unless marked):

| Field | Values | Meaning |
|---|---|---|
| `type` | `point`, `spot`, `none` | `none` is a flame's glow and bloom alone: no light is made, and only `emissive_value` is read |
| `colour` or `colour_kelvin` | `[r, g, b]` linear 0–1, or 1000–40000 | The light's colour. The importer turns either into the sRGB colour a Light takes |
| `intensity`, `range` | above 0; metres | Passed to the Light as they are. Every pixel inside `range` pays for the light |
| `spot_angle` | `[inner, outer]` degrees | Spots only. The beam runs along the socket's forward axis (its blue arrow) |
| `cookie` (optional) | an asset path, or null | A 2D texture for a spot; a point light needs a cubemap |
| `emissive_value` | a number | Recorded beside the light so the three numbers stay in one row. **Not applied:** the prop's material holds it (§7) |
| `flicker` | null, or `{amount, rate_hz}` | `amount` is the share of full strength the brightness wavers either way, 0 to 0.5; `rate_hz` how often it swells. Own lights only |
| `shadow` | `{low, medium, high}` | Whether the kind may cast on each tier. **Recorded, not acted on:** every own light is spawned unshadowed, and the row is kept for a system that chooses which cast (`LightKind.MayCastShadow`) |
| `pooled` | true, false | False is the zone's own light. True routes the socket through `EmissiveLightPool` (a `PooledLight` on the socket), which it shares with spells |
| `lights_haze` | true, false | True puts the light on the air layer, which nothing reads: the area's fog is lit by every light (`fog.md`). Must agree with `layers` |
| `layers` | names from the list below | The rendering layers the light reaches |
| `priority` | a whole number | Higher stays lit when a screen is over the cap. **100 or more is never dropped** |
| `source`, `for` (optional) | text | Free text, carried into the asset |

**A socket** is an empty named `LightSocket_<kind>`: the kind is the rest of the name up to a dot or a space,
whatever its capitals, so a modelling tool's copy `LightSocket_torch.001` is a torch. It sits at
the flame. A spot's socket points its forward axis along the beam; a mirrored tile's beam leans the mirrored way.
Sockets don't move once spawned: a light that moves is an effect and takes a pooled kind.

**The rendering layers** (`RenderLayers`; in Forward+ a light's culling mask does nothing, layers are the way):

| Name in the rig file | Bit | Who is on it | Use |
|---|---|---|---|
| `default` | 0 | Everything | A light that lights the room |
| `hero` | 1 | The hero and what she wears | Her own key and rim (the older scenes') |
| `no_glint` | 2 | Carried by a light, not a renderer | The water shows no glint from it (the hero's own light) |
| `characters` | 3 | **The hero and every monster**, bosses too | A rim or key for figures that adds nothing to the floor |
| `air` | 4 | Carried by a light | Read by nothing (there is no haze; every light lights the fog) |

Every character is put on `characters` by the game itself: the bootstrap adds the player and each monster as it is
made, and what the hero holds is added when it is shown. A scene with stand-ins calls
`RenderLayers.Add(figure, RenderLayers.Characters)`. A light is put on layers with `RenderLayers.Set(light, bits)`,
which writes URP's own copy too (setting the Light alone leaves it on the default layer).

## 4. What it does each frame

- **In view** means the light's sphere (its place and range) touches the camera's view. A light out of view is off,
  and switching it there shows nothing: at the game's walking speed a light coming into view reaches at most 6.5 cm
  into the frame, where a 7 m light sheds under a thousandth of its strength (tested: `ALightComingIntoViewIsStillOffScreen`).
- **The cap** is the tier's (12 on Low, 24 on Medium, 32 on High), or the zone's own where its rig lowers it; a rig
  can't raise it. The three numbers are the sheet's lines (`budgets.md` §2).
- **Who stays lit:** every kind at priority 100 or more, then the highest priority, then the nearest to the point
  the camera looks at. A lit light counts 1.25 times nearer than a dark one of its priority, so two don't swap
  every frame.
- **Nothing pops.** A light the cap drops fades out over 0.6 s and the one taking its place starts only when the
  place is free, so a screen never holds more than the cap. The one exception: a beacon is lit the frame it comes
  into view, so for one fade the light it displaced is still going out beside it.
- **More beacons than the cap** on one screen all stay lit, and the report's totals line says so: that is a gap in
  the rig, fixed in the rig, never the spawner's to hide.
- **Flicker** is two waves at unrelated rates, bounded by `amount` and offset per light by its place, so a row of
  torches doesn't pulse together and the same run always flickers the same way. One loop in one component: no
  per-light `Update`.
- **Distance fade:** `ZoneLights`' `Fade Start` and `Fade End` (metres from the camera's focus) dim lights far from
  it. Off by default (`Fade End` 0): at the game camera every light that reaches the screen is within about 20 m
  of the focus, so there is nothing far to fade. It is there for a wider camera (an arena's pull-back).
- **A prop a tier hides** (`DressingTiers`) takes its light with it; a tile that is removed takes its lights too.
- **A tier switched while the game runs** changes the cap at once, and the lights fade to it.

## 5. Cost per tier (measured)

Measured 11 Nov 2026 on the RTX 5070 Ti, release capture player, 1080p, `Scenes/Tech/LightKindsExample` at its
named views; the extra is a run with the lights minus a run with `ZoneLights` and `EffectLights` hidden
(`-perf-hide`), medians of two rounds interleaved. A plain-Lit placeholder floor, so this is the cost of the light
loop, which is the same on any lit surface (our own reasoning, not verified), not of a dressed zone.

| View | Tier | Own lights lit | Pooled lit | Extra GPU ms | Min-spec estimate (× 5) |
|---|---|---|---|---|---|
| Room A, twelve own lights and the pool | Low | 12 of 12 | 4 | +0.033 (the own lights alone: +0.027) | **+0.17 ms** (own alone +0.14) |
| The hall, over the cap | Low | 12 of 23 | 0 on screen | +0.021 | +0.11 ms |
| The hall's east end, the beacon in view | Low | 12 of 16 | 0 on screen | +0.023 | +0.12 ms |
| Room A | Medium / High | 12 | 6 | +0.067 / +0.078 | not a min-spec tier |
| The hall | Medium / High | 23 of 23 | 0 on screen | +0.049 / +0.054 | |
| The hall's east end | Medium / High | 16 of 16 | 0 on screen | +0.047 / +0.047 | |
| Noise, the same run twice | Low / Medium / High | | | ≤ 0.004 / ≤ 0.010 / ≤ 0.036 | |

Against the sheet (`budgets.md`): twelve own lights on Low are estimated at 0.14 ms against the line of 0.9 ms; the
whole frame in room A with every light on is 0.13 ms measured, 0.66 ms estimated, against 13.3 ms. Room A costs
more than the hall with twice the lights because its pools overlap on screen: overlap is where the cost is.
CPU: the component's whole frame is about 4 µs with 53 own lights and 22–25 µs with 530 (editor, the development desktop's CPU,
20,000 frames timed); in the capture player `cpu_main_ms` moved inside its own noise. It allocates nothing per
frame (`AFrameAllocatesNothing`, and `Architecture.Tests`).

## 6. Evidence: how each part is checked (`Docs/Studio/tech/captures/lights/`)

| What must hold | Evidence |
|---|---|
| 1. Every socket has its kind's light with the table's values, or is in the culled list with socket, kind and reason | `EverySocketOnFiveSeedsGetsItsKindsLightOrAReason` (seeds 0–4, 62 sockets of seven kinds each: type, colour, range, cone, layers and position checked against the table; a pooled kind, a kind with no light, a kind the table lacks and a `.001` copy among them); `report_Low_pp_a_twelve.txt` |
| 2. On Low, twelve own lights in view and the effect stand-ins firing: all twelve lit, the pool at most four | `OnLowTwelveOwnLightsStayLitWhileEffectsFireAndThePoolKeepsToFour` (a play test: three seconds of bursts, every frame 12 lit, 0 culled, the pool at 4 or fewer, and the lights shining in the scene counted); the capture player's CSV at `pp_a_twelve` on Low: 12 / 12 / 0 and the pool 4; `twelve_own_lights_by_tier.jpg` |
| 3. More sockets than the cap: the lowest priority dropped, a beacon never, nothing pops as the camera moves | `OverTheCapTheLowestPriorityIsDroppedAndTheBeaconNever`, `NothingPopsAndTheCapHoldsAsTheCameraWalksTheHall` (ten seconds at 3.9 m/s: no light on screen moves by more than its fade's step and its own waver in a frame); `report_Low_pp_b_overcap.txt` (23 in view, 12 lit, the 11 culled all torches, priority 50); the clip `Docs/Studio/tech/captures/clips/studio_tr002_lights_hall_walk_<Low|High>.mp4` and its sheet, on which the lighting skill's `measure.py sequence` finds the frame's mean value never moving by more than 0.24 points (Low) and 0.25 (High) between frames |
| 4. A light on the characters' layer lights the figure and a monster and adds nothing to the floor | `characters_rim_off_on.jpg`; `measure.py pair` (`Docs/Studio/tech/data/lightkinds_rim_pair_Low.md`, `_High.md`): the floor's p50 moves by 0.00 points on Low and High (the test allows 0.5), the figure's bright end rises from 26.3 to 36.5 and the monster's from 21.6 to 24.0. In the game: `InTheGameEveryCharacterIsOnTheCharactersLayer` (the proving ground's player and a spawned monster) |
| 5. Cost on Low inside the budget's lines for twelve own lights; no per-frame allocation; `Architecture.Tests` pass | §5; `Tools/perf/compare.py` on the runs: no block on any tier |
| Tier switch (`technical-check.md` R6) | `tier_switch_at_the_over_cap_view.jpg`: Low → Medium → High → Low at runtime in the hall, each step against a fresh start on that tier: no pixel differs by more than 16 levels; `TheCapFollowsABundleSwitchedWhileTheGameRuns` |

Row 1 ran on the example's own seeded layouts: no zone with a real kit and its sockets has been
generated yet (the generator builds greybox zones only until a kit exists), so run it again on the first one.

## 7. Known limits

- **Shadows are not this system's.** Own lights are spawned unshadowed on every tier; the table's `shadow` row is
  kept on the kind for the system that will choose. What may cast on a tier is the cap (`budgets.md` §2): spots
  only among a zone's lights, and none on Low, since the one local light that casts there is the player's own (a
  downward spot on Low, the one point light that casts on Medium and High), and
  how that light asks for its maps is `quality-tiers.md` Q10.
- **The emissive value is recorded, not applied.** Setting it per socket would take a property block on the prop, which drops the prop out of the
  GPU Resident Drawer (C1). The prop's material instance holds the value, set on the material from the
  table's number; so a flickering light's flame does not flicker with it.
- **Pooled kinds are plain pool lights:** no flicker (the importer refuses one), no layers and no haze (the pool's
  lights are on the default layer), and the report says `pooled` without
  saying whether the pool lit it this frame.
- **The effect pool doesn't test the view:** a pooled socket far off screen still holds one of the pool's lights
  when nothing nearer asks (seen in the captures: the pool reads 4 lit in views with no pooled socket on screen).
  A spell near the camera outranks it, and URP draws nothing for a light off screen, so it costs no frame time;
  it does make the pool's count wrong for a budget check, so the check reads URP's own count of the pool's lights
  in view (`visible_pooled_lights`) and not the pool's.
- **Only `kinds` and `caps.own_lights_per_screen` are read.** The key, ambient, fog and volumes are the area
  file's (`lighting-support.md` L9); a light with no prop is a light-only object with a `Lights` block (the first
  half of this file), not a marker through this spawner.
- **The steps after generation call `Spawn`** (`ZoneFinish`'s step 6): `lights.Set(camera, pool, rig); lights.Spawn(zoneRoot);`, and `Clear()` when the zone is torn
  down. The generator places no light (pass 35 has none); a socket rides its kit prefab, so a greybox zone spawns none.
- **The dressing builder still lights `LightSocket_Flame`, `_Candle` and `_Glow` through the pool** (`tools.md`
  T8, the technical showcase): a stand-in from before this system, still in use; the showcase has not been moved to a
  rig.
- **The layers have no names in the Tag Manager,** so a Light's inspector shows "Light Layer 3" for `characters`.
