# Ground scatter: PoE2's doodad layers

What it is for: scattering loose pieces over a zone's ground, bound to the ground's materials and their variants (§4a).
It copies how PoE2 binds loose pieces to
its ground: each ground material in a zone's `materials.mtd` names doodad-layer patterns (`.dlp`), a variant
material its own, and where that material lies its patterns scatter meshes (exactly where: §4 and §11; the dressing-file
survey `Docs/Studio/research/environment-art/K_poe2_dressing_files.md` §2.1–2.2, "K" below); and how PoE2 draws them: one
instanced draw a mesh from a buffer of transforms the CPU fills, no density or LOD in the shaders, no doodad setting in
the client (`shaders/renderer/grass.ffx`, `nodes/internalonly.ffx` InitDoodad and TransformDoodadToWorld;
the technique sheet `Docs/Studio/tech/technique_sheet_poe2_ground_parallax.md` row 11 and §4). Rules it
follows: C1–C4 (no property blocks; variation by world hash), C10, no shadow from small pieces (the environment-art skill's rule), and the same
pieces on every tier. Wind and push on waving patterns are §6b and §10; the burn graph is built (§10), but no source of
ours burns the ground yet.

Where the rest lives:

- PoE2's own readings: `Docs/Reference/PoE2/rendering/14-ground-and-grass.md` §14.10 to §14.13 (the layer files, placement
  and the draw, wind and the disturbers, burn), with `Docs/Reference/PoE2/rendering/22-stage-d3h-reads.md` and
  `Docs/Reference/PoE2/rendering/27-stage-d4e-reads.md` §27.1; zone generation's side in
  `Docs/Reference/PoE2/zone-generation/17-doodads-and-client-finish.md` §7 and §8 and
  `Docs/Reference/PoE2/zone-generation/23-object-spawning-and-stamping.md` §4. Below, "reference §14.11" is the first of these.
- What differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §29, §30, §32 and §37.
- The design: `Docs/Studio/tech/rendering_design/07-ground-grass-decals.md`.

## 1. What it is

A ground's picked lines name scatter patterns (§11). A pattern is a handful of meshes (PoE2: 3–15, median 6), each with a count a
3 x 3-tile block or pinned points repeating with the ground texture, and options that turn, tilt, scale and allow them. As the
renderer's window reaches a block, each layer of it is placed as PoE2's client places it (§4: its own `minstd_rand` a block from seed B,
the tiles a corner of which picked the layer, the walk test, the coverage of at least 0.15), and the pieces go to one batch that draws
them instanced. No GameObject a piece, no collider, nothing on the NavMesh: in PoE2 every
doodad is `MiscellaneousObjects/Doodad`, `blocking = false`, and scatter carries no hull (K §2.7).

## 2. The parts

