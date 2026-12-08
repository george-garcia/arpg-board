# Metrics: the camera worksheet, texel density, the module grid and the budgets

Everything here comes from the game's own numbers (the camera's code, the min spec) and from PoE2's Act 1 files as
measured (`Docs/Studio/research/environment-art/H_art_files.md`): first from the earlier extract of build 0.5.5.8,
then again from the client at build 0.5.5.10 (that note's §11). PoE2's numbers and rules may be copied; no mesh,
texture or material of theirs ever is (`Docs/Reference/PoE2Sources.md`, "The order and the copying rule"). Re-run
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/camera_worksheet.py` (to be moved into the game
repo's Tools/) whenever the camera changes; every number in §1–§2 moves with it.

## 1. The camera worksheet

Computed by the worksheet script from the values in the camera's code
(`Assets/Game/Presentation/Camera/IsometricCamera.cs`, set in `Assets/Game/Editor/Build/SceneBuilder.Build.cs`).

The play camera is PoE2's, which is the game's director's decision (the level-design skill's `camera.md` §1 holds
the derivation, and its `camera_frame.py` script the formulas): yaw 45°, pitch 48.717°, 20.1 m from a look-at point
1 m above the feet, 1.39 m lead-in, 30° vertical FOV (`IsometricCamera`'s `PlayPitch`, `PlayDistance` and
`PlayLeadIn`). It sits **16.10 m above and 14.65 m behind (south-west of) the feet**; the feet are 53% up the screen.

**Min spec** (the game's director's decision): a GTX 1060 on the Low bundle, 1080p output, 60 fps. The worksheet's
min-spec column is the internal image the min spec was set at: 0.75 render scale with FSR1, an 810p image. The Low
bundle now draws at 1 / 1.7 a side with FSR 3 (the technical-art skill's `quality-tiers.md` §1); the worksheet and
every "at min spec" figure in this file are still the 810p ones and have not been worked out again at that size.

| Screen row | Ground from feet | px/m across, along: min spec (810p) | 1080p | 1440p | 4K | Floor hidden per m of camera-side wall height |
|---|---|---|---|---|---|---|
| bottom edge | −6.7 m | 87, 81 | 116, 108 | 155, 144 | 232, 216 | 0.49 m |
| player's feet | 0 | **69, 51** | **93, 68** | 123, 91 | 185, 137 | 0.91 m |
| screen centre | −0.5 m | 71, 53 | 94, 71 | 125, 94 | 188, 141 | 0.88 m |
| top edge | +9.5 m | 54, 31 | 72, 41 | 96, 55 | 144, 83 | 1.50 m |

- **One pixel at the feet** covers 1.4 cm at min spec, 1.1 cm at 1080p, 0.8 cm at 1440p; at the top edge 1.9 / 1.4 /
  1.0 cm. **2 px = 2.9 cm at min spec, 2.2 cm at 1080p** at the feet. **8 px = 11.5 cm at min spec, 8.6 cm at 1080p.**
- **The 1.8 m figure** is about 84 px tall at min spec, 112 px at 1080p, 150 px at 1440p (11.1% of the screen's height).
- **Screen area per m² by facing** at the player: top 0.740, south- or west-facing wall 0.476, south-west-facing 0.673,
  north- or east-facing 0. **Tops get the most screen area, about 1.5× a south- or west-facing wall face and 1.1× a
  south-west-facing one**; N and E faces are never seen.
- **Occlusion:** a camera-side object h metres tall hides about 0.91·h metres of floor behind it at the player and
  1.50·h near the top edge (`dressing.md` E2, E5; the level-design skill's k = 1.10 in its `camera.md` §3 is the same
  figure, 1 / 0.91).

**What the lower camera changed** (our own reading of the two worksheets): against the camera before 17 Nov 2026 the
ground draws about 10% fewer pixels per metre at the feet (93 against 102 at 1080p), so every detail threshold in §2
grows by about a tenth; walls show more of their faces (a south- or west-facing face 0.476 against 0.391 of its area)
and tops less (0.740 against 0.833); a camera-side object hides more floor at the player (0.91·h against 0.66·h) and
about the same near the top edge.

**One screen on the ground**, at the play camera: the frame covers the ground from **6.7 m behind the feet to 9.5 m
ahead** (16.2 m deep), **16.5 m across at the bottom edge and 26.7 m at the top**, at 16:9. Two placements are on one
screen when some position of the player puts both in that frame: the frame minus itself, a ten-sided polygon reaching
about 16 m up- or down-screen and 27 m across. The frame is the dressing report's "one screen", where it counts each
layer's placements and most copies of one build (`dressing.md` S8, S13; `dress_seed.py`'s `screen_footprint` and
`per_screen`, in the same scripts folder; its test checks the numbers against level design's `camera_frame.py`).
Nothing keeps a build off a second spot on one screen: props are picked by weight alone, as PoE2's are. That is the
game's director's decision; there is no "never twice on one screen" rule.

**The camera before 17 Nov 2026** is the record: yaw 45°, pitch 57°, 11.5 m from the raised look-at, 0.8 m lead-in, 45°
vertical FOV, 10.645 m above and 7.063 m behind the feet (102 px/m at the feet at 1080p, 77 at min spec; the figure
76 px tall at min spec). Judged images, recipe tests and the environment art test's captures taken at it stay as they
are; re-shoot only what a new round of judging needs.

*Earlier figures differ, and these replace them:* the first research worksheet
(`Docs/Studio/research/environment-art/E_iso_craft_and_production.md`) used 113 px/m at 1080p and ≈0.9 cm per pixel
at the camera before 17 Nov 2026, where the code gave 102 px/m and 1.0 cm. Use this table.

## 2. The detail threshold

Our own reasoning from §1 and the min spec.

**Detail rules are set at the min spec's 810p internal image**, checked at 1080p output:
- **A modelled bevel must be at least 2 px wide at min spec: a face width of ≥ 2.9 cm** on architecture near the
  player (2.2 cm at 1080p; 2.5 cm at the camera before 17 Nov 2026). Narrower bevels are baked into the normal map.
  PoE2's stonework bevels measure 2.3–3.0 cm and its prop bevels 1.2–2 cm in the extract of 0.5.5.8
  (`H_art_files.md` §3.4), and 2.3 cm (2.1–2.8) and 1.65 cm (1.3–2.1) in the client at build 0.5.5.10 (its §11), at
  this same camera. So PoE2's stonework sits between the 2 px of 1080p and of min spec, and it bakes the rest. K12's
  2–3 cm stands (`Docs/ArtStandards.md` §2 EA13); near the player, model stonework bevels toward 3 cm. See `kit.md`
  K12.
- **Anything under about 8 px (≈11.5 cm at min spec, ≈8.6 cm at 1080p) that doesn't change the outline is baked**
  (normal map, decal or texture), not modelled. See K12. The kit generator's `DETAIL_MIN_M` (`kit/parts.py` in the
  scripts folder) and the conform step's sliver and island limits (`kit/conform_step.py`) take these numbers.
- **Clutter and decals** smaller than about 4 px (≈6 cm) at min spec read only as texture: build them into the floor's
  story layer (`dressing.md` S5), not as single props.

## 3. Texel density

PoE2's column is measured from its Act 1 files (the extract of 0.5.5.8); the proposals are our own.

| Surface | PoE2 Act 1 measured, colour / normal (px/m) | Proposal |
|---|---|---|
| Props (unique bakes mostly) | 280 (200–434) / 312 (226–443) | **256 px/m**, at most 450 on hero pieces |
| Outdoor tile art (trees, roots, rock) | 219 (128–331) / 256 (180–380) | **220–256** |
| Foliage cards | 251–255 | **200–256** |
| Tiling stonework (crypt, mausoleum) | **117 (107–179) / 233 (208–252)** | **128 colour / 256 normal**: the normal map gets the resolution |
| Ground | no UVs; world-projected; repeat not in the files | one 1024² repeat per 2.5–3.75 m (410–273 px/m), set per material together with technical art |

**In the client at build 0.5.5.10** (`H_art_files.md` §11): props 347 (240–447) / 350 (269–448); outdoor tile art
290 (126–418) / 299 (174–419); tiling stonework 126 (116–143) / 248 (226–259), the same split; foliage cards about
twice the extract's, 574 (259–775) on doodads and 586 (467–845) in tiles. The proposals stand: they are set by our
camera (below), 256 px/m on props sits inside the client's p25–p75, and the cards' 200–256 already oversamples min
spec 2.9–3.7×. What the client's denser cards would cost is texture memory, which is on technical art's budget sheet
(§5).

At 1080p the player area draws 93 screen px per metre, 69 at min spec, so **256 px/m oversamples 2.8–3.7×**: the
first mip is what draws at min spec, and 256 px/m stays sharp up to 1440p at the bottom of the screen. Don't author
above 450 px/m except for hero surfaces seen at the bottom edge.

**Texture sizes** (measured in the extract; `H_art_files.md` §5.1): 1024² and 512² dominate everywhere; 2048² on four
materials only (one crypt wall, three architecture props); the normal map is larger than the colour map in a quarter
of materials. **Use 1024 for most pieces, 512 colour + 1024 normal for tiling stonework and small props, 2048 only for
a hero surface, and only where technical art agrees** (texture memory is its budget).

## 4. The module grid

Measured from PoE2's files (`H_art_files.md` §4); the module is the game's rule (`Docs/ArtStandards.md` §2 EA8).

- **Module: 2.5 m, the PoE2 tile; the standard piece is 3 x 3 tiles (7.5 m), 1 x 1 the second grain** (`kit.md` K1;
  `Docs/Reference/PoE2/zone-generation.md` §5). Every one of the 162 Act 1 tile templates in the extract is a whole
  number of 2.5 m cells (1x1 ×98, 3x3 ×46, 6x6 ×9, 2x2 ×7, 3x6 ×6, 2x4 ×2, 3x4 ×1, 14x14 ×1), and so are all 491 the
  client holds in the same sets at build 0.5.5.10 (1x1 ×244, 3x3 ×131, 2x2 ×51, 3x6 ×12, 1x2 ×11, 4x4 ×9, the rest up
  to 14x25; `H_art_files.md` §11).
- **No 1.25 m or 3.75 m filler pieces** exist in PoE2's Act 1 (the early research had proposed them; the files say
  no). Runs are whole cells: 2.5, 5, 7.5, 15 m.
- **1.25 m is the half-cell**: the edge-lane offset (lanes cross a tile border at 1.25, 3.75 and 6.25 m, the cell
  centres), pivots at cell centres, and the **height step** (ledges, impassable walls and stair rises of 1.25 m).
- **Each cell's art is its own mesh, cut at the cell border**, so cells can be swapped (every 1x1 wall cell's box is
  exactly 2.50 × 2.50 m; outdoor cells overhang where trees and rocks lean out).
- Stone blocks inside a dungeon wall are 0.5–1 m; props ignore the grid (coffins 2.14 m, huts 5.4–6.1 m) unless they
  are a kit (PoE2's ruin wall: straight 5.0 m, L 5.7 × 5.4 m, X 5.0 × 5.0 m).

## 5. Budgets per asset class (LOD0)

PoE2's column is measured from the extract of 0.5.5.8; "our budget" is our own proposal for the min spec, to re-base
after the first zone is profiled on a GTX 1060 (`performance.md` P5). The budget sheet is technical art's (the
technical-art skill's `budgets.md`); where it sets a number, its number wins and this table follows.
`Docs/ArtStandards.md` §2 EA14 gives examples from this table; the full table is here.

| Class | PoE2 Act 1, tris p50 (p25–p75) | **Our budget** | Textures | Texel density | Shadows |
|---|---|---|---|---|---|
| Floor clutter / debris piece < 0.5 m | 300 (143–421); scatter rocks 50–300 | **150–400** | shared 512–1024 atlas | 250–300 | none |
| Small prop 0.5–1.5 m | 1,640 (408–2,880) | **400–2,000** | 512–1024, often shared | 250–300 | on, none under 1 m (`performance.md` P2), both bundles |
| Medium prop 1.5–3 m (cart, coffin, statue) | 2,730 (323–5,640) | **1,500–5,000** | 1024 shared across 3–6 variants | 250–300 | on |
| Large prop 3–6 m (ruined hut, big statue) | 3,930 (2,290–16,000) | **3,000–12,000** | 1024 × 1–3 materials | 200–280 | on |
| Hero / landmark piece (shrine, intact hut) | 35,000–56,000 | **≤ 20,000** until profiled | 1024–2048 | ≤ 450 | on |
| Dungeon wall cell, 2.5 m (stonework) | 4,000–4,600 (2,800–6,600) | **2,500–5,000 per cell** | tiling 512 colour + 1024 normal | 128 / 256 | on |
| Outdoor edge piece, 3 x 3 tiles (7.5 m), no foliage cards | 23,000 (20,800–25,600) | **15,000–25,000** | 512–1024 | 200–250 | on |
| Outdoor edge piece, 3 x 3 tiles (7.5 m), with foliage cards | 51,000 (36,000–56,000), 25% cards | **25,000–45,000** | + card atlas 512–1024 | 220–280 | cards by their layer's material, both bundles |
| Set piece 15 m (6x6) | 97,000–208,000 | **≤ 100,000** | | | |
| Ground per 2.5 m cell | 4–54, no UVs | **≤ 60**, more only where vertex-colour blending needs vertices | 1024² colour+height, 1024² normal | per material | — |
| Foliage clump (cards) | 137 (45–271) | **50–300** | 512–1024 card atlas | 180–250 | its layer's material or `ShadowDLP`, both bundles |
| Walk-through crop / reed clump | — | **100–400** | atlas | — | its layer's material, both bundles |
| Tree, standalone | 2,200–6,200 (trees mostly live in tiles) | **2,000–6,000** + cards | 1024 bark + card atlas | 220 | on |
| Decal | — | **2–12** (quad or URP projector) | family atlas 512–2048 | — | — |
| Shadow-only proxy | 6% of tile triangles | **allowed, low poly** | none | — | casts only |

**In the client at build 0.5.5.10** (the same sets read from the client; `H_art_files.md` §11). Props by size: under
0.5 m 158 (100–245), 0.5–1.5 m 508 (180–1,357), 1.5–3 m 1,966 (586–4,242), 3–6 m 3,031 (1,830–7,070), over 1,088
doodads where the extract held 228; dungeon wall cells 3,540–4,220 (mausoleum 4,216, 3,276–5,046); old-forest 3x3
edges 35,670 (32,282–41,565); the Grim Tangle's 3x3 edges 149,810 (104,506–181,731), built without cards; foliage
clumps 316 (116–714). Every prop median sits inside our budgets; the Grim Tangle the 23,000 row came from is not in the
client, whose is six times heavier. The budgets stay proposals to re-base on the profiled zone (P5), with technical
art's sheet winning where it sets a number.

**Density by kind** (measured in the extract; `H_art_files.md` §3): triangles go into organic silhouettes (props
1,600–2,400 tris/m² on small organic pieces), not into flat stonework (20–90 tris/m² on dungeon walls). Median edge
8.6 cm on stonework (bevel strips), 3–8 cm on props.

**Per screen** (the proposals of technical art's research,
`Docs/Studio/research/technical-art/D_performance_budgets.md`, for the Low bundle): main-view environment
≤ 0.8–1.0 M triangles; about 4 tiles' worth survive culling, so **a 3 x 3-tile piece (7.5 m) with its dressing should
stay at or under about 40–60k triangles**, and on min spec aim for about 23k plus dressing (the extract's Grim Tangle;
the client's is far heavier, above). Batches ≤ 1,200 (all passes), SetPass ≤ 150 main + 50 shadow, shadow casters
≤ 300 on the Low bundle; zone texture set ≤ 400 MB with the top mip dropped. The rules that go with them are in
`performance.md`; the counters the technical check is read against are in the technical-art skill's `budgets.md` §2,
and where a line there differs from a proposal here (its shadow-caster line does), that line is the one to meet.

**These replace the numbers of the earlier survey** (22 Oct 2026): it read no PoE2 `.fmt` file (a parser bug),
measured only corner cells and used a scale 8% short; its prop numbers are PoE1-era props, which carry a half to a
quarter of PoE2's triangles at the same size (`H_art_files.md` §2.2, §8). A budget number that disagrees with this
table and traces back to that survey is wrong.

## 6. Scale

**100 PoE units = 1 m** for art (measured in the extract, `H_art_files.md` §2.3: stair risers 20.8 cm, a coffin
2.14 m, human NPCs ≈ 1.85 m), not the 108.7 gameplay radius metre. Use only when reading PoE2 numbers; our own scale
is metres in Blender and Unity.
