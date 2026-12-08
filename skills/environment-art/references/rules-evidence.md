# The evidence behind the game's environment-art rules

The game's environment-art rules are `Docs/ArtStandards.md` §2 (EA1–EA29). Each is a one-line summary of rules whose
full text, check and evidence are in this skill. This file maps each EA rule to the skill's rules and its evidence in
short (§1), records what the evidence did to every earlier art rule (§2–§3), and holds a few rulings and readings
that explain why a rule is worded as it is (§4–§8).

**How the rules were made.** The research behind this skill replaced every earlier art rule. An earlier rule survived
only where the evidence independently supports it; where the evidence says otherwise, the evidence's version replaced
it; where the evidence is silent, the rule was dropped (§3). A dropped rule can come back only as the director's own
art direction, and none has. Where the research disagrees with one of the game's written rules today, do not silently
follow either (`boundaries.md`).

## 1. Each EA rule, the skill's rules behind it, and its evidence in short

The rule's wording is `Docs/ArtStandards.md` §2's. "PoE2's art files" means the Act 1 sets measured from the earlier
extract of build 0.5.5.8 (`Docs/Studio/research/environment-art/H_art_files.md`); "the zone clears" are the recorded
PoE2 runs (`G_env_inventory.md`).

| # | About | Skill rules | Evidence (short) |
|---|---|---|---|
| EA1 | Level design's grey tiles, walk rectangles and sockets are authoritative | H1–H4 | GGG: Blake's grey tiles first (2017); Fabian's Vault of Kamasa reskinned on the same walkable footprint (2025) |
| EA2 | Story before any image: zone logic, one hook from a real photo, a cause for every decay | Z1–Z3, Z5 | GGG's Mines hook from one photo (Blake, 2017); Diablo IV's decay with a stated cause (Fatima and Gao, GDC 2024); GGG's Steven on consistency; the director's notes on his screenshots |
| EA3 | Floor lighter than edges and background by value; darkness from light; red reserved | V2–V5 | GGG's Sunken City fix (Blake and Fabian, 2025); seen in 31 of the director's 32 screenshots and in all three zone clears |
| EA4 | One named material set per zone, 5–8 base materials, made before the tiles | M1–M2 | Stan Brown's per-area sets and cylinder previews; GGG's materials-artist job post |
| EA5 | One main floor per space; joins only at a reasoned join or a transition tile; never a seam on a tile edge | M3, K8 | Diablo IV's transition scenes (Quarterly Update, Mar 2022; Fatima); no tile-edge seam seen in any zone clear; GGG: mixing PoE tilesets broke heights and lighting (Rhys Abraham, 2019) |
| EA6 | Ground: world-space mesh, PoE2's ground types per corner, at most four materials a cell, blended by height | M4, M16 | PoE2's ground meshes have no UVs and blend by height (PoE2's art files); Diablo IV pre-composites terrain ("Peeling Back the Varnish"); Mishkinis on height-blended splatting |
| EA7 | Wetness darkens mid-tones and fills low spots first; wear and wet follow the route; grass thins in patches | M5–M6, W5 | Sannikov on PoE2's wetness and puddles (2023); Lagarde on wet environments; Manson's Farmlands road |
| EA8 | The 2.5 m module, whole cells, no filler pieces | K1–K2 | All 162 PoE2 Act 1 tile templates measured are whole 2.5 m cells, one mesh per cell (PoE2's art files) |
| EA9 | Every repeating family ships whole, partly collapsed and collapsed, with ends, corners and breaches; broken states ≤ 25% | K3–K4 | Blake (2017); the Farmlands' walls, wagons and huts in the zone clears and Manson's images |
| EA10 | The camera side: a low (0.8–1.2 m) variant or a forbidden rotation; detail on tops and south and west faces | K5–K6, E2 | Olofsson: camera-facing walls "much shorter" (2019); the game's camera code; PoE2's doodads keep both sides (PoE2's art files) |
| EA11 | A tileset is a neutral base kit plus theme layers | K7 | Diablo IV's burial site and empty cave (Quarterly Update, Mar 2022) |
| EA12 | Kit pieces stay clean; growth, grime and waterlines from shader layers, decals and foliage | M10 | Diablo IV's directional blends ("Peeling Back the Varnish"); PoE2's contact-dust, top-down and vertex-grime layers (PoE2's art files) |
| EA13 | Form: plan silhouette first; axis-aligned share caps; bevels; the 8 px rule; normals | K9–K12 | Measured in PoE2's art files; Diablo III's shapes (Lichtner write-ups); our reasoning from the camera at min spec |
| EA14 | Triangle, texture and texel-density budgets by class | K13; `metrics.md` §5 | Measured in PoE2's Act 1 art files; technical art's budget research |
| EA15 | One LOD and one dressing density on both bundles; no small shadows; instancing; no hand-merged tiles; a profile at min spec | K14, P1–P5 | One LOD everywhere in PoE2's art files; PoE2's display options hold no dressing or LOD setting; Unity's batching docs; technical art's budget research |
| EA16 | Dress in order; every pass seeded and re-runnable | S1–S2 | Obsidian's blockout-to-completion update; Diablo IV's phases (Fatima) |
| EA17 | Clusters where the story puts them; densest at walls and the far side; builds repeat as PoE2's do | S3–S4, S6–S8 | Manson's clusters; the zone clears; PoE2's dressing files (`K_poe2_dressing_files.md` §4.3); the director's notes |
| EA18 | The floor tells the story in quantity | S5 | The director's Red Vale and Clearfell notes |
| EA19 | Debris is a 3D kit assembled into piles; cards only under 5 cm; never baked into tiles | D1–D3 | Our reasoning from the play camera (a 15 cm pile shows a ≈9 px side band at 1080p; about the same at the 57° camera used before 17 Nov 2026); PoE2 places debris as doodads (PoE2's art files) |
| EA20 | Decals soft-edged, in families on instanced atlases; blood dark, beside its cause | D4–D5 | The director's blood notes; PoE2's dark crimson in his screenshots |
| EA21 | Zone-themed carcasses are story props; human and humanoid bodies only from the game's own models | D6 | Manson's Farmlands herds; the director's decision on bodies |
| EA22 | One act-wide foliage library; clumps lean back for the camera; crops; one wind direction; foliage shadows (EA22's line still says none on Low; F10 and P4 hold the present rule, the same on both bundles) | F1–F10 | GGG on grass and wind (Sannikov, 2019 and 2023); the Farmlands' maize and wheat in the zone clears; Diablo IV's clips. The lean (≈10–15° at the camera's 48.7°: F5) is a craft call EA22 leaves to environment art |
| EA23 | River, stream and liquid tiles on technical art's water; murk from layered sediment; shore bands; controlled highlights | W1–W6 | Sannikov (2019, 2023); Aikman's Diablo IV water talk (abstract only) |
| EA24 | Look development: photo reference, concept sheets over blockouts, a locked target image, an in-engine showcase, records | L2–L7 | GGG's concept sheets over blockouts (Lieve, Kurnoskin); Diablo IV's look development (Fatima, Gao) |
| EA25 | Trim sheets only for repeating ornament | M13 | Diablo IV used a trim sheet in one place only (Gao); PoE2's stonework is 66% tiling (PoE2's art files); Olsen's trim talk (abstract only); one artist's volume of work |
| EA26 | What the look needs and doesn't exist is technical art's to build, with an acceptance test | `boundaries.md` §3 | The split of the crafts |
| EA27 | Every light-carrying prop carries a `LightSocket_<kind>` empty | `boundaries.md` §2; K15 | Obsidian's light anchors and light from day one |
| EA28 | When the work is good | `review.md` | — |
| EA29 | One conform step for every piece, whatever its source | K11; `form-sources.md` FS6; M14–M15; `review.md` A8–A10 | The modelling-methods research; our own method test, measured (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md`) |

## 2. Earlier rules and what the evidence did to them

Kept = the evidence independently supports it (its rule here). Replaced = the evidence says something else (the new
version). Dropped = the evidence is silent or against it; listed again in §3. Knowing these prevents an old rule
coming back by habit.

### 2.1 Floors, debris and transitions

| Earlier rule | Fate | Now | Why |
|---|---|---|---|
| Three floor layers: blended material, decals, 3D debris kit | **Kept** | M4, D4, D1 | PoE2's ground and doodads (PoE2's art files); Diablo IV's terrain and decals |
| Shallow water as a floor layer; water planes only where held by walls, banks or kerbs | **Kept** | W5, W1 | Sannikov's puddles (2023); the Black Chambers' water below the walk in the director's screenshots |
| Debris kit pieces ≤ 300 tris, one atlas | **Replaced** | `metrics.md` §5 | PoE2 debris under 0.5 m: 300 (143–421) → 150–400 per piece; the shared atlas kept |
| Debris where the story puts it, clustered, never centred in the walk core | **Kept**, extended | S3–S6 | with hero, secondaries and fillers (Manson; Obsidian) |
| Debris not baked into floor tiles | **Kept** | D3 | PoE2 places debris as doodads, not in tiles (`H_art_files.md` §7) |
| One ground family per space, joins with a reason | **Kept**, extended | M3, K8 | a join between tilesets is its own transition tile (Diablo IV; Rhys Abraham) |
| Every piece read from the game camera beside the 1.8 m figure | **Kept**, retooled | K9, L7 | `game_camera_preview.py` and the showcase scene replace the old test room tools |
| Hero props from a generated reference, iterated | **Kept** | L5 | plus a breakdown sheet before modelling (K11) |
| Map build order (layout → tiles → ground → decals → clutter → lights) | **Replaced** | S1 | light from the first pass (the review rig), props large → small, a second pass before final lighting (Obsidian; Fatima) |
| WFC only for local fit | **Not environment art's** | — | a layout rule, level design's |
| Research applies to every map and asset; existing zones brought up to a new rule when next touched | **Kept in part** | — | the first half stands; the second conflicts with the director's direction that the game's older maps are placeholders not to be fixed further |

### 2.2 Form, edges, triangles, parts and materials

All the earlier numbers in this group came from a survey that read no PoE2 `.fmt` file (a parser bug), measured
corner cells only and used 108.7 units/m: its prop figures are PoE1-era props (`H_art_files.md` §2.2, §8).

| Earlier rule | Fate | Now | Why |
|---|---|---|---|
| Chamfers by part size, 1–1.5 cm (< 0.5 m) up to 3–5 cm (architecture) | **Replaced** | K12 | measured 2–3 cm on stonework, 1.2–2 cm on props, no growth with size (`H_art_files.md` §3.4) |
| A chamfer ≥ 2 px, smaller bevels baked | **Kept**, retargeted | K12, `metrics.md` §2 | at the min spec's 810p: ≥ 2.9 cm face width near the player at the play camera (2.5 cm at the 57° camera before 17 Nov 2026) |
| Smooth across creases up to ~70°, split harder | **Replaced** | K12 | by class: stonework splits from ~30°, organic pieces never (`H_art_files.md` §3.6) |
| Mean normal bend ≥ 2.5° architecture, 5° props | **Dropped** (contradicted) | — | PoE2's architecture tiles measure 0.9–2.9°: not a useful floor |
| ≤ 50% of architecture and ≤ 36% of props within 2° of an axis | **Replaced** | K10 | stonework ≈ 60% straight in PoE2, props < 1–12% → caps 70% / 15% (`H_art_files.md` §3.5) |
| Warp planes 2–3 cm over 6 m, faded at joins | **Dropped for lack of evidence** | — | not measured; straightness is broken by block sizes and lean instead (K10) |
| Shape language first; silhouette in plan and elevation | **Kept** | K9 | plan first: tops get the most screen area, 1.5× a south or west face at the play camera (2× at 57°); Diablo III |
| Triangle budgets by size (160 / 400 / 1,200 / 2,200; walls 1,500 per tile; ground 33) | **Replaced** | `metrics.md` §5 | PoE2: 300 / 1,640 / 2,730 / 3,930; wall cells 4,000–4,600; ground 4–54 per cell |
| Density 35–110 tris/m² architecture, ~180 props | **Replaced** | `metrics.md` §5 | architecture 19–88, small organic props 1,600–2,400 |
| Median edge 15–18 cm on architecture | **Dropped** (contradicted) | — | measured 8.6 cm (bevel strips); edge length is no quality control |
| Bake anything under ~8 px that doesn't change the outline | **Kept** | K12 | ≈ 11.5 cm at min spec, 8.6 cm at 1080p at the play camera (10.5 / 7.8 cm at 57°) |
| ≤ 5% slivers over 8:1 | **Replaced** | technical art's validator | props ≤ 5% kept; bevelled stonework exempt (30% slivers in PoE2's bevel strips) |
| Props and tiles from separate intersecting parts (median 7) | **Kept**, number replaced | K11 | about 4 parts over 1% of area (2–13), 79% multi-part; wall cells about 9 (`H_art_files.md` §3.3) |
| A shared parts library with pivots at the attach point; bolts and rivets baked or mesh decals | **Dropped for lack of evidence** | — | the files can't show a parts library; nothing in the talks |
| No hidden faces (bottoms, buried faces, backs against walls) | **Kept**, refined | K6 | 0% ground-resting faces on PoE2 tiles; never by camera side on rotating pieces |
| Open shells fine where unseen (~1.9 m open edge per m²) | **Kept** | K6 | tiles 0.5–2.2 m per m², architecture props 1.6 |
| Texel density 190–390 px/m (median 260), up to 520 | **Replaced** | `metrics.md` §3 | props 256, tiling stonework 128 colour / 256 normal, ≤ 450 hero |
| Textures mostly 512 and 1024, 2048 rare | **Kept** | `metrics.md` §3 | `H_art_files.md` §5.1 |
| Architecture and ground are tiling materials; unique bakes for props | **Replaced** | M13 | stonework 66% tiling; outdoor tile art 30%; organic masses unique |
| Packing: albedo (+alpha), normal + gloss + AO; ground colour + height | **Kept** | M7 | the same slot layout in PoE2's materials (`H_art_files.md` §6.1) |
| Materials are layer stacks (base, tweaks, grime, contact dust, top-down, detail normal, wetness) | **Kept** | M10; the kit material | 63% of PoE2 Act 1 materials stack 2+ layers; Diablo IV |
| Material variants before new models; each family ≥ 2 variants; 31% of textures drive 2+ materials | **Kept**, refined | M9, K13 | families of 2–6 variants (contact fade, wet, dust, gloss, colour); the share is 21% in the extract, 18% of the client's 14,335 colour textures at 0.5.5.10 (`H_art_files.md` §6.2, §11) |
| Parametric material graphs judged on a displaced cylinder in the zone's light | **Kept** | M2 | Stan Brown's cylinder previews |
| Decals and vertex colour carry per-placement life | **Kept** | D4, M10 | PoE2's `VertexMuddle` layers |
| Validator on; a piece with any WARN line doesn't ship | **Kept**, retooled | P1 | the validators are technical art's; the older `make_kit.py` and `mesh_stats.py` are not used |

### 2.3 Mesh budgets

| Earlier rule | Fate | Now | Why |
|---|---|---|---|
| Measured budgets replace "2–12k per wall section" | **Replaced** | `metrics.md` §5 | the measured numbers themselves changed (§2.2) |
| Floor clutter ≤ 300 each and instanced | **Replaced** | `metrics.md` §5, P3 | 150–400; instancing kept |
| Small dressing never casts shadows | **Kept** | P2 | technical art's shadow-caster budget |
| Culled by screen size | **Replaced** | P4 | screen size barely varies at a fixed zoom, so nothing is culled or thinned by size |

### 2.4 Walk-over clutter, blockers, bodies

| Earlier rule | Fate | Now | Why |
|---|---|---|---|
| Walk-over clutter is its own class: never baked into a tile, never blocks, no collider | **Kept** | D3, A2 | also `Docs/ArtStandards.md` §1's three classes |
| Each clutter piece drawn top-down on chroma green and turned into a relief card | **Replaced** | D2 | cards only under 5 cm tall; taller clutter is a 3D mesh; references from the game camera as well as top-down, made with the image generation skill; the old card tool is not used |
| Blockers cut the walkable mesh only above 0.35 m | **Not environment art's** | — | `Docs/ArtStandards.md` §1 (level design): every listed blocker cuts the floor |
| No dead bodies for now; bones stay | **Replaced** | D6 | zone-themed carcasses are story props (Manson's herds); human and humanoid bodies once their models exist (the director's decision) |
| Blood baked into a stained floor-tile variant | **Replaced** | D5 | decals or a blended floor layer, so each stain is placed with its cause |

### 2.5 The art rules before the map rules were decided

The items the director decided afresh with the map rules (tile size, walk widths, fight areas, map size, blockers:
`Docs/ArtStandards.md` §1) are not listed.

| Earlier rule | Fate | Now | Why |
|---|---|---|---|
| Areas built from tiles with markers; grey-box first, then art | **Kept** | H1 | Blake (2017) |
| Footprints include small fillers for corners and joins | **Replaced** | K1 | PoE2's smallest piece is the 2.5 m cell; no filler pieces |
| Ground is its own layer blended by height across tile edges | **Kept** | M4 | PoE2's art files; Diablo IV |
| Generators tested at scale | **Level design's** | — | the level-design skill's G13 |
| Every kit piece has states | **Kept** | K3 | Blake (2017) |
| Kit grids (2 m), cell-centre pivots, matching end profiles, junctions as arms, ruined states keep the foot | **Replaced** (number), **kept** (method) | K1, K2, K4 | the 2.5 m module |
| Variant materials, not variant models; rocks assembled from pieces | **Kept**, refined | M9, K3 | material variants for looks, model variants for structural states (Blake) |
| Kit pieces stay clean | **Kept** | M10 | Diablo IV; PoE2's art files |
| The game first, the art second; dressing outside the walk core | **Kept** | H1, S6–S7 | GGG's Steven |
| Quest and NPC assets may stand on the path | **Level design's** | — | `Docs/ArtStandards.md` §1 decides |
| NavMesh walk of the whole route before a map is done | **Kept** | A1 | level design's walk re-run on every dressed seed |
| Large surfaces sculpted as whole sections; never stacked bricks | **Kept** | K11 | established practice; PoE2's wall cells are carved masses cut per cell |
| Sculpt high, bake low; game mesh is the outer shell | **Kept** | K11, K6 | |
| Stone layouts packed, not gridded (mixed stone types; tight dark joints) | **Replaced in part** | K10 | 3–4 block sizes, no two neighbours alike, no full-length joint (the director's notes); the stone-type mix and "tight dark joints" dropped |
| Colour maps fairly light, a distinct hue per stone, fine grain; AO only in deep joints | **Replaced in part** | V3 | plain mid-range albedo, darkness from light, kept; "a hue per stone" and "AO only in deep joints" dropped |
| Ground = tiling layered materials plus decals | **Kept** | M4, D4 | |
| Lighting and atmosphere are half the look | **Kept** | S1; `boundaries.md` §2 | Diablo IV's lighting team; Obsidian |
| Texture budgets (1024 most; 512 colour + 1024 normal small; 256–512 clutter; ground 1024 with height up to 2048; 2048 hero) | **Kept**, two changes | `metrics.md` §3 | decal atlases 512–2048 per family (technical art's budget research); ground height up to 2048 dropped (PoE2's ground is 1024 colour+height) |
| Normal map before colour resolution | **Kept** | `metrics.md` §3 | 25% of PoE2 materials |
| Packing; BC7 normal, mask and alpha; BC1 plain colour | **Kept** | M7 | PoE2's BC1 and BC7 |
| Mesh budgets (wall section 2–5k, up to 12k; blocker cluster 3–8k) | **Replaced** | `metrics.md` §5 | PoE2's art files |
| Each kit judged from the game camera beside a PoE2 shot | **Replaced** | `review.md`, L6 | an independent judge on the rubric, with the locked target image |
| Recreate by looking, never by data: nothing of theirs copied, traced or fed to tools | **Kept** for assets, **narrowed** for data | L10 | PoE2's numbers, rules, tags, formats and methods may be copied, its assets never (`sources.md`) |

## 3. Dropped for lack of evidence

None of these was reinstated by the director.

1. Warp planes 2–3 cm over 6 m, faded at joins.
2. A shared parts library with pivots at the attach point; bolts and rivets as baked floaters or mesh decals.
3. Dry-stone joints "tight and dark", and the mix of ordinary stones, long slabs, uprights and chinking.
4. "A distinct hue per stone" and "occlusion darkens only deep joints".
5. Ground height maps up to 2048.

Dropped because the evidence **contradicts** them (not to be reinstated without new evidence): the mean-normal-bend
floor and the 15–18 cm median edge.

## 4. Questions the research settled

| Question | Settled | How |
|---|---|---|
| Min spec and render path | The director's decision: GTX 1060, Low, 1080p at 0.75 with FSR1, 60 fps; URP Forward+. The technical-art skill's `quality-tiers.md` now gives Low a different upscale (FSR at 1 / 1.7); this skill's "at min spec" thresholds still assume the 810p internal image (`metrics.md` §2 says so) | technical art's budget research; budgets in `performance.md` |
| Shaders | Technical art's: environment art states what the look needs and authors material instances | `boundaries.md` §3 |
| Module grid | 2.5 m, no fillers | measured (`H_art_files.md` §4); K1 |
| Target resolution for detail rules | The min spec's 810p internal image, checked at 1080p | `metrics.md` §2; K12 |
| Story content | The director's decision: zone-themed carcasses as story props (D6); human and humanoid bodies come from our own modelled characters and humanoid monsters once they exist, designed with those characters and monsters | Manson's herds |
| Trim sheets | Hybrid (M13): tiling plus baked masks by default, trims for repeating ornament only, unique bakes for heroes | Diablo IV's one-place trim use (Gao); one artist's volume of work |

## 5. The director's ruling on bright sources (EA3's third clause, V4)

The director ruled that points of interest may be very visibly bright, that lit surfaces stay under the characters,
that a candle is seen to be lit and does not light the area, and that a map's main light is the sun, the moon or the
player; he then accepted the ladder of light sources (the lighting skill's RG5a; `Docs/ArtStandards.md` §3 LT18).
`readability.md` V4 carries this. Two points were put to him separately, and his answer was:

> for p1 ea3 we can stick to Points of interest are bright. Chests, waypoints and checkpoints may read above the characters,  for p2 the note you just read said A brazier's own flame stays under the characters, as before, however there was a capture from the black cavers that had an LED light that was brighter or as bright as the character however its area was very small, it did not fan out

| Rule | It said | The ruling, as read into V4 |
|---|---|---|
| `Docs/ArtStandards.md` §2 EA3, third clause | "nothing environmental brighter than the characters' brightest" | Lit surfaces stay under the characters' brightest; points of interest are bright: chests, waypoints and checkpoints may read above the characters |
| The ladder's step 2 (LT18) | a big open fire's pool only; its flame unnamed, so V4 kept it under the characters | A source's own body may match or pass the characters where it is small and its light doesn't spread (the Black Cavern's lamp); a brazier's flame included, its light keeping to step 2's pool |

EA3's own line in `Docs/ArtStandards.md` still carries the older third clause; read it with this ruling and LT18.

## 6. EA17 and repeats: builds are drawn by weight alone

PoE2 repeats debris builds on one screen by design: Red Vale's sword pattern places one build at 94 of 588 spots
(`K_poe2_dressing_files.md` §2.2, Table 4). The director made debris part of the rule ("debris are certainly not
exempt and are important") and accepted PoE2's dressing numbers as rules. An earlier version of S8 kept hero, story,
prop and mound builds off a second spot on one screen. PoE2's client has no counterpart for that pick
(`Docs/Reference/PoE2/zone-generation-differences.md` K17), and the director dropped it: "props are picked by weight
alone". So every build is drawn by its weight, in every layer, and may repeat on one screen, as PoE2's do
(`dressing.md` S8; `dress_seed.py`'s `BuildPicker`). What stays: the builds a class ships (S8's table, K3), K3's 25%
broken share and C1's 39% cap on a scatter build.

**How the numbers are applied: as PoE2's client applies them.** No number of C1–C11 differs from PoE2's; what was
copied from the client (`K_poe2_dressing_files.md` §2.11) is how they are used. Scatter grows where its material's
blend weight is at least 0.15, and `MinEdgeScale` scales it by that weight (`dressing.md` D7, `materials-ground.md`
M16). A pattern turns `BasisAngleOffset` − 45° ± `MaxRotation`, whole degrees kept 0–180, so C3's "plants that face
one way 0–45°" reads "±15–45° about the pattern's basis" (D7). Random doodads keep a ground type's clear radius and a
line's spacing, take a line's fixed turn or a random one with a coin-flip mirror, and random decals mirror on a coin
flip (D8).

## 7. EA6 and EA29

- **EA6** is worded for PoE2's per-corner ground, which replaced an earlier ground template of four height-blended
  layers with a per-map splat and macro variation. The skill's rules are M4 and M16.
- **EA29** exists because `Docs/ArtStandards.md` §2 said how a piece looks and what it may cost but not that every
  piece passes through one conform step, whatever its source. The method came from the modelling-methods research and
  our method test (K11, `form-sources.md` FS6).

## 8. Rules that follow the rendering design

Our rendering is rebuilt on PoE2's (`Docs/Studio/tech/rendering_design.md`; the differences kept,
`Docs/Studio/tech/rendering_differences.md`). These rules take their form from it:

| Part of the design | Rules here |
|---|---|
| Materials (`rendering_design/02-materials.md`) | M17 (a material is a recipe, PoE2's `.mat`, never a Material Variant); M7 (PoE2's texture slots and packing); the wording of M1, M9, M11, M14 and K17 follows |
| Ground, grass and decals (`07-ground-grass-decals.md`) | M18 (a ground layer's PoE2 keys, the zone's `ground_scale`, the `.mtd` lines); M19 and M5 (the wet look from the materials' own wet graphs and the wetness target, no porosity or damp band); M6's route mask only on a splat floor; "Decals" (`.atlas` files and decal recipes); F10 (shadows by the layer) |
| Water (`06-water.md`) | W1 (families A and B, a flat section with a shadertype material), W4, W5, W7 (the area file's `water` section, environment art's numbers) |
| Lights (`04-area-lights-shadows.md`) | K15 (a socket is a mount the object's `Lights` block names by `bone_name`; the kind picks no value) |
| GI and fog (`05-gi-fog.md`) | K16: no mist sheets or shaft cards |
| Device options (`03-device-options-post.md`) | P4 and K14: no bundle drops a LOD or thins dressing; there are two bundles |
| Fades (`08-fades-outlines-effects.md`) | K22 (roof sections, roof-fade objects, the see-through cut as an opt-in, shadow-only lids; no occluder fade or reveal); no crop reveal in the F rules |
