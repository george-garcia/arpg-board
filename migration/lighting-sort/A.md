# Lighting skill sort, part A: rig, readability, budget, atmosphere

Sorted from /home/george/dev/arpg-board/skills/lighting/references/{rig,readability,budget,atmosphere}.md, 8 Dec 2026.
Read only; nothing in the skill or the game was changed.

Short names used in the Home and "In the game today" columns:
- **AS** = /home/george/dev/ARPG/Docs/ArtStandards.md (§3 is lighting, LT1-LT18 and the "Ruled in the same review" rows)
- **rendering/**, **zone-generation/**, **monsters/** = folders under /home/george/dev/ARPG/Docs/Reference/PoE2/; **rendering.md**, **zone-generation-design.md**, **rendering-ledger.md** sit in that folder too
- **DEC** = /home/george/dev/ARPG/Docs/Studio/DECISIONS.md
- **rendering_design/** = /home/george/dev/ARPG/Docs/Studio/tech/rendering_design/
- **perf_budgets.json** = /home/george/dev/ARPG/Tools/perf/perf_budgets.json (the budget sheet the perf harness reads)
- "data: <file>" names a file under /home/george/dev/ARPG/ that the game or its tests read (C# constants count as data here)
- "same (partial)" means the game page says part of it; it is counted under "same" below and listed separately
- Where a row has DEC as its only game source, it is "same" for the decision log and missing from AS §3

## Summary

**Rows per kind**

| File | poe2 | rule | craft | why | process | Total |
|---|---:|---:|---:|---:|---:|---:|
| references/rig.md | 49 | 91 | 26 | 23 | 11 | 200 |
| references/readability.md | 15 | 66 | 38 | 54 | 12 | 185 |
| references/budget.md | 10 | 25 | 6 | 2 | 5 | 48 |
| references/atmosphere.md | 18 | 21 | 7 | 7 | 2 | 55 |
| **All four** | 92 | 203 | 77 | 86 | 30 | 488 |

**Rule rows by "enforced by"**

| File | data check | measured | judged |
|---|---:|---:|---:|
| references/rig.md | 51 | 31 | 9 |
| references/readability.md | 11 | 35 | 20 |
| references/budget.md | 12 | 13 | 0 |
| references/atmosphere.md | 12 | 6 | 3 |
| **All four** | 86 | 85 | 32 |

**Rule rows by "in the game today"**

| File | same | of which partial | differs | missing |
|---|---:|---:|---:|---:|
| references/rig.md | 51 | 10 | 6 | 34 |
| references/readability.md | 31 | 5 | 2 | 33 |
| references/budget.md | 12 | 2 | 8 | 5 |
| references/atmosphere.md | 11 | 2 | 0 | 10 |
| **All four** | 105 | 19 | 16 | 82 |

(poe2 rows, for comparison: rig.md same 35, missing 11, differs 2, same (partial) 1; readability.md missing 7, same 7, same (partial) 1; budget.md same 10; atmosphere.md same 14, missing 3, same (partial) 1.)

**The ten most important differences between the skill and a game page**

| # | Where | The skill says | The game page says |
|---|---|---|---|
| 1 | rig.md RG5a step 3 | Small flames light their foot at PoE2's share: wall torch about 2.00, lantern 1.36, single floor candle 0.74, floor cluster 2.09 of the player's light | AS §3 LT18: "torches, lanterns and wall lamps about the player's light, a mass of candles ... about twice ..., a single candle about a quarter" |
| 2 | rig.md RG5 wall lamp | Colour and radius are PoE2's wall torch's, so its foot stands at 2.00 of the player's light | AS §3 LT18: wall lamps "about the player's light" |
| 3 | rig.md RG5a reference medians | At channel 1: every torch 2.10, every brazier 2.72, church racks 1.61, every candle 0.39; single crypt candles 0.74 | DEC D-716 (cited by LT18): torches 1.37, lanterns 0.93, braziers 1.02, lamps 0.61, candles 0.27 (the old falloff) |
| 4 | budget.md Lines; tech check | Four shadow maps a frame on both bundles (2,048 of 4,096 on Default, 1,024 of 2,048 on Low); more than four fails | perf_budgets.json: shadowed_lights Low 1, Medium 3, High 4; shadow_maps Low 6, Medium 8, High 9 |
| 5 | budget.md LB2a; rig.md RG17 | The player's light has no shadow map on either bundle; its shadow is the screen-space march | perf_budgets.json "_lights": "1 light and 6 maps on Low (the player's point light alone)" |
| 6 | budget.md Lines | No cap per screen, no priority, no fade; cost judged in milliseconds, never a count | perf_budgets.json: own_lights_lit and visible_own_lights 12/24/32, "All of them are caps" |
| 7 | rig.md RG6; readability.md RD16; budget.md LB4 | No effect-light pool: every effect carries its own Lights block in the one gather | perf_budgets.json: pooled_lights_lit 4/8/12 (EmissiveLightPool) |
| 8 | budget.md Intro | Two bundles, Default and Low; no quality tiers | perf_budgets.json keyed by Low, Medium and High tiers throughout |
| 9 | rig.md RG5 wall lamp | Wall held to the value band: "EA3: no lighter than the floor; PoE2's 1.2 to 2.0 times" (PoE2's walls 1.2-2.0 times the floor) | AS §2 EA3: floor p50 at least 10% above edge p50 (walls darker than the floor) |
| 10 | readability.md RD3 | A lit non-walkable edge (lava, fog bank, lit mist) may sit above the floor as a planned exception | AS §2 EA3: floor lighter than edges, no exception |

Also differing, below the ten: budget.md's GPU lines (sun's map 1.2 ms, other maps 0.3, post 1.2) against perf_budgets.json (LocalLightShadows Medium 0.6, High 1.2; no sun-map or post line); rig.md RG12's defined review rig against AS §2 EA16/EA27's undefined "basic light"; and AS §3 LT18's numbers trail the decisions D-731/D-737/D-738 that came after D-716.

Notes on the sort:
- PoE2 measurements taken from George's stills and clips (points, ratios) are sorted as **why**, since they are evidence for a rule; qualitative PoE2 behaviour seen in footage (for example "the Cisterns have no torch") is **poe2** with "no page yet", as /home/george/dev/ARPG/Docs/Reference/PoE2/ holds client readings only.
- Many PoE2 file readings the skill rests on (the lamp shares, the wall torch's 1.38 m and 0.40 m, the 27 checkpoint lights, Flame Wall's and Orb of Storms' lights, fire's black body, the 517 of 531 cube files, the 79 of 101 sun directions) have no page under Docs/Reference/PoE2/; several appear only in DEC or in Docs/Studio/research/.
- AS §3's own header says "Numbers stay in the skill (references/metrics.md)": most rule rows marked "missing" are the numbers and checks that header left in the skill.


## references/rig.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | A rig is never lights placed by hand: it is the area file, objects' Lights blocks and light-only objects hung on named layout features. | rule | lighting rules page (LT16) | data check | same: AS §3 LT16 |
| Intro | PoE2's area file (.env) is a key set: sun, clouds, player light, cubes, GI, fog, post. | poe2 | rendering/07-area-settings.md §7.1-7.2 |  | same: 07-area-settings §7.2 |
| Intro | Our area file uses PoE2's keys (149 rows of area-keys.csv), units and defaults, blended by PoE2's rule. | rule | data: Assets/Game/Core/World/Area/AreaSchema.cs | data check | same: AreaSchema.cs, rendering/tables/area-keys.csv, LT13 |
| Intro | The area file is lighting's; its water section and ground_scale/ground_scroll are environment art's values. | process | drop |  |  |
| Intro | Camera planes 0.75 m and 30 m cull surfaces, not lights; a light is kept while its range bounds meet the view. | poe2 | rendering.md (camera: near 75, far 3000) and 08-lights.md §8.5 |  | same: rendering.md l.233 (near 75, far 3000); 08-lights §8.5 |
| Intro | Pointers to the worked example (poe2_lights_example.env, PoE2LightsExample.unity), toolbox.md and budget.md. | craft | skill |  |  |
| RG1 | One key per zone: the area's directional_light; its direction belongs to the zone, never a tile. | rule | lighting rules page (LT9) | data check | same: AS §3 LT9 |
| RG1 | PoE2's sun keys: colour, multiplier (exists while above 1e-5), desaturation, phi, theta, shadows_enabled, cinematic_mode, cam_*, penumbra_*. | poe2 | rendering/07-area-settings.md §7.2 |  | same: 07-area-settings §7.2 (1e-5); data: AreaSunMath.cs MinimumMultiplier 1e-5 |
| RG1 | A block's directional_limited is read and not drawn, so no prop carries a key. | rule | lighting rules page | data check | missing (08-lights §8.1 says PoE2 draws it; no game page says ours does not) |
| RG1 check | Area file has one directional_light section; no tile prefab holds a directional light; no block a directional_limited. | rule | lighting rules page (LT9) | data check | same: LT9 (check not written there) |
| RG2 | Nothing direction-dependent rides on a tile: only lights that look the same when the tile turns (block lights on mounts, local emissives, baked AO, lamps inside). | rule | lighting rules page (LT9) | measured | same: AS §3 LT9 |
| RG2 | PoE2 lays rooms, tiles, graphs at orientation 0-7: 1-3 quarter turns, 4-7 mirrored; headings reflected 2π−a, flip toggled. | poe2 | zone-generation/01-pipeline.md §8; 17-doodads-and-client-finish.md |  | same: zone-generation/17-doodads-and-client-finish.md l.47; 01-pipeline §8 |
| RG2 | A handed light (tipped spot, one-sided block) must look right mirrored as well as turned. | rule | lighting rules page (LT9) | measured | missing (LT9 does not mention mirroring) |
| RG2 | PoE2 masks a tile sub-object or room object by orientation; two object classes keep an object only in one half-turn of heading. | poe2 | zone-generation/23-object-spawning-and-stamping.md §1.3; 05-tiles-edges-ground.md |  | same: 23-object-spawning §1.3, 05-tiles-edges-ground l.136 |
| RG2 | Mask lists are environment art's files; lighting states which row it needs masked. | process | drop |  |  |
| RG2 | Culverts test turned one lit tile eight ways: point light and straight-down opening safe; a tilted opening moved its pool round its grate. | why | RG2 / LT9 |  |  |
| RG2 | A tilted shaft is the zone's: a light-only object placed after layout, its direction in world terms beside the sun's. | rule | lighting rules page (LT9) | data check | same in part: LT9 (shaft case not named) |
| RG2 | A spot tilted in its own prop's frame (a hooded lamp) is not a direction; the rule covers light claiming the zone's sky. | rule | lighting rules page | judged | missing |
| RG2 check | Light one tile, capture all eight orientations (previews.py sheet), compare; whatever changes beyond key shading moves to the zone. | craft | skill |  |  |
| RG3 | PoE2's phi/theta are world radians on x east, y north, z down; light travels (−cosθ sinφ, −sinθ sinφ, −cosφ); θ bearing from east toward north. | poe2 | rendering/07-area-settings.md §7.2 |  | same: 07-area-settings §7.2 l.64 (radians; defaults 3π/4, 7π/4) |
| RG3 | PoE2's camera sits south-west looking north-east (yaw 45°), 48.71° above ground; camera.z_rotation turns it and the player light's offset. | poe2 | rendering.md (camera) |  | same: rendering.md l.103, l.233 |
| RG3 | The game's camera is PoE2's camera angle. | rule | lighting rules page (or camera page); data: game camera | data check | same: DEC D-596; AS EA22 (48.71°) |
| RG3 | Tall masses stand north and east; the camera side is low (level design N9). | rule | level design rules (not lighting); lighting rules page cites it | data check | missing (AS §1 does not state it) |
| RG3 | Bearing table: key behind camera flat; far side rims, shadows toward camera; side far models form; side near weak separation (untested reasoning). | craft | skill |  |  |
| RG3 | Worked conversion: a key from the north-east at 65° up is φ 2.7053, θ 0.7854. | craft | skill |  |  |
| RG3 | Keep the key at least 45° off the camera's look; overhead (φ π) is 41° off, near-flat; test with a grey sphere (Sánchez). | craft | skill |  |  |
| RG3 | Choose direction from captures: fight area and corridor, four or more bearings, two elevations, two seeds; measure M2, M5, M8. | craft | skill |  |  |
| RG3 | The key's pick is the director's call where it changes the look; direction goes in targets §4. | process | drop |  |  |
| RG3 | PoE2's keys are low and mostly far side: in 79 of 101 campaign directions shadows fall toward the camera (PM27). | poe2 | no page yet (07-area-settings has keys, not the census) |  | missing (only research H_poe2_area_settings H19) |
| RG3 check | Targets §4 names φ, θ, bearing and elevation, and links the comparison sheet. | craft | skill |  |  |
| RG4 | Shadow length is h ÷ tan(elevation): a 4 m wall throws 6.4 m at 32°, about 15 m at 15°; a low key spreads the sun map's texels. | craft | skill |  |  |
| RG4 | A fight area is 15 m across. | rule | AS §1 (level design) | data check | same: AS §1 "regular fight areas 15 m" |
| RG4 | PoE2's sun map is one map fitted to the view's slab every frame. | poe2 | rendering/09-shadows.md §9.4 |  | same: 09-shadows §9.4 |
| RG4 check | At the chosen elevation no fight area on any tested seed is more than half in one mass's shadow, unless targets ask. | rule | lighting rules page | measured | missing |
| RG5 | Lighting writes every prop's light; environment art names its mounts (EA27); the prop is env art's, values lighting's. | process | drop |  |  |
| RG5 | A prop's light is its Lights block, <object>.lights.json beside its prefab, in PoE2's keys and units. | rule | lighting rules page (LT16) | data check | same: AS §3 LT16, LT10 |
| RG5 | PoE2 Lights block keys (light, bone_name, casts_shadow, profile, usage_frequency, style...) and states; every state starts from defaults, not the state before. | poe2 | rendering/08-lights.md §8.4, §8.7 |  | same: 08-lights §8.4, §8.7 |
| RG5 | LightSocket_<kind> empties stay on the prop as mounts named by bone_name; the kind suffix picks nothing. | rule | lighting rules page (with EA27) | data check | same in part: AS §2 EA27 (sockets by kind) |
| RG5 kinds | candle: no block light, flame and bloom only; a cluster of five or more may share one small point light; never a map. | rule | lighting rules page (LT18) | data check | missing (LT18 has the ladder, not the kinds table) |
| RG5 kinds | torch: point_light, warm, small (ladder step 3); never a map. | rule | lighting rules page (LT18) | data check | same in part: LT18 step 3 |
| RG5 kinds | brazier: point_light, warm, pool about 3 m in reach, under the player's light (step 2); never a map. | rule | lighting rules page (LT18) | measured | same in part: LT18 ("local pool under it"; no 3 m) |
| RG5 kinds | lantern: point_light hung at PoE2 lanterns' height, about 2.5 m, or on a wall; never a map. | rule | lighting rules page (LT18) | data check | same: DEC D-737 (2.51 m); not in AS §3 |
| RG5 kinds | opening: spot_light, cool or sun's colour; its pattern is its piece's shadow; casts_shadow while the pick keeps it. | rule | lighting rules page (LT18 step 1) | data check | same in part: LT18 step 1, LT10 |
| RG5 kinds | glow: none by default (emissive and bloom); a large patch may take one soft point light; never a map. | rule | lighting rules page | data check | missing |
| RG5 kinds | beacon: source bright in the reserved hue; small point light as tint, no pool (step 4); never a map. | rule | lighting rules page (LT5, LT18) | measured | same: LT18 step 4, LT5 |
| RG5 kinds | exit: spot_light, sun's colour, stronger than the zone's opening (three times in the Culverts test), with a shape or visible cause. | rule | lighting rules page | measured | missing |
| RG5 | Values per kind are set per zone in the lighting spec §2 and its blocks; the table fixes only names. | process | drop |  |  |
| RG5 | PoE2's Lights block has no cookie key. | poe2 | rendering/08-lights.md §8.4 |  | same: 08-lights §8.4 key table (no cookie) |
| RG5 | An opening's floor bars are its piece's own shadow, drawn only while the pick gives its spot a map. | craft | skill |  |  |
| RG5 | PoE2's Cisterns: most grate pools white, some amber (ExileCon 2026 Act 5 gameplay). | poe2 | no page yet (footage) |  | missing |
| RG5 | A zone may run a warm opening where its targets give the space above a warm source. | rule | lighting rules page | judged | missing |
| RG5 | A practical is a pool only where the key leaves room for one. | craft | skill |  |  |
| RG5 | Diablo IV brazier adds nothing by day (42.7 beside and away); at night a pool about eight character heights across; pairs 2-5 heights apart. | why | RG5 practical-pool craft |  |  |
| RG5 | An opening's beam must clear every blocker between grate and pool: aim straight down or keep the pool a wall-shadow length plus radius clear. | craft | skill |  |  |
| RG5 | An opening's pool stays its own half-width clear of every tall blocker (place.py checks). | rule | lighting rules page | data check | missing |
| RG5 | Culverts test: two grates 0.8 m from a 5 m block lit its top about twelve times the floor; placeholder read 45 against 40. | why | RG5 pool-clearance rule |  |  |
| RG5 | A zone may add kinds where a space needs a source no other has; a zone kind names the kind it descends from. | rule | lighting rules page | data check | missing |
| RG5 | Culverts round 3 added window (wider cone, twice a grate) and candle_mass (cluster, one small warm light). | why | RG5 zone-kinds rule |  |  |
| RG5 wall lamp | A wall lamp is a bare point light, as PoE2's are, hung 0.40 m off its wall; the wall takes its light. | rule | lighting rules page | data check | same: DEC D-730; not in AS §3 |
| RG5 wall lamp | PoE2: 152 lights in 150 torch/lantern/lamp/sconce/brazier/candle files, all point lights, none sets casts_shadow. | poe2 | rendering/08-lights.md §8.4 |  | same: rendering-ledger.md R-010i; 08-lights §8.4 (no page states the 152 directly) |
| RG5 wall lamp | PoE2: casts_shadow applies only to spot and directional lights; a point light gets a map only with profile 42 (three Vaal sun lights). | poe2 | rendering/08-lights.md §8.4 |  | same: 08-lights §8.4 |
| RG5 wall lamp | PoE2's bastille wall torch hangs its light 1.38 m up and 0.40 m off its mount, no hood. | poe2 | no page yet (08-lights §8.4 would fit) |  | missing from Reference (DEC D-730 has 0.40 m) |
| RG5 wall lamp | PoE2 placed-light falloff, channel 1: 1/d² held at a cap of 10 near the source. | poe2 | rendering/08-lights.md §8.2 |  | same: 08-lights §8.2 |
| RG5 wall lamp | At that falloff the 1 × 1 m of wall nearest the flame takes 6.09 times the floor at its foot. | why | RG5 wall-lamp rule |  |  |
| RG5 wall lamp | PoE2: 71 spots under terrain/ are staged lights (character select, previews, boss and entrance fills). | poe2 | no page yet (08-lights §8.4 would fit) |  | missing |
| RG5 wall lamp | Block hangs the light 1.4 m up and 0.40 m off the wall's face on a short bracket; the prop is a bare lamp. | rule | lighting rules page | data check | same in part: DEC D-730 (0.40 m); height missing |
| RG5 wall lamp | Measure the stand-off to the wall's face, not the walk's edge (the test said 0.4 m while hanging 1.08 m). | craft | skill |  |  |
| RG5 wall lamp | Colour and radius are PoE2's wall torch's, so its foot stands at 2.00 of the player's light. | rule | lighting rules page (LT18) | measured | differs: AS §3 LT18 says wall lamps light their foot at "about the player's light" |
| RG5 wall lamp | Its reach is the torch's cutoff M·√(2(r+g+b)): 7.35 m for the bastille torch, rings out to about 5.4 m. | rule | lighting rules page (LT18) | data check | same: LT18 / DEC D-728 (about 5.4 m) |
| RG5 wall lamp | Nothing on the lamp keeps the wall dark: the wall's material does. | rule | lighting rules page (with EA3) | judged | missing |
| RG5 wall lamp | Stand-off barely moves the wall: at 0.40, 0.75, 1.08 m it held 56-73% of the brightest 1%. | why | RG5 wall-material rule |  |  |
| RG5 wall lamp | PoE2's prison dungeon wall's mean linear luminance is 1.2 to 2.0 times its floor's (0.046 against 0.038). | poe2 | no page yet |  | same in DEC D-730 (1.2 to 2.0); no Reference page |
| RG5 wall lamp | Test's placeholder wall answered the lamp 2.6-3.1 times; frame p99 50-54 over the ceiling of 40. | why | RG5 wall-material rule |  |  |
| RG5 wall lamp | A zone on placeholder walls says so in its frame-ceiling row and keeps the lamp. | craft | skill |  |  |
| RG5 wall lamp | The wall's material is held to the value band: EA3 "no lighter than the floor", beside PoE2's 1.2 to 2.0 times. | rule | AS §2 EA3 / lighting rules page | measured | differs: EA3 wants floor p50 at least 10% above edge p50; skill also cites PoE2 walls 1.2-2.0 times the floor |
| RG5 wall lamp | The hood (spot 35° out, 130°/160°) is a departure a zone may argue only where its real wall still reads over the band. | rule | lighting rules page | judged | missing |
| RG5 | A light flat on a wall burns it: put the light where the flame hangs. | craft | skill |  |  |
| RG5 | Culverts round 3: a lamp a hand's width off its wall put the wall at 47 points p99, 54% of the brightest 1%. | why | RG5 craft (light flat on a wall) |  |  |
| RG5 | What the prop's maker needs: mount or light-only object, mount name/height/offset/forward, flame count, reach, where props stand, opening size and bars. | process | drop |  |  |
| RG5 | The gather has no cap per screen; lit props on a screen are a cost in milliseconds, not a count. | rule | lighting rules page (LT10) | measured | same: LT10 ("no cap or priority") |
| RG5 check | Every LightSocket_<kind> named by a bone_name; every block loads; place.py reports no pool on a tall blocker, no light on open floor. | rule | lighting rules page | data check | missing |
| RG5a | The ladder: a map's main light comes from the sun, the moon or the player. | rule | lighting rules page (LT18) | judged | same: AS §3 LT18 |
| RG5a 1 | Sky light through an opening is the only fixed light that may match or beat the player's light. | rule | lighting rules page (LT18) | measured | same: LT18 |
| RG5a 2 | A big open fire gives a local pool about 3 m across its reach, up to roughly the player's light and under it. | rule | lighting rules page (LT18) | measured | same in part: LT18 (no 3 m) |
| RG5a 3 | Small flames and lamps light their foot at PoE2's share: wall torch about 2, lantern 1⅓, single floor candle ¾, floor cluster about 2. | rule | lighting rules page (LT18) | measured | differs: LT18 says torches, lanterns, wall lamps "about the player's light", a single candle "about a quarter" |
| RG5a 3 | Reach follows PoE2's lamps of the kind: candles a metre or two, wall lamp about 5.4 m, lantern as PoE2's at their heights. | rule | lighting rules page (LT18) | measured | same: LT18 (D-728) |
| RG5a 3 | A source bright by nature may read above the characters; what it lights stays under them. | rule | lighting rules page (LT18) | measured | same: LT18 |
| RG5a 4 | Points of interest (chests, waypoints, checkpoints) are bright themselves, above characters, small tint, no real pool. | rule | lighting rules page (LT18) | measured | same: LT18 |
| RG5a | Lit surfaces stay under the characters; a mass of candles' foot is the exception (about twice the player's light). | rule | lighting rules page (LT18) | measured | same: LT18; AS §2 EA3 |
| RG5a | A zone's pools are sky light and the player's light; a warm source is a mark; a warm pool needs a fire big enough. | rule | lighting rules page (LT18) | judged | same in substance: LT18 |
| RG5a | Culverts round 3 massed candles (3.0, 4.5 m reach, 27 points at foot, above the player's pool); round 4 brought them to the ladder. | why | RG5a / LT18 |  |  |
| RG5a | Whether a space gets a fire prop is level design's and environment art's; lighting states the need. | process | drop |  |  |
| RG5a | A small flame asks for no map; it is marched like every tiled point light. | rule | lighting rules page (LT10) | data check | same: LT10 |
| RG5a | Shares are in linear light, foot against the player's feet, floor level off both: e.g. player 25 over 3.5 floor, candle 0.74 about 22, lantern 1.36 about 29. | craft | skill |  |  |
| RG5a | Step 2's "about 3 m" and candles' "a metre or two" are by-eye readings; bands on study frames not yet measured. | why | LT18 (status of its numbers) |  |  |
| RG5a | PoE2 gives every placed light screen-space-shadow channel 1, the player's light channel 0; channel 1 is 1/d² capped at 10 within 0.131 of the radius. | poe2 | rendering/08-lights.md §8.2 |  | same: 08-lights §8.2 (channel; formula, not the 0.131 figure) |
| RG5a | PoE2 shares at the placed-light falloff: bastille wall torch 2.00 (version 1: 1.27). | poe2 | no page yet |  | missing from Reference; LT18 says about 1 |
| RG5a | PoE2's seven lanterns: 1.36 (0.93); five hang from a bone at 2.51 m (deduced); 0.5 m lower or higher gives 2.02 or 0.97. | poe2 | no page yet |  | same in DEC D-737 for 2.51 m; share missing |
| RG5a | Ours hangs where theirs do, 2.51 m up (copy PoE2). | rule | lighting rules page (LT18) | data check | same: DEC D-737 |
| RG5a | PoE2's single crypt floor candles (0.18 to 0.29 m up): 0.74 (0.26). | poe2 | no page yet |  | differs: LT18 and DEC D-716 carry the old "about a quarter" (0.27) |
| RG5a | PoE2's floor candle clusters (0.5-1.3 m across, flames 6-17 cm up): 2.09 (0.91); not the Oriath stands at 2.9 m. | poe2 | no page yet |  | same: LT18 "about twice" (D-738) |
| RG5a | A mass of candles follows PoE2's floor clusters, not every candle. | rule | lighting rules page (LT18) | measured | same: DEC D-731, D-738; LT18 |
| RG5a | PoE2 at channel 1 for reference: every torch 2.10, every brazier 2.72, church racks 1.61, every candle 0.39. | poe2 | no page yet |  | differs: DEC D-716 gives old-falloff medians (torches 1.37, braziers 1.02, candles 0.27) |
| RG5a | A brazier kind is set from its own reading when a zone has one; step 2's "up to roughly the player's light" is the ruling. | rule | lighting rules page (LT18) | measured | same in part: LT18 |
| RG5a | Tile (.tgm) and mesh (.fmt) lights enter no share; a kind with no PoE2 lights of its name takes the nearest name's median. | craft | skill |  |  |
| RG5a | A foot is read without the source's own glow: emissive 0, bloom off. | rule | lighting rules page | measured | same: DEC D-727; not in AS §3 |
| RG5a | PoE2: every environment candle flame material sets its GI multiplier to 0; its bloom adds under half a point at a candle's foot. | poe2 | no page yet (10-global-illumination or 04-materials would fit) |  | same in DEC D-727; no Reference page |
| RG5a | Culverts massed candles lost 1.2 points at foot as emissive went 4.0 to 2.0: two thirds bloom, a third GI. | why | RG5a foot-without-glow rule |  |  |
| RG5a | Read like for like: each kind alone, emissive 0, bloom off, against the same view with no source and the player's light at the same foot. | craft | skill |  |  |
| RG5a | Every block light draws PoE2's falloff (URP patch hunk G), so a block with PoE2's median radius at PoE2's height follows its rings. | rule | lighting rules page | data check | missing (no rules page states it) |
| RG5a | A kind hangs or stands where PoE2's lights of its kind do. | rule | lighting rules page (LT18) | data check | same: DEC D-737 |
| RG5a | Raising a light from 0.9 to 2.51 m cuts its foot five-fold and widens its pool from 3.6 to 7.2 m. | why | RG5a height rule |  |  |
| RG5a | A kind standing lower than PoE2's (massed candles 0.3 m vs 6-17 cm) takes the smallest radius past which rings move under 0.3 points; shortfall said in spec. | rule | lighting rules page | measured | missing |
| RG5a | Culverts lamps were set before block lights drew PoE2's falloff and are still to be derived again. | process | drop |  |  |
| RG5a | A share is read, not carried: set from a capture of foot against player's light on one floor and batch; re-read when ground changes; final once within band. | craft | skill |  |  |
| RG5a | Carried strengths lit their foot at two thirds to four fifths of share; confirming capture landed two kinds 0.4 and 0.9 over, second reset within 0.3. | why | RG5a share-reading craft |  |  |
| RG5a | A foot ring gaining less than the ring beyond is hidden and NOT ASSESSED; lay the masks over the frame first. | craft | skill |  |  |
| RG5a check | Each warm kind's foot within two points of its PoE2 share; reach where its pool falls under a point over the floor round it. | rule | lighting rules page | measured | missing (tolerance not on any game page) |
| RG5a check | PoE2 reach on the test floor: wall torch 5.4 m, lanterns 7.2 m, floor candles 1.8 m, floor clusters 3.6 m. | poe2 | no page yet |  | same in part: DEC D-728 (5.4 m, 1.8 m), D-737 (7.2 m); no Reference page |
| RG6 | Retired: no effect pool and no own light; every light, prop's or effect's, is a block in one gather with no cap per screen. | rule | lighting rules page (LT10) | data check | differs: AS LT10 agrees, but Tools/perf/perf_budgets.json still caps own_lights_lit 12/24/32 and pooled_lights_lit 4/8/12 |
| RG7 | PoE2 point falloff: about 0.2 of colour at M, 0.2(M/d)² past it, at most 10× near, cutoff M√(2Σ/c/), 2.45 M for white; ch1 k 100, ch0 k 7.07; spot linear. | poe2 | rendering/08-lights.md §8.2 |  | same: 08-lights §8.2 (it says 0.15 to 0.2 at M) |
| RG7 | A block point light's radius is its median radius M; its cutoff is its URP range; a PoE2 radius goes into the block as it stands. | rule | lighting rules page | data check | missing (no rules page) |
| RG7 | In URP every pixel inside a light's range pays for it: radius and colour together set reach and cost. | craft | skill |  |  |
| RG7 | PoE2 Flame Wall's light: median radius 300, dim orange, colour sum 0.30, ends at 232 units (1.26 character heights). | poe2 | no page yet (17-effects-in-the-frame would fit) |  | missing |
| RG7 | The director's PoE2 clip shows Flame Wall's light gone by 1.5 character heights. | why | RG7 |  |  |
| RG7 check | Lighting-complexity view at the worst point; a light whose radius can be cut a quarter with no visible change is too wide. | craft | skill |  |  |
| RG8 | An emissive, its bloom and its light are authored as one set; the spec records HDR value, colour and radius, pool hue together. | rule | lighting rules page (LT11) | judged | same: AS §3 LT11 |
| RG8 | The light alone sets the pool, the emissive the source's look; strength set with emissive 0 and bloom off. | rule | lighting rules page | measured | same: DEC D-727 |
| RG8 | PoE2's GI takes a surface's emission times 20 (ours on Default the same). | poe2 | rendering/10-global-illumination.md §10.1, §10.5.1 |  | same: 10-global-illumination l.23, l.189 |
| RG8 | Bloom spread 1.2 points over the Culverts 0.5 m candle mass's foot between emissive 4 and 2. | why | RG8 |  |  |
| RG8 | Lights have no rendering layers, so no fixture-only "core" light; a prop dead beside its glow is its material's to fix. | rule | lighting rules page (LT6) | data check | same: LT6 (no layers) |
| RG8 | An emissive in a reserved hue stays low enough to keep its hue. | rule | lighting rules page | measured | missing |
| RG8 | Checkpoint lamp at 5× (0.12, 0.38, 1.0) read pale cyan, chroma gap 8 vs band 15; at 1.5× (0.05, 0.25, 1.0), light 2 to 3, won 23 and 18. | why | RG8 reserved-hue rule |  |  |
| RG8 | With no tone curve a warm emissive over 2 turns yellow; flame kinds sit at 2.0. | rule | lighting rules page | data check | missing |
| RG8 | Round 6 under tonemapping None: flames at 3 and 4 went lemon (Lab hue 94-99 vs 84-86); a blue beacon at 1.5 gained chroma 43 to 58. | why | RG8 warm-emissive rule |  |  |
| RG8 | PoE2's chain: tone mapping colour × max(1, exposure), linear, no shoulder; grade keeps hue by l = max(R, G, B, 1); output clips each channel. | poe2 | rendering/12-post.md §12.9 |  | same: 12-post §12.9; DEC D-689 (Tonemapping None) |
| RG8 | PoE2 fire glows by black body, about twice white at 3,000 K; burnt grass and ground go nearly black, 3%. | poe2 | no page yet (17-effects-in-the-frame or 14-ground-and-grass would fit) |  | missing from Reference (research technical-art G item 21) |
| RG8 | A fire kind's emissive sits at about 2 and blooms; its scorch is near black and environment art's or the effect's, never a darker light. | rule | lighting rules page | data check | missing |
| RG8 check | Emission off: pool still where the source is; lights off, emission on: source still reads as the cause; a torch must look like it lights its wall. | craft | skill |  |  |
| RG9 | Retired: PoE2's lights have no layers and its zones no fill or rim; a surround with no form is material, sun, cubes and GI. | rule | lighting rules page (LT6) | data check | same: LT6 |
| RG10 | PoE2 style: 0 z steady, 1 flicker, 2 pulse, 3 AZ; letters (letter − a) × 0.04, lower slides, upper steps; randomise_start_time; strength moves cutoff. | poe2 | rendering/08-lights.md §8.4 |  | same: 08-lights §8.4; data: Assets/Game/Core/World/Lighting/LightStyle.cs (Step 0.04) |
| RG10 | A style moves strength, never position, and never enough to change what can be read. | rule | lighting rules page | measured | missing |
| RG10 | Shipped bounds: forge pool 24-33 points over 2-4 s (NRftW); campfire 13.5-16.9 several times a second (D4); frame median under 2 points; Accessibility Guidelines. | why | RG10 / M13 band |  |  |
| RG10 check | M13 on a five-second static capture beside a flickering source: frame mean moves less than the band allows. | rule | lighting rules page | measured | missing |
| RG11 | Light-only objects hold every light without a prop, hung on the layout's named features. | rule | lighting rules page (LT16) | data check | same: LT16 |
| RG11 | A light-only object's place is never a seed's position; always on something the generator's result names. | rule | lighting rules page | data check | missing from AS (enforced by Assets/Tests/Core.Tests/FeatureLightsTests.cs) |
| RG11 | PoE2 lays a new seed at every load; zone lights are room (.armobj) and tile (.tmd) objects turned with their room or tile. | poe2 | zone-generation-design.md §1, §3.2, §8 |  | same: zone-generation-design §1, §3.2 |
| RG11 | Two ways, PoE2's first: a room's or tile's own object, or a row of the zone's light_objects.json v2 placed by FeatureLights.Place. | rule | lighting rules page (LT16) | data check | same in part: LT16 names light-only objects; data: Assets/Game/Core/World/Lighting/FeatureLights.cs |
| RG11 | Room's or tile's object row is environment art's; lighting states which, where, why, and writes the values. | process | drop |  |  |
| RG11 | light_objects features: room, point (group 8 default/entranceN/checkpoint/telepad; group 3; group 10), sector, boss, transition; cells 10.87 cm. | rule | data: Assets/Game/Core/World/Lighting/FeatureLights.cs | data check | same: FeatureLights.cs |
| RG11 | PoE2 point groups and directions (radians from +x toward +y), pass 19 boss rectangle empty in client runs, transition tile byte +0x16f bit 0. | poe2 | zone-generation/04-rooms.md §5; zone-generation-design.md §5 |  | same: 04-rooms §5; zone-generation-design §5 |
| RG11 | PoE2 turns a room's points and cells by the laid room's orientation; a mirrored room flips them. | poe2 | zone-generation/16-overlays-storeys-finish.md; 17-doodads-and-client-finish.md |  | same: 17-doodads-and-client-finish l.47 |
| RG11 | A feature the layout lacks places nothing and is reported, never guessed. | rule | lighting rules page | data check | missing |
| RG11 | PoE2's generator inserts no checkpoint: a checkpoint is a room or tile object on a group-8 checkpoint point. | poe2 | zone-generation-design/a7-consumers-hand-overs.md |  | same: a7-consumers-hand-overs L-33 |
| RG11 | All 27 PoE2 checkpoint objects carry their own point_light, idle_off until activate (ezomytecheckpoint: radius 400, colour 2.20 0.72 0.08, style 1); waypoints' glows carry theirs. | poe2 | no page yet (08-lights would fit) |  | missing (zone-generation-ledger L-289 inbox only) |
| RG11 | A checkpoint's light is its object's block; a light_objects.json row on its point stands in only while the object has none. | rule | lighting rules page | data check | missing |
| RG11 check | Every light is sun, player's light or a block light; WriteReport lists every block light; no light_objects row carries a position or seed; Core test over 40 seeds. | rule | lighting rules page (LT10, LT16) | data check | same: LT10; FeatureLightsTests.cs |
| RG12 | A neutral review rig for every zone: white sun at fixed φ θ, one flat neutral cube for both, no fog, identity grade, clouds_intensity 0, bloom off. | rule | lighting rules page | data check | differs: AS §2 EA16/EA27 say "basic light" with no definition |
| RG12 | Review rig cubes: one flat cube at the ambient's 0.108 linear, baked by CubemapBake; env_brightness 1, gi_additional_env_light 0, direct_light_env_ratio 0. | rule | lighting rules page | data check | missing |
| RG12 | Without an area file Unity's default sky reflects; Culverts dressed slice round 1 judge read "a flat rectangle reflecting a cloudy sky". | why | RG12 |  |  |
| RG12 | PoE2: 517 of 531 area files that name both cubes name the same cube, under one env_brightness. | poe2 | no page yet (10-global-illumination §10.3 would fit) |  | missing |
| RG12 | PoE2: cube brightness is (env_brightness + gi_additional_env_light) × gi_env_occlusion on albedo. | poe2 | rendering/10-global-illumination.md §10.8.2 |  | same: 10-global-illumination l.308 |
| RG12 check | Env art's value captures name the review rig; a zone's own key never judges dressing; no water or iron shows a sky or anything over the rig's grey. | rule | lighting rules page | measured | missing |
| RG13 | Design the zone to read with the sun's map and the march, then add mapped lights; the look must survive a flagged light losing its map. | rule | lighting rules page (LT1) | measured | same: LT1 and "a zone's lights keep their shadows on Low" |
| RG13 | PoE2: sun mapped, every tiled point marched (player's too), flagged spots and profile-42 points keep maps on Low; a map can go with no fade. | poe2 | rendering/09-shadows.md §9.3, §9.8; 06-quality-settings.md §6.2 |  | same: 09-shadows §9.3; 06-quality-settings §6.2 |
| RG13 check | Capture set passes the checklist on both bundles with local maps off (-perf-local-shadows off) before a flagged light is counted on. | rule | lighting rules page | measured | missing |
| RG14 | Few mapped lights, chosen for play: walkable edge or doorway, arena key, a warning shadow; never decoration. | rule | lighting rules page (LT10) | judged | same: LT10 |
| RG14 | Vivian Yen (Ratloop) and Riot's "VALORANT Shaders and Gameplay Clarity". | why | RG14 / LT10 |  |  |
| RG14 | PoE2 counts four maps a frame, sun first, each S/2 of shadow_type; sorts by type (sun, point, spot) then score at the eye. | poe2 | rendering/09-shadows.md §9.3 |  | same: 09-shadows §9.3 |
| RG14 | Ours casts a profile-42 point as one downward 179° spot where PoE2 has a paraboloid map. | rule | data: engine (rendering_differences) | data check | same: Docs/Studio/tech/rendering_differences.md |
| RG14 | A flagged light a read depends on stands where no more than three others are flagged in its view. | rule | lighting rules page | measured | missing |
| RG14 | PoE2: 2,333 lights in 2,111 files (2,217 point, 102 spot, 10 directional_limited, 3 profile-42); sun one map, no cascades or fade; lamps unmapped. | poe2 | rendering/08-lights.md §8.4; 09-shadows.md §9.4 |  | same: 08-lights §8.4; rendering.md l.165 |
| RG14 | PoE2: other lights are tiled points whose only shadow is the screen-space march, for lights over 50 units of radius. | poe2 | rendering/09-shadows.md §9.8 |  | same: 09-shadows §9.8 (radius 50 or less gets none) |
| RG14 | So a rig is a sun, a few flagged spots, then many unflagged small lights. | rule | lighting rules page (LT10) | data check | same: LT10 |
| RG14 check | Lighting spec §1 lists each flagged light per space with its reason. | craft | skill |  |  |
| RG15 | Effect lights never cast shadows. | rule | lighting rules page (LT10) | data check | same: LT10; Docs/Engineering.md §10 |
| RG16 | Soft over sharp (craft research; Blizzard calls Diablo IV's lighting "soft"). | craft | skill |  |  |
| RG16 | PoE2 shadow filter: 7-tap hexagon blocker search, kernel saturate(0.2 + shadow_scale.w × deepest gap), 7 comparison taps; spot constant (0.003, 0.003, 0.0025, 100000). | poe2 | rendering/09-shadows.md §9.5, §9.6 |  | same: 09-shadows l.211, §9.6 |
| RG16 | Ours reads every map through PoE2's filter; URP's soft-shadow qualities are not used; sun softness is the area's penumbra_* keys. | rule | lighting rules page | data check | same: Docs/Studio/tech/rendering_design/04-area-lights-shadows.md l.178 |
| RG16 check | Area file's penumbra_* keys set or left at defaults on purpose; the spec says which. | craft | skill |  |  |
| RG17 | A dark zone is lit against the player's own light, at the light radius stat's base value; no zone may need a bonus to read. | rule | lighting rules page (AS §3 "The player's light") | measured | same: AS §3 "Ruled in the same review" |
| RG17 | The zone's own lights are marks and mood; a stretch may be lit by the player's light alone. | rule | lighting rules page | judged | same: AS §3 ("are mood") |
| RG17 | PoE2's area files set a player light per area that barely changes with how dark the area is (PM28). | poe2 | rendering/08-lights.md §8.3 |  | missing (08-lights §8.3 gives intensity 0 to 3.67, median 1.11; not the relation) |
| RG17 | Black Chambers pool: about 29 points at the feet, 11-12 at 1.5-2 character heights, 3-point ambient by 3.5-4 (pinhole re-read within two points). | why | RG17 |  |  |
| RG17 | Diablo IV "player light ... most significant factor" (Mueller GDC 2024); D2R "darkness beyond the player's light is total" (Todisco GDC 2022). | why | RG17 |  |  |
| RG17 | Earlier position "a zone reads with no player light" was stricter and is dropped. | process | drop |  |  |
| RG17 | No Rest for the Wicked has no travelling pool: feet 12 vs 9; figure 58-61; fixed patches 2-5 character heights; the game follows PoE2. | why | RG17 |  |  |
| RG17 | PoE2 light: 800 × max(0.5, (1 + L/100) × blind ramp), colour × intensity × 0.5, red on death, 100 up, offset (−22.5, −83.5), channel 0, threshold 130. | poe2 | rendering/08-lights.md §8.3 |  | same: 08-lights §8.3; data: Assets/Game/Core/World/Lighting/PlayerLightMath.cs. AS §3 gives the formula without the blind ramp |
| RG17 | The player's light has no shadow map on either bundle; its shadow is PoE2's screen-space march on channel 0. | rule | lighting rules page (AS §3 "A zone's lights keep their shadows on Low") | data check | same: AS §3; differs from Tools/perf/perf_budgets.json ("6 maps on Low, the player's point light") |
| RG17 | PoE2: Black Chambers player_light (0.92, 0.96, 1.0) at 1.91; client default (1, 1, 0.7) at 1.0. | poe2 | rendering/08-lights.md §8.3 |  | same for the default (08-lights §8.3); Black Chambers values missing |
| RG17 | PoE2's area files give the player light the key's hue; a zone that tints it says why. | poe2 | no page yet (08-lights §8.3 would fit) |  | missing |
| RG17 | The player light's range, strength and colour are the director's call; the Culverts stand-in is replaced; rings still to be read. | process | drop |  |  |
| RG17 | A capture scene holds one player: a second player's light 13 m away lifts the floor several points. | craft | skill |  |  |
| RG17 check | Base frames have the player's base light on (stat 0); one pair with it off (M5 and floor); checklist at base radius; light_counts shows it marched. | rule | lighting rules page | measured | same in part: AS §3 (base value) |
| RG18 | PoE2 clouds: noise on a plane 1,000 units up, clouds_scale, velocity, midpoint, sharpness, fade keys clearing round the player; clouds_intensity default 0.9. | poe2 | rendering/09-shadows.md §9.7 |  | same: 09-shadows §9.7 |
| RG18 | The cloud term is the zone's and never breaks a tile's rotation; an underground zone sets clouds_intensity 0 or says why. | rule | lighting rules page | data check | missing |
| RG18 | Our cloud noise is ours, not PoE2's texture. | rule | lighting rules page | data check | missing |
| RG18 | No light carries a cookie. | rule | lighting rules page | data check | missing from AS (08-lights §8.4 has no cookie key) |
| RG18 check | The area file writes its clouds section, clouds_intensity among it. | rule | lighting rules page | data check | missing |
| RG19 | Retired: no rendering layers, so no light lights fog alone or characters alone; no character has rig lights. | rule | lighting rules page (LT6) | data check | same: LT6 |

## references/readability.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Every rule is checked on captures with measure.py (M1-M13) and glance.py (M14), and by eye in play. | craft | skill |  |  |
| Intro | Numbers marked uncalibrated are starts from the director's four PoE2 stills until his pick of a value plan. | process | drop |  |  |
| Intro | Whose decision is whose: lights, fog, grade lighting's; geometry env art's; cues level design's; shaders technical art's; darkness and monster standard director's. | process | drop |  |  |
| RD1 | Gameplay owns the brightest and most saturated pixels: telegraphs and dangerous effects, then player and monsters, then wayfinding, then loot. | rule | lighting rules page (LT2) | measured | same: AS §3 LT2; AS §2 EA3 |
| RD1 | Riot "Clarity in League" and VFX guide; Peter Angstadt. | why | RD1 / LT2 |  |  |
| RD1 | Director's PoE2 stills: a boss's effects hold 91-99% of the brightest 1%; a waypoint is the most saturated thing in a dark hall. | why | RD1 / LT2 |  |  |
| RD1 | Diablo IV ten-step value scale: environment to step 7, characters 9, effects 10; zone medians about 42, 115, 168 (Mueller GDC 2024). | why | RD1 / LT2 |  |  |
| RD1 | Idle Diablo IV stills: decor holds the brightest 1% in eight of eight; in one fight still the effect holds 86%. | why | RD1 judged with a fight running |  |  |
| RD1 | This rule is judged with a fight running, not on an empty room. | rule | lighting rules page (LT8) | judged | same: LT8 |
| RD1 check | M7 with a fight: effects, telegraphs, characters, beacons hold the largest share of the brightest and most saturated 1%; decor's share inside the zone's band. | rule | lighting rules page (LT2) | measured | same in part: LT2 (no band) |
| RD1 check | M7 needs full masks or generous boxes; with few sample boxes most of the top lands in "unmarked". | craft | skill |  |  |
| RD2 | Rank by threat: a dodgeable telegraph first, then damage in progress, then the rest; the non-gameplay light loses. | rule | lighting rules page (LT2) | judged | same: LT2 |
| RD2 check | Name the first three things the eye lands on in the 320-pixel thumbnail; decoration among them is a gap. | craft | skill |  |  |
| RD3 | The walkable floor sits in one planned value band, lighter than its edges. | rule | lighting rules page (LT3) | measured | same: LT3; AS §2 EA3 |
| RD3 | GGG's Blake and Fabian fix "the walkability signal" by value. | why | RD3 / LT3 |  |  |
| RD3 | Director's interior targets: floor median 9.5 and 16.2 points, edges 1.6 and 2.9. | why | RD3 / LT3 |  |  |
| RD3 | The rule is about solid surround; a lit edge (lava, fog bank, lit mist) may sit above the floor as a planned exception written in the targets. | rule | lighting rules page | judged | differs: AS §2 EA3 has no exception for lit edges |
| RD3 | Diablo IV fog bank 48 beside floor 32; NRftW lava 67-86 beside 28-31. | why | RD3 lit-edge exception |  |  |
| RD3 | PoE2 Act 5 floors 1.4-5.1 times their solid edges' median (2-5 in nine of twelve); background underground 1-4 in 255. | why | RD3 / LT3 |  |  |
| RD3 check | M2 on every capture, both bundles: floor p50 inside the floor band and above solid edge p50 by the band's gap; EA3's 10% is the floor, not the target. | rule | lighting rules page (LT3, LT15) | measured | same in part: EA3 (10% minimum); band gap missing |
| RD4 | Darkness lives off the floor: a dark frame may be a quarter near-black; the walkable floor is not. | rule | lighting rules page (LT3) | measured | same: LT3 |
| RD4 | Targets: 13-27% of dark frames under 2 points, only 0-4% of the floor; floor's darkest twentieth above 2. | why | RD4 |  |  |
| RD4 | Darkness comes from falloff and occlusion beside the play space, not a dim floor or dark materials. | rule | AS §2 EA3 / lighting rules page | judged | same: EA3 ("darkness from light, not dark paint") |
| RD4 | Adam Alexander's method (80.lv interview). | why | RD4 |  |  |
| RD4 check | M3: floor's near-black share inside the zone's band (uncalibrated start: at most 5%). | rule | lighting rules page (LT15) | measured | missing |
| RD4 check | The frame's lowest value is recorded after every grade change. | rule | lighting rules page (LT14) | measured | same: LT14 |
| RD5 | A lit pool may not make walkable ground read as blocked, or the reverse; a hard shadow edge across a walk core lies. | rule | lighting rules page | measured | missing (level design N8 in the old skill) |
| RD5 check | M8 two-value view: one connected lit region per walk space, its edges at the walk rectangles' edges. | rule | lighting rules page | measured | missing |
| RD5 | A fight floor lit as islands fails even when numbers pass; a fight area's pools are joined across its walk core. | rule | lighting rules page | judged | missing |
| RD5 | Culverts slice: three shapes; play-floor rows 7.6-8.2 over edges, whole floor 3.8-4.6; both blind judges read the floor as broken. | why | RD5 islands rule |  |  |
| RD5 | Cut the two-value view midway between the play floor's median and the edge's, not at Otsu's threshold, which a telegraph pulls up. | craft | skill |  |  |
| RD5 | Round 3: a third grate made one lit band; cut at 7-8 points each fight floor was one shape. | why | RD5 |  |  |
| RD5 | In a zone lit against the player's light, the zone owes one lit region per fight area for the player's pool to join. | rule | lighting rules page | measured | missing |
| RD6 | Dark is pools with sources, never a dim wash. | rule | lighting rules page (LT4) | measured | same: LT4 |
| RD6 | Light a few sources hard and let them fall off; the play space is the lit island; values all close together read flat. | craft | skill |  |  |
| RD6 | Adam Alexander; Blizzard March 2022 update (Diablo IV silhouettes the player's space). | why | RD6 / LT4 |  |  |
| RD6 | PoE2 practicals: none or one a screen at night; Black Chambers strips light 1-1.5 character heights, 4-8 per 10 s of running, 0-2 in halls. | why | RD6 / LT4 |  |  |
| RD6 | PoE2's Cisterns have no torch: daylight through roof grates makes hard patterned pools, up to three in view. | poe2 | no page yet (footage) |  | missing |
| RD6 check | M10 counts pools per screen; M1's spread (frame p95 minus p50) inside the zone's band. | rule | lighting rules page (LT15) | measured | missing |
| RD6 check | Director's interiors: spread 17-18 points with 8-10 pools on screen. | why | RD6 band |  |  |
| RD7 | Every pool has a source the player can see, or an obvious one such as a hole in the roof. | rule | lighting rules page (LT4) | judged | same: LT4 ("visible sources") |
| RD7 | Vivian Yen: local lights justified "by a visible source"; Drew Hartel: placement may be cheated, behaviour may not. | why | RD7 |  |  |
| RD7 check | Every light in the zone's blocks and light_objects.json names its visible source in the lighting spec. | rule | lighting rules page | data check | missing |
| RD7 | A light-only object with no source in view is allowed only when too soft to read as a pool. | rule | lighting rules page | judged | missing |
| RD8 | The zone doesn't look the same everywhere: pools, colour and gaps change along the route; strongest contrast kept for the set piece. | rule | lighting rules page (LT4) | judged | same: LT4 |
| RD8 | GGG's Steven: a map "looked the same everywhere" until lights were placed "in a very organized fashion"; Drew Hartel. | why | RD8 |  |  |
| RD8 check | M13 on the fixed walk: no run longer than the band allows without change in mean value and pool count; the high point is the set piece. | rule | lighting rules page | measured | missing |
| RD8 | A set piece gets a source no other space has, not a second copy of the hall's. | rule | lighting rules page | judged | missing |
| RD8 | Culverts: hall peaked a point over the valve chamber; round 3 window and candles; peaks 16.5 vs 16.0, 15.3 vs 15.7 (16.3 vs 15.0 before). | why | RD8 |  |  |
| RD8 | M13's high point is a weak read while stand-ins are in frame; the judge's eye is the check. | craft | skill |  |  |
| RD9 | Light leads: from each space's entry, the way on is the brightest thing in frame that isn't combat. | rule | lighting rules page (LT5) | measured | same: LT5 |
| RD9 | Exits, objectives and checkpoints carry a light; route lights lead along the main route, not down branches. | rule | lighting rules page | data check | same in part: LT5 |
| RD9 | One hue is kept for the game's beacons and never used for decoration. | rule | lighting rules page (LT5) | data check | same: LT5 |
| RD9 | Until waypoints are designed that hue is a saturated blue stand-in (director's call). | rule | lighting rules page | data check | missing (LT5 names no hue) |
| RD9 | A beacon may win on brightness or on saturation in its own hue. | rule | lighting rules page | measured | missing |
| RD9 | Black Chambers still: waypoint bright end 63 vs 34 for non-combat; chroma 62 vs 38. | why | RD9 / LT5 |  |  |
| RD9 | PoE2 checkpoints sit lower in value than zone lights and win on saturation alone, in one blue no environment light uses; Act 5 exits are warm-lit openings beside a checkpoint. | poe2 | no page yet (footage) |  | missing |
| RD9 check | M9 from each entry: beacon p95 over others' p99 by the value gap, or chroma over by the chroma gap (uncalibrated: 15 points, 15 chroma). | rule | lighting rules page (LT5, LT15) | measured | missing (numbers) |
| RD9 check | Two beacons in one view are not each other's rivals. | craft | skill |  |  |
| RD9 | An exit needs more light than a fight's pool, and a shape: a visible opening or stair head. | rule | lighting rules page | measured | missing |
| RD9 | Round 2 exit 38 vs 40; at three times 16-19 clear but "a soft pale blob"; round 3 stair well 18 clear, spread 32.5 to 29. | why | RD9 exit rule |  |  |
| RD9 | Exit geometry is environment art's; lighting states the need. | process | drop |  |  |
| RD9 | Checkpoint lamp under the daylight won on chroma alone (18-20 clear), as PoE2's do; a blind judge read the daylight first. | why | RD9 |  |  |
| RD9 | A beacon beside an exit's daylight needing value is a question for the waypoint designer; a half-framed beacon is placement, level design's. | process | drop |  |  |
| RD10 | Where a lit cue stands is level design's; lighting builds its light and may not remove or outshine it. | process | drop |  |  |
| RD10 check | Every cue in the level spec has its light (block or light-only object); no other non-combat light in its screen measures brighter (M9). | rule | lighting rules page | measured | missing |
| RD11 | Characters separate from the floor by the zone's own light and shadow, not by more ambient, never by a light of their own. | rule | lighting rules page (LT6) | data check | same: LT6 |
| RD11 | From this camera heads and shoulders show, so a key from above and behind does the work. | craft | skill |  |  |
| RD11 | Vivian Yen; Moon Studios use rim light "extensively" in No Rest for the Wicked. | why | RD11 |  |  |
| RD11 | PoE2's lights carry no rendering layers: no layer key among an object's light keys. | poe2 | rendering/08-lights.md §8.4; tables/lights-keys.csv |  | same: 08-lights §8.4; LT6 |
| RD11 | PoE2 has no behind-wall character silhouette; hover and target outline is two draws in buckets 29 and 30. | poe2 | rendering/16-fades-and-outlines.md |  | same: 16-fades-and-outlines l.15-16 |
| RD11 | The game has no character silhouettes; a character behind a wall is hidden; the hover outline is PoE2's. | rule | lighting rules page | data check | missing from AS (technical art occlusion O4, O5) |
| RD11 | All four targets: player 25-31 points off the ground round them, 17-24 on a thumbnail. | why | RD11 band |  |  |
| RD11 | Diablo IV wardrobe: white or cool key, coloured back; hover light lifts highlights 10-36 points, switches inside 50 ms; ground 5.6-6.3 throughout. | why | RD11 |  |  |
| RD11 | PoE2's player median equals the lit floor's; day zones back-lit, shadows about 1.5 character heights toward the viewer; median day sun 33° up. | poe2 | no page yet (07-area-settings for the sun) |  | missing |
| RD11 | A character is not brighter than its floor: highlights, a hue, a cast shadow and a back key separate it; M5 reads bright and dark ends, never the median. | craft | skill |  |  |
| RD11 check | M5 for the player stand-in in every fight area: at least 20 points, 13 on the thumbnail (uncalibrated). | rule | lighting rules page (LT15) | measured | missing |
| RD12 | The player reads in the zone's deepest walkable shadow; monsters read at the far edge and in fog; ranged monsters visible 8 m up-screen. | rule | lighting rules page | measured | missing (level design C4 in old skill) |
| RD12 | A monster is held to its band where light reaches it; outside the player's light and zone lights it may be hard to see. | rule | lighting rules page (LT6) | measured | same: LT6 |
| RD12 | Mausoleum stills: unlit monsters 4.5, 10.4, 8.6-15.9 points off ground of 1.5-7; player 27-36. | why | RD12 / LT6 |  |  |
| RD12 | A monster's own dim effect or glow is its identity (character art, VFX), never a light from lighting; no zone is brightened for far monsters. | rule | lighting rules page (LT6) | judged | same: LT6 |
| RD12 | Inside the player's light a PoE2 monster box: dark end 2 vs floor 11.5, median 8-13 lower; pale/red body 13.5 off colour, dark skeleton 7. | why | RD12 standard |  |  |
| RD12 | M5 can't see this: it scores empty floor as high as the monster; PoE2's dark monsters fail its band two in five. | craft | skill |  |  |
| RD12 | The standard: a monster inside the player's light reads as well as PoE2's do in those stills; outside it may be dark. | rule | lighting rules page (LT6) | judged | same: LT6 |
| RD12 | A monster row is held when a body with material, whole in frame, on ground at least the lit floor's lowest value (8 points interior). | rule | lighting rules page (LT15) | measured | missing (8 sits only in the Culverts test's validation/bands.json) |
| RD12 check | The glance count (M14, hard check LH2) on held monster rows against PoE2's own share, with a fresh judge and the director. | rule | lighting rules page | judged | missing |
| RD12 | Culverts: 10 of 21 fight monsters passed in the slice, 21 of 22 in the old map; a grate pool gives 60 off, daylight 25. | why | RD12 |  |  |
| RD12 | A fight area's zone light goes over where packs stand when the story has a source there; a pool is never added only for monsters. | rule | lighting rules page (LT6) | judged | same in part: LT6 |
| RD12 | Round 3/4 counts (14 of 38, 13 of 40, 20 of 52), withdrawn reading, glance 43 and 46 of 52 vs PoE2 13 and 21 of 27. | why | RD12 |  |  |
| RD12 | Half a pack outside every pool is a placement question for level design before it is a light. | process | drop |  |  |
| RD13 | A big fire behind the player is the hard case: check every place a large warm source sits behind the walk from the camera side. | craft | skill |  |  |
| RD13 | PoE2 burning-huts stills: player only 12-16 points off the ground. | why | RD13 |  |  |
| RD13 check | If M5 fails, lower the fire's reach (median radius) or move it before touching ambient. | craft | skill |  |  |
| RD14 | A warning of an imminent hit reads by value and shape, not colour alone; a lingering hazard may read by colour. | rule | lighting rules page (LT7) | measured | same: LT7 |
| RD14 | Game accessibility guidelines; Riot's VFX guide draws ground-level edges matching the hit area. | why | RD14 / LT7 |  |  |
| RD14 | PoE2's warnings are brighter than their floor; its lingering hazards sit at the floor's value and read by colour. | poe2 | no page yet (footage) |  | same in substance: LT7 ("as PoE2's do") |
| RD14 | Mark Roberts 2023 demo (35 boxes): warnings 14-69 over ground, colour difference 13-56 in greyscale; red on red mud 36, 14 protan. | why | RD14 / LT7 |  |  |
| RD14 | GGG states no rule on warning colour ("telegraphing is balance"); an earlier promo reading was wrong for warnings. | why | RD14 |  |  |
| RD14 | A colour-vision toggle is parked. | process | drop |  |  |
| RD14 | Some boss attacks have no ground marking: the boss's whole outline must read against the surround. | rule | lighting rules page | judged | missing |
| RD14 check | M6 on darkest, lightest, wettest floor: bright side over ground and delta E above band in normal, greyscale, protan, deutan, tritan; NOT MEASURED fails; hazards normal only. | rule | lighting rules page (LT7) | measured | same: LT7 (bands missing) |
| RD14 | Culverts poison pool: 22-29 from the floor at 8-12 over it, took the top from the warning; at half light under 20 in 6 of 8. | why | RD14 hazard-colour rule |  |  |
| RD14 | A hazard reads by its colour, a hue away from the floor's at a chroma under the warnings'; VFX sets it, lighting checks. | rule | lighting rules page | measured | missing |
| RD14 | A hazard's light 20 cm over the floor clipped its middle; at 1 m it did not. | craft | skill |  |  |
| RD15 | Zone light leaves headroom: without effects frame p99 under the zone's ceiling; with the effect stand-in the share over 90 inside the band. | rule | lighting rules page (LT2, LT15) | measured | missing (ceiling not on a game page) |
| RD15 | Each effect element is lit or unlit as its PoE2 counterpart is; an effect is judged in a dark and a bright scene. | rule | Docs/Engineering.md §10 | judged | same: Engineering §10 |
| RD15 | Dark targets top out at 27-36 (p99) with no effect; with a boss's largest effect 83-85, under 1% past 90. | why | RD15 |  |  |
| RD15 | PoE2 effect light: lightning orb adds about 8 at 0.5-1 character height, 3-4 at 1-1.5, none past 3; strikes rise in 1-4 frames, over in 200 ms; nova 0.3-0.8 s. | why | RD15 / effect stand-in |  |  |
| RD15 | Boss phases: petrify takes arena median 5-7 to 14-15 over 2 s, held 40 s; a fire phase lights effigies. | why | RD15 scripted arena light |  |  |
| RD15 | GGG switches effect lights on and off as events on an attack's timeline. | poe2 | rendering/08-lights.md §8.4 (animations, states) |  | same: 08-lights §8.4 (animations events switch states) |
| RD15 | An arena's light may be part of the fight's script. | rule | lighting rules page | judged | missing |
| RD15 | Few PoE2 spells carry a light: of 22 Sorceress skins Orb of Storms (500, blue), Flame Wall (300, ends 2.3 m), Solar Orb (100); Spark, Arc, Fireball, Comet carry none. | poe2 | no page yet (17-effects-in-the-frame would fit) |  | missing |
| RD15 | Where a spell has no light, its floor lift is its own body and, with GI on, the cascades (untested). | craft | skill |  |  |
| RD15 | NRftW burst: dusk planks 4 to 63 at 1.5 character heights, 46 at 2.3, gone in 0.4 s; shatter 21 on rock at 23. | why | RD15 |  |  |
| RD15 | Measure an effect's lift on the zone's darkest walkable floor; on a 4-point floor glare is the risk; bright and dark side by side at an effect's head. | craft | skill |  |  |
| RD15 | Effects are VFX's to author; lighting's part is the stage. | process | drop |  |  |
| RD16 | Effects must not swallow monsters and must clear quickly: with juiced pack and every effect, M5 per monster passes; one effect on the player too. | rule | lighting rules page | measured | missing |
| RD16 | NRftW burst cut player stand-off 44 to 30, monster 26 to 46; Culverts effect at player cost 4-6 of 51-61; four lights lost no row. | why | RD16 |  |  |
| RD16 | The effect-light pool and its caps no longer exist; an effect carries its own Lights block. | rule | lighting rules page (LT10) | data check | differs: Tools/perf/perf_budgets.json still has pooled_lights_lit 4/8/12 (EmissiveLightPool) |
| RD17 | Small things on dark ground (item, lever, body that matters) get their own help: item light, emissive or a beam, not a brighter zone. | rule | lighting rules page | measured | missing |
| RD17 | D2R item rig of two directional lights (Todisco GDC 2022); Diablo IV emissive interactables; the beam is untested. | why | RD17 |  |  |
| RD18 | Wet ground and water stay under gameplay; a specular highlight counts as a light. | rule | AS §2 EA23 / lighting rules page | measured | same: EA23 ("highlights controlled under the fixed camera") |
| RD18 | Where a far-side key meets water, fix the surface (lower specular, rotate the water normal) before moving the key. | craft | skill |  |  |
| RD18 | Diablo IV water fix: share above 70% value from about 3% to 0.3% (Aikman GDC 2024). | why | RD18 craft |  |  |
| RD18 | Water shader technical art's, numbers environment art's; lighting states need and measurement. | process | drop |  |  |
| RD18 | Water's look comes from the area file's water section (PoE2's keys), not a material; wet ground from the wetness target. | rule | lighting rules page | data check | same: Docs/Studio/tech/rendering_design/06-water.md |
| RD18 | Diablo IV overcast forest: brightest 1% all wet highlight (p99 93 vs 24), two or more character heights away. | why | RD18 check |  |  |
| RD18 check | M7 on wet captures with a fight: no brightest-1% highlight within two character heights of a character, telegraph or beacon; none outranks the effect. | rule | lighting rules page | measured | missing |
| RD18 check | A water sheet is measured as its own layer (extras.py water). | craft | skill |  |  |
| RD19 | The same information on both bundles: Low may look plainer but not hide or show a monster, telegraph, item or exit Default doesn't. | rule | lighting rules page (LT1) | measured | same in part: LT1 |
| RD19 | D2R "never get more or less information by toggling the graphics"; Riot checks every variant. | why | RD19 |  |  |
| RD19 check | measure.py pair Low vs Default: every M5, M6, M9 row passes on both or fails on both; one-bundle pass more than a point apart fails. | rule | lighting rules page | measured | missing |
| RD19 | Both bundles' frames come from one scene, switched by options; every switch reads an option, never a bundle's name. | rule | lighting rules page | data check | same: Docs/Studio/tech/rendering_design/01-frame.md F4 |
| RD19 | PoE2 bundles differ in GI (screenspace_effects 2 vs 1), map size (2,048 vs 1,024), lights above light_quality 0, upscaler, top mips. | poe2 | rendering/06-quality-settings.md §6.1, §6.2 |  | same: 06-quality-settings §6.1 |
| RD19 | When a row differs, find which bundle difference moves it before changing a light. | craft | skill |  |  |
| RD19 | Round 3: one monster row differed, traced to the player's light's shadow map on High alone. | why | RD19 |  |  |
| RD20 | The zone reads with GI off (Low); any GI is added to a zone that already passes. | rule | lighting rules page (LT1) | measured | same: LT1 |
| RD20 | PoE2: an area at gi_env_occlusion 1 loses its flat cube diffuse with GI off as well. | poe2 | rendering/10-global-illumination.md §10.8.2 |  | same: 10-global-illumination l.308, l.500 |
| RD20 | In PoE2 turning GI off leaves the floor and lifts the unlit surround (director's stills). | why | RD20 / LT1 |  |  |
| RD20 check | The Low frames pass RD3, RD11, RD14 and RD9 on their own. | rule | lighting rules page (LT1) | measured | same: LT1 |
| RD21 | Judged in play, in greyscale, at the game camera, never from a beauty shot. | rule | lighting rules page (LT8) | judged | same: LT8 |
| RD21 | A still that looks good can be unplayable; a dark still is judged harder than play. | craft | skill |  |  |
| RD21 | Sunken City read in screenshots, failed in play; TechRadar "squint" about a web page; six of fifteen "gameplay" clips are trailer cameras. | why | RD21 |  |  |
| RD21 check | Every capture has _grey, _two_value and _thumb views; the set includes the fixed walk as a clip. | craft | skill |  |  |
| RD22 | When a zone doesn't read, change light before detail: raise the level, neutralise the colour, test again; even light is failure, pools the fix. | craft | skill |  |  |
| RD22 | GGG's Sunken City fix; Hades' brighter Tartarus; Diablo III's grey evenly lit first cathedral. | why | RD22 craft |  |  |
| RD22 check | The revision log names the change and the measurement that moved. | process | drop |  |  |
| Stand-ins | Production monsters and telegraphs don't exist; a fixed set is used; values lighting's, kit technical art's or engineering's; agreed with level design. | process | drop |  |  |
| Stand-ins | A monster row is held only on a body with a material. | rule | lighting rules page | data check | missing |
| Stand-ins: player | 1.8 m figure, mid-grey sRGB 128 matte; held at 20 off, 13 on thumbnail; on a placeholder floor read on a patch at its albedo. | craft | skill |  |  |
| Stand-ins: player | PoE2's heroes stand 1.71 to 1.95 m. | poe2 | no page yet (player/01-character.md would fit) |  | missing |
| Stand-ins: pack, lone, ring, ranged | Pack 8 in a 6 m circle; lone body 3 m; melee ring six at 1.7 m; ranged 5.5 m up-screen (cut from 6.8 m). | craft | skill |  |  |
| Stand-ins: capsules | Top-edge capsule 8 m up, sRGB 50; dark capsule 3 m, 1.5 m clear; large capsule 2.5 scale: listed, never held. | craft | skill |  |  |
| Stand-ins: disc | Disc 4.0 m, spiked edge to 4.6 m, mark 61-81 (median 73), grows 0.5 s; orange-red, fill 20-35, rim 70-80 on floor 10-15. | craft | skill |  |  |
| Stand-ins: disc | PoE2's meteor rune mesh is 4.59 m across; the hit it warns of 2.8 to 3.1 m. | poe2 | no page yet |  | missing |
| Stand-ins: line, strip | Line circle about 1.0 m, mark 40 (runes 22-54), 50-75 on floor 5-10; strip 1 m by 8 m across a pool's edge. | craft | skill |  |  |
| Stand-ins: effect light | Warm (1, 0.6, 0.3) and cold (0.5, 0.7, 1); floor gains about 8 at 0.5-1 character height, 3-4 at 1-1.5, 2 at 1.5-2, none past 3. | craft | skill |  |  |
| Stand-ins: effect light | PoE2 orb light storm_cloud/rig.ao: median radius 500 units, colour (0.15, 0.21, 1.14), ending at 8.7 m. | poe2 | no page yet (17-effects-in-the-frame would fit) |  | missing |
| Stand-ins: item | Dropped item: 0.3 m box with a 2 m vertical beam, white at 60 points. | craft | skill |  |  |
| Stand-ins | Capsules are probes: a matte capsule at the floor's value measures the stand-in, not the light. | craft | skill |  |  |
| Stand-ins | Capsule 4-13 off inside the player's light read as "clean dark silhouettes"; textured bodies on the grid were lost. | why | Stand-ins capsule craft |  |  |
| Melee ring | PoE2 MonsterVarieties attack distances (grid units of 10.9 cm): Drowned 5-6/7, skeletons 4-7, Rotten Wolf 6-9, melee median 5-11; body size 2 or 3, player 2; unarmed 8. | poe2 | monsters/01-varieties.md |  | same in part: monsters.md l.38, l.61 (grid unit, attack distances); the per-monster values missing |
| Melee ring | PoE2's camera: 48.71° above ground, 30° field of view; the game's play camera is the same. | poe2 | rendering.md |  | same: rendering.md l.233 |
| Melee ring | Rotten Wolf capture: middles 0.54-0.96 player heights from the player, median 0.84 (1.0-1.8 m, median 1.5). | why | melee ring distance |  |  |
| Melee ring | Ring middle = player radius + body radius + gap: 0.5 + 0.5 + 0.7 = 1.7 m; six bodies about 0.7 m apart. | craft | skill |  |  |
| Melee ring | Whether the ring follows our radii or the capture's median is level design's to settle. | process | drop |  |  |
| Melee ring | Glance count one body to a point: 25 of 36 (one reader 32) vs PoE2 9 and 17 of 27; the scorer counts a point in every box. | why | RD12 glance count |  |  |
| Melee ring | Today's bodies lit where PoE2's shadowed: p95 50.7 vs 28.1 (PoE2 40.4 vs 47.8); p5 3.8 vs 8.5; empty floor 16.4 vs 19.9-24.1. | why | RD12 |  |  |
| Melee ring | Ring's M5 21-51 (median 39.8) is a record only. | craft | skill |  |  |
| Stand-ins | Player on a floor of its own albedo: on a placeholder floor (sRGB 62) keep one view with a matte sRGB 128 patch; the hue row is read there. | craft | skill |  |  |
| Stand-ins | Level design holds a monster to "found at a glance" on the 320-px thumbnail and greyscale; the 15-point band is lighting's tracking number only. | rule | lighting rules page | judged | missing |
| Stand-ins | Glance count: fresh readers list bodies from thumbnails; scored against regions; held against PoE2's share; eye still counts. | craft | skill |  |  |
| Stand-ins | A cast pattern must not look like a body: cells several times a small monster's width, bars softened in the pool, checked on the thumbnail with the pack. | rule | lighting rules page | judged | missing |
| Stand-ins | First grate cookie drew bars 17 cm wide every 72 cm, a Scuttler's legs; Scuttlers dissolved; an eight-spoke window did not. | why | cast-pattern rule |  |  |
| Stand-ins | What the set can't show is NOT ASSESSED, never a pass; the moving check is owed on the first dressed zone. | rule | lighting rules page (LT8) | judged | same: LT8 (fight running) |
| Stand-ins | Shallows add a body in water; a projectile belongs with the moving check. | craft | skill |  |  |
| Stand-ins | A ranged_pack marker on the route's side gets a fight view from the hall's entry; an off-route spur marker stays unlit and unviewed. | rule | lighting rules page | data check | missing (level design T12 in old skill) |
| Stand-ins | Culverts set: disc fill (0.16, 0.048, 0.016), rim (1.1, 0.39, 0.13) 45 cm; line 10 cm (0.35, 0.42, 0.49); beam 0.32; positions in screen metres. | craft | skill |  |  |
| Stand-ins | Tune a telegraph stand-in by its mark, not its fill: 45 cm rim gave 69-73; line 10 cm gave 41. | craft | skill |  |  |
| Stand-ins | Round 2: 14 cm rim measured 47-55 vs rune 61-81; ground variation 22-27 vs PoE2 arenas 5-22. | why | telegraph tuning craft |  |  |
| Stand-ins | A telegraph's mark must stand 2.5 times the ground's texture variation; kept until a dressed floor is measured. | rule | lighting rules page (LT7, LT15) | measured | missing |
| Stand-ins | On the darkest ground beside the player's pool a 10 cm line at PoE2's median stood 2.1 against the band's 2.5. | why | telegraph 2.5 band |  |  |
| Stand-ins | In a narrow space the pack closes to 4 m then 3 m; a telegraph that doesn't fit is left out and said. | craft | skill |  |  |
| Stand-ins | Boss stills: effects 75-98 at bright end, arena floor 23-40; 2023 demo warnings appear 1.6 to 2.7 s before the hit. | why | stand-in numbers |  |  |
| Checklist | review_checklist.md: fourteen steps from the craft research, each tied to a measure, run with a fight live, both bundles, Low first. | craft | skill |  |  |

## references/budget.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | Each line's number is technical art's; lighting spends it, may spend less, argues to raise it with a measured reason; the table is a reading copy. | process | drop |  |  |
| Intro | No quality tiers: two bundles, Default (PoE2's PC defaults) and Low (its Steam Deck block with Water Detail Low). | rule | lighting rules page (LT1) | data check | same: AS §3 LT1 (D-798); differs: Tools/perf/perf_budgets.json still keyed Low/Medium/High |
| Intro | Every switch reads the option that gates it, never a bundle's name. | rule | lighting rules page | data check | same: Docs/Studio/tech/rendering_design/01-frame.md F4 |
| Intro | PoE2: GI runs at screenspace_effects 2 (Default), not 1 (Low); 1 runs Shimmer, wetness, screen-space shadows, fog. | poe2 | rendering/06-quality-settings.md §6.1, §6.2 |  | same: 06-quality-settings §6.1; 09-shadows §9.8 |
| Intro | PoE2: light_quality (2 Default, 0 Low) drops a light whose usage_frequency is above it. | poe2 | rendering/06-quality-settings.md §6.1; 08-lights.md §8.5 |  | same: 06-quality-settings l.27, l.36; 08-lights §8.5 |
| Lines | Tiled point lights: 256 less the dynamic lights, in the order they came (URP holds one buffer of 256, dynamic counted first). | rule | data: Assets/Game/Core/World/Lighting/LightGatherRule.cs | data check | same: LightGatherRule.cs TiledCap 256; rendering-ledger R-611 |
| Lines | Dynamic lights (spots and shadow-flagged points): 31 on both bundles. | rule | data: Assets/Game/Core/World/Lighting/LightGatherRule.cs | data check | same: LightGatherRule.cs DynamicCap 31; LT10; 09-shadows §9.3 |
| Lines | Shadow maps: 4 a frame, sun's among them, each S/2: 2,048 of a 4,096 atlas on Default, 1,024 of 2,048 on Low. | rule | lighting rules page (LT10); data: Tools/perf/perf_budgets.json | measured | differs: perf_budgets.json has shadowed_lights 1/3/4 and shadow_maps 6/8/9 by tier |
| Lines | PoE2's pick: by type (sun, point, spot) then score round the camera's eye; no hysteresis, no fade; spot 1 map, profile-42 point 1. | poe2 | rendering/09-shadows.md §9.3 |  | same: 09-shadows §9.3 |
| Lines | The player's light: no map, PoE2's screen-space march on channel 0, on both bundles. | rule | lighting rules page | data check | same: AS §3; differs: perf_budgets.json "6 maps on Low (the player's point light alone)" |
| Lines | Marched lights: every tiled point light over 50 units of radius, at most 64 a channel. | poe2 | rendering/09-shadows.md §9.8 |  | same: 09-shadows §9.8 |
| Lines | Shadow casters in view: 700, plus 1 per monster. | rule | data: Tools/perf/perf_budgets.json | measured | same in part: perf_budgets.json shadow_casters 700 (no per-monster term) |
| Lines | No cap per screen, no priority and no fade; a screen's cost is judged in milliseconds, never a count. | rule | lighting rules page (LT10) | measured | differs: LT10 agrees; perf_budgets.json caps own_lights_lit 12/24/32, pooled_lights_lit 4/8/12 ("all of them are caps") |
| Lines | PoE2 has no per-screen cap, priority or fade. | poe2 | rendering/08-lights.md §8.5; 09-shadows.md §9.3 |  | same: 09-shadows §9.3 (no hysteresis, no per-light budget); 08-lights §8.5 |
| GPU lines | Screen-space shadows at most 1.0 ms; fog at most 1.0 on each bundle; GI on Default only, at most 3.0 with a target of 2.0. | rule | data: Tools/perf/perf_budgets.json | measured | same: perf_budgets.json costs (ScreenSpaceShadows 1.0, ScreenspaceFog 1.0, GlobalIllumination 3.0, target 2.0) |
| GPU lines | Sun's map 1.2 ms (1.5 worst); other maps 0.3 (1.0 worst); post 1.2. | rule | data: Tools/perf/perf_budgets.json | measured | differs: perf_budgets.json has LocalLightShadows Medium 0.6, High 1.2; no sun-map or post line |
| GPU lines | Measured 26 Nov 2026: screen-space shadows +0.24 ms (0.71 at recommended GPU); fog +0.07 Low (0.34), +0.16 Default (0.47). | why | GPU lines |  |  |
| GPU lines | Local maps' and frame costs under PoE2's pick NOT ASSESSED until re-measured. | process | drop |  |  |
| LB1 | Count lights per frame of the game camera's view; specify a rig with its worst capture point and its counts there, per bundle. | craft | skill |  |  |
| LB1 check | light_counts.md per capture point and bundle: tiled, dynamic, marched, shadowed lights and maps, from WriteReport and the harness rows. | craft | skill |  |  |
| LB2 | Shadowed lights are counted in maps: four a frame, the sun's first, the same frame and on both bundles. | rule | lighting rules page (LT10) | measured | same: LT10 ("pick of four maps") |
| LB2 | PoE2: a spot asks with casts_shadow, a point with profile 42; first four by type then score keep a map; a fifth near the eye takes one with no fade. | poe2 | rendering/09-shadows.md §9.3; 08-lights.md §8.4 |  | same: 09-shadows §9.3 |
| LB2 | A shadowed light also spends the shadow-caster and triangle lines. | craft | skill |  |  |
| LB2 check | Lighting spec §7 lists flagged lights per space and which keep a map at each capture point. | craft | skill |  |  |
| LB2a | The player's light has no shadow map on either bundle; the march shadows it on channel 0 with dist_threshold 130 at screenspace_effects 1 and 2. | rule | lighting rules page | data check | same: AS §3; data: PlayerLightMath.cs DistanceThreshold 130; differs from perf_budgets.json |
| LB2a | PoE2: the player's light has no shadow flag. | poe2 | rendering/08-lights.md §8.3 |  | same: 08-lights §8.3 |
| LB2a | Replaces the earlier map-on-every-tier rule and Low's downward spot (PlayerLightTiers retired); old shadow findings lose their subject. | process | drop |  |  |
| LB2a | Culverts round 3: a pack monster in the player's pool told from the floor by its own cast shadow (to re-check). | why | LB2a |  |  |
| LB2a check | light_counts.md shows the player's light marched not mapped; a pack monster in its pool reads on both bundles; PlayerLightShadowTests. | rule | lighting rules page | data check | same: Assets/Tests/Performance.Tests/PlayerLightShadowTests.cs |
| LB3 | Light for Low first: one rig, the same lights and shadows on both bundles, no GI on Low; an option changes settings, never assets. | rule | lighting rules page (LT1) | data check | same: LT1 |
| LB3 | Default adds GI and lights with usage_frequency 1 or 2, given only to lights no read depends on. | rule | lighting rules page | data check | missing |
| LB3 check | Low capture set passes the checklist before Default is judged; no beacon, exit or fight-read light has usage_frequency above 0. | rule | lighting rules page | data check | same in part: LT17 (both bundles); usage_frequency rule missing |
| LB4 | Effect lights never cast shadows; an effect's light is its own Lights block in the same gather, competing for the 256 and 31 in arrival order. | rule | lighting rules page (LT10) | data check | same: LT10, Engineering §10; differs: perf_budgets.json pooled_lights caps |
| LB4 | A fight that fills the lists drops the lights handed in last. | poe2 | rendering/08-lights.md §8.5 |  | same: 08-lights §8.5 (list stops at 256) |
| LB4 check | Juiced-pack capture with every effect firing: every fixed source in view tiled or dynamic, none past 256 or 31. | rule | lighting rules page | measured | missing |
| LB5 | PoE2's gather drops a light past 256 or 31, above light_quality, black, or out of view. | poe2 | rendering/08-lights.md §8.5 |  | same: 08-lights §8.5; LightGatherRule.cs |
| LB5 | A light dropped past a list's end, or a read-dependent light dropped on Low, is a gap in the rig. | rule | lighting rules page | measured | missing |
| LB5 check | WriteReport at each capture point and seed: no "past 256" or "past 31"; RD9 and RD11 pass on Low. | rule | lighting rules page | measured | missing |
| LB6 | In Forward+ a light costs about its range's pixels times one evaluation; overlaps add; trim the radius before dropping a light. | craft | skill |  |  |
| LB6 | A point light's range is its cutoff M√(2Σ/colour/). | poe2 | rendering/08-lights.md §8.2 |  | same: 08-lights §8.2 |
| LB6 check | Lighting-complexity view at the worst capture point; toolbox TB14. | craft | skill |  |  |
| LB7 | A line is raised only with a number: capture point, bundle, what it does for play, measured cost; acceptance is a harness run. | process | drop |  |  |
| Tech check | Fails on a list over its end (256 tiled, 31 dynamic) or more than four maps, measured. | rule | lighting rules page (LT10) | measured | same: LT10; differs: perf_budgets.json maps 6/8/9 |
| Tech check | Fails on shadow, screen-space-shadow, fog, GI and post lines over budget by more than 20%; juiced pack under its frame-rate floor. | rule | data: Tools/perf/perf_budgets.json | measured | same: perf_budgets.json warn_margin 0.2, juiced 50 / 40 fps |
| Tech check | Fails on GI running at screenspace_effects below 2. | rule | lighting rules page (LT1) | data check | same: LT1; 06-quality-settings |
| Tech check | Fails on a feature that breaks on Low, or a runtime bundle switch that breaks anything. | rule | lighting rules page | measured | missing |
| Tech check | Fails on the black-point pair (L6). | rule | lighting rules page (LT14) | measured | same: LT14 |
| Tech check | It never fails on how a zone looks; a failure names the number and the fix. | process | drop |  |  |

## references/atmosphere.md

| Where | Statement | Kind | Home | Enforced by | In the game today |
|---|---|---|---|---|---|
| Intro | A zone's atmosphere is PoE2's screen-space fog: the screenspace_fog keys and the weather attachment area.player_environment_ao names, on both bundles, lit by every light. | rule | lighting rules page (LT12) | data check | same: AS §3 LT12 |
| Intro | PoE2's fog is the area file's screenspace_fog keys and a weather attachment named by player_environment_ao. | poe2 | rendering/11-fog-and-mist.md §11.2, §11.3 |  | same: 11-fog-and-mist §11.2-11.3 |
| Intro | Nothing public describes PoE2's fog; no GGG statement on fog or volumetric light was found. | why | research A_ggg_lighting §2.5 |  |  |
| AT1 | Fog serves separation first, mood second: dense at outskirts and distance, thin in play; lowers contrast behind characters, never on them. | rule | lighting rules page (LT12) | measured | same: LT12 |
| AT1 | Vivian Yen (Ratloop) and Adam Alexander (Hardsuit Labs). | why | AT1 / LT12 |  |  |
| AT1 | Fog never hides a fight area's far side: a ranged monster 8 m up-screen stays readable. | rule | lighting rules page | measured | missing (level design review.md §3 in old skill) |
| AT1 | PoE2 thins fog round the player's trailing ghost by ssf_disperse_radius and ssf_feathering. | poe2 | rendering/11-fog-and-mist.md §11.4 |  | same: 11-fog-and-mist §11.4 |
| AT1 check | M5 for a monster 8 m up-screen with fog on; M2 fog on vs attachment hidden: fog narrows the floor-edge gap by less than the band. | rule | lighting rules page | measured | missing |
| AT1 check | Hiding the attachment uses -perf-hide on the Windows DirectX capture players. | craft | skill |  |  |
| AT2 | Retired: URP distance fog is off in every scene and builder. | rule | lighting rules page | data check | same: Docs/Studio/tech/rendering_design/05-gi-fog.md (fog section "retire"); rendering-ledger R-665 |
| AT2 | PoE2 has no distance fog: no shader reads its fog macro; the area files' fog section is dead. | poe2 | rendering/11-fog-and-mist.md §11.1 |  | same: 11-fog-and-mist §11.1 |
| AT3 | The background is the camera's clear colour, the scene's zone colour (SceneBuilder.Lighting.cs), not the fog's. | rule | lighting rules page | data check | same in part: rendering-ledger R-665 (builders' colour); not in AS |
| AT3 | PoE2's own clear colour has not been read from the client. | poe2 | rendering/02-frame.md |  | same: rendering-ledger R-665 ("not read") |
| AT3 | Most black round a play space is geometry, not background: find what the dark area is made of before choosing what lifts it. | craft | skill |  |  |
| AT3 | Culverts: the black was blocker tops about ten metres from the lens; lifting the background left the darkest p5 at 0.0. | why | AT3 craft |  |  |
| AT3 check | M1 on an edge region showing only background: its value is the zone's planned black. | rule | lighting rules page (LT14) | measured | same in part: LT14 |
| AT4 | The haze is the zone's screen-space fog, lit by every light, on both bundles. | rule | lighting rules page (LT12) | data check | same: LT12 |
| AT4 | PoE2 ssf keys: ssf_color (linear), ssf_color_alpha (per unit, median 0.07), ssf_layer_count (at most 10), thickness, turbulence, disperse radius, feathering (0 none, 1 empty). | poe2 | rendering/11-fog-and-mist.md §11.2, §11.4 |  | same: 11-fog-and-mist §11.2 (files reach 20 layers; march C clamps 10: rendering_design/05-gi-fog.md) |
| AT4 | Our fog is a material on the attachment's full-screen quad, from WA_ScreenspaceFogEnv_Template; a zone's values in a Material Variant beside its area file. | rule | lighting rules page | data check | missing (technical art fog.md F3 in old skill) |
| AT4 | PoE2 two marches: C (bucket 20) up to ten layers on the height map at mip 3; A (bucket 19) a flat slab; both quarter size, depth-aware upsample. | poe2 | rendering/11-fog-and-mist.md §11.3 |  | same: 11-fog-and-mist §11.3; rendering_design/05-gi-fog.md |
| AT4 | PoE2 fog lighting: shadow-mapped lights integrated along a layer, tiled points at segment start unshadowed, cubes × ambient alpha, ambient colour; no air layer. | poe2 | rendering/11-fog-and-mist.md §11.3 |  | same: 11-fog-and-mist §11.3 |
| AT4 | Keep the fog thin where lamps hang over the play space, by density and clearing, never by taking lights out of it. | rule | lighting rules page | judged | missing |
| AT4 | Culverts: one lamp in a dense haze filled a quarter of the frame orange (earlier haze system; a lead). | why | AT4 thin-fog rule |  |  |
| AT4 | PoE2's PlayerTrailingGhost is an exponential lag of the player. | poe2 | rendering/11-fog-and-mist.md §11.4 |  | same: 11-fog-and-mist §11.4 (time constant 0.1 s) |
| AT4 | PoE2: ssf keys blend across regions; the attachment does not cross-fade, it swaps where the other side's weight passes 0.5. | poe2 | rendering/07-area-settings.md §7.4 |  | missing (07-area-settings §7.4 does not state the 0.5 swap) |
| AT4 | Fog drifts with the area's wind (wind_direction_angle, wind_intensity, lighting's keys) and the burn map's WindParams. | rule | lighting rules page | data check | missing |
| AT4 check | FogFrameTests and FogAreaSettingsTests; native-size capture on each bundle shows no crawl (16-step Bayer, no TAA); M5 inside the clearing. | rule | lighting rules page | data check | same: Assets/Tests/EditorTools.Tests/FogFrameTests.cs, FogAreaSettingsTests.cs; Bayer in rendering_design/05-gi-fog.md |
| AT5 | Retired: no shaft pass; PoE2's shafts are the fog's march through shadowed lights; no graph places LightShaft; Low needs no shaft stand-in. | poe2 | rendering/11-fog-and-mist.md §11.5 |  | same: 11-fog-and-mist §11.5 |
| AT6 | Retired: shaft cards and mist sheets gone (SG_NoiseMist, M_Mist_*); mist is the fog attachment or an effect's fog card. | rule | lighting rules page | data check | same: rendering_design/05-gi-fog.md ("rewrite" of SG_NoiseMist; no cards) |
| AT6 | Nothing for environment art to author for mist. | process | drop |  |  |
| AT7 | Fog and particles go in last, and little: they can't rescue a weak composition; prefer the zone's fog over sprite dust. | craft | skill |  |  |
| AT7 | Adam Alexander's advice; Diablo IV lights its air with volumetrics (Peeling Back the Varnish). | why | AT7 craft |  |  |
| AT7 check | Rubric row "Bundles and restraint" by a judge from captures; with the attachment hidden the zone already scores on mood. | craft | skill |  |  |
| AT8 | Mist lies low and stays under gameplay: it may veil the ground, never a telegraph. | rule | lighting rules page | measured | missing |
| AT8 check | M6 with the telegraph stand-in under the zone's densest fog. | rule | lighting rules page | measured | missing |
| AT9 | One fixed look per zone: no day and night or weather states. | rule | lighting rules page (AS §3 "One fixed look per zone") | data check | same: AS §3 "Ruled in the same review" |
| AT9 | Rain is spent sparingly and wets everything, the characters too. | rule | lighting rules page | judged | missing |
| AT9 | PoE2 Act 5: only the first zone rains, at night, its ground wet throughout. | poe2 | no page yet (footage) |  | missing (research environment-art I_exilecon_2026_x3 §2.1) |
| AT9 | GGG has few raining areas; rain needed "wet versions of all the monster textures" (Mark Roberts, ExileCon 2026). | why | AT9 rain rule |  |  |
| AT9 | Under one light a dry figure's highlights don't match the ground's. | craft | skill |  |  |
| AT9 | Characters' materials aren't lighting's; a rain zone's need goes to technical art with a capture as acceptance test. | process | drop |  |  |
| AT9 | The ground's wetness is the frame's wetness target (_ArpgWetnessTex), never a float set for a mood. | rule | lighting rules page | data check | same: rendering_design/06-water.md (_ArpgWetnessTex) |
| AT9 check | Targets §1 states time and weather; nothing in the area file switches by time; a rain zone's targets §9 list wet characters. | craft | skill |  |  |
| PoE2 fog | No distance, height or post fog: no shader reads ENABLE_FOG; the fog section (ten keys, 52 files) is registered by nothing. | poe2 | rendering/11-fog-and-mist.md §11.1 |  | same: 11-fog-and-mist §11.1 |
| PoE2 fog | An area's fog is a material on a full-screen quad of the weather attachment; it follows the player and turns with the wind; the ray is eye to opaque scene. | poe2 | rendering/11-fog-and-mist.md §11.3 |  | same: 11-fog-and-mist §11.3 |
| PoE2 fog | March A screenspacefogflat in 111 materials; march C screenspacefogenv and four others, ten layers max; Act I riverbank, crypt, clearfell, hunting ground, tomb, village road use env wiring. | poe2 | rendering/11-fog-and-mist.md §11.2, §11.3 |  | same: 11-fog-and-mist l.60, l.140 |
| PoE2 fog | Light shafts are the fog's; LightShaft exists but no graph places it; the volumetric grid is effect smoke and does not run. | poe2 | rendering/11-fog-and-mist.md §11.5 |  | same: 11-fog-and-mist §11.5 |
| PoE2 fog | Fire thins fog to an opacity of 1/(1 + heat) and pushes it by the burn map's wind. | poe2 | rendering/11-fog-and-mist.md (page exists, lacks it) |  | missing (research technical-art G_poe2_renderer_shaders §6.3) |
| PoE2 fog | Ours takes fire's push through WindParams; it is an effect's look, nothing in a zone's area file. | rule | lighting rules page | data check | missing |
| PoE2 fog | Post "fogs" are darkness: league ritual and Azmeri effects multiply the frame toward black by world masks from depth. | poe2 | rendering/12-post.md |  | same in part: 11-fog-and-mist §11.1 names ApplyAzmeriFog as a league effect |
| PoE2 fog | An encounter's darkening is an override of the zone's area file (region or timed) or a need to technical art, not a fog change. | rule | lighting rules page | judged | missing |
| Bundles | The zone's screen-space fog draws on Low and Default; distance fog, volumetric haze, shaft cards and mist sheets are retired. | rule | lighting rules page (LT12) | data check | same: LT12 |
| Bundles | PoE2 draws the fog in PASS Downscaled, which no option switches. | poe2 | rendering/11-fog-and-mist.md §11.6; 02-frame.md |  | same: 11-fog-and-mist l.201 |
| Bundles | Template attachment costs about 0.16 ms on Default and 0.07 on Low; a zone's own is measured on its first area file. | why | fog GPU line (budget.md) |  |  |
| Spec §5 | A zone's atmosphere section holds its ssf keys with reasons, the attachment and its values, the clearing against fight sizes, wind keys, a shown/hidden capture pair per bundle. | craft | skill |  |  |
