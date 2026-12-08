# Form sources and the conform step: where a piece's shape comes from, and the one step every piece goes through

A piece's shape comes from a named form source (FS1–FS5), and every piece, whatever its source, goes through one
conform step (FS6). FS7 is how pieces and methods are judged, FS8 the working rules for making form, and FS9 where a
prop family's builds come from. `kit.md` K11 points here; K17 (finding and fetching scans) and K18 (pieces from the asset
workbench) are in `kit.md` and are not repeated here.

This is the game's rule EA29 (`Docs/ArtStandards.md` §2), which the game's director adopted after our own test of the
method on one culvert tile. That test, "the method test" below, built one tile with generators, scans and image-to-3D
and had it judged blind against the old way (16 Nov 2026). Its numbers, judges and fixes are in
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md` §2–§4 ("the test's README" below; its scripts
are in `scripts/` beside it). The research behind the method and its tools is
`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §1–§3 ("the research note" below), with `report.md`
beside it.

**Why.** The old way was an image-model multi-view sheet turned into a shape by eye, in one Blender script per asset.
The research note's reading of the 2025–26 benchmarks is that this is what a language model does worst: geometry code
runs almost every time, but a third to a half of geometric-construction problems come out wrong, ordinary Blender users
beat every model about 5× on procedural geometry and 28× on placement, and script edits drift past about 80 lines.
Images help most as a **check** on the output, not as its source. At PoE2's camera most of the quality is materials,
light and silhouette, and GGG built PoE2's Act 1 from outsourced photogrammetry with clean-up (Erik Olofsson, GGG's
creative director, at ExileCon 2019). So shape comes from numbers computed in code, from real scans, or from a model
trained to make shapes; code does the processing.

## FS1. Every piece names its form source before it is built

