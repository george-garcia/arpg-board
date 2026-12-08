# Tools: validators, builders, variant logging, templates

Editor tools live in `Assets/Game/Editor/<feature>/` (assembly `Game.Editor`); command-line tools in `Tools/<pipeline>/`
with a line in `Tools/README.md` (Engineering §7). Tools exist to remove slow or repetitive steps and to make the
budget visible while artists work, not after.
Ask first whether the current way is good enough: over-engineering does harm.

Where the rest lives:
- the art rules and class budgets the validators enforce: `Docs/ArtStandards.md` §2 (EA10, EA13 to EA15, EA29), and its
  §1 for the blocker classes;
- where tools and editor code go, and the rule that a rebuild leaves git clean: `Docs/Engineering.md` §7;
- PoE2's doodad passes and its no-overlap flush (T10): `Docs/Reference/PoE2/zone-generation/17-doodads-and-client-finish.md`
  §4 ("zone-generation part 17" below); the type files and placement counts behind T10's table:
  `Docs/Studio/tech/dressing_types_runtime.md`;
- PoE2's camera (T7): `Docs/Reference/PoE2/rendering.md` §1.2 and §1.4.

## Rules

**T1. Import validators report one line per asset and never silently fix art.** An `AssetPostprocessor` (texture and
model hooks) plus a menu check (ARPG > Validate > Environment) that writes `<zone>/20_env/validation/validators.txt`.
Settings it may enforce on import (compression, sRGB, mip limit group by suffix); everything about the art (triangles,
form, collision, shadows, sockets) it only reports. Bump `GetVersion` whenever a rule changes, so assets re-import.
*Check:* a deliberately over-budget piece fails with the failing number; a compliant one passes; the whole
Culverts kit runs in under a minute.

**T2. What T1 checks** (budgets from `Docs/ArtStandards.md` §2 EA13–EA15 and the environment-art skill's class
table):
- triangles per LOD against the budget class (from the name or a label);
- texture size, texel density by class, and compression by suffix (`_A` colour+height BC7 sRGB, `_B` normal/AO/smooth
  BC7 linear, `_N` normal, `_M` masks linear), mips on, Read/Write off;
- the material is a Material Variant of a technical-art template (SH2);
- collision class present and matching; walk-over clutter has no collider;
- cast shadows off for classes under 0.5 m (C13);
- form by class: area within 2° of a world axis (props ≤ 15%, stonework ≤ 70%), sliver triangles over 8:1 ≤ 5% on
  props, no faces resting on the ground on placed architecture;
- LOD1 where the class needs it; UV0 present; scale 1 unit = 1 m; no negative-scale nodes;
- light-carrying props (`arpg-light`) have a `LightSocket_*` child, and `arpg-unlit` pieces have none;
- a kit tile (`arpg-tile-WxH`) has its baked walk and projectile planes beside it, a `.tdt` the walk grid can be built from
  (`TilePlaneBake`, `kit.md` §11).

**T3. The tile-prefab validator** checks the drawer rules (C1–C3): no Animator above static meshes, no renderer
callbacks, no probe proxy volumes, no non-default sorting; and that every custom shader has depth passes (C9).

