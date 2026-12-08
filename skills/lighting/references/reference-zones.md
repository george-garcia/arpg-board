# Reference zones: how shipped zones are lit, broken down and measured

Use these when writing a zone's targets: pick the zones whose pattern fits, name the pattern you take from each, and
never copy a zone. Everything here was seen or measured on captures and footage of the shipped games unless the sentence
says otherwise. Values are display points (0–100, `metrics.md` §1) from our own measurements
(`Docs/Studio/research/lighting/G_capture_measurements.md`, "the capture measurements" below); positions and reaches are
in character heights (ch: PoE2's hero, 1.71 to 1.95 m by class, about 1.8 m; `metrics.md` §1), re-read through PoE2's
camera as a pinhole wherever the frame is at hand (the capture measurements §9). The full breakdowns, frame by frame,
are in the gameplay zones part of `Docs/Studio/research/lighting/F_video_notes.md` ("the video notes" below); the frames
are in `Docs/Studio/research/lighting/frames/`. They are study material: never in the game, never to the image model.
PoE2's own area-setting numbers are a different thing from these frames: a zone may copy them as content
(`Docs/Reference/PoE2Sources.md`, "The order and the copying rule"). They are read in
`Docs/Studio/research/lighting/H_poe2_area_settings.md` ("the area-settings reading" below).

**How far to trust each source** (the capture measurements §8):
- **The director's PoE2 stills** (2560×1440 PNG): the calibration set. Numbers are good to a point.
- **The director's recorded Black Chambers run** (HDR10 video, converted): medians good to about a point; peaks clip.
- **Environment art's Act 5 stills** (1280-wide frames from the same Act 5 stream; the study is
  `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md`, "the Act 5 study" below): ratios and order. The study's
  values are luma on gamma-encoded sRGB, 0–255: about our points times 2.55 for near-grey pixels.
- **ExileCon 2026 streams:** ratios and hue. The keynote feed never reads under 6 points; saturation reads about half a
  clean capture's. Whether GI was on is unknown for all footage.
- **Olofsson's 2019 shots:** pre-release press stills with the HUD hidden, blacks lifted about 4 points. Their camera is
  the shipped one: the manor's parquet gives a 29–32° field of view and 48.7–49.0° down (the capture measurements §9.2).
- **Diablo IV's 2020 clips:** pre-alpha, 640×360 at very low bitrate. Order and hue only; a lower bound for darkness.
- **Talk slides** (Diablo IV, Diablo II: Resurrected): whatever the slide shows; not gameplay captures.

## 1. Patterns that hold across PoE2's zones

1. **A pool of light travels with the player in every dark zone,** and in unlit stretches it is the only light. Black
   Chambers: about 29 points at the feet, 11–12 at 1.5–2 ch, the 3-point ambient by 3.5–4 ch. Act 5 streams: 17–27
   within 1 ch, half by 1–2 ch, a quarter by 2–4 where the zone's own ambient lets the floor fall that far (first read,
   on a flat projection before the pinhole re-read, as 18–25 within 1.5, half by 2–3 and a quarter by 3–6: the capture
   measurements §9). By day the fall-off is about 1.15 to 1. The area files give the light's colour and strength; its
   size is the client's code, 800 units of median radius times the light-radius stat, under PoE2's falloff (read from
   the client 0.5.5.10: `Docs/Reference/PoE2/rendering/08-lights.md` §8.3; ours is technical art's `lights.md` §4,
   `PlayerLightMath`; the capture measurements §9.1 had found no file that holds it). These pools are how that light
   reads on screen, and stay the yardstick for it.
2. **Black is for what can't be walked.** Voids and unseen space read 0 to 0.5 points; walkable floor away from every
   light stays at 2.5–5.
3. **Practical lights are sparse, small markers.** None or one per screen in night exteriors; a lantern's pool is about
   3 ch across (first read as 4–5: the capture measurements §9). They say where things are more than they light the
   floor.
4. **The key changes per zone, and day zones are back-lit:** shadows fall toward the viewer, about 1.5 ch long, so heads
   and shoulders catch light. (The length was first read as 1.5–2; the area files' median day sun, 33° up, casts 1.5:
   the capture measurements §9. The zones measured are Act 5's, whose area files are in neither the earlier extract of
   build 0.5.5.8 (no longer kept as a source) nor the client, so their own suns can't be read: the capture measurements
   §9.1.) In the area files 79 of 101 campaign directions throw shadows down-screen (`poe2-model.md` PM27).