| Part | Where | Notes |
|---|---|---|
| Placement | `Game.Core.GroundScatter` (`Core/World/Ground/GroundScatter.cs`): `Place(maps, walk, layers, seed, cornerMasks)`, `WalkMask(layout, maps)`; `ScatterPatternSpec`, `ScatterMeshSpec`, `ScatterPiece` | pure, deterministic, runs on a worker thread; the same maps, walk, patterns, seed and atlas give the same pieces in the same order. `cornerMasks`: the corner mask atlas a per-corner floor blends its materials through (`GroundCornerMasks`' layout, ground.md §9), or null for the test one; a splat floor ignores it |
| Pattern | `GroundScatterPattern`, imported from a `.dlp` file (`DoodadLayerImporter`, `Editor/Ground`; `Presentation/Rendering`) | PoE2's `.dlp` whole: §9 has every key's type and default |
| Binding | the ground rules' material lines, each naming its `.dlp` layers (`ground.md` §3; §11) | PoE2's `.mtd` material lines with their layers; a zone finds them by path in its `DoodadLayerSet` |
| Drawing | `GroundScatterRenderer` (`Presentation/Rendering`), `[ExecuteAlways]` | PoE2's doodad manager and draw on one BatchRendererGroup, its chunks placed as they enter the window round the camera's target (§10) |
| Runtime | `ZoneFinish` step 3 (`Presentation/World/ZoneFinish.cs`): after the ground pass it adds the renderer `GroundScatter` with the zone's maps, walk and `DoodadLayerSet`, empty; its window places the chunks round the camera's target (§10) |
| Editor | `GroundScatterBuild.Add(parent, layout, maps, seed, floorY, layers)` and `Place(…)` (`Editor/Ground`) | any scene builder calls it after its ground pass; `layers` is the floor's layer set, whose corner atlas a per-corner floor's materials are read through (`GroundCornerAtlas.Bytes`; null: the test atlas) |
| Wind and push | `ScatterWind.hlsl` (`Art/Shaders/Include`), read by the doodad recipe's `Engine/grass_wind` and `Engine/grass_disturbance` graphs (§10); `Game.Core.ScatterWind` the same maths in C#; the four disturbers a record, written each frame by the renderer from `Game.Core.GrassDisturbers` | §6b, §10 |
| Example | `GroundScatterExampleScene` (ARPG > Tech Art > Build Ground Scatter Example Scene) → `Assets/Scenes/Tech/GroundScatterExample.unity`; its meshes and patterns in `Assets/Game/Art/Ground/Generated/Scatter/`, its materials the recipes `Assets/Game/Art/Materials/Ground/R_ScatterExample_Sword.amat` and `R_ScatterExample_Plank.amat` | test data, never content: brick and a silt laid as two variants (Ground054 and Brown Mud 02 at 60 and 40); placeholder box swords on the kit's test metal scatter on the first variant, loose planks on its test wood on the second. In the capture player (`CapturePlayerBuild`) |
| Footsteps | `GroundScatterRenderer.TryFootstepAt` (the live chunks' footprints, §10), `Core.ScatterFootprintGrid`, `AudioDirector.SetGround` / `PlayFootstep` | §6a: each drawn piece of a pattern with an AudioType keeps its outline; a step on one plays the bank's `Footstep<AudioType>` |
| Tests | `Core.Tests/GroundScatterTests`, `Core.Tests/DeterminismTests.GroundScatterPlacements`, `EditorTools.Tests/GroundScatterRendererTests`, the architecture allow-list | §7 |

## 3. PoE2's fields and ours

| PoE2 (`.dlp` v3/v4, K §2.2) | Ours | Status |
|---|---|---|
| a mesh line: `.fmt`, a number, spots `(u,v)` | `Piece.Mesh`, `Piece.Material`, `Piece.Density`, `Piece.Count`, `Piece.Points` | **built** (§9, §4): the number is copies a 2.5 m tile square; a block of 3 x 3 lays its count, round(9 n) (0 to 90); pinned points, one candidate each every repeat over the block |
| the repeat: 2 / `ground_scale` units (5 m at 0.004) | `DoodadLayer.PointPeriodMetres`, the area's `ground_scale` | **built** (§9); `ground_scale` 0 or less places nothing |
| `RandomScale min max` | `RandomScale` (x, y) | **built**: min + (max − min) u, one draw of the block's stream |
| `MaxRotationX/Y/Z`, `BasisAngleOffset` | the same | **built**: yaw (BasisAngleOffset − π/4) ± MaxRotationZ, tilts ± MaxRotationX/Y, three draws |
| `MinEdgeScale` | `MinEdgeScale` | **built, the client's** (§4): on the coverage |
| `AllowOnBlocking` | `AllowOnBlocking` | **built**: the walk test on the projectile layer instead of the walk layer |
| `AllowWaving` | `AllowWaving` | **built** (§6b): PoE2's wind and push; 119 of the client's 192 patterns set it (0.5.5.10, `metadata/`) |
| `AllowBurning` | `AllowBurning` | **built** (§10): PoE2's burn graph; nothing burns while `_ArpgBurnOn` is 0, and no source of ours burns the ground yet |
| `AudioType` | `AudioType` (a name) | **built** (§6a): a step on a piece plays its pattern's surface. PoE2 writes a number; ours is the surface's name from PoE2's footstep table (§6a), provisional reading; the number itself is kept as `AudioTypeNumber` (§9) |
| `Seed` | `Seed` | **built**: mixed with the zone's seed |
| `Material` | a material a mesh | **built** (PoE2's meshes carry their own) |
| `ShadowDLP` (a second pattern for shadows) | `ShadowPattern` | **built** (§9, §10): placed as its own layer and drawn `ShadowsOnly`; whether a piece casts is its material's ShadowCaster pass: off for small pieces, on for a pattern of pieces large enough to read |
| `SizeMultiplier` | `SizeMultiplier` | **built** (§9): a disturber's force on that layer is the footfall's times it. PoE2: 1.2 on 6 patterns, 2.75 on 4, unset (1) on the rest |
| `DelayMultiplier`, `TimeMultiplier` | `DelayMultiplier`, `TimeMultiplier` | **built** (§9): the disturbers' step decays a force by DelayMultiplier a second and runs its times at 20 x TimeMultiplier rad/s. PoE2: Delay 1.2, 2.5 or 0.75; Time 0.8 or 0.1, on a few |
| `minimum_placement_distance` | — | **not built**: fixed spots are authored apart; a count places freely |
| `.mtd`: main materials with their patterns | a type's `materials` lines and their `layers` (`GroundType.MixLines`) | **built** (§11): each corner keeps its picked line |
| `.mtd`: overlay materials (`C B` block) with patterns | — | **not built**: our ground has no overlay materials |

## 4. Placement: PoE2's client's, copied

Read whole from the client 0.5.5.10 (zone-generation part 17 §8 and part 23 §4, then 0x142ae2e90 end to end in the note
`Docs/Studio/research/technical-art/N_poe2_ground_scatter_client.md`, "note N" below, whose Python port `N_scripts/port.py` agrees with the emulated
client bit for bit over 760 random blocks) and ported to `Game.Core.GroundScatter`. Nothing in this section is provisional: every
reading is the client's.

- **Blocks.** A layer is placed one block of 3 x 3 tiles (7.5 m) at a time, as the renderer's window builds the block's chunk
  (`GroundScatter.PlaceBlock`, 0x142ae2e90; the blocks are the floor's cell grid's, floor(W / 3) x floor(H / 3) of them, a partial last
  row none; on a generated zone the tile map's). Nothing of the generator's streams is drawn: each block has its own
  `std::minstd_rand`, seeded by FNV-1 from basis 0 over (the block's first tile x, its y, the instance's seed B, the layer's seed word),
  folded to 16 bits, 0 made 1 (`BlockSeed`). The seed word is the `.dlp`'s `Seed`, else MurmurHash2 (seed 0x2321) of the layer's
  resource name in UTF-16 (`DoodadLayer.LayerSeed`; whether the client folds the name's case first is not read).
- **Where a layer grows.** A tile of the block is the layer's where a corner of it picked a `.mtd` line naming the layer (§11's
  lines, as the layer's 16-bit corner mask): no corner, no piece; all four, covered whole (class 0); two opposite, class 2 (two masks);
  else class 1 (one mask). The masks are the renderer's own (`GroundCornerMasks`: the same key, edge hash 0x1421a6ef0 and table, the
  client's copy at 0x1447359a0; a class 1 tile's mask is `Choose`'s two-transition `blend1`, a class 2 tile's `Lookup(0, 2, …)` and
  `Lookup(1, 3, …)`), read on the CPU as the client reads them: the cell's index (not its centre) mapped into the atlas cell, the G byte
  nearest by truncation × 1/255, the first mask inverted when the tile's first corner carries the layer, two combined as
  1 − ((1 − w2)(1 − w1) + w2 w1). **A piece is kept where that coverage is at least 0.15**, so two materials both carry their layers where
  they blend; there is no "leads the blend" test: a layer does not grow by which material leads the shader's blend. A splat floor (no picked lines) takes each corner's line from its leading channel
  there (the splat floor is ours, the floor that is not laid per corner).
- **Counts, tries and the cap.** Each mesh lays its count a block (round(9 x density), 0 to 90, as the file was read), the meshes sorted
  by count (stable, highest first), in rounds: round r lays one piece of every mesh whose count is above r, a refused try tried again at
  once for the same mesh. Every try counts against one cap, the counts' sum, so **a refused try is not made up**: where the layer covers
  part of the block it lays fewer pieces. A layer whose counts are all 0 lays nothing.
- **A try.** A mesh without pinned points draws tile x and y (0 to 2) and cell x and y (0 to 22) by MSVC's `uniform_int_distribution`
  (Lemire's on 30-bit words, about half the outputs thrown away) and stands at the cell's centre; a pinned mesh takes its next point (its
  points laid over the block from the world's origin every 1 / (0.5 x `ground_scale`) units, 5 m at 0.004, x outer and y inner, and
  shuffled forward by MSVC's older modulo adaptor before any try; none left: an empty piece, all zeros, which draws nothing). Then, in
  order: a tile with no coverage refuses; the ground's walk test refuses (`IScatterGround.Rejects`, 0x1415baa70: blocked on the walk
  layer, or on the projectile layer with `AllowOnBlocking`; no tile; the tile's doodad mask, cell map 5; nothing in an area of kind
  0x23; no water read); a point inside or on an exclusion circle refuses; the scale draws (`RandomScale` min + (max − min) u, u in [0, 1],
  1 reachable); on a partly covered tile the coverage refuses below 0.15 and **MinEdgeScale** scales the piece by the coverage at 0, by
  e + (1 − e) coverage for any other e below 1 (negatives too), and not at all at 1 or more; then tilt x, tilt y and yaw draw, the yaw
  about **BasisAngleOffset − π/4** ± MaxRotationZ, the tilts ± MaxRotationX/Y (whole degrees × 0.0174533), all three drawn even at 0.
- **Single precision, the client's order.** Every float step is written as the client's float32 operation in its order, so .NET and
  Unity's Mono give the same bits (`GroundScatterClientTests` holds the note's vectors; `DeterminismTests.GroundScatterPlacements` and
  `GroundScatterCornerPlacements` pin a placement's hash).
- **The ground.** A generated zone's walk test is its generator's walk grid, tile map and tiles' doodad masks
  (`WalkGridScatterGround`, handed to the renderer by `ZoneFinish`); a layout no generator laid reads its walk mask
  (`MapsScatterGround`: one flag a splat texel at the cell's centre, nothing refused with `AllowOnBlocking`, as such a layout has no
  projectile layer). A piece's height is the floor's (the ground gives none yet).
- **The instance** (`GroundScatterRenderer.Turn`): the client's S · Rz(yaw) · Rx(tilt x) · Ry(tilt y) in row vectors, here Unity's yaw
  about up (−θ: PoE2's z is down), then the tilt about x, then about PoE2's y (Unity's z); the tilts' sense is our own reasoning from the frame's
  handedness, not verified.

## 4a. Variants: each its own patterns

PoE2 lays a ground type as weighted variant materials and gives each variant's line its own doodad layers (`.mtd`; §11). Our ground
lays them per corner (`ground.md` §9), and a layer grows by §4's corner mask and coverage, not by which material leads
the shader's blend: each material's patterns land on its own patches and fade over a border by coverage, as PoE2's do. The tests:
`GroundScatterTests` (a line's layer only in tiles a corner of which picked it; random pieces at cell centres; the walk test and
`AllowOnBlocking`; the ranges; MinEdgeScale 0 scaling by a coverage of 0.15 to 1; pinned points repeating every 5 m whatever the seed;
a splat floor's lines its leading channels), `GroundScatterGeneratedTests` (the walk grid's tester; a scatter over a generated zone's
picks only on open cells), `DoodadChunkTests` (chunks between them place the whole map's pieces, in any order). The example places 71 swords and 8 planks over its 3 x 3 blocks, none on brick or the blocking strip
(placement hash 4685f2f7). A block the silt covers only in part lays fewer pieces: a pinned mesh's points and the block's tries are
spent there (§4).

## 5. How to use it

1. Model the pieces (the environment-art skill has the piece classes; small, one material, no collider). A piece's material
   is a doodad recipe, or any material that supports DOTS instancing (§10); a piece with no material is left out.
2. Make a pattern: a `.dlp` file (§9) with its meshes, their points or densities, and the options (§3).
3. Name each ground material line's layers and list them in the zone's `DoodadLayerSet` (§11).
   A ground type laid as variants gives each variant's line its own patterns, as PoE2 gives each variant its own `.dlp`
   (§4a); a variant with none is bare.
4. An editor-built scene calls `GroundScatterBuild.Add` after its ground pass. A generated zone gets the
   `DoodadLayerSet` on its `ZoneFinish` (`_doodadLayers`), which the scene builder sets.
5. Look at it from the game camera: `GroundScatterRenderer` draws in the editor too (its window round the ground's centre there).

## 6. Drawing, tiers and cost

- **Draws:** one draw command a record, a record a (chunk, layer, mesh, mirrored), on one BatchRendererGroup (§10): a
  pattern's draws in view are its meshes times the 7.5 m chunks in view (a screen at PoE2's camera is about 350 m²,
  `tools.md` T7). There is no 15 m `RenderMeshInstanced` batch (`GroundScatterBatch`) any more, so no 511-piece split;
  §8's measurements were taken on it. Occlusion culling is off on every tier (`quality-tiers.md`).
- **Shadows:** none from small pieces. A pattern that casts (its material's ShadowCaster pass, §9) adds its pieces
  to the shadow casters line.
- **Tiers:** the same pieces on every tier (PoE2 has no doodad setting).
  If Low breaks its line, Low drops scatter shadows first, then density: neither is built, as nothing needs it yet.
- **Cost:** `budgets.md` §1's system line "Ground scatter"; measured in §8 and §10.
- **Not handled:** a floor that isn't flat (pieces stand at `floorY`, the zone's floor at 0); LODs (pieces are 100–200
  triangles); a piece's tilt to the ground's slope. Each waits for a ground that has height.

## 6a. Footsteps

PoE2's `.dlp` carries `AudioType`, the footstep sound over a pattern's pieces (K §2.2). Ours:

- **Where:** `GroundScatterRenderer` keeps, for every drawn piece of a pattern whose AudioType is set, its mesh's bounds
  seen from above, turned and scaled as drawn (the live chunks' footprints, rebuilt as the window moves, §10), and each
  surface's name once (`Surfaces`). `Core.ScatterFootprintGrid` buckets them in 2 m cells; `TryFootstepAt(position, reach)` answers the
  surface of the piece under a point, the nearest centre where pieces overlap, allocating nothing.
- **Who plays it:** `AudioDirector.PlayFootstep`, which the player's body calls at each footfall (`IFootsteps`): water
  first (Wade), then a scatter piece within `_footReach` (0.15 m, the foot beside the body's centre) plays the sound
  bank's `Footstep<AudioType>` (`FootstepMetalJunk`, clips `footstep_metal_junk_*.ogg`), else the plain Step. A
  surface with no sound in the bank is warned of once (`SetGround`) and plays the plain step; `ScatterFootstepTests`
  fails while any pattern in the project names a surface the bank lacks.
- **Wiring:** a generated zone's `ZoneFinish` raises `ScatterBuilt` once its scatter is placed; `GameBootstrap` hands it
  to `AudioDirector.SetGround`. A scene built in the editor with its own renderer and a bootstrap (none yet) hands it the same way.
- **The names:** PoE2's `AudioType` is a number. Its footstep table, `data/balance/footstepaudio.datc64` (read with
  `Tools/poe2/poe2_dat.py footstepaudio`, 20 Nov 2026), has 58 surfaces, each an `Id` (Dirt, Mulch, Twigs, MetalJunk,
  WoodenPlank…) and an `Index` (0–28) that several share (the sound). The five numbers the survey's patterns use read
  best as that Index: 4 on FallenLeafPiles is Mulch, 3 on ferns and plants Twigs, 1 on village crops Dirt, 2 on jungle
  foliage Mud, 10 on Red Vale's swords Pebbles/Gravel (by row instead: LongGrass, ShortGrass, Dirt, Clay, RoughStone).
  Ours names the surface by its `Id`, so a copied pattern takes the Id whose Index is its number. **Provisional**
  (no file states the column), and the client reads it another way (below). The rule is to copy the client's way;
  these readings describe the code as it stands until the footsteps move onto it. The example's swords are `MetalJunk` (Index 22) and
  its planks `WoodenPlank` (19); their sounds are Kenney's CC0 Impact Sounds layered by `Tools/audio/make_sounds.py`.
- **On the piece, not the layer:** a step plays a surface only over a piece, not anywhere its layer wins: one PoE2
  material names several patterns with different AudioTypes (CorrodedSoilGrass02: grass, leaf piles, lawn), so only the
  piece underfoot can choose. Provisional, a stand-in for the client's way (below). PoE2's own ground surfaces (a ground material's footstep
  where no piece lies) are not read yet: off scatter, every step is the plain one.

**What PoE2's client does** (read from the client; our own reasoning is marked). Read from the installed
`PathOfExile.exe` (18 Nov 2026 build) by `Docs/Studio/research/technical-art/H_scripts/client_audio.py`: 13 checks,
all passing on that build, each named below. Findings and addresses: `Docs/Studio/research/technical-art/
H_poe2_footstep_audio.md` ("H" below). The client contradicts the first three readings above. The rule is to copy the
client completely; the code described above still stands in until then.

- **Where `AudioType` goes:** the `.dlp` parser reads it as a whole number into the pattern (-1 when unset;
  `dlp.audio_type`, `dlp.audio_type_kept`). One function reads it (`only_users`), and it plays a **foliage** sound:
  `…/Foliage/Foliage_PlayerSG`, `_AllySG` or `_MonsterSG` by who walks, with `AudioType` as a float parameter
  (`foliage.sound`). It never touches `footstepaudio`, by row or by `Index`. The parameter is `foliage_type` (our own
  reasoning, not verified: it is the only named parameter in `FMOD/Desktop/Foliage.bank`). PoE2's 1, 2, 3, 4 and 10 are that sound's own
  numbers.
- **When and over what:** the same footfall events as the ground step (`foliage.trigger`), **on top of** the step, not
  instead of it. It plays from the walker's **nearest tile corner**: every pattern with `AudioType` 0 or more in that
  corner's list plays once (`foliage.where`). A corner's list is set when the tiles are built: the patterns of the
  ground type at that corner, looked up by name (`foliage.tile_lists`, `foliage.ground_type`, `foliage.corner_set`).
  Neither a piece laid within reach nor the blend weight at the foot takes part. Our own reasoning, not verified: the list is the corner
  ground type's first main material's patterns. 41 of the 121 `.mtd` groups with such patterns have none on their
  first material, Red Vale's default ground among them, so this reading is the weak one (H §4).
- **How the client picks a footstep:** from the ground material under the foot (`footstep.surface`). Over the area's
  water, deep enough, it is one fixed water material (`footstep.water`). The material's entry in the area's
  `footstep_materials` (`.env`: a `material` and an `audio_id`, a `FootstepAudio` `Id`; `env.footstep_entry`) gives a
  row, and the row's `Index` goes, as a float, to the step's sound. A material not listed gives 0
  (`footstep.row_index`). So `footstep_materials` is how PoE2 picks every step's sound, scatter or not.

## 6b. Wind and push

Copies PoE2's grass wind and disturbance (`shaders/renderer/nodes/internalonly.ffx` GrassWind 2076–2111 and
DoGrassDisturbance 2049–2064, `shaders/renderer/grass.ffx` GetGrassDisturbForce, client 0.5.5.8, read again in 0.5.5.10:
reference §14.12; the technique sheet's rows 12 and 13), with its world unit read as a centimetre
(`Docs/Studio/research/technical-art/G_poe2_renderer_shaders/G5d_nodes_utility_io_internal.md` §1).

- **Height:** every offset is horizontal and scales with the vertex's height above the piece's root over 40 cm,
  unclamped (`max(height / 0.4, 0)`): the base never moves, a 0.8 m reed's tip moves twice the 40 cm figure. The root is
  the instance's own translation (the Object node under instancing).
- **Wind:** on X, `Σ sin(t × (1.13, 1.17, 1.0) + (7, 3, 1) × root.z(cm) + (13, 17, 103)) × (0.125, 0.25, 1.0)` cm; on Z
  the same with root.x and (103, 13, 113). At most 1.375 cm at 40 cm. The 7 radians a centimetre make neighbours
  sway out of step. `t` is URP's `_TimeParameters.x`. PoE2's hook to its burning wind is commented out in this
  build; ours has none. No zone wind direction: PoE2 has none (SH13).
- **Push:** four disturbers a draw, each pushing away from itself by `saturate(force − distance) × 7 cm × sin(time)`,
  times the same height scale: full at its centre, nothing beyond `force` metres (PoE2: 100 × force units).
- **The disturbers:** four slots a (chunk, waving layer), filled by footfalls and stepped each frame
  (`GrassDisturbers`, §9 and §10); an empty slot has force 0. They are not the player and the three nearest monsters
  written as globals each frame: do not bring that back.
- **The switch:** a pattern's `AllowWaving`, which reaches the shader as bit 0 of the per-instance `_ArpgDoodadFlags`
  (§10): no property block (C1). A waving record's bounds grow by the farthest its tallest piece can lean
  (`ScatterWind.MaxOffset`: wind plus four full pushes; not scaled by the SizeMultiplier, since saturate() holds each push's
  peak at 7 cm whatever its force).
- **Surfaces:** a doodad recipe's draws only (§10): its `Engine/grass_wind` and `Engine/grass_disturbance` graphs read
  `ScatterWind.hlsl`. The kit template's `ScatterWave` node (`SG_KitLit`'s vertex stage) is a pass-through and waves nothing.
  Normals are not bent, as PoE2's aren't. A waving piece on another material stays still.
- **Harness:** `-perf-wind off` draws every waving pattern still, `-perf-wind nopush` keeps the wind and drops the
  push (`run_capture.ps1 -Wind`, `make_clips.ps1 -Wind`: the capture scripts under `Tools/perf/` are PowerShell 7 and run on Windows,
  where the DirectX players and the GPU budgets are measured); `Tools/perf/wind_measure.py` diffs a clip's three runs.
- **Example:** `GroundScatterExampleScene.BuildWind` (ARPG > Tech Art > Build Ground Scatter Wind Example Scene) →
  `Assets/Scenes/Tech/GroundScatterWindExample.unity`: the scatter example's layout and seed with silt over the whole
  floor (`ScatterWindTest` maps), both silt variants scattering `GSP_ExampleReeds` (four placeholder tufts of seven
  blades, 0.45–0.8 m; today on the doodad recipe `R_ScatterExample_Reed.amat`, §10) with PoE2's grass options
  (`metadata/doodads/islands/grass_prisonisland.dlp`: RandomScale 0.65–1, MaxRotation 360, SizeMultiplier 1.2,
  DelayMultiplier 1.2, TimeMultiplier 0.8, MinEdgeScale 0.7) at the density of its swept sand grass (56 a patch):
  1,016 reeds (32 draws when §8 measured them); a player stand-in (`Player`) and four monster stand-ins, the fourth 8.5 m off, beyond the
  three nearest. In the capture player.
- **Measured** (§8; `Docs/Studio/tech/perf_report_2026-11-20_scatter_wind.md`): sways and parts on Low and High; the
  wind and push cost nothing measurable. That run waved the reeds through a branch in the kit template's vertex stage, which
  cost other kit pieces +0.002 ms on Low and +0.011 ms on High; the branch is gone. The renderer in the game: §10's cost.

## 7. Checks

- `GroundScatterClientTests` (Core): the client's own vectors (note N §10): the block seed, the stream's outputs and Lemire
  draws, `unit()`'s bits, one whole block's five pieces in order; a layer of zero counts lays nothing and a refused try is not made up.
  `GroundScatterTests` (Core): the same seed B gives the same pieces and another others; a line's layer only in tiles a corner of which
  picked it; random pieces at walk cells' centres; refused cells hold none unless `AllowOnBlocking`; turns, tilts and scales within
  the ranges; MinEdgeScale 0 scales by a coverage of 0.15 to 1; pinned points repeat every 5 m whatever the seed; a splat floor's lines
  its leading channels; the atlas's size checked; the walk mask is the walk less the walls; two lines of one material two layers.
  `GroundScatterGeneratedTests` (Core): the walk grid's tester, and a generated zone's scatter only on open cells.
- `GroundScatterRendererTests` (EditorTools): no GameObject, collider or renderer a piece; the chunks place exactly the
  whole ground's pieces; no shadow unless the material casts; a piece with no material is left out; a walk over a floor
  with pieces passes straight through them; the example's own ground scatters each silt material's pattern only on its
  own walkable patches.
- `DeterminismTests.GroundScatterPlacements` and `GroundScatterCornerPlacements` (Core): pinned hashes of a
  placement, by the splat and through the corner masks, the same from Unity's runner and `dotnet test`. Unity's Mono may keep float
  intermediates wider than .NET does (a first float version hashed differently on the two, 18 Nov 2026), which is why every
  float step is written as the client's float32 operation in its order (§4).
- `ArchitectureTests`: the renderer is one per zone ground and may run its own `Update`, which allocates nothing.
- Footsteps (§6a): `Core.Tests/ScatterFootprintGridTests` (on a piece's turned rectangle or within reach of it, nothing
  elsewhere, the nearest centre wins, cell borders and negative coordinates); `EditorTools.Tests/ScatterFootstepTests`
  (the footprint is the piece as drawn, a pattern without an AudioType or a piece left out has none, the footprints
  survive a save, every pattern's surface has its footstep in the bank); `Performance.Tests/ScatterFootstepPlayTests`
  (the proving ground: the player walks a slab over a MetalJunk strip and a WoodenPlank strip and her steps play Step,
  FootstepMetalJunk and FootstepWoodenPlank where they should).
- PoE2's client (§6a's evidence): `Docs/Studio/research/technical-art/H_scripts/client_audio.py` (13 checks
  on the installed `PathOfExile.exe`, exit 1 when one is missing) and its `test_client_audio.py` (standard library).
- `ScatterWindTests` (Core): the base never moves and the top takes it all at 40 cm, unclamped; the wind
  stays within 1.375 cm and moves, neighbours out of step; a push is 7 cm at its centre, away from it, half at half a
  metre, gone at its force, nothing from an empty slot or at time 0; the lean bounds hold wind and four pushes.
- `GroundScatterRendererTests`: a waving layer's records carry the flag and a slot and grow their bounds; a footfall
  reaches the record's disturbers as the draw writes them.

## 8. Measured cost per tier

The three measurements here were taken on an earlier renderer, a 15 m `RenderMeshInstanced` batch (one draw a mesh a
chunk, the waving in the kit template's vertex stage). It is gone; §10 has the cost of the renderer in the game. They stay
as the measured cost of these piece counts and as the method. The captures run on Windows (§6b).

Measured 18 Nov 2026 on the RTX 5070 Ti in the release capture player, 1080p, at PoE2's camera (`GameCameraPose`):
the example scene's nine views (six spread over the NavMesh, three named), each run with the scatter and with
`-Hide GroundScatter`, three interleaved rounds a tier (`compare.py --cost-of GroundScatter --with scat --without noscat
--rounds 3`). The example holds 242 pieces of 60 triangles in 32 draws; a view sees 120 to all 242 of them, each drawn twice (the
depth prepass and the colour pass: the triangles below are 60 × 2 × the pieces in view). Report:
`Docs/Studio/tech/perf_report_2026-11-18_ground_scatter.md`.

| Tier | Scatter's cost, the views' mean (lowest, highest round) | Estimate at the tier's GPU | Line | Draw calls | SetPass | Triangles | Shadow casters |
|---|---|---|---|---|---|---|---|
| Low (0.75 scale) | +0.037 ms (+0.033, +0.039) | **+0.19 ms** at min spec (×5) | 0.3 | +22 to +64 (35 → 81 mean) | +2 | +14.4 k to +29.0 k | +0 |
| High (1.0) | −0.012 ms (−0.012, +0.021): inside the noise | −0.04 ms at the recommended GPU (×3) | 0.3 | +22 to +64 (38 → 84) | +2 | +14.4 k to +29.0 k | +0 |

The same pieces on both tiers: the triangle counts match to three (27,263 and 27,266 a view on average). VRAM: ten
meshes of 24 vertices and 242 transforms of 64 bytes, a few kilobytes, by arithmetic (not snapshotted). PoE2's sword
pieces are 100–190 triangles, two to three times the example's, and its densest pattern holds 588 spots a
patch, twelve times the example's 49: such a pattern is the first to measure against the line when a zone uses one.

**Re-measured with the variants**, the same method and views on a release
capture player (labels `pqscat` and `pqnoscat`): the example now holds 111 pieces, 91 swords and 20 planks of 12 or 24
triangles, in 33 draws and two materials. Report: `Docs/Studio/tech/scatter_variants_check_r1.md`.

| Tier | Scatter's cost, the views' mean (lowest, highest round) | Estimate at the tier's GPU | Line | Draw calls | SetPass | Triangles | Shadow casters |
|---|---|---|---|---|---|---|---|
| Low (0.75 scale) | +0.032 ms (+0.023, +0.032) | **+0.16 ms** at min spec (×5) | 0.3 | +0 to +66 (35 → 75 mean) | +0 to +6 | +0 to +11.6 k | +0 |
| High (1.0) | +0.015 ms (−0.012, +0.145): inside the noise | +0.05 ms at the recommended GPU (×3) | 0.3 | +0 to +66 (38 → 78) | +0 to +6 | +0 to +11.6 k | +0 |

A view with +0 sees no piece: the spread points that fall on bare brick. The triangle counts match on both tiers (10,434
and 10,437 a view on average), so the same pieces draw on every tier.

**Wind and push**, the same method on a release capture player at the wind
example's eight views (six spread, two named), five interleaved rounds a tier: labels `wind` (as shipped), `still`
(`-perf-wind off`) and `noscat` (`-Hide GroundScatter`). Report: `Docs/Studio/tech/perf_report_2026-11-20_scatter_wind.md`.

| Tier | Wind and push (wind − still) | Estimate | The whole reed field (wind − noscat) | Estimate | Line |
|---|---|---|---|---|---|
| Low (0.75 scale) | +0.002 ms (−0.025, +0.021): noise | +0.01 ms at min spec (×5) | +0.056 ms (+0.011, +0.094) | **0.28 ms** at min spec: pass | 0.3 |
| High (1.0) | −0.005 ms (−0.054, +0.001): noise | −0.02 ms at the recommended GPU (×3) | +0.128 ms (+0.068, +0.360) | **0.38 ms**: over the line | 0.3 |

The wind costs nothing measurable. The field itself, 1,016 kit-template reeds at PoE2's swept-sand-grass density, breaks
High's estimate: placeholder content on the heaviest opaque surface (the kit template with the radiance cascades' read),
not the wind. What a grass surface should cost is not measured here. The kit template's vertex branch, off, cost the
kit example +0.002 ms on Low and +0.011 ms on High (three interleaved rounds against a player built from the graph without it).

## 9. PoE2's doodad layers on the client's model

Read from the client 0.5.5.10 (reference §14.10 to §14.12).

**A pattern is a `.dlp` file.** `GroundScatterPattern` is imported from PoE2's text format, all four versions, by
`DoodadLayerImporter` (a ScriptedImporter, `Editor/Ground`); the file is read by zone generation's `DlpFormat`
(`Core/World/Terrain/Formats/Contents`), the format's one reader, as the client's parser 0x142b2fd30. Every key arrives with PoE2's
type and default: each mesh line's `Density` (copies a 2.5 m tile square), `Count` (a 7.5 m chunk keeps floorf(clamp(9 n, 0, 90) +
0.5)), pinned `Points` and `ForceTime` (`[a, b]`, a disturber's force x a and times x b at the draw); `RandomScale`; `MaxRotationZ`
(± about BasisAngleOffset − 45°, clamped 0 to 180; a version 1-2 header keeps the low byte, so 360 stores 104), `MaxRotationX`/`Y`
(tilts ±); `BasisAngleOffset`; `MinEdgeScale` (default 0); `Seed`; `AllowWaving`, `AllowBurning` (below version 4,
AllowWaving's value), `AllowOnBlocking`; the three multipliers; `AudioTypeNumber`; `ShadowPattern` and its flag; `Material`.
`KeptCounts` gives each mesh 1 when every count is 0 (0x142ac5f32). A mesh line names a project asset (a Mesh, whose material is the
layer's `Material`, or a model or prefab); paths not starting `Assets/` are from the file's folder. Write one with
`DoodadLayerImporter.Write` (`DlpFormat.Encode`, version 4). Converting a pattern written for the earlier patch model to a `.dlp`: `PerPatch` / 4 is the density, `MaxRotation` 360
is `MaxRotationZ` 180.

**Shadows are the material's.** A piece casts when its material's ShadowCaster pass is on (`GroundScatterPattern.CastsShadows`), as
PoE2's layer material says (reference §14.11); a pattern has no `CastShadows` switch of its own. A Material Variant keeps no override of a pass's state, so a
scatter material that must not cast is a plain material.

**The pinned points' period is the area's.** 2 / `ground_scale` (500 units, 5 m, at 0.004: `DoodadLayer.PointPeriodMetres`), not a
patch size of the pattern's; `ground_scale` 0 or less places nothing (0x142ae3438).

**The footstep number.** The client passes a layer's `AudioType` (+0x44) as a float to one FMOD parameter (hash 0xc40dec897accae46)
of `Foliage_PlayerSG`, `Foliage_AllySG` or `Foliage_MonsterSG` at each footfall over the layer, for every layer with AudioType ≥ 0
(0x1416ca970, 0x1416cac40-0x1416cacdc): it is no FootstepAudio row and no surface name. The pattern keeps our surface
name (`AudioType`, from the file's `// audio: Name` comment, ours) for today's footsteps (§6a), a stand-in until they move onto the
number.

**The chunk window, records and disturbers (Core, pure).** `DoodadChunks`: 7.5 m chunks, floor(W / 3) x floor(H / 3) for W x H tile
squares, the 7 x 7 window round one focus (−3 to +3, clamped), entered and left lists in row order, exclusion circles (0x142acacd0).
`DoodadRecord.Group`: one record a (chunk, layer, mesh, mirrored), sorted as the client sorts, placement order kept inside.
`GrassDisturbers`: four slots a (chunk, waving layer); a footfall adds 0.8 only when the walker moves, its byte +0x1e5 is not negative
and the area has a manager; the adder visits every chunk the ±floor(9.2 f + 0.5) cell square touches (7 cells, 0.76 m, for 0.8) and
takes the weakest slot when its force is ≤ f x SizeMultiplier, times 0; the step decays force by DelayMultiplier a second and runs times
at 20 x TimeMultiplier rad/s; a chunk of zeros leaves the active list. *Check:* `DoodadLayerTests`, `DoodadChunkTests`,
`DoodadLayerImporterTests`, `Tools/poe2/rendering_read/ground/test_dlp_against_client.py` (the client's 192 files against the
table).

## 10. The renderer: PoE2's doodad manager and draw

Read from the client 0.5.5.10 (`metadata/enginegraphs/doodad.fxgraph`, `grass_wind`, `grass_disturbance`, `grass_burn`;
`shaders/renderer/grass.ffx`; `internalonly.ffx`:2006-2206; `common.ffx`:256-304; reference §14.11 to §14.13) and built on
Unity 6.6's BatchRendererGroup (the core package's `InstanceCuller.cs`, `UnityDOTSInstancing.hlsl`).

**One renderer a ground.** `GroundScatterRenderer` (`Presentation/Rendering`) keeps the ground (maps, walk, corner atlas, seed, floor) and
the resolved patterns (§11), and places nothing at load. Each frame its `DoodadChunks` window (7.5 m chunks, the 7 x 7 round the focus: the game camera's target,
a `Focus` transform, or the ground's centre) drops the chunks that left and places those that entered as tasks waited the same frame
(`GroundScatter.PlaceIn` over the chunk's square: the chunks between them place exactly the whole placement's pieces, in any order). A
chunk's instances are sorted into `DoodadRecord`s, one a (chunk, layer, mesh, mirrored). *Use:* `GroundScatterBuild.Add` in an editor
scene, `ZoneFinish` in a zone; `AddReadyMade` for instances made elsewhere (PoE2's source slot 6); `Exclude` for an exclusion circle.

**The draw.** All records share one raw instance buffer (each instance's object-to-world and world-to-object float3x4, its flags and its
disturber slot) and one batch of one `BatchRendererGroup`: one draw command a record, culled by the record's bounds a split (a waving record's
grown by `ScatterWind.MaxOffset`). A mirrored record draws with `FlipWinding`: DOTS instancing reads it into `unity_WorldTransformParams.w`,
PoE2's `flip_tangent`. A pattern's `ShadowPattern` places as its own layer, drawn `ShadowsOnly`; a record whose material has no
ShadowCaster pass never draws into a shadow. The draws carry `batchLayer` 30 (`GroundScatterRenderer.BatchLayer`), which the frame's Wetness
pass leaves out. No GameObject, collider or renderer a piece; no fade; the same on both bundles.

**The material: a doodad recipe.** A scatter piece's material is a recipe with `"draw": "doodad"` (`material-model.md` MM3): `Engine/base`,
`Engine/fixed`, `Engine/doodad`, the recipe's graphs, `Engine/grass_burn`, `Engine/grass_wind`, `Engine/grass_disturbance`.
`Engine/doodad` declares the two per-instance values (`_ArpgDoodadFlags`: bit 0 AllowWaving, bit 1 AllowBurning; `_ArpgDisturberSlot`, −1
none) the renderer writes for every instance; the grass graphs run by them. Any other material that supports DOTS instancing also draws (it
just doesn't wave). Example: `Assets/Game/Art/Materials/Ground/R_ScatterExample_Reed.amat`. Build the combinations (ARPG > Tech Art > Build
Combinations) before the scatter examples.

**Wind, push and burn.** `ScatterWind.hlsl`: PoE2's GrassWind and DoGrassDisturbance, the four disturbers a record from `_ArpgDisturbers`
(location a, location b, times x the mesh's b, force x its a). The disturbers are `GrassDisturbers`: a footfall of a watched body (the player
and the spawner's monsters, `Initialize`; `Watch` for one more; `Footfall` directly) adds force 0.8 while it moves; the step decays them each
frame. `GrassBurn.hlsl` and `Engine/grass_burn`: PoE2's graph whole (reference §27.1): the vertex's flammability and its
position before the wind (GrassFlammability, PoE2's color0 and color1, a custom interpolator each), FlammableGrass on the burn map `_ArpgBurnTex` (`effects.md`)
at UVSetup (its discard past 0.99 in every pass, the prepass and the shadows too: the graph's `sideeffects`), the glow from PoE2's spline table
(`Include/SplineLut.hlsl`, `SplineTable`; `SplineLut.GrassBurnGlow`, the client's 512 halves exactly) added to the emissive, and the black
multiplier at CustomLighting; nothing while `_ArpgBurnOn` is 0 (no source of ours burns the ground yet). `-perf-wind off` (`WavingOn`) and `nopush` (`PushOn`) on the
renderer.

**Footsteps.** `TryFootstepAt` reads the live chunks' footprints, rebuilt as the window moves.

**Cost** (release player, RTX 5070 Ti; the measurement is in the ledger's §30c): the wind example's 999-reed window, 72 records, +0.021 ms on Low and +0.038 ms on
Default (GPU), +0.05 ms of CPU main; the wind itself inside the rounds. *Check:* `GroundScatterRendererTests`, `ScatterFootstepTests`,
`DoodadChunkTests`, `GrassBurnTests`, `GeneratedZoneGroundVariantTests`, `ScatterFootstepPlayTests`.

## 11. Where a layer grows: PoE2's `.mtd` lines

Read from the client 0.5.5.10: reference §14.11 ("which layers a chunk has"), zone-generation part 17 §7 (the corner pick files
the picked line, 0x1415b9980) and reference part 22.

**No set: the ground material lines name the layers.** There is no scatter set asset (`GroundScatterSet`). A zone's ground rules write each ground type's
materials as PoE2's `.mtd` lines, each naming the `.dlp` layers that grow where it is picked (`ground.md` §3, "Material lines":
`materials: [{ material, layers }]`, sprinkles alike). The ground pass keeps each corner's picked line (`GroundMaps.CornerLines` into
`GroundMaps.Lines`): the rules' own lines where the floor picks, or the zone generator's picked lines (their material and layers, from
`TerrainResult.CornerMaterials` through `GroundPicks`) where the rules name the materials it picked. Two lines of one material are two
lines here and one material to the pick.

**A layer is a name, resolved once.** `ScatterLayers.Names(maps.Lines)` gives the distinct layer names in the order first met and each
line's layers; a layer's index there is a piece's `ScatterPiece.Layer` and the renderer's layer (its `ShadowPattern` placed as a layer
after all of them, grown by the same lines). The renderer resolves each name to a `GroundScatterPattern` when built: in a zone from a
`DoodadLayerSet` (`ZoneFinish._doodadLayers`: a path and its `.dlp` asset each, matched as the terrain library matches paths, case and
slashes folded), in an editor scene from the asset database by path (`GroundScatterBuild.LoadLayer`); a name nothing answers grows
nothing and is warned. The renderer keeps the resolved patterns and each line's layers with the component, so a saved scene places alike.

**Where it grows.** A layer's 16-bit corner mask over a block is the corners whose picked line names it (0x142ac8d56), and the layer
places only on tiles of the block a corner of which is in it, where its coverage is at least 0.15 (§4, 0x142ae2e90 ported). A per-corner floor with no picked lines grows nothing. A layer's stream is seeded by its block, seed B and its own seed
word, so its pieces stand alike whatever lines name it.

**Masked tiles.** A cell of kinds 4 to 11 weighs its materials as the floor draws it: its tile's engine masks from R of the tile's
own `GroundMask` and its painted masks b and c from G at the floor mesh's UV0 and UV1 (`GroundCorners.Weights` reads `GroundMaps.Tiles`:
`GroundTiles.Masks`, a `GroundTileMasks` of the slices' R8G8 bytes, and each masked cell's UVs at its four corners,
`GroundTiles.SetCellUvs`, bilinear between them). A builder that lays masked tiles hands both over (`GroundExampleScene.CornerSquareTiles`).

**Use.** Name each material line's layers in the zone's `ground_rules.json`, by the `.dlp` asset's path; list those
layers in the zone's `DoodadLayerSet` (ARPG > Rendering > Doodad Layer Set) and hand it to `ZoneFinish`. Examples: the scatter examples'
silt lines (`GroundScatterExampleScene.Rules`, `WindRules`), the generated zone's test rules
(`GeneratedZoneGroundVariantTests.CornerRules`, the JSON form).

*Check:* `GroundScatterTests` (each corner keeps its picked line, a line's layer only where it was picked, the generator's picked lines, no
lines grow nothing, a masked cell's weights, the tile mask's sampling), `GroundCornerRulesTests` (the line form and its refusals),
`GroundScatterRendererTests` (a line names its layers by path; a name nothing answers), `DeterminismTests`' two scatter hashes,
`GeneratedZoneGroundVariantTests` (the zone's rules in the line form, its `DoodadLayerSet`).

## 12. Layers from objects, the clear circle and the chasm

Read from the client 0.5.5.10 (`Docs/Studio/research/technical-art/O_poe2_ground_fade_extras_client.md`, its sections O4 to O6).

- **A layer made from a `.ao`**: a ground line may name an object in a `.dlp`'s place. `DoodadLayerObjects.FromObject` (0x142ac5080)
  gives every `fixed_mesh` of its `FixedMesh` a line of nine copies a chunk (n = 1, no pinned points), or every member's meshes of its
  `AOSet` (a set with fixed members refused), and the constructor's defaults (scale 1–1, MinEdgeScale 0, a full turn, no tilt, no waving,
  burning or blocking, multipliers 1, seed 0 so the name's hash); `DoodadLayerObjectImporter` imports a `.ao` asset so. A `.dlp` mesh line
  that names a `.ao` takes its one fixed mesh (`DoodadLayerObjects.SingleFixedMesh`, 0x142ac4c20; `DoodadLayerImporter.Fill`'s
  `readObject`). The file is read as written: its parents hold no mesh. No shipped file uses either route.
- **The clear circle** (PoE2's exclusion circle, 0x142acacd0): `GroundScatterRenderer.ExcludeCells(cellX, cellY, radiusCells)`, a terrain
  cell from the ground's corner (`CellAt`) and whole cells, stored at the cell's centre in every chunk of the tile box floor((c ± r) / 23) /
  3 (`DoodadChunks.ExcludeCells`), no cap, no merging, never removed; the live chunks it touches are built again at the next refresh
  (`TakeDirty`, PoE2's dirty vector), a chunk not live takes its circles when it is built. A try inside or on one is refused and spent.
  `Exclude(x, z, radius)` in metres stays for a circle of any size and also rebuilds.
- **The chasm** (`ChasmObject`; PoE2's Abyss machinery under our name): its materials blend into the ground through
  `Materials/Environment/Leagues/Abyss/abyss_chasmobject_groundblend` (`material-model.md`), draped by `General/HeightMapProject` over a
  `General/CutOut` hole; on waking it gives each renderer its own copy of every such material holding the floor's two arrays and the
  slice that weighs most under its origin (`ChasmObject.SliceAt`; PoE2's `tile_ground_*` binder is not read, and ours stays as built);
  at its start it adds its clear circle, 34 cells (`BigClearCells`, AbyssRules' big holes) by default or 11 (`SmallClearCells`). Where a
  chasm stands comes from zone generation; PoE2's Abyss also hides tile doodads in the circle and rings it with its
  own scatter doodads, which zone generation places too. Example: `Assets/Scenes/Tech/ChasmExample.unity` (ARPG > Tech Art >
  Build Chasm Example Scene; the scatter example's ground with RainAdd_Ground on every material). *Check:*
  `GroundScatterRendererTests.AChasmClearsItsCircleInTheLiveChunksAtTheNextRefresh`, `DoodadChunkTests`' two circle tests,
  `GroundExtrasFrameTests.AChasmsUpFacingRimTakesTheGroundsColour`, `DoodadLayerObjectTests`, `DoodadLayerImporterTests`.
