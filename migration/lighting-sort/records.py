"""Lighting's game rules from the sort (A.md, B.md, C.md), as rule records: tasks t-b3t7 and t-4nu5.

Every rule row of the sort ends as a record: one of lighting's (RECORDS) or a proposal for another role's area (PROPOSALS),
never a pointer to a game page (George, 9 Dec 2026: all rules live in one place). A record in George's own words is
added to lighting at once (GEORGE names them); every other is proposed, for George to approve line by line, and its why
names the game page line that states it today. A row is named by its file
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
     "Docs/Engineering.md (D-532) and Docs/Reference/PoE2Sources.md: assets never ship.", J, ["B154", "B159", "C386", "C45", "C66", "C398", "C442"]),
    ("LK11", LOOK, "PoE2's cube maps and grading lookups are assets: none is copied, traced, shipped or given to an image "
     "model, and a zone's cubes and lookups are our own, made without one as their input.",
     "Docs/Reference/PoE2Sources.md, \"The order and the copying rule\": cube maps and grading lookups are among the assets "
     "never copied, and no PoE2 file goes to an image model; a tracing copies the asset it is traced from.",
     J, ["C404"]),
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
    ("RD1a", READ, "Decoration holds no more of the frame's brightest 1% than the zone's `decor_top_share_max` (its bands.json).",
     "Idle Diablo IV stills give decor the brightest 1% in eight of eight, the failure LT2 forbids; in PoE2's fights the "
     "effects own it (the director's stills).",
     z(M7), ["C456", "A210"]),
    ("RD4a", READ, "Darkness comes from falloff and occlusion beside the play space, never from a dim floor or dark materials.",
     "Docs/ArtStandards.md §2 EA3 (\"darkness from light, not dark paint\"); the target stills put 13-27% of a dark frame "
     "under 2 points and only 0-4% of the floor (Adam Alexander's method).",
     J, ["A223"]),
    ("RD4b", READ, "The floor's near-black share (pixels under 2 points) stays inside the zone's band, `near_black_floor_max` in its "
     "bands.json.",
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
     J, ["A241", "C19", "C334", "A234"]),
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
     "chroma over theirs by the chroma gap (the zone's `beacon_value_gap_min` and `beacon_chroma_gap_min`).",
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
    ("RD11b", READ, "The player stand-in stands off the ground in every fight area by the zone's `player_stands_off_min`, and on the "
     "glance thumbnail by its `player_thumb_stands_off_min`; any other figure stand-in by its `figure_stands_off_min`.",
     "All four target stills put the player 25-31 points off the ground round them, 17-24 on a thumbnail.",
     z(M5), ["A277", "C454", "B314", "C156"]),
    ("RD12a", READ, "The player reads in the zone's deepest walkable shadow; where light reaches them, monsters read at a fight "
     "area's far edge and in fog, and a ranged monster up-screen at the distance level design's C4 names.",
     "Level design's C4; LT6 holds a monster to it only where light reaches it.", z(M14), ["A278", "C22"]),
    ("LT6a", READ, "A monster's own dim effect or glow is its identity, character art's and effects', never a light from "
     "lighting, and no zone is brightened so that far monsters read.",
     "Docs/ArtStandards.md LT6 (George, 11 Nov 2026).", J, ["A281", "C23", "B120"]),
    ("LT6b", READ, "A monster inside the player's light reads as well as PoE2's do in the director's stills, a darker shape "
     "with a hard cast shadow on a lit floor; outside the light it may be dark.",
     "Docs/ArtStandards.md LT6; the director's PoE2 stills: inside the player's light a monster box's dark end 2 against "
     "the floor's 11.5; unlit monsters 4.5-16 points off their ground.",
     J, ["A284", "C152", "A279"]),
    ("RD12b", READ, "A monster row is held only on a body with a material, whole in frame, standing on ground at least the "
     "lit floor's lowest value (the zone's `monster_lit_ground_min`).",
     "Capsules read as \"clean dark silhouettes\" and textured bodies on the grid were lost, both misleading; M5 misleads "
     "on monsters both ways (capsule 9, textured body 17-20, soft pools 14).",
     z(M14), ["A285", "A349"]),
    ("RD12c", READ, "Monsters inside the light are found at a glance as often as PoE2's: on each fight view's greyscale "
     "glance thumbnail, two fresh readers' shares of the held bodies each fall short of PoE2's reference share by "
     "less than one body (the glance count, hard check LH2).",
     "The director's ruling (Docs/Studio/DECISIONS.md, the LH2 rows); PoE2's reference: of 27 monsters inside the "
     "player's light every reader found 13, at least one 21 (templates/glance_reference.json); Culverts slice 43 and 46 of 52.",
     J, ["A286", "B290", "C157"]),
    ("RD12d", READ, "A monster's stands-off (M5) is recorded and fails nothing; the figure band is lighting's tracking "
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
    ("RD14c", READ, "A telegraph's mark stands off the ground by the zone's `telegraph_over_texture_min` times the ground's texture "
     "variation, held until a dressed floor is measured.",
     "PoE2's warnings mark 2.6 times the floor's texture or more; on the darkest ground beside the player's pool a 10 cm "
     "line at PoE2's median stood 2.1.",
     z(M6), ["A381", "C455", "B316"]),
    ("RD14d", READ, "A telegraph stands off its ground by the zone's `telegraph_stands_off_min`, and its mark differs from the ground by "
     "its `telegraph_dE_min` in normal vision and its `telegraph_dE_cvd_min` under each simulated colour-vision deficiency.",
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
     None, ["A10", "A7", "C344"]),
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
    ("RG5h", RIG, "A wall lamp takes PoE2's wall torch's colour and radius, so its foot stands at the wall torch's share of the "
     "player's light (LT18c).",
     "PoE2's bastille wall torch (walltorch01_light01.ao) at channel 1 (validation/torch_ratio.md §8); Docs/ArtStandards.md "
     "LT18's \"about the player's light\" is the earlier reading, version 1's 1.27.",
     z("foot share"), ["A68", "A69"]),
    ("RG5i", RIG, "Nothing on a wall lamp keeps its wall dark: the wall's material does.",
     "Stand-off barely moves the wall: at 0.40, 0.75 and 1.08 m it held 56-73% of the brightest 1%; at PoE2's falloff "
     "the square metre nearest the flame takes 6.09 times the floor at its foot.",
     J, ["A70", "A75"]),
    ("RG5j", RIG, "A hooded wall lamp (a spot tipped out from its wall) is a departure a zone argues only where "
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
     J, ["A127", "A131", "C348"]),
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
     None, ["A146", "C168", "C282", "C466", "A1", "A145", "A150", "A157"]),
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
    ("RG12b", RIG, "The review rig's cubes are one flat cube at the rig's ambient, baked by CubemapBake, with "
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
     J, ["A167", "A174", "A45", "C346"]),
    ("RG14a", RIG, "A flagged light a read depends on stands where the other flagged lights in its view leave it a map in PoE2's "
     "pick (rendering/09-shadows.md §9.3).",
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
     "Docs/ArtStandards.md LT18, George's ruling on eleven PoE2 stills (12 Nov 2026, task cp33).", J, ["A82", "C362", "A87", "A88", "C42"]),
    ("LT18b", LADDER, "A zone's pools are sky light and the player's light; a warm source is a mark, and a warm pool needs a "
     "fire big enough to give one.",
     "Docs/ArtStandards.md LT18; the Culverts test's round 3 made massed candles the zone's warm pool (27 points at the "
     "foot, above the player's), and round 4 took them back to the ladder.",
     J, ["A90"]),
    ("LT18c", LADDER, "Small flames and lamps light their foot at the share of the player's light PoE2's own lamps of their "
     "kind give, read at channel 1 in linear light, as the Culverts test's validation/torch_ratio.md §8 reads them from PoE2's "
     "client: a wall torch, a lantern, a single floor candle and a floor candle cluster.",
     "Read from PoE2's client: the Culverts test's validation/torch_ratio.md §8 (poe2_torch_ratio.py version 2) and "
     "Docs/Reference/PoE2/client-checks/rjw2-questions-client-check.md. The approximations in Docs/ArtStandards.md LT18 "
     "and the medians of D-716 are version 1's, which gave every light the player's soft core.",
     z("foot share"), ["A85", "B253", "A102"]),
    ("LT18d", LADDER, "Every block light draws PoE2's falloff, so a block with PoE2's median radius at PoE2's height follows "
     "PoE2's rings.",
     "The URP patch's hunk G; PoE2LightRenderTests reads both falloffs back within 2%.", None, ["A110"]),
    ("LT18e", LADDER, "A kind standing lower than PoE2's (as our massed candles do) takes the smallest "
     "radius past which its rings move under 0.3 points, and its spec states the shortfall.",
     "Raising a light from 0.9 to 2.51 m cuts its foot five-fold and widens its pool from 3.6 to 7.2 m: height changes the share.",
     z("foot share"), ["A113"]),
    ("LT18f", LADDER, "Each warm kind's foot stands within two points of its PoE2 share, and its reach is where its pool falls "
     "under a point over the floor round it.",
     "Carried strengths lit their foot at two thirds to four fifths of share; a confirming capture landed two kinds 0.4 "
     "and 0.9 over, and the second reset within 0.3.",
     z("foot share"), ["A118"]),
    ("LT18j", LADDER, "Each warm kind's reach, measured where LT18f says, is the reach of PoE2's lamp of the same kind at its "
     "height; no kind's pool ends short of it.",
     "Docs/ArtStandards.md LT18 gives each kind's reach, as PoE2's lamps of the kind have it (D-728): meeting the foot share "
     "alone lets a pool end too early.", z("foot share"), ["A86"]),

    # 5 The light budget
    ("LB3a", BUDGET, "The Default bundle adds the GI and the lights whose `usage_frequency` is 1 or 2, and those are given "
     "only to lights no read depends on.",
     "PoE2's `light_quality` gates a light by its usage_frequency (rendering/06-quality-settings.md §6.1); every zone "
     "reads on Low (LT1).",
     None, ["A416"]),
    ("LB4a", BUDGET, "With a juiced pack and every effect firing, every fixed source in view is gathered, tiled or dynamic, "
     "and none falls past either of the gather's lists (LB1b).",
     "PoE2's gather keeps 256 tiled and 31 dynamic lights with no cap or priority (08-lights.md §8.5); effects share it.",
     z(GATHER), ["A420"]),
    ("LB5a", BUDGET, "No light is dropped past a list's end, and no light a read depends on is dropped on Low: the gather's "
     "report at every capture point and seed shows no light past a list's end, and RD9 and RD11 pass on Low.",
     "A dropped light is a gap in the rig, not a saving.", z(GATHER), ["A422", "A423", "C166"]),
    ("LB6a", BUDGET, "A lighting feature that breaks on Low, or a runtime bundle switch that breaks anything, fails "
     "technical art's check.",
     "Every zone reads on Low (LT1), and a player may switch bundles at any time.", z("bundle switch"), ["A431"]),

    # 6 Fog and atmosphere
    ("AT1a", AIR, "Fog never hides a fight area's far side: a ranged monster up-screen at level design's C4 distance stays "
     "readable with fog on.",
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
    ("GI5a", GI, "Every small bright source keeps a real light in its object's `Lights` block: the cascades miss a source "
     "that small.",
     "Sannikov 2026: \"single pixel lights are still a bit problematic\"; a 2 cm spark adds nothing through the cascades "
     "(step 0.03).",
     None, ["B38"]),
    ("GI8a", GI, "An effect that should pool light on the floor carries its own light on both bundles, and the cascades "
     "don't light that floor a second time.",
     "Effects light walls, not open floor, through the cascades: a flash puts 0.29 of a point on the floor 1 m away.",
     J, ["B49"]),
    ("GI8b", GI, "Under the effect stand-in the floor's values on the two bundles lie within the band of each other.", "The same information on both bundles (RD19a).", z(M11), ["B50"]),
    ("GI8c", GI, "Our GI need not widen an effect's pool; one that visibly does is doing more than PoE2's.",
     "PoE2's effect lights carry the pool (the director's clips); GGG's 2018 PoE1 preview showed the opposite.",
     z(M11), ["B143"]),
    ("GI8d", GI, "A spell's own light falls off over the floor as PoE2's spells' do in the director's clips, and is gone "
     "within a few character heights.",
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
     J, ["B14", "B93", "C245", "C442"]),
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
    ("GIC1", GI, "A light scrolling off each screen edge at the player's run speed keeps the `floor_play` added "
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
    ("PM26a", GRADE, "The look is made by the lights; the grade is a small last step, two lookups.",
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
     "Exposure is fixed per area (LT13); PoE2 has no auto exposure (rendering/12-post.md §12.9).", None, ["B388", "B385"]),
    ("GR5a", GRADE, "A zone's spec never names a tone curve; a proposal for one carries torch-lit and effect captures with "
     "and without it and the grade, with M1 and M4.",
     "Tonemapping is None (George, 17 Nov 2026, D-689); a rig tuned under Neutral to median 8 read 0.8 under ACES, and "
     "Diablo IV's curve pushes orange glow toward red on purpose.",
     J, ["B398"]),
    ("GR7a", GRADE, "A zone's bloom has no threshold: it keeps `hdr_bloom_cutoff` at PoE2's area default, and one that sets "
     "`hdr_bloom_radius` argues it in its spec.",
     "PoE2's areas mostly keep their bloom defaults, and with them its bloom has no threshold (rendering/12-post.md); "
     "rendering_design/03-device-options-post.md §3.2 gives the area keys' defaults and §3.4 bloom's steps.",
     None, ["B410", "C477"]),
    ("GR7c", GRADE, "The player's `bloom_strength` option is the same on the Low and the Default bundle: the default "
     "rendering_design/03-device-options-post.md §3.3's display options table gives it.",
     "PoE2's options carry one default `bloom_strength` (rendering/06-quality-settings.md); DisplayOptionsTests holds the "
     "bundles to DisplayDefaults.asset.", None, ["B407"]),
    ("GR7b", GRADE, "On a fight capture the share over 90 is inside the band, and M5 beside the effect stand-in passes.",
     "Bloom spends the headroom effects need (RD15a).", z(M4), ["B412", "B409"]),
    ("GR8a", GRADE, "Our grading lookups are our own textures, at PoE2's size, named in the area file and resolved by "
     "`AreaFileImporter`; an empty name binds identity.",
     "PoE2's lookups are assets (LK3); its area files name theirs (rendering/12-post.md).", None, ["B420"]),
    ("GR9a", GRADE, "The vignette is PoE2's and fixed; a zone adds no grain, chromatic aberration or lens effect of its own, "
     "and URP's Vignette no longer draws.",
     "PoE2's post chain (rendering/12-post.md; its radial blur splits colour only when `blur_params`.xy is over 0.001); "
     "RenderOptionsSetupTests asserts no URP Vignette in the fallback profile.",
     None, ["B423", "B365", "C477"]),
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
    ("ME3", MEASURE, "The floor stands above its edge by the zone's `floor_minus_edge_min`, and Docs/ArtStandards.md EA3's "
     "floor-over-edge holds as well.",
     "The director's interior targets: floor 9.5 and 16.2 points over edges of 1.6 and 2.9; PoE2's Act 5 floors stand "
     "13-22 points above their edges in ten of twelve frames.",
     z(M2), ["B309", "C452", "A220", "C161"]),
    ("ME5", MEASURE, "The floor bands describe the floor away from the player: the player's base light is assumed on top, "
     "and its pool is measured apart.",
     "Every dark zone is lit against the player's own light (ArtStandards §3, \"The player's light\").", z(M1), ["B324"]),
    ("ME6", MEASURE, "Floor rows are read on the play floor, the `floor_play` ring measure.py reads round the player, clear "
     "of its pool; a whole-floor mask reads lower.",
     "A whole-floor mask read 6.1-7.8 against the play floor's 7.7-9.2; the old camera's masks read 3-5 points low.",
     z(M1), ["B328"]),
    ("ME7", MEASURE, "A scene with no area file takes PoE2's defaults: no grade, default exposure and bloom, and black cubes.",
     "Without one Unity's default sky reflects: the Culverts showcase floor read 8.5 points where its light gave 4.1.",
     None, ["B342"]),
    # The value bands by kind of zone (metrics.md §2), one record: their numbers are data, not rule text.
    ("ME8", MEASURE, "A zone's bands.json starts from its kind's starting bands (an interior, a night exterior, a day "
     "exterior or a boss arena) for the frame's median, spread, p99 with no effect and share over 90, the play floor's "
     "median, chroma and hue, the floor's and the frame's near-black shares, and the frame's lowest value and p5; a view "
     "that is nearly all floor takes a wider top to the frame's median, and a large effect in an arena is held to the "
     "arena's bright end.",
     "The starting bands are measured from the director's \"right darkness\" PoE2 stills and the arena still, widened a "
     "little (LT15a). Their numbers are today in the lighting skill's metrics.md §2 and templates/bands.json and in the "
     "Culverts test's validation/bands.json (interior only); no game page holds the other kinds' columns, and a game data "
     "file for them is filed.",
     z(M1), ["B305", "C451", "B306", "B307", "B308", "B310", "C453", "B311", "A221", "B312", "B313", "B318", "B303"]),
    ("LH7", MEASURE, "Level design's walk and occlusion check re-runs unchanged on the lit scene: lighting adds no collider "
     "and no camera-side mass.",
     "Lighting's work is data on the layout (LT16); the walk is level design's.", z("level design's walk check"), ["C165"]),
    ("PM14a", MEASURE, "World-space \"sparse\" radiance cascades are not a candidate inside our budget.",
     "They are not in PoE2: about 5 ms a frame with hardware ray tracing in Sannikov's research renderer (2026).",
     J, ["B208"]),
    ("PM27a", MEASURE, "The game camera's yaw is PoE2's (GameCameraPose) unless an area turns it with `camera.z_rotation`.",
     "PoE2's camera (Docs/Reference/PoE2/rendering.md); every capture is judged at it.", None, ["B238"]),

    # Rows a game page held only in part: the rest of each is kept here (review round 1 of t-b3t7, f-wks3)
    ("LK9", LOOK, "A zone may take a PoE2 area's setting numbers as content: our area file is in PoE2's keys and units, so "
     "a copied value goes in as it stands and is checked on a capture.",
     "LK3 lets PoE2's numbers be copied; Docs/ArtStandards.md LT13 and LT16 make the area file the zone's look; PoE2's "
     "keys and units are technical art's lighting-support.md L9, which is no game page.", None, ["B158", "C66"]),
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
     "casts a shadow while the pick of maps keeps it.",
     "Docs/ArtStandards.md LT18's step 1 (sky light through an opening makes the pool) and LT10; no light carries a cookie "
     "(RG18d), so the piece's shadow draws the pattern.", None, ["A43"]),
    ("RG5o", RIG, "A wall lamp's block hangs the light as high and as far off its wall's face as PoE2's bastille wall torch holds "
     "its own (walltorch01_light01.ao, read in validation/torch_ratio.md §8), on a short bracket, and the prop is a bare lamp.",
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
    ("LT18g", LADDER, "A big open fire or a brazier gives a local pool, up to roughly the player's light "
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
     "Every zone reads with the GI off (LT1); the bands are ME3's and ME8's, which no game page holds.", z(M2), ["B27"]),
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
    ("GR4b", GRADE, "`camera.exposure` stays at PoE2's default (rendering/12-post.md §12.9) unless George says otherwise, and a zone's darkness is "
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
     "it, the scene at PoE2's paper white (rendering/12-post.md), with dither off.",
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
     "not say that a small flame asks for none.", None, ["A93", "A42"]),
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
     "has two.", J, ["C182", "C256"]),
    ("GR6b", GRADE, "After every grade change the darkest capture's lowest value, p1, p5 and near-black share are recorded.",
     "Docs/ArtStandards.md LT14 measures the black point after every grade change and names no measure; these four are "
     "what GR6a and the bands of ME8 read.", z("black point"), ["B399", "C38", "A226", "C354"]),
    # Review round 4 (f-wks3): parts of "same" rows that no game page states.
    ("RG2e", RIG, "A tile carries only lights that look the same when it turns or is mirrored: block lights on its "
     "props' mounts, local emissives, baked occlusion and lamps inside a piece.",
     "Tiles are rotated and mirrored and zones made at runtime; Docs/ArtStandards.md LT9 keeps direction off tiles and "
     "names nothing a tile may carry.", z(TURNS), ["A11", "C16", "C344"]),
    ("RG5p", RIG, "Each light kind hangs or stands where PoE2's lights of its kind do.",
     "D-737 rules it for the crew lantern (2.51 m); a kind's PoE2 share and reach (LT18) hold only at PoE2's height.",
     None, ["A111", "A99", "A42"]),
    ("RG8d", RIG, "A light alone sets its pool and the emissive only the source's look: a light's strength is set and "
     "measured with the source's emissive at 0 and its bloom off.",
     "D-727 reads a foot with emissive 0 and bloom off; LT11 authors the three as a set but doesn't say which sets the "
     "pool.", z(M1), ["A128", "A106"]),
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
     "says what happens when the albedo leaves light no room (RD3).", J, ["C183", "A75"]),
    ("RG14c", RIG, "A piece whose shadow a read depends on casts; small dressing casts none.",
     "Docs/ArtStandards.md EA15 and §1 keep small dressing and floor clutter from casting; no page says which pieces "
     "must.", None, ["C191"]),
    # The pointer rows (t-4nu5): each a record of its own here, or joined to the record above that states it.
    ("LK10", LOOK, "Our renderer is URP in Forward+, embedded and patched to draw PoE2's frame with PoE2's lights, shadows, "
     "GI, fog and post, at the Unity and URP versions the game's AGENTS.md names.",
     "Docs/Studio/tech/rendering_design.md and its parts; rendering_design/01-frame.md §1.2 maps PoE2's tiled lighting to "
     "Forward+, and §1.5's EveryRendererDrawsTheFrameOrder holds every renderer to it; Tools/urp/README.md lists the "
     "patch's hunks.", None, ["C4", "C202"]),
    ("LT2b", READ, "Gameplay owns the frame's brightest and most saturated pixels: a telegraph, then characters, then the "
     "way on, then loot; decoration never outranks them.",
     "Docs/ArtStandards.md LT2.", z(M7), ["C17", "C330"]),
    ("LT3a", READ, "The walkable floor sits in one planned value band, lighter than its edges, and darkness lives off the "
     "floor.",
     "Docs/ArtStandards.md LT3 and §2 EA3.", z(M2), ["A214", "C18", "C332"]),
    ("LT5b", READ, "The way on is the brightest thing that isn't combat, and one hue is kept for the game's beacons and "
     "never used for decoration.",
     "Docs/ArtStandards.md LT5.", z(M9), ["C20", "C336", "A253"]),
    ("LT6e", READ, "Characters separate from the floor by the zone's light that reaches them and its shadow, seen from the "
     "game camera; no character has a light of its own, and every light lights every renderer and the fog alike: no fill, "
     "rim, character-only or fog-only light.",
     "Docs/ArtStandards.md LT6; rendering_design/04-area-lights-shadows.md §4.2 and 05-gi-fog.md retire light layers and "
     "the air bit (RenderLayers.cs keeps its bits only for the retiring zone kinds).",
     z(M5), ["C338", "C239", "C311", "A200", "C241"]),
    ("LT7b", READ, "A warning of an imminent hit reads by value and shape, in greyscale and under simulated colour-vision "
     "deficiency; a lingering hazard may read by colour.",
     "Docs/ArtStandards.md LT7.", z(M6), ["A294", "C30", "C340"]),
    ("LT1b", READ, "Every zone reads on the Low bundle, with the GI off (`screenspace_effects` 1); the GI is an addition to "
     "a zone that already passes, and the fog and the zone's shadow maps run on both bundles.",
     "Docs/ArtStandards.md LT1. Docs/Project.md's Low, Medium and High tiers are stale (filed).",
     z(M11), ["C14", "A337", "B200", "C328", "C379"]),
    ("LT1c", READ, "The GI never runs at `screenspace_effects` below 2.",
     "Docs/ArtStandards.md LT1; rendering/06-quality-settings.md.", None, ["A430"]),
    ("RD18b", READ, "Water's look comes from the area file's water section, in PoE2's keys, never from a material.",
     "Docs/Studio/tech/rendering_design/06-water.md.", None, ["A326"]),
    ("RG4b", RIG, "A fight area is lit across the whole of the regular size Docs/ArtStandards.md §1 gives it.",
     "Docs/ArtStandards.md §1 (\"regular fight areas\") sets the size; the key and the pools are planned for all of it.",
     None, ["A32"]),
    ("RG2f", RIG, "Nothing in a zone's lighting is baked: a runtime layout leaves nothing to bake between tiles, and the "
     "zone's ambient is its area's cubes, with no gradient ambient, `RenderSettings` ambient, room bounce light, room "
     "reflection or baked probe.",
     "Docs/ArtStandards.md LT9; rendering_design/04-area-lights-shadows.md §4.2 retires them, and PoE2 has no static "
     "bake. Docs/Project.md still names RoomBounce and BounceLights (filed).", None, ["B166", "C247", "B13"]),
    ("RG7b", RIG, "A light the game has not flagged as PoE2's (a scene-view or preview light) keeps URP's own falloff.",
     "rendering_design/04-area-lights-shadows.md §4.3 G (attenuation.y 0).", None, ["C212"]),
    ("RG7c", RIG, "Our photometric profile rows are our own, flat until lighting authors them, and the row "
     "`PhotometricProfiles.ShadowFlagProfile` names is reserved as a point light's shadow flag.",
     "rendering_design/04-area-lights-shadows.md §4.3 H; PhotometricProfiles.cs.", None, ["C222"]),
    ("LT10b", RIG, "An effect's light is a `Lights` block of its own object, in the same gather as every other light on "
     "both bundles; there is no effect-light pool.",
     "Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md retires EmissiveLightPool. "
     "Tools/perf/perf_budgets.json's pooled_lights_lit and Docs/Project.md still describe it (filed).",
     None, ["A120", "A319", "B46", "B12", "B162", "A418"]),
    ("LT10c", RIG, "An effect's light never casts a shadow.",
     "Docs/ArtStandards.md LT10; Docs/Engineering.md §10.", None, ["A176", "C34", "A418"]),
    ("LT10d", RIG, "Every light is the area's sun, the player's light or a light of an object's `Lights` block, all drawn by "
     "one gather whose report lists every block light; a `directional_limited` light is cut to its volume, and there are "
     "no area lights.",
     "Docs/ArtStandards.md LT10 and LT16; LightGather.cs (WriteReport); rendering_differences.md 4-D10. "
     "04-area-lights-shadows.md's \"parsed and not drawn\" is stale (filed).",
     None, ["C33", "C346", "A157", "C205"]),
    ("RG14d", RIG, "A point light carrying RG7c's shadow flag casts as the one downward spot rendering_differences.md "
     "4-D09 gives it, where PoE2 has a paraboloid map.",
     "rendering_differences.md 4-D09.", None, ["A170", "C231"]),
    ("RG14e", RIG, "Shadows are PoE2's on both bundles: its pick, its sun fit (lighting sets the sun's angles and fit keys, "
     "and a caster past `cam_extra_z` casts nothing), its filtered read (the sun's softness is the area's `penumbra_*` "
     "keys, never URP's soft-shadow qualities, and URP's bias is unused), the bent-normal contact shadow and the "
     "screen-space march; a spot's map takes PoE2's near plane, and a cut or opening material carries `ArpgShadowHole`.",
     "rendering_design/04-area-lights-shadows.md and 02-materials.md; rendering_differences.md 4-D21; "
     "rendering/09-shadows.md §9.3 and §9.5 (a spot's near plane from its range); Docs/ArtStandards.md LT10.",
     None, ["B175", "B182", "A179", "B186", "C236", "C230"]),
    ("RG17c", RIG, "The player's light has no shadow map on either bundle: PoE2's screen-space march shadows it on channel "
     "0, at PlayerLightMath.cs's distance threshold.",
     "Docs/ArtStandards.md §3, \"The player's light\" (D-798 \"1d\"); rendering/08-lights.md. perf_budgets.json's "
     "player-light map, rendering_differences.md 4-D19 and rendering_design.md's D-631 row are stale (filed).",
     None, ["A189", "A395", "A410", "C28", "C235", "C237"]),
    ("RG17d", RIG, "A dark zone is lit against the player's own light at the light radius stat's base value, and no zone "
     "needs a bonus to read.",
     "Docs/ArtStandards.md §3, \"The player's light\" (ruled in the same review); the light's range, strength and colour "
     "are George's call.",
     z("player light pair"), ["A181", "C27", "C382", "B243"]),
    ("RG17e", RIG, "The player's light is PoE2's: its radius is driven by the light radius stat from PoE2's base, as "
     "PlayerLightMath.cs builds it from rendering/08-lights.md.",
     "Docs/ArtStandards.md §3, \"The player's light\" (D-491); 08-lights.md holds the blindness ramp and the colour's half.",
     None, ["B258", "B242"]),
    ("LT16a", RIG, "A zone's lighting is data in PoE2's keys and units: its area file, its objects' `Lights` blocks (each "
     "`<object>.lights.json` beside its prefab, environment art's prop with lighting's values) and its light-only objects, "
     "read by the lit scene's loaders, never lights placed by hand in a scene.",
     "Docs/ArtStandards.md LT16 and LT10; Docs/Engineering.md §7; rendering_design/04-area-lights-shadows.md §4.3 F and "
     "§4.6 (AreaFileReader, AreaBlender, EnvironmentSettings, ObjectLights, LightGather); AreaSchema.cs and "
     "rendering/tables/area-keys.csv.",
     None, ["C7", "C50", "C299", "A36", "B252", "C187", "C370", "C431", "C432", "C366", "B221", "A3"]),
    ("LT16b", RIG, "What lighting needs from another craft is stated as a need with its measurement, never made as an edit.",
     "Docs/ArtStandards.md LT16.", J, ["C358"]),
    ("LT16c", RIG, "A zone's area file and its cubes live under Assets/Game/Art/Areas/<zone>/ (the cubes in Cubemaps/, in Git "
     "LFS), imported by AreaFileImporter; light_objects.json is version 2, and lighting_rig.json is retired.",
     "rendering_design/04-area-lights-shadows.md and 05-gi-fog.md; FeatureLights.cs; .gitattributes.",
     None, ["C323", "C435"]),
    ("LT18h", LADDER, "Sky light through an opening is the only fixed light that may match or beat the player's light.",
     "Docs/ArtStandards.md LT18.", z("foot share"), ["A83"]),
    ("LT18i", LADDER, "Lit surfaces stay under the characters' brightest; a mass of candles' foot is the one exception.",
     "Docs/ArtStandards.md LT18 (D-738). EA3's \"nothing environmental brighter than the characters' brightest\" has no "
     "exception for it (environment art's; filed).", z(M7), ["A89"]),
    ("LB1a", BUDGET, "The gather has no cap per screen, no priority and no fade: a screen's lights cost milliseconds, never "
     "a count.",
     "Docs/ArtStandards.md LT10 (\"no cap or priority\"); rendering/08-lights.md §8.5. Tools/perf/perf_budgets.json's "
     "own_lights_lit and pooled_lights_lit caps are stale (filed).", z(GATHER), ["A80", "A398"]),
    ("LB1b", BUDGET, "The gather turns on at most LightGatherRule.cs's DynamicCap of dynamic lights (spots and "
     "shadow-flagged points, counted first) and its TiledCap less those as tiled point lights, in the order they come, on "
     "both bundles; a zone fails when either list runs past its end.",
     "rendering/08-lights.md §8.5 (PoE2's tiled and dynamic lists); LightGatherRule.cs; rendering-ledger R-611; "
     "Docs/ArtStandards.md LT10.", z(GATHER), ["A391", "A392", "C215", "A428"]),
    ("LB2a", BUDGET, "Shadow maps are picked as PoE2's pick does (rendering/09-shadows.md §9.3): its number a frame, the "
     "sun's first, then by type and score, with no hysteresis or fade, the same on both bundles; a zone's lights keep "
     "their maps on Low, at the smaller size Low's atlas gives.",
     "Docs/ArtStandards.md LT10 and \"A zone's lights keep their shadows on Low\" (D-798 \"1e\"); "
     "04-area-lights-shadows.md. perf_budgets.json's shadowed_lights and shadow_maps by tier, rendering_differences.md "
     "4-D22 and ShadowPickTests are stale (filed).", z(GATHER), ["A393", "A406", "B184", "B176", "C229"]),
    ("LB2b", BUDGET, "Low's `light_quality` is 0, so a light whose `usage_frequency` is above 0 is dropped on Low; only "
     "`light_quality` and the shadow maps' size differ between the bundles' lighting.",
     "Docs/ArtStandards.md §3 (D-798 \"1a\", \"1e\"); rendering/06-quality-settings.md §6.1; 08-lights.md §8.5. "
     "03-device-options-post.md's light_quality 2 in every bundle is stale (filed).", None, ["C504"]),
    ("LB7a", BUDGET, "Lighting's GPU lines are held to Tools/perf/perf_budgets.json's costs, a line past its warn_margin "
     "failing, with a juiced pack above its frame-rate floor.",
     "Tools/perf/perf_budgets.json (ScreenSpaceShadows, ScreenspaceFog, GlobalIllumination, warn_margin, juiced); the sun "
     "map's and post's lines are technical art's budgets.md and not yet in it (filed).", J, ["A400", "A401", "A429"]),
    ("AT1d", AIR, "Fog lowers contrast behind characters, never on them.", "Docs/ArtStandards.md LT12.", z(M5), ["C35", "C350"]),
    ("AT4f", AIR, "A zone's atmosphere is PoE2's screen-space fog alone (the area's `screenspace_fog` keys and the weather "
     "attachment `area.player_environment_ao` names), drawn on both bundles and lit by every light with the area's cubes "
     "and an ambient colour; URP's distance fog, the volumetric haze and its presets, shaft cards and mist sheets are "
     "retired, and mist is the fog's attachment or an effect's fog card.",
     "Docs/ArtStandards.md LT12; rendering_design/05-gi-fog.md (D2h, 5-D11); rendering-ledger R-665.",
     None, ["C36", "A434", "A450", "A485", "C502", "C192", "C258", "A443", "C253", "A462", "C260", "C350", "B214"]),
    ("AT9b", AIR, "A zone has one fixed look: no day-and-night or weather states.",
     "Docs/ArtStandards.md §3, \"One fixed look per zone\" (ruled in the same review); time of day and weather are "
     "George's call.", None, ["A469", "B260"]),
    ("AT9c", AIR, "The ground's wetness is the frame's wetness target (`_ArpgWetnessTex`) alone, never a float set for a mood.",
     "rendering_design/06-water.md (_ArpgWetness retires).", None, ["A475", "C190"]),
    ("GI0a", GI, "The game's GI is PoE2's screen-space radiance cascades on the Default bundle (`screenspace_effects` 2) "
     "only, feeding the surfaces' diffuse, and every surface lit through `UniversalFragmentPBR` writes its second output "
     "unless it opts out; Low's indirect light is the area's diffuse cube with the material's occlusion, as PoE2's GI-off.",
     "Docs/ArtStandards.md LT1; rendering_design/05-gi-fog.md (D2g) and 02-materials.md; rendering-ledger R-639, R-644.",
     None, ["B1", "B22", "B104", "B196", "B11", "B108"]),
    ("GI1b", GI, "URP shaders that don't light through `UniversalFragmentPBR` take the area's diffuse cube as their ambient "
     "probe and its specular as their reflection, times `env_brightness`.",
     "rendering_differences.md 4-D15; AreaEnvironment.cs.", None, ["C246"]),
    ("GI3b", GI, "A large fire's bounce is the cascades', never a second light placed under it.",
     "rendering_design/05-gi-fog.md; 04-area-lights-shadows.md §4.2 retires BounceLights. Docs/Project.md is stale "
     "(filed).", None, ["B30"]),
    ("GI7b", GI, "Occlusion is the materials' AO, the contact shadow, the shadow maps and the GI's visibility: there is no "
     "SSAO on either bundle.",
     "rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689); 02-materials.md. Docs/Project.md's "
     "SSAO on PC_Renderer is stale (filed).", None, ["B43", "B180", "C251", "B13"]),
    ("GI19b", GI, "Every reflection is the area's specular cube and the lights' highlights, with no reflection probe; URP's "
     "screen-space reflections are retired.",
     "rendering_design/01-frame.md D1 (1-L2). The rendering ledger's R-567 still keeps SSR as a stand-in (filed).",
     None, ["C252", "C130"]),
    ("GR1a", GRADE, "The post chain is PoE2's and project-wide, driven by the area file: a zone sets only its "
     "`camera.exposure`, `post_processing` and `post_transform`, the player's options set the rest, and no Volume draws "
     "any of it.",
     "Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md. Docs/Project.md's PP_Game and PP_Showcase "
     "are stale (filed).", None, ["B362", "C262", "B214", "C367"]),
    ("LT13b", GRADE, "A zone's look is its area file over PoE2's defaults; a place that differs is a region, sector or "
     "marker and an event's look a timed override, blended by PoE2's rule (AreaBlender, AreaRegion, AreaMixer, "
     "EnvironmentMarker); no Volume profile carries a zone's look.",
     "Docs/ArtStandards.md LT13 and LT16; rendering_design/04-area-lights-shadows.md §4.2, §4.3 and §4.6. "
     "Docs/Project.md's volume profiles and haze presets are stale (filed).",
     None, ["C352", "B164", "B367", "C436", "C268", "B371"]),
    ("GR2e", GRADE, "Lighting's area keys sit in lighting's own fragment of the zone's master file (.tsi): `Environment`, "
     "`EnvironmentN`, `EnvironmentSector`, `EnvironmentPreload` and `EnvMargin`.",
     "Docs/Reference/PoE2/zone-generation-design.md §3.2.", None, ["B375"]),
    ("GR5b", GRADE, "There is no tone curve: tonemapping is None, linear HDR with a clip at the encode, as "
     "PostChainRenderTests reads it.",
     "Docs/ArtStandards.md §3 (\"None\", George, 17 Nov 2026, D-689); rendering_design/03-device-options-post.md.",
     None, ["B389", "C265", "B392"]),
    ("ME17", MEASURE, "The game camera is PoE2's, its pose GameCameraPose's (rendering_design/01-frame.md); an area's "
     "`near_plane` and `far_plane` set its planes, PoE2's defaults when absent, and the planes cull surfaces, never lights: "
     "the gather keeps a light while its range's bounds meet the view.",
     "DECISIONS.md D-596; Docs/ArtStandards.md EA22; 01-frame.md (TheCameraTakesTheAreaPlanes); rendering/08-lights.md §8.5.",
     None, ["A22", "B265", "B382", "B268", "C446", "C217"]),
]

# The records in George's own words, added to lighting at once. None is: every record's words were a session's, so each
# is proposed (t-4nu5).
GEORGE: set[str] = set()

# Rules for other roles' areas: proposed, in force once George accepts each and this task lands.  (area, text, why, rows)
PROPOSALS = [
    ("zones", "Tall masses stand north and east of a play space, and its camera side is low.",
     "The camera looks north-east (yaw 45°); a mass on the camera side hides the fight, and a key from the far side rims "
     "characters with shadows falling toward the camera (lighting's RG3, level design's N9).",
     ["A23", "C173"]),
    ("rendering", "Every rendering switch reads the option it means, never a bundle's name.",
     "Docs/Studio/tech/rendering_design/03-device-options-post.md retires RenderTier for each caller reading its option "
     "(technical art's quality-tiers ruling G1).",
     ["B9", "A388"]),
    ("rendering", "The GI's cost at the recommended GPU is held to Tools/perf/perf_budgets.json's GlobalIllumination line and its target.",
     "Measured +0.37 to +0.47 ms on an RTX 5070 Ti, 1.10 to 1.42 at the recommended GPU; the line was technical art's "
     "budgets.md before perf_budgets.json carried it.",
     ["B16"]),
    ("rendering", "URP's local shadow atlas of size S holds the three local maps beside the sun's "
     "(`shadow_atlas_scale` 1, `shadow_maps_dropped` 0).",
     "PoE2 picks four maps a frame (rendering/09-shadows.md §9.3); a dropped map is a light a read may depend on.",
     ["C233"]),
    ("rendering", "Shadow casters in view are held to Tools/perf/perf_budgets.json's caster line, plus one per monster.",
     "Tools/perf/perf_budgets.json holds the line with no term for monsters; without one a pack's own casters spend the zone's "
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
    ("rendering", "The display options come in two bundles, Default (PoE2's PC defaults) and Low (PoE2's Steam Deck "
     "block, with Water Detail Low), each with the upscaler 03-device-options-post.md gives it, and there are no quality "
     "tiers.",
     "Docs/ArtStandards.md §3's header and LT1 (D-798 \"1a\"); rendering_design/03-device-options-post.md and "
     "vendor_upscalers.md. Tools/perf/perf_budgets.json is still keyed Low, Medium and High (filed).",
     ["C204", "A387", "B298"]),
    ("rendering", "The game camera ships SMAA ULTRA, with no TAA and motion blur off.",
     "rendering_differences.md (SMAA ULTRA) and 03-device-options-post.md (RenderOptionsSetupTests: no TAA); "
     "Docs/Project.md's \"URP, Forward+, TAA\" is stale (filed).",
     ["B116", "B216"]),
]