5. **Characters aren't brighter than the floor.** The player's median equals the lit floor's. Separation is highlights,
   a hue the floor lacks, a cast shadow, a back key. On a pale floor monsters and blood are darker than the floor.
6. **Beacons are a hue.** One saturated blue for waypoints and checkpoints, used by nothing else. A checkpoint's pool is
   no brighter than the ground round it; a waypoint's core is. Exits are a warm-lit opening with a checkpoint beside it.
7. **Effects own the top and are short.** Rise in 1–4 frames; a strike is over in about 200 ms; light reaches about 1.5
   ch from a strike's centre, a detonation's about 2, a large nova's about 3.5 (first read as 2–3: the capture
   measurements §9). A spell lights its own patch of floor, not the room. Few spells carry a light in PoE2's files (Orb
   of Storms, Flame Wall, Solar Orb; Doryani's beam and fan none), so most of that patch is the effect's own body (the
   capture measurements §9.1).
8. **A boss arena gets a light of its own, and a fight changes its hue or device, not its exposure:** a ring of fire,
   follow spotlights, the one lit floor in a black room, a room that turns from cool to red in 0.7 s. **Fire stays on an
   arena's edge, never in its floor:** the Watchpost's ring and the Orphanage yard's burning debris (the Act 5 study
   §2.2, §4).
9. **A warning is brighter than the floor it lies on; a lingering hazard is the floor's value in another hue** (the
   capture measurements §7). **A telegraph's contrast flips with the floor:** bright and saturated on a dark floor (38
   on 11), darker and redder on a pale one (20 on 40).
10. **Colour is kept for gameplay.** Dark zones' floors are nearly grey; the strongest colours are spells, fire, blood
    and the beacons' blue.
11. **An act's zones differ by their light, and its darkness follows the story.** Act 5's four zones each have a key
    device the others lack (rain at night with lanterns; night with fires; no key and grate light; sun), and the play
    area's median steps with Oriath's geography: 23, 21, 14, then 32 after the rampart, in play order (GGG's Mark
    Roberts stated both intents at ExileCon 2026: every area distinct, and the act dark at its start; the medians are
    measured in the Act 5 study §5). §4a has the sequence.

## 2. PoE2: the director's four darkness targets, each beside its area's own settings

