# Post-processing and grade

Post goes on last and stays restrained. It can't fix a composition, and in a dark game its mistakes land on the two
things players complain about: blacks that aren't black, and a screen they have to squint at. The post chain is PoE2's
(technical art's `post-chain.md`; the design's `Docs/Studio/tech/rendering_design/03-device-options-post.md`; client
0.5.5.10): a zone sets only its area file's `camera.exposure`, `post_processing` and `post_transform` keys, and the
player's options set the rest. A zone's Volume profile no longer moves bloom, tone mapping, vignette, colour adjustments
or a lookup. Setting names are checked in `toolbox.md`.

## Rules

**GR1. Post is the last step and is invisible as post.** The grade and the bloom go on after the lights read without
them, and a viewer shouldn't be able to name them (a practitioner's rule: Adam Alexander, lighting artist at Hardsuit
Labs, in his 80.lv interview on lighting for games; our own craft research states it as "post goes on last and stays
restrained"). The vignette is PoE2's fixed one (GR9) and the fog is the area's own (`atmosphere.md`), so neither is post
a zone adds. Effects avoid pure white and pure black (Riot's League of Legends VFX style guide).
*Check:* the capture set includes each key capture with the zone's grade off (an empty `post_transform.texture` binds
the identity and skips the step: technical art's `post-chain.md` PC3) and `bloom_strength` 0; the readability checklist
already passes there. A judge working only from the captures and the numbers scores the rubric's restraint row
(`review.md`).

**GR2. One area file per zone; regions, sectors and markers for the places that differ.** The zone's look data is
lighting's: lighting writes the zone's area file, and environment art writes its `water` and ground keys. The area
settings and their blend are PoE2's, read from the client 0.5.5.10 (`Docs/Reference/PoE2/rendering/07-area-settings.md`
§7.3 to §7.6; the design's `Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.3 A to E; technical art's
`lighting-support.md` L9). A zone's look is its `.env` file in PoE2's keys and units (`templates/area.env`), imported by
`AreaFileImporter` and applied by `EnvironmentSettings`. A place that differs (a crypt mouth, a roofed run, a boss room)
is a variant file of the zone's row in `environments.json` (base file, variant files and weights), and usually a small
override of its area (`poe2-model.md` PM29). It is reached the ways PoE2 reaches one, all blended every frame by
`AreaMixer` and `AreaBlender` with PoE2's rule for every key type:
- a **region** (`AreaRegion`: a rectangle of tiles, a layer and `blend_tiles`), handed over by zone generation, so it
  turns with its tiles;
- a **sector** (`AreaSector`, `AreaSectorBox`: width, height and `env_margin` in cells, `env_override` an area file), a
  feathered box blended over every region;
- a **transition marker** (`EnvironmentMarker`: `env_line_start`, `env_line_end`, `env_radial_point`, `env_abyss_node`),
  whose place weighs its region's base file against its first variant;
- a **timed override** (`AddOverride` / `RemoveOverride`, fading at 1 / max(|s|, 1e-7)) for a gameplay state.

