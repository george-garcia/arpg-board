# The lighting sort's rule rows, and where each went

Written by `disposition.py --write` from `records.py` (task t-b3t7). A row is its sort file and its place among that file's table rows. A record is a rule in force in the board's `lighting` area, written to the game's `Docs/Rules/lighting.md` by the next batch; a proposal is a rule for another role's area, in force when the task lands; a pointer is a rule a game page already holds in full, read and found so (`records.HELD` for a row's own page, `records.POINTERS` for another), which the skill cites instead of restating.

493 rule rows, as the sort's README counts. 310 went first to a record, 7 to a proposal and 176 to a pointer; they make 208 records and 7 proposals.

| In the game before | record | proposal | pointer |
|---|---:|---:|---:|
| missing | 152 | 5 | 0 |
| same in part | 55 | 1 | 10 |
| same | 94 | 0 | 142 |
| differs | 9 | 1 | 24 |

74 rows are judged, and each is in a record marked judged.

| Row | Where in the skill | Before | Now |
|---|---|---|---|
| A1 | rig.md Intro | same | record RG11a |
| A3 | rig.md Intro | same | pointer: AreaSchema.cs (127 registered keys, 21 dead) and rendering/tables/area-keys.csv; rendering_design/04-area-lights-shadows.md §4.2 (AreaBlender, each key's blend rule) |
| A7 | rig.md RG1 | same | record RG1b |
| A9 | rig.md RG1 | missing | record RG1a |
| A10 | rig.md RG1 check | part | record RG1b |
| A11 | rig.md RG2 | same | record RG2e |
| A13 | rig.md RG2 | missing | record RG2a |
| A17 | rig.md RG2 | part | record RG2c |
| A18 | rig.md RG2 | missing | record RG2b |
| A22 | rig.md RG3 | same | pointer: DEC D-596; AS EA22 (48.71°) |
| A23 | rig.md RG3 | missing | proposal (zones) |
| A32 | rig.md RG4 | same | pointer: AS §1 "regular fight areas 15 m" |
| A34 | rig.md RG4 check | missing | record RG4a |
| A36 | rig.md RG5 | same | pointer: Docs/ArtStandards.md LT16; rendering_design/04-area-lights-shadows.md §4.3 F and §4.6 (<object>.lights.json beside its prefab, the .ao block's keys) |
| A38 | rig.md RG5 | part | record RG5l |
| A39 | rig.md RG5 kinds | missing | record RG5b |
| A40 | rig.md RG5 kinds | part | record RG5m |
| A41 | rig.md RG5 kinds | part | record LT18g |
| A42 | rig.md RG5 kinds | part | pointer: Docs/Studio/DECISIONS.md D-737 (a lantern hangs at 2.51 m) and Docs/ArtStandards.md LT10 (maps are for play) |
| A43 | rig.md RG5 kinds | part | record RG5n |
| A44 | rig.md RG5 kinds | missing | record RG5c |
| A45 | rig.md RG5 kinds | same | record LT10a |
| A46 | rig.md RG5 kinds | missing | record RG5d |
| A51 | rig.md RG5 | missing | record RG5e |
| A55 | rig.md RG5 | missing | record RG5f |
| A57 | rig.md RG5 | missing | record RG5g |
| A59 | rig.md RG5 wall lamp | part | record RG5o |
| A66 | rig.md RG5 wall lamp | part | record RG5o |
| A68 | rig.md RG5 wall lamp | differs | record RG5h |
| A69 | rig.md RG5 wall lamp | same | record RG5h |
| A70 | rig.md RG5 wall lamp | missing | record RG5i |
| A75 | rig.md RG5 wall lamp | differs | pointer: Docs/ArtStandards.md §2 EA3 (environment art's; filed: lit walls against EA3) |
| A76 | rig.md RG5 wall lamp | missing | record RG5j |
| A80 | rig.md RG5 | same | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| A81 | rig.md RG5 check | missing | record RG5k |
| A82 | rig.md RG5a | same | record LT18a |
| A83 | rig.md RG5a 1 | same | pointer: LT18 |
| A84 | rig.md RG5a 2 | part | record LT18g |
| A85 | rig.md RG5a 3 | differs | record LT18c |
| A86 | rig.md RG5a 3 | same | pointer: LT18 (D-728) |
| A87 | rig.md RG5a 3 | same | record LT18a |
| A88 | rig.md RG5a 4 | same | record LT18a |
| A89 | rig.md RG5a | same | pointer: Docs/ArtStandards.md LT18 (D-738: a mass of candles' foot over the characters); filed: EA3's "nothing environmental brighter than the characters' brightest" (environment art's) |
| A90 | rig.md RG5a | part | record LT18b |
| A93 | rig.md RG5a | same | record RG14b |
| A99 | rig.md RG5a | same | pointer: DEC D-737 |
| A102 | rig.md RG5a | same | pointer: DEC D-731, D-738; LT18 |
| A104 | rig.md RG5a | part | record LT18g |
| A106 | rig.md RG5a | part | pointer: Docs/Studio/DECISIONS.md D-727 (a foot is read with its emissive at 0 and its bloom off) |
| A110 | rig.md RG5a | missing | record LT18d |
| A111 | rig.md RG5a | same | record RG5p |
| A113 | rig.md RG5a | missing | record LT18e |
| A118 | rig.md RG5a check | missing | record LT18f |
| A120 | rig.md RG6 | differs | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| A122 | rig.md RG7 | missing | record RG7a |
| A127 | rig.md RG8 | same | record LT11a |
| A128 | rig.md RG8 | same | record RG8d |
| A131 | rig.md RG8 | same | record LT11a |
| A132 | rig.md RG8 | missing | record RG8a |
| A134 | rig.md RG8 | missing | record RG8b |
| A138 | rig.md RG8 | missing | record RG8b; record RG8c |
| A140 | rig.md RG9 | same | record LT6d |
| A142 | rig.md RG10 | missing | record RG10a |
| A144 | rig.md RG10 check | missing | record RG10b |
| A145 | rig.md RG11 | same | record RG11a |
| A146 | rig.md RG11 | missing | record RG11a |
| A148 | rig.md RG11 | part | record RG11d |
| A150 | rig.md RG11 | same | pointer: FeatureLights.cs, FeatureLightAnchor.cs and FeatureLight.cs (anchors, point groups and names, 10.87 cm cells) |
| A153 | rig.md RG11 | missing | record RG11b |
| A156 | rig.md RG11 | missing | record RG11c |
| A157 | rig.md RG11 check | same | pointer: Docs/ArtStandards.md LT10 and §3 "The player's light"; LightGather.cs (WriteReport); FeatureLightsTests.cs (40 seeds, no per-seed position) |
| A158 | rig.md RG12 | differs | record RG12a |
| A159 | rig.md RG12 | missing | record RG12b |
| A163 | rig.md RG12 check | missing | record RG12c |
| A164 | rig.md RG13 | same | record RG13a |
| A166 | rig.md RG13 check | missing | record RG13a |
| A167 | rig.md RG14 | same | record LT10a |
| A170 | rig.md RG14 | same | pointer: Docs/Studio/tech/rendering_differences.md |
| A171 | rig.md RG14 | missing | record RG14a |
| A174 | rig.md RG14 | same | record LT10a |
| A176 | rig.md RG15 | same | pointer: LT10; Docs/Engineering.md §10 |
| A179 | rig.md RG16 | same | pointer: Docs/Studio/tech/rendering_design/04-area-lights-shadows.md l.178 |
| A181 | rig.md RG17 | same | pointer: AS §3 "Ruled in the same review" |
| A182 | rig.md RG17 | same | record RG17a |
| A189 | rig.md RG17 | part | pointer: Docs/ArtStandards.md §3, "The player's light" (no shadow map; the march on channel 0) and PlayerLightMath.cs (DistanceThreshold 130); filed: perf_budgets.json's player-light map |
| A194 | rig.md RG17 check | part | record RG17b |
| A196 | rig.md RG18 | missing | record RG18a; record RG18b |
| A197 | rig.md RG18 | missing | record RG18c |
| A198 | rig.md RG18 | missing | record RG18d |
| A199 | rig.md RG18 check | missing | record RG18a |
| A200 | rig.md RG19 | same | pointer: Docs/ArtStandards.md LT6; rendering_design/04-area-lights-shadows.md §4.2 (light layers retire) and 05-gi-fog.md (the air layer retires) |
| A204 | readability.md RD1 | same | record LT2a |
| A209 | readability.md RD1 | same | record LT8a |
| A210 | readability.md RD1 check | part | record RD1a |
| A212 | readability.md RD2 | same | record LT2a |
| A214 | readability.md RD3 | same | pointer: LT3; AS §2 EA3 |
| A217 | readability.md RD3 | differs | record RD3a; proposal (environment) |
| A220 | readability.md RD3 check | part | record ME3 |
| A221 | readability.md RD4 | same | record ME13 |
| A223 | readability.md RD4 | same | record RD4a |
| A225 | readability.md RD4 check | missing | record RD4b |
| A226 | readability.md RD4 check | same | pointer: LT14 |
| A227 | readability.md RD5 | missing | record RD5a |
| A228 | readability.md RD5 check | missing | record RD5b |
| A229 | readability.md RD5 | missing | record RD5c |
| A233 | readability.md RD5 | missing | record RD5d |
| A234 | readability.md RD6 | same | pointer: LT4 |
| A239 | readability.md RD6 check | missing | record RD6a |
| A241 | readability.md RD7 | same | record LT4a |
| A243 | readability.md RD7 check | missing | record RD7a |
| A244 | readability.md RD7 | missing | record RD7b |
| A245 | readability.md RD8 | same | record LT4b |
| A247 | readability.md RD8 check | missing | record RD8a |
| A248 | readability.md RD8 | missing | record RD8b |
| A251 | readability.md RD9 | same | record RD9c |
| A252 | readability.md RD9 | part | record RD9e |
| A253 | readability.md RD9 | same | pointer: LT5 |
| A254 | readability.md RD9 | missing | record RD9a |
| A255 | readability.md RD9 | missing | record RD9b |
| A258 | readability.md RD9 check | missing | record RD9c |
| A260 | readability.md RD9 | missing | record RD9d |
| A266 | readability.md RD10 check | missing | record RD10a |
| A267 | readability.md RD11 | same | record LT6d |
| A272 | readability.md RD11 | missing | record RD11a |
| A277 | readability.md RD11 check | missing | record RD11b |
| A278 | readability.md RD12 | missing | record RD12a |
| A279 | readability.md RD12 | same | pointer: LT6 |
| A281 | readability.md RD12 | same | record LT6a |
| A284 | readability.md RD12 | same | record LT6b |
| A285 | readability.md RD12 | missing | record RD12b |
| A286 | readability.md RD12 check | missing | record RD12c |
| A288 | readability.md RD12 | part | record LT6c |
| A294 | readability.md RD14 | same | pointer: LT7 |
| A300 | readability.md RD14 | missing | record RD14a |
| A301 | readability.md RD14 check | part | record RD14e |
| A303 | readability.md RD14 | missing | record RD14b |
| A305 | readability.md RD15 | missing | record RD15a |
| A306 | readability.md RD15 | same | record RD15b |
| A311 | readability.md RD15 | missing | record RD15c |
| A317 | readability.md RD16 | missing | record RD16a |
| A319 | readability.md RD16 | differs | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| A320 | readability.md RD17 | missing | record RD17a |
| A322 | readability.md RD18 | same | record RD18a |
| A326 | readability.md RD18 | same | pointer: Docs/Studio/tech/rendering_design/06-water.md |
| A328 | readability.md RD18 check | missing | record RD18a |
| A330 | readability.md RD19 | part | record RD19a |
| A332 | readability.md RD19 check | missing | record RD19a |
| A333 | readability.md RD19 | same | record LT1a |
| A337 | readability.md RD20 | same | pointer: LT1 |
| A340 | readability.md RD20 check | same | record RD20a |
| A341 | readability.md RD21 | same | record LT8a |
| A349 | readability.md Stand-ins | missing | record RD12b |
| A371 | readability.md Stand-ins | missing | record RD12d |
| A373 | readability.md Stand-ins | missing | record RD12e |
| A375 | readability.md Stand-ins | same | record LT8b |
| A377 | readability.md Stand-ins | missing | record RD12f |
| A381 | readability.md Stand-ins | missing | record RD14c |
| A387 | budget.md Intro | part | pointer: Docs/ArtStandards.md LT1 (two bundles, D-798); filed: perf_budgets.json's Low/Medium/High keys |
| A388 | budget.md Intro | same | pointer: Docs/Studio/tech/rendering_design/01-frame.md F4 |
| A391 | budget.md Lines | same | pointer: LightGatherRule.cs TiledCap 256; rendering-ledger R-611 |
| A392 | budget.md Lines | same | pointer: LightGatherRule.cs DynamicCap 31; LT10; 09-shadows §9.3 |
| A393 | budget.md Lines | differs | pointer: Docs/ArtStandards.md LT10 and "A zone's lights keep their shadows on Low"; rendering/09-shadows.md §9.3; filed: perf_budgets.json |
| A395 | budget.md Lines | part | pointer: Docs/ArtStandards.md §3, "The player's light" (no shadow map; the march on channel 0) and PlayerLightMath.cs (DistanceThreshold 130); filed: perf_budgets.json's player-light map |
| A397 | budget.md Lines | part | proposal (rendering) |
| A398 | budget.md Lines | differs | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| A400 | budget.md GPU lines | same | pointer: perf_budgets.json costs (ScreenSpaceShadows 1.0, ScreenspaceFog 1.0, GlobalIllumination 3.0, target 2.0) |
| A401 | budget.md GPU lines | differs | pointer: Tools/perf/perf_budgets.json (technical art's; filed) |
| A406 | budget.md LB2 | same | pointer: Docs/ArtStandards.md LT1, LT10 and "A zone's lights keep their shadows on Low" (D-798 "1e"); 04-area-lights-shadows.md (the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, 04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights |
| A410 | budget.md LB2a | part | pointer: Docs/ArtStandards.md §3, "The player's light" (no shadow map; the march on channel 0) and PlayerLightMath.cs (DistanceThreshold 130); filed: perf_budgets.json's player-light map |
| A414 | budget.md LB2a check | same | record RG17b |
| A415 | budget.md LB3 | same | record LT1a |
| A416 | budget.md LB3 | missing | record LB3a |
| A417 | budget.md LB3 check | part | record LB3b |
| A418 | budget.md LB4 | part | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| A420 | budget.md LB4 check | missing | record LB4a |
| A422 | budget.md LB5 | missing | record LB5a |
| A423 | budget.md LB5 check | missing | record LB5a |
| A428 | budget.md Tech check | part | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| A429 | budget.md Tech check | same | pointer: Tools/perf/perf_budgets.json (warn_margin 0.2, juiced 50 / 40 fps) and technical art's budgets.md (blocks over 20%, post 1.2 ms) |
| A430 | budget.md Tech check | same | pointer: LT1; 06-quality-settings |
| A431 | budget.md Tech check | missing | record LB6a |
| A432 | budget.md Tech check | same | record GR6a |
| A434 | atmosphere.md Intro | same | pointer: Docs/ArtStandards.md LT12; rendering_design/05-gi-fog.md D2h (the screenspace_fog keys, the weather attachment, lit by every light; distance fog, VolumetricLight, shaft cards and mist sheets retired) |
| A437 | atmosphere.md AT1 | same | record AT1c |
| A439 | atmosphere.md AT1 | missing | record AT1a |
| A441 | atmosphere.md AT1 check | missing | record AT1a; record AT1b |
| A443 | atmosphere.md AT2 | same | pointer: Docs/Studio/tech/rendering_design/05-gi-fog.md (fog section "retire"); rendering-ledger R-665 |
| A445 | atmosphere.md AT3 | part | record AT3a |
| A449 | atmosphere.md AT3 check | part | record AT3b |
| A450 | atmosphere.md AT4 | same | pointer: Docs/ArtStandards.md LT12; rendering_design/05-gi-fog.md D2h (the screenspace_fog keys, the weather attachment, lit by every light; distance fog, VolumetricLight, shaft cards and mist sheets retired) |
| A452 | atmosphere.md AT4 | missing | record AT4a |
| A455 | atmosphere.md AT4 | missing | record AT4b |
| A459 | atmosphere.md AT4 | missing | record AT4c |
| A460 | atmosphere.md AT4 check | same | record AT4d |
| A462 | atmosphere.md AT6 | same | pointer: rendering_design/05-gi-fog.md ("rewrite" of SG_NoiseMist; no cards) |
| A467 | atmosphere.md AT8 | missing | record AT8a |
| A468 | atmosphere.md AT8 check | missing | record AT8a |
| A469 | atmosphere.md AT9 | same | pointer: AS §3 "Ruled in the same review" |
| A470 | atmosphere.md AT9 | missing | record AT9a |
| A475 | atmosphere.md AT9 | same | pointer: rendering_design/06-water.md (_ArpgWetnessTex) |
| A482 | atmosphere.md PoE2 fog | missing | record AT10a |
| A484 | atmosphere.md PoE2 fog | missing | record AT10b |
| A485 | atmosphere.md Bundles | same | pointer: Docs/ArtStandards.md LT12; rendering_design/05-gi-fog.md D2h (the screenspace_fog keys, the weather attachment, lit by every light; distance fog, VolumetricLight, shaft cards and mist sheets retired) |
| B1 | gi.md Intro: the game's GI | same | pointer: ArtStandards LT1 ("the GI is the one addition"); Docs/Studio/tech/rendering_design/05-gi-fog.md |
| B9 | gi.md §1 switches | missing | proposal (rendering) |
| B11 | gi.md §1 table: bundles = PoE2's options | same | pointer: Docs/ArtStandards.md LT1, LT10 and "A zone's lights keep their shadows on Low" (D-798 "1e"); 04-area-lights-shadows.md (the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, 04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights |
| B12 | gi.md §1 table: effects' light | same | pointer: Docs/ArtStandards.md LT10 (an effect's light is its own Lights block); rendering_design/05-gi-fog.md (a lit effect's emission enters the GI x 20) |
| B13 | gi.md §1 retired systems | differs | pointer: rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; RoomBounce and BounceLights retired); filed: Docs/Project.md |
| B14 | gi.md §1 cubes are ours | part | record GI19a |
| B16 | gi.md §1 cost line | missing | proposal (rendering) |
| B17 | gi.md GI1 | same | record RD20a |
| B18 | gi.md GI1 uses | missing | record GI1a |
| B20 | gi.md GI1 check | same | record RD20a |
| B22 | gi.md GI2 our GI-off | same | pointer: Docs/ArtStandards.md LT1; rendering_design/04-area-lights-shadows.md (the cube ambient) and 05-gi-fog.md (diffuse cube x indirect.a; the indirect term multiplies the albedo; D2g, PoE2's own GI at its options) |
| B23 | gi.md GI2 low cube | missing | record GI2a |
| B27 | gi.md GI2 check | part | record GI2b |
| B29 | gi.md GI3 | missing | record GI3a |
| B30 | gi.md GI3 fire | differs | pointer: rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; RoomBounce and BounceLights retired); filed: Docs/Project.md |
| B38 | gi.md GI5 rule | missing | record GI5a |
| B43 | gi.md GI7 | differs | pointer: rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; RoomBounce and BounceLights retired); filed: Docs/Project.md |
| B46 | gi.md GI8 | differs | pointer: Docs/ArtStandards.md LT10; rendering_design/04-area-lights-shadows.md (EmissiveLightPool retired); filed: perf_budgets.json |
| B49 | gi.md GI8 floor pool | missing | record GI8a |
| B50 | gi.md GI8 check | missing | record GI8b |
| B53 | gi.md GI9 check | missing | record GI9a |
| B65 | gi.md GI13 check | part | record GI13a |
| B75 | gi.md GI15 always write | missing | record GI15a |
| B79 | gi.md GI15 kind median | missing | record GI15b |
| B87 | gi.md GI18 lag | missing | record GI9a |
| B88 | gi.md GI18 check | missing | record GI18a |
| B93 | gi.md GI19 cubes data | missing | record GI19a |
| B104 | gi.md GI23 built | same | pointer: Docs/ArtStandards.md LT1; rendering_design/04-area-lights-shadows.md (the cube ambient) and 05-gi-fog.md (diffuse cube x indirect.a; the indirect term multiplies the albedo; D2g, PoE2's own GI at its options) |
| B108 | gi.md GI24 built | same | pointer: 02-materials.md (the GI output given per bucket's pass, _ArpgGiPass) and rendering-ledger R-639, R-644 (what writes nothing; ARPG_NO_GI and ARPG_BASIC_DYNAMIC_SHADOWS as they are) |
| B109 | gi.md GI24 check | missing | record GI24a |
| B111 | gi.md §4 same frame | part | record GI9a |
| B116 | gi.md §5 camera ships | differs | pointer: rendering_design/03-device-options-post.md (RenderOptionsSetupTests: no TAA) and rendering_differences.md (SMAA ULTRA); filed: Docs/Project.md |
| B120 | gi.md §5 no character lights | same | pointer: ArtStandards LT6 |
| B123 | gi.md §5 run speed | missing | record GIC1 |
| B124 | gi.md Case 1 | missing | record GIC1 |
| B125 | gi.md Case 2 | missing | record GIC2 |
| B126 | gi.md Case 3 | missing | record GIC3 |
| B127 | gi.md Case 4 | missing | record GIC4 |
| B128 | gi.md Case 5 | missing | record GIC5 |
| B129 | gi.md Case 6 | missing | record GIC6 |
| B130 | gi.md Case 8 | missing | record GIC8 |
| B131 | gi.md Case 9 | missing | record GIC9 |
| B132 | gi.md Response test | missing | record GIC10 |
| B134 | gi.md Look: floor | missing | record GI20a |
| B136 | gi.md Look: surround and black | missing | record GI20b |
| B137 | gi.md Unlit surround defined | missing | record GI20c |
| B139 | gi.md Walls a light reaches | missing | record GI20c |
| B140 | gi.md Whole set | missing | record GI20d |
| B143 | gi.md Effect light rule | missing | record GI8c |
| B144 | gi.md Effect light numbers | missing | record GI8d |
| B148 | gi.md §6 area file | same | record GI15a |
| B153 | poe2-model.md Intro: PoE2 is the model | same | record LK2 |
| B154 | poe2-model.md Intro: copy rule | same | record LK3 |
| B158 | poe2-model.md Intro: copied values | part | record LK9 |
| B159 | poe2-model.md Intro: textures | same | record LK3 |
| B162 | poe2-model.md PM1 for us | differs | pointer: Docs/ArtStandards.md LT10, LT16 and LT13; filed: Docs/Project.md |
| B164 | poe2-model.md PM2 for us | differs | pointer: Docs/ArtStandards.md LT10, LT16 and LT13; filed: Docs/Project.md |
| B166 | poe2-model.md PM3 for us | same | pointer: ArtStandards LT9 ("nothing direction-dependent rides on a tile"); Docs/Project.md ("nothing is baked in the editor") |
| B175 | poe2-model.md PM4 for us | same | pointer: Docs/Studio/tech/rendering_design/04-area-lights-shadows.md; ArtStandards LT10 |
| B176 | poe2-model.md PM4 Low and player | same | pointer: Docs/ArtStandards.md LT1, LT10 and "A zone's lights keep their shadows on Low" (D-798 "1e"); 04-area-lights-shadows.md (the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, 04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights |
| B180 | poe2-model.md PM5 contact sources | differs | pointer: rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; RoomBounce and BounceLights retired); filed: Docs/Project.md |
| B182 | poe2-model.md PM6 for us | same | pointer: Docs/Studio/tech/rendering_design/04-area-lights-shadows.md |
| B184 | poe2-model.md PM7 for us | same | pointer: ArtStandards LT10 ("the four maps") |
| B186 | poe2-model.md PM8 for us | same | pointer: Docs/Studio/tech/rendering_design/02-materials.md |
| B196 | poe2-model.md PM9 for us | same | pointer: Docs/ArtStandards.md LT1; rendering_design/04-area-lights-shadows.md (the cube ambient) and 05-gi-fog.md (diffuse cube x indirect.a; the indirect term multiplies the albedo; D2g, PoE2's own GI at its options) |
| B200 | poe2-model.md PM11 for us | differs | pointer: Docs/ArtStandards.md LT1; filed: Docs/Project.md |
| B204 | poe2-model.md PM12 for us | missing | record GI2a |
| B208 | poe2-model.md PM14 for us | missing | record PM14a |
| B214 | poe2-model.md PM15 for us | same | pointer: ArtStandards LT12, LT13 |
| B216 | poe2-model.md PM16 for us | differs | pointer: rendering_design/03-device-options-post.md (RenderOptionsSetupTests: no TAA) and rendering_differences.md (SMAA ULTRA); filed: Docs/Project.md |
| B221 | poe2-model.md PM18 for us | same | pointer: ArtStandards LT16 |
| B225 | poe2-model.md PM20 for us | same | record LT4b |
| B227 | poe2-model.md PM21 for us | part | record RD15b |
| B233 | poe2-model.md PM25 for us | part | record GR4b |
| B235 | poe2-model.md PM26 for us | part | record PM26a |
| B238 | poe2-model.md PM27 camera | missing | record PM27a |
| B242 | poe2-model.md PM28 for us | part | pointer: Docs/ArtStandards.md §3, "The player's light" and Docs/Reference/PoE2/rendering/08-lights.md (the blindness ramp and the x 0.5) |
| B243 | poe2-model.md PM28 RG17 | same | pointer: Docs/ArtStandards.md §3 "The player's light" (800 units x max(0.5, 1 + stat / 100), D-491) |
| B245 | poe2-model.md PM29 for us | part | record GR2d |
| B247 | poe2-model.md PM30 for us | missing | record GI15a |
| B252 | poe2-model.md PM31 for us | same | pointer: Docs/ArtStandards.md LT16; rendering_design/04-area-lights-shadows.md §4.3 F and §4.6 (<object>.lights.json beside its prefab, the .ao block's keys) |
| B253 | poe2-model.md PM31 shares rule | same | record LT18c |
| B256 | poe2-model.md PM24 for us | part | record LT7a |
| B258 | poe2-model.md PM22 for us | same | pointer: ArtStandards §3 "The player's light" |
| B260 | poe2-model.md PM23 for us | same | pointer: Docs/ArtStandards.md §3 "One fixed look per zone" (whose call it is stays in the skill, decision record 0011) |
| B262 | metrics.md Intro: who decides | same | record LT15a |
| B265 | metrics.md §1 camera | same | pointer: Docs/Studio/tech/rendering_design/01-frame.md (`GameCameraPose` yaw 45°, pitch 48.717°, 21.4 m, fov 30°; lead 0.51 m); ArtStandards EA22 (48.71°) |
| B268 | metrics.md §1 camera planes | differs | pointer: rendering_design/01-frame.md (TheCameraTakesTheAreaPlanes: an area's planes set the camera) |
| B271 | metrics.md §1 yardstick | missing | record ME1 |
| B287 | metrics.md Monster M5 ruling | same | record RD12d |
| B290 | metrics.md M14 pass line | missing | record RD12c |
| B296 | metrics.md Pair tolerance | missing | record RD19b |
| B298 | metrics.md Bundle upscalers | same | pointer: Docs/Studio/tech/rendering_design/03-device-options-post.md (1/1.7); Docs/Studio/tech/vendor_upscalers.md |
| B300 | metrics.md §2 uncalibrated | same | record LT15a |
| B303 | metrics.md §2 all-floor view | missing | record ME2 |
| B305 | metrics.md Band: frame median | part | record ME8 |
| B306 | metrics.md Band: frame spread | part | record ME10 |
| B307 | metrics.md Band: frame p99 | part | record ME11 |
| B308 | metrics.md Band: floor median | part | record ME12 |
| B309 | metrics.md Band: floor above edge | differs | record ME3 |
| B310 | metrics.md Band: floor near black | part | record ME9 |
| B311 | metrics.md Band: frame near black | part | record ME13 |
| B312 | metrics.md Band: lowest; p5 | part | record ME14 |
| B313 | metrics.md Band: floor chroma, hue | part | record ME15 |
| B314 | metrics.md Band: player stands off | part | record RD11b |
| B315 | metrics.md Band: monster stands off | differs | record RD12d |
| B316 | metrics.md Band: telegraph | part | record RD14c; record RD14d |
| B317 | metrics.md Band: beacon | part | record RD9c |
| B318 | metrics.md Band: large effect | missing | record ME4 |
| B324 | metrics.md Stills: player pool rule | missing | record ME5 |
| B328 | metrics.md Play floor | missing | record ME6 |
| B337 | metrics.md §3 both bundles | same | record LT1a |
| B341 | metrics.md §3 post on | same | record LT13a |
| B342 | metrics.md §3 no area file | missing | record ME7 |
| B350 | metrics.md §3 calibration screen | same | record GR11a |
| B362 | grade.md Intro: chain is PoE2's | differs | pointer: Docs/ArtStandards.md LT10, LT16 and LT13; filed: Docs/Project.md |
| B365 | grade.md GR1 not post | same | record GR9a |
| B367 | grade.md GR2 | same | pointer: Docs/ArtStandards.md LT13 and LT16; rendering_design/04-area-lights-shadows.md (AreaFileImporter, EnvironmentSettings, AreaSector, AreaRegion) |
| B370 | grade.md GR2 variants | part | record GR2c |
| B371 | grade.md GR2 region kinds | same | pointer: Docs/Studio/tech/rendering_design/04-area-lights-shadows.md §4.3 |
| B375 | grade.md GR2 fragment | same | pointer: Docs/Reference/PoE2/zone-generation-design.md §3.2 |
| B378 | grade.md GR2 one look | missing | record GR2a |
| B380 | grade.md GR2 check | missing | record GR2b |
| B381 | grade.md GR3 | part | record GR3b |
| B382 | grade.md GR3 camera | same | pointer: rendering_design/01-frame.md (GameCameraPose: 21.4 m, offset 16.1 m up and 14.1 m back from the look-at) |
| B384 | grade.md GR3 check | missing | record GR3a |
| B385 | grade.md GR4 | same | pointer: Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md (no Post Exposure; PostChainRenderTests 0.5 reads 188, 1.0 reads 255; grading mode and LUT size unused; no Volume carries the look) |
| B388 | grade.md GR4 check | missing | record GR4a |
| B389 | grade.md GR5 | differs | pointer: Docs/ArtStandards.md §3, "None" (D-689) |
| B392 | grade.md GR5 built | same | pointer: Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md (no Post Exposure; PostChainRenderTests 0.5 reads 188, 1.0 reads 255; grading mode and LUT size unused; no Volume carries the look) |
| B398 | grade.md GR5 check | missing | record GR5a |
| B399 | grade.md GR6 | same | record GR6b |
| B402 | grade.md GR6 check | part | record GR6a |
| B405 | grade.md GR6 no fill | same | record RD7a |
| B407 | grade.md GR7 bloom_strength | same | pointer: 06-quality-settings.md (default `bloom_strength` 1.0) |
| B409 | grade.md GR7 monster | part | record GR7b |
| B410 | grade.md GR7 defaults | missing | record GR7a |
| B412 | grade.md GR7 check | missing | record GR7b |
| B415 | grade.md GR8 | same | record GR8b |
| B420 | grade.md GR8 ours | missing | record GR8a |
| B422 | grade.md GR8 check | part | record GR8b |
| B423 | grade.md GR9 | missing | record GR9a |
| B431 | grade.md GR11 parked | same | record GR11a |
| B436 | grade.md HDR output | part | record GR11c |
| C2 | SKILL.md Intro, para 1 | missing | record LK1 |
| C3 | SKILL.md Intro, para 1 | missing | record LK2 |
| C4 | SKILL.md Intro, para 1 | same | pointer: ARPG AGENTS.md (Unity 6000.6.5f1); rendering_design.md and its parts (URP 17.6.0 embedded and patched, Forward+, PoE2's lights, shadows, GI, fog and post) |
| C7 | SKILL.md What the craft covers, bullet 2 | same | pointer: Docs/ArtStandards.md LT16; rendering_design.md G3 and 04-area-lights-shadows.md §4.2 (the .env keys); FeatureLights.cs (each light on the feature it names) |
| C14 | SKILL.md Core principles, bullet 1 | same | pointer: Docs/ArtStandards.md LT1 |
| C16 | SKILL.md Core principles, bullet 2 (RG2) | same | record RG2e |
| C17 | SKILL.md Most forgotten (RD1) | same | pointer: Docs/ArtStandards.md LT2 |
| C18 | SKILL.md Most forgotten (RD3, RD4) | same | pointer: Docs/ArtStandards.md LT3 (and §2 EA3: floor p50 at least 10% above edge p50) |
| C19 | SKILL.md Most forgotten (RD6, RD7) | same | record LT4a |
| C20 | SKILL.md Most forgotten (RD9) | same | pointer: Docs/ArtStandards.md LT5 |
| C21 | SKILL.md Most forgotten (RD10) | missing | record RD10a |
| C22 | SKILL.md Most forgotten (RD11, RD12) | part | record RD12a |
| C23 | SKILL.md Most forgotten (RD12 tail) | same | record LT6a |
| C24 | SKILL.md Most forgotten (RD19, RD20) | same | record RD19a |
| C27 | SKILL.md Most forgotten (RG17) | same | pointer: Docs/ArtStandards.md §3 "Ruled in the same review", the player's light |
| C28 | SKILL.md Most forgotten (RG17, LB2a) | same | pointer: Docs/ArtStandards.md §3 "The player's light" (no map; the march on channel 0, D-798 "1d") and 04-area-lights-shadows.md §4.2 (raster bias); filed: rendering_differences.md 4-D19, 04 §4.1, §4.2 and §4.6, rendering_design.md's D-631 row |
| C30 | SKILL.md Most forgotten (RD14) | same | pointer: Docs/ArtStandards.md LT7 |
| C33 | SKILL.md Most forgotten (RG6) | same | pointer: Docs/ArtStandards.md LT10, LT16 |
| C34 | SKILL.md Most forgotten (RG15) | same | pointer: Docs/ArtStandards.md LT10 |
| C35 | SKILL.md Most forgotten (AT1) | same | pointer: Docs/ArtStandards.md LT12 |
| C36 | SKILL.md Most forgotten (AT4) | same | pointer: Docs/ArtStandards.md LT12 |
| C38 | SKILL.md Most forgotten (GR6) | same | pointer: Docs/ArtStandards.md LT14 |
| C42 | SKILL.md Most forgotten (RG5a) | same | pointer: Docs/ArtStandards.md LT18 |
| C43 | SKILL.md Most forgotten (metrics §2) | same | record LT15a |
| C45 | SKILL.md Approach step 1 | same | pointer: Docs/Reference/PoE2Sources.md "The order and the copying rule"; Docs/Direction.md |
| C50 | SKILL.md Approach, closing para | same | pointer: Docs/ArtStandards.md LT16 and Docs/Engineering.md §7 (no hand edits in a generated scene); 04-area-lights-shadows.md (EnvironmentSettings applies the area file) |
| C65 | reference-zones.md Intro | differs | record LK4 |
| C66 | reference-zones.md Intro | same | pointer: Docs/Reference/PoE2Sources.md "The order and the copying rule" |
| C103 | reference-zones.md §4 The Cisterns, what to take | same | record LK5 |
| C129 | reference-zones.md §7 Culverts | same | record LK5 |
| C130 | reference-zones.md §7 Culverts, water | part | pointer: rendering_design/01-frame.md (URP's SSR retired in D1); filed: rendering-ledger R-567 |
| C133 | reference-zones.md §7 Act 5 additions, pools | same | record RD5c |
| C139 | reference-zones.md §7 Act 5 additions, vault opening | same | record RG2c |
| C145 | review.md §1 rubric, Reading the fight (RD16) | missing | record RD16a |
| C147 | review.md §1 rubric, Guidance (RD17) | missing | record RD17a |
| C152 | review.md §1 monsters standard | part | record LT6b |
| C156 | review.md §2 LH1 | same | record RD11b |
| C157 | review.md §2 LH2 | missing | record RD12c |
| C160 | review.md §2 LH3 | part | record RD14e |
| C161 | review.md §2 LH4 | same | record RD4b; record ME3 |
| C162 | review.md §2 LH5 | part | record RD19b |
| C163 | review.md §2 LH6 | same | record RD20a |
| C165 | review.md §2 LH7 | missing | record LH7 |
| C166 | review.md §2 LH8 | same | record LB5a |
| C167 | review.md §2 LH9 (RG2) | same | record RG2d |
| C168 | review.md §2 LH9 (RG11) | missing | record RG11a |
| C169 | review.md §2 LH10 | same | record GR6a |
| C173 | review.md §3 layout, tall masses | differs | proposal (zones) |
| C182 | review.md §3 layout, height | same | record AT4e |
| C183 | review.md §3 dressed zone, value band | same | record RD3b |
| C186 | review.md §3 dressed zone, mounts | same | record RG5l |
| C187 | review.md §3 dressed zone, mounts | same | pointer: Docs/ArtStandards.md LT16; rendering_design/04-area-lights-shadows.md §4.3 F and §4.6 (<object>.lights.json beside its prefab, the .ao block's keys) |
| C190 | review.md §3 dressed zone, wet | same | pointer: rendering_design/06-water.md (_ArpgWetness retires) |
| C191 | review.md §3 dressed zone, casters | same | record RG14c |
| C192 | review.md §3 dressed zone, no cards | same | pointer: rendering_design/05-gi-fog.md (shaft cards and mist sheets retire); Docs/ArtStandards.md LT12 |
| C202 | toolbox.md Intro | same | pointer: ARPG AGENTS.md (6000.6.5f1); Docs/Studio/tech/rendering_design.md |
| C204 | toolbox.md Intro | same | pointer: Docs/ArtStandards.md §3 header (D-798 "1a"); rendering_design/03-device-options-post.md |
| C205 | toolbox.md TB1 | same | pointer: rendering_differences.md 4-D10 (directional_limited drawn, cut to its volume); Docs/ArtStandards.md LT10 and LT16; filed: 04-area-lights-shadows.md's "parsed and not drawn" |
| C212 | toolbox.md TB2 | same | pointer: rendering_design/04-area-lights-shadows.md §4.3 G (attenuation.y 0: URP's own falloff for scene-view and preview lights) |
| C215 | toolbox.md TB3 | differs | pointer: Docs/Reference/PoE2/rendering/08-lights.md §8.5 and Docs/ArtStandards.md LT10 (256 tiled plus 31 dynamic); filed |
| C217 | toolbox.md TB3 | same | pointer: rendering_design/01-frame.md (near 0.75 m, far 30 m); 08-lights.md §8.5 and LightGather.cs (a light's bounds against the view's six planes) |
| C220 | toolbox.md TB4 | same | record RG18c |
| C222 | toolbox.md TB4 | same | pointer: rendering_design/04-area-lights-shadows.md §4.3 H (our rows, 42 reserved) and PhotometricProfiles.cs (flat until lighting authors them) |
| C229 | toolbox.md TB6 | same | pointer: Docs/ArtStandards.md LT1, LT10 and "A zone's lights keep their shadows on Low" (D-798 "1e"); 04-area-lights-shadows.md (the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, 04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights |
| C230 | toolbox.md TB6 | differs | pointer: Docs/Reference/PoE2/rendering/09-shadows.md §9.5 (a spot's near plane 0.1 x range); filed |
| C231 | toolbox.md TB6 | same | pointer: rendering_differences.md 4-D09 |
| C233 | toolbox.md TB6 | missing | proposal (rendering) |
| C235 | toolbox.md TB6, march | same | pointer: Docs/ArtStandards.md §3 "The player's light" (no map; the march on channel 0, D-798 "1d") and 04-area-lights-shadows.md §4.2 (raster bias); filed: rendering_differences.md 4-D19, 04 §4.1, §4.2 and §4.6, rendering_design.md's D-631 row |
| C236 | toolbox.md TB6, holes | same | pointer: rendering_differences.md 4-D21; 09-shadows.md §9.3 (OverrideDepth) |
| C237 | toolbox.md TB6a | same | pointer: Docs/ArtStandards.md §3 "The player's light" (no map; the march on channel 0, D-798 "1d") and 04-area-lights-shadows.md §4.2 (raster bias); filed: rendering_differences.md 4-D19, 04 §4.1, §4.2 and §4.6, rendering_design.md's D-631 row |
| C239 | toolbox.md TB7 | same | pointer: Docs/ArtStandards.md LT6 |
| C241 | toolbox.md TB7 | same | pointer: rendering_design/04-area-lights-shadows.md §4.2 and 05-gi-fog.md (light layers and the air bit retire); RenderLayers.cs (the bits) |
| C245 | toolbox.md TB8 | same | record GI19a |
| C246 | toolbox.md TB8 | same | pointer: rendering_differences.md 4-D15 and AreaEnvironment.cs (URP's own shaders take the diffuse cube as ambient probe and the specular as reflection, x env_brightness) |
| C247 | toolbox.md TB8 | same | pointer: rendering_design/04-area-lights-shadows.md §4.2 (ambient gradient, RenderSettings ambient, RoomBounce, BounceLights, RoomReflections and room probes retire; PoE2 has no static bake) |
| C249 | toolbox.md TB8a | same | record LT13a |
| C251 | toolbox.md TB9 | same | pointer: rendering_design/04-area-lights-shadows.md and 05-gi-fog.md (no SSAO, D-689; material AO x the GI's visibility) and 02-materials.md (the bent-normal contact shadow) |
| C252 | toolbox.md TB10 | differs | pointer: rendering_design/01-frame.md (URP's SSR retired in D1); filed: rendering-ledger R-567 |
| C253 | toolbox.md TB11 | same | pointer: rendering_design/05-gi-fog.md (5-D11) |
| C256 | toolbox.md TB12 | same | pointer: rendering_design/05-gi-fog.md (R-663) |
| C258 | toolbox.md TB12 | same | pointer: rendering_design/05-gi-fog.md |
| C260 | toolbox.md TB12 | same | pointer: rendering_design/05-gi-fog.md (VolumetricLight, distance fog, shaft cards, mist sheets retire) and 04-area-lights-shadows.md §4.2 (HazePresets become timed overrides of area files) |
| C262 | toolbox.md TB13 | same | pointer: Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md |
| C265 | toolbox.md TB13 | same | pointer: Docs/ArtStandards.md §3 "None" (D-689) and rendering_design/03-device-options-post.md (no curve, a clip at the encode) |
| C268 | toolbox.md TB13 | same | pointer: Docs/ArtStandards.md LT13 and rendering_design/04-area-lights-shadows.md §4.6 (the region and marker blend replaces Volume profiles) |
| C277 | toolbox.md TB16 | missing | proposal (rendering) |
| C280 | workflow.md §1 brief | missing | record LK6 |
| C282 | workflow.md §1 inputs, layout | missing | record RG11a |
| C294 | workflow.md PR1 step 8 | same | record LK4 |
| C299 | workflow.md §4 intro | same | pointer: Docs/ArtStandards.md LT16 and Docs/Engineering.md §7 (no hand edits in a generated scene); 04-area-lights-shadows.md (EnvironmentSettings applies the area file) |
| C311 | workflow.md PR3 step 3 | same | pointer: Docs/ArtStandards.md LT6 |
| C323 | workflow.md §5 table, area file | same | pointer: rendering_design/04-area-lights-shadows.md (Assets/Game/Art/Areas/<zone>/*.env, AreaFileImporter; Cubemaps/; lighting_rig.json retires) and 05-gi-fog.md; FeatureLights.cs (light_objects.json version 2); .gitattributes (LFS) |
| C328 | rules-evidence.md LT1 rule | same | pointer: Docs/ArtStandards.md LT1, LT10 and "A zone's lights keep their shadows on Low" (D-798 "1e"); 04-area-lights-shadows.md (the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, 04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights |
| C330 | rules-evidence.md LT2 rule | same | pointer: Docs/ArtStandards.md LT2 |
| C332 | rules-evidence.md LT3 rule | same | pointer: Docs/ArtStandards.md LT3 |
| C334 | rules-evidence.md LT4 rule | same | record LT4a |
| C336 | rules-evidence.md LT5 rule | same | pointer: Docs/ArtStandards.md LT5 |
| C338 | rules-evidence.md LT6 rule | differs | pointer: Docs/ArtStandards.md LT6 |
| C340 | rules-evidence.md LT7 rule | same | pointer: Docs/ArtStandards.md LT7 |
| C344 | rules-evidence.md LT9 rule | same | pointer: Docs/ArtStandards.md LT9 |
| C346 | rules-evidence.md LT10 rule | same | pointer: Docs/ArtStandards.md LT10 |
| C348 | rules-evidence.md LT11 rule | same | pointer: Docs/ArtStandards.md LT11 |
| C350 | rules-evidence.md LT12 rule | same | pointer: Docs/ArtStandards.md LT12 |
| C352 | rules-evidence.md LT13 rule | same | pointer: Docs/ArtStandards.md LT13 |
| C354 | rules-evidence.md LT14 rule | same | pointer: Docs/ArtStandards.md LT14 |
| C356 | rules-evidence.md LT15 rule | same | record LT15a |
| C358 | rules-evidence.md LT16 rule | same | pointer: Docs/ArtStandards.md LT16 |
| C362 | rules-evidence.md LT18 rule | differs | record LT18a |
| C366 | scope.md §1 loaders | same | pointer: rendering_design/04-area-lights-shadows.md; templates/area_env.md |
| C367 | scope.md §1 | same | pointer: Docs/ArtStandards.md LT13; rendering_design/03-device-options-post.md (no Post Exposure; PostChainRenderTests 0.5 reads 188, 1.0 reads 255; grading mode and LUT size unused; no Volume carries the look) |
| C370 | scope.md §2 lights on a prop | same | pointer: rendering_design/04-area-lights-shadows.md §4.6; Docs/ArtStandards.md §2 EA27 (written LightSocket_<kind>) |
| C371 | scope.md §2 lights not on a prop | part | record RG11d |
| C373 | scope.md §2 lit cues | missing | record RD10a |
| C379 | scope.md §4 bullet 1 | same | pointer: Docs/ArtStandards.md LT1, LT10 and "A zone's lights keep their shadows on Low" (D-798 "1e"); 04-area-lights-shadows.md (the pick by type, no hysteresis or fade; maps S/2 of a 4,096 or 2,048 atlas); filed: rendering_differences.md 4-D22, 04 §4.1, §4.6 and ShadowPickTests, perf_budgets.json's _lights |
| C381 | scope.md §4 bullet 2 | same | record RG2d |
| C382 | scope.md §4 bullet 3 | same | pointer: Docs/ArtStandards.md §3 "The player's light" (RG17) |
| C384 | scope.md §5 older lighting | same | record LK7 |
| C386 | scope.md §5 assets | same | record LK3 |
| C391 | scope.md §5 extract | same | record LK8 |
| C392 | scope.md §5 images | part | record LK4 |
| C393 | scope.md §5 story | missing | record LK6 |
| C396 | scope.md §6 numbers | same | record LT15a |
| C398 | sources.md Intro | same | pointer: Docs/Reference/PoE2Sources.md |
| C404 | sources.md Client: textures | same | pointer: Docs/Direction.md; Docs/Reference/PoE2Sources.md |
| C417 | sources.md Other games, licences | same | record LK4 |
| C431 | templates/area_env.md Intro | same | pointer: Docs/ArtStandards.md LT16; rendering_design/04-area-lights-shadows.md §4.6 |
| C432 | templates/area_env.md Format | same | pointer: rendering_design/04-area-lights-shadows.md |
| C435 | templates/area_env.md Where it lives | same | pointer: rendering_design/04-area-lights-shadows.md (Assets/Game/Art/Areas/<zone>/*.env, AreaFileImporter; Cubemaps/; lighting_rig.json retires) and 05-gi-fog.md; FeatureLights.cs (light_objects.json version 2); .gitattributes (LFS) |
| C436 | templates/area_env.md Where it lives | same | pointer: Docs/ArtStandards.md LT13; rendering_design/04-area-lights-shadows.md |
| C442 | templates/area_env.md Never copy | same | pointer: Docs/Direction.md and rendering_differences.md 3-D12 (our own 16-cubed LUTs); rendering_design/04-area-lights-shadows.md §4.4 (CubemapBake) |
| C446 | templates/area_env.md Table: camera | differs | pointer: rendering_design/01-frame.md (TheCameraTakesTheAreaPlanes: an area's planes set the camera) |
| C450 | templates/bands.json status | same | record LT15a |
| C451 | templates/bands.json frame_p50, floor_p50 | missing | record ME8; record ME12 |
| C452 | templates/bands.json floor_minus_edge_min | differs | record ME3 |
| C453 | templates/bands.json near_black_floor_max, over_90_max | missing | record ME9; record ME16 |
| C454 | templates/bands.json player, figure, monster | missing | record RD11b |
| C455 | templates/bands.json telegraph | missing | record RD14c; record RD14d |
| C456 | templates/bands.json beacon, decor | missing | record RD1a |
| C460 | templates/capture_sheet.md §2 bundles | same | record LT1a |
| C466 | templates/light_objects.json _about | missing | record RG11a |
| C477 | templates/lighting_spec.md §6 post | same | pointer: rendering_design/03-device-options-post.md (GR7, GR9) |
| C488 | templates/review_checklist.md Step 13 (RG10) | missing | record RG10b |
| C489 | templates/review_checklist.md Step 14 (GR11) | missing | record GR11b |
| C501 | templates/targets.md §8 palette | same | record LT5a |
| C502 | templates/targets.md §9 atmosphere | same | pointer: Docs/ArtStandards.md LT12; rendering_design/05-gi-fog.md D2h (the screenspace_fog keys, the weather attachment, lit by every light; distance fog, VolumetricLight, shaft cards and mist sheets retired) |
| C504 | templates/targets.md §11 budget | same | pointer: Docs/ArtStandards.md §3 (Low is PoE2's Steam Deck block, D-798 "1a", "1e"); 06-quality-settings.md §6.1 (light_quality 0); 08-lights.md §8.5 (above light_quality drops); 04-area-lights-shadows.md (maps S/2); filed: rendering_differences.md 4-D22, 03-device-options-post.md's light_quality 2 in every bundle |