These four stills are the director's statement of the right darkness: how dark a zone is is the director's call.
Settings from the area-settings reading §3 (GGG's units: ratios only). "Key level" is the key's colour luminance times
its multiplier.

| | Candle-lit tomb (the Mausoleum of the Praetor) | Black Chambers | Clearfell, night | Ziggurat Encampment, day |
|---|---|---|---|---|
| Area file | `1_8`, the Mausoleum of the Praetor (the director named the zone; `1_9` had been assumed first) | `3_17` (our inference from its audio, not confirmed) | `1_2` | `3_town` |
| Key in the file | A blue light, level 1.21, 86° up: nearly straight down, a shaft through the roof | **None** (multiplier 0) | A moon, level 0.35 | A sun, level 3.53 |
| Exposure in the file | 1 | 1 | 1 | 1 |
| Ambient brightness in the file (`env_brightness`) | 0.2 | 0.25 | 1 | 0.75 |
| Frame median / p95 / p99 | 4.0 / 20.7 / 34.2 | 5.0 / 23.1 / 36.4 | 4.4 / 16.4 / 27.0 | 20.5 / 58.9 / 73.8 |
| Floor / edge median | 9.5 / 1.6 | 16.2 / 2.9 | 6.5 / 5.0 | 45.8 in sun, 9.6 in shade / 10.7 |
| Near black: frame / floor | 27% / 1% | 15% / 4% | 13% / 4% | 3% / 0 |
| Floor's colour | Grey-violet, chroma 4.6 | Grey-blue, 5.9 | Grey-violet, 4.5 | Warm, 16.6 |
| Player stands off | 28.8 | 30.9 | 24.8 | 30.3 |
| What lights it | A cool shaft through a rose window (floor 13.8 under it); candle clusters, warm, bright end 66, lighting little beyond themselves | Pale wall strips whose cores clip to white; a waypoint (bright end 63, the most saturated thing in frame); the player's light | Nothing but the moon and the player's light; one faint shaft at the frame's edge | A low sun; hard cast shadows cover a third of the frame |
| Pattern to take | An interior whose key is one cool shaft and whose practicals are warm accents | A zone with no key: strips, a beacon and the player's light, black outside the rooms | A night with no practicals: ambient and moon carry the floor at 6–7 points | Day: the floor in sun at 45, shade five times darker and still readable |

The darkest still has a key and the brightest interior has none: darkness is set by how much light reaches the floor,
not by exposure (`poe2-model.md` PM25).

## 3. PoE2: the Black Chambers in motion (the director's recorded run)

- **One practical in two mountings:** pale cyan-white strips over doors and in niches, and small white lamps at statues
  and walkway corners. One beacon colour, a saturated blue nothing else uses.
- **Density swings between two states:** room chains pass 4–8 strips per 10 s of running (one every 2.5–6 ch, 5–11 m);
  the open halls pass 0–2, with only the player's light for 10–20 ch (20–40 m). The player runs at PoE2's base speed,
  4.0 m/s, 2.0–2.2 ch a second (the waypoint's drift through the pinhole, and `character.ot`'s `base_speed` 37: the
  capture measurements §9.2; first read as one every 3–6 ch and 10–25 ch). Colour never changes along the way.
- **Outside a room is pure black** with a hard edge at the wall tops. No fog in the travel rooms.
- **The arena:** cool and even before the fight (frame median 7–10), red within 0.7 s of its start, back over about 3 s
  when the boss dies; the median doesn't move. Effects' light beyond their own body is +6 to +16 points inside 0.5 ch
  and under +2 past 1.5 ch.
- Measured frames: interior medians 4–9, lit floor 15 (4–26), surround 0–6.

## 4. PoE2: Act 5, from ExileCon 2026 (the newest zones)

| Zone | Kind | Key | Practicals | Floor / surround | What to take |
|---|---|---|---|---|---|
| Oriath Harbour, night, rain (the act's first zone: the Act 5 study read its name from the area panel) | Night exterior | One light from screen left; firm 1 ch shadows to the right; neutral grey | Few and far apart: a lantern on a post (pool 0.17 of the frame), small and warm; lanterns on posts along the walk, warm interiors (Cedrus' Hideaway) (the Act 5 study §2.1) | Unlit wet cobbles 9–10; in the key 27; one hard pale pool at 50 | A near-monochrome night: the only strong colours are gameplay's |
| Slums of Theopolis | Night exterior | Weak, soft | Warm and more frequent: a hanging lantern's pool is about 3 ch across (about 25 within 1 ch of the post, half by 1.5, 5–6 at 3–4: the capture measurements §9); a burning house lifts a street to 43 | Street 17–22; roofs and walls darker (9–15) and more saturated | Fire as the zone's colour; edges darker than the street; the zone's brightest floor is a story spot, the Fallen Sister's cottage and garden (the Act 5 study §5) |
| The Orphanage (boss, Slums) | Boss arena | The zone's night key | Fire and burning debris ring the yard's edge, never its floor (a still in the Act 5 study) | Floor about 2.4 times the roof edge (the Act 5 study §5) | Fire on the edge as the arena's warm key, as at the Watchpost |
| **The Cisterns** | Interior | **None** | **None: no torch in nine minutes.** Daylight through roof grates: hard pools carrying the grate's pattern (lit cells 43, bright end 76), up to three in view, 0.4–0.5 of the frame apart; mostly white, some amber (a still in the Act 5 study) | Away from the pools 1–5; drops are black (0.4) | **The nearest PoE2 reference for the Waterlogged Culverts:** a flooded-stone interior lit by grate pools, beacons and the player's light; the route reads as a chain of patterned pools (the Act 5 study §4) |
| Foul Oubliette (boss) | Boss arena | The arena is the one lit floor in a black room | Grate pools on pale brick | Floor 27–34; black on every side | The boss as a silhouette on a lit floor |
| Twilight Watchpost (boss) | Boss arena | The zone's own | A ring of fire closes the arena for the whole fight and marks its edge | Floor 16–20 before the fight; warnings 38 on a floor at 11 | An arena whose light is the fight's |
| Plaza of Patrons | Day exterior: the act's first daylight, after two night zones and the Cisterns (the Act 5 study §2.4; the video notes had it as night or overcast, with rain) | A sun: on the terrace a balustrade's shadow comb crosses the walk, falling down-screen; the entry court reads soft | None | Court paving 16–26; on the terrace the comb's shadow stripes 27–31 against 48–55 in sun, about 1.8 to 1 (measured on the Act 5 study's terrace still on our scale) | The story's turn told by the key: hard sun after the rampart |
| A garden ruin | Day exterior | A low sun from behind: hard shadows toward the viewer; buildings shade a third of the frame | None | Paving in sun 33–44, in shadow 17 (2–2.6 to 1), shadow keeps colour | In full sun effects barely outrank the floor: separation falls to hue |
| Den of Pleasure | Interior | None; a red ambient | Small red-orange globe lamps that barely light the floor: dots that say where walls are | Floor 12–17, walls 8.5 | A pale pool follows the player, so the play space is the least red part of the frame |
| The Showman's stage (boss) | Boss arena | A follow spotlight on the player (24–26 at centre, 3 ch across), another on the boss | Footlights that draw the stage's edge and light nothing | Boards 8.5–10 | Fog as an attack: spotlights cut pools through it |
| Promenade of Heroes | Day exterior | A low sun from behind; long hard shadows toward the viewer | None | Paving 29–33 in sun, 23 in shade (1.3–1.5 to 1) | On a pale floor monsters and blood are darker than the floor |
| The Colossus court (boss) | Boss arena | The zone's daylight, nothing added | None | Paving 30–40 | Warnings go dark and red on a bright floor (20 on 40) |

