"""Lighting's game rules from the sort (A.md, B.md, C.md), as rule records: task t-b3t7.

Every rule row of the sort ends as a record (RECORDS, PROPOSALS) or a pointer to the game page that already says it
(POINTERS, or the row's own "same" page). A row is named by its file and its place among that file's table rows: A9 is
the ninth table row of A.md. `python3 migration/lighting-sort/disposition.py` counts them against the sort.
"""

L = "lighting"
LOOK, READ, RIG, LADDER, BUDGET, AIR, GI, GRADE, MEASURE = (
    "1 The look and its sources", "2 Readability", "3 The rig", "4 The ladder of light sources", "5 The light budget",
    "6 Fog and atmosphere", "7 Indirect light", "8 Grade and post", "9 Measuring and review")

M1, M2, M3, M4, M5, M6, M7, M8, M9, M10, M11, M13, M14 = (
    "M1 value percentiles", "M2 floor against edge", "M3 near black", "M4 near white", "M5 stands off", "M6 telegraph",
    "M7 who owns the top", "M8 two-value read", "M9 beacon rank", "M10 pools", "M11 Low and Default pair",
    "M13 sequence", "M14 glance count")
TURNS, GATHER, PLACE, GICASES = ("eight orientations", "the gather's report", "place.py", "the GI pair's cases")


def z(name): return "zone:" + name


J = "judged"