A string key (a grade, a cube) keeps two names and their weights: the grade blends by them (GR8); each cube binds its
heaviest name, with no cross-fade (technical art's `lighting-support.md` L5).
**Where the regions come from: zone generation's environment areas, so a zone's lighting is a list of environments by
area** (read from the client 0.5.5.10: `Docs/Reference/PoE2/zone-generation/16-overlays-storeys-finish.md` §5.3, pass
23, `Pass23Environments`; `Docs/Reference/PoE2/rendering/07-area-settings.md` §7.3 and §7.4 step 1). Pass 23 leaves one
area for each sub graph record (its rectangle in tiles and the master's `Environment` row, else its first
`EnvironmentN`, else the world area's `Environments` row), then one for each sector a master's `EnvironmentSector` line
names, then one for each room laid for a graph node tagged `zone=N` (the master's `EnvironmentN`); a graph's
`EnvironmentOverride` names a whole sub graph's. Its 20-byte entry is the region record rendering's blend reads, field
for field: the rectangle in tiles, the u16 row, the byte zone generation calls the sub graph index (0xff for a sector's
or a zone's) and rendering the layer, and the signed byte `EnvMargin`, which is the region's `blend_tiles`. That last
match is our own deduction from the two layouts matching, not a traced read: the zone-generation reading had not found
`EnvMargin`'s reader, and the rendering reading has the blend distance in tiles read at 0x142ad5330. Lighting's keys sit
in lighting's own fragment of the zone's master file, the `.tsi` (`Docs/Reference/PoE2/zone-generation-design.md` §3.2
says where each craft's fragment sits and how they are joined): `Environment`, `EnvironmentN`, `EnvironmentSector`,
`EnvironmentPreload` and `EnvMargin`. The `zone=N` tags on a graph's nodes, a graph's `EnvironmentOverride` and the
sectors in a room are level design's: lighting states which room, sector or sub graph needs which environment. Most of
PoE2 writes none of them: 76 master files set `Environment`, 32 `EnvironmentSector`, 4 `Environment1`/`Environment2` and
14 `EnvMargin` (1 to 12) (`Docs/Reference/PoE2/zone-generation/03-master-file-and-lists.md`, rows 33 and 63 to 65); the
rest take the world area's row. So a zone with one look leaves the fragment out and its world area names its row (game
design's zone data, the seam); each row is a line of `environments.json`, matched by id (`EnvironmentArea.Environment`).
*Not joined yet:* no generated scene hands `TerrainResult.EnvironmentAreas` to `EnvironmentSettings.SetRegions`.
*Check:* the lighting spec §6 (`templates/lighting_spec.md`) lists every area file with what reaches it (region, sector,
marker or override), the master-file line or graph tag that lays it, and its blend; no two zones share a file by
accident.

**GR3. Areas blend by where the player is, not where the lens is.** The camera sits 21.4 m up and back from the player
(16 m up, 15 m back), so a region weighs the player's place, or rooms would change look by where the camera hangs. A
region's weight is max(1 − (dx + dy) / (`blend_tiles` × 250 units), 0), dx and dy the city-block distances outside its
rectangle; with no player the first region weighs 1 (read from the client:
`Docs/Reference/PoE2/rendering/07-area-settings.md` §7.3; the design's `04-area-lights-shadows.md` §4.3 C).
*Check:* walk the stand-in across a region's edge: the blend completes over its `blend_tiles` as the figure crosses, not
before or after (`EnvironmentSettingsTests`, a walk across a region).

**GR4. Exposure is fixed per zone: the area's `camera.exposure`** (PoE2's uber, `postprocessuber.hlsl`:1270-1294, client
0.5.5.10; `Docs/Reference/PoE2/rendering/12-post.md` §12.9; the design's `03-device-options-post.md` §3.6; technical
art's `post-chain.md` PC3, PC4). The chain multiplies the colour by max(1, `exposure`): an exposure at or under 1 leaves
the image as lit, and only one above 1 brightens. The same key reaches the bloom, as exposure × 0.3 × `bloom_strength`,
so a zone's exposure moves its bloom even where it can't move the image. Its default is 0.99; 527 of PoE2's 870 area
files set it, at a median of 1 (`Docs/Reference/PoE2/rendering/tables/area-keys.csv`): darkness is set with the lights
(`poe2-model.md` PM25). It blends with the rest of the area (GR2). There is no eye adaptation, as in PoE2: adaptation
would lift the blacks the lights hold (general lighting practice, with no source named). URP's Post Exposure no longer
draws.
*Check:* the area file's `camera.exposure` is in the lighting spec §6; nothing adapts exposure at runtime.

**GR5. There is no tone curve, and a project-wide look switch is the director's call.** PoE2's uber has no tone curve
(technical art's `post-chain.md` PC3; `postprocessuber.hlsl`:820-830, 1270-1294, client 0.5.5.10), and the director
decided the game has none either: tonemapping "None". A project-wide look switch is argued by lighting with captures,
measured by technical art for black point and cost, and decided by the director. The game's image is PoE2's: linear HDR
× max(1, exposure), the area's grade over l = max(R, G, B, 1), a dither in SDR only, PoE2's vignette, and a hard clip at
the SDR encode, so a value over 1 goes to white with no shoulder; a flat patch at linear 0.5 reads 188 and one at 1.0 or
above 255 (`PostChainRenderTests`). The grade works on the HDR colour by construction, so URP's grading mode and LUT
size no longer matter. PoE2's darkness and its highlight control are its light and emissive levels, not a curve
(technical art's reading of the client's renderer shaders): the emissive's and the light's values carry the highlights
(`rig.md` RG8).
- **What a curve would do** (measured in the Waterlogged Culverts lighting test,
  `Docs/Act 1 scenes/waterlogged culverts/30_light_test/`:
  `Docs/Act 1 scenes/waterlogged culverts/30_light_test/validation/look_calls.md` of 11 Nov 2026 and
  `validation/tonemap_none.md` §3 beside it, of 19 Nov 2026): a rig tuned under URP's Neutral to a frame median of 8
  points read 0.8 under ACES, with over half of the play floor near black, because ACES's toe sits where a dark zone's
  whole floor lives; Neutral lifted the darks by 0.2 to 0.5 points on the play floor. So a zone lit under one curve is
  re-lit, not re-graded, under another, and adding a curve is a project-wide proposal.
- **Contrast pivots on mid-grey**, far above a dark floor: a contrast of +12 in the test's grade took the frame's
  near-black share from 9% to 15% and the play floor's from 2% to 6% (measured in the same test).
- Diablo IV's art-made curve pushes a light's orange glow toward red on purpose (Blizzard's blog on Diablo IV's
  graphics, "Peeling Back the Varnish"): what a curve does to fire and blood is a look choice, which is why the switch
  is the director's.

*Check:* a zone's spec never names a tone curve of its own. A proposal to add one carries the same torch-lit capture and
the same effect capture with and without it, with and without the zone's grade, and their M1 and M4 rows.

**GR6. The black point is measured after every grade change** (the same rule as technical art's `lighting-support.md`
L6). Blizzard's blog on Diablo IV's graphics says its open beta never reached zero through a log-encoded lookup and
showed about 0.07 nits where it should have shown black. On the zone's darkest capture record the frame's lowest value,
its p1 and p5, and the near-black share (M1, M3). The director's dark PoE2 stills, his targets for the right darkness,
measure 0.0 at their lowest, with p5 between 0.4 and 1.5 points.
*Check:* the lighting spec §6 states the intended lowest value and p5; the measured values match after the last grade
change (hard check LH10). A lifted black is fixed in the grade, never by darkening materials.
**A p5 under the plan with no grade on is the surround taking no light, and that is fixed with light, not with the
grade's toe** (seen in the Culverts' test, rounds 2 and 3). Round 2's darkest capture read a p5 of 0.0 against a plan of
0.4 to 1.1, ungraded: 35% of the frame was near black, wall tops and faces that nothing lit. A judge working only from
the captures and the numbers suggested lifting the toe by half a point; that would lift the true blacks with it. A weak
light on the surround brought the p5 to 0.7 with the lowest value still 0 (then a fill; PoE2's lights have no fill or
layers, so today it is a light-only object with a cause in view, or the area's ambient: `env_brightness` on the diffuse
cube; `rig.md` RG9, RG11).

**GR7. Bloom has no threshold, so what blooms is what is bright** (PoE2's `bloomcutoff.hlsl`, `blur.hlsl`,
`bloomgather.hlsl`, client 0.5.5.10; `Docs/Reference/PoE2/rendering/12-post.md` §12.8; the design's
`03-device-options-post.md` §3.6; technical art's `post-chain.md` PC2). The cutoff is colour × max(0, mean(R, G, B) −
`hdr_bloom_cutoff`) × intensity, intensity = exposure × 0.3 × `bloom_strength` (the player's option, 1.0 on both
bundles), over six box levels gathered by `hdr_bloom_radius`^level and added before exposure and grade. At PoE2's
defaults (cutoff 0, radius 1) everything blooms in proportion to its brightness: a flat 0.5 reads 0.574. So a source and
an effect bloom because their HDR values are high, and the lit floor gains a little too: the value plan is measured with
bloom on. An effect's glow is its HDR value × 0.3 × exposure (what an effect's maker needs to know). The emissive's and
the light's values set a source's halo (`rig.md` RG8). Bloom must not swallow a monster next to an effect (RD16).
A zone keeps PoE2's defaults: 6 of PoE2's 870 area files set `hdr_bloom_cutoff` and 9 `hdr_bloom_radius`
(`area-keys.csv`); `hdr_bloom_intensity` is registered and read by no code, and `bloom_cutoff` and `bloom_intensity` are
the first game's keys, skipped by the client. A zone that sets cutoff or radius argues it as a departure in its spec.
*Check:* M4 on a fight capture: the share over 90 points inside the band; M5 beside the effect stand-in still passes.
The outline's rim, drawn at × 20 of its colour in bucket 30 (`Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`
§16.7), is looked at under the bloom on the darkest floor.

**GR8. The grade keeps the zone's hue plan and the reserved colours.** The zone's palette comes from its targets: an
analogous key with hue shifts, taken from paintings, with the strongest colour and contrast kept for the set piece (a
practitioner's method: the film designer Drew Hartel's tips on lighting keys; Diablo IV's colour keys are made the same
way). Saturated red stays for blood and telegraphs (`Docs/ArtStandards.md` §2 EA3), and the beacon hue stays the
beacons' (RD9). The director's dark PoE2 stills, measured, are nearly grey on the floor, cool in hue, with colour only
at the sources: chroma about 5 on the floor against 30 on a waypoint.
**A grade is a small offset in a 16³ lookup** (technical art's reading of the client's renderer shaders; `poe2-model.md`
PM26; the uber, technical art's `post-chain.md` PC3; the design's `03-device-options-post.md` §3.6): PoE2's grades leave
black at 0 and white at 0.93 to 1.0, and sit a median 9 of 255 codes off identity on grey. The area's
`post_transform.texture` names it (541 of 870 files, 171 different values); the blend keeps two names and a weight, and
the uber draws lerp(LUT0(c), LUT1(c), ratio) × l with c = saturate(colour / l)^(1/2.2) and l = max(R, G, B, 1), so the
lookups are sRGB-encoded 16³ volumes and a colour over 1 keeps its hue. Ours are our own 16³ lookups (PoE2's lookup
textures are assets, and assets are never copied), named in the area file and resolved by `AreaFileImporter`; an empty
name binds the identity and skips the step. Masked desaturation is its own step (bucket 33's mask toward a grey lookup),
not a zone's grade.
*Check:* M7's most-saturated 1% belongs to effects, telegraphs and beacons; the floor's chroma and hue are inside the
band in the targets §5 (`templates/targets.md`).

**GR9. The vignette is PoE2's and fixed; there is no grain, chromatic aberration or lens effect** (the uber, technical
art's `post-chain.md` PC3: always on, with no setter; the design's `03-device-options-post.md` §3.6). Every frame is
multiplied by lerp(1 − (d / 0.7071)², 1, 0.15), d the distance from the screen's centre in UV: 1.0 at the centre and
0.15 at a corner. It is not a zone's, and URP's Vignette no longer draws. A vignette darkens exactly where monsters
enter the screen, so the zone's light is judged with it on.
*Check:* M5 for a monster stand-in at a screen corner.

**GR10. Dark gradients band first.** Fog gradients and the vignette on a dark frame are where the colour buffer shows
steps (general practice with no source named: our own reasoning, not yet tested here). The camera's colour is PoE2's
B10G11R11 (the design's `03-device-options-post.md` §3.2), and the chain already dithers the SDR output by 0.001 before
the encode, as PoE2 does (technical art's `post-chain.md` PC3). If a dark capture still bands, the camera's settings are
technical art's: lighting states the need with the capture.
*Check:* a native-size crop of the darkest fogged capture.

**GR11. A dark still is judged harder than the game in play, and a bright room judges harder than a dark one.** Captures
are judged at the monitor settings in `metrics.md` §3. A brightness calibration screen and HDR output come later (both
are parked in `Docs/PARKING_LOT.md`); what each would need is below.
*Check:* the capture sheet states the display settings the captures were judged at.

## What a calibration screen and HDR output would need

- **A calibration screen** (Diablo IV ships black point, brightness and white point, by Blizzard's same blog): a test
  image with a near-black mark that must be barely visible, and a rule for which zone's black the mark stands for.
  Unity's manual says a game should have its own, because displays report wrong values. The gain after the grade exists:
  PoE2's `scene_brightness` option scales the scene at the chain's end (technical art's `post-chain.md` PC3); the screen
  itself is UI work.
- **HDR output** is PoE2's `hdr` option, off in both bundles: HDR10 where Windows reports HDR on the output and the
  player setting lets Unity offer it, the scene at paper white / 80 × `scene_brightness`, the dither off (technical
  art's `quality-tiers.md` §1). The UI is shown at paper white, so UI readability over a dark scene becomes its own
  question. The black-level lesson above is an HDR lesson first.
- Both change how every zone's grade is seen, so judging a zone under either is a project-wide proposal (GR5).

## What a zone's grade section holds (the lighting spec §6)

Every area file (what it is for, and the region, sector, marker or override that reaches it, with its blend); per file:
`camera.exposure`, `post_transform.texture` and the lookup it names, any `hdr_bloom_cutoff` or `hdr_bloom_radius` (a
departure, argued); the intended lowest value and p5 and the measured ones; the capture pairs with the grade and bloom
off and on; anything that differs by bundle and why (the chain is the same on both).