## 4a. Act 5 as a sequence (from the Act 5 study)

Values are the study's (luma 0–255 on gamma-encoded sRGB; one broadcast stream, darker than the director's recordings),
so compare within this table only. Floor over edge is floor p50 over edge p50 in the frames with both boxes.

| Play order | Zone | Time, weather | Key device | Play-area p50 (median; frames) | Floor over edge |
|---|---|---|---|---|---|
| 1 | Oriath Harbour | Night, rain | One key from screen left; lanterns on posts along the walk; warm interiors | 23 (12) | 1.4–2.9 times |
| 2 | Slums of Theopolis | Night, dry | Weak key; lanterns, fires, burning debris on an arena's edge | 21 (12) | 2.4–5.0 times |
| 3 | The Cisterns | Underground | No key: grate pools, the player's light, beacons | 14 (13) | 3.9–5.1 times; background 1–4 |
| 4 | Plaza of Patrons | Day, dry | The sun, hard shadows | 32 (5) | 1.6–1.8 times |

The quotes below are GGG's Mark Roberts presenting Act 5 at ExileCon 2026, from a machine transcript.

- **The act opens dark by intent.** "We wanted to make sure the start of this act is, like, super dark. Really, really
  hitting on the gothic vibe, since we are a dark horror gothic game"; its later end is "quite lively", with holy light
  and the estates outdoors.
- **The darkness follows the story's geography.** Walls part Oriath's classes; the Cisterns run under the next rampart,
  "so when you come out you're in daylight and you're in a very different class".
- **The arc is not a ramp.** This is our own reading of the table, not something GGG said. The darkest zone comes just
  before the brightest, so the act's largest step, 2.3 times in median, is the climb out of the Cisterns into sun, and a
  new key and time of day mark the story's turn.
- **No two neighbours share a key device** (seen in the footage), as GGG means every area to be "very, very distinct".
  Weather is spent sparingly: rain in one zone of four, and few raining areas in the game, as Roberts says
  (`atmosphere.md` AT9).
- **A zone's brightest floor can be its story spot:** the Fallen Sister's cottage and garden at 83 against the Slums'
  street floors at 57–75 (Roberts stops at the cottage to tell its story; the values are from the Act 5 study §5).
- **Floors stand well clear of their edges by night and underground, less by day:** in points, 13–22 above the edge in
  ten of twelve frames; 2.7 on the dimmest stair; 7.8 on the Plaza's shaded paving and 20 on its sunlit terrace
  (computed from the Act 5 study §5; `metrics.md` §2 on what this means for the bands).

*For a zone's targets:* the targets §2 (`templates/targets.md`) names the zone's step on its act's arc and the key
device that sets it apart from its neighbours (`workflow.md` PR1).

## 5. PoE2: Act 1 in 2019 (Olofsson's shots)

