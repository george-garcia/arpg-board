# <Zone>: lighting spec

Written as the dressed zone is lit. The zone's area file (`area/<zone>.env`, from `templates/area.env`), its
objects' `Lights` blocks (`lights/*.lights.json`, from `templates/object.lights.json`) and `light_objects.json`
(from `templates/light_objects.json`) beside this hold the same lighting as data, in PoE2's keys and units; where
they differ, the files are what the game reads and this file is wrong.

**Zone:** <name> · **Targets:** @ <commit> · **Dressed zone:** @ <commit>
· **Seeds lit:** <n, n> · **Round:** r<N>

## 1. The area file
- **Key** (`directional_light`): what it is; `colour`, `multiplier`, `desaturation`; `phi` and `theta` in world radians,
  and the same direction in words (from where, how high, against the camera's north-east view); `shadows_enabled`,
  `penumbra_radius`, `penumbra_dist`; the fit's `cam_*` keys where they aren't PoE2's defaults. The `clouds` section,
  or why the zone leaves it at PoE2's defaults (`clouds_intensity` 0.9).
- **Ambient and reflections** (`environment_mapping`): the diffuse and specular cubes, the image each is baked from
  (`CubemapBake`; our own pixels, never PoE2's) and what it shows; `env_brightness`, `direct_light_env_ratio`,
  `gi_additional_env_light`, `hor_angle` and `vert_angle`, `solid_specular_attenuation`.
- **GI** (`global_illumination`): `gi_multiplier`, `thickness_angle`, `gi_env_occlusion` (above 0 the sky reaches the
  cascades; at 1 the flat cube diffuse is gone on the Low bundle too), `gi_self_lighting`.
- **The player's light** (`player_light`): `colour` and `intensity`; the light itself is PoE2's (`rig.md` RG17).
- **Camera:** `exposure`, and `near_plane` and `far_plane` where they aren't 75 and 3,000 units (nothing farther than
  the far plane draws).
- **Roof fade and wind:** `roof_fade_circle_dn`, `_lr`, `_up` (world units; `_up` −10 is a switch, not a radius),
  `wind_direction_angle`, `wind_intensity`.
- **Not lighting's:** the `water` section and `ground_scale`, `ground_scroll_*` are environment art's values, in the same
  file.
- **Shadow maps:** which lights ask for one (a spot's `casts_shadow`, a point light's `profile` 42) and why each (RG14).
  The pick keeps four a frame, the sun first, then point lights, then spots, each by its score round the camera's eye,
  on both bundles; every other tiled light, the player's among them, is marched in screen space.

| View | Lights asking for a map | The four kept (Default) | The four kept (Low) | Map size, Default / Low |
|---|---|---|---|---|
| | | | | 2,048 / 1,024 |

## 2. Objects' light blocks
One row per block (a prop's or a light-only object's), with its step on the ladder (RG5a) and its emissive (RG8). A
second table gives what each prop's maker needs: the mount (`LightSocket_` empty or bone) its `bone_name` names, its
height, offset and forward, how many flames, the pool's reach, where its props stand.

| Object | Mount | `light` | `colour` (linear) | `radius` (units: M for a point; range for a spot) | Cutoff (m) | `umbra` / `penumbra` | `style` / `custom_style`, `style_speed` | Shadow flag | `usage_frequency` | Emissive value | Ladder step | What it is for |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## 3. Light-only objects and tile rules
Every light with no prop (RG11): its entry in `light_objects.json`, its block, the feature it hangs on (room, point,
sector, boss rectangle or transition, and its cell in that feature's frame), what it is for, and how many of the
sweep's seeds lay that feature. A checkpoint's or waypoint's light: its object and the block it carries.
Which lights travel with tiles, and the rotation check's result (LH9): the sheet of eight and what, if anything,
changed.

## 4. The way on
Each wayfinding light (exit, objective, checkpoint, cue, side reward), the capture that shows it working, and its
M9 row.

## 5. Fog and atmosphere
The area's `screenspace_fog` keys (`ssf_color`, `ssf_color_alpha`, `ssf_layer_count`, `ssf_thickness`,
`ssf_turbulence`, `ssf_disperse_radius`, `ssf_feathering`), the weather attachment `area.player_environment_ao` names
and any Material Variant of the zone's own (march A's heights, colours and winds; march C's ambient: technical art's
`fog.md` F3), and each region where they differ. The fog's share at the bottom edge, the player and the top corners
(AT1). The fog draws on both bundles.

## 6. Area layers, grade and post
| Area file or layer | Where it applies (the zone; a region laid by the generator's pass 23: a record, a sector's `EnvironmentSector`, a `zone=N` room, a graph's `EnvironmentOverride`; a marker) | The line that lays it (the zone's `.tsi`, a graph tag, the world area) | Blend (`EnvMargin`, tiles) | What it is for |
|---|---|---|---|---|

Per file: `camera.exposure`; the grade, `post_transform.texture` (16³, our own lookup), and its weight where two blend;
`hdr_bloom_radius` and `original_intensity` (`hdr_bloom_cutoff` stays 0: bloom has no threshold); the vignette is
PoE2's fixed one, no key. **Black point:** the intended lowest value and p5 on capture <name>, and the measured ones
after the last grade change (GR6).

## 7. Budget use
The worst capture point, named. Per bundle there, from `LightGather.WriteReport()`: the tiled point lights against
256 and the dynamic against 31, every light it dropped and why, the lights asking for a map and the four kept. The
lights that drop on Low by their `usage_frequency`, and why each may. What the zone still needs from technical
art's systems, each with its acceptance test.

## 8. The Low bundle
What the zone looks like on the Low bundle, which has no GI (`screenspace_effects` 1): what carries the mood there,
what the GI adds on the Default bundle. The capture pairs and `validation/pair_low_default.md`.

## 9. Measurements
The bands from the targets §5 beside the measured values for the final capture set, on the Low and Default
bundles, and the Default bundle's GI-off pair. Each departure from a band, with the argument for it.

## 10. Capture set
The fixed capture positions (the dressed captures' positions), the fixed walk, the stand-ins used, the display
settings the captures were judged at, and each frame's bundle, `screenspace_effects` and
`screenspace_effects_resolution`. `captures/` and `validation/` file lists.

## 11. Departures, known issues, target image
Departures from the game's lighting rules (`Docs/ArtStandards.md` §3) or this skill's rules, each with its reason.
Known issues. The target image and the capture it sits beside.

## 12. Revision log
| Round | Date | What changed | Which measurement moved | Self-score |
|---|---|---|---|---|
