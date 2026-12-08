# Readability: value first, colour reserved for gameplay

The environment is the background layer. Players must read where they can walk, what is attacking them and what their
skills are doing, under a fixed camera, in a dark game.

**Evidence in one paragraph.** Diablo IV keeps the environment inside a set value range so characters and effects
stand out: on a 0–10 scale nothing sits in step 0, the environment runs to the top of step 7, characters into step 9
and only effects reach 10, and each zone takes a narrower slice, checked with luminosity histograms: medians of about
42 of 255 in Hawezar's swamp, 115 in the Fractured Peaks and 168 in the Dry Steppes. This is Blizzard's own statement:
Sam Gao's GDC 2024 slides, and the value sheet with its medians as John Mueller showed it in "The Pillars of Hell"
(GDC 2024; read in `Docs/Studio/research/lighting/F_video_notes.md`, the Blizzard talks part §1). An earlier reading of
Gao's smaller copy of the sheet gave "about 1–7.5, characters about 8.5"; the figures here are from Mueller's full
sheet and replace it. GGG fixes "the walkability signal" after the look is in, by brightening or darkening the floor
"to make it clearly different to the non-walkable parts … even keeping within those same color ranges" (Blake and
Fabian, GGG's environment artists, in their 2025 interview). In the Sunken City, brown-on-brown under dark red light,
more detail didn't help; neutral, much brighter light made it read, and the problem showed only in play, not in
screenshots (the same interview). PoE2 cut map clutter after launch so skills read (patch 0.1.1's notes). The
director's own PoE2 screenshots are very dark (floor median luma ≈26/255, edges ≈20, background ≈10, character ≈41),
with the floor above the background in 31 of 32 shots and saturation very low (measured on his 32 screenshots; the
table is in `Docs/Studio/research/environment-art/G_env_inventory.md`, the screenshots part, "Brightness"). Diablo III
dimmed and stylised its background against high-contrast characters and reserved bold reds (write-ups of its art
director Christian Lichtner's talks).

## Rules

**V1. Every zone declares a value band and a palette strip in look development, measured, not guessed.**
The band has four rows: walkable floor, edges and blockers, background and unreachable ground, characters (stand-ins).
Values are Rec.709 luma 0–255 (p5, p50, p95) under the review rig (the lighting skill's RG12: one neutral rig, the
same for every zone), from game-camera captures. The palette is an analogous key of about three neighbouring hues with
hue shifts and at most one sparing accent at story points (Gao's slides). The band and the analogous palette are
Diablo IV's practice; the target they serve, dark and gritty, is this game's own.
*Check:* the art bible's palette and value section (§4) holds the table and the palette and value image
(`lookdev/palette_value.png`); the numbers come from
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/value_band.py` (to be moved into the game repo's
Tools/).

**V2. Walkable floor separates from non-walkable ground by value, inside the zone's palette.** In PoE2's darkness the
floor sits above edges and background (31 of 32 of the director's screenshots, and the recorded zone clears); Diablo
IV pairs pale, calm floors with darker, lumpier edges (seen in Blizzard's 2022 quarterly-update clips). Prefer a
lighter floor; a darker floor is allowed only where the level spec says so, which is level design's decision. The rule
itself is GGG's statement (Blake and Fabian, above) and is the level-design skill's N8; `Docs/ArtStandards.md` §2 EA3
is the game's line for it.
*Check:* `value_band.py` on every judged capture: floor p50 above edge p50 in every capture (it exits non-zero if
not), by at least 10% of the edge p50. The 10% is our own figure, reasoned from the measured gaps: Riverbank 79 vs 64
and Village 70 vs 63 in the recorded zone clears, 26 vs 20 in the director's screenshots; capture brightness differs
between those sets, so the rule is a ratio. Background sits below the edges (Riverbank 51, Village 53, in the same
recordings). Patrick Manson's beauty shots of the Ogham Farmlands put the floor at 58–131 against crops and walls at
25–43 (measured on his published images).

**V3. Darkness comes from light, not dark paint.** Albedo stays mid-range and plain (no painted light or shadow), so
the same material reads under any light and wetness has room to darken it. GGG's Alexander Sannikov said so twice: in
2019, the "Izaro test" (PBR for everything), and in 2023, that GI fills shadows, so albedo must be plain colour.
Sébastien Lagarde's work on wet surfaces adds that mid albedos darken most when wet. Proposed albedo range sRGB
≈ 40–200 for environment materials: our own proposal, uncalibrated (the research first proposed 40–170; it was widened
for pale stone and dry straw).
*Check:* the material set board's numbers (`templates/material_set_board.md`); an asset captured under a neutral key,
a strongly coloured light and full shadow must not look lit or glowing in shadow (Sannikov's test).

**V4. Lit surfaces stay under the characters' brightest; points of interest are bright; a source's own small body may
match or pass the characters only where its light doesn't spread; nothing environmental reaches the effects.** This is
the game's director's ruling, made on PoE2 stills: "Waypoints and checkpoints may be very visibly bright as they are
points of interest, points of interest in general may be bright but lit surfaces should stay under the characters.
The main source of light in a map should come from either the sun, moon, or the player". The ladder of light sources
is the director's ruling too, and every source sits on it (`Docs/ArtStandards.md` §3 LT18; the lighting skill's RG5a):
step 1 is sky light through an opening, step 2 a big open fire, step 3 small flames and lamps, step 4 points of
interest. What a source's own body may read follows its step:
- **Lit surfaces,** everything the environment lights (floor, walls, props, clutter, a source's own pool, the plinth
  a candle stands on, the wall behind a lamp), stay under the characters' brightest (`Docs/ArtStandards.md` §2 EA3).
  LT18 makes one exception: the foot of a mass of candles may go over them, as PoE2's floor clusters do.
- **A candle, a cluster of candles, embers:** "you can tell they're lit but they're not providing enough light to light
  the area" (the director). Their flames are seen to be lit and stay under the characters' brightest.
- **Other small flames and lamps** (a torch, a lantern, a wall lamp; step 3): "how bright the flame or lamp itself
  looks is set per prop" (the ladder's own wording). A lamp that is bright by nature may read as bright as the
  characters or above them where its kind's row in the zone's lighting spec (§2, objects' light blocks) says so,
  provided the bright part is small and its light doesn't spread: the director's Black Cavern still has "an LED light
  that was brighter or as bright as the character however its area was very small, it did not fan out". Any other
  stays under them, as a candle does.
- **A big open fire** (a brazier, a bonfire; step 2): its pool is a lit surface, under the characters. Its flame is
  set per prop like step 3's and follows the same condition, by the director's same answer: the bright body stays
  small, and its light keeps to step 2's local pool and fans out no further.
- **Points of interest** (chests, waypoints, checkpoints; step 4) are bright themselves, above the characters, with a
  small tint on what is beside them and no real pool.

None of them reaches the top of the range the effects use (Gao's slides, above). With a fight running, whether a
source's body outranks gameplay is the lighting skill's RD1, read by its share of the brightest 1% (the lighting
skill's measure M7). In the director's screenshots the character's p95 is ≈ 105, against a floor p95 well below.

**What a source's material may glow.** The emissive's value is the kind's, never environment art's: it is the
"Emissive value" in the zone's lighting spec §2 (before that exists, lighting's targets §5), set with its bloom and
its light in one row (the lighting skill's RG8; `boundaries.md`). The material carries the emission on a small mask at
the flame, the wick or the lamp's glass only; the holder, the bracket arm, a hood where a zone departs to one, and the
candle's wax stay unlit material, judged as lit surfaces (Sannikov's test, V3). Under the review rig and in the lit
frame:
- a candle's, a cluster's or embers' flame reads as lit and stays under the characters' p95;
- a lamp's glass, a torch's or a brazier's flame does the same unless its kind's row lets it read above, and then
  only on a small mask whose light doesn't spread;
- a point of interest's lamp reads above the characters, in a reserved hue kept low enough to hold its hue (RG8),
  under the effects.

The ladder's figures are uncalibrated: the bands are lighting's, and a material follows the row when the row changes.
Where a kind's row leaves a source's brightness unsaid, the value is still lighting's to set; this craft never picks
one.
*Check:* `value_band.py` on every judged capture, with a "character" region on a stand-in and, where one is in frame,
a "vfx" region on the effect stand-in. Its boxes: "floor", "edge", "background", "clutter" and "lit" (any other lit
surface, a pool and the wall beside a lamp included) for lit surfaces; "flame" for a candle's, a cluster's or embers'
flame and for a lamp, torch or brazier whose kind's row doesn't let it read above; "lamp" for one whose row does;
"poi" for a point of interest's own body. ≥ 95% of environment pixels sit inside the zone band; no lit surface or
"flame" box's p95 is above the stand-in character's p95; no box but "vfx" reaches the effect stand-in's p95. The
script fails the capture on either of the last two. It has no box for LT18's exception, the foot of a mass of
candles. The share of the brightest 1% with a fight running is the lighting skill's M7; this check reads that result
and never measures it again.

**V5. Saturated red is reserved for blood and telegraphs; blood itself is dark.** PoE2's blood is dark crimson (≈RGB
34,10,17 median) and the Red Vale's pools nearly black; strong colour comes only from fire, emissives and waypoints
(measured on the director's screenshots). Diablo III reserved bold reds (the Lichtner write-ups). The zone may reserve
further colours for gameplay (loot, interactables) in the art bible §4.
*Check:* a hue scatter of the captures: no saturated red outside blood decals and gameplay; blood p95 luma ≤ ≈35 under
the zone's light (the director's note on his screenshot 0025, about the blood splattered across its floor, and that
screenshot's measured blood).

**V6. Clutter stays low-contrast against its ground.** Walk-over clutter and decals sit within a narrow value step of
the floor they lie on so monsters, loot and ground effects read over them. GGG cut clutter in patch 0.1.1 for this;
Diablo IV's rule is that "the environment must not compete with the player's actions" (Gao). Our own proposal,
uncalibrated: clutter p50 within ±15 luma of the floor p50 at the same spot.
*Check:* `value_band.py` with "floor" and "clutter" boxes on three captures per tile class.

**V7. Detail never fixes a value problem; fix value with light and material first.** Blake and Fabian describe
"floundering" with detail in the Sunken City. When V2 fails under the review rig, change floor and edge albedo before
adding props: the rig is fixed for every zone, and a floor darker than its edges under neutral light is a blocking
fault because light can't fix it (the lighting skill's `review.md`). In the lit frame the same split is the lighting
skill's hard check LH4.
*Check:* the art bible's revision log names the change.

**V8. Judge value in motion and in greyscale.** The Sunken City looked fine in a screenshot and failed in play (Blake
and Fabian). Every round of judging includes a greyscale copy of each capture and a 10-second game-camera clip at
walking pace.
*Check:* the zone's captures folder holds `_grey` copies and the clip.

**V9. A zone reads without GI.** GGG says screen-space GI "can't [be relied] on for level/effects design" (a slide of
Sannikov's 2019 talk). In the shipped game the floor's read doesn't come from the GI: in the director's three
like-for-like capture sets (the tomb, the Black Chambers, Clearfell at night), switching GI off moves the walkable
floor's median by 0.4 of 255 or less, while the unlit surround gets brighter (edge medians up 17–97%) and the frame
never goes black; the GI's visible effect is the occlusion it adds off the floor (measured:
`Docs/Studio/research/lighting/G_capture_measurements.md` §5). Sannikov's GI-off demo of 2023, where the shadows go
black, has the ambient term removed along with the GI, so it isn't evidence for the shipped game
(`Docs/Studio/research/lighting/F_video_notes.md`). In our game the GI runs on the Default bundle only, and the Low
bundle is the GI-off set (`Docs/ArtStandards.md` §3 LT1); there is no SSAO on either bundle (the technical-art skill's
`quality-tiers.md` §1, "Not options"). Paths, exits and fight spaces must read with direct light, SSAO off and no fill.
*Check:* one capture per fight area with the GI, SSAO and fill lights off; V2 still passes.

**V10. Opening and teaching beats are quiet so their target stands out.** Where the layout marks a first-contact
beat (first item, NPC, quest giver), dressing near it is low-contrast and desaturated; the target is the
highest-contrast element in its screen. The source is Matt Dymerski's ExileCon 2019 talk on storytelling in Path of
Exile and the grey opening of Act 1, where the item's marker is the only bright thing.
*Check:* a capture at each such beat; the target's local contrast is the highest on screen.

## Evidence from PoE2 1.0's Act 5 (ExileCon 2026)

Measured on GGG's stream of Act 5 (`Docs/Studio/research/environment-art/I_exilecon_2026_x3.md` §5; its encode is
darker than the director's captures, so ratios only). Evidence, not rules: V2's 10% stays the rule's floor. The quotes
are Mark Roberts's, GGG's game director, commentating; the stream has no captions, so they are machine-heard.
- **V2:** the walk sits **1.4–5.1×** the edges' p50 (×2–5 in nine of twelve frames; ×1.4–1.8 on a dim stair, the
  Plaza's paving and a sunlit terrace); the background is below the edges in every frame and black underground (1–4).
  Act 5 reads by lit islands of floor in near-black, far past V2's minimum.
- **V2 underground:** in the Cisterns the route's light comes through overhead grates; each patterned pool is the
  brightest non-effect area and the walk between pools falls to ≈20, so the way on reads as a chain of pools.
  Grates are kit; the pools are lighting's. A grate in a vault the camera never shows is a light lighting places with
  no prop under it, and the grate piece is its visible cause, with a cookie mask (`kit.md` K15).
- **V1 and Z7:** zone play-area p50 Cisterns 14, Slums 21, Harbour 23, Plaza 32: the act opens "super dark" on purpose,
  "hitting on the gothic vibe", and brightens to daylight past the rampart (Roberts).
- **V5 and the zone hue:** each zone spends colour on one hue (terracotta in the Slums, red-brown filth in the
  Cisterns) and on fire and gameplay; the one saturated non-gameplay spot in the Slums is a story garden.
- **Props that are monsters:** the Plaza's statues are monsters by design ("looks cosmetic. That is a monster",
  Roberts) and the Cisterns' cockroach nests can be destroyed (Roberts). A prop that hides a monster is level and
  game design's decision; art never adds one on its own, and when one is asked for, keeps it inside the zone's edge
  values until it wakes (our own reasoning from V4 and V6).

## What is lighting's, not this craft's

Lighting takes the zone's value band and palette intent (V1) from the art bible §4. Light pools round the player, the
grade and fog, and the final brightness of exits and checkpoints are lighting's. PoE2's night zones carry a ≈4–6 m
player light pool that lifts the floor's p95 to 40–80 (measured on the director's screenshots); Blizzard's Gao says
modern lighting "mostly takes care of" old-master value control.
