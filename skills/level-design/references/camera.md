# The camera: what it frames and what it hides

Every layout rule about "up-screen", "across the screen" and "the camera side" comes from the numbers here. Re-derive
them when the camera changes. The formulas are in `/home/george/dev/ARPG/.claude/skills/arpg-level-design/scripts/camera_frame.py` (to be moved into the game repo's
Tools/); the same numbers sit in the sweep's occlusion test (`LayoutValidation`) and in the Unity greybox's camera
(`LevelDesignGreybox`'s `Play*` constants).

## 1. The play camera

The play camera is Path of Exile 2's whole camera: **48.71° above the ground, a 30° vertical field of view, 21.4 m
from a look-at on the ground 0.51 m toward the camera from the feet.**

PoE2's client builds its camera from a fixed offset, eye = target + (-1000, -1000, -1610.75) world units with z down,
so it looks down the screen's diagonal at atan(1610.75 / (1000 √2)) = 48.71°. The client's own numbers (offset, field
of view, planes) are in `Docs/Reference/PoE2/rendering.md`, the paragraph "The camera".

**In our camera's terms.** Our camera looks at the player's transform, 1 m above the feet (the NavMesh agent's
`baseOffset` is 1). The same eye is then: **yaw 45° (it sits south-west of the player and looks north-east), pitch
48.717°, 30° vertical field of view, 20.1 m from the look-at, the look-at pulled 1.39 m toward the camera along the
ground.** The camera stands 16.10 m above and 14.65 m behind the feet. The conversion is geometry: the look-at moved
1 m up its own sight line is 1/sin 48.717° = 1.33 m nearer the eye and 1/tan 48.717° = 0.88 m further toward it.
`camera_frame.py 48.717 30 20.1 1.39 1.0` frames the same as PoE2's to the centimetre.

In the game this is `IsometricCamera`'s `PlayDistance` 20.1 m and `PlayLeadIn` 1.39 m at pitch 48.717°
(`Assets/Game/Presentation/Camera/IsometricCamera.cs`); `PlayCameraTests` pins the eye 16.10 m above and 14.65 m
behind the feet. The greybox and the game frame alike.

A pitfall worth knowing: a 1.42 m lead-in at 21.4 m from the raised look-at also puts the feet 53% up the screen, but
from an eye 1.33 m further back along its sight line (17.08 m above, 15.54 m behind the feet). That eye frames wider
than PoE2 (the figure 10.4% of the screen's height against 11.1%). Solving only for where the feet sit on the screen
is not enough; the eye's position has to match.

**Zoom.** PoE2's zoom tilts the camera: from 48.71° fully out to about 29.7° fully in, at 0.52 times the distance, the
tilt mostly near the close end (measured from one capture of the game). Ours copies it. Every figure in this skill is
at full zoom-out, the play camera.

**Planes.** The game camera's planes are PoE2's: near 0.75 m, far 30 m (PoE2's `near_plane` 75 and `far_plane`
3,000 world units), set from the area file's `camera` keys (`Docs/Reference/PoE2/rendering/07-area-settings.md`).
The far plane clears the eye's 29.0 m to the top edge's ground, and the near plane is 20 m short of anything the play
camera frames, so the planes move no layout. That the far plane just clears the top edge is also a check that the
angle, the field of view and the distance belong together.

**An area file can turn the camera.** The `camera` block's `z_rotation` is a yaw of the camera's orbit about the
vertical (same page). PoE2 sets it in 3 of its 870 area files and turns the camera in one, a town
(`gallows/3_town_timechamber_past.env`, 1.7 rad; the other two are 0 and 0.001). A zone's area file leaves it at 0:
every up-screen rule in this skill (T4–T7, N9, N12, G8) is written for the unturned camera.

## 2. What the play camera frames

On flat ground at 16:9 (computed by `camera_frame.py`). The second column is the camera the game used before it took
PoE2's (yaw 45°, pitch 57°, 45° vertical field of view, 11.5 m, look-at pulled 0.8 m toward the camera). It is here
only so that old captures shot at it can be read.

| | The play camera (48.71°, 30°, 21.4 m) | The earlier camera (57°, 45°, 11.5 m) |
|---|---|---|
| Camera above / behind the feet | **16.11 / 14.65 m** | 10.64 / 7.06 m |
| Ground ahead (up-screen) to the top edge | **9.5 m** | 8.4 m |
| Ground behind (down-screen) to the bottom edge | **6.7 m** | 5.1 m |
| Total depth | **16.2 m** | 13.5 m |
| Across, at the player's depth (21:9) | **20.7 m (27.2)** | 18.8 m (24.7) |
| Across, top edge / bottom edge | **26.7 / 16.5 m** | 25.6 / 14.7 m |
| The feet, up the screen | **53%** | 51% |
| A 1.8 m figure's height on screen | **11.1%** | 10.7% |
| A 1.8 m figure whole in frame up to | **6.8 m ahead** | 5.8 m ahead |
| A post at the screen's side edge leans out by | **28°** | 48° |

Notes on how the play camera's numbers were fixed:

- **The distance depends on the unit scale.** PoE2's camera sits 2,143.5 world units from its target. At the scale
  PoE2's tiles were copied at (1 unit ≈ 1 cm: a 250-unit cell is 2.5 m) that is 21.4 m. At 108.7 units to a metre it
  would be 19.7 m, which would make PoE2's 3 × 3 tile 6.9 m rather than 7.5 m (at 19.7 m the camera stands
  14.82 / 13.48 m above and behind the feet and shows 8.7 m ahead, 6.2 m behind, 19.1 m across). One capture sides
  with 21.4 m: the player stands 158 to 168 of 1,440 pixels tall (11.3%, two frames), which a 1.8 m figure is at
  21.0 m.
- **PoE2's look-at is not in the client's numbers.** In that capture the feet stand 53.3% up the screen, which a
  look-at on the ground 0.51 m toward the camera from the feet gives at 21.4 m (0.47 m at 19.7 m). This rests on one
  capture.
- **PoE2's far plane** (3,000 units: 30 m) just clears the eye's 29.0 m to the top edge's ground.

**PoE2's framing against ours.** In 1440p recordings of PoE2 the character fills 11–13% of the screen height; our 1.8 m
figure fills 11.1% at the play camera. PoE2 shows roughly 18–20 m across at the player; the play camera shows 20.7 m.
No pull-back is needed to match PoE2's everyday framing. Rhys Abraham (GGG, 2019) said "every area is designed around
the new camera angle" and that zoom-outs exist only "where terrain supports them"; none was seen in any recorded run,
boss fights included.

## 3. Occlusion on the camera side

A blocker of height *h* standing a horizontal distance *d* toward the camera (south-west) from a point on the floor
hides that point's feet if **h > k d**, and a 1.8 m figure's head if **h > 1.8 + j d**. k is the camera's height over
its distance behind the feet; j is the same from the head.

- **At the play camera: k 1.10, j 0.98.** In the sweep's occlusion test, k = 16.10 / 14.65 and
  j = (16.10 − 1.8) / 14.65.
- At 48.71° the angle sets them and the distance barely: k 1.10–1.15 and j 0.93–0.98 across camera distances from
  11.5 m to 21.4 m.
- At the earlier 57° camera: k 1.51, j 1.25.

Floor hidden behind a camera-side wall, with the wall 2 m / 5 m from the player:

| Wall height | The play camera | The earlier 57° camera |
|---|---|---|
| 1 m | 0.8 / 0.6 m | 0.5 / 0.2 m |
| 2 m | 1.8 / 1.4 m | 1.2 / 0.5 m |
| 3 m | **2.9** / 2.2 m | **2.0** / 0.8 m |
| 4 m | 4.2 / 3.2 m | 3.0 / 1.2 m |

A 1 m wall never hides a standing player at either angle (j > 0.9 needs d < 0.9 m for the head). At 48.71° every
camera-side mass hides about half as much floor again as it did at 57°, so the camera-side rules (N9, G8: camera side
low ≤ 1 m, tall masses north and east) matter more, not less.

The sweep checks both along every route on the walk grid: `occluded_feet_share` under 5%, and
`occluded_body_share` reported, with the play camera's k and j. The Unity greybox ray-casts from the real camera
position (`unity_walk_<seed>.txt`).