# (code, section, text, why, enforced or None, rows)
RECORDS = [
    # 1 The look and its sources
    ("LK1", LOOK, "Lighting makes a zone dark, gritty and frightening, and the player still reads the fight: the hero, "
     "what is attacking, the telegraph and the way on.",
     "The game's look is PoE2's (Docs/Direction.md); PoE2's dark zones hold their fights readable by value (GGG's Blake "
     "and Fabian on \"the walkability signal\"; the director's four \"right darkness\" stills, Docs/ArtStandards.md LT15).",
     J, ["C2"]),
    ("LK2", LOOK, "PoE2 is the model for the look and its lighting techniques; Diablo IV and other top-down games come second.",
     "Docs/Direction.md names PoE2 as the baseline; our renderer is PoE2's, ported from client 0.5.5.10 "
     "(Docs/Studio/tech/rendering_design.md, ArtStandards §3 preamble).",
     J, ["C3", "B153"]),
    ("LK3", LOOK, "PoE2's code, formats, rules and numbers may be copied; its assets never, and that includes every texture "
     "an area file names.",
     "Docs/Engineering.md (D-532) and Docs/Reference/PoE2Sources.md: assets never ship.", J, ["B154", "B159"]),
    ("LK4", LOOK, "Other games' frames are study material: the director's PoE2 stills may go to the image model as style "
     "reference, a video frame only when no still shows the thing, and a page marked all rights reserved or NoAI "
     "(Schneidereit's, Marra's) goes to neither the game nor an image model.",
     "Docs/Direction.md, standing rules: screenshots of other games may be quality and style reference, never "
     "copyrighted assets; the two artists' pages carry NoAI.",
     J, ["C64", "C292", "C390", "C415"]),
    ("LK5", LOOK, "The Waterlogged Culverts start from PoE2's Cisterns and the tomb: no torch-lined walls, grate pools by "
     "day or moon, a cool key through an opening, a beacon at the way on, rare warm practicals.",
     "The Culverts' light test names the Cisterns as its model (Docs/Act 1 scenes/waterlogged culverts/30_light_test/"
     "targets.md); the Cisterns have no torch in the director's footage.",
     J, ["C102", "C128"]),
    ("LK6", LOOK, "A zone's story comes from its own brief alone (Docs/Act 1 scenes/<zone>/00_brief.md): no other zone's "
     "brief answers for it, and Story.md, Act1.md and Act1Zones.md are retired, never an input.",
     "The briefs are where George's story for each zone is written (ArtStandards §2 EA2 asks him what is missing); the "
     "older story files are superseded by them.",
     J, ["C278", "C391"]),
    ("LK7", LOOK, "The game's older lighting is not a model: AreaMood and CandleFlames are showcase code, LightBudget, "
     "RoomBounce and BounceLights are gone, HazePresets is inert, and none of their values is copied.",
     "Docs/Studio/tech/rendering_design/04-area-lights-shadows.md retires them for PoE2's own systems.", J, ["C382"]),
    ("LK8", LOOK, "The earlier extract of PoE2 build 0.5.5.8 is no longer a source: a reading on it stands only while its "
     "file is unchanged in the client, and its art/ folder is mostly not PoE2's.",
     "Docs/Reference/PoE2Sources.md (D-805).", J, ["C389"]),

    # 2 Readability
    ("LT2a", READ, "Light ranks by threat: a dodgeable telegraph first, then damage in progress, then characters, the way "
     "on and loot; light that serves no play loses to all of them.",
     "Docs/ArtStandards.md LT2; Riot's \"Clarity in League\" and VFX guide; in the director's PoE2 stills a boss's "
     "effects hold 91-99% of the brightest 1%.",
     J, ["A212"]),
    ("RD1a", READ, "Decoration holds at most half of the frame's brightest 1% (uncalibrated start).",
     "Idle Diablo IV stills give decor the brightest 1% in eight of eight, the failure LT2 forbids; in PoE2's fights the "
     "effects own it (the director's stills).",
     z(M7), ["C454"]),
    ("RD4a", READ, "Darkness comes from falloff and occlusion beside the play space, never from a dim floor or dark materials.",
     "Docs/ArtStandards.md §2 EA3 (\"darkness from light, not dark paint\"); the target stills put 13-27% of a dark frame "
     "under 2 points and only 0-4% of the floor (Adam Alexander's method).",
     J, ["A223"]),
    ("RD4b", READ, "The floor's near-black share (pixels under 2 points) stays inside the zone's band; the uncalibrated "
     "start is at most 5%.",
     "The director's target stills: 0-4% of the floor near black while 13-27% of the frame is; the floor's darkest "
     "twentieth sits above 2 points.",
     z(M3), ["A225"]),
    ("RD5a", READ, "A pool never makes walkable ground read as blocked, or the reverse: no hard shadow edge crosses a walk core.",
     "Value is the walkability signal (GGG's Blake and Fabian); a shadow edge across a walk core reads as a drop.",
     z(M8), ["A227"]),
    ("RD5b", READ, "In the two-value view each walk space is one connected lit region, its edges at the walk rectangles' edges.",
     "Culverts slice: three shapes on one fight floor, and both blind judges read it as broken; round 3's third grate made "
     "one band and each fight floor one shape.",
     z(M8), ["A228"]),
    ("RD5c", READ, "A fight floor lit as islands fails even when its numbers pass: a fight area's pools join across its walk core.",
     "The Culverts light test found islands of light read as broken floor, with its rows passing.", J, ["A229"]),
    ("RD5d", READ, "A zone lit against the player's light still gives each fight area one lit region for the player's pool to join.",
     "The player's pool moves; without a fixed region under it the floor reads as islands again (the Culverts test).",
     z(M8), ["A233"]),
    ("RD6a", READ, "Pools per screen and the frame's spread (p95 minus p50) stay inside the zone's band.",
     "The director's interiors: a spread of 17-18 points with 8-10 pools on screen; PoE2's practicals are rare and lit "
     "1-1.5 character heights wide (the Black Chambers run).",
     z(M10), ["A239"]),
    ("LT4a", READ, "Dark is pools with visible sources, never a dim wash: every pool has a source the player can see, or an "
     "obvious one such as a hole in the roof.",
     "Docs/ArtStandards.md LT4; Vivian Yen: local lights justified \"by a visible source\"; Drew Hartel: placement may be "
     "cheated, behaviour may not.",
     J, ["A241", "C19", "C332"]),
    ("RD7a", READ, "Every light in a zone's `Lights` blocks and light_objects.json names its visible source in the lighting spec.",
     "LT4's visible sources can only be checked against a list.", None, ["A243"]),
    ("RD7b", READ, "A light-only object with no source in view is allowed only when it is too soft to read as a pool.",
     "A pool reads as a light with a cause; a soft lift does not (Hartel: placement may be cheated, behaviour may not).",
     J, ["A244"]),
    ("LT4b", READ, "The zone doesn't look the same everywhere: pools, colour and gaps change along the route, and the "
     "strongest contrast is kept for the set piece.",
     "Docs/ArtStandards.md LT4; GGG's Steven: a map \"looked the same everywhere\" until lights were placed \"in a very "
     "organized fashion\".",
     J, ["A245", "B225"]),
    ("RD8a", READ, "On the fixed walk no run goes longer than the band allows without a change in mean value and pool count, "
     "and the walk's high point is the set piece.",
     "Culverts: the hall peaked a point over the valve chamber until round 3's window and candles gave the set piece its "
     "own peak.",
     z(M13), ["A247"]),
    ("RD8b", READ, "A set piece gets a source no other space has, not a second copy of the hall's.",
     "Culverts round 3: the valve chamber became the peak only with a window no hall has.", J, ["A248"]),
    ("RD9a", READ, "Until waypoints are designed, the hue kept for beacons is a saturated blue stand-in.",
     "LT5 keeps one hue for beacons and names none; the stand-in is the director's call until waypoints exist.",
     None, ["A254"]),
    ("RD9b", READ, "A beacon may win on brightness or on saturation in its own hue.",
     "PoE2's checkpoints win on saturation while lower in value than the zone's lights (the Black Chambers still: chroma "
     "62 against 38); the Culverts checkpoint lamp under daylight won on chroma alone.",
     z(M9), ["A255"]),
    ("RD9c", READ, "From each entry a beacon's p95 stands over every other non-combat light's p99 by the value gap, or its "
     "chroma over theirs by the chroma gap (uncalibrated start: 15 points, 15 chroma).",
     "The Black Chambers still: a waypoint's bright end 63 against 34 for everything else that isn't combat, chroma 62 "
     "against 38.",
     z(M9), ["A258"]),
    ("RD9d", READ, "An exit has more light than a fight's pool, and a shape: a visible opening or a stair head.",
     "Culverts round 2: an exit at three times its opening read 16-19 clear but \"a soft pale blob\"; round 3's stair well "
     "gave it a shape.",
     z(M9), ["A260"]),
    ("RD10a", READ, "Every lit cue in the level spec has its light, a block or a light-only object, and no other non-combat "
     "light in its screen measures brighter: level design places the cue, lighting builds it and never outshines it.",
     "Docs/ArtStandards.md LT5 (the way on is the brightest thing that isn't combat); level design's N6.",
     z(M9), ["A266", "C21", "C371"]),
    ("RD11a", READ, "The game draws no character silhouettes through walls: a character behind a wall is hidden, and the "
     "hover outline is PoE2's.",
     "PoE2 has none; technical art's occlusion rules O4 and O5 (Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md).",
     None, ["A272"]),
    ("RD11b", READ, "The player stand-in stands off the ground in every fight area by at least 20 points, 13 on the 320-pixel "
     "thumbnail; any other figure stand-in by 15 (uncalibrated).",
     "All four target stills put the player 25-31 points off the ground round them, 17-24 on a thumbnail.",
     z(M5), ["A277", "C452"]),
    ("RD12a", READ, "The player reads in the zone's deepest walkable shadow; where light reaches them, monsters read at a fight "
     "area's far edge and in fog, and a ranged monster 8 m up-screen.",
     "Level design's C4; LT6 holds a monster to it only where light reaches it.", z(M14), ["A278"]),
    ("LT6a", READ, "A monster's own dim effect or glow is its identity, character art's and effects', never a light from "
     "lighting, and no zone is brightened so that far monsters read.",
     "Docs/ArtStandards.md LT6 (George, 11 Nov 2026).", J, ["A281", "C23"]),
    ("LT6b", READ, "A monster inside the player's light reads as well as PoE2's do in the director's stills, a darker shape "
     "with a hard cast shadow on a lit floor; outside the light it may be dark.",
     "Docs/ArtStandards.md LT6; the director's PoE2 stills: inside the player's light a monster box's dark end 2 against "
     "the floor's 11.5; unlit monsters 4.5-16 points off their ground.",
     J, ["A284", "C151"]),
    ("RD12b", READ, "A monster row is held only on a body with a material, whole in frame, standing on ground at least the "
     "lit floor's lowest value (interior start: 8 points).",
     "Capsules read as \"clean dark silhouettes\" and textured bodies on the grid were lost, both misleading; M5 misleads "
     "on monsters both ways (capsule 9, textured body 17-20, soft pools 14).",
     z(M14), ["A285", "A349"]),
    ("RD12c", READ, "Monsters inside the light are found at a glance as often as PoE2's: on each fight view's 320-pixel "
     "greyscale thumbnail, two fresh readers' shares of the held bodies each fall short of PoE2's reference share by "
     "less than one body (the glance count, hard check LH2).",
     "The director's ruling (Docs/Studio/DECISIONS.md, the LH2 rows); PoE2's reference: of 27 monsters inside the "
     "player's light every reader found 13, at least one 21 (templates/glance_reference.json); Culverts slice 43 and 46 of 52.",
     J, ["A286", "B290", "C156"]),
    ("RD12d", READ, "A monster's stands-off (M5) is recorded and fails nothing; the 15-point band is lighting's tracking "
     "number, and level design holds a monster to \"found at a glance\" on the thumbnail.",
     "M5 does not tell a monster from its floor: a pale monster box 26.3 against an empty box 26.7, 126 of 141 empty "
     "boxes at 15 or more; the 15 band rests on nothing.",
     J, ["B287", "A371", "B315"]),
    ("RD12e", READ, "A cast pattern never looks like a body: its cells are several times a small monster's width and its "
     "bars soften in the pool, checked on the thumbnail with the pack in it.",
     "The first grate cookie drew bars 17 cm wide every 72 cm, a Scuttler's legs, and Scuttlers dissolved; an eight-spoke "
     "window did not.",
     J, ["A373"]),
    ("RD12f", READ, "A ranged_pack marker on the route's side gets a fight view from its hall's entry; an off-route spur's "
     "marker stays unlit and unviewed.",
     "Level design's T12: ranged packs are read from where the player enters; an off-route spur is no fight the player must read.",
     None, ["A377"]),
    ("LT6c", READ, "A fight area's zone light goes over where its packs stand when the story has a source there; a pool is "
     "never added only for monsters.",
     "Docs/ArtStandards.md LT6.", J, ["A288"]),
    ("RD14a", READ, "A boss attack with no ground marking reads by the boss's whole outline against the surround.",
     "Some PoE2 boss attacks have no marking (the 2023 boss demo); their warning is the boss's own move.", J, ["A300"]),
    ("RD14b", READ, "A lingering hazard reads by its colour, a hue away from the floor's at a chroma under the warnings'; "
     "effects set it and lighting checks it.",
     "PoE2's lingering hazards median 18 ΔE against warnings' 22-81; the Culverts poison pool took the top from the "
     "warning until it sat under it.",
     z(M6), ["A303"]),
    ("RD14c", READ, "A telegraph's mark stands at least 2.5 times the ground's texture variation off the ground, held until "
     "a dressed floor is measured.",
     "PoE2's warnings mark 2.6 times the floor's texture or more; on the darkest ground beside the player's pool a 10 cm "
     "line at PoE2's median stood 2.1.",
     z(M6), ["A381", "C453"]),
    ("RD14d", READ, "A telegraph stands off its ground by at least 15 points, and its mark differs from the ground by ΔE 20 "
     "or more in normal vision and 12 or more under each simulated colour-vision deficiency (uncalibrated).",
     "The starting values are the lowest any PoE2 warning measured (the 2023 demo, 35 boxes: 14-69 over ground, ΔE 13-56 "
     "in greyscale).",
     z(M6), ["C453"]),
    ("LT7a", READ, "An arena's floor is kept grey and its palette narrow so a warning's hue has no rival.",
     "Docs/ArtStandards.md LT7 (value and shape first); GGG states no rule on warning colour, and its arenas keep the "
     "floor grey (Roberts 2026).",
     J, ["B256"]),
    ("RD15a", READ, "Zone light leaves headroom for effects: without effects the frame's p99 stays under the zone's ceiling, "
     "and with the effect stand-in the share over 90 stays inside the band.",
     "Dark target stills top out at 27-36 (p99) with no effect; with a boss's largest effect 83-85, under 1% past 90.",
     z(M4), ["A305"]),
    ("RD15b", READ, "Each effect element is lit or unlit as its PoE2 counterpart is, and an effect is judged in a dark scene "
     "and a bright one.",
     "Docs/Engineering.md §10.", J, ["A306", "B227"]),
    ("RD15c", READ, "An arena's light may be part of the fight's script.",
     "PoE2's boss phases move the arena's light: a petrify phase takes the arena median from 5-7 to 14-15 over 2 s and "
     "holds it 40 s; a fire phase lights effigies.",
     J, ["A311"]),
    ("RD16a", READ, "Effects never swallow monsters and clear quickly: with a juiced pack and every effect firing each "
     "monster's M5 passes, and again with one effect on the player.",
     "A No Rest for the Wicked burst cut the player's stand-off from 44 to 30; the Culverts effect at the player cost 4-6 "
     "of 51-61 and four lights lost no row.",
     z(M5), ["A317", "C144"]),
    ("RD17a", READ, "A small thing on dark ground that matters (an item, a lever, a body) gets its own help, an item light, "
     "an emissive or a beam, never a brighter zone.",
     "Diablo II: Resurrected lights items with their own two-light rig (Todisco, GDC 2022); Diablo IV's interactables "
     "are emissive.",
     z(M5), ["A320", "C146"]),
    ("RD18a", READ, "On wet captures with a fight running no brightest-1% highlight lies within two character heights of a "
     "character, a telegraph or a beacon, and none outranks the effect.",
     "Diablo IV's water fix took the share above 70% value from about 3% to 0.3% (Aikman, GDC 2024); wet-mud highlights "
     "hold most of PoE2's Riverbank's brightest 1%.",
     z(M7), ["A328"]),
    ("RD19a", READ, "The Low and Default bundles agree: every M5, M6 and M9 row passes on both or fails on both, and a pass "
     "on one with the other more than a point away fails.",
     "D2R: a player \"never gets more or less information by toggling the graphics\"; Culverts round 3 had one monster "
     "row differ, traced to one bundle's shadow map.",
     z(M11), ["A332"]),
    ("RD19b", READ, "A pair's tolerance is one point: closer than that is \"at the line\", listed and not failed.",
     "Two bundles' frames of an unchanged row differed by up to a point; they differ in upscaler (NIS at full size on "
     "Default, FSR 3 at 1/1.7 on Low).",
     z(M11), ["B296"]),
    ("LT8a", READ, "A lit zone is judged in play, in greyscale, at the game camera, with a fight running, never from a "
     "beauty shot or an empty room.",
     "Docs/ArtStandards.md LT8; GGG's Sunken City read well in screenshots and failed in play.", J, ["A209", "A341"]),
    ("LT8b", READ, "What a capture set can't show is NOT ASSESSED, never a pass; the moving check is owed on the first "
     "dressed zone.",
     "Docs/ArtStandards.md LT8 and LT17: a line that could not be measured is never counted as met.", J, ["A375"]),
    ("LT5a", READ, "Hues are kept for telegraphs, blood, loot and beacons, and a zone's palette leaves them free.",
     "Docs/ArtStandards.md §2 EA3 (saturated red only for blood and telegraphs) and LT5 (one hue for beacons).",
     J, ["C499"]),

    # 3 The rig
    ("RG1a", RIG, "No object's `Lights` block carries a `directional_limited` light: ours reads it and doesn't draw it, so "
     "the area's `directional_light` stays the zone's only key.",
     "PoE2 draws a block's directional_limited (Docs/Reference/PoE2/rendering/08-lights.md §8.1); a key riding on a prop "
     "would turn with its tile (LT9).",
     None, ["A9"]),
    ("RG2a", RIG, "A handed light on a tile (a tipped spot, a one-sided block) looks right mirrored as well as turned.",
     "PoE2 lays a tile at orientations 0-7, 4 to 7 mirrored (zone-generation/01-pipeline.md §8); the Culverts test turned "
     "one lit tile eight ways and a tilted opening moved its pool round its grate.",
     z(TURNS), ["A13"]),
    ("RG2b", RIG, "A spot tilted in its own prop's frame, such as a hooded lamp, is not a direction: the tile rule covers "
     "light that claims the zone's sky, such as a tilted shaft.",
     "A prop's own lamp turns with the prop and stays right; only light standing for the sky reads wrong on a turned tile.",
     J, ["A18"]),
    ("RG4a", RIG, "At the key's chosen elevation no fight area on any tested seed lies more than half in one mass's shadow, "
     "unless the zone's targets ask for it.",
     "A fight in a mass's shadow loses the key's form and separation; the key is tried at four or more directions and two "
     "heights on the greybox (the workflow's PR1).",
     z("key on tested seeds"), ["A34"]),
    ("RG5b", RIG, "A candle has no light of its own, only its flame and bloom; a cluster of five or more may share one small "
     "point light; no candle asks for a shadow map.",
     "PoE2's single crypt candles light their foot at 0.74 of the player's light, its clusters at 2.09 (LT18c); its lamps "
     "set no casts_shadow.",
     None, ["A39"]),
    ("RG5c", RIG, "A glow (a fungus, a rune) has no light by default, only its emissive and bloom; a large patch may take one "
     "soft point light; no glow asks for a shadow map.",
     "PoE2's glows are emissive; on Default the GI takes their emission (10-global-illumination.md §10.5.1).",
     None, ["A44"]),
    ("RG5d", RIG, "An exit's light is a spot_light in the sun's colour, stronger than the zone's opening, with a shape or a "
     "visible cause.",
     "Culverts test: an exit at three times its opening read clear; at the opening's own strength it lost to it (38 against 40).",
     z(M9), ["A46"]),
    ("RG5e", RIG, "A zone runs a warm opening only where its targets give the space above it a warm source.",
     "Sky light through an opening is cool sky or moon (LT18); warm light from above needs a cause the player can believe.",
     J, ["A51"]),
    ("RG5f", RIG, "An opening's pool stays its own half-width clear of every tall blocker.",
     "Culverts test: two grates 0.8 m from a 5 m block lit its top about twelve times the floor.", z(PLACE), ["A55"]),
    ("RG5g", RIG, "A zone may add a light kind where a space needs a source no other kind gives, and a zone's kind names "
     "the kind it descends from.",
     "Culverts round 3 added a window (a wider cone, twice a grate) and candle_mass (a cluster, one small warm light).",
     None, ["A57"]),
    ("RG5h", RIG, "A wall lamp takes PoE2's wall torch's colour and radius, so its foot stands at 2.00 of the player's light.",
     "PoE2's bastille wall torch (walltorch01_light01.ao) at channel 1 (validation/torch_ratio.md §8); Docs/ArtStandards.md "
     "LT18's \"about the player's light\" is the earlier reading, version 1's 1.27.",
     z("foot share"), ["A68"]),
    ("RG5i", RIG, "Nothing on a wall lamp keeps its wall dark: the wall's material does.",
     "Stand-off barely moves the wall: at 0.40, 0.75 and 1.08 m it held 56-73% of the brightest 1%; at PoE2's falloff "
     "the square metre nearest the flame takes 6.09 times the floor at its foot.",
     J, ["A70"]),
    ("RG5j", RIG, "A hooded wall lamp (a spot 35 degrees out, cone 130/160 degrees) is a departure a zone argues only where "
     "its real wall still reads over the band.",
     "PoE2's wall torch is a point light; a hood hides the lamp's cost to the wall instead of fixing the wall's material.",
     J, ["A76"]),
    ("RG5k", RIG, "Every `LightSocket_<kind>` is named by a block's `bone_name`, every block loads, and place.py reports no "
     "pool on a tall blocker and no light on open floor.",
     "A light on no socket or on open floor is a light placed by hand (LT16).", z(PLACE), ["A81"]),
    ("RG7a", RIG, "A block point light's `radius` is its median radius M, its cutoff M√(2Σ|colour|) is its URP range, and a "
     "PoE2 radius goes into a block as it stands.",
     "PoE2's falloff (rendering/08-lights.md); PoE2LightRenderTests reads both falloffs back within 2%; the director's "
     "clip shows Flame Wall's light gone by 1.5 character heights.",
     None, ["A122"]),
    ("LT11a", RIG, "An emissive, its bloom and its light are authored as one set: the lighting spec records the emissive's "
     "HDR value and colour with its light's radius and its pool's hue.",
     "Docs/ArtStandards.md LT11. On the Low bundle an emissive lights nothing without a light; on Default the GI adds its "
     "emission x 20 (10-global-illumination.md §10.5.1).",
     J, ["A127"]),
    ("RG8a", RIG, "An emissive in a kept hue stays low enough to keep its hue.",
     "The checkpoint lamp at 5x (0.12, 0.38, 1.0) read pale cyan, chroma gap 8 against the band's 15; at 1.5x it won by "
     "23 and 18.",
     z(M9), ["A132"]),
    ("RG8b", RIG, "A flame kind's emissive sits at 2.0: with no tone curve a warm emissive over 2 turns yellow.",
     "Round 6 under tonemapping None: flames at 3 and 4 went lemon (Lab hue 94-99 against 84-86).", None, ["A134", "A138"]),
    ("RG8c", RIG, "A fire's scorch is near black and is environment art's material or the effect's, never a darker light.",
     "There are no negative lights in PoE2's blocks (08-lights.md §8.4); dark is made by surfaces.", None, ["A138"]),
    ("RG10a", RIG, "A light's style string moves its strength, never its position, and never enough to change what can be read.",
     "Shipped bounds: a forge pool 24-33 points over 2-4 s (No Rest for the Wicked), a campfire 13.5-16.9 several times a "
     "second (Diablo IV), the frame median under 2 points.",
     z(M13), ["A142"]),
    ("RG10b", RIG, "Nothing strobes or pops on the fixed walk: on a five-second static capture beside a flickering source "
     "the frame mean moves less than the zone's band allows.",
     "Game accessibility guidelines on flashing; the shipped bounds under RG10a.", z(M13), ["A144", "C486"]),
    ("RG11a", RIG, "A light-only object hangs on a feature the generator's result names (a room, a point of group 8, 3 or "
     "10, a sector, the boss, a transition), never on a seed's position.",
     "Zones are generated at runtime and every load lays a new seed; Assets/Tests/Core.Tests/FeatureLightsTests.cs builds this.",
     None, ["A146", "C167", "C280", "C464"]),
    ("RG11b", RIG, "A feature the layout lacks places nothing and is reported, never guessed.",
     "A guessed place is a light placed by hand on one seed (LT16).", None, ["A153"]),
    ("RG11c", RIG, "A checkpoint's light is its object's `Lights` block; a light_objects.json row on its point stands in only "
     "while the object has none.",
     "PoE2's checkpoints carry their own lights (08-lights.md §8.4); every light is an object's block or the player's (LT10).",
     None, ["A156"]),
    ("RG12a", RIG, "Environment art's dressing is judged under one neutral review rig: a white sun at a fixed phi and theta, "
     "one flat neutral cube for both cubes, no fog, the identity grade, `clouds_intensity` 0 and bloom off.",
     "Docs/ArtStandards.md §2 EA16 and EA27 ask for \"basic light\" and don't define it; without an area file Unity's "
     "default sky reflects (Culverts dressed slice round 1: \"a flat rectangle reflecting a cloudy sky\").",
     None, ["A158"]),
    ("RG12b", RIG, "The review rig's cubes are one flat cube at the ambient's 0.108 linear, baked by CubemapBake, with "
     "`env_brightness` 1, `gi_additional_env_light` 0 and `direct_light_env_ratio` 0.",
     "One flat cube gives every material the same ambient; rig measured at 49.8 in key light, 17-18 in shadow on sRGB 128.",
     None, ["A159"]),
    ("RG12c", RIG, "Environment art's value captures name the review rig, a zone's own key never judges dressing, and no "
     "water or iron in them shows a sky or anything brighter than the rig's grey.",
     "With no area file a scene reflects Unity's default sky: the Culverts showcase floor read 8.5 points where its light "
     "gave 4.1.",
     z(M1), ["A163"]),
    ("RG13a", RIG, "A zone's capture set passes the checklist on both bundles with local shadow maps off "
     "(`-perf-local-shadows off`) before a light flagged for a map is counted on.",
     "The pick of four maps a frame may give a flagged light none; a read that needs one is then a gap (LB5a).",
     z("checklist, local maps off"), ["A166"]),
    ("LT10a", RIG, "Few lights ask for a shadow map, and they are chosen for play: a walkable edge or doorway, an arena's key, "
     "a warning's shadow; never decoration.",
     "Docs/ArtStandards.md LT10; Vivian Yen (Ratloop) and Riot's \"VALORANT Shaders and Gameplay Clarity\".",
     J, ["A167"]),
    ("RG14a", RIG, "A flagged light a read depends on stands where no more than three other lights in its view are flagged.",
     "PoE2 picks four maps a frame by type, then score (rendering/09-shadows.md §9.3).", z(GATHER), ["A171"]),
    ("RG17a", RIG, "The zone's own lights are marks and mood, and a stretch may be lit by the player's light alone.",
     "Docs/ArtStandards.md §3, \"The player's light\"; the Black Chambers pool: about 29 points at the feet, a 3-point "
     "ambient by 3.5-4 character heights; Diablo IV calls the player light \"the most significant factor\".",
     J, ["A182"]),
    ("RG18a", RIG, "A zone's area file always writes its clouds section, `clouds_intensity` among it; an underground zone sets "
     "it to 0 or says why.",
     "PoE2's clouds keys (rendering/07-area-settings.md §7.2); a default left unwritten is a look no one chose.",
     None, ["A196", "A199"]),
    ("RG18b", RIG, "The cloud shadow is the zone's term and never breaks a tile's rotation.",
     "It is the area's key's, laid in world terms (LT9).", z(TURNS), ["A196"]),
    ("RG18c", RIG, "Our cloud noise is our own texture, never PoE2's.", "PoE2's assets are never copied (LK3).", None, ["A197"]),
    ("RG18d", RIG, "No light carries a cookie.",
     "PoE2's lights have no cookie key (08-lights.md §8.4); the Culverts grate cookie drew bars that read as a monster's "
     "legs (RD12e).",
     None, ["A198"]),

    # 4 The ladder of light sources
    ("LT18a", LADDER, "A map's main light is the sun, the moon or the player; small flames and lamps are marks; points of "
     "interest are bright themselves.",
     "Docs/ArtStandards.md LT18, George's ruling on eleven PoE2 stills (12 Nov 2026, task cp33).", J, ["A82", "C360"]),
    ("LT18b", LADDER, "A zone's pools are sky light and the player's light; a warm source is a mark, and a warm pool needs a "
     "fire big enough to give one.",
     "Docs/ArtStandards.md LT18; the Culverts test's round 3 made massed candles the zone's warm pool (27 points at the "
     "foot, above the player's), and round 4 took them back to the ladder.",
     J, ["A90"]),
    ("LT18c", LADDER, "Small flames and lamps light their foot at the share of the player's light PoE2's own lamps of their "
     "kind give, read at channel 1 in linear light: a wall torch 2.00, a lantern 1.36, a single floor candle 0.74, a "
     "floor candle cluster 2.09.",
     "Read from PoE2's client: the Culverts test's validation/torch_ratio.md §8 (poe2_torch_ratio.py version 2) and "
     "Docs/Reference/PoE2/client-checks/rjw2-questions-client-check.md. The approximations in Docs/ArtStandards.md LT18 "
     "and the medians of D-716 are version 1's, which gave every light the player's soft core.",
     z("foot share"), ["A85"]),
    ("LT18d", LADDER, "Every block light draws PoE2's falloff, so a block with PoE2's median radius at PoE2's height follows "
     "PoE2's rings.",
     "The URP patch's hunk G; PoE2LightRenderTests reads both falloffs back within 2%.", None, ["A110"]),
    ("LT18e", LADDER, "A kind standing lower than PoE2's (massed candles at 0.3 m against PoE2's 6-17 cm) takes the smallest "
     "radius past which its rings move under 0.3 points, and its spec states the shortfall.",
     "Raising a light from 0.9 to 2.51 m cuts its foot five-fold and widens its pool from 3.6 to 7.2 m: height changes the share.",
     z("foot share"), ["A113"]),
    ("LT18f", LADDER, "Each warm kind's foot stands within two points of its PoE2 share, and its reach is where its pool falls "
     "under a point over the floor round it.",
     "Carried strengths lit their foot at two thirds to four fifths of share; a confirming capture landed two kinds 0.4 "
     "and 0.9 over, and the second reset within 0.3.",
     z("foot share"), ["A118"]),

    # 5 The light budget
    ("LB3a", BUDGET, "The Default bundle adds the GI and the lights whose `usage_frequency` is 1 or 2, and those are given "
     "only to lights no read depends on.",
     "PoE2's `light_quality` gates a light by its usage_frequency (rendering/06-quality-settings.md §6.1); every zone "
     "reads on Low (LT1).",
     None, ["A416"]),
    ("LB4a", BUDGET, "With a juiced pack and every effect firing, every fixed source in view is gathered, tiled or dynamic, "
     "and none falls past 256 or 31.",
     "PoE2's gather keeps 256 tiled and 31 dynamic lights with no cap or priority (08-lights.md §8.5); effects share it.",
     z(GATHER), ["A420"]),
    ("LB5a", BUDGET, "No light is dropped past a list's end, and no light a read depends on is dropped on Low: the gather's "
     "report at every capture point and seed shows no \"past 256\" or \"past 31\", and RD9 and RD11 pass on Low.",
     "A dropped light is a gap in the rig, not a saving.", z(GATHER), ["A422", "A423"]),
    ("LB6a", BUDGET, "A lighting feature that breaks on Low, or a runtime bundle switch that breaks anything, fails "
     "technical art's check.",
     "Every zone reads on Low (LT1), and a player may switch bundles at any time.", z("bundle switch"), ["A431"]),

    # 6 Fog and atmosphere
    ("AT1a", AIR, "Fog never hides a fight area's far side: a ranged monster 8 m up-screen stays readable with fog on.",
     "Docs/ArtStandards.md LT12; level design's C4; Vivian Yen and Adam Alexander on fog behind the play, not on it.",
     z(M5), ["A439", "A441"]),
    ("AT1b", AIR, "Fog narrows the floor-edge gap, fog on against its attachment hidden, by less than the zone's band.",
     "Fog lowers contrast behind characters, never on them (LT12); the floor is one band above its edges (LT3).",
     z(M2), ["A441"]),
    ("AT4a", AIR, "Our fog is a material on the fog attachment's full-screen quad, made from "
     "`WA_ScreenspaceFogEnv_Template`; a zone's values are a Material Variant beside its area file.",
     "PoE2's fog is the area's screen-space draws (rendering/11-fog-and-mist.md §11.1); technical art's fog.md F3.",
     None, ["A452"]),
    ("AT4b", AIR, "Fog is kept thin where lamps hang over the play space by its density and clearing, never by taking "
     "lights out of it.",
     "Culverts: one lamp in a dense haze filled a quarter of the frame orange (the earlier haze system; a lead).",
     J, ["A455"]),
    ("AT4c", AIR, "Fog drifts with the area's wind (`wind_direction_angle`, `wind_intensity`) and the burn map's `WindParams`.",
     "PoE2's fog takes the area's wind (rendering/11-fog-and-mist.md).", None, ["A459"]),
    ("AT8a", AIR, "Mist lies low and stays under gameplay: it may veil the ground, never a telegraph, and the telegraph "
     "stand-in passes M6 under the zone's densest fog.",
     "A warning reads by value and shape (LT7); fog never sits on gameplay (LT12).", z(M6), ["A467", "A468"]),
    ("AT9a", AIR, "Rain is spent sparingly and wets everything, the characters too.",
     "GGG has few raining areas: rain needed \"wet versions of all the monster textures\" (Mark Roberts, ExileCon 2026).",
     J, ["A470"]),
    ("AT10a", AIR, "Fire's push on our fog comes through `WindParams`: it is an effect's look, nothing in a zone's area file.",
     "PoE2's fire pushes its fog through the burn map (rendering/11-fog-and-mist.md).", None, ["A482"]),
    ("AT10b", AIR, "An encounter's darkening is an override of the zone's area file, by region or timed, or a need to "
     "technical art, never a fog change.",
     "A zone's look is its area file, with regions and timed overrides (LT13; rendering/07-area-settings.md §7.3-7.4).",
     J, ["A484"]),

    # 7 Indirect light
    ("GI1a", GI, "The GI only fills shadow with coloured bounce, grounds things and lets bright things light round them; it "
     "is never the key of a space and never what makes a path visible.",
     "Every zone reads with the GI off (LT1): PoE2's GI is a player option, and fan guides tell players to turn it off "
     "for frame rate.",
     J, ["B18"]),
    ("GI2a", GI, "A zone that reads with the GI off has a cube ambient low enough that the surround falls away from the "
     "floor: a dark cube, a low `env_brightness`, and `direct_light_env_ratio` set to keep the surround dark.",
     "With `screenspace_effects` under 2 surfaces take the diffuse cube with material occlusion alone "
     "(rendering/10-global-illumination.md).",
     z(M2), ["B23", "B204"]),
    ("GI3a", GI, "Indirect light comes in layers, each switchable (the cube ambient, then material occlusion, then the "
     "cascades at `screenspace_effects` 2), and the zone reads at every step down.",
     "PoE2's own layers (rendering/10-global-illumination.md); the Low bundle is the step without cascades (LT1).",
     z(M11), ["B29"]),
    ("GI5a", GI, "Every small bright source keeps a real light: a source under about 0.3 m across has a light in its "
     "object's `Lights` block.",
     "Sannikov 2026: \"single pixel lights are still a bit problematic\"; a 2 cm spark adds nothing through the cascades "
     "(step 0.03).",
     None, ["B38"]),
    ("GI8a", GI, "An effect that should pool light on the floor carries its own light on both bundles, and the cascades "
     "don't light that floor a second time.",
     "Effects light walls, not open floor, through the cascades: a flash puts 0.29 of a point on the floor 1 m away.",
     J, ["B49"]),
    ("GI8b", GI, "Under the effect stand-in the floor's values on the two bundles lie within the band of each other "
     "(rig: -0.02 to +0.05).", "The same information on both bundles (RD19a).", z(M11), ["B50"]),
    ("GI8c", GI, "Our GI need not widen an effect's pool; one that visibly does is doing more than PoE2's.",
     "PoE2's effect lights carry the pool (the director's clips); GGG's 2018 PoE1 preview showed the opposite.",
     z(M11), ["B143"]),
    ("GI8d", GI, "A spell's own light gives about 8 points at half to one character height, 3 to 4 at one to one and a "
     "half, and nothing past three.",
     "PoE2's lightning orb in the director's clips; a first reading's distances were about 1.4 times too long.",
     z(M13), ["B144"]),
    ("GI9a", GI, "A bounce lags its source by at most one frame, on and off; a one-frame lag is accepted.",
     "Sannikov, July 2018: an alcove goes from warm orange to near black in 0.4 s as its emitter slides off; the one-frame "
     "lag is the director's call.",
     z(M13), ["B53", "B87"]),
    ("GI15a", GI, "A zone's area file always writes `gi_multiplier`, `thickness_angle` and `gi_env_occlusion`.",
     "PoE2's default `gi_multiplier` is 10, five times its areas' median (rendering/07-area-settings.md).",
     None, ["B75", "B247"]),
    ("GI15b", GI, "A zone uses its kind's median `gi_multiplier`; one that wants more argues it from its own pair.",
     "The kind's median is PoE2's own choice for zones like it.", None, ["B79"]),
    ("GI18a", GI, "On Default the floor's `pixel_step_p95` stays under the line beside a style-string light and its "
     "flickering emissive.", "A flicker the GI amplifies strobes (RG10b). Not yet run: no rig light flickered.",
     z(M13), ["B88"]),
    ("GI19a", GI, "The cubes are the zone's look data, baked by `CubemapBake` from the zone's own image, dark for an "
     "underground zone, never PoE2's pixels.",
     "Docs/Engineering.md (D-532): PoE2's numbers and formats may be copied, its assets never; a zone's look is its area "
     "file (LT13).",
     J, ["B14", "B93"]),
    ("GI20a", GI, "With the GI on, the walkable floor's median moves by no more than 1.0 point either way.",
     "In PoE2 turning the GI off leaves the floor and lifts the unlit surround (the director's stills).", z(M11), ["B134"]),
    ("GI20b", GI, "With the GI on the unlit surround gets darker and the near-black share rises, the floor's without passing "
     "its band, and nothing the GI-off checklist passed fails.",
     "The director's PoE2 pairs: the GI darkens the surround it doesn't reach.", z(M11), ["B136"]),
    ("GI20c", GI, "The unlit surround is the walls the GI-off frame leaves under 10 points, and with the GI on its median "
     "rises by no more than half a point in any view; walls a light reaches are not surround, and their bounce is held "
     "by RD1 and RD9.",
     "Two GI-on captures of one build differed on a wall median by up to 0.41 point; lit walls rose up to 2.0.",
     z(M11), ["B137", "B139"]),
    ("GI20d", GI, "Over a zone's whole capture set the unlit surround falls with the GI on.",
     "The proof rig's pair passed the surround line everywhere; to be read again on the Culverts pair.", z(M11), ["B140"]),
    ("GI24a", GI, "A GI-on capture shows no flat-lit patch beside bounced neighbours.",
     "A patch the cascades miss reads as a hole in the light.", J, ["B109"]),
    ("GIC1", GI, "A light scrolling off each screen edge at the player's run speed (3.9 m/s) keeps the `floor_play` added "
     "p50 within 1.0 point every frame, and `added_largest_step` at most a quarter of the largest added value, or 0.5.",
     "Screen-space GI loses what leaves the screen (Sannikov's clips); the proof walk's exits moved the fight floor 0.36 "
     "at most. The marks are our working numbers, not yet calibrated.",
     z(GICASES), ["B124", "B123"]),
    ("GIC2", GI, "A 2 cm spark's `added_largest_step` is at most 0.5 point and its `pixel_step_p95` at most 1.0 over the GI "
     "off frame's; its bounce may be absent.",
     "Single-pixel lights are a known screen-space GI limit (Sannikov 2026).", z(GICASES), ["B125"]),
    ("GIC3", GI, "On a slow pan with 1-pixel jitter the top 1% (sparkle.py) is at most 2 luma levels over the GI-off "
     "frame's, the added p50 differs by at most 0.5, and a still 30 frames keeps `pixel_step_p95` at most 0.5.",
     "Screen-space GI sparkles under motion (GGG's statements, Sannikov's clips S1-S11).", z(GICASES), ["B126"]),
    ("GIC4", GI, "Beside a pillar and under an arch, `stands_off` and `thumb_stands_off` fall at most 1.0 point, the "
     "`pillar_foot` added p50 is at most +0.5, and `under_arch` stays within 1.0.",
     "Thickness errors open occluders (the proof walk: under the arch 0.33 too open, inside 1.0).", z(GICASES), ["B127"]),
    ("GIC5", GI, "A thin wall's `dark_side` added p50 is at most +0.5 at both turns; darker is allowed.",
     "Thin walls leak in screen-space GI (proof: -0.28, -0.49 turned).", z(GICASES), ["B128"]),
    ("GIC6", GI, "A wall top beside lit floor gets an added p50 of at most +1.0 and p95 at most +2.0.",
     "Wall tops are the camera side's surround; lit, they compete with the floor (LT3).", z(GICASES), ["B129"]),
    ("GIC8", GI, "In a black room with one emissive the `far_floor` p95 is at most 1.0 point and `pixel_step_p95` at most "
     "0.5, with no step contour at `--lift 8`.",
     "Cascade banding shows first in the dark (the proof's black room).", z(GICASES), ["B130"]),
    ("GIC9", GI, "In a fully lit room the GI adds at most +1.0 to the frame's p95, the near-white (over 98) and over-90 "
     "shares rise by at most 0.001, and the floor's p50 stays within 1.0.",
     "The GI must not wash a lit room (RD15a's headroom).", z(GICASES), ["B131"]),
    ("GIC10", GI, "A 0.2 s flash (six frames at 30/s) rises and falls with at most one frame's lag each and leaves a residue "
     "of at most 0.25 point; a bounce under half a point passes; a torch's centroid lags at most one frame, residue 0.25.",
     "GI9a's one-frame lag, measured; PoE2's strikes rise in 1-4 frames and are over in 200 ms.", z(GICASES), ["B132"]),

    # 8 Grade and post
    ("PM26a", GRADE, "The look is made by the lights; the grade is a small last step, two 16-cubed lookups.",
     "Docs/ArtStandards.md LT13; PoE2's post chain (rendering/12-post.md).", J, ["B235"]),
    ("GR2a", GRADE, "A zone with one look leaves the region fragment out and its world area names its row; each row is a "
     "line of `environments.json`, matched by id.",
     "PoE2's environments table (rendering/07-area-settings.md §7.3).", None, ["B377"]),
    ("GR2b", GRADE, "The lighting spec's §6 lists every area file, what reaches it, the line or tag that lays it and its "
     "blend, so that no two zones share a file by accident.",
     "A zone's look is its area file (LT13); a shared file changes two zones at once.", None, ["B379"]),
    ("GR3a", GRADE, "Walking the stand-in across a region's edge completes the blend over `blend_tiles` as the figure crosses.",
     "PoE2's region blend (rendering/07-area-settings.md §7.4); EnvironmentSettingsTests builds it. That `EnvMargin` is "
     "`blend_tiles` is our deduction from the two layouts matching.",
     None, ["B383"]),
    ("GR4a", GRADE, "The area file's `camera.exposure` is written in the lighting spec's §6, and nothing adapts exposure at runtime.",
     "Exposure is fixed per area (LT13); PoE2 has no auto exposure (rendering/12-post.md §12.9).", None, ["B387"]),
    ("GR5a", GRADE, "A zone's spec never names a tone curve; a proposal for one carries torch-lit and effect captures with "
     "and without it and the grade, with M1 and M4.",
     "Tonemapping is None (George, 17 Nov 2026, D-689); a rig tuned under Neutral to median 8 read 0.8 under ACES, and "
     "Diablo IV's curve pushes orange glow toward red on purpose.",
     J, ["B397"]),
    ("GR7a", GRADE, "A zone keeps PoE2's bloom defaults; one that sets the cutoff or radius argues it in its spec.",
     "PoE2's areas mostly keep them (rendering/12-post.md).", None, ["B409"]),
    ("GR7b", GRADE, "On a fight capture the share over 90 is inside the band, and M5 beside the effect stand-in passes.",
     "Bloom spends the headroom effects need (RD15a).", z(M4), ["B411"]),
    ("GR8a", GRADE, "Our grading lookups are our own 16-cubed textures, named in the area file and resolved by "
     "`AreaFileImporter`; an empty name binds identity.",
     "PoE2's lookups are assets (LK3); its area files name theirs (rendering/12-post.md).", None, ["B419"]),
    ("GR9a", GRADE, "The vignette is PoE2's and fixed; a zone adds no grain, chromatic aberration or lens effect of its own, "
     "and URP's Vignette no longer draws.",
     "PoE2's post chain (rendering/12-post.md; its radial blur splits colour only when `blur_params`.xy is over 0.001); "
     "RenderOptionsSetupTests asserts no URP Vignette in the fallback profile.",
     None, ["B422"]),
    ("GR11a", GRADE, "A brightness calibration screen and HDR output come later, with the game's UI.",
     "Docs/PARKING_LOT.md (\"A brightness calibration screen and HDR output\").", J, ["B350", "B430"]),
    ("GR11b", GRADE, "The checklist's steps 1 and 4 run again at the dimmest display setting the captures are judged at.",
     "Until a calibration screen exists (GR11a) a player's display may be dimmer than the review's.",
     z("dimmest display"), ["C487"]),

    # 9 Measuring and review
    ("LT15a", MEASURE, "How dark a zone is, is George's call: every value band is an uncalibrated starting value, measured "
     "from his four \"right darkness\" PoE2 stills (the tomb, the Black Chambers, Clearfell by night, the Ziggurat by day) "
     "and widened a little, until his pick of a value plan confirms or moves it.",
     "Docs/ArtStandards.md LT15 and §3's header; the widening is our own judgment, not tested.",
     J, ["B262", "B300", "C42", "C354", "C394", "C448"]),
    ("ME1", MEASURE, "The yardstick for a figure's size is PoE2's hero, never ours: today's hero model is temporary, and "
     "heroes are to be about PoE2's size.",
     "The hero in the director's capture is 184 units (178-189); a 1.84 m figure is 11.35% of screen height at the game "
     "camera, as the capture's 11.3%.",
     J, ["B271"]),
    ("ME2", MEASURE, "For a view that is nearly all floor, the interior frame median's band reaches 8 points, not 6.",
     "A floor view's median is the floor's, not the frame's (the director's interiors).", z(M1), ["B303"]),
    ("ME3", MEASURE, "The floor stands above its edge by its kind's band, interior 6 points or more, night 1.5 or more, day "
     "20 or more in sun, arena 5 or more, and Docs/ArtStandards.md EA3's 10% holds as well.",
     "The director's interior targets: floor 9.5 and 16.2 points over edges of 1.6 and 2.9; PoE2's Act 5 floors stand "
     "13-22 points above their edges in ten of twelve frames.",
     z(M2), ["B309", "C450"]),
    ("ME4", MEASURE, "With a large effect in an arena the frame's p99 is 83-85, with under 1% over 90.",
     "PoE2's boss stills: effects 75-98 at the bright end on an arena floor of 23-40.", z(M4), ["B318"]),
    ("ME5", MEASURE, "The floor bands describe the floor away from the player: the player's base light is assumed on top, "
     "and its pool is measured apart.",
     "Every dark zone is lit against the player's own light (ArtStandards §3, \"The player's light\").", z(M1), ["B324"]),
    ("ME6", MEASURE, "Floor rows are read on the play floor, the `floor_play` layer 2.5 to 6.5 m from the player and clear "
     "of its pool; a whole-floor mask reads lower.",
     "A whole-floor mask read 6.1-7.8 against the play floor's 7.7-9.2; the old camera's masks read 3-5 points low.",
     z(M1), ["B328"]),
    ("ME7", MEASURE, "A scene with no area file takes PoE2's defaults: no grade, default exposure and bloom, and black cubes.",
     "Without one Unity's default sky reflects: the Culverts showcase floor read 8.5 points where its light gave 4.1.",
     None, ["B342"]),
    ("ME8", MEASURE, "The interior starting bands are a frame median of 3.5-6.0 points and a floor median of 8.0-18.0.",
     "The director's dark target stills have frame medians of 4-5 points; interior floors 9.5 and 16.2.", z(M1), ["C449"]),
    ("ME9", MEASURE, "The interior starting bands keep at most 5% of the floor near black and at most 1% of the frame over 90.",
     "The target stills: at most 4% of the floor near black; with no effect nothing near 90.", z(M3), ["C451"]),
    ("LH7", MEASURE, "Level design's walk and occlusion check re-runs unchanged on the lit scene: lighting adds no collider "
     "and no camera-side mass.",
     "Lighting's work is data on the layout (LT16); the walk is level design's.", z("level design's walk check"), ["C164"]),
    ("PM14a", MEASURE, "World-space \"sparse\" radiance cascades are not a candidate inside our budget.",
     "They are not in PoE2: about 5 ms a frame with hardware ray tracing in Sannikov's research renderer (2026).",
     J, ["B208"]),
    ("PM27a", MEASURE, "The game camera's yaw is 45 degrees unless an area turns it with `camera.z_rotation`.",
     "PoE2's camera (Docs/Reference/PoE2/rendering.md); every capture is judged at it.", None, ["B238"]),
]