| Class | Form source | Tool | What the method test measured |
|---|---|---|---|
| Everything on the grid: walls, vaults, floors, steps, pipes and junctions, arches, piers, gutters, grates, frames, and their states | **Code generator** (FS2) | The generator library (FS2): a parts API, one module per family, tested | The clear win: about 8 min to the first correct render, 3 min for round 2's five new part types; each build and render 6 s; its tests caught a clash in the grey kit sheet; every round-1 fix was a parameter that changed every tile at once |
| One-off designed or sculpted pieces with no scan: hero props, a sluice gate, a shrine; organic forms (root masses) | **Image-to-3D** (FS3) | Meshy 7.1 (default); Hunyuan3D-2mv (free, local) | Usable high sources in 40 s to 3 min; Meshy beat Hunyuan3D on the hard-surface wheel in both judging orders (6.25 against 5.5); the root mass was inconclusive |
| Rubble, fallen masonry, rocks, cliffs, ground and wall surfaces, rotten wood, trunks | **Megascans as raw material** (FS4), never placed whole (`Docs/Assets.md` §1a) | The Megascans index and the fetch through the signed-in browser (`kit.md` K17) | Fast (a 1 s script run), real chunk shapes, inside budget; the heap read as "a few grey stones hidden in a slot" (the round-2 judge): too low and the wrong colour |
| Props of a family the library holds: barrels, crates, sacks, rope, pots, tools, bones, candles, beams | **Megascans scans as the family's builds** (FS9), each through the conform step; the asset workbench only for the builds the library lacks | The Megascans index (`--type 3d-model`), then the conform step; a lead image from the best scan's render when the library runs short (FS9 step 4) | Not yet measured: the culverts' test families (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/dressing/families.md`) are the first |
| Joins and damage: roots fused into stone, a pipe into a wall, broken courses, erosion; rock variants | **SDF / volume maths** (FS5) | numpy SDF and marching cubes (the method test's `scripts/sdf_pieces.py`); Blender 5's SDF volume nodes | Works for the breach and the collar, 5–10 s a piece; reads at the game camera only where it changes the silhouette |

- **A one-off script per piece is not a method here.** The exception is a rare simple prop: a hard-surface thing of a
  few parts that belongs to no family (a bucket, a plank), and even then its sizes are computed from the brief, never
  placed by eye (FS8 rule 1). Two such props of one kind make a family: give it a generator.
- **A hero set piece mixes the sources:** image-to-3D from our concept for the form, generator structure and scan
  parts kitbashed in, SDF damage, judged blind at the game camera (the research note §2, "By asset class").
- **Roots and foliage:** root masses from image-to-3D or a curve generator, fused with SDF; fine rootlets and foliage
  as alpha cards (`foliage-water.md`), never as modelled slivers (FS6).
- The classes are the research note's; the choice per class is the method test's result.

*Check:* every row of the kit list names its form source in Source (generator module and part type; tool and model;
listing id and tier; SDF piece), and nothing is "modelled from the sheet".

## FS2. Generators are the kit's tool

This skill's scripts are in the game repository at `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/`
(to be moved into the game repo's Tools/). The generator library is its `kit/` folder, seeded from the method test's
`culvert_kit.py` and its tests (the test's copies stay in the method test's `scripts/` as its record):
- `parts.py`: the parts API (`Part`: a name, a family, a kind, a cell, an exact box, material, state, collision class
  and parameters), the module (2.5 m, one PoE2 tile) and the standard 3 x 3 piece (7.5 m: `kit.md` K1), `intrudes`
  (nothing in the walk core: `boundaries.md` H1), `detail_mode` (K12), `clear_span` (sockets keep clear of what a
  variant adds) and the thresholds it reads from `metrics.md` §2.
- `culvert.py`: the culvert family (`Metrics.from_tileset`, `Config`, `layout`, `bend_room`, `problems`).
- `tests/`: `python -I /home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/kit/tests/test_culvert.py` and
  `test_conform_checks.py` beside it (no packages needed).

The rules a generator keeps:
- **It reads level design's files, never retypes them** (`boundaries.md` H1): heights per cell type and the walk band
  come from level design's files, so a band changed by level design reaches the kit. `Metrics.from_tileset` reads the
  `tileset.json` of the culverts' superseded round-2 test. On PoE2's formats the same numbers are the master's
  `StoreyHeight`, the `.tdt` corners' heights and the zone's edge types (`.et`); the culverts' current layout does
  not have edge types yet (its tiles are the greybox kit's), so the library does not read them yet. A number the files
  don't hold is a `Config` parameter with its source in a comment.
- **A small parts API, placement solved by code** (FS8 rule 2): named parts with boxes; sockets for the pieces other
  sources make (`socket_hero_valve`, `socket_roots`, `socket_rubble`), where the conform step fits them.
- **Variants and states are parameters** (K3): seeded (the seed argument), damage per cell (`states`), never hand
  edits; a fix is a parameter or a part type and changes every tile at once.
- **Tested before any mesh**: cells cut at the module borders, heights against level design's, nothing in the walk
  core, sockets where the brief asks, junctions with room to read, K12's bake-or-model, the plain variant clean.
  `problems(parts, metrics)` names every failure in words; a layout is used only when it returns nothing.
- **K12 in the generator:** anything under the 8 px detail threshold at min spec (`metrics.md` §2: 11.5 cm at the play
  camera) is marked to bake, and the mesh builder bakes it into the normal map. The method test modelled 3,020
  triangles of 6 cm flange bolts on one tile; they are now `bolts_mode: "bake"`.
- **Junctions need room to read.** From yaw 45, pitch 57 (the camera before 17 Nov 2026), neither of the method test's
  junctions read as a bend: with the main 0.6 m off the wall, its axis sits 0.1 m from the face, and the elbow hides
  in the wall (the test's README §3–§4). A junction needs about **1.5 m between the main's axis and the surface it
  turns into** (`MIN_BEND_ROOM`). That figure has not been re-measured at the play camera, whose lower angle shows more
  of a wall's face; the next junction built checks it. The library's types:
  - `"down"` (the default): the main turns down into the gutter's bed, 2.3 m of room, its bend in the plane that
    faces the camera; nothing leaves environment art's cells.
  - `"niche"`: the wall face steps back behind the bend (1.5 m deep by default), so the main turns in with room. The
    niche cuts level design's far boundary cell, so, like the wheel's recess, it changes the layout: whether a zone
    may use it is level design's decision (`boundaries.md` H2; the test's README §7).
  - `"into_wall"`: the method test's, kept so the tests show why it fails (`problems` reports it).
- **Another family** is a module beside `culvert.py` on `parts.py`, with its own tests, under 80 lines a change
  (FS8).
- **Not yet in the library**, added when a zone builds the family: the Blender side that turns parts into meshes
  (today the method test's `scripts/build_tile.py`), part types for the vault's visible curve, and collapsed and
  patched cell states (the judges asked for both; the test's README §4).

*Check:* the library's tests pass from their place; every generator piece in the kit list names its module, part type
and `Config`; `problems` is empty for every variant built.

## FS3. Image-to-3D for one-off and organic pieces

- **Meshy 7.1 is the tool** (the game's director's pick; it is to be tested again against Hunyuan3D before the
  subscription renews): multi-image, mesh only, no remesh; 36.5–40 s and **20 credits** a piece. In the method test
  the wheel's hub and joints came out "hard-surfaced and engineered" where Hunyuan3D's "melted" (the test's README
  §3). **Hunyuan3D-2mv** runs free on the local GPU (160 s, 5.7 GB peak; its install pins transformers 4.48.3,
  diffusers 0.32.2, huggingface_hub 0.28.1; its licence terms are in "Tools and terms" below). The scripts that call
  both are the method test's `scripts/meshy_mv.py` and `scripts/hunyuan_mv.py`.
- **Input:** our own GPT-Image views by the image generation skill's recipe for image-to-3D inputs
  (`image-to-3d-input.md`): front first, then left, back and right made from it, no top view, no scale figure. The
  method test measured the views agreeing within 0.5 % in height, 0.1 % in width and 3.6 % in depth (the wheel) and
  0.9 / 1.2 / 3.1 % (the roots). Check the views against the piece's stated dimensions before they go to the tool.
- **The image model does not hold part proportions** (the test's README §4): it drew the wheel's housing 2.0 m wide
  where the brief says 1.4, and both tools kept it. Name the parts the brief sizes and let the conform step measure
  and rescale them (FS6 step 1b).
- **The output is a high source only.** Its textures carry baked light and are thrown away; the raw GLB stays outside
  the repository (`Docs/Assets.md` §1a, §2a).
- **Organic pieces:** brief them gravity-hanging and tapering. Hunyuan3D's leaders came out "coiled tubes" that read
  as "tentacles"; Meshy's taper hung right but its rootlet fringe was paper. The judges' best root mass took Meshy's
  taper on Hunyuan3D's leaders, so the next one tries a curve generator for the leaders with image-to-3D for the knot
  (the research note's class table), judged pairwise in both orders (FS7).

*Check:* every image-to-3D piece names its tool, model and input views in the kit list; the parts the brief sizes are
in its conform report; no source texture is on it.

## FS4. Scans as raw material: rubble recombined to a target silhouette

Finding, picking, the tier and fetching are `kit.md` K17 (the Megascans index). What is done with a scan once it is on
disk:
- **Pick by shape and height, not by name.** The method test's scans were 0.1–0.28 m high, so a cut-and-stacked heap
  stayed low and hid in its slot (the round-2 judge). Read each candidate's bounding size (the index's `--json`, or
  the file) against the heap the concept asks for before fetching.
- **Recombine to a target silhouette, not a footprint.** Write the target first: the heap's height, where it leans
  (the wall foot under the breach), and its fan into the gutter, as a profile seen from the game camera. Halve, cut
  and stack scan chunks, seeded, until the two-value game-camera render
  (`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/game_camera_preview.py`) fills the target profile;
  cut faces go into the wall or under other chunks; nothing enters the walk core (the script asserts it, as the method
  test's `scripts/rubble_from_scans.py` does).
- **Tint fallen brick to the wall it fell from.** The zone material on rubble read grey against the vault's red: the
  chunks take the wall's own brick material, with a per-chunk tint inside the set's hue range (`materials-ground.md`
  M1, M14), never a generic rubble material.
- Then the conform step (FS6), as one piece: the method test's cluster went from 51,961 source faces to 3,500
  triangles at 209 px/m, conformed in 1.5 s.

*Check:* every scan-built piece names each listing's id and tier (K17) and its target silhouette in the kit list; its
game-camera render stands beside the target; its rows are in `Docs/Assets.md` §5, written as `Docs/Assets.md` §2a says.

## FS5. SDF for joins and damage

- Brick-quantised breakage: sample the field at brick centres so bricks come out whole, by course; smooth unions for a
  pipe into a wall or roots into stone; noise for erosion. Mesh with marching cubes, check the faces' winding with a
  probe (they first wound inward), then the conform step bakes it onto a light shell (the method test's
  `scripts/sdf_pieces.py` is the seed: 5–10 s a piece).
- **SDF damage must change the silhouette at the game camera, or it isn't worth its triangles.** In the method test
  the breakage read at close range and barely at the game camera (the test's README §4). Damage that doesn't change the
  outline is a normal map, a decal or a material (K12, M10).
- A join that reads as a light blotch is a material error, not a shape one (the collar was fixed with a darker brick).

*Check:* every SDF piece shows its silhouette change in the two-value game-camera render.

## FS6. The conform step: every piece, whatever its source

The conform step is what makes mixed sources one place. The tool is `conform_step.py` in the library's `kit/` folder
(Blender), with its numbers in `conform_checks.py` (tested). Each zone runs it through its own `conform.py` beside its
own look file, kept in `<zone>/20_env/kit/` (the Waterlogged Culverts' test: `20_env_test/kit/conform.py` and
`wc_blender.py`); a piece that comes from the asset workbench goes through the same file.
1. **Fit** to the socket's size, pivot and outline; level design's metrics hold, and the dimensions stated for the
   piece are checked (K18).
   1b. **Measure the parts the brief sizes, and rescale them** (`"parts"` and `"rescale"` in the spec): each named part's
   box, axis and brief size; a part off by more than 15 % is reported and, when asked, scaled about its centre with a
   falloff so it stays joined.
2. **Fit the budget without slivers.** Decimate to the class's budget (a cap, not a target: K13, `metrics.md` §5)
   with MeshLab's quadric edge collapse and its planar term (pymeshlab, `"decimate"`; the normals, the topology and
   optimal placement kept), then **repair K12's slivers** (`conform_checks.repair_slivers`, `"repair"`): turn an edge
   where the pair's worse triangle gets 10 % better, and collapse a sliver's shortest edge (under 8 cm) where fewer
   slivers are left around it, each only where the surface moves under 1 cm from the high source both ways (under 1 px
   at min spec, `metrics.md` §2: no outline at the game camera can change), never across a crease over 40° and never
   on an open edge. The report's `k12_slivers` counts as technical art's validator does (`PieceValidator`: over 8:1,
   at most 5 % of a prop) and `k12_ok` says whether it passes. **Strip planar slivers:** runs of faces thinner than
   2 px at min spec (2.9 cm at the play camera: `metrics.md` §2) and under 0.25 m², then any island the strip left
   under 0.013 m² (the 8 px threshold squared). **Unwrap for texel density:** xatlas (MIT, 0.0.11, installed for
   Blender's Python outside the repository: `conform_step.py`'s docstring), else Blender's unwrap with islands scaled
   evenly and packed; the bake size is the smallest power of two that reaches the class's px/m (`metrics.md` §3), up
   to the class's largest. Bake normal and AO from the high source (Cycles, headless).
3. **Throw the source's texture away**: the piece takes the zone's material set and the kit's trim sheet
   (`materials-ground.md` M13–M14), with its own baked normal and AO.
4. **Weather it in the kit shader, by world height and position**, the same on every piece (M15; the shader is
   technical art's).
5. **Check it at the game camera beside its concept**, against its budgets, with no source texture left
   (`review.md` A8–A10), and have the blind judge score it.

**Measured** on the method test's own sources (17 Nov 2026; the reports are in
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/kit/conform_r1/`):

| Piece | Texel density, in the method test → with this step (target) | Slivers stripped | Left floating, stripped | Time |
|---|---|---|---|---|
| Root mass, Meshy (1.83 M faces → 10,000 → 4,960 tris, 1024²) | 65 → **214** px/m (220) | 4,872 faces in 341 runs, 2.76 m² | 168 faces | 40 s |
| Root mass, Hunyuan3D (533 k → 10,000 → 6,505, 1024²) | 87 → **223** (220: reached) | 3,159 faces in 309 runs, 2.12 m² | 336 | 10 s |
| Valve wheel, Meshy (461 k → 17,616, 2048²) | 133 → **182** (256) | 364 faces, 0.10 m² | 20 | 17 s |

- The roots' paper fringe goes and the leaders stay (`conform_r1/compare.png`: before and after for both tools). The
  stripped rootlets are rebuilt as cards or tube strands (FS1), with the triangles the strip freed. On the hard-surface
  wheel the strip changes nothing visible (`conform_r1/compare_wheel.png`), so it runs on every piece by default
  (`"slivers": false` turns it off for a piece whose thin sheets are its form, written in the kit list).
- Blender's own unwrap with even islands reached 134 px/m on the Meshy roots; xatlas 214. Use xatlas.
- A miss that remains (the wheel at 182 against 256) is written in the kit list and fixed by splitting the piece into
  two texture sets (hub and rim), or by a larger map, which is technical art's decision (`metrics.md` §3); never by
  leaving it unreported.
- The validators for all of it (budget, texel density, no source texture, no slivers, a collision proxy) are technical
  art's import validators (the technical-art skill's `tools.md` T9, which is planned and not built; T2's sliver share
  runs today). Until they exist, the conform report is the evidence.

**Decimating without slivers** (measured 18 Nov 2026;
`Docs/Act 1 scenes/waterlogged culverts/20_env_test/kit/conform_r3/` and its `README.md`). The culverts' valve wheel came
out of round 2's conform step with 31 % of its triangles over the validator's 8:1: Blender's collapse decimation leaves
long fans across a dense source's flat faces. The two clean-ups tried afterwards (turning every edge: 7 %; collapsing
every sliver's short edge under 3 cm: 2 %) creased its rim and spokes at the game camera, because they turned edges
across creases and collapsed without a surface check. What the wheel measured (461,022 source faces to the hero's
18,000; off the source, sampled both ways):

| Decimation | Triangles | Over 8:1 | Off the source: mean, p99, max |
|---|---|---|---|
| Blender collapse (round 2) | 18,000 | 31.0 % | 0.08, 0.25, 0.5 cm |
| MeshLab quadric | 18,000 | 30.0 % | 0.02, 0.17, 1.3 cm |
| MeshLab quadric, planar term | 18,000 | 14.7 % | 0.03, 0.22, 1.2 cm |
| MeshLab quadric, planar weight raised (0.01–1) | 18,000 | 9–11 % | 0.1–1.5, 1.2–7.4, 3.7–15 cm |
| MeshLab isotropic remesh at the budget's edge length | 14,572–23,920 | 1.2–6.3 % | 0.2–0.5, 1.7–3.2, 3.5–6.3 cm |
| Blender collapse, then the repair | 13,946 | 5.9 % | |
| **MeshLab planar, then the repair (the step as it is now)** | **16,253** | **1.5 %** | **0.07, 0.62, 1.5 cm** |

- A remesh to an even density, the obvious first fix, does reach the share, but it moves the surface 2–6 cm (up to
  4 px at min spec) and misses the budget either way, so it is not the step. MeshLab's quality threshold
  (`qualitythr` 0.3 and 0.5) changed nothing; with quality weighting and a threshold of 1 it ran 20 minutes without
  finishing.
- Without `preservetopology` MeshLab left 15 non-manifold edges on the wheel (Blender's Workbench drew them as streaks
  in the shadow); with it, none. The report's `repair.edges` counts open and non-manifold edges before the sheet strip,
  which opens what it takes by design.
- The shipped wheel (`Assets/Game/Art/Zones/WaterloggedCulverts/Meshes/wc_valve_wheel.fbx`, LOD0) passes the validator
  at 1.45 % ("slivers 1 %", 16,251 triangles; 84 of 84 pieces pass), and its game-camera silhouette is unchanged:
  `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/silhouette_diff.py` on `game_camera_preview.py`
  before and after gives an overlap of 0.998 at the play camera and 0.996 in plan, with no pixel moved more than 1 px
  (`conform_r3/game_camera/`).
- Without pymeshlab, `"decimate": "auto"` falls back to Blender's collapse and says so; the repair can't bring that
  under 5 %, so install it (`conform_step.py`'s docstring). pymeshlab is GPL-3.0: a development tool that never ships,
  installed for Blender's Python outside the repository, as xatlas is; the meshes it writes are ours.
- The whole step took 19.5 s on the wheel (decimation 5.6 s, repair 2.2 s).

*Check:* every piece has its conform report (`.json`) beside its `.blend`: triangles inside its class, `texel_ok` or
a written miss, `k12_ok` (at most 5 % over 8:1) with `decimate` naming MeshLab, slivers stripped, every brief-sized
part within 15 %, and `uv` naming xatlas. A change to the step shows a piece at the game camera before and after
(`silhouette_diff.py` on two `game_camera_preview.py` folders: no pixel moved more than 1 px); the step's numbers are
tested in `kit/tests/test_conform_checks.py` (the `K12` class: a flat pair turned, a fold and an off-surface turn
refused, a box of 10:1 slivers cleaned with its corners kept, an open edge never collapsed).

## FS7. Judging pieces and methods: pairwise, in both orders

In the method test, the judges preferred **whichever version they saw second in 5 of the 6 pairwise runs** (the test's
README §3). A pairwise judgement is therefore run twice, each order once, by judges who have seen neither run, and the
result is the mean of both; when the order decided each run, the result is **inconclusive**, never a verdict. The
research note gives the size of the effect: about 26 % of vision-judge verdicts flip with the order. Report both
orders and the mean (`review.md` §5). Keep the best of several candidates, and go back when a revision scores worse
(FS8 rule 4).

## FS8. Working rules for making form (each one testable)

These come from the research note's evidence (its §5).

1. Never invent a shape by eye: compute it, take it from a scan, or generate it with a trained model.
2. A generator is a small parts API: named parts with boxes or typed mates, placement solved by code.
3. Edits small, under about 80 lines a change; tested templates, never a fresh script per asset.
4. Best of N with revert: several candidates, keep the best, go back when a revision scores worse.
5. Check by render: a fixed six-view set plus the game camera, compared with the concept and the target image.
6. A vision judge sees a pairwise comparison in both orders (FS7).
7. Measure what numbers can say: sizes, sockets, triangles, texel density, value band, seam error.

## FS9. A prop family's builds: the library first, the workbench for what it lacks

Every prop family ships several builds (`dressing.md` S8: a prop family 3–5, a story family 2–4 with its K3 states,
a hero 1). The order below is the game's director's call. In his words: "I have the full quixel megascans to use now",
and, of a family designed from nothing, "if we have multiple megascans medieval barrels, wouldn't we just modify them
to our needs?". It stands under the rule that nothing is placed whole (`Docs/Assets.md` §1a).
1. **Search the Megascans index first**, for every prop family, before any concept or generation:
   `python -I Tools/assets/megascans.py search "<what it is>" --type 3d-model`, by what the thing is and by the zone's
   era and trade (`historic, medieval, old, rusted, farm, harbour`). Leave out modern listings: cardboard boxes,
   plastic buckets, concrete pipes, anything painted or branded for today (the zone logic, Z1–Z4, decides what
   belongs). The library often holds several scans of one object, ready-made builds: on 17 Nov 2026 it held five
   "Historic Medieval Farm Barrel Wood" scans, about eight old wooden crates, six old sacks, eight old hemp rope
   bundles, seven old clay pots, animal leg and jaw bones and beeswax candle stubs.
2. **Take the family's builds from different scans where they fit**, each through the conform step (FS6), as any
   scan: it keeps at most its shape (`Docs/Assets.md` §1a), takes the zone's materials and weathering, and is cut to
   the class's budget (`metrics.md` §5). Pick by silhouette at the game camera, not by name (FS4): two scans that
   read alike from 20 m are one build. Fetch at the `raw` tier for the rebake (K17). Each library build is its own row
   in the kit list, naming its listing id and tier in Source (K17), and is captured and judged like any kit piece.
3. **A scan that needs designed additions is a kitbash**, still environment art's own work: crate, sack and rope scans
   put together into a supply stack, a nest from cloth and bone scans. It names every listing it uses. It is not a
   workbench card.
4. **The workbench only for the builds the library lacks** (`kit.md` K18). When the index has fewer fitting scans than
   the family needs, the best reworked scan's game-camera render leads the family on the workbench, given with the
   scan's listing id, and the missing builds grow from it by edits, so the generated builds match the scanned ones.
   With no fitting scan at all, the family starts on the workbench from a concept as any card, with its number of
   builds set by its class. The workbench tool is not in the game repository now, so none of its commands can be run;
   the method stands without it: the scan's render is the lead image and the missing builds are edits of it.
5. **The generators for anything on the grid** (FS2), seeded for builds: a family on the grid (a grate, a sluice
   frame, a pipe run) gets its builds from the generator's seed and parameters (the research note §2), never from the
   workbench.
6. **Then the dressing generator places them**: each build becomes an `.ao` and the family an object set, listed in
   the zone's `families.json` (`kit.md` K21), and the generator draws a build per placement by weight
   (`dressing.md` S8, S12). Technical art's per-placement hash (the technical-art skill's C4) adds hue, value and wear
   on top of the builds; it is never a build.

*Check:* every prop family in the kit list says where each build came from (listing id and tier, kitbash with its
listings, workbench key, generator seed); a family on the workbench says how many fitting scans the index had, and
why they weren't enough; no modern listing is in a zone that predates it.

## Tools and terms

Checked 15 Nov 2026; recheck before buying. The fuller list, with prices, is the research note's §3.

- Free: Blender 5 (SDF volume nodes), xatlas (MIT), numpy SDF code (fogleman/sdf, MIT), Infinigen (BSD-3, read as
  recipes), Material Maker (MIT; a trim-sheet node in 1.8), ArmorPaint (zlib source).
- Meshy: the paid plan in use owns its outputs (the free plan is CC BY 4.0). Hunyuan3D: Tencent's community licence,
  used by the game's director's ruling (`Docs/Assets.md` §1a holds the terms). Megascans: the Fab Standard License,
  not "UE-Only Content" (K17).
- Paid tools are the game's director's call, and only if the free route stalls: Houdini Indie, Substance.
- Not for us: Gaussian splats to meshes, self-scanning (wet, shiny, rooty subjects fail), and having a language model
  write raw Substance graphs or Geometry Nodes graphs from scratch (0 % valid in Proc3D).
