# The zone's area file (template: `area.env`)

A zone's lighting is its **area file**, PoE2's `.env` key set, plus the **`Lights` blocks** of its objects
(`object.lights.json`). The older `lighting_rig.json` format is retired
(`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.6).

- **Format:** JSON with PoE2's sections and keys, PoE2's units (1 unit = 1 cm; radians; linear colour), read by
  `AreaFileReader` (`Assets/Game/Core/World/Area/`) with the client's rule: only registered keys are looked at, and a key
  left out runs its **registration default** (`Docs/Reference/PoE2/rendering/tables/area-keys.csv`:
  `gi_multiplier` 10, `gi_additional_env_light` 0.3, `clouds_intensity` 0.9). The template holds every key lighting
  writes at its default: delete what the zone doesn't change, so the file says only what differs, as PoE2's do.
- **Where it lives:** a zone's file goes under `Assets/Game/Art/Areas/<zone>/` (imported by `AreaFileImporter`,
  extension `.env`; no zone has one yet, so the folder does not exist), its cubes beside it in `Cubemaps/` (in Git LFS); the Waterlogged Culverts lighting test's in
  `Docs/Act 1 scenes/waterlogged culverts/30_light_test/area/` until its scene builder imports it. Regions and
  markers blend areas by PoE2's rule (`AreaBlender`, `AreaRegion`, `AreaMixer`, `EnvironmentMarker`);
  `EnvironmentSettings` applies the result. Example:
  `Docs/Studio/tech/examples/poe2_lights_example.env`, `Assets/Scenes/Tech/PoE2LightsExample.unity`.
- **Whose section is whose:** the file and every section in the template are lighting's; the
  `water` section and the ground keys `ground_scale`, `ground_scroll_speedX`, `_speedY`, `_height` are environment
  art's values, in the same file. `roof_fade_circle_up` −10 is a switch, not a radius; the area keys never write
  the wind target.
- **Never copy** a dead key (the whole `fog` section, `player_light.shadows_enabled`, `bloom_cutoff`, `bloom_intensity`,
  `ambient_occlusion_power`, `indirect_light_area`, `indirect_light_rampup`, `player_environment_ao2`, `water.wind_*`,
  `water_specular_attenuation`) or a texture or cube map of PoE2's: a zone's cubes
  are baked by `CubemapBake`, its grade LUT made by us.

| Section | What it carries | Rules |
|---|---|---|
| `directional_light` | the zone's one sun or moon: colour × multiplier (off at ≤ 1e-5), `desaturation`, `phi` and `theta` (world radians, PoE2's axes x east, y north, z down; travel (−cos θ sin φ, −sin θ sin φ, −cos φ); φ π straight down), its map (`shadows_enabled`, the fit's `cam_*`, `cinematic_mode`), `penumbra_*` | `rig.md` RG1–RG4, RG13 |
| `player_light` | the player's light's colour and intensity (× 0.5, 800 units of median radius at the stat's base) | RG17 |
| `environment_mapping` | one diffuse and one specular cube (empty: black, the switch off), `env_brightness`, `direct_light_env_ratio`, `gi_additional_env_light`, `hor_angle`, `vert_angle`, `solid_specular_attenuation` | `gi.md` GI2, GI3 |
| `global_illumination` | `gi_multiplier`, `thickness_angle`, `gi_env_occlusion`, `gi_self_lighting` | `gi.md` GI13, GI15 |
| `screenspace_fog` + `area.player_environment_ao` | the fog's keys and the weather attachment whose quad draws it | `atmosphere.md` AT4 |
| `clouds` | the cloud term on the sun (in place of a cookie); defaults draw clouds | RG18 |
| `camera` | `exposure` (× max(1, e)); the planes stay the game's (0.75 m, 30 m) | `grade.md` GR4 |
| `post_processing`, `post_transform` | bloom (no threshold) and the zone's 16³ grade | `grade.md` GR5, GR7, GR8 |
| `area` | `lightning`, wind, the roof-fade radii | RG2, `toolbox.md` |