# Rules for other roles' areas: proposed, in force when this task lands.  (area, text, why, rows)
PROPOSALS = [
    ("zones", "Tall masses stand north and east of a play space, and its camera side is low.",
     "The camera looks north-east (yaw 45°); a mass on the camera side hides the fight, and a key from the far side rims "
     "characters with shadows falling toward the camera (lighting's RG3, level design's N9).",
     ["A23", "C172"]),
    ("rendering", "Every rendering switch reads the option it means, never a bundle's name.",
     "Docs/Studio/tech/rendering_design/03-device-options-post.md retires RenderTier for each caller reading its option "
     "(technical art's quality-tiers ruling G1).",
     ["B9"]),
    ("rendering", "The GI is held to 3.0 ms, with 2.0 as its target, at the recommended GPU.",
     "Measured +0.37 to +0.47 ms on an RTX 5070 Ti, 1.10 to 1.42 at the recommended GPU; the line was technical art's "
     "budgets.md, which no game page holds.",
     ["B16"]),
    ("rendering", "URP's local shadow atlas of size S holds the three local maps beside the sun's "
     "(`shadow_atlas_scale` 1, `shadow_maps_dropped` 0).",
     "PoE2 picks four maps a frame (rendering/09-shadows.md §9.3); a dropped map is a light a read may depend on.",
     ["C231"]),
    ("rendering", "The project moves to Unity 6.7 when it ships final, never on the beta, and the move re-applies the URP patch.",
     "George's call, recorded in the lighting skill's toolbox (TB16); the patch is what draws PoE2's frame on URP.",
     ["C275"]),
]

