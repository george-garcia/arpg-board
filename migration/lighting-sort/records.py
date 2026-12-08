"""Lighting's game rules from the sort (A.md, B.md, C.md), as rule records: task t-b3t7.

Every rule row of the sort ends as a record (RECORDS, PROPOSALS) or a pointer to a game page that already says all of it
(POINTERS, or HELD: the row's own page, read and found to hold all of it). A row is named by its file
and its place among that file's table rows, an escaped pipe inside a cell kept in its cell: A9 is the ninth table row of
A.md. `python3 migration/lighting-sort/disposition.py` reconciles them against the sort's counts.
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
     "Docs/Engineering.md (D-532) and Docs/Reference/PoE2Sources.md: assets never ship.", J, ["B154", "B159", "C386"]),
    ("LK4", LOOK, "Other games' frames are study material: the director's PoE2 stills may go to the image model as style "
     "reference, a video frame only when no still shows the thing, and a page marked all rights reserved or NoAI "
     "(Schneidereit's, Marra's) goes to neither the game nor an image model.",
     "Docs/Direction.md, standing rules: screenshots of other games may be quality and style reference, never "
     "copyrighted assets; the two artists' pages carry NoAI.",
     J, ["C65", "C294", "C392", "C417"]),
    ("LK5", LOOK, "The Waterlogged Culverts start from PoE2's Cisterns and the tomb: no torch-lined walls, grate pools by "
     "day or moon, a cool key through an opening, a beacon at the way on, rare warm practicals.",
     "The Culverts' light test names the Cisterns as its model (Docs/Act 1 scenes/waterlogged culverts/30_light_test/"
     "targets.md); the Cisterns have no torch in the director's footage.",
     J, ["C103", "C129"]),
    ("LK6", LOOK, "A zone's story comes from its own brief alone (Docs/Act 1 scenes/<zone>/00_brief.md): no other zone's "
     "brief answers for it, and Story.md, Act1.md and Act1Zones.md are retired, never an input.",
     "The briefs are where George's story for each zone is written (ArtStandards §2 EA2 asks him what is missing); the "
     "older story files are superseded by them.",
     J, ["C280", "C393"]),
    ("LK7", LOOK, "The game's older lighting is not a model: AreaMood and CandleFlames are showcase code, LightBudget, "
     "RoomBounce and BounceLights are gone, HazePresets is inert, and none of their values is copied.",
     "Docs/Studio/tech/rendering_design/04-area-lights-shadows.md retires them for PoE2's own systems.", J, ["C384"]),
    ("LK8", LOOK, "The earlier extract of PoE2 build 0.5.5.8 is no longer a source: a reading on it stands only while its "
     "file is unchanged in the client, and its art/ folder is mostly not PoE2's.",
     "Docs/Reference/PoE2Sources.md (D-805).", J, ["C391"]),

    # 2 Readability
    ("LT2a", READ, "Light ranks by threat: a dodgeable telegraph first, then damage in progress, then characters, the way "
     "on and loot; light that serves no play loses to all of them.",
     "Docs/ArtStandards.md LT2; Riot's \"Clarity in League\" and VFX guide; in the director's PoE2 stills a boss's "
     "effects hold 91-99% of the brightest 1%.",
     J, ["A212", "A204"]),
    ("RD1a", READ, "Decoration holds at most half of the frame's brightest 1% (uncalibrated start).",
     "Idle Diablo IV stills give decor the brightest 1% in eight of eight, the failure LT2 forbids; in PoE2's fights the "
     "effects own it (the director's stills).",
     z(M7), ["C456", "A210"]),
    ("RD4a", READ, "Darkness comes from falloff and occlusion beside the play space, never from a dim floor or dark materials.",
     "Docs/ArtStandards.md §2 EA3 (\"darkness from light, not dark paint\"); the target stills put 13-27% of a dark frame "
     "under 2 points and only 0-4% of the floor (Adam Alexander's method).",
     J, ["A223"]),
    ("RD4b", READ, "The floor's near-black share (pixels under 2 points) stays inside the zone's band; the uncalibrated "
     "start is at most 5%.",
     "The director's target stills: 0-4% of the floor near black while 13-27% of the frame is; the floor's darkest "
     "twentieth sits above 2 points.",
     z(M3), ["A225", "C161"]),
    ("RD5a", READ, "A pool never makes walkable ground read as blocked, or the reverse: no hard shadow edge crosses a walk core.",
     "Value is the walkability signal (GGG's Blake and Fabian); a shadow edge across a walk core reads as a drop.",
     z(M8), ["A227"]),
    ("RD5b", READ, "In the two-value view each walk space is one connected lit region, its edges at the walk rectangles' edges.",
     "Culverts slice: three shapes on one fight floor, and both blind judges read it as broken; round 3's third grate made "
     "one band and each fight floor one shape.",
     z(M8), ["A228"]),
    ("RD5c", READ, "A fight floor lit as islands fails even when its numbers pass: a fight area's pools join across its walk core.",
     "The Culverts light test found islands of light read as broken floor, with its rows passing.", J, ["A229", "C133"]),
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
     J, ["A241", "C19", "C334"]),
    ("RD7a", READ, "Every light in a zone's `Lights` blocks and light_objects.json names its visible source in the lighting spec.",
     "LT4's visible sources can only be checked against a list.", None, ["A243", "B405"]),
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
     z(M9), ["A258", "B317", "A251"]),
    ("RD9d", READ, "An exit has more light than a fight's pool, and a shape: a visible opening or a stair head.",
     "Culverts round 2: an exit at three times its opening read 16-19 clear but \"a soft pale blob\"; round 3's stair well "
     "gave it a shape.",
     z(M9), ["A260"]),
    ("RD10a", READ, "Every lit cue in the level spec has its light, a block or a light-only object, and no other non-combat "
     "light in its screen measures brighter: level design places the cue, lighting builds it and never outshines it.",
     "Docs/ArtStandards.md LT5 (the way on is the brightest thing that isn't combat); level design's N6.",
     z(M9), ["A266", "C21", "C373"]),
    ("RD11a", READ, "The game draws no character silhouettes through walls: a character behind a wall is hidden, and the "
     "hover outline is PoE2's.",
     "PoE2 has none; technical art's occlusion rules O4 and O5 (Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md).",
     None, ["A272"]),
    ("RD11b", READ, "The player stand-in stands off the ground in every fight area by at least 20 points, 13 on the 320-pixel "
     "thumbnail; any other figure stand-in by 15 (uncalibrated).",
     "All four target stills put the player 25-31 points off the ground round them, 17-24 on a thumbnail.",
     z(M5), ["A277", "C454", "B314", "C156"]),
    ("RD12a", READ, "The player reads in the zone's deepest walkable shadow; where light reaches them, monsters read at a fight "
     "area's far edge and in fog, and a ranged monster 8 m up-screen.",
     "Level design's C4; LT6 holds a monster to it only where light reaches it.", z(M14), ["A278", "C22"]),
    ("LT6a", READ, "A monster's own dim effect or glow is its identity, character art's and effects', never a light from "
     "lighting, and no zone is brightened so that far monsters read.",
     "Docs/ArtStandards.md LT6 (George, 11 Nov 2026).", J, ["A281", "C23"]),
    ("LT6b", READ, "A monster inside the player's light reads as well as PoE2's do in the director's stills, a darker shape "
     "with a hard cast shadow on a lit floor; outside the light it may be dark.",
     "Docs/ArtStandards.md LT6; the director's PoE2 stills: inside the player's light a monster box's dark end 2 against "
     "the floor's 11.5; unlit monsters 4.5-16 points off their ground.",
     J, ["A284", "C152"]),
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
     J, ["A286", "B290", "C157"]),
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
     z(M6), ["A381", "C455", "B316"]),
    ("RD14d", READ, "A telegraph stands off its ground by at least 15 points, and its mark differs from the ground by ΔE 20 "
     "or more in normal vision and 12 or more under each simulated colour-vision deficiency (uncalibrated).",
     "The starting values are the lowest any PoE2 warning measured (the 2023 demo, 35 boxes: 14-69 over ground, ΔE 13-56 "
     "in greyscale).",
     z(M6), ["C455", "B316"]),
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
     z(M5), ["A317", "C145"]),
    ("RD17a", READ, "A small thing on dark ground that matters (an item, a lever, a body) gets its own help, an item light, "
     "an emissive or a beam, never a brighter zone.",
     "Diablo II: Resurrected lights items with their own two-light rig (Todisco, GDC 2022); Diablo IV's interactables "
     "are emissive.",
     z(M5), ["A320", "C147"]),
    ("RD18a", READ, "On wet captures with a fight running no brightest-1% highlight lies within two character heights of a "
     "character, a telegraph or a beacon, and none outranks the effect.",
     "Diablo IV's water fix took the share above 70% value from about 3% to 0.3% (Aikman, GDC 2024); wet-mud highlights "
     "hold most of PoE2's Riverbank's brightest 1%.",
     z(M7), ["A328", "A322"]),
    ("RD19a", READ, "The Low and Default bundles carry the same information: Low may look plainer, never hide or show a "
     "monster, telegraph, item or exit that Default doesn't; every M5, M6 and M9 row passes on both or fails on both, and a "
     "pass on one with the other more than a point away fails.",
     "D2R: a player \"never gets more or less information by toggling the graphics\"; Culverts round 3 had one monster "
     "row differ, traced to one bundle's shadow map.",
     z(M11), ["A332", "A330", "C24"]),
    ("RD19b", READ, "A pair's tolerance is one point: closer than that is \"at the line\", listed and not failed.",
     "Two bundles' frames of an unchanged row differed by up to a point; they differ in upscaler (NIS at full size on "
     "Default, FSR 3 at 1/1.7 on Low).",
     z(M11), ["B296", "C162"]),
    ("LT8a", READ, "A lit zone is judged in play, in greyscale, at the game camera, with a fight running, never from a "
     "beauty shot or an empty room.",
     "Docs/ArtStandards.md LT8; GGG's Sunken City read well in screenshots and failed in play.", J, ["A209", "A341"]),
    ("LT8b", READ, "What a capture set can't show is NOT ASSESSED, never a pass; the moving check is owed on the first "
     "dressed zone.",
     "Docs/ArtStandards.md LT8 and LT17: a line that could not be measured is never counted as met.", J, ["A375"]),
    ("LT5a", READ, "Hues are kept for telegraphs, blood, loot and beacons, and a zone's palette leaves them free.",
     "Docs/ArtStandards.md §2 EA3 (saturated red only for blood and telegraphs) and LT5 (one hue for beacons).",
     J, ["C501"]),

    # 3 The rig
    ("RG1a", RIG, "No object's `Lights` block carries a `directional_limited` light, so the area's `directional_light` "
     "stays the zone's only key.",
     "Ours draws one as PoE2 does, a directional light cut to its volume and picked first for a shadow map "
     "(Docs/Studio/tech/rendering_differences.md 4-D10; 08-lights.md §8.1): on a prop it would turn with its tile (LT9) "
     "and take a map ahead of the zone's own (LT10).",
     None, ["A9"]),
    ("RG1b", RIG, "A zone's area file has one `directional_light` section, and no tile prefab holds a directional light.",
     "Docs/ArtStandards.md LT9 keeps one key per zone and its direction off tiles, and writes no check of it; a light on "
     "a tile turns and mirrors with it.",
     None, ["A10", "A7"]),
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
     z("foot share"), ["A68", "A69"]),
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
     J, ["A127", "A131"]),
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
     "Game accessibility guidelines on flashing; the shipped bounds under RG10a.", z(M13), ["A144", "C488"]),
    ("RG11a", RIG, "A light-only object hangs on a feature the generator's result names (a room, a point of group 8, 3 or "
     "10, a sector, the boss, a transition), never on a seed's position.",
     "Zones are generated at runtime and every load lays a new seed; Assets/Tests/Core.Tests/FeatureLightsTests.cs builds this.",
     None, ["A146", "C168", "C282", "C466", "A1", "A145"]),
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
     z("checklist, local maps off"), ["A166", "A164"]),
    ("LT10a", RIG, "Few lights ask for a shadow map, and they are chosen for play: a walkable edge or doorway, an arena's key, "
     "a warning's shadow; never decoration.",
     "Docs/ArtStandards.md LT10; Vivian Yen (Ratloop) and Riot's \"VALORANT Shaders and Gameplay Clarity\".",
     J, ["A167", "A174", "A45"]),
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
    ("RG18c", RIG, "Our cloud noise is our own texture, never PoE2's.", "PoE2's assets are never copied (LK3).", None, ["A197", "C220"]),
    ("RG18d", RIG, "No light carries a cookie.",
     "PoE2's lights have no cookie key (08-lights.md §8.4); the Culverts grate cookie drew bars that read as a monster's "
     "legs (RD12e).",
     None, ["A198"]),

    # 4 The ladder of light sources
    ("LT18a", LADDER, "A map's main light is the sun, the moon or the player; small flames and lamps are marks; points of "
     "interest are bright themselves.",
     "Docs/ArtStandards.md LT18, George's ruling on eleven PoE2 stills (12 Nov 2026, task cp33).", J, ["A82", "C362", "A87", "A88"]),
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
     z("foot share"), ["A85", "B253"]),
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
     "A dropped light is a gap in the rig, not a saving.", z(GATHER), ["A422", "A423", "C166"]),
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
    ("GI9a", GI, "The GI responds in the same frame, with nothing smoothing it over frames: a bounce lags its source by at "
     "most one frame, on and off, and a one-frame lag is accepted.",
     "Sannikov, July 2018: an alcove goes from warm orange to near black in 0.4 s as its emitter slides off; the one-frame "
     "lag is the director's call; PoE2's GI has no memory (10-global-illumination.md §10.4).",
     z(M13), ["B53", "B87", "B111"]),
    ("GI15a", GI, "A zone's area file always writes `gi_multiplier`, `thickness_angle` and `gi_env_occlusion`.",
     "PoE2's default `gi_multiplier` is 10, five times its areas' median (rendering/07-area-settings.md).",
     None, ["B75", "B247", "B148"]),
    ("GI15b", GI, "A zone uses its kind's median `gi_multiplier`; one that wants more argues it from its own pair.",
     "The kind's median is PoE2's own choice for zones like it.", None, ["B79"]),
    ("GI18a", GI, "On Default the floor's `pixel_step_p95` stays under the line beside a style-string light and its "
     "flickering emissive.", "A flicker the GI amplifies strobes (RG10b). Not yet run: no rig light flickered.",
     z(M13), ["B88"]),
    ("GI19a", GI, "The cubes are the zone's look data, baked by `CubemapBake` from the zone's own image, dark for an "
     "underground zone, never PoE2's pixels.",
     "Docs/Engineering.md (D-532): PoE2's numbers and formats may be copied, its assets never; a zone's look is its area "
     "file (LT13).",
     J, ["B14", "B93", "C245"]),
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
     "PoE2's environments table (rendering/07-area-settings.md §7.3).", None, ["B378"]),
    ("GR2b", GRADE, "The lighting spec's §6 lists every area file, what reaches it, the line or tag that lays it and its "
     "blend, so that no two zones share a file by accident.",
     "A zone's look is its area file (LT13); a shared file changes two zones at once.", None, ["B380"]),
    ("GR3a", GRADE, "Walking the stand-in across a region's edge completes the blend over `blend_tiles` as the figure crosses.",
     "PoE2's region blend (rendering/07-area-settings.md §7.4); EnvironmentSettingsTests builds it. That `EnvMargin` is "
     "`blend_tiles` is our deduction from the two layouts matching.",
     None, ["B384"]),
    ("GR3b", GRADE, "Areas blend by where the player stands, never by where the camera looks.",
     "PoE2 weighs the player's place (Docs/Reference/PoE2/rendering/07-area-settings.md); Docs/ArtStandards.md names no "
     "point the blend is taken at.",
     None, ["B381"]),
    ("GR4a", GRADE, "The area file's `camera.exposure` is written in the lighting spec's §6, and nothing adapts exposure at runtime.",
     "Exposure is fixed per area (LT13); PoE2 has no auto exposure (rendering/12-post.md §12.9).", None, ["B388"]),
    ("GR5a", GRADE, "A zone's spec never names a tone curve; a proposal for one carries torch-lit and effect captures with "
     "and without it and the grade, with M1 and M4.",
     "Tonemapping is None (George, 17 Nov 2026, D-689); a rig tuned under Neutral to median 8 read 0.8 under ACES, and "
     "Diablo IV's curve pushes orange glow toward red on purpose.",
     J, ["B398"]),
    ("GR7a", GRADE, "A zone keeps PoE2's bloom defaults; one that sets the cutoff or radius argues it in its spec.",
     "PoE2's areas mostly keep them (rendering/12-post.md).", None, ["B410"]),
    ("GR7b", GRADE, "On a fight capture the share over 90 is inside the band, and M5 beside the effect stand-in passes.",
     "Bloom spends the headroom effects need (RD15a).", z(M4), ["B412", "B409"]),
    ("GR8a", GRADE, "Our grading lookups are our own 16-cubed textures, named in the area file and resolved by "
     "`AreaFileImporter`; an empty name binds identity.",
     "PoE2's lookups are assets (LK3); its area files name theirs (rendering/12-post.md).", None, ["B420"]),
    ("GR9a", GRADE, "The vignette is PoE2's and fixed; a zone adds no grain, chromatic aberration or lens effect of its own, "
     "and URP's Vignette no longer draws.",
     "PoE2's post chain (rendering/12-post.md; its radial blur splits colour only when `blur_params`.xy is over 0.001); "
     "RenderOptionsSetupTests asserts no URP Vignette in the fallback profile.",
     None, ["B423", "B365"]),
    ("GR11a", GRADE, "A brightness calibration screen and HDR output come later, with the game's UI.",
     "Docs/PARKING_LOT.md (\"A brightness calibration screen and HDR output\").", J, ["B350", "B431"]),
    ("GR11b", GRADE, "The checklist's steps 1 and 4 run again at the dimmest display setting the captures are judged at.",
     "Until a calibration screen exists (GR11a) a player's display may be dimmer than the review's.",
     z("dimmest display"), ["C489"]),

    # 9 Measuring and review
    ("LT15a", MEASURE, "How dark a zone is, is George's call: every value band is an uncalibrated starting value, measured "
     "from his four \"right darkness\" PoE2 stills (the tomb, the Black Chambers, Clearfell by night, the Ziggurat by day) "
     "and widened a little, until his pick of a value plan confirms or moves it.",
     "Docs/ArtStandards.md LT15 and §3's header; the widening is our own judgment, not tested.",
     J, ["B262", "B300", "C43", "C356", "C396", "C450"]),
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
     z(M2), ["B309", "C452", "A220", "C161"]),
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
    # The value bands by kind of zone (metrics.md §2). The Culverts light test's targets carry the interior column only.
    ("ME8", MEASURE, "A frame's median starts in the band 3.5-6 points for an interior, 3.5-6 for a night exterior, 17-26 by "
     "day and 7-10 for a boss arena.",
     "The director's stills: frame p50 tomb 4.0, Black Chambers 5.0, Clearfell by night 4.4 (4.2-5.1), the Ziggurat by day "
     "20.5, Doryani's arena 7.8-9.6, each widened a little (LT15a).", z(M1), ["B305", "C451"]),
    ("ME10", MEASURE, "A frame's spread, p95 minus p50, starts in the band 14-21 points for an interior, 10-15 at night, "
     "30-45 by day and 12-17 in an arena.",
     "The director's four stills and the arena still, widened a little (LT15a); the interiors' 17-18 with 8-10 pools on "
     "screen (RD6a).", z(M1), ["B306"]),
    ("ME11", MEASURE, "With no effect a frame's p99 stays under 40 points in an interior, under 30 at night (36 with a "
     "waypoint), under 80 by day and under 40 in an arena.",
     "Dark target stills top out at 27-36 (p99) with no effect (RD15a); the night still's waypoint lifts it to 36.",
     z(M1), ["B307"]),
    ("ME12", MEASURE, "The play floor's median starts in the band 8-18 points for an interior, 5.5-9 at night, 30-50 in sun "
     "and 8-12 in shade by day, and 13-23 in an arena.",
     "The director's stills: a torch-lit hall's floor 10-16 points, a night clearing's 6-8, interior target floors 9.5 and "
     "16.2; the first calibration's play floor on Low 9.1 (8.0-11.2).", z(M1), ["B308", "C451"]),
    ("ME9", MEASURE, "The floor's near-black share (under 2 points) starts at most 5% for an interior, 5% at night, none by "
     "day and 1% in an arena.",
     "The target stills: at most 4% of the floor near black; the first calibration's 4% on Low.", z(M3), ["B310", "C453"]),
    ("ME13", MEASURE, "The frame's near-black share starts in the band 12-30% for an interior, 5-20% at night, under 5% by "
     "day and under 2% in an arena.",
     "The target stills put 13-27% of a dark frame under 2 points (RD4a); the first calibration's 20%.", z(M3), ["B311", "A221"]),
    ("ME14", MEASURE, "A frame's lowest value is 0 in every kind, and its p5 starts in the band 0.4-1.1 points for an "
     "interior, 1.1-1.5 at night, about 2.7 by day and 3.7-4.4 in an arena.",
     "The director's dark PoE2 stills measure 0.0 lowest and p5 between 0.4 and 1.5 points; the planned black is LT14's.",
     z(M3), ["B312"]),
    ("ME15", MEASURE, "The floor's chroma and hue start at about 5 and cool 240-290 degrees for an interior, about 5 and 275 "
     "at night, about 17 and warm 100 by day, and about 6 and 230-255 in an arena.",
     "The director's stills: floors nearly grey and cool, candles warm (hue about 65), a waypoint the most saturated "
     "(chroma about 30 against the floor's 5).", z(M1), ["B313"]),
    ("ME16", MEASURE, "With no effect at most 1% of an interior frame is over 90 points.",
     "The target stills: with no effect nothing near 90; a boss's largest effect takes the p99 to 83-85 (ME4).", z(M4), ["C453"]),
    ("LH7", MEASURE, "Level design's walk and occlusion check re-runs unchanged on the lit scene: lighting adds no collider "
     "and no camera-side mass.",
     "Lighting's work is data on the layout (LT16); the walk is level design's.", z("level design's walk check"), ["C165"]),
    ("PM14a", MEASURE, "World-space \"sparse\" radiance cascades are not a candidate inside our budget.",
     "They are not in PoE2: about 5 ms a frame with hardware ray tracing in Sannikov's research renderer (2026).",
     J, ["B208"]),
    ("PM27a", MEASURE, "The game camera's yaw is 45 degrees unless an area turns it with `camera.z_rotation`.",
     "PoE2's camera (Docs/Reference/PoE2/rendering.md); every capture is judged at it.", None, ["B238"]),

    # Rows a game page held only in part: the rest of each is kept here (review round 1 of t-b3t7, f-wks3)
    ("LK9", LOOK, "A zone may take a PoE2 area's setting numbers as content: our area file is in PoE2's keys and units, so "
     "a copied value goes in as it stands and is checked on a capture.",
     "LK3 lets PoE2's numbers be copied; Docs/ArtStandards.md LT13 and LT16 make the area file the zone's look; PoE2's "
     "keys and units are technical art's lighting-support.md L9, which is no game page.", None, ["B158"]),
    ("RD3a", READ, "A lit edge (lava, a fog bank, lit mist) may stand above the floor only as a planned exception written in "
     "the zone's targets; solid surround stays below the floor by the zone's band.",
     "Docs/ArtStandards.md §2 EA3 holds the floor 10% over its edges and names no lit edge; a glowing edge reads as hazard "
     "or sky, not as walk, and counted as surround it would fail a floor that reads. EA3's measure is proposed to be taken "
     "on solid surround (environment's area, beside this record).", J, ["A217"]),
    ("RD9e", READ, "Exits, objectives and checkpoints carry a light, and route lights lead along the main route, never down "
     "a branch.",
     "Docs/ArtStandards.md LT5 makes the way on the brightest thing that isn't combat; a light down a branch draws the "
     "player off the route.", None, ["A252"]),
    ("RD14e", READ, "A telegraph's M6 is measured on the zone's darkest, lightest and wettest floor, in normal vision, "
     "greyscale, protan, deutan and tritan; a view not measured fails, and a lingering hazard is measured in normal vision "
     "only.",
     "Docs/ArtStandards.md LT7: a warning reads by value and shape, in greyscale and under colour-vision deficiency; a "
     "lingering hazard may read by colour (RD14b).", z(M6), ["A301", "C160"]),
    ("RG2c", RIG, "A tilted shaft of light is the zone's: a light-only object placed after layout, its direction in world "
     "terms beside the sun's, never on a tile.",
     "Docs/ArtStandards.md LT9 keeps direction off tiles, which PoE2 turns and mirrors; a tilted shaft claims the zone's "
     "sky, as the key does.", None, ["A17", "C139"]),
    ("RG5l", RIG, "A prop's `LightSocket_<kind>` empties stay on it as mounts, each named by a block's `bone_name`; the kind "
     "suffix picks nothing.",
     "Docs/ArtStandards.md §2 EA27 asks for sockets by kind; PoE2's blocks name the bone they hang on, so the block, not "
     "the socket's name, chooses the light.", None, ["A38", "C186"]),
    ("RG5m", RIG, "A torch is a small warm point light, the ladder's step 3, and never asks for a shadow map.",
     "Docs/ArtStandards.md LT18's step 3 (small flames are marks) and LT10 (maps are for play, never decoration).",
     None, ["A40"]),
    ("RG5n", RIG, "An opening is a spot_light in a cool colour or the sun's; its pattern is its own piece's shadow, and it "
     "casts a shadow while the pick of four maps keeps it.",
     "Docs/ArtStandards.md LT18's step 1 (sky light through an opening makes the pool) and LT10; no light carries a cookie "
     "(RG18d), so the piece's shadow draws the pattern.", None, ["A43"]),
    ("RG5o", RIG, "A wall lamp's block hangs the light 1.4 m up and 0.40 m off its wall's face on a short bracket, and the "
     "prop is a bare lamp.",
     "PoE2's bastille wall torch holds its light 1.38 m up and 0.40 m off its mount with no hood (DECISIONS.md D-730 has "
     "the 0.40 m; the height is read from walltorch01_light01.ao, validation/torch_ratio.md §8).", None, ["A66", "A59"]),
    ("RG11d", RIG, "A light-only object is placed one of two ways, PoE2's first: as a room's or tile's own object, or as a "
     "row of the zone's light_objects.json v2 that FeatureLights.Place lays.",
     "Docs/ArtStandards.md LT16 names light-only objects; PoE2 hangs its lights on objects (08-lights.md §8.4); "
     "Assets/Game/Core/World/Lighting/FeatureLights.cs builds the second way.", None, ["A148", "C371"]),
    ("RG17b", RIG, "A zone's base frames have the player's base light on (stat 0) and one pair has it off, for M5 and the "
     "floor; the checklist runs at the base radius, and light_counts shows the light marched.",
     "Docs/ArtStandards.md §3, \"The player's light\": a dark zone is lit against its base value; the pair shows what the "
     "zone's own lights give.", z("player light pair"), ["A194", "A414"]),
    ("LT18g", LADDER, "A big open fire or a brazier gives a local pool about 3 m in reach, up to roughly the player's light "
     "and under it, and never asks for a shadow map; a brazier kind is set from its own reading when a zone has one.",
     "Docs/ArtStandards.md LT18's step 2 (\"a local pool under it\", George's ruling of 12 Nov 2026); the 3 m reach is the "
     "skill's reading of PoE2's fires, which no game page holds.", z("foot share"), ["A41", "A84", "A104"]),
    ("LB3b", BUDGET, "No beacon, exit or fight-read light has a `usage_frequency` above 0, and the Low capture set passes the "
     "checklist before Default is judged.",
     "PoE2's `light_quality` drops lights by usage_frequency on Low (rendering/06-quality-settings.md §6.1); "
     "Docs/ArtStandards.md LT17 checks both bundles, and every zone reads on Low (LT1).", None, ["A417"]),
    ("AT3a", AIR, "The background is the camera's clear colour, the scene's zone colour that SceneBuilder.Lighting.cs sets, "
     "never the fog's.",
     "The rendering ledger's R-665 gives the builders' colour; fog lowers contrast behind characters (LT12) and is not the "
     "void past the level.", None, ["A445"]),
    ("AT3b", AIR, "An edge region showing only background measures at the zone's planned black.",
     "Docs/ArtStandards.md LT14 sets a planned black point, and the background is part of the frame's black.",
     z(M1), ["A449"]),
    ("GI2b", GI, "On the GI-off frames the floor-edge gap and the frame's near-black share fall inside the zone's bands.",
     "Every zone reads with the GI off (LT1); the bands are ME3, ME9 and ME13, which no game page holds.", z(M2), ["B27"]),
    ("GI13a", GI, "On Default the floor round each emissive, against its `screenspace_effects` 1 frame, outshines no way on.",
     "On Default the GI adds an emissive's emission x 20 (10-global-illumination.md §10.5.1); the way on stays the "
     "brightest thing that isn't combat (Docs/ArtStandards.md LT5).", z(M9), ["B65"]),
    ("GR2c", GRADE, "A place that differs is a variant file of the zone's row in `environments.json` (its base file, "
     "variants and weights), usually a small override.",
     "Docs/ArtStandards.md LT13 gives a room that differs a region's or marker's layer; PoE2's environments table "
     "(rendering/07-area-settings.md §7.3).", None, ["B370"]),
    ("GR2d", GRADE, "A boss's or event's look is an override of the zone's area file, a region's file or a timed override, "
     "never a second zone file.",
     "Docs/ArtStandards.md LT13; PoE2's timed overrides (rendering/07-area-settings.md §7.4).", None, ["B245"]),
    ("GR4b", GRADE, "`camera.exposure` stays at PoE2's default 0.99 unless George says otherwise, and a zone's darkness is "
     "built from its lights.",
     "Docs/ArtStandards.md LT13 fixes exposure per area and names no value; 0.99 is PoE2's default "
     "(rendering/12-post.md §12.9).", None, ["B233"]),
    ("GR6a", GRADE, "The lighting spec's §6 states the zone's intended lowest value and p5, and the measured values match "
     "them after the last grade change.",
     "Docs/ArtStandards.md LT14's planned black; a grade moves the black point, so it is read after the last one (hard "
     "check LH10).", z("black point"), ["B402", "A432", "C169"]),
    ("GR8b", GRADE, "The frame's most saturated 1% belongs to effects, telegraphs and beacons, and the floor's chroma and hue "
     "sit inside the targets' band.",
     "Docs/ArtStandards.md LT2 ranks light by threat; PoE2's floors are nearly grey and cool, a waypoint the most "
     "saturated (the director's stills).", z(M7), ["B422", "B415"]),
    ("GR11c", GRADE, "HDR output is PoE2's `hdr` option, off on both bundles; when it comes it is HDR10 where Windows reports "
     "it, the scene at paper white / 80 x `scene_brightness`, with dither off.",
     "rendering/06-quality-settings.md (default `hdr` false) and 12-post.md (paper white); Docs/PARKING_LOT.md holds HDR "
     "for later (GR11a).", None, ["B436"]),
    # Rows the sort found on a game page whose page holds only its summary line (review round 3, f-wks3).
    ("RD20a", READ, "The GI-off capture set, the Low bundle and Default at `screenspace_effects` 1, passes the hard checks "
     "LH1 to LH4 on its own: the player and monsters off the ground, the telegraph, the floor over its edges, the bundles "
     "agreeing; and the way on leads on it.",
     "Docs/ArtStandards.md LT1 makes every zone read on the GI-off set and the GI an addition, so the GI-off set is judged "
     "without the Default frames; LT1 names no check.", z("GI-off set"), ["A340", "B20", "C163", "B17"]),
    ("RG2d", RIG, "One lit tile captured in all eight orientations (0 to 7, four of them mirrored) shows no light that changed.",
     "Docs/ArtStandards.md LT9 keeps direction off tiles; the generator turns tiles four ways and mirrors them, so a light "
     "that changes with the turn rides on the tile. LT9 names no check.", z(TURNS), ["C167", "C381"]),
    ("RG14b", RIG, "A small flame or lamp asks for no shadow map: it is shadowed by the screen-space march, as every tiled "
     "point light is.",
     "Docs/ArtStandards.md LT10 gives the four maps to lights chosen for play and LT18 makes small flames marks; LT10 does "
     "not say that a small flame asks for none.", None, ["A93"]),
    ("AT1c", AIR, "Fog serves separation first and mood second: dense at the outskirts and in the distance, thin in play.",
     "Docs/ArtStandards.md LT12 lowers contrast behind characters and never on them, and names no density; fog thick in "
     "play would sit on them.", J, ["A437"]),
    ("AT4d", AIR, "On a native-size capture on each bundle the fog shows no crawl, and inside a clearing the player "
     "stand-in still stands off the ground (M5).",
     "Our fog is dithered with a 16-step Bayer pattern and nothing smooths it over frames (rendering_design/05-gi-fog.md; "
     "no TAA, 03-device-options-post.md); FogFrameTests and FogAreaSettingsTests check the fog's build, not a zone's capture.",
     z("fog capture"), ["A460"]),
    ("AT4e", AIR, "A layout with a second floor level is flagged to technical art: until the scene's height map exists the "
     "fog's march stands its layers on the player's feet, so a floor above or below fogs wrongly.",
     "rendering_design/05-gi-fog.md holds the march's floor plane (R-663) but not what lighting does about a layout that "
     "has two.", J, ["C182"]),
    ("GR6b", GRADE, "After every grade change the darkest capture's lowest value, p1, p5 and near-black share are recorded.",
     "Docs/ArtStandards.md LT14 measures the black point after every grade change and names no measure; these four are "
     "what GR6a and the bands ME9, ME13 and ME14 read.", z("black point"), ["B399"]),
    # Review round 4 (f-wks3): parts of "same" rows that no game page states.
    ("RG2e", RIG, "A tile carries only lights that look the same when it turns or is mirrored: block lights on its "
     "props' mounts, local emissives, baked occlusion and lamps inside a piece.",
     "Tiles are rotated and mirrored and zones made at runtime; Docs/ArtStandards.md LT9 keeps direction off tiles and "
     "names nothing a tile may carry.", z(TURNS), ["A11", "C16"]),
    ("RG5p", RIG, "Each light kind hangs or stands where PoE2's lights of its kind do.",
     "D-737 rules it for the crew lantern (2.51 m); a kind's PoE2 share and reach (LT18) hold only at PoE2's height.",
     None, ["A111"]),
    ("RG8d", RIG, "A light alone sets its pool and the emissive only the source's look: a light's strength is set and "
     "measured with the source's emissive at 0 and its bloom off.",
     "D-727 reads a foot with emissive 0 and bloom off; LT11 authors the three as a set but doesn't say which sets the "
     "pool.", z(M1), ["A128"]),
    ("LT6d", READ, "A surround with no form takes it from its material, the sun, the cubes and the GI, never from a fill "
     "or a rim, and characters are never separated from the floor by more ambient.",
     "Docs/ArtStandards.md LT6 retires fill and rim and separates characters by the light that reaches them; it doesn't "
     "say what gives a surround form or rule out raising the ambient.", J, ["A140", "A267"]),
    ("LT1a", READ, "Both bundles' frames come from one scene and the same zone files, switched only by the display "
     "options (`RenderOptions.ApplyBundle`): one rig, nothing in a zone's files differs by bundle, and no bundle has a "
     "scene of its own.",
     "Docs/ArtStandards.md LT1 and LT17 judge a zone on both bundles and 01-frame.md F4 has every switch read its "
     "option; no page says the two frames share one scene and one rig.", None, ["A333", "B337", "A415", "C460"]),
    ("LT13a", GRADE, "Every lit scene has its zone's area file applied, and every built scene's game camera draws post "
     "with it; an empty or missing cube name binds PoE2's black cube.",
     "03-device-options-post.md's CameraSetupTests check post on, and 04-area-lights-shadows.md binds the black cube "
     "for an empty name; neither page says a lit scene must have its area file.", None, ["B341", "C249"]),
    ("RD3b", READ, "A floor darker than its edges under the review rig fails EA3 and goes back to environment art: light "
     "is never used to lift a floor its albedo holds down.",
     "Docs/ArtStandards.md EA3 asks the floor at least 10% over its edges and darkness from light, not paint; no page "
     "says what happens when the albedo leaves light no room (RD3).", J, ["C183"]),
    ("RG14c", RIG, "A piece whose shadow a read depends on casts; small dressing casts none.",
     "Docs/ArtStandards.md EA15 and §1 keep small dressing and floor clutter from casting; no page says which pieces "
     "must.", None, ["C191"]),
]

# Rows the sort marked "same" whose page was read and found to hold all of the rule: each points at the page its sort row
# names. A "same" row neither here nor placed above fails the check: its page has not been shown to hold all of it.
# (Review round 3, f-wks3: Docs/ArtStandards.md §3 says each LT rule's full text is in the skill, so a pointer to an LT
# line holds only a rule the line itself states. Review round 4, f-wks3 again: each row was read once more against its
# pages, strictly, part by part; the 85 found held only in part, or contradicted by a stale page, left this list for the
# records and pointers above and below that hold every part of them.)
HELD = [
    "A22", "A32", "A83", "A86", "A99", "A102", "A170", "A176", "A179", "A181", "A214", "A226", "A234", "A253", "A279",
    "A294", "A326", "A337", "A388", "A391", "A392", "A400", "A430", "A443", "A462", "A469", "A475", "B1", "B120",
    "B166", "B175", "B182", "B184", "B186", "B214", "B221", "B258", "B265", "B298", "B371", "B375", "B407", "C14",
    "C17", "C18", "C20", "C27", "C30", "C33", "C34", "C35", "C36", "C38", "C42", "C45", "C66", "C190", "C192", "C202",
    "C204", "C231", "C236", "C239", "C253", "C256", "C258", "C262", "C311", "C330", "C332", "C336", "C340", "C344",
    "C346", "C348", "C350", "C352", "C354", "C358", "C366", "C370", "C382", "C398", "C404", "C431", "C432", "C436",
    "C477",
]

# Rules for other roles' areas: proposed, in force when this task lands.  (area, text, why, rows)
PROPOSALS = [
    ("zones", "Tall masses stand north and east of a play space, and its camera side is low.",
     "The camera looks north-east (yaw 45°); a mass on the camera side hides the fight, and a key from the far side rims "
     "characters with shadows falling toward the camera (lighting's RG3, level design's N9).",
     ["A23", "C173"]),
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
     ["C233"]),
    ("rendering", "Shadow casters in view are held to 700, plus one per monster.",
     "Tools/perf/perf_budgets.json holds 700 with no term for monsters; without one a pack's own casters spend the zone's "
     "(the lighting skill's budget lines).",
     ["A397"]),
    ("environment", "EA3's floor-over-edge measure is taken against solid surround: a lit edge the zone's lighting targets "
     "plan (lava, a fog bank, lit mist) is left out of the edge mask.",
     "EA3 names no lit edge; lighting's RD3a allows one only as a planned exception, and a glowing edge counted as "
     "surround fails a floor that reads.",
     ["A217"]),
    ("rendering", "The project moves to Unity 6.7 when it ships final, never on the beta, and the move re-applies the URP patch.",
     "George's call, recorded in the lighting skill's toolbox (TB16); the patch is what draws PoE2's frame on URP.",
     ["C277"]),
]

# Rule rows whose game page already says all of it (or wins), at a page other than the one the sort row names: the skill
# points there. Rows listed in HELD point at the page their sort row names. (target, rows)
POINTERS = [
    ("Docs/ArtStandards.md §2 EA3 (environment art's; filed: lit walls against EA3)", ["A75"]),
    ("Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json",
     ["A120", "A319", "B46", "A398", "A418", "A428", "A80"]),
    ("Docs/ArtStandards.md LT10 and \"A zone's lights keep their shadows on Low\"; rendering/09-shadows.md §9.3; filed: perf_budgets.json",
     ["A393"]),
    ("Tools/perf/perf_budgets.json (technical art's; filed)", ["A401"]),
    ("rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; RoomBounce and BounceLights retired); filed: Docs/Project.md",
     ["B13", "B30", "B43", "B180"]),
    ("rendering_design/03-device-options-post.md (RenderOptionsSetupTests: no TAA) and rendering_differences.md (SMAA ULTRA); filed: Docs/Project.md",
     ["B116", "B216"]),
    ("Docs/ArtStandards.md LT10, LT16 and LT13; filed: Docs/Project.md", ["B162", "B164", "B362"]),
    ("Docs/ArtStandards.md LT1; filed: Docs/Project.md", ["B200"]),
    ("Docs/ArtStandards.md LT1 (two bundles, D-798); filed: perf_budgets.json's Low/Medium/High keys", ["A387"]),
    ("Docs/ArtStandards.md §3, \"The player's light\" (no shadow map; the march on channel 0) and PlayerLightMath.cs "
     "(DistanceThreshold 130); filed: perf_budgets.json's player-light map", ["A189", "A395", "A410"]),
    ("Docs/ArtStandards.md §3, \"The player's light\" and Docs/Reference/PoE2/rendering/08-lights.md (the blindness ramp "
     "and the x 0.5)", ["B242"]),
    ("rendering_design/01-frame.md (TheCameraTakesTheAreaPlanes: an area's planes set the camera)", ["B268", "C446"]),
    ("Docs/ArtStandards.md §3, \"None\" (D-689)", ["B389"]),
    ("Docs/Reference/PoE2/rendering/08-lights.md §8.5 and Docs/ArtStandards.md LT10 (256 tiled plus 31 dynamic); filed", ["C215"]),
    ("Docs/Reference/PoE2/rendering/09-shadows.md §9.5 (a spot's near plane 0.1 x range); filed", ["C230"]),
    ("rendering_design/01-frame.md (URP's SSR retired in D1); filed: rendering-ledger R-567", ["C252", "C130"]),
    ("Docs/Studio/DECISIONS.md D-737 (a lantern hangs at 2.51 m) and Docs/ArtStandards.md LT10 (maps are for play)", ["A42"]),
    ("Docs/Studio/DECISIONS.md D-727 (a foot is read with its emissive at 0 and its bloom off)", ["A106"]),
    ("Docs/ArtStandards.md LT6", ["C338"]),
    # Review round 4 (f-wks3): "same" rows whose own page holds only part, pointed at the pages that hold the rest.
    ("Docs/ArtStandards.md LT10 and §3 \"The player's light\"; LightGather.cs (WriteReport); FeatureLightsTests.cs (40 seeds, "
     "no per-seed position)", ["A157"]),
    ("AreaSchema.cs (127 registered keys, 21 dead) and rendering/tables/area-keys.csv; rendering_design/04-area-lights-shadows.md "
     "§4.2 (AreaBlender, each key's blend rule)", ["A3"]),
    ("Docs/ArtStandards.md LT16; rendering_design/04-area-lights-shadows.md §4.3 F and §4.6 (<object>.lights.json beside "
     "its prefab, the .ao block's keys)", ["A36", "B252", "C187"]),
    ("Docs/ArtStandards.md LT16; rendering_design.md G3 and 04-area-lights-shadows.md §4.2 (the .env keys); FeatureLights.cs "
     "(each light on the feature it names)", ["C7"]),
    ("Docs/ArtStandards.md LT16 and Docs/Engineering.md §7 (no hand edits in a generated scene); 04-area-lights-shadows.md "
     "(EnvironmentSettings applies the area file)", ["C50", "C299"]),
    ("FeatureLights.cs, FeatureLightAnchor.cs and FeatureLight.cs (anchors, point groups and names, 10.87 cm cells)", ["A150"]),
    ("Docs/ArtStandards.md LT6; rendering_design/04-area-lights-shadows.md §4.2 (light layers retire) and 05-gi-fog.md "
     "(the air layer retires)", ["A200"]),
    ("Docs/ArtStandards.md LT12; rendering_design/05-gi-fog.md D2h (the screenspace_fog keys, the weather attachment, lit "
     "by every light; distance fog, VolumetricLight, shaft cards and mist sheets retired)", ["A434", "A450", "A485", "C502"]),
    ("rendering_design/05-gi-fog.md (VolumetricLight, distance fog, shaft cards, mist sheets retire) and "
     "04-area-lights-shadows.md §4.2 (HazePresets become timed overrides of area files)", ["C260"]),
    ("Tools/perf/perf_budgets.json (warn_margin 0.2, juiced 50 / 40 fps) and technical art's budgets.md (blocks over 20%, "
     "post 1.2 ms)", ["A429"]),
    ("Docs/ArtStandards.md LT10 (an effect's light is its own Lights block); rendering_design/05-gi-fog.md (a lit effect's "
     "emission enters the GI x 20)", ["B12"]),
    ("Docs/ArtStandards.md LT1; rendering_design/04-area-lights-shadows.md (the cube ambient) and 05-gi-fog.md (diffuse cube "
     "x indirect.a; the indirect term multiplies the albedo; D2g, PoE2's own GI at its options)", ["B22", "B104", "B196"]),
    ("02-materials.md (the GI output given per bucket's pass, _ArpgGiPass) and rendering-ledger R-639, R-644 (what writes "
     "nothing; ARPG_NO_GI and ARPG_BASIC_DYNAMIC_SHADOWS as they are)", ["B108"]),
    ("Docs/ArtStandards.md §3 \"The player's light\" (800 units x max(0.5, 1 + stat / 100), D-491)", ["B243"]),
    ("Docs/ArtStandards.md §3 \"One fixed look per zone\" (whose call it is stays in the skill, decision record 0011)", ["B260"]),
    ("Docs/ArtStandards.md LT13 and LT16; rendering_design/04-area-lights-shadows.md (AreaFileImporter, EnvironmentSettings, "
     "AreaSector, AreaRegion)", ["B367"]),
    ("rendering_design/01-frame.md (GameCameraPose: 21.4 m, offset 16.1 m up and 14.1 m back from the look-at)", ["B382"]),
    ("Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md (no Post Exposure; PostChainRenderTests 0.5 "
     "reads 188, 1.0 reads 255; grading mode and LUT size unused; no Volume carries the look)", ["B385", "B392", "C367"]),
    ("Docs/ArtStandards.md §3 \"None\" (D-689) and rendering_design/03-device-options-post.md (no curve, a clip at the "
     "encode)", ["C265"]),
    ("Docs/ArtStandards.md LT13 and rendering_design/04-area-lights-shadows.md §4.6 (the region and marker blend replaces "
     "Volume profiles)", ["C268"]),
    ("ARPG AGENTS.md (Unity 6000.6.5f1); rendering_design.md and its parts (URP 17.6.0 embedded and patched, Forward+, "
     "PoE2's lights, shadows, GI, fog and post)", ["C4"]),
    ("rendering_design/04-area-lights-shadows.md §4.3 G (attenuation.y 0: URP's own falloff for scene-view and preview "
     "lights)", ["C212"]),
    ("rendering_design/01-frame.md (near 0.75 m, far 30 m); 08-lights.md §8.5 and LightGather.cs (a light's bounds "
     "against the view's six planes)", ["C217"]),
    ("rendering_design/04-area-lights-shadows.md §4.3 H (our rows, 42 reserved) and PhotometricProfiles.cs (flat until "
     "lighting authors them)", ["C222"]),
    ("rendering_design/04-area-lights-shadows.md §4.2 and 05-gi-fog.md (light layers and the air bit retire); "
     "RenderLayers.cs (the bits)", ["C241"]),
    ("rendering_differences.md 4-D15 and AreaEnvironment.cs (URP's own shaders take the diffuse cube as ambient probe and "
     "the specular as reflection, x env_brightness)", ["C246"]),
    ("rendering_design/04-area-lights-shadows.md §4.2 (ambient gradient, RenderSettings ambient, RoomBounce, BounceLights, "
     "RoomReflections and room probes retire; PoE2 has no static bake)", ["C247"]),
    ("rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; material AO x the GI's visibility) and "
     "02-materials.md (the bent-normal contact shadow)", ["C251"]),
    ("rendering_design/04-area-lights-shadows.md (Assets/Game/Art/Areas/<zone>/*.env, AreaFileImporter; Cubemaps/; "
     "lighting_rig.json retires) and 05-gi-fog.md; FeatureLights.cs (light_objects.json version 2); .gitattributes (LFS)",
     ["C323", "C435"]),
    ("Docs/Direction.md and rendering_differences.md 3-D12 (our own 16-cubed LUTs); rendering_design/04-area-lights-shadows.md "
     "§4.4 (CubemapBake)", ["C442"]),
    # The rows a stale page contradicts: the page D-798 (23 Nov 2026) rewrote wins, and the stale ones are filed to
    # technical art (rendering_differences.md 4-D19, 4-D22; 04-area-lights-shadows.md §4.1, §4.2, §4.6 and its
    # ShadowPickTests line; rendering_design.md's D-631 row; perf_budgets.json's _lights; 03's light_quality column).
    ("Docs/ArtStandards.md §3 \"The player's light\" (no map; the march on channel 0, D-798 \"1d\") and "
     "04-area-lights-shadows.md §4.2 (raster bias); filed: rendering_differences.md 4-D19, 04 §4.1, §4.2 and §4.6, "
     "rendering_design.md's D-631 row", ["C28", "C235", "C237"]),
    ("Docs/ArtStandards.md LT1, LT10 and \"A zone's lights keep their shadows on Low\" (D-798 \"1e\"); 04-area-lights-shadows.md "
     "(the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, "
     "04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights", ["A406", "B11", "B176", "C229", "C328", "C379"]),
    ("Docs/ArtStandards.md §3 (Low is PoE2's Steam Deck block, D-798 \"1a\", \"1e\"); 06-quality-settings.md §6.1 "
     "(light_quality 0); 08-lights.md §8.5 (above light_quality drops); 04-area-lights-shadows.md (maps S/2); filed: "
     "rendering_differences.md 4-D22, 03-device-options-post.md's light_quality 2 in every bundle", ["C504"]),
    ("rendering_differences.md 4-D10 (directional_limited drawn, cut to its volume); Docs/ArtStandards.md LT10 and LT16; "
     "filed: 04-area-lights-shadows.md's \"parsed and not drawn\"", ["C205"]),
    ("Docs/ArtStandards.md LT18 (D-738: a mass of candles' foot over the characters); filed: EA3's \"nothing environmental "
     "brighter than the characters' brightest\" (environment art's)", ["A89"]),
]
