# The rig: the lights of a zone, as data

A zone is generated at runtime from tiles that are rotated and flipped, and scenes are built from code
(`Docs/Engineering.md` §7). So a rig is never lights placed by hand in a scene. It is the zone's **area file** (PoE2's
`.env` key set: the sun, the clouds, the player's light, the cubes, the GI, the fog and the post keys;
`templates/area.env`), the **`Lights` blocks** of the objects that carry light (`templates/object.lights.json`), and
**light-only objects** for lights with no prop, hung on the layout's named features (`templates/light_objects.json`;
RG11), with the reasons in the lighting spec (`templates/lighting_spec.md`). The formats are in
`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.3; what is built is in technical art's `lights.md` and
`lighting-support.md` L9. The retired `lighting_rig.json` format and its kind table are not used.

The area file is read by `AreaFileReader`, blended by PoE2's rule (`AreaBlender`, `AreaRegion`, `AreaMixer`,
`EnvironmentMarker`) and applied by `EnvironmentSettings`; its keys are the 149 rows of
`Docs/Reference/PoE2/rendering/tables/area-keys.csv` (the registered ones in `AreaSchema`), in PoE2's units and
defaults. The area file is lighting's; its `water` section and `ground_scale`, `ground_scroll_*` are environment art's
values. The camera's planes are 0.75 m and 30 m of view depth: they cull surfaces, not lights (a light is kept while its
range's bounds meet the view, `LightGather`), so a light lights only what is drawn inside them. The worked example is
`Docs/Studio/tech/examples/poe2_lights_example.env` and `Assets/Scenes/Tech/PoE2LightsExample.unity`. Setting names are
checked in `toolbox.md`; costs and lines are in `budget.md`.

## The key

**RG1. One key per zone: the area's sun, and its direction belongs to the zone.** The sun, the moon or the zone's one
dominant source is the area's `directional_light` (read from the client 0.5.5.10:
`Docs/Reference/PoE2/rendering/07-area-settings.md` §7.2; drawn by `AreaSun`): `colour`, `multiplier` (the light exists
while it is above 1e-5), `desaturation`, `phi` and `theta` (RG3), `shadows_enabled`, `cinematic_mode`, the `cam_*` fit
keys and `penumbra_*` (`toolbox.md` TB5). Its direction is a property of the zone, never of a tile. A block's
`directional_limited` is read and not drawn, so no prop carries a key.
*Check:* the area file has one `directional_light` section; no tile prefab holds a directional light and no block a
`directional_limited`.

**RG2. Nothing direction-dependent rides on a tile.** A tile carries only lights that look the same when the tile turns:
its objects' block lights on their mounts, local emissives, baked AO and the baked light of lamps inside the tile. A
light or a shadow that only works for one facing is the zone's. The rule is our own, from the way zones are generated;
technical art's `constraints.md` C6 holds the same for what a tile may bake.
**The eight orientations are PoE2's** (read from the client 0.5.5.10:
`Docs/Reference/PoE2/zone-generation/01-pipeline.md` §8.5): a room, a tile or a graph is laid at orientation 0 to 7; 1
to 3 are quarter turns from +x towards +y, and 4 to 7 the same four after a mirror (4 mirrored in x, 5 mirrored then a
quarter turn, 6 mirrored in y, 7 with x and y swapped). A heading turned with a room is reflected (2π − a) for 4 to 7
and given (o and 3)·π/2, and an object's flip toggles
(`Docs/Reference/PoE2/zone-generation/16-overlays-storeys-finish.md` §5.2; `RoomFrame.Direction`,
`TerrainFrame.InCellFrame`). So half the layouts are mirror images: a handed light (a spot tipped off its prop's
forward, a block shaped for one side) must look right mirrored as well as turned.
**PoE2's own way out for a light that is right in some facings only** is a mask, not the zone: a tile's sub-object and a
room's object carry an orientation mask, and the generator places them only in the orientations it lists (read from the
client: `16-overlays-storeys-finish.md` §5.4, pass 26, bit `s.orient` of the mask; `RoomObjectPlacer.MaskAllows`); two
object classes keep an object only when its heading falls in one half-turn (`RoomObjectPlacer.HeadingAllows`). Those
lists are environment art's files (RG11): lighting states which row it needs masked, and the row is environment art's. A
light that claims the zone's sky stays the zone's.
The Waterlogged Culverts lighting test (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`) turned one lit tile
eight ways (its `validation/rotation/`). A point light and an opening aimed straight down ride a tile safely. An opening
tilted in the tile's own frame lands its pool on a different side of its grate in each of the eight while the key's
shadows keep one direction, so a tilted shaft is the zone's: a light-only object placed after the layout, its direction
in world terms beside the sun's (RG11).
**What is tilted in its own prop's frame is not a direction.** A spot on a prop (a hooded lamp, where a zone departs
from PoE2's bare wall lamps: RG5) throws its light along its mount's forward: it turns with its prop and its wall, and
it is not daylight, so there is nothing for it to disagree with. The rule is about light that claims to come from the
zone's sky.
*Check:* light one tile, capture it in all eight orientations (0 to 7, four of them mirrored) with
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/previews.py sheet` (to be moved into the game repo's
Tools/), and compare. Whatever changes other than the key's own shading is direction-dependent: move it to the zone
(hard check LH9, `review.md`).

**RG3. Choose the key's direction from captures, and write it in PoE2's angles.** The angles are PoE2's, read from the
client 0.5.5.10 and held by `AreaSun` and `PoE2Units`. `phi` and `theta` are world radians on PoE2's axes (x east, y
north, z down): the light travels along (−cos θ sin φ, −sin θ sin φ, −cos φ), so φ π is straight down, φ = π/2 + the
elevation, and θ is the bearing of the source, counted from east toward north. Nothing in the file is against the
camera. The camera sits south-west and looks north-east (a yaw of 45°), 48.71° above the ground (PoE2's camera, which is
the game's: level design's `camera.md`); an area's `camera.z_rotation` turns it and the player's light's offset with it,
so a zone that sets it reads the table below turned by it. Tall masses stand north and east and the camera side is low
(level design's `navigation.md` N9). So the key's bearing decides three things at once. The table is our own reasoning
from that geometry, not tested: test it, don't assume it.

| Key comes from | θ | Shadows fall | Characters | The faces the camera sees | Risk |
|---|---|---|---|---|---|
| Behind the camera (south-west) | 3.9270 (5π/4) | Up-screen, hidden behind what casts them | Front lit, flat, no rim | Lit | Flat frame; walls as bright as the floor |
| The far side (north-east) | 0.7854 (π/4) | Down-screen, toward the camera, across the play space | Rim on head and shoulders, dark front | In shadow | Tall masses shade whole fight areas |
| The side, far (north or east) | 1.5708 or 0 | Across and down-screen | Rim on one side, form modelled | One lit, one dark | Half of each crossing lies in shadow |
| The side, near (south or west) | 4.7124 or 3.1416 | Across and up-screen | Side lit, little rim | Mostly lit | Weak separation from the floor |

So a key "shining at the camera from the north-east at 65° up" is φ 2.7053, θ 0.7854.
Two more things follow from the camera's angle. They are our own reasoning, not tested, from Salvador Sánchez's Lighting
Fundamentals, where a front-lit sphere is flat and a side key shows form: keep the key at least 45° off the way the
camera looks, and don't trust a light from straight overhead (φ π), which comes 41° off the camera's line at 48.71°:
inside that 45°, so still close to a front light's flatness. A key low on the far side, PoE2's habit (PM27), is the
furthest from flat. Test both with a grey sphere at the game camera.

Light a fight area and a corridor run at four or more bearings and two elevations on two seeds, with the stand-ins, and
measure M2, M5 and M8 on each. The direction and why go in the targets §4 (`templates/targets.md`), with the captures;
the pick is the director's call where it changes the zone's look. PoE2's own keys are low and mostly come from the far
side: in 79 of 101 campaign directions the shadows fall toward the camera (`poe2-model.md` PM27). Each reference zone's
direction is in `reference-zones.md`, beside its area file.
*Check:* the targets §4 names φ and θ, the bearing and elevation they mean, and links the comparison sheet.

**RG4. A low key costs shadow sharpness and floods the floor with shadow.** A point at height *h* shades the ground *h*
÷ tan(elevation) away: a 4 m wall throws 6.4 m of shadow at 32° and about 15 m at 15°. A fight area is 15 m across
(`Docs/ArtStandards.md` §1). The sun's one map is fitted to the view's slab every frame (`toolbox.md` TB5), so a lower
key spreads the same texels over a longer footprint (our own reasoning, not measured).
*Check:* at the chosen elevation, no fight area on any tested seed is more than half in the shadow of one mass, unless
the targets ask for that.

## Practical lights

**RG5. Lighting writes the light of every prop that carries one; environment art names its mounts**
(`Docs/ArtStandards.md` §2 EA27). A prop's light is its `Lights` block, `<object>.lights.json` beside its prefab in
PoE2's keys and units, read from the client 0.5.5.10 (technical art's `lights.md` §3; `templates/object.lights.json`):
`light` (`point_light`, `spot_light`), `bone_name` (the mount), `casts_shadow`, `profile`, `usage_frequency`,
`randomise_start_time`, `style_speed` and its `states` (`state`, `default_state`, `colour`, `position`, `direction`,
`radius`, `umbra`, `penumbra`, `distance_threshold`, `penumbra_dist`, `penumbra_radius`, `style`, `custom_style`), with
`animations` whose events turn its states. Every state starts from PoE2's defaults, never from the state before it. The
prop is environment art's and the values are lighting's. `LightSocket_<kind>` empties stay on the prop as named mounts
that `bone_name` names; the kind suffix picks nothing. The source kinds stay as names, for the mount, the ladder's step
(RG5a) and the spec's rows:

| Kind | Source | Block light | Map |
|---|---|---|---|
| `candle` | One or a few candles | None: flame and bloom only. A cluster of five or more may share one small point light (the ladder's step 3) | never |
| `torch` | A wall or hand torch | `point_light`, warm, small (step 3) | never |
| `brazier` | A floor fire big enough to light a space | `point_light`, warm, a pool about 3 m in reach, under the player's light (step 2) | never |
| `lantern` | An enclosed lamp | `point_light`, hung from a post or a bracket at PoE2's lanterns' height, about 2.5 m (RG5a), or hung on a wall (a wall lamp: below) | never |
| `opening` | A window, grate, shaft or hole in the roof | `spot_light`, cool or the sun's colour; its pattern is the shadow of the piece it shines through | `casts_shadow`, while the pick keeps it (RG14) |
| `glow` | Fungus, crystal, rune, slime | None by default: emissive and bloom. A large patch may take one soft point light | never |
| `beacon` | Checkpoint, waypoint, objective, a chest | The source itself bright, in the reserved hue where it is the way on; a small point light as a tint, no pool (step 4) | never |
| `exit` | The way out where it is an opening to daylight or another lit place | `spot_light`, the sun's colour, stronger than the zone's `opening` (three times, in the Culverts' test), with a shape or a visible cause | `casts_shadow` where its shape reads by it |

Values per kind are set per zone in the lighting spec §2 and its blocks; the table above fixes only the names. A block
carries no cookie (`toolbox.md` TB4), so an opening's bars on the floor are its piece's own shadow, drawn only while the
pick gives its spot a map (our own reasoning from the block's keys).
An `opening`'s colour is its story's: in PoE2's Cisterns most grate pools are white and some amber (seen in the ExileCon
2026 Act 5 gameplay), so a zone may run a warm `opening` where its targets give the space above a warm source.
A practical is a pool only where the key leaves room for one: in Diablo IV a brazier adds nothing measurable to paving
by day (42.7 points beside it and away from it) and makes a pool about eight character heights across at night, where
braziers stand in pairs at thresholds, two to five character heights apart (measured on the stills of the ArtStation
pages of Mike Marra, senior lighting artist on Diablo IV).
**An opening's beam must clear every blocker between its grate and its pool.** A shadowed opening aimed along a far-side
key from above a 5 m wall is cut off by that wall while its spot holds a map, and lands its whole pool in a frame where
the pick gives that map to a nearer light: a pool that comes and goes as the camera moves. The coming and going is our
own reasoning from the pick (`budget.md` LB2); the wall's cut was found in the Culverts' test. Aim it straight down, or
keep the pool a wall's shadow length plus the pool's radius clear of the wall.
**An opening's pool stays its own half-width clear of every tall blocker** (found in the Culverts' test; its
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/place.py` checks it). Two of the test's hall grates landed
0.8 m from a 5 m block, so their pools crossed onto its top, which is 2 m from a source 7 m up where the floor is 7 m:
about twelve times the floor's light before the material is counted. The placeholder top hid it (it read 45 against 40
on the floor); on a kit wall in the working range it would be the brightest surface in the hall, on ground nobody can
stand on. Material can't close a factor of twelve, so the light moves.
**A zone adds kinds of its own where a space needs a source no other space has** (RD8). In the Culverts' test the valve
chamber took two in round 3: `window`, an `opening` under a round window, a wider cone and about twice a fight grate's
strength, and `candle_mass`, the `candle` row's "cluster of five or more" with one small warm light, set at the edge of
the window's pool (in round 3 a pool of its own; under the ladder, RG5a, a candle cluster's light and no more). A zone
kind names the kind above that it descends from, so its step on the ladder is known.