# Rule rows whose game page already says it (or wins): the skill points there. Rows marked "same" not named here point at
# the page their sort row names. (target, rows)
POINTERS = [
    ("Docs/ArtStandards.md §2 EA3 (environment art's; filed: lit walls and lit edges against EA3)", ["A75", "A217"]),
    ("Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json",
     ["A120", "A319", "B46", "A398"]),
    ("Docs/ArtStandards.md LT10 and \"A zone's lights keep their shadows on Low\"; rendering/09-shadows.md §9.3; filed: perf_budgets.json",
     ["A393"]),
    ("Tools/perf/perf_budgets.json (technical art's; filed)", ["A401"]),
    ("rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; RoomBounce and BounceLights retired); filed: Docs/Project.md",
     ["B13", "B30", "B43", "B180"]),
    ("rendering_design/03-device-options-post.md (RenderOptionsSetupTests: no TAA) and rendering_differences.md (SMAA ULTRA); filed: Docs/Project.md",
     ["B116", "B216"]),
    ("Docs/ArtStandards.md LT10, LT16 and LT13; filed: Docs/Project.md", ["B162", "B164", "B362"]),
    ("Docs/ArtStandards.md LT1; filed: Docs/Project.md", ["B200"]),
    ("rendering_design/01-frame.md (TheCameraTakesTheAreaPlanes: an area's planes set the camera)", ["B268", "C444"]),
    ("Docs/ArtStandards.md §3, \"None\" (D-689)", ["B388"]),
    ("Docs/Reference/PoE2/rendering/08-lights.md §8.5 and Docs/ArtStandards.md LT10 (256 tiled plus 31 dynamic); filed", ["C213"]),
    ("Docs/Reference/PoE2/rendering/09-shadows.md §9.5 (a spot's near plane 0.1 x range); filed", ["C228"]),
    ("rendering_design/01-frame.md (URP's SSR retired in D1); filed: rendering-ledger R-567", ["C250"]),
    ("Docs/ArtStandards.md LT6", ["C336"]),
]