Five recipes, from pre-release stills: a moonlit night with a back key and a few weak torches (Riverbank); a town built
round one strong warm fire in a blue surround (Clearfell: the fire's pool reaches the yard's level by 1–1.5 ch); a night
forest with no source at all, only a pale pool in the clearing; a room lit by candles 3–6 ch apart, each to ambient by
2–2.5 ch, with a third of the frame black (the manor: frame median 7, floor 21); an overcast day with a soft sun and fog
(Hunting Grounds). In these shots gameplay doesn't always own the top: wet-mud highlights hold most of the Riverbank's
brightest 1%, which is the case RD18 guards against. These stills came before release, but the manor's floor fixes their
camera as the shipped one (48.71°, 30°), so their distances are re-read through it (the capture measurements §9.2: the
fire's pool first read as 1.5–2 ch, the candles as 5 ch apart).

## 6. Diablo IV and others (secondary)

- **Diablo IV, 2020 pre-alpha dungeons** (Flooded Depths, Forgotten Places, Wretched Caves): frame medians 2–8, floor
  4–15, a third to a half of the frame near black. Torches 10–16 ch apart, each gone within 3.5 ch, black between; a dim
  neutral pool travels with the player and lights the floor between them. In the dry mine the player is as dark as the
  floor and is found by silhouette and a long hard shadow. One set splits walkable from not by hue: cool grey under the
  player's light, warm ember at the edges.
- **Diablo IV as shipped, from its lighting artist's stills** (Mike Marra, Scosglen and Kehjistan; measured in the
  capture measurements §7): the overworld is not dark by day. Overcast floors sit at 29–41 points with almost no colour
  (chroma 5–8), nothing is near black, and on three of four day stills the player stands only 6–12 points off the
  ground: daylight Diablo IV does not separate the figure by value. Night is pools on a warm brown ambient, with no blue
  grade: floor 14–23 by a fire, edges 2–4, up to a tenth of the frame near black, the player 17–25 off the ground. The
  key comes from the far side, upper right, in every exterior with a shadow, with short shadows (0.55–1 character
  heights): a higher key than PoE2's. One artist was the lighting point of contact for a whole zone, setting its base
  look for day and for night (his ArtStation pages, in the video notes).
- **Diablo IV's art direction on darkness and value** is in the video notes' Blizzard talks part, and in environment
  art's readability rules (the environment held to a value range, characters above it, effects at the top).
- **Diablo II: Resurrected** (talk slides): interior frame medians 6–10, floor 19–29, surround 6–8 on recordings whose
  black is raised to about 6. Its darkness is by design total: the ambient is multiplied by a mask of where direct
  lights reach ("global attenuation"), so ground no light reaches is black, and the player's light is what shows the
  dungeon (Kevin Todisco's GDC 2022 talk on its renderer; the video notes' Blizzard talks part). It bakes nothing, for
  the same reason as GGG and as us: nobody knows what will stand next to a light in the adjoining piece.
- **No Rest for the Wicked** (Unity; the showcase): the other end. No pool of light travels with its player; its night
  frames go down to a median of 0.4–0.6 with 62–76% near black, and the floor where the player stands is still at 20–33
  (the video notes' ArtStation clips part, §3.5). Lit play space bright and coloured (floor medians 15–77), surround to
  black; night keeps day's peak values and turns the hue blue-teal and shrinks the lit area. Shadows fall right or lower
  right in every exterior, so the key is behind and to the left and characters carry a rim. Its wet floor reaches 90
  points: the brightest pixels are floor and fire, never characters. Its lighting artist's own stills (Carmen
  Schneidereit; the capture measurements §7) say the same and add the arenas: lava at 67–86 beside a floor at 28–31, and
  a teal arena where the floor is darker than its lit surround. Her gameplay still puts the player on a bright pool at
  the centre; her mood stills put the player in shade. Most of her pages are video clips that were not in the saved
  pages.

## 7. For the Waterlogged Culverts

Start from the Cisterns (§4) and the tomb (§2): a stone interior with no torch-lined walls, lit by daylight or moonlight
through grates as hard patterned pools, a cool key through an opening where there is one, a beacon at the way on, warm
practicals as rare accents. Water reflects the area's specular cube and the lights' own highlights (technical art's
`lighting-support.md` L5; URP's screen-space reflections are off). The water's look is the area file's `water` section,
whose numbers are environment art's decision: lighting's part is the cube's image and the pools' lights above the water.
Check wet-floor highlights against RD18 first; the 2019 Riverbank is the cautionary frame.

The Act 5 study confirms the Cisterns as the model and adds four things (its §2.3, §4, §5, §9):
- **The route reads as a chain of patterned pools** with the walk dark between them. That holds for travel. A fight area
  still joins its pools across its walk core (`readability.md` RD5): the Waterlogged Culverts lighting test
  (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`) found islands read as broken floor.
- **Some pools are amber.** An opening's colour can say what lies above it (its block's colour: the Culverts' test's
  `Docs/Act 1 scenes/waterlogged culverts/30_light_test/lights/opening.lights.json`).
- **The pits beside the walk are dark and glossy:** filth and water at 10–14 against a walk at 51–56 under a grate (the
  study's luma). Wet by highlight, not by value: RD18's case.
- **The storm drains' grates can carry the job.** The visible grate is environment art's: a kit piece with
  `LightSocket_` mounts (environment art's kit description, its light sockets), which the grate's `Lights` block names
  by `bone_name`. An opening high in a vault stays a light-only object (`rig.md` RG11). What lighting states to
  environment art is the need for the visible grate.