**A wall lamp is a bare point light, as PoE2's are, hung at PoE2's own 0.40 m, and its wall takes its light.** This is
the director's ruling on a reading of PoE2's files. They were read first on the earlier extract of build 0.5.5.8 (no
longer kept as a source); on the client 0.5.5.10 the files cited are byte-identical and the kinds still all point lights
with no `casts_shadow`, 152 lights in 150 files, counted with
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/read_lights.py` (to be moved into the game repo's Tools/).
All 150 of PoE2's torches, lanterns, lamps, sconces, braziers and candles (`metadata/**`,
`Docs/Studio/tech/data/rc_proof_check_r2/scripts/poe2_lights.py`) are point lights: none is a spot and none sets
`casts_shadow` (`casts_shadow` applies only to spot and directional lights; a point light gets a shadow map only with
`profile = 42`, three Vaal sun lights). Its wall torch (`terrain/maps/bastille/doodads/walltorch01_light01.ao`) hangs
its light 1.38 m up and 0.40 m off its mount with no hood, so PoE2 keeps nothing off the wall. At the falloff the client
gives a placed light (`shaders/renderer/lighting.ffx`, channel 1: 1/d² held at a cap of 10 near the source; the
Culverts' test's `validation/torch_ratio.md` §8) the 1 × 1 m of wall nearest the flame takes 6.09 times what the floor
at its foot does, at equal albedo. Its spots (71 under `terrain/`) are staged lights: character select, previews, boss
and entrance fills.
- **Its block hangs the light 1.4 m up (PoE2's 1.38 m) and 0.40 m off its wall's face, PoE2's own,** on a short bracket,
  and its prop is a bare lamp (environment art's kit description hangs the mount there). A block light draws PoE2's
  falloff (`toolbox.md` TB2), so PoE2's stand-off is used as it stands. Measured to the wall's face, not the walk's
  edge: the Culverts' test said 0.4 m for six rounds while its lamp hung 1.08 m off the face (its
  `validation/wall_lamp.md`).
- **Its colour and radius are PoE2's wall torch's,** so its foot stands at PoE2's share, 2.00 of the player's light
  (RG5a step 3), against the zone's own PoE2 player's light (RG17). A capture confirms it with the lamp where it hangs,
  since a light by a wall gains the wall's bounce under the GI.
- **Its reach is the torch's own cutoff,** M · √(2(r + g + b)): 7.35 m for the bastille torch, its rings PoE2's out to
  about 5.4 m (RG5a step 3).
- **Nothing on the lamp keeps the wall dark: the wall's material does.** The stand-off barely moves it (bare at 0.40,
  0.75 and 1.08 m the Culverts' wall held 56–73% of a travel view's brightest 1%), and the strength is PoE2's. PoE2
  keeps its wall down by its wall's albedo: its prison dungeon wall's mean linear luminance is 1.2 to 2.0 times its
  floor's (0.046 against 0.038, read from the client), where the test's placeholder wall answers the lamp 2.6 to 3.1
  times a wall of the floor's albedo and took the frame's p99 to 50–54, over the zone's ceiling of 40 with no effect on
  screen. So a zone on placeholder walls says so in its frame-ceiling row and keeps the lamp: the wall's own material,
  held to the value band (`Docs/ArtStandards.md` §2 EA3: no lighter than the floor; PoE2's 1.2 to 2.0 times), is
  environment art's decision, and its share of the top is judged with a fight running (RD1), as the travel view's isn't.
  The hood (a spot tipped 35° out from its wall, 130° and 160°: rounds 4 to 10 of the Culverts' test) is a departure
  from PoE2 a zone may argue in its spec only where its real wall still reads over the band (the test's
  `validation/round4_trims.md` §3).

**A light flat on a wall burns it.** Put a wall lamp's light where the flame hangs, never on the surface: in round 3 of
the Culverts' test a lamp a hand's width from its wall put the wall at the top of the frame (47 points at its p99, the
wall 54% of the brightest 1%).

**What the prop's maker needs to know about a block** (the list comes from environment art's reading of the Culverts'
test). Beside the light's own keys:
- **mount or light-only object.** A source with no kit piece at the light's position is a light-only object (RG11),
  never a mount: an opening in a vault nobody draws, 7 m above the middle of its pool, can't hang on a wall piece,
  because a block light rides its mount at its `position` in the mount's frame (technical art's `lights.md` §3). What
  lighting needs from environment art is then the visible cause (the grate, the window, the stair head), not a mount;
- **for a mount:** its name, its height on the prop, its offset from the surface behind it, and where its forward
  points;
- **how many flames make it** (a `candle` cluster gets a light from five up; fewer is a flame with no light);
- **its reach:** the radius at which its pool falls under a point over the floor round it, so a seeded dressing pass can
  keep a prop's pool out of a fight's core (the warm kinds share a telegraph's hue);
- **where its props stand:** against which wall and within how far of which feature, never a point on open floor. A prop
  with a collider can't stand on the walk, and clusters go against walls (environment art's rules), so a light on open
  floor is a light whose prop will be somewhere else;
- **for an opening's spot:** the opening's real size on the floor, its bar or spoke count and width, so the piece that
  casts its pattern matches the light's cone.

The gather has no cap per screen, so how many lit props dressing puts on one screen is a cost in milliseconds
(`budget.md`), not a count that culls them.
*Check:* every `LightSocket_<kind>` in environment art's kit description is named by a block's `bone_name` (an unknown
name logs "Light has invalid bone name" and rides the object); every block loads (`LightsBlockReader`); `place.py` (the
Culverts' test's script, or the zone's own) reports no opening pool on a tall blocker and no prop's light on open floor.

**RG5a. The ladder: how much each kind of source may light.** The ladder is the director's ruling, made on eleven PoE2
stills: the main source of light in a map should come from either the sun, the moon or the player. Its four steps:
1. **Sky light,** the sun or the moon through an opening, is the only fixed light that may match or beat the player's
   light. The `opening` kind and its zone kinds, and an `exit` open to daylight.
2. **A big open fire** (a brazier, a bonfire) gives a local pool about 3 m across its reach, up to roughly the player's
   light and under it. The `brazier` kind.
3. **Small flames and lamps** (a candle, a cluster of candles, a torch, embers, a lantern, a wall lamp) light their foot
   as PoE2's own light of the same kind lights its foot against PoE2's player light. That is the director's ruling; the
   shares are read from PoE2's files at the falloff the client gives a placed light: **a wall torch about twice the
   player's light at its foot, a lantern about one and a third, a single floor candle about three quarters, a floor
   cluster of candles about twice.** A kind's share is PoE2's median for the lights its kind follows (below), written
   beside its block in the lighting spec §2, and its block's colour is set so its foot, read without its own glow,
   stands in that share to the zone's own player's light at the feet. How far it lights follows PoE2's lamps of its
   kind, also by the director's ruling: candles a metre or two (the ladder's first "a metre or two" now holds for
   candles only), a wall lamp out to about 5.4 m, a lantern as far as PoE2's lanterns at their heights; its block
   carries their median radius, so its rings follow PoE2's (below). How bright the flame or the lamp itself looks is set
   per prop: a source that is bright by nature may read above the characters, and what it lights stays under them. The
   `candle`, `torch`, `lantern` and `glow` kinds.
4. **Points of interest** (chests, waypoints, checkpoints) are bright themselves, above the characters, with a small
   colour tint on what is beside them and no real pool. The `beacon` kind.

Lit surfaces stay under the characters (the same ruling; `Docs/ArtStandards.md` §2 EA3). A mass of candles' foot is the
exception PoE2 makes: it keeps PoE2's floor clusters' share, about twice the player's light (the director's ruling: copy
PoE2).

**So a zone's pools are sky light and the player's light, and a warm source is a mark.** A crew lantern or a mass of
candles can't be "the zone's one warm pool": the Culverts' test's round 3 made its massed candles that (a light of 3.0
reaching 4.5 m, reading 27 points at its foot, above the player's own pool), and round 4 took them, the lanterns and the
checkpoint's light down to the ladder. A lamp's foot stands at PoE2's share of the player's own, and its pool reaches as
far as PoE2's lamps of its kind (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/reach.md`): what keeps
it a mark is that it is PoE2's own small light, on a socket, with no pool the ladder doesn't give its kind, where round
3's massed candles took a light no PoE2 share asked for. A space that wants a warm pool wants a fire big enough to give
one, and whether the space gets that prop is level design's and environment art's decision: lighting states the need. A
small flame asks for no map: PoE2's lamps set no `casts_shadow` and no `profile` 42 (RG5), so it is marched as every
tiled point light is (RG14).

**The shares are in linear light,** each foot against the player's feet with the floor's own level taken off both: where
the player's pool reads 25 points at the feet over a 3.5-point floor, a single candle's 0.74 is about 22 points at its
foot and a lantern's 1.36 about 29. Step 2's "about 3 m" and the candles' "a metre or two" are still readings by eye
from when the ruling was made, on stills that were not yet study frames; lighting's own measurement of them on study
frames sets those bands, and it has not been made.

**Where step 3's shares come from.** They are read from PoE2's files, on the earlier extract of build 0.5.5.8 (no longer
kept as a source) and on the client: the Culverts' test's `validation/torch_ratio.md` §8, whose
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/poe2_torch_ratio.py` version 2 prints them; version 1 is
the same file's §1 to §7. Each PoE2 light's floor 0–0.9 m round the point under it, through the falloff in
`shaders/renderer/lighting.ffx` at the screen-space-shadow channel the client gives it (1 for every placed light, 0 for
the player's light: `PathOfExile.exe` 0x1412b3810), against the Black Chambers' player light (`3_17.env`) at the feet.
Channel 1 is 1/d² held at a cap of 10 within 0.131 of the radius, where version 1 gave every light the player's soft
core, so the shares rose. The lights each kind follows, and their medians:
- **a wall lamp:** PoE2's bastille wall torch (`terrain/maps/bastille/doodads/walltorch01_light01.ao`): **2.00**
  (version 1: 1.27);
- **a lantern:** PoE2's seven lanterns: **1.36** (0.93). Five hang from a bone whose height is read from the light's
  "off" state, 2.51 m up (a deduction: the skeletons are in neither the extract nor the client's index under their
  paths); with them 0.5 m lower or higher the median is 2.02 or 0.97. Ours hangs where theirs do, 2.51 m up (the
  director's ruling: copy PoE2; the Culverts' test's rig version 14: 20.0 at 10.3 m, its foot at PoE2's share);
- **a candle:** PoE2's single floor candles, the crypt's (`graveyarddungeons/cryptcandle_v01_*.ao`, 0.18 to 0.29 m up):
  **0.74** (0.26);
- **a mass of candles:** PoE2's floor candle clusters (`graveyarddungeons/candle_group_v01_01/02/03/04/06.ao`, 0.5 to
  1.3 m across, flames 6 to 17 cm up, no hull: the Mausoleum of the Praetor, the Tomb of the Consort, the Crypt map, the
  Derelict Catacombs; that a mass of candles follows these and not every candle is the director's ruling): **2.09**
  (0.91). Not the Oriath procession stands hung 2.9 m up that gave version 1's every-candle 0.266.

For reference at channel 1: every torch 2.10, every brazier 2.72 (step 2's "up to roughly the player's light" is the
ruling; a brazier kind is set from its own reading when a zone has one), the warm church racks 1.61, every candle with
the floor's 0.39. Version 1 also skipped every light under 0.3 m up, the floor candles among them. Tile lights (`.tgm`)
and mesh lights (`.fmt`) are not a prop's and enter no kind's share. A kind with no PoE2 lights of its name takes the
nearest name's median and says so.

**A foot is read without the source's own glow** (the director's ruling, on a reading of PoE2's client). PoE2's share is
its lights alone: every environment candle flame material sets its GI multiplier to 0, so its flames add nothing to its
GI, and its bloom adds under half a point at a candle's foot. Ours carries more: the Culverts' test's massed candles, a
0.5 m prop, lost 1.2 points at their foot when the flames' emissive went from 4.0 to 2.0, two thirds of it bloom and a
third the GI gathering the emissive (its `validation/candle_mass.md`; the GI runs on the Default bundle). So the reading
is like for like: each kind alone with its emissive at 0 and bloom off (the `bloom_strength` option at 0), against the
same view with no source and the player's light at the same foot, also bloom off (the test's `make_variants.py reach2`).
The kind keeps its emissive for its look (RG8); the glow then adds a little over PoE2's share on screen, as it does over
PoE2's own lights in PoE2.

**A kind's reach is PoE2's by construction.** PoE2's falloff, read from the client 0.5.5.10, is drawn for every block
light by the URP patch's hunk G (`toolbox.md` TB2). A block point light stops at its cutoff M √(2(r + g + b)) and falls
as PoE2's does, so a light that carries the median radius of PoE2's lamps of its kind and hangs where they do follows
their rings. **A kind hangs or stands where PoE2's lights of its kind do** (the director's ruling: a lantern at PoE2's
lanterns' height), since raising a light from 0.9 to 2.51 m cuts its foot five-fold for the same colour and widens its
pool from 3.6 to 7.2 m, which no radius can do (measured in the Culverts' test). Where a kind still stands lower than
PoE2's lights of its kind (the massed candles, 0.3 m against 6 to 17 cm), it can't follow them at any radius; it takes
the smallest radius past which its rings move by under 0.3 points (radius is cost, RG7), and the shortfall is said in
the zone's spec. `Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/poe2_reach.py` fits it; the Culverts'
lamps were set before block lights drew PoE2's falloff and have still to be derived again under it.

**A share is read, not carried** (seen on a capture of the Culverts' test, read again at its own camera). Strengths
carried over by arithmetic from an older capture of the same slice light their foot at two thirds to four fifths of
PoE2's share once the ground and the GI had changed under them (the first reading was under half, through the wrong
camera; the corrected figure is the same batch scaled linearly, not a capture of its own), while the player's own light
read the same as before (why is not measured; our guess is the warm lights on the new ground's colour, or the GI). So a
kind's strength is set from a capture that reads its foot against the player's light standing at the point under it, on
the same floor in the same batch (the test's batch `reach2`), and captured again to confirm; and it is read again
whenever the ground under it changes. **The confirming capture can move it again** (seen in the same test): set at the
strength one capture asked for, two of four kinds landed 0.4 and 0.9 points over PoE2's foot, and a second reset from
that capture put all four within 0.3, so a strength is final only once a capture at that strength reads within the band.
A foot ring that gains less than the ring beyond it is hidden (a parapet, a mask that misreads one) and is NOT ASSESSED,
never a share; first lay the masks over the frame (`metrics.md`, "Masks project through the batch's camera"), since a
misplaced mask reads the same way.
*Check:* `validation/reach.md`: each warm kind alone, no player's light, against the same view with no source and
against the player's light standing at the same foot, each read without the source's own glow (emissive 0, bloom off):
the floor at its foot against its kind's PoE2 share of the player's light there (within two points), and the radius at
which its pool falls under a point over the floor round it, against PoE2's own lamps of its kind at the same share
(`poe2_reach.py`: on the test's floor the wall torch 5.4 m, the lanterns 7.2 m, the floor candles 1.8 m, the floor
clusters 3.6 m; step 4: about one). M7 with a fight running still decides whether a source's own body outranks gameplay
(RD1).

**RG6. Retired.** There is no effect pool and no own light: every light, a prop's or an effect's, is a block in one
gather with no cap per screen (`budget.md` LB4; technical art's `lighting-support.md` L1).

**RG7. Radius is reach and cost: PoE2's falloff** (read from the client 0.5.5.10, `renderer/lighting.ffx`; drawn by the
URP patch's hunk G; `toolbox.md` TB2). A block point light's `radius` is its median radius M: it reads about 0.2 of its
colour at M, falls as 0.2 (M / d)² past it, holds at no more than 10 times its colour near the source, and stops at its
cutoff M √(2(|r| + |g| + |b|)), 2.45 M for white. The cutoff is its URP range, and in URP every pixel inside a light's
range pays for the light: radius and colour together set reach and cost. Channel 1 (every object's light) has a sharp
core (k 100); channel 0, the player's light, a soft one (k 7.07). A spot is linear in distance to its `radius` (its
range) and linear across its cone, from `penumbra` (the inner half-angle) to `umbra` (the outer). So a radius copied
from PoE2 goes into the block as it stands. It holds on a real effect: Flame Wall's light (median radius 300, a dim
orange, colour sum 0.30, read from PoE2's files) ends at 300 × √0.6 = 232 units, 1.26 character heights, and the
director's PoE2 clip shows its light gone by 1.5. A dim light ends inside its own median radius.
*Check:* the Rendering Debugger's lighting-complexity view at the worst capture point; a light whose radius can be cut
by a quarter with no visible change in the capture is too wide.

**RG8. An emissive, its bloom and its light are authored as one set.** An emissive surface lights nothing in URP without
a light or a GI pass. For each kind the spec records three numbers together: the emissive's HDR value (which sets its
bloom), the block light's colour and median radius (which set its pool), and the pool's hue, which is the emissive's a
little less saturated on stone. **The light alone sets the pool, the emissive the source's look** (the director's
ruling, RG5a): a kind's strength is set from its foot read with its emissive at 0 and the bloom off, as PoE2's share is
its lights' alone (PoE2's environment flame materials set their GI multiplier to 0), so changing a kind's emissive or
its prop's size moves its look and leaves its light where it is. What the glow adds on screen (on the Default bundle the
GI traces an emissive surface at 20 times its emission, technical art's `radiance-cascades.md`, and the bloom spreads it
over the foot: 1.2 points at the Culverts' test's 0.5 m candle mass between emissive 4 and 2) is the look's, never a
reason to cut the light. One drifts from the others unless they sit in one row. Lights have no rendering layers
(`toolbox.md` TB7), so the tiny "core" light that lights only its fixture, which Unity shows in its URP 3D sample's
lighting deep dive, has no place here: a prop that looks dead beside its own glow is its material's to fix.
**An emissive in a reserved hue stays low enough to keep its hue.** Bloom and the clip at the output take a strongly
over-range colour toward white. The Culverts' test's checkpoint lamp at five times (0.12, 0.38, 1.0) read as a pale cyan
and won only on value, with a chroma gap of 8 against a band of 15; at 1.5 times a deeper blue (0.05, 0.25, 1.0), with
its light raised from 2 to 3, it won on value and on chroma at the chamber's door (23 and 18) and on chroma beside the
exit's daylight, as PoE2's checkpoints do (RD9; the test's round 3, its `validation/round3_trims.md` §4). A still deeper
blue at a stronger light turned the floor round it blue.
**With no tone curve a warm emissive over 2 turns yellow.** This was seen under URP's tonemapping None, which PoE2's
chain keeps: linear HDR clipped at 1 (technical art's `post-chain.md` PC3; the Culverts' test's round 6, its
`validation/tonemap_none.md` §4). Every channel clips at 1, so at 3 and 4 times a 1,900 to 2,100 K flame's red clipped
and its green climbed after it: lemon yellow (Lab hue 94 to 99, where the flame reads 84 to 86). At PoE2's own 2 times
(below) only the red clips and the flame stays orange; the test's flame kinds are at 2.0 since its rig version 10. The
grade keeps a hue by l = max(R, G, B, 1) before its lookups, and the output still clips each channel: the flame's hue
has still to be read again under PoE2's chain. A blue beacon at 1.5 clips its blue and keeps its hue, and gains chroma
(43 to 58).
**Fire in PoE2 glows by black body, and is bright:** about twice white at 3,000 K, and the burnt grass and ground beside
it go nearly black, to 3% (technical art's reading of the renderer's shaders, build 0.5.5.8). So a fire kind's emissive
sits over 1, at about 2, and blooms (`grade.md` GR7), and its scorch is near black; the scorch is environment art's or
the effect's, never a darker light (our own reasoning).
*Check:* with emission switched off in the Rendering Debugger the pool still sits where the source is; with lights off
and emission on, the source still reads as the cause. A torch must look like it lights its wall.

**RG9. Retired.** PoE2's lights have no layers and its zones no fill or rim (`toolbox.md` TB7); a surround with no form
is its material's, the sun's, the cubes' and the GI's (`gi.md`).

**RG10. Flicker is a style string, and it is bounded** (PoE2's light styles, read from the client 0.5.5.10;
`LightStyle`). A block light's `style` picks a built-in (0 `z`, steady; 1 flicker; 2 pulse; 3 blink, `AZ`) or its
`custom_style` a string of letters, read at `style_speed` letters a second: each letter is (letter − `a`) × 0.04 of the
state's strength, lower case sliding to the next and upper case stepping; `randomise_start_time` starts each light at
its own point, so a row of torches doesn't pulse together. A style moves strength, never position (a point light's reach
moves with it: a dim letter shortens its cutoff as PoE2's does), and never enough to change what can be read (the Game
Accessibility Guidelines advise against flicker). Two shipped bounds: a forge's pool swelling between 24 and 33 points
over 2 to 4 s (No Rest for the Wicked), and a campfire's ground moving between 13.5 and 16.9 several times a second
(Diablo IV). In both the frame's median moves by under 2 points and nothing changes place (measured on the clips and
embedded videos of the ArtStation pages of Carmen Schneidereit, senior lighting artist on No Rest for the Wicked, and
Mike Marra). They are *uncalibrated* starts for M13's band.
*Check:* M13 on a five-second static capture beside a flickering source: the frame's mean value moves by less than the
band allows.

## Lights that aren't on a prop

**RG11. Light-only objects hold every light that has no prop, and they hang on the layout's named features** (technical
art's `lights.md` §3, `lighting-support.md` L2; the features are zone generation's result,
`Docs/Reference/PoE2/zone-generation-design.md` §10.1). A landmark's light, an arena's key light, a lit guidance cue,
the light on an exit, a shaft from a vault nobody draws: each is an empty with an `ObjectLights` and only a block.
**Where it stands is never a seed's position**: zone generation lays a new seed at every load
(`zone-generation-design.md` §1, §8), so a position is always on something the generator's result names
(`TerrainResult`). Two ways, PoE2's first:
- **One of a room's or a tile's own objects**, which is how PoE2 carries a zone's lights: the generator turns it with
  its room or tile (RG2). A room's object list is environment art's `.armobj` and a tile's its `.tmd`
  (`zone-generation-design.md` §3.2), so the row is environment art's to add: lighting states which object, where and
  why, and writes the block's values (RG5).
- **A row of the zone's `light_objects.json`** (version 2, `templates/light_objects.json`), placed after generation by
  `FeatureLights.Place` (`Assets/Game/Core/World/Lighting/FeatureLights.cs`) on one of the result's features:

| `on` | The feature | `cell` (subtile cells, 10.87 cm) |
|---|---|---|
| `room` | a laid room, by its `.arm` name (one light for each time the room is laid) | a cell of the room's own W·23 × H·23 frame, as an `.arm` object's |
| `point` | a room's point by `group` and id: group 8 `default` (the arrival), `entranceN` (the N-th connection: the way back, the way on), `checkpoint`, `checkpointN`, `telepad`; group 3, PoE2's named object spots (ours `ARPG/Landmark`, `ARPG/Vista`, `ARPG/Quest`: `zone-generation-design.md` §8); group 10 | an offset along the point's direction and to its left, in the room as authored |
| `sector` | a sector by name (`boss_sector`, `safe`, a master's `GraphSectorName`) | from the sector's centre, on the map's axes |
| `boss` | pass 19's boss rectangle (empty in the client's own runs: `zone-generation-design.md` §5, row 19) | from its centre |
| `transition` | every tile whose objects mark it an area transition (tile byte +0x16f bit 0) | in the tile's own frame |

A point's direction is radians from +x towards +y (`Docs/Reference/PoE2/zone-generation/04-rooms.md` §5), and it is what
"an offset in the feature's own frame" means. A room's and a point's cells are turned by the laid room's orientation
exactly as the generator turns the room's own points (read from the client: `16-overlays-storeys-finish.md` §5.2,
0x14200ab64; `RoomFrame`), so a row authored at a point lands where an `.arm` object at that cell would, in all eight
orientations, and a mirrored room flips it (RG2). A feature the layout lacks places nothing and is reported, never
guessed.

**A checkpoint, a waypoint and a transition light themselves** (read from the client 0.5.5.10 with
`read_lights.py --match checkpoint`). The generator inserts no checkpoint: a checkpoint is a room's or a tile's object
standing on its group-8 `checkpoint` or `checkpointN` point (the object's `checkpoint_number` pairs with N: our own
deduction from `04-rooms.md` §9). All 27 of PoE2's checkpoint objects (`Metadata/Terrain/Doodads/Checkpoints/`) carry
their own `point_light` block, `idle_off` until the object's `activate` animation turns it `idle_on`
(`ezomytecheckpoint.ao`: radius 400, colour 2.20 0.72 0.08, style 1, on the `aux_torch_up` bone); the waypoints' glow
objects carry theirs (8). So a checkpoint's light is its object's block, keyed on the object (lighting's values, RG5); a
`light_objects.json` row on its point stands in only while the object has no block. There are no fills or rims (RG9).
*Check:* every light in a lit scene is the sun, the player's light or a block light, and the scene's
`LightGather.WriteReport()` lists every block light as tiled, dynamic or why it is off. No row of a `light_objects.json`
carries a position or a seed, and a Core test holds each zone's file to its features over 40 seeds (the Culverts'
test's: `FeatureLightsTests`).

**RG12. The review rig.** Environment art dresses under "basic light" (`Docs/ArtStandards.md` §2 EA16, EA27), and a
dressed zone should be judged under a known one. Lighting supplies one neutral area file for every zone: a white sun at
a fixed φ and θ, one flat neutral cube as both of the area's cubes, no fog attachment, the identity grade, no clouds
(`clouds_intensity` 0: RG18), and bloom off in its captures (the `bloom_strength` option at 0). Its values are in
`metrics.md` §4. It is for judging materials and values. The lighting pass replaces it.
**The rig's reflection is its own ambient:** the diffuse and the specular cube are one flat cube at the ambient's 0.108
linear, baked by `CubemapBake` from a flat image. Without an area file a scene built from an empty one reflects Unity's
default sky on every wet or glossy surface, white and brighter than an underground floor (`toolbox.md` TB8a). That
happened in round 1 of the Culverts' dressed slice, where a judge working only from the captures read the sump as "a
flat rectangle reflecting a cloudy sky" (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/validation/judge_r1.md`,
the second gap it lists). PoE2 lights an area's ambient and its reflections from one environment: 517 of the 531 area
files that name a diffuse and a specular cube name the same cube for both, under one `env_brightness` (read from PoE2's
area files, their `environment_mapping` section). A uniform cube of radiance L lights a matte surface to its albedo
times L, and the cubes' sum multiplies it by E + `gi_additional_env_light` (`toolbox.md` TB8), so the rig sets
`env_brightness` 1, `gi_additional_env_light` 0 and `direct_light_env_ratio` 0 to keep the grey world at 0.108 (our own
reasoning from the sum).
*Check:* environment art's value-band captures name the review rig; a zone's own key never appears in a capture that
judges the dressing; the review rig's area file names the flat cube for both keys, and no water, puddle or iron in such
a capture shows a sky or anything brighter than the rig's grey that isn't the key's highlight.

## Which lights cast shadows

**RG13. Design the zone to read with the sun's map and the march, then add mapped lights** (PoE2's plan, read from the
client 0.5.5.10: `Docs/Reference/PoE2/rendering/09-shadows.md` §9.3, §9.8). On both bundles the sun has its map and
every tiled point light is marched, the player's light among them; a zone's flagged spots and profile-42 point lights
keep their maps on Low as on Default, as PoE2's `shadow_type` Low keeps them. A flagged light's map can go in any frame
where four others outscore it at the eye, with no fade, so the look must survive without it (`budget.md` LB2).
*Check:* the capture set passes the readability checklist on both bundles with the local maps off (the harness's
`-perf-local-shadows off`) before a flagged light is counted on.

**RG14. Few mapped lights, chosen by what they do for play.** After the sun: a light that shapes the walkable edge or a
doorway, an arena's key light, a light whose moving shadow warns of something. Never a light whose shadow is decoration
(a craft rule from lighting's research, after Vivian Yen's "Let There Be Light: How We Do a Lighting Pass" at Ratloop
Games Canada and Riot's "VALORANT Shaders and Gameplay Clarity"). Counted in maps: four a frame, the sun's first, each
S / 2 of `shadow_type`; a spot is one map and a profile-42 point light one (it casts as one downward spot of 179° over
the hemisphere below, where PoE2 has a paraboloid map: `Docs/Studio/tech/rendering_differences.md`). The pick sorts by
type (sun, point, spot) then score round the camera's eye, so a flagged point light outranks every spot, and a flagged
light a read depends on stands where no more than three others are flagged in its view (our own reasoning from the
pick).
**PoE2's plan, from its client** (the client 0.5.5.10; `Tools/poe2/rendering_read/area/test_lights_blocks.py`: 2,333
lights in 2,111 files, 2,217 point, 102 spot, 10 `directional_limited`, 3 profile-42 points): the sun has one map with
no cascades and no distance fade; mapped lights are few and its lamps are none of them (RG5); every other light is a
tiled point light whose only shadow is the screen-space march toward it, for lights over 50 units of radius
(`toolbox.md` TB6). So a rig is a sun, a few flagged spots, then many unflagged small lights.
*Check:* the lighting spec §1 lists each flagged light per space with its reason; `budget.md` LB2.

**RG15. Effect lights never cast shadows** (`Docs/Engineering.md` §10; technical art's `lighting-support.md` L1).
*Check:* no effect's block sets `casts_shadow` or `profile` 42; the gather's report.

**RG16. Soft over sharp, through PoE2's filter** (read from the client 0.5.5.10, `shadows.ffx`:17-122; technical art's
`lighting-support.md` L4). Soft over sharp is a craft rule from lighting's research; Blizzard's March 2022 quarterly
update calls Diablo IV's lighting "soft". Every map is read with a blocker search of 7 taps on a hexagon setting the
kernel to saturate(0.2 + `shadow_scale.w` × the deepest gap), then 7 comparison taps; URP's soft-shadow qualities are
not used. The sun's softness is the area's `penumbra_radius` and `penumbra_dist`; a spot's is PoE2's constant (0.003,
0.003, 0.0025, 100000), so it is not a light's own value.
*Check:* the area file's `penumbra_*` keys are set, or left at PoE2's defaults on purpose, and the spec says which.

## The player's light and the clouds

**RG17. A dark zone is lit against the player's own light.** This is the director's ruling, following PoE2: the player's
light is the light radius every ARPG has, the player emits it through the light radius stat, and PoE2's is a very bright
white light whose shadows show in the director's PoE2 stills. Every dark zone assumes the player's base light. The
zone's own lights are marks and mood, and a stretch may be lit by the player's light alone. Light radius is a character
stat (game design's), so a zone is lit and checked at the stat's **base** value, never a raised one: no zone may need a
bonus to read (our own reasoning).
**The evidence.** PoE2's area files set a player light per area, and it barely changes with how dark the area is (read
from PoE2's area files; `poe2-model.md` PM28). A pool of light travels with the player in every dark zone studied: in
the Black Chambers about 29 points at the feet, 11 to 12 at 1.5 to 2 character heights, and down to the 3-point ambient
by 3.5 to 4; in that zone's unlit halls it is the only light (measured on the director's recorded Black Chambers run,
and re-read through PoE2's camera as a pinhole, where the first reading's 27, 13 and 3.5 stood within two points).
Blizzard says the same of its own games: on Diablo IV, "the player light was ... probably the most significant factor in
getting the look of the game right", found only a year and a half before shipping (Mueller, The Pillars of Hell, GDC
2024; a machine transcript, and the two transcription models disagree on "light" against "life"); in Diablo II:
Resurrected "the darkness in dungeons beyond the player's light is total" and the light casts a shadow (Todisco, An
Overview of the Diablo II: Resurrected Renderer, GDC 2022). An earlier position, "a zone reads with no player light",
was stricter than both models and is dropped.
**The other model.** No Rest for the Wicked has no travelling pool. Where its player steps from a moonlit strip onto
unlit paving, the ground at the feet reads 12 against 9 a character height away, and the figure keeps a bright end of
58–61 as the ground under it falls from 29 to 12. Its dark places are lit by fixed patches two to five character heights
across, with black between (measured on the clips of Carmen Schneidereit's ArtStation pages). The game follows PoE2;
this is what the frame with the light off is compared with.
**What it is: PoE2's own light** (read from the client 0.5.5.10; `PlayerLightMath`; technical art's `lights.md` §4). A
point light of 800 units of median radius × max(0.5, (1 + `virtual_light_radius_+%` / 100) × the blindness ramp),
coloured by the area's `player_light` colour × its intensity × 0.5 (turning red over a second on death), 100 units above
the feet and offset (−22.5, −83.5) toward the camera's side, turned with `camera.z_rotation`; channel 0, PoE2's soft
core (`toolbox.md` TB2), `distance_threshold` 130. Game design's light radius stat and `Blinded` drive it through
`EnvironmentSettings.PlayerLight`. It has **no shadow map on either bundle**: its shadow is PoE2's screen-space march on
channel 0, as PoE2's is (technical art's `quality-tiers.md` Q10; `budget.md` LB2a). The area sets its colour and
intensity: the Black Chambers' (0.92, 0.96, 1.0) at 1.91, the client's defaults (1, 1, 0.7) at 1.0 (read from PoE2's
files); PoE2's area files give it the key's hue, and a zone that tints it says why in its spec. The player's light's
range, strength and colour are the director's call. The Culverts' test's stand-in (a Unity light 2.4 m up and 1.5 m
toward the camera, on URP's falloff) is replaced; the pool's rings at the feet, at 1.5 to 2 character heights and at 3.5
to 4 have still to be read on the real light against PoE2's frame reading (29, 11 to 12 and 4 through the pinhole).
A capture scene holds one player: a second player's light 13 m away lifts the first view's floor by several points.
*Check:* the capture set's base frames have the player's base light on (the stat at 0); one pair shows the same view
with it off, measured for the figure (M5) as well as the floor; the readability checklist is run at base light radius;
`validation/light_counts.md` shows it marched and not mapped.

**RG18. The sun's pattern is the cloud term; no light carries a cookie** (PoE2's, read from the client 0.5.5.10:
`shadows.ffx`:53-69, `Docs/Reference/PoE2/rendering/09-shadows.md` §9.7). The area's `clouds` section darkens the sun's
shadow with noise where the ray to the sun meets a plane 1,000 units up, at `clouds_scale`, scrolled along
`clouds_velocity`, shaped by `clouds_midpoint` and `clouds_sharpness`, cleared round the player by `clouds_fade_radius`
with `clouds_pre_fade` and `clouds_post_fade`, and mixed in by `clouds_intensity`. It is the zone's, so it never breaks
a tile's rotation. `clouds_intensity` defaults to 0.9: an area that leaves the section out draws clouds, so an
underground zone sets it to 0 or says why it doesn't. The noise is ours, not PoE2's texture. A block has no cookie key
(`toolbox.md` TB4).
*Check:* the area file writes its `clouds` section, `clouds_intensity` among it.

**RG19. Retired.** Lights have no rendering layers (`toolbox.md` TB7), so no light lights the fog alone (every light
lights it: TB12) or characters alone; no character has lights of a rig's own (the director's ruling; the Culverts'
test's `validation/hero_light.md` §3 compares four ways to light the hero).
