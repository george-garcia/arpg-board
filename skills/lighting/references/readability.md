# Readability: what the light must let the player read

The game is dark on purpose. Light decides whether the player can still find the hero, see what is attacking, read a
telegraph in time and know where to go. Every rule here is checked on captures with the measurement tool
(`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/measure.py` (to be moved into the game repo's Tools/),
measures M1–M13 in `metrics.md`; M14, the glance count, is
`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/glance.py`) and by eye in play. Each rule names its
evidence in its own sentences; `sources.md` lists the studies. Numbers marked *uncalibrated* are starting values from
the director's four PoE2 target stills, until the director's pick of a value plan from the Waterlogged Culverts
lighting test (`Docs/Act 1 scenes/waterlogged culverts/30_light_test/`) confirms or moves them.

Whose decision is whose, where this file touches another craft: the lights, the fog and the grade are lighting's.
Geometry and materials are environment art's. Where a cue, a pack marker or a walk rectangle stands is level design's.
Shaders (the water's among them) and the display bundles are technical art's. A monster's own glow, an effect and a
telegraph's art are character art's and VFX's. How dark a zone is, and the standard a monster is held to, are the
director's calls.

## The order of attention

**RD1. Gameplay owns the top of the range.** The brightest and the most saturated pixels on screen belong, in this
order, to: telegraphs and dangerous effects; the player and monsters; wayfinding lights (exit, objective, checkpoint,
waypoint); loot and things to use. No decorative light, emissive or highlight may outrank them. This is Riot's rule in
"Clarity in League" and its VFX style guide, and Peter Angstadt's in "How to reduce visual confusion in your game";
the game's own rule is `Docs/ArtStandards.md` §2 EA3. In the director's PoE2 stills a boss's effects hold 91–99% of
the brightest 1% of pixels, and a waypoint is the most saturated thing in a dark hall by a wide margin (measured).
Diablo IV plans it on a ten-step value scale: the environment up to the top of step 7, characters into step 9, effects
to 10, nothing in step 0; its zones differ in where their median sits (about 42, 115 and 168 of 255 for a swamp, a
mountain and a steppe). That is the value sheet in John Mueller's GDC 2024 talk, "The Pillars of Hell".
With no fight on screen, decor does own the top in shipped games: fog, puddle rims, flames and lit smoke hold the
brightest 1% in eight of eight idle Diablo IV stills, and in the one clean fight still studied the effect holds 86% of
it (measured on the ArtStation stills of Mike Marra, a senior lighting artist on Diablo IV). So this rule is judged
with a fight running, not on an empty room.
*Check:* M7 on every capture with a fight running: effects, telegraphs, characters and beacons together hold the
largest share of the brightest 1% and of the most saturated 1%; decor's share is inside the zone's band. M7 needs full
masks from the capture harness, or generous boxes: with a few sample boxes most of the top lands in "unmarked".

**RD2. Rank what may draw the eye by threat.** A telegraph the player can dodge outranks everything; then damage in
progress; then the rest (Riot, "Clarity in League"). When two lights compete, the one that isn't gameplay loses:
lower it.
*Check:* in each fight capture, name the first three things the eye lands on in the 320-pixel thumbnail
(`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/previews.py views`). If one is decoration, it is a gap.

## The floor

**RD3. The walkable floor sits in one planned value band, lighter than its edges.** It is the game's rule
(`Docs/ArtStandards.md` §2 EA3) and Peter Angstadt's; GGG's Blake and Fabian fix "the walkability signal" by value
(environment art's readability rules hold the quote).
Lighting is what finally sets those values, so the lit frame is checked again. In the director's interior targets the
floor's median is 9.5 and 16.2 points and its edges' 1.6 and 2.9 (measured on his PoE2 stills).
The rule is about solid surround: walls, drops, voids. Where the non-walkable edge is itself a light or lit air (lava,
a fog bank, lit mist), shipped games let it sit above the floor: a fog bank at 48 points beside a floor at 32 in
Diablo IV, lava at 67–86 beside 28–31 in No Rest for the Wicked (measured on the ArtStation stills of Mike Marra and
of Carmen Schneidereit, a senior lighting artist on No Rest for the Wicked). That is a planned exception, written in
the targets (`templates/targets.md`) with the edge's kind, never an accident.
PoE2's Act 5 holds its floors far above their solid edges: 1.4 to 5.1 times the edge's median, 2 to 5 times in nine of
twelve frames, with the background underground at 1–4 in 255 (measured for environment art's research on ExileCon 2026
stream frames; ratios only, as the stream's encode is darker than the director's recordings). The low end is the
dimmest stair and the shaded day paving (`reference-zones.md` §4a).
*Check:* M2 on every capture, on both bundles (Low and Default): floor p50 inside the zone's floor band, and above
edge p50 by the band's gap, for every edge region that is solid; a bright edge is listed in the targets. EA3's own
test (floor p50 at least 10% above edge p50) is the floor of this rule, not its target.

**RD4. Darkness lives off the floor.** A dark frame may be a quarter near-black; the walkable floor is not. In the
director's four targets 13–27% of the dark frames sits under 2 points, but only 0–4% of the floor does, and the
floor's darkest twentieth stays above 2 points (measured on his PoE2 stills). Darkness comes from falloff and
occlusion beside the play space, not from a dim floor and not from dark materials (the game's rule, EA3; the lighting
artist Adam Alexander's method, from his 80.lv interview).
*Check:* M3: the floor's near-black share inside the zone's band (*uncalibrated* start: at most 5%); the frame's
lowest value is recorded after every grade change (`grade.md` GR6).

**RD5. A lit pool may not make walkable ground read as blocked, or the reverse** (level design's `review.md` §3 and
its rule N8). A hard shadow edge across a walk core, or a bright patch on a ledge the player can't reach, lies about
the layout.
*Check:* M8, the two-value view: the lit shape on the floor is one connected region per walk space, and its edges fall
where the walk rectangles' edges are. Compare with level design's NavMesh plan for the seed.
**A fight floor lit as islands fails this even when its numbers pass** (seen in the Culverts' test, where two judges
compared the new slice with the old map without knowing which was which). The slice's fight views were the player's
pool and two grate pools with unlit floor between, three shapes in the two-value view; the play-floor rows passed (7.6
to 8.2 over the edges) while the whole floor's gap was 3.8 to 4.6, and both judges read the floor as broken. The old
map's warm wash was one shape. So the two-value view is looked at, not only measured, and a fight area's pools are
joined across its walk core.
**Round 3 joined them, and found the view had been cut in the wrong place.** A third grate between the hall's two
makes one lit band across its far half (a row of street grates: the source is the story's). The views the judges had
read were cut at Otsu's threshold of the whole frame, which a telegraph at 70 points pulls far above the floor, so
they showed the brightest things and called the rest black. Cut where M8 says, midway between the play floor's median
and the edge's (7 to 8 points here), each fight floor is one shape: the zone's band or pool and the player's pool,
joined (`metrics.md` §1). In a zone lit against the player's light (RG17) the player's pool is part of the floor's lit
shape wherever the player stands; what the zone owes is one region of its own per fight area for that pool to join
(our own reasoning from RG17, not tested).

## Dark is made of pools

**RD6. Dark is pools with sources, never a dim wash.** Light a few sources hard and let them fall off into shadow
between each other; the play space is the lit island (Adam Alexander's method; Blizzard's March 2022 quarterly update
says Diablo IV's dungeon lighting silhouettes the player's space). A frame whose values all sit close together reads
flat however dark it is.
PoE2's practicals are sparse markers: none or one per screen in its night exteriors, and in the Black Chambers strips
that light 1 to 1.5 character heights round them, passed 4 to 8 per 10 s of running along a room chain and 0 to 2 in
the halls between (an earlier reading, "a light every 1 to 1.5 character heights", was wrong and is corrected here).
Its Cisterns have no torch at all: daylight through roof grates makes hard patterned pools, up to three in view (seen
in the ExileCon 2026 Act 5 footage and in the director's recorded run through the Black Chambers).
*Check:* M10 counts pools per screen; M1's spread (frame p95 minus p50) is inside the zone's band. In the director's
interiors the spread is 17–18 points with 8–10 pools on screen (measured on his PoE2 stills).

**RD7. Every pool has a source the player can see,** or an obvious one such as a hole in the roof. This is our own
rule, reasoned from a practitioner's method and not tested: Vivian Yen of Ratloop Games Canada justifies local lights
"by a visible source where possible". Where a light is placed may be cheated; how light behaves may not (the film
designer Drew Hartel's rule for lighting keys).
*Check:* every light in the zone's blocks (each prop's `<object>.lights.json` and each light-only object in the zone's
`light_objects.json`) names its visible source in the lighting spec (`templates/lighting_spec.md`). PoE2's lights
carry no rendering layers, so there is no fill or rim that lights only some things (technical art's
`lighting-support.md` L2a); a light-only object with no source in view is allowed only when it is too soft to read as
a pool (`rig.md` RG9).

**RD8. The zone doesn't look the same everywhere.** Pools, their colour and the gaps between them change along the
route, with the strongest contrast kept for the zone's set piece. Steven, GGG's lead map designer, tells of a map that
"looked the same everywhere" until lights were placed "in a very organized fashion" (a 2025 interview); keeping the
strongest contrast for one place is Drew Hartel's rule.
*Check:* M13 on the fixed walk: no run of frames longer than the band allows with no change in mean value and pool
count. The walk's high point should be the set piece: in the Culverts' test the hall's frames peaked a point above the
valve chamber's, which a judge read as two fights that look the same. The old map's set piece, a fire through a
breached wall, had a look of its own: a set piece gets a source no other space has, not a second copy of the hall's.
Round 3 did that: a round window's pool in place of the chamber's grate, wider and about twice as strong, with a
pattern nothing else in the zone has, and the crews' candles massed at its edge, the one warm pool against the one
large cold one. A blind judge then read the set piece as its own place. The walk's number moved less than the look
did: the hall's frames peak at 16.5 against the chamber's 16.0 on one seed and 15.3 against 15.7 on the other (16.3
against 15.0 before). The walk's scene holds every view's stand-ins, and a 5.4 m telegraph at 70 points is most of a
fight frame's mean, so M13's high point is a weak read of a set piece while the stand-ins are in the frame; the
judge's eye on the frames is the check that moved.

## The way on

**RD9. Light leads.** From where the player enters each space, the way on is the brightest thing in frame that isn't
combat. Exits, objectives and checkpoints carry a light; route lights lead along the main route, not down branches
(level design's `review.md` §3 and its rules N6 and T12; Diablo IV does the same, by Blizzard's March 2022 quarterly
update). One hue is kept for the game's own beacons and never used for decoration. Until the game's own waypoints are
designed that hue is a saturated blue, as a stand-in (the director's call). A beacon may win on brightness or on
saturation in its own hue. In the director's Black Chambers still the waypoint's bright end is 63 points where
everything else that isn't combat tops out near 34, and its chroma 62 against 38 (measured). In his recorded run
through the same zone the checkpoints are *lower* in value than the zone's own lights and win on saturation alone, in
one blue no environment light uses; and every exit seen in PoE2's Act 5 is a warm-lit opening with a checkpoint beside
it (seen in the director's run and in the ExileCon 2026 Act 5 footage).
*Check:* M9 on a capture from each space's entry: the beacon's p95 above the others' p99 by the band's value gap, or
its chroma above theirs by the band's chroma gap (*uncalibrated* starts: 15 points, or 15 of chroma). Two beacons in
one view are not each other's rivals (`metrics.md` §1).
**An exit needs more light than a fight's pool, and a shape** (seen in the Culverts' test, round 2). Lit with a fight
grate's own light the exit's pool read 38 points against 40 for the rest of its screen. As a light of its own at three
times the strength it stands 16 to 19 clear. It still read to a judge as "a soft pale blob" with no cause in view: an
exit's light wants an opening or a stair head the player can see (RD7). That geometry is environment art's; lighting
states the need, and the pattern is cast by real geometry through a shadowed spot (PoE2's lights carry no cookie:
`rig.md` RG18). Round 3 gave it a stair well's shape, a rectangle with the treads' shadows across it (then a cookie):
it stands 18 points clear on both seeds, and its spread over the frame fell from 32.5 to 29. Beside it the
checkpoint's lamp sits under the daylight in value and wins on chroma alone (18 to 20 clear), which is how PoE2's
checkpoints win; a blind judge still read the daylight as taking the eye first and the lamp as second.
A beacon that must win beside an exit's daylight needs value as well, or to stand out of its pool: that is a question
for whoever designs the game's own waypoints.
**A beacon half out of the frame from the space's entry is a matter of placement, not a light to brighten.** The
test's checkpoint at the valve chamber's door passes on value and on chroma and stands at the frame's left edge from
the route's entry, where the layout puts it; two judges named it twice. Where it stands is level design's decision
(RD10): lighting tells level design what the capture shows.

**RD10. Where a lit cue stands is level design's decision; lighting builds the light and may not remove or outshine
it.** Moving a cue is level design's: lighting states the need and the measurement.
*Check:* every cue in level design's level spec has its light, a prop's block or a light-only object in the zone's
`light_objects.json`, and no other non-combat light in its screen measures brighter (M9).

## Characters

**RD11. Characters separate from the floor by the zone's own light and shadow, not by more ambient and never by a
light of their own.** From this camera the tops of heads and shoulders are what shows, so a key from above and behind
does the work (Vivian Yen's method; Moon Studios say No Rest for the Wicked uses rim light "extensively", in an 80.lv
interview). PoE2's lights carry no rendering layers, so a light reaches every renderer in its reach and there is no
character-only rim or fill (read from the client 0.5.5.10: no layer key among an object's light keys,
`Docs/Reference/PoE2/rendering/tables/lights-keys.csv`; technical art's `lighting-support.md` L2a). The game has no
character silhouettes, as PoE2 has none, so a character behind a wall is hidden (technical art's `occlusion.md` O5).
The hover and lock outline is PoE2's, two draws of the object's own meshes in buckets 29 and 30 (`occlusion.md` O4;
`grade.md` GR7 for its rim under the bloom). In all four of the director's targets the player stands 25–31 points off
the ground round them, light on dark, and still 17–24 on a thumbnail (measured on his PoE2 stills).
Where Blizzard lights characters on their own, the character's key is neutral white and the zone's colour comes from
behind: Diablo IV's wardrobe rigs are a white or cool key, a coloured back or rim light with its source in view, and a
dim flat background, and its character-select "hover light" lifts one figure's highlights by 10 to 36 points without
touching the ground under it (measured on Mike Marra's ArtStation stills). On his video the hover light switches
inside 50 ms, with no fade, and the ground under the figure reads 5.6–6.3 before, during and after (measured on the
pages' clips).
A character is not brighter than the floor it stands on: in PoE2 the player's median equals the lit floor's, and in
Diablo IV it is below it. What separates the figure is its highlights, a hue the floor lacks, a cast shadow and a back
key; PoE2's day zones are back-lit, with shadows about 1.5 character heights long toward the viewer. That was seen in
the studied gameplay footage of PoE2 and Diablo IV, first read as 1.5 to 2 and re-read at 1.3 to 1.5 through the
pinhole camera (`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/camera_scale.py`); and the median day sun
of PoE2's area files, 33° up, casts 1.5. So M5 reads the figure's bright end and dark end, never its median.
*Check:* M5 for the player stand-in, in every fight area, at full size and on the thumbnail (*uncalibrated* starts: at
least 20 points and 13 on the thumbnail). Monsters are checked by the glance count (RD12), and M5 on a monster row is
a record. Which monster rows are held is in "The stand-ins" below.

**RD12. The player reads in the zone's deepest walkable shadow, and monsters read at the far edge of the screen and in
fog** (Adam Alexander's method; Riot's VALORANT brightens distant characters; level design's `review.md` §3 and its
rule C4, ranged monsters visible 8 m up-screen).
**A monster is held to its band where light reaches it, and nowhere else.** This is the director's call, made on three
PoE2 stills of the Mausoleum of the Praetor: a monster that nothing lights, hard to see until the player comes close
enough to light it with the player's light radius, is acceptable for our game. In a dark zone a monster outside the
player's light and away from every zone light may be hard to see: that is the light radius doing its work, not a
fault. In those three stills such monsters stand 4.5 points off their ground (a skeleton with no effect of its own),
10.4 (a skeleton mage) and 8.6 to 15.9 (three with a dim red orb), on ground of 1.5 to 7 points, while the player
stands 27 to 36 off (measured). **A monster's own effect or glow is part of its identity** (the mage's lightning, the
orb): it is character art's and VFX's, it is dim, and it marks the monster without lighting it. It is never a light
lighting gives a monster (no light reaches characters only: `lighting-support.md` L2a), and a zone is never brightened
so that far monsters read.
**Inside the player's light a PoE2 monster is a darker shape with a hard cast shadow, on a floor the light has lit**
(measured on the director's PoE2 stills of the Mausoleum of the Praetor, taken with Shadows + Global Illumination on,
with monsters in the player's light and with none). Against the same box on empty floor, a box with a monster in it
has a dark end of 2 points where the floor's is 11.5, and a median 8 to 13 points lower; its bright end is lower too.
A pale or red body adds a colour the floor lacks (13.5 off the ground's colour, where the floor's own texture stands 4
off); a dark skeleton adds almost none (7) and still reads, by shape and shadow. No highlight does the work, and
nothing here says a monster needs one. **M5 can't see any of this** (`metrics.md`, M5's notes): it scores the empty
floor as high as the monster, and PoE2's own dark monsters fail its band two times in five. Limits: one zone; five
dark monsters with no effect; boxes by eye.
**The standard**, which is the director's call: a monster inside the player's light reads as well as PoE2's do in
those stills; a monster outside it may be dark.
*How it is checked:* a monster row is held when it is a body with a material, whole in frame ("The stand-ins", below:
the pack, a lone body 3 m from the player, a ranged body 5.5 m up-screen), and the ground round it reads at least the
lit floor's lowest value (the plan's floor band, 8 points for an interior; `monster_lit_ground_min` in `bands.json`;
our own reasoning, not tested, from the plan and from the mage standing unlit on ground of 7). On ground below that it
is listed and not held. The matte capsules and the capsule at the top edge are listed, never held.
*Check:* **the glance count** (M14; hard check LH2) on every fight view's held monster rows, against PoE2's own share
(`metrics.md`, M14's notes), with the eye of a judge working only from the captures and the numbers, and the
director's, beside it. M5 on an extra capture per fight area for the player stand-in in the darkest walkable spot.
The ranged body 5.5 m up-screen and the top-edge capsule, with the zone's fog on, are in the count's views, and their
M5 is a record.
**A monster reads where the zone's light reaches it, and a pack stands where the pools aren't unless they are put
there** (seen in the Culverts' test). With no lights of the characters' own, 10 of 21 fight monsters passed in the
slice, whose packs stood in the unlit floor between the grate pools and the player's pool, and 21 of 22 in the old
map, which lights every metre warm and fails the mood, the player, a telegraph and the way on for it. In the slice
itself a monster passes on a grate's pool (60 points off), in the exit's daylight (25) and under effect lights, and
fails 5 to 13 off everywhere else. So a fight area's zone light is placed over where its packs stand (level design's
pack markers), not only where its ranged monsters do, **when the zone's story has a source there**. The director's
call above answers the question this raised: a pack in the dark is acceptable, so a pool is never added only to make
monsters read.
Round 3 changed the floor for the floor's sake (a third grate joining the hall's two pools, RD5; the chamber's window
and candles, RD8) and the monster row moved with it: on Low 14 of the 38 held rows fail where 18 of 36 did, on High 13
of 40 where 17 of 38 did, and a blind judge counted 7 of 18 in its five views where it had counted 11 of 21. (A row
whose ground reads within half a point of the lit floor's 8 is held in one capture run and not in the next, so these
counts move by two or three between runs of one rig.) What still fails stands in the player's own pool or at a pool's
edge: the dark capsule three metres from the player (8.5 to 10 points off) and pack bodies between the pools (6 to
15). Light from above lands on a matte body and on the floor round it alike; the judge read the dark capsules as
clearer by eye than their numbers, clean dark shapes on a lighter floor, and the textured bodies at a pool's edge as
worse than theirs. So the row that is left is the stand-ins' materials and the measure's box, a question about the
stand-in set ("The stand-ins", below), not a light to add.
Round 4 held the row on bodies with a material ("The stand-ins", below), and it still fails: 20 of the 52 held rows on
Low, 13 of them within 2.2 points of the band, the rest pack bodies on the valve chamber's dim side at 7.7 to 10.3.
Round 4 read that as "today's monsters are dark and matte, so the row is theirs to answer: a highlight or a hue, which
is character art's". **That reading is withdrawn:** it was lighting's inference with nothing measured behind it, the
band reads the floor and not the monster (above; `metrics.md`), and on the glance count the slice's held bodies are
found more often than PoE2's own (43 and 46 of 52 against 13 and 21 of 27). Six of its bodies were found by no reader:
five pack Scuttlers, a low flat body, four of them on the valve chamber's dim side, and the ranged body across seed
0's hall. Where half a pack stands outside every pool, that is a placement question for level design before it is a
light.

**RD13. A big fire behind the player is the hard case.** In the director's PoE2 burning-huts stills the player stands
only 12–16 points off the ground, half the figure the dark zones give, because the fire lifts the floor more than the
figure (measured). Check every place where a large warm source sits behind the walk from the camera's side.
*Check:* M5 at each such spot; if it fails, lower the fire's reach on the floor (its median radius) or move it before
touching ambient: there is no character-only rim to add (RD11).

## Telegraphs, effects and small things

**RD14. A warning of an imminent hit reads by value and shape, not by colour alone; a lingering hazard may read by
colour.** This is the game's rule (`Docs/ArtStandards.md` §3 LT7, the director's call) and it is what PoE2 does.
The game accessibility guidelines ask for the same, and Riot's VFX style guide draws rectangular areas at ground level
and matches the drawn edge to the hit area. Until production telegraphs exist, the stand-in is used (below). PoE2 does
this for its warnings and not for its hazards. In Mark Roberts' 2023 demo of seven boss fights, every warning of an
imminent hit is brighter than the floor it lies on:
its bright side stands 14 to 69 points over the ground, and its mark keeps a colour difference of 13 to 56 in
greyscale (measured on 35 boxes). The thin line runes are the hardest to see and still pass. What reads by colour
alone is the **lingering hazard** (a puddle, orbs, burning ground): it sits at the floor's value. And a warning's hue
is sometimes the floor's own family: red rings on red mud keep 36 of colour difference in normal vision and 14 for a
protan viewer. GGG states no rule on a warning's colour or brightness; "telegraphing is balance" is as far as it goes
(Mark Roberts, ExileCon 2026). An earlier reading from a five-minute promo, that PoE2's warnings are often no brighter
than the floor, was wrong for warnings and right for hazards. A colour-vision toggle, which would cover the hazards,
is parked for later (`Docs/PARKING_LOT.md`).
Some boss attacks have no ground marking at all: the boss's body is the warning, so its whole outline has to read
against the surround (RD12).
*Check:* M6 on the zone's darkest, lightest and wettest floor: the telegraph's bright side over the ground, and its
mark's colour difference from the floor (delta E) above the band in normal vision, in greyscale, and under simulated
protan, deutan and tritan vision, and well clear of the ground's own texture. A row that reads "NOT MEASURED" fails
the check. A lingering hazard (a puddle, burning ground) is held to the normal-vision row only.
In the Culverts' test a green poison pool, lit by a light of its own and with no emission, read by colour (22 to 29
from the floor) at 8 to 12 points over the floor, and still took most of the frame's most saturated 1% from the
warning telegraph beside it (RD2); at half that light it gave the top back and fell under 20 in 6 of 8 views (the
write-up is `Docs/Act 1 scenes/waterlogged culverts/30_light_test/reviews/poison_pool_lighting_r1.md`). So the light
can't make a hazard both read and stay under the warnings; its colour has to, a hue away from the floor's at a chroma
under the warnings', and that is its author's to set (VFX's): lighting checks it on the captures. The same test's pool
clipped its middle whatever its emission while its light sat 20 cm over the floor, and nowhere with the light at 1 m.

**RD15. Zone light leaves headroom for effects.** Effects need a dark enough stage and a ceiling nothing else reaches.
(`Docs/Engineering.md` §10 has each effect element lit or unlit as its PoE2 counterpart is, and judges an effect in a
dark scene and a bright one.) With no effect on screen the director's dark targets top out at 27–36 points (frame
p99); with a boss's largest effect the same arena reaches 83–85, and under 1% of the frame passes 90 (measured on his
PoE2 stills).
Measured on the director's own PoE2 clips, a lightning orb adds about 8 points to the floor at half to one character
height, 3 to 4 at one to one and a half, and nothing past three, the same with GI on or off (a corrected reading: the
first reached further). An effect's light in PoE2 is fast, tight and short: it rises in 1 to 4 frames, a lightning
strike is over in about 200 ms, and beyond the effect's own body the floor gains 6 to 16 points within half a
character height and under 2 past 1.5. Only a large nova lifts a wide area, for 0.3 to 0.8 s, and that is when the
boss or the player is lost.
These were seen in the ExileCon 2026 footage and the director's recorded run, and re-read through the pinhole camera
on the director's clip, where they stand, and on the ExileCon streams, where a strike's light reaches about 1.5
character heights from its centre, a detonation's about 2 and a large nova's about 3.5. A fight changes an arena's hue
or its lighting device more often than its level, but a phase may add light: one 2023 boss's petrify phase takes the
arena's median from 5–7 to 14–15 over two seconds and holds it for forty, and another's fire phase lights effigies
round the arena's edge (seen in Mark Roberts' ExileCon 2023 demo). GGG switches effect lights on and off as events on
an attack's timeline (Mark Roberts, ExileCon 2026), so an arena's light may be part of the fight's script.
**Few of PoE2's spells carry a light at all** (read from PoE2's own files, every object's `Lights` block and every
skeleton's lights; the objects named here are the same in the client 0.5.5.10): of the twenty-two with a Sorceress
skin, Orb of Storms (median radius 500 units, blue, on and off over half a second), Flame Wall (300, a dim orange that
ends at 2.3 m) and Solar Orb (100) do, and Mana Tempest lights its caster; Spark, Arc, Lightning Bolt, Fireball,
Comet, Ice Nova and the rest carry none, and neither do Doryani's beam and fan. Where a spell has no light, its lift
on the floor is its own body and, with GI on, the radiance cascades (our own reasoning, not tested). The readings
above are how they look on screen, and stay the yardstick.
No Rest for the Wicked is the wide case, and the glare to stay under: one burst at the player's weapon takes dusk
planks at 4 points to 63 at 1.5 character heights and 46 at 2.3, rises within two frames and is gone in 0.4 s, while a
shatter adds 21 to arena rock at 23 and nothing to rock at 37 (measured on the clips of Carmen Schneidereit's
ArtStation pages). So an effect's lift is measured on the zone's darkest walkable floor.
Headroom cuts both ways: on a floor at 4 points an effect head that would sit 3.5 times over a mid-grey lane is nearly
20 times over ours, so glare, not visibility, is the risk, and a dangerous effect reads best with bright and dark side
by side at its head, not by being brighter all over (Riot's and Blizzard's GDC 2017 talk "Artistic Principles of VFX",
and a slide of it measured).
That is VFX's to author; lighting's part is the stage.
*Check:* M1 and M4 on captures without effects: frame p99 under the zone's ceiling; with the effect stand-in: the
share over 90 points inside the band.

**RD16. Effects must not swallow monsters, and must clear quickly** (Riot's "Clarity in League" and its VFX style
guide).
*Check:* a capture with the juiced pack and every stand-in effect at once: M5 for each monster stand-in still passes.
One effect is also placed at the player stand-in's own position, with M5 for the player: in No Rest for the Wicked a
burst at the player's weapon cut the player's stand-off from 44 points to 30 while the monster's rose from 26 to 46
(measured on the same ArtStation clips).
In the Culverts' test an effect at the player's position cost the player 4 to 6 points of 51 to 61, and four effect
lights at once lost no monster row: they lit the monsters, and more rows passed. (Four was then Low's cap on a pool of
effect lights. That pool and its caps no longer exist, as an effect carries its own `Lights` block: technical art's
`lighting-support.md` L1.)
Bloom comes from `grade.md` (GR7) and fog from `atmosphere.md`.

**RD17. Small things on dark ground get their own help** (a dropped item, a lever, a body that matters): an item light
or an emissive, or a beam, not a brighter zone. Diablo II: Resurrected lights items with a rig of their own, two
directional lights apart from the environment's, so small items stay visible (Kevin Todisco, "Resurrecting a Classic",
GDC 2022, from a machine transcript; this corrects an Inven Global interview's "extra light passes"). Diablo IV marks
interactables with emissive (Blizzard's blog "Peeling Back the Varnish"). The beam is our own idea, not tested.
*Check:* M5 with the `loot` stand-in on the zone's darkest walkable ground.

**RD18. Wet ground and water stay under gameplay.** A specular highlight is a light as far as the eye goes
(`Docs/ArtStandards.md` §2 EA23, "highlights controlled under the fixed camera").
A back key is what makes flat water glare. Diablo IV's sun sits beyond the player from the camera, and its fix was in
the surface, not the light: lower specular reflectance, then a rotated water normal so the highlight lands outside the
play space; the share of the picture above 70% value fell from about 3% to 0.3% (Aaron Aikman, "H2O in H3LL", GDC
2024; the readings are rough). So where a far-side key meets water, the surface is looked at before the key is moved:
the water's shader is technical art's and its numbers are environment art's, and lighting states the need and the
measurement. Water's look comes from the area file's `water` section, PoE2's keys with environment art's numbers
(`Docs/Studio/tech/rendering_design/06-water.md`), not from a material, and the wet ground's from that design's
wetness target; lighting's part is the key, the lights over the water and the specular cube.
Shipped Diablo IV still lets wet ground glare: in one overcast forest still the brightest 1% is all wet-ground
highlight (p99 93 against 24 on the player), lying down-screen of the player and two character heights or more away
(measured on Mike Marra's ArtStation stills). So the test is where the glare lies, not whether any exists.
*Check:* M7 on wet-floor captures with a fight running: no highlight in the brightest 1% within two character heights
of a character, a telegraph or a beacon (*uncalibrated*), and none that outranks the effect stand-in. A water sheet is
measured as its own layer (the `water` command of
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/extras.py`).

## Bundles, GI and how it is judged

**RD19. The same information on both bundles.** Low may look plainer. It may not hide a monster, a telegraph, an item
or an exit that the Default bundle shows, or show one that Default hides. Diablo II: Resurrected's developers put it
as "a player must never get more or less information by toggling the graphics" (an Inven Global interview), and Riot
checks every variant on every map ("Clarity in League").
*Check:* `measure.py pair` on Low against Default at every capture point: every M5, M6 and M9 row passes on both, or
fails on both and is fixed. A row that passes on one bundle only, with the two values more than a point apart, fails
the zone until it is fixed (`metrics.md` §1 has the tolerance). **Both bundles' frames come from the one scene,** the
bundle switched by its options (technical art's `quality-tiers.md`: every switch reads an option, never a bundle's
name).
What differs between them is the GI (`screenspace_effects` 2 on Default, 1 on Low), the shadow maps' size (2,048
against 1,024, the same four chosen the same way), the lights whose `usage_frequency` is above Low's `light_quality`
0, the upscaler and the textures' top mips. When a row differs, find which of those moves it before changing a light.
In round 3 of the Culverts' test one monster row differed, and switching shadows off one light at a time showed it was
the player's light's shadow, which then had a shadow map on the High tier alone. Since then the player's light has no
map on either bundle, and its shadow is PoE2's screen-space march on both (`quality-tiers.md` Q10).

**RD20. The zone reads with GI off: `screenspace_effects` below 2, the Low bundle** (technical art's
`lighting-support.md` L7: GI is on in the Default bundle and off on Low). Any GI is added to a zone that already
passes. An area at `gi_env_occlusion` 1 loses its flat cube diffuse with GI off as well (`gi.md`). In PoE2 itself,
turning GI off leaves the floor where it was and lifts the unlit surround (measured on the director's stills with GI
on and off), so GI is not what makes its floors read.
*Check:* the capture set's Low frames pass RD3, RD11, RD14 and RD9 on their own.

**RD21. Judged in play, in greyscale, at the game camera, never from a beauty shot.** A still that looks good can be
unplayable, and a dark still is judged harder than play. That a too-dark still can play well is our own reasoning, not
tested. GGG's Sunken City read in screenshots and failed in play (environment art's readability rules hold the
account), and Diablo IV's 2022 stills drew a "need to squint" headline from TechRadar about a web page, not about the
game. A portfolio reel is not a capture set either: six of one lighting artist's fifteen "gameplay" clips are trailer
cameras (seen on the two artists' ArtStation clips).
*Check:* every capture has its `_grey`, `_two_value` and `_thumb` views (`previews.py views`), and the capture set
includes the fixed walk as a clip.

**RD22. When a zone doesn't read, change light before detail:** raise the level, neutralise the colour, test again
(GGG's Sunken City fix, in environment art's readability rules; Hades shipped a Tartarus brighter than its first
version, by Jen Zee's interview with MCV/Develop). The first dark version is usually too dark and too muted.
The fix isn't always "brighter": Diablo III's failed first cathedral was grey, gritty and evenly lit, and the shipped
one is darker, with saturated torches (Christian Lichtner, "The Art of Diablo III", GDC 2012). Even light is the
failure; pools are the fix (RD6).
*Check:* the revision log in the lighting spec names the change and the measurement that moved.

## The stand-ins

Production monsters and telegraphs don't exist yet, so a lit zone is checked with a fixed set. Lighting sets the
values; the scene kit that builds them is technical art's or engineering's.
Whether a fight reads is level design's requirement (its `review.md` §3), so the set was agreed with level design,
which changed two rows. What it changed is that **a monster row is held only on a body with a material.**

| Stand-in | What it is | Values | Stands for | How its row is read |
|---|---|---|---|---|
| Player | The 1.8 m figure the standard captures already use, inside PoE2's heroes' 1.71 to 1.95 m (`metrics.md` §1); never today's hero model, which is temporary | Mid-grey, albedo about sRGB 128, matte | The hero in plain gear | Held: 20 points off its ground, 13 on the thumbnail. **While the zone's floor is a placeholder far from mid-grey, the band is read on a patch of floor at the figure's own albedo** (below) |
| Pack | Today's monsters, 8 in a 6 m circle (the juiced pack), every body whole in frame, nothing else standing inside the circle but the pack's own effect | As built | Body count and overlap | **Held** where light reaches it. This is the row level design's requirement is judged on |
| Lone body | One of today's monsters standing alone 3 m from the player, in every travel, entry and hard-spot view: the pack's smallest and its darkest (a Scuttler and a Drowned Dead) | As built | A monster inside the player's light radius, which a real body is expected to read in (the director's call in RD12) | **Held** where light reaches it |
| Melee ring | Six of today's melee monsters (a Scuttler, a Drowned Dead and a Bloated Drowned, twice) evenly round the player, **1.7 m from the player's middle to each body's middle**, each facing the player, the first screen-right so none stands straight up- or down-screen of the player, every body whole in frame, nothing else in the view | As built | Monsters in melee round the player: where the player's light is brightest and where PoE2's monsters are seen most | **Our own proposal** until level design answers; then held as a monster row, read beside the same view with the player alone |
| Ranged monster | One of today's ranged monsters 5.5 m up-screen of the player, where a 1.8 m figure is still whole in frame (it is cut from 6.8 m at the play camera, 5.8 m at the old one) | As built | A ranged monster across a hall, seen whole | **Held** where light reaches it |
| Top-edge capsule | The dark figure at the top edge, 8 m up-screen, where the frame shows feet and a cast shadow | Albedo about sRGB 50, matte | Presence at the far side; the fog is judged here | Listed, never held: feet are not a body |
| Dark capsule | The figure at 1.0 scale, 3 m from the player and 1.5 m clear of every other body | Albedo about sRGB 50, matte | A probe: the floor's own value with no material | Listed, never held: it measures the stand-in, not the light |
| Large capsule | The figure at 2.5 scale | Mid-grey, matte | A rare or boss body's footprint: what it hides, where its shadow lies | Listed, never held |
| Telegraph, disc | A flat ground disc 4.0 m across at its rim (about 2.2 character heights at the 1.8 m figure), its bright spiked edge out to about 4.6 m, as PoE2's meteor rune is drawn (read from PoE2's files: its mesh is 4.59 m across, and the hit it warns of 2.8 to 3.1 m; the frame through the pinhole camera agrees; first read as about 3 character heights, and the Culverts' test's 5.4 m disc stays a record), with a hard brighter rim wide enough that the disc's *mark* measures as the rune's does (61 to 81, median 73), growing in over 0.5 s | Orange-red; on a floor of 10–15 points, fill at 20–35 and rim at 70–80 | A dodgeable ground warning (PoE2's meteor rune, measured in the 2023 boss demo) | Held |
| Telegraph, line | A thin line circle about half a character height across, about 1.0 m (0.45 to 0.75 character heights through the pinhole camera; PoE2's files don't hold its size; the Culverts' test's 1.5 m circle stays a record), wide enough that its mark measures as the runes' median does (40; their range is 22 to 54) and no wider | Line at 50–75 points on a floor of 5–10 | The hardest warning to see (PoE2's lightning runes) | Held |
| Telegraph, strip (from the first dressed zone on) | The line's material as a strip about 1 m by 8 m, laid across a pool's edge | As the line | A charge or beam warning, which crosses from lit floor to unlit floor: the crossing is where a mark breaks up | Held |
| Effect light | One effect's light, a point light in an effect object's `Lights` block (channel 1, no shadow: `lighting-support.md` L1), at the pack's centre; in two more views, one at the player's own position and four at once | Warm (1, 0.6, 0.3) and cold (0.5, 0.7, 1); set so the floor gains about 8 points at half to one character height from it, 3 to 4 at one to one and a half, about 2 at one and a half to two, and nothing past three (PoE2's lightning orb, measured on the director's clips; the Culverts' test set it on the first reading, 9 points at half to one and 3 to 4 at one and a half to two, which reached about 1.4 times too far; the orb's own light is a real one in its file, `storm_cloud/rig.ao`: median radius 500 units, colour (0.15, 0.21, 1.14), ending at 8.7 m, which is PoE2's cutoff M √(2 Σ\|colour\|) for that colour; under the gather's PoE2 falloff that block is the starting value, held to the profile on screen) | A spell's light on its surroundings | Held (RD15, RD16) |
| Dropped item | A 0.3 m box on the ground with a 2 m vertical beam card | White beam at 60 points | Loot on dark ground | Held (RD17); not part of level design's requirement |

**Why the capsules are probes** (level design's point, taken into the set). A matte capsule at the floor's own value
has no highlight and no hue, so light from above lands on it and on the floor round it alike: it measures the
stand-in. In the test it stood 4 to 13 points off inside the player's own light, a blind judge read it as "clean dark
silhouettes" clearer than its number, and the textured bodies on a grate's grid passed their number and were the ones
lost on the thumbnail. The director's call (RD12) sets what is expected inside the radius: a monster is hard to see
only until the player is close enough to light it with the player's light radius, so a real body there should read,
and the held row is put on real bodies. No character gets a light and no pool is added for a monster
(`lighting-support.md` L2a).

**The melee ring stands where PoE2's melee monsters stop.** The pack stands round a centre of its own, 1 to 8 m from
the player in the test, where the player's light is dimmer and where only a ranged monster would stand. The ring's
distance comes from PoE2's data and was checked on the director's PoE2 capture:
- **The distance a melee monster attacks from** (read from PoE2's `MonsterVarieties` table: first from the earlier
  extract of build 0.5.5.8 (no longer kept as a source), then again from the client 0.5.5.10 with the same output; in
  grid units of 10.9 cm, about 10 to a metre; the reader is
  `Docs/Studio/research/lighting/data/poe2_monster_distances.py`): the Drowned 5 to 6 or 7, the basic skeletons 4 to
  7, the Rotten Wolf 6 to 9, every melee variety a median 5 to 11. Monsters are body size 2 or 3, and every player
  class is size 2 (`Characters.CharacterSize`; its unarmed `MaxAttackDistance` is 8).
- **It reads as between the bodies' edges, not their middles** (seen on a capture, one check:
  `Docs/Studio/research/lighting/data/unearth_ring.py`). PoE2's camera is 48.71° above the ground with a 30° field of
  view (read from the client: `Docs/Studio/research/lighting/data/poe2_camera.py`; the game's play camera is the
  same). Cast through it as a pinhole (`camera_scale.py`), in the director's capture of a Rotten Wolf pack
  (`unearth_dark.mp4`, its first frame) the wolves' middles stand 0.54 to 0.96 player heights from the player's on the
  ground, median 0.84 (1.0 to 1.8 m, median 1.5, at the capture's hero's 1.84 m). Between middles, the wolf's 0.65 to
  0.98 m would be 0.35 to 0.53 heights: five of seven stand beyond it and the two nearest at its edge, so edges,
  narrowly. (The first reading, 0.9 to 1.6 m, median 1.4, used a flat projection that reads a standing figure 7% too
  tall; the distances are in player heights, so the world units' metre doesn't move them.)
- **So a ring body's middle stands the player's radius, its own radius and the gap from the player's middle:** 0.5 +
  0.5 + 0.7 = 1.7 m, 0.92 of PoE2's hero (our own reasoning from the two above, not tested). That is at the far end of
  the capture's front row (1.0 to 1.8 m, median 1.5), because our walking agents are wider than the gap PoE2's bodies
  leave; whether the ring follows our radii or the capture's median is level design's to settle (the
  question was put quoting 1.4 m, the first reading). The radii are the
  game's own walking agents' (`SceneBuilder.Bodies.cs`, the monsters' prefabs); the gap is the Drowned's and the
  skeletons' furthest, inside the wolf's and the melee median's ranges. Our own monsters' attack distances are game
  design's, not this set's.
- **Six bodies, one row.** The capture's front row held seven wolves and a second row one; six of today's bodies at
  1.7 m stand about 0.7 m apart, so none hides another on the thumbnail by standing in it. Only melee kinds stand in
  it (the Reed Spitter is the ranged row's).

What the ring showed in the test (Low, both seeds, the hall, the valve chamber and the hall's darkest ground:
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/ring_twin.md` and `glance_ring.md` beside it):
- **Found at a glance.** `glance.py`'s own count gives the ring 36 of 36 by both readers, but that flatters it: a
  ring's projected boxes overlap, so one point between two touching bodies counts for both. Counted one body to a
  point, both readers found 25 of 36 and at least one 32, where in the same run, by the same rule, they found 9 and 17
  of PoE2's 27 monsters inside the player's light. What they missed was never a body lost in the dark: two touching
  bodies read as one, the two down-screen bodies whose outstretched arms meet, and once the two up-screen ones. The
  scorer counts a point for every box it lies in.
- **Today's monsters are lit where PoE2's are shadowed.** In a ring body's box the bright end rises 22 points over the
  empty floor (p95 50.7 against 28.1), where PoE2's monsters lower theirs (40.4 against 47.8): the player's light from
  above catches today's bodies, and PoE2's read as darker shapes with a hard shadow on a lit floor. The dark end and
  the colour do as PoE2's do (p5 3.8 against 8.5; colour 10.1 against 5.7). The floor round the player, empty, reads
  p50 16.4 where PoE2's empty floor at the same places read 19.9 to 24.1. Recorded, not acted on: today's monsters are
  testing-era bodies, and the zone's band is set on the director's pick, not here.
- **Its M5 says nothing new:** 21 to 51 (median 39.8), on boxes whose empty twins read 16.4. A record (M5's notes in
  `metrics.md`).

**The player on a floor of its own albedo.** On technical art's placeholder floor (about sRGB 62) the mid-grey figure
stood 48 to 63 points off, which says nothing. So while a floor is a placeholder the set keeps one view per seed with
a matte sRGB 128 patch under the player, the zone's light and the player's light scaled to the patch, and the player's
band is read there; the same patch gives the light's own hue on a neutral surface, which is where the value plan's hue
row is read (`metrics.md` §2; the `grey` command of the test's `extras.py`). On a dressed floor the row is read as
built.

**Level design's requirement holds a monster to "found at a glance", not to the band.** Its requirement is that a
monster is found at a glance on the 320-pixel thumbnail and in greyscale, not that it stands 15 points off; the 15 is
a good number for tracking rounds and stays lighting's. M5's box misleads both ways: a clean dark shape on a lighter
floor scores low and is found at once, and a textured body on a patterned floor scores high and is lost. So the band
is lighting's tracking number and no more, and the hard check (LH2) is **the glance count** (`metrics.md` M14):
fresh readers, who have seen nothing else of the zone, are given the thumbnails alone and list every body they see
with its place; the lists are scored against the regions file, and the share found is held against the share the same
count finds of PoE2's own monsters in the director's stills. The count stands beside the eye and does not replace it:
level design's own glance at the thumbnails, and the director's, still count.

**A cast pattern must not look like a body** (seen in the test's round 3, where level design raised it; round 4's
batches `tune12` and `tune13`). The first grate cookie drew hard dark bars 17 cm wide every 72 cm across the hall's
far half, the width and spacing of a Scuttler's legs, and on the thumbnail the Scuttlers standing on it dissolved into
the grid while a plain capsule on the same band was the clearest thing in frame. A round window with eight thick
spokes did not do this. So a cast pattern's cells (a grate's shadow through a shadowed spot, the sun's cloud term) are
several times a small monster's width, its bars are softened inside the pool (an opening 7 m up under an overcast sky
throws no hard bar), and the pattern is checked on the thumbnail with the pack standing on it.

**What the set can't show** is written NOT ASSESSED, never a pass: anything that moves (a body crossing a pool's edge,
a telegraph growing, effects overlapping in time, a shadow sweeping a mark, a light's style string) until the scene
kit can run a fight. A still set is acceptable for a greybox test; the moving check is owed on the first dressed zone,
and a dressed zone's lighting is not finished without it (`Docs/ArtStandards.md` §3 LT8: a lit zone is judged with a
fight running).
A zone with walkable shallows adds a body in water; a projectile belongs with the moving check and with VFX.
Where a hall has a `ranged_pack` marker on the route's side, one fight view is taken from the hall's entry toward it;
a marker off the route at a spur's mouth stays unlit and unviewed (level design's T12).

**As set in the Culverts' test** (the `standins` block of the test's `lighting_rig.json`, a file in the retired
`lighting_rig.json` format whose lights have since moved to the test's `area/` file and `lights/` blocks; where each
stands is `fight_standins` in `Docs/Act 1 scenes/waterlogged culverts/30_light_test/scripts/make_variants.py`): the
disc's fill is an additive (0.16, 0.048, 0.016) in linear light and its rim (1.1, 0.39, 0.13), 45 cm wide; the line is
10 cm wide at (0.35, 0.42, 0.49); the beam is 0.32 grey; the effect's body is a 35 cm sphere at three times its
colour. In screen metres from the player (right, up): the dark capsule (-2.6, 1.2), the large capsule (-5.0, 2.2), the
ranged body (-0.8, 5.5), the top-edge capsule (0.5, 8.0), the pack's centre near (3.6, 2.6), each nudged onto walkable
ground; the lone bodies (-2.2, 2.0) and (2.9, -0.8); the melee ring's six at 1.7 m round the player, at 0°, 60° ...
300° from screen-right, turned in 5° steps until every body stands on walkable ground (`melee_ring`, the batch named
ring; every view stood at 0°). A row's report says where each one ended up.
**A telegraph stand-in is tuned by its mark, not by its fill** (seen in the test's round 2;
`Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/round2_trims.md`). Round 1's disc had a 14 cm rim and
measured a mark of 47 to 55 where the meteor rune it stands for measures 61 to 81: the rune has more bright linework
than one thin ring. It failed "2.5 times the ground's texture" in seven of eight views, because in a zone lit against
the player's light the ground's own variation is the player's pool (about 22 to 27 of colour difference, where PoE2's
arena floors measured 5 to 22). Brightening the fill two and three times took it past the rune's own fill and still
left the valve views short; widening the rim to 45 cm at the same fill brought the mark to 69 to 73, the rune's
median, and every row passed. The line at 7 cm measured 32 and at 10 cm 41, the lightning runes' median; at 13 cm it
passed every row but sat at the top of the runes' range. **What is left at 10 cm is a finding, not a fault of the
stand-in:** on the darkest ground beside the player's own pool a thin line at PoE2's median strength stands about
twice the ground's variation (2.1 against the band's 2.5), so a zone lit against the player's light gives thin
warnings less room than an evenly lit arena does. A 5 cm line failed outright. Level design read that ring at once by
eye; the 2.5 is lighting's band to keep or move, and it is kept until a dressed floor is measured.
**Where a space is too narrow for the set,** a pack closes up from its 6 m circle to 4 m and then 3 m, and a telegraph
that doesn't fit is left out and said to be (the old map's 5 m corridors, in the test's comparison).

The numbers for the effect and the beam are *uncalibrated* starts taken from the director's PoE2 boss stills: effects
there reach 75–98 points at their bright end and the arena floor under them 23–40. The telegraphs' are from PoE2's
2023 boss demo, where a warning appears 1.6 to 2.7 seconds before its hit.

## The checklist

`templates/review_checklist.md` is the run sheet. It has fourteen steps, taken from the checklist of the lighting
craft research (`Docs/Studio/research/lighting/D_lighting_craft.md`), each tied to a measure above, run with a fight
live, on both bundles, Low (GI off) first.