**T4. The Texture2DArray builder** packs a ground set's layers into the two arrays (A: albedo + height; B: normal XY,
AO, smoothness) from the house-packed source textures, checks every slice shares size and format, and writes the
array assets beside the material (SH5; arrays can't come from the normal importer). The arrays join
the mip limit group their folder gives them (`quality-tiers.md` Q8): an array made without a group ignores every mip
limit (Unity 6.6's `Texture2DArray` constructor with a `MipmapLimitDescriptor`; checked in the editor).

**T5. Variant police.** Shader Variant Log Level "All" for a release build plus an `IPreprocessShaders`
stripper that logs each project shader's variant count, fails the build over the budget (`budgets.md` §2), and strips
our known-impossible combinations. *Check:* the build log's per-shader counts.

**T6. Material templates** (SH2) are made by a builder from code, so a rebuild is deterministic (Engineering §7), and
an artist creates Material Variants of them (`Assets > Create > ARPG > Material from template`).

**T7. The game-camera view.** The play camera is PoE2's: yaw 45, 48.717° down, a 30° vertical field of view, 21.4 m from a look-at on the ground 0.51 m toward the
camera from the feet, so the eye stands 16.08 m above the feet and 14.63 m behind them, the feet 53% up the screen and
a 1.8 m figure 11% of its height. `Assets/Game/Presentation/Rendering/GameCameraPose.cs` holds it once
(`GameCameraPose.Apply(camera, feet)`): the harness (`PerfCapture.AimAt`), every example scene's camera, the box light's
prototype and fit tests stand their cameras with it, and no tool spells the numbers itself (`GameCameraPoseTests` checks
them). A camera at 57° in a tool is a bug, except the radiance-cascades proof's test room (`RcTestRoom`),
whose stages compare against each other at the camera they began at. *Planned, not built:* a Scene-view overlay that
snaps to it at 1080p and at 0.75 scale, for every visual check (our own idea, not verified). *Records:* reports and checks taken
before 17 Nov 2026 were at the old camera (57°, 45° FOV, 11.5 m from a look-at 1 m up and 0.8 m toward the camera:
about 270 m² of flat ground in frame against PoE2's 350) and stay as they are; compare across the change only with a
run of both (`Docs/Studio/tech/camera_check_r1.md`).

**T8. The dressing placement builder** reads a zone's `placements_<seed>.json` and instantiates kit
prefabs snapped to the floor, without colliders on walk-over pieces, as drawer-batchable prefab instances, thinned by
tier tag (`tier=all` never thinned). Deterministic: re-running leaves git clean (Engineering §7). A
placement's `flip` mirrors it, its local x scaled by −1 before its turn (C16), its `h` raises
or sinks it off the floor it is dropped onto, and a scatter piece's `tilt` ([x, y] degrees) leans it about east and north before
its turn (`quat`, ldgen's lean, is not read); and the zone generator's own placed objects build the same way
(`DressingPlan.FromObjects`: the piece is the art's file name, its position and height in Unity metres through `PoE2Units`, PoE2's
heights negative up, its heading in radians from +x toward +y a Unity yaw of −θ, its scale and flip; a height the generator gives
stands, with no floor ray; every piece on every bundle). The game itself builds no piece from the result yet (no piece catalog until the kit lands). *Check:* `DressingFromObjectsTests` (Core), `DressingBuilderFlipTests` (EditorTools).

**T9. A piece derived from a scan, an image-to-3D model or an SDF gets the conform step's checks.** The
modelling method (`Docs/ArtStandards.md` §2 EA29): every piece takes its form from a source named for its
class and then goes through one conform step (`Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2, "HANDOFF"
below). These are the parts of that step a number can
check, the ones the method's test on one culvert tile found it needs (`Docs/Act 1 scenes/waterlogged
culverts/20_env_test/method_test/README.md` §2, §4, §6: "the test's README" below). They run inside T1's
validator, on top of T2, and report the same way: they never fix the art.
- **Source label.** `arpg-source-generator | scan | ai | sdf | hand` on the prefab, beside the class label; none
  fails, as a missing class does. `hand` is the rare simple prop the method keeps. The rules below run on
  `scan`, `ai` and `sdf` pieces; a generator piece is exact by construction and keeps T2's checks.
- **Triangles and textures.** T2's class lines, on the conformed LOD0, never the source: the test's sources were
  0.24 to 1.8 M faces and its conformed pieces 1,500 to 18,000, each inside its class (the test's README §2). A derived
  piece's own textures are at most one normal map (`_N`) and one mask (`_M`: R edge wear from the baked curvature,
  G AO, as `kit.md` §3's mask), each within the class's size.
- **Texel density, measured on the baked maps, fails** (T2's is a warning). A derived piece's own maps sit on unique
  UVs, so its density is exact: the map's size × √(UV area used ÷ the mesh's surface area). Below the class's minimum
  (as `PieceClass` holds it: a large prop 200 px/m) fails; a class with no minimum (hero) warns
  below 256 px/m, the figure the test measured props against. The tileable surface's density comes from the
  material's tiling, not from these UVs (SH15), and stays T2's warning. The test's root masses, 65 and 87 px/m on
  1024 maps, fail; its wheels, 133 and 186 on 2048, warn (the test's README §2). Why a failure here: for a tiling piece
  T2's number is an approximation, but a baked map's is the number itself, and it was the conform step's weak one
  (our own reasoning, not verified).
- **The bake's UV channel.** Every UV inside 0–1, and islands overlapping on at most 1% of the used UV area (a
  stacked or mirrored island bakes one side's detail onto both), read by rasterising the UV triangles at 512²
  (our own thresholds, not verified).
- **No source texture left.** Image-to-3D textures and scan albedos carry the light they were made or shot under
  (HANDOFF §2 step 3), so none stays: no own colour map (no `_A`, no sRGB texture in the piece's folder), the model
  importer's material import off (`ModelImporter.materialImportMode` None, so no embedded material or texture is
  extracted beside the mesh), and every material a template variant (T2, SH2). The colour comes from the zone's
  material set and trim sheet, the weathering from the kit shader (`kit.md` §10).
- **No planar islands.** A connected part of the mesh with an open boundary whose thickness (the smallest axis of its
  principal-axis box) is under 2% of its largest extent and under 1 cm is a planar island: the "paper" fringe of
  Meshy's rootlets, which read as paper when judged and which will alias (the test's README §3, §4). Fails when such
  islands hold over 2% of the piece's surface; foliage and decal classes are exempt (cards are their form). T2's 8:1
  sliver-triangle share still runs: the decimator keeps thin triangles as well (our own thresholds, not verified).
- **A collision proxy.** A derived piece never collides with its render mesh. Its colliders are primitives, or
  convex Mesh Colliders on proxy meshes (`*_Col`, drawn by no renderer) of at most 255 triangles each (Unity's
  convex limit), and their footprint on XZ lies within 0.25 m of the drawn mesh's on every side, so the
  blocker stands where the player sees it (our own threshold, not verified; `Docs/ArtStandards.md` §1's blocker classes). T2's collision
  class and collider-top checks run as before.

What T9 doesn't check: part proportions against the piece's stated part sizes (the test's wheel housing came out 2.0 m
where 1.4 was asked: a measuring step before conform, the test's README §4) and anything about the look. The thresholds
marked "not verified" are set on the test's conformed pieces when T9 is built: Meshy's root mass must fail on its fringe
and Hunyuan3D's pass. *Check:* `PieceValidatorTests` holds a passing and a failing piece for each line; the test's
two root masses fail density, and Meshy's fails islands. **Planned, not built**; until it is, a derived piece
gets T2 alone, and its density and source textures are checked by hand.

**T10. What the runtime build does with each dressing type** (`no_overlap` read from the client). PoE2's dressing types are `.ot` files in
`metadata/miscellaneousobjects/` (read 18 Nov 2026 in an extract of the client); our four types copy four of them, the
rules only. Our zone is built whole at load, and the GPU Resident Drawer culls each renderer by the frustum alone
(no activation radius, no layer cull distances; LOD cross-fade and GPU occlusion culling off: `quality-tiers.md`), so of
PoE2's tile activation the only thing left to extend is a LOD Group's last LOD.

| Type | PoE2's file | Its pieces in PoE2 (every `.arm` and `.tmd`) | Our rule | Applied by |
|---|---|---|---|---|
| `doodad` | `Doodad.ot`: `Positioned { object_size = 1, blocking = false, static = true }`, on server and client | 214,599 placements | the mesh at its point, its colliders off, the NavMesh leaving it out; it blocks only through its object's hulls | `ZoneTileBuilder` |
| `no_overlap` | `DoodadNoOverlap.ot`: `extends` Doodad and adds nothing; the client knows the type by its MiscObjects hash (0xd9aea5e1), not its name, and its rule is in the doodad placement code (`PathOfExile.exe` disassembled, `Docs/Studio/tech/dressing_types_runtime.md` §6) | 1,444 placements of 19 objects, all runs laid across seams: cart tracks 483, a fence grid 274, fence posts 267, Twilight Isle's four building rows 356, cypress rows 40, streets and pillars 24; in the rooms that use it, a median 1.2 m from the room's edge (24% within 0.5 m) against 7.4 m (1%) for the same rooms' Doodads; 140 of the rooms' 1,087 (13%) are the same object twice, one room width or height apart, so two copies side by side meet; no room puts two within a subtile of each other; 10 of the 19 objects are plain Doodads elsewhere in the same files | set aside while its pass lays every other piece, then laid at the pass's end: groups by key, highest first (a room's pieces key 0; a tile's a byte of its own data, named below), each group shuffled by the level's random generator; a piece is laid only if no no-overlap piece already laid in that pass has its anchor (its whole-subtile position, 2.5/23 m) within one subtile in x and in y, and then its anchor joins that record. Nothing else counts: not its size or heading, no other doodad, not where it came from. Rooms' pieces and tiles' pieces are two passes with their own records. A piece not laid takes its hulls with it. **How it is built**: the generator's own flush, PoE2's `FlushNoOverlap` 0x1420038d0 ported whole in Core (zone-generation part 17 §4): set aside by group key, groups flushed last to first, each shuffled with one thrown-away `RandBelow(n)` and then the swaps on the generator's stream, one anchor a 3 x 3 box of cells, the anchor added before the piece spawns; `DoodadNoOverlap3` in a second list after; passes 24 (rooms) and 26 (tiles) each flush once with their own anchors. A tile's group key is its `.tdt`'s byte +0x170 (`Byte170`, 0 when absent: `TileObjectPass`). There is no footprint test: only anchors count | `Game.Core.World.Terrain.NoOverlapFlush` (`DoodadPass`, `TileObjectPass`) |
| `distant` | `Doodad_Distant_2/3/4/5/max.ot`: Doodad plus `SetExtraTileActivationDistance(N)`, N = 2, 3, 4, 5 and 15 tiles of 2.5 m (5 to 37.5 m further out than its own tile); areas also set `ExtendActivationDistance "Client"` (55 `.tsi`) and `TallWallActivationDistanceUpscreen/Downscreen 2` (3) | 6,646 placements: 3 × 3 and 1 × 1 water planes, marsh water, lava, waterfalls, titan statues, large trees, moonlight light sources; set far off the floor (`max`: median 10.4 m) | never culled by its size: the builder sets each LOD Group's last LOD to a transition of 0, and the group still picks its LODs. The mapping is our own reasoning, not verified: nothing else in our build drops a piece by distance | `ZoneTileBuilder` |
| `upper` | `TileUpperDoodad.ot`: `Positioned { object_size = 1, blocking = false }` with no `static`, and `client_only = true`; `_ExtendDistance` adds 5 tiles' activation | 852 placements (263 + 589): thick walls' and cliffs' upper parts, hanging props, island canopies; a median 2.5 m off the tile's floor | drawn only: its object's hulls never join the layout (no walk, no projectile), as nothing client-only can block; 6 of PoE2's 168 upper objects carry a hull anyway, so the hull is ignored, not absent. The builder treats it as a doodad | `ZoneGenerator.Dress` |

- **A flipped piece**: its local x is scaled by -1 before its turn, on its own renderer; it draws, casts,
  fades and picks its LODs as its unflipped self mirrored, on every tier (`constraints.md` C16). Its hulls
  are reflected by the layout, not by the scale.
- **Why `static` decides a hull** (our own reasoning, not verified): `DoodadNoBlocking.ot` differs from `Doodad.ot` only by lacking `static =
  true` (both say `blocking = false`), and 1,748 of its 3,940 objects carry a walk hull. Our format has no
  `DoodadNoBlocking`: a piece that must not block has no hull in its object.
- **The fades.** Upper pieces are the tall masses O1 is for: the ones that can stand on a camera
  side go on kit-template materials with the occluder float on (`occlusion.md` O1), and the layout's
  "Fades / reveals" column lists them. Nothing to apply at run time: the fade is a material's (C1, C11).
- **Tiers.** No type changes by tier: PoE2 shows no density setting.
- **Not types.** `AllowWaving` and `AllowOnBlocking` are ground scatter's options (`.dlp`), and `no_wobble`
  (`DoodadNoWobble`) switches off a bone `WobblePoint` in the client: ground scatter and its wind and
  push are built (`scatter.md` §6b).
- **Lights.** A piece's own light is not dressing: lights come from sockets (`lights.md`).
- *Check:* `NoOverlapCasesTests` (three cases: one cell apart from two sources, one stands and the seed picks it; two cells apart, both; a room's and a tile's on one spot, both) and `ObjectsTests.TheFlushShufflesEachGroupWithAThrownAwayDrawAndAnchorsThreeByThree` (Core.Tests, `Terrain/Generation/Objects/`); the distant rule has no check of its own. Evidence,
  counts and scripts: `Docs/Studio/tech/dressing_types_runtime.md`.

## What is built

| Tool | Rules | State |
|---|---|---|
| Profiling harness, capture build, compare script | `profiling.md` | **built** |
| Ground pass (splat and route mask writer, post-generation) | `ground.md` | **built**: `GroundPassWriter` |
| Texture2DArray builder, material template builder | SH2, SH5 | **built**: `GroundLayerSetBuilder`, `GroundMaterials` |
| Import validators, tile-prefab validator, variant police | T1–T3, T5 | **built**: `EnvironmentValidation`, `PieceValidator`, `TextureImportRules`, `ShaderVariantPolice` |
| Dressing placement builder | T8 | **built**: `DressingBuilder`, `Game.Core.DressingPlan`, `DressingTiers` |
| Game-camera overlay | T7 | not built (captures stand the camera from a script instead) |
| Derived-piece checks | T9 | **planned** |

## Built: validators and the dressing builder

### Validators (T1–T3, T5)

Code: `Assets/Game/Editor/Validation/` (`PieceClass`, `PieceValidator`, `EnvironmentValidation`, `TextureImportRules`,
`ShaderVariantPolice`). Tests: `Assets/Tests/EditorTools.Tests/PieceValidatorTests.cs` (19: a compliant piece passes; an
over-budget one fails with the number; each rule catches its own breach; the light labels).

**Where pieces live.** A zone's pieces go under `Assets/Game/Art/Zones/<Zone>/` (models, textures, prefabs). The
import rules act there only; the validators run on any folder.

**How a piece declares itself** (asset labels on the prefab, set in the Inspector's label menu or by the builder):
- `arpg-class-<id>`: `clutter`, `smallprop`, `mediumprop`, `largeprop`, `hero`, `wallcell`, `edgetile`,
  `edgetilefoliage`, `setpiece`, `foliage`, `crop`, `tree`, `decal`, `shadowproxy` (the environment-art skill's class
  table, one row each in `PieceClass.All`);
- `arpg-collision-tall | low | none` (a collider top at or over 1.2 m is tall: the greybox's rule);
- `arpg-light` on a piece that carries a flame: it fails without a `LightSocket_*` child;
- `arpg-unlit` on a piece whose name holds a light word (Brazier, Lantern, Candle, Torch, Lamp) but which burns nothing,
  as the culverts' crew candles: it fails **with** a `LightSocket_*` child, since the socket spawner would
  light it. A light word with neither label and no socket only warns, naming both labels: whether a piece gives light
  is its own data, never its name, as in PoE2, where `metadata/mapdevices/ritualmapdevice/attachments/ritualcandles_01.ao`
  is a fixed mesh and nothing else, and a flame comes from an effect pack beside it
  (`metadata/effects/environment/act1_four/g1_8/goldroomdoor/epk/candle_flames.epk`; an extract of the client). Both
  labels on one piece fail.

**Run it:** select the zone folder, ARPG > Validate > Environment. It writes one line per prefab to
`<zone docs>/20_env/validation/validators.txt` (the zone's docs folder matched by name without spaces), or to
`Docs/Studio/tech/validation/<Zone>_validators.txt` for a folder with no zone docs. From code:
`Game.EditorTools.EnvironmentValidation.ValidateFolder("<folder>", "<report path>")`; in batch, `Unity -batchmode -quit
-executeMethod Game.EditorTools.EnvironmentValidation.ValidateFromCommandLine -arpgValidateFolder <folder>
-arpgValidateReport <path>`, which exits 1 when any piece fails (about 70 s with a warm Library, 0.2 s of it the 72
culverts pieces).

**A report line** reads `PASS|FAIL  <piece>  [<class>]  tris <LOD0>[/<LOD1>]; axis <share>; slivers <share>; <density>
px/m[; light: …]`, then `| FAIL: …` and `| warn: …` when there are any. The light field
shows a piece's light label, so a reader of the report alone can tell why a
light-word piece passes: `light: lit, <N> socket(s)` for an `arpg-light` piece (its `LightSocket_*` children),
`light: unlit` for an `arpg-unlit` one (with its sockets only when it wrongly has some), `light: lit and unlit, …`
for a piece with both, and no field for a piece with neither label. The culverts' four `wc_candle_stub_*` read
`light: unlit` (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/validation/validators.txt`, 20 Nov 2026).

**What fails** (and so fails R7 of `technical-check.md`) and what only warns:

| Check | Rule | Fails when |
|---|---|---|
| Class | ArtStandards §2 EA14 (the environment-art skill's class table) | no `arpg-class-*` label |
| Triangles | EA14, per class | LOD0 over the class line (shadow-only renderers not counted) |
| LOD1 | EA15; quality-tiers.md (Max LOD 1 on Low) | LOD0 over 2,000 triangles with no LOD1, or LOD1 over 60% of LOD0 (our own figure, not verified, from the environment-art skill's "about 50%") |
| LOD Group | quality-tiers.md Q7 | a LOD Group with a single LOD: Unity draws nothing of it under Low's max LOD level of 1 (measured 11 Nov 2026). A piece that needs no LOD1 has no LOD Group |
| Size | EA14, classes by size | largest extent outside the class's range ±20% (catches a wrong import scale) |
| Form | EA13 | props and organic: > 15% of the area within 2° of a world axis; props: > 5% slivers over 8:1; stonework: > 70% axis-aligned |
| Ground faces | EA10 | placed architecture (wall cell, edge tiles, set piece) with > 0.01 m² of downward faces at the ground |
| Shadows | EA15, C13 | clutter, crops and decals that cast; shadow proxies that draw |
| Collision | ArtStandards §1 classes | no collision label; a collider on a no-collision class; a declared class its collider top contradicts |
| Materials | SH2 | a material that isn't a Material Variant of one of `PieceValidator.Templates` |
| Textures (the piece's own, under its zone) | T2 (the environment-art skill's texture packing) | over the class's size; Read/Write on; no mips; no house suffix; suffix's colour space or format wrong; not in its folder's mip limit group (Q8) |
| Drawer | C1–C3, C9 | an Animator above meshes; `OnBecameVisible`/`Invisible`/`OnWillRenderObject` on a script; a probe proxy volume; non-default sorting; an opaque custom shader without DepthOnly and DepthNormals passes |
| Other | T2 | no UV0, a negative scale, an `arpg-light` piece without a `LightSocket_*` child, an `arpg-unlit` piece with one, both labels on one piece |
| Light word | T2 | **warning only**: a light word in the name with no light label and no socket |
| Texel density | EA14 | **warning only** (the densities are proposals; kit templates tile, so the number is mesh UVs × the largest texture × tiling) |

Meshes imported without Read/Write are still read by the validator in the editor (checked in 6000.6.5f1). The
validator never edits a piece.

**Import rules** (`TextureImportRules`, an `AssetPostprocessor`, version 1): `_A` BC7 sRGB, `_B` BC7 linear, `_N` normal
map BC5, `_M` BC7 linear, on Standalone; mips on, Read/Write off; and the mip limit group its folder gives it
(`TextureMipGroups`: a `Ground` folder is `Ground`, a `Decals` folder `Decal`, anything else under the zone `Kit`;
`quality-tiers.md` Q8). Adding or bumping it re-imports **every texture in the project once** (measured: about ten
minutes, 26 Oct 2026); bump the version only when a rule changes for textures that already exist (the mip limit group
went in with no bump: no zone texture existed yet).

**Variant police** (`ShaderVariantPolice`): every player build logs each project shader pass's fragment variants to
`Logs/ShaderVariants.txt`, marks one over 32 as a warning and fails the build when one is over 128 (`budgets.md` §2: the thresholds are based on the one renderer, a Lit Shader Graph's ForwardLit 32, VFX Graph lit outputs 128). It strips nothing: with one asset and renderer no tier is left to strip, and a combination no recipe lists leaves on the next full Build Combinations.

**Measured** (the development desktop, editor): 491 existing prefabs validated in 2.4 s (the target is under a minute
for a zone kit). The test kit (`Assets/Game/Art/Zones/TechTest/`, ARPG > Tech Art > Build Test Dressing Kit): 5 of 6
pass; the sixth, `Failing/TT_Fail_DenseRock`, fails as meant: `LOD0 3,480 tris > 400 (clutter); no LOD1`
(`Docs/Studio/tech/validation/TechTest_validators.txt`). The validator also caught the test lantern's first post, a
stretched sphere: 69% slivers (rebuilt as a prism, 0%).

### The dressing builder (T8)

Code: `Assets/Game/Editor/Dressing/DressingBuilder.cs`; the shared rules in `Game.Core.DressingPlan` (order, tiers; tested
in `Core.Tests/DressingPlanTests`); the runtime switch `Game.Presentation.DressingTiers`.

**Use:** `DressingBuilder.DressOpenScene("<placements_<seed>.json>", "Assets/Game/Art/Zones/<Zone>")` on an open scene,
or `Dress(parent, Load(path), PrefabsIn(folder), floorMask, pool)` from a builder. It:
- matches each placement's `piece` to a prefab of that name under the folder (two prefabs with one name is an error);
- drops it onto the floor layer (layer 6 only, so nothing lands on a wall top), turns it by `rot` (clockwise from
  above) and scales it;
- strips colliders from `walk_over` pieces;
- lights every `LightSocket_<Flame|Candle|Glow>` through the scene's `EmissiveLightPool` (a `PooledLight` per socket;
  colours and ranges are look values, not set here);
- puts fillers into `DressingTiers` (on the `Dressing` root): Low shows `all` + `med`, Medium adds the half of `high`
  that `DressingPlan.Keeps` picks by position, High shows everything; it switches when the quality preset changes;
- **re-dresses in place**: a piece standing under the same name from the same prefab is kept and moved, missing ones
  are made, extra ones removed. Unity gives every new object a new file id, so only an in-place re-run can leave the
  saved scene unchanged (Engineering §7).

**Placements outside the floor** keep y = 0 and are counted ("no floor under"). On a greybox,
whose blockers fill whole 7.5 m edge cells, about 130 of ~600 placements per seed land on blocker cells (heroes
pushed against the wall by their radius, fillers in the edge band); on a real kit with thin walls they land on floor.

**Measured** (seeds 0 and 1 of the Culverts round 2, test clusters `Docs/Studio/tech/examples/dressing/`): see
`Docs/Studio/tech/perf_report_2026-10-26_showcase.md`.
