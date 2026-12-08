# How a zone's environment art is made: inputs, the order of work, what the finished work consists of

GGG's and Blizzard's own pipelines first, then the inputs, the stages of the work in order, pieces the game's director
has passed himself, where each form source sits in the order, and scope. Rule ids (Z1, L4, M16, K11, S8 and so on) are
defined in the reference files named in `SKILL.md`'s table.

## 1. The pipelines this copies

Diablo IV's level art moves through four named phases (Mahreen Fatima, GDC 2024, and the talk's slides):
**blockout** (validate big shapes and beats, playtest); **presentable** (replace placeholders, list the needs not yet
met, lock the terrain palette, treat roads and road-to-wilderness transitions, decals); **shippable** (final terrain
and biome pass, transitions between spaces, navmesh and performance checks); **polish** (playtest, then named feedback
items with before and after captures). GGG's environment artist blocks out grey tiles first so level designers can
build, gathers reference and concept, then replaces the grey art over weeks while layouts keep changing (Blake, 2017).
The stages below map both onto our zones. The stage names are Blizzard's.

| Stage | When | Ends with | Rules |
|---|---|---|---|
| 0. Kickoff | the zone's brief exists | zone logic, hook, the story questions answered | Z1–Z5 |
| 1. Grey kit and look development | while the layout is still being made | the grey kit, the material set board, concept sheets, palette and value strip, a plan for the showcase | L1–L8, M1–M2, K1–K2 |
| 2. Presentable | once the layout is settled | the material set locked, transitions blocked, a first decal pass, the target image locked | M3–M8, K3–K8, S1–S3 |
| 3. Shippable | once the showcase reads | every piece built and validated, seams and joins done, dressing seeded on every greybox seed | K9–K14, S4–S8, D1–D6, F, W, E, P |
| 4. Polish | an independent judge scores 8 or more | before and after pairs, validators and a profile, the technical check | A1–A11, P |

Look development overlaps the layout work and never changes the layout.

## 2. Inputs

- **The zone's brief** (`Docs/Act 1 scenes/<zone>/00_brief.md`), written by the game's director: the zone's **only**
  source of story (what happened, who built it, its people and threads, its look). No act or world file answers for a
  zone, and one zone's brief never answers for another. What the brief doesn't answer is the director's to answer
  (Z5). Concept art or reference images the brief links are a mood board only; the layout decides.
- **Level design's layout**: the level spec, the tileset spec, the asset list, the zone's terrain folder (the zone in
  PoE2's formats: the master, graphs, room set and rooms; `kit.md` K21) and the greybox captures. A seed's layout is
  the generator's, read from the terrain runner's dump (`terrain lay --dump`, `tilemap_<seed>.json`). Look development
  may start from a draft layout; everything after it starts from the settled one.
- **Lighting's side**, where it exists: its targets (the sources the layout should allow, and how many socketed props a
  screen may hold), the zone's table of light kinds in the lighting spec, and the lighting skill's rules where they
  meet the art: RG5 (socket kinds), RG12 (the review rig), its `atmosphere.md` (the zone's fog; mist stays under
  gameplay) and its hard check LH4 (`boundaries.md` §2).
- **Technical art's systems**: its graphs and the material model (the technical-art skill's `material-model.md`; the
  rendering design, `Docs/Studio/tech/rendering_design.md` and its parts), the templates no graph replaces yet, the
  validators, the budget sheet and the two display bundles, Low and Default (its `quality-tiers.md`).
- **Starting material**: the Megascans index (`Tools/assets/megascans.py search`, all 22,619 listings, offline), with
  picks fetched on demand through a signed-in Fab account. Library assets, scans and generated meshes are starting
  material, never placed as they come (`Docs/Assets.md` §1a and §2a; the method,
  `Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2). How, and at which tier: `kit.md` K17. What each
  piece's shape comes from and the conform step every piece goes through: `form-sources.md`.
- **Pieces the director has passed himself** (§5 below; `kit.md` K18).
- **The game's rules**: `Docs/ArtStandards.md` (§1 maps, §2 environment art, EA1–EA29), `Docs/Engineering.md` §5
  (performance) and §7 (files and folders), `Docs/Assets.md`. Point at them; never copy them into a zone's documents.
- **Reference**: `Docs/Studio/research/environment-art/` (tracks A–E, `F_video_notes.md`, `G_env_inventory.md`,
  `H_art_files.md`, `I_exilecon_2026_x3.md`, `K_poe2_dressing_files.md`, `L_poe2_corner_masks.md`, the frames), the
  environment-art part of `Docs/Studio/research/technical-art/E_exilecon_2026_x6.md` (ExileCon 2026's engine talk) and
  the director's screenshots.
- **PoE2's sources, in the order `Docs/Reference/PoE2Sources.md` gives**: work down it for a PoE2 number, rule or
  format, and name the file and the build that answered. The census (`Docs/Reference/PoE2/`) is the index of what the
  client holds. The earlier extract is the record of build 0.5.5.8 and no longer a source, and its `art/` mostly isn't
  PoE2's: an art file is read from the installed client (`sources.md`). What a set of files measures may be copied as
  numbers and rules (triangle counts, texel densities, module sizes, variant counts, material layering, naming and
  tags). No mesh, texture, decal or material file of PoE2's is ever copied, traced or given to the image model.

**Not an input: the game's older maps and kits.** This craft's rules replaced every earlier art rule, so the older
placeholder maps, their kits and build lists, their scenes and materials, and art bibles written before these rules
teach nothing. When a test compares against an old map, open the old map only after the new work is done.

## 3. The order of work

### Stage 0. Kickoff (before any image)

1. Read the zone's brief, any concept art or reference it links (a mood board only: the layout decides, as GGG's Blake
   says of concept), and level design's current layout, draft or settled.
2. **Write the zone logic** in the art bible §1–§3 (`templates/art_bible.md`): what happened, culture and
   technology, internal rules, decay and its causes, the one hook (Z1–Z4).
3. **Put every story question the brief doesn't answer to the director** (Z5), in plain prose, grouped, with options
   where there are any. The story layer is chosen only once they are answered; each answer is recorded in the art
   bible §1.
4. Pick the reference zone or zones (`reference-zones.md`) and say what is copied.

### Stage 1. Grey kit and look development

1. **Grey kit with real dimensions** (K1–K2, H3): from level design's asset list, block every family on the 2.5 m
   module grid with its sockets, heights (camera side and far side) and states as grey boxes in Blender, with a
   one-page dimension sheet, so the greybox can use real sizes. GGG does grey tiles first; its Vault of Kamasa was
   reskinned on the same walkable footprint.
2. **Reference** (L2): real photos for the hook, every kit family and every material, kept with source and licence;
   one real photo beside every generated image.
3. **Material set** (M1–M2): build the zone's named set from scans (the Megascans index first, fetched on demand at
   2K: K17; CC0 scans) and Blender node graphs, as recipes over technical art's graphs (`materials-ground.md` M17).
   Board it with `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/material_board.py` (to be moved into the game repo's Tools/) and
   `templates/material_set_board.md`.
4. **Mood images** over greybox captures (the image generation skill's `mood-over-greybox` recipe): two or three, to
   set light, palette and density, never the layout (L3).
5. **Concept sheets per kit family** drawn over a Blender blockout render (its `kit-concept-sheet` recipe; L4), then a
   kit breakdown sheet per family (`templates/kit_breakdown_sheet.md`) naming each part's **form source** (`kit.md`
   K11, `form-sources.md` FS1). The grid families go to the generator library, whose grey parts can stand in for the
   grey kit as soon as their tests pass (FS2). Search the Megascans index for the scan-class parts (rubble, masonry,
   rock, wood) and fetch the picks only when the piece is built (K17, FS4). A piece the director has passed brings its
   own concept (§5).
6. **Palette and value strip** (V1): measured from the board and the moods with `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/value_band.py`.
7. **Early notes**: anything a piece needs that the layout prevents. A change to the layout is level design's
   decision (`boundaries.md` §1).

### Stage 2. Presentable (once the layout is settled)

1. Lock the material set. Author the ground types (M3–M5, M16: the zone's ground rules, laid per corner), paint where
   each lies on the tiles' and rooms' corners in the dressing file (M16), and make the route wear and wet mask (M4).
2. Build first versions of every family's whole state and its transitions (K3, K8); block the theme layers (K7).
3. First dressing pass on two greybox seeds, under lighting's review rig: floors and walls, then large props (steps 1
   and 2 of S1's order). The rig is lighting's (the lighting skill's RG12). A scene that lacks it is missing an input;
   this craft never lights the scene itself.
4. First decal pass (D4: in Diablo IV's phases, decals belong to presentable).
5. **Lock the target image** (L6; the image generation skill's `target-image` recipe) over a dressed capture. The
   target image is the director's call: show it before work that costs many hours.
6. **In-engine showcase** (L7): one Unity scene with the kit and the material set under lighting's review rig,
   captured from the game camera, each capture naming the rig. Mass production starts only after it reads.
7. Score the work on the rubric (`review.md` §1).

### Stage 3. Shippable

1. Build every piece and state in the kit list from its form source and through the conform step (K11;
   `form-sources.md` FS1–FS6; §6 below), to its budget class (`metrics.md` §5), with one LOD and one dressing density
   on both display bundles (P4). A piece the director has passed starts from its chosen conform (K18).
2. Run technical art's validators on every piece; fix every failure (P1).
3. Dress in the order of S1: medium props, small props and clutter, decals, then a second pass. The zone's files are
   PoE2's kinds in the zone's environment terrain folder (`<zone>/20_env/terrain/`; `kit.md` K21; `dressing.md` S12):
   the rooms' `.armobj`, the tiles' `.tmd`, the `.ddt`, `.dct` and `.clt`, the objects and their sets, written by the
   zone's builder in Core and held to it by its Core test, which lays the zone on many seeds. The generator places
   them (S2). Each seed's dump (`terrain make-dressing <zone> --lay`) passes
   `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/dress_seed.py --terrain`: the spec (every family's builds inside its class's count, the broken states within
   25% of each set's weight: S8, A11) and every generation's checks.
4. Joins and seams: tile to tile, tileset to tileset, prop to floor (M3, K8; the focus of Diablo IV's shippable
   phase).
5. Foliage and water (F and W rules). Light sockets on every light-carrying prop, named by the zone's kinds; the
   visible causes of lighting's markers (`boundaries.md` §2, `kit.md` K15); no mist sheets or shaft cards (K16).
6. **Captures**: every greybox seed re-shot dressed at level design's camera positions, with greyscale copies; the
   target beside the current frame; overviews; walking clips.
7. **Validation**: the Unity walk and occlusion check re-run on the dressed scene; the validators' report; a profile
   at min-spec settings (P5).
8. Run `templates/review_checklist.md`.

### Stage 4. Polish

1. An independent judge scores the captures on `review.md` §1; fix the top gaps; judge again.
2. A polish round is shown as before and after pairs from the game camera (Diablo IV's polish phase). A visual
   change is never called done without a fresh in-game capture.
3. The technical check of the zone (the technical-art skill's `technical-check.md`): fix anything it fails.
4. How dark the zone is, its target image and anything players will feel are the director's calls, judged on the
   dressed zone's captures.

## 4. What the finished work consists of

| Piece | Contents |
|---|---|
| Look development | The grey kit with real dimensions (made early); zone logic and hook; real-photo and generated reference; concept sheets per kit family and their breakdown sheets; palette and value strip; the material set board; the locked target image; the showcase recipe |
| The art bible (`templates/art_bible.md`) | Zone logic, hook, decay causes, palette and value band, material set, kit families and states, theme layers, transitions, story clusters, foliage set, density rules, camera-side treatment, departures from the rules, open questions, revision log |
| The kit list (`templates/kit.md`) | Every piece with family, variant, state, dimensions, module, footprint (traced to its row in level design's asset list), triangles, textures, material, collision class, shadows, LODs, validator result |
| The environment terrain folder (`<zone>/20_env/terrain/`) | The zone's dressing in PoE2's kinds (`kit.md` K21, `dressing.md` S12): its master fragment (`Doodads`, `Decals`, `Critters`), `doodads.ddt`, `decals.dct`, `critters.clt`, `rooms/*.armobj`, `tiles/*.tmd`, `objects/*.ao` and `*.ot`, and `families.json` (ours). Written by the zone's builder in Core, held to it by its Core test, joined into the zone's pack by the import |
| Dumps and reports | Each checked seed's dump (`tilemap_<seed>.json`) and `dress_seed.py`'s report on it |
| The assets | Blender sources, Unity prefabs and materials in the folders `Docs/Project.md` and `Docs/Content.md` define; records in `Docs/Assets.md` |
| Captures | Level design's greybox seeds re-shot dressed at the same camera positions, with greyscale copies; target beside current; before and after pairs; overviews; walking clips |
| Validation | The Unity walk and occlusion re-run on the dressed scene; walk overlays; the value-band CSV; technical art's validator report; a profile at min-spec settings |
| What the look needs from technical art | Each feature that doesn't exist yet, with its acceptance test (`boundaries.md` §3) |

**The work is good when:**
- every gameplay check still passes on every dressed seed (A1–A3);
- budgets are met at min-spec settings (A6) and every piece passes technical art's validators (A5);
- the technical check of the zone passes;
- an independent judge scores **8 or more** on `review.md` §1;
- nothing that breaks a written rule of level design's, lighting's or technical art's is left standing.

## 5. Pieces the director has passed himself

The director makes and passes single assets himself, one card per asset, seeded from the zone's brief and level
design's asset list (the asset workbench). The workbench tool is not in the game repository now; a passed piece's
folder is what remains of it, for example `Docs/Act 1 scenes/waterlogged culverts/20_env_test/workbench/supply_bundle/`.
Taking a piece on is `kit.md` K18; in short:

1. Take an asset only when it is finished on the director's side: an image-to-3D piece whose render he passed, or a
   generator, scan or rigging piece whose concept he passed. Never one still being made or waiting for his second
   look.
2. Work from its folder alone: `handoff.md`, then `asset.md`. The passed concept is the piece's concept: it stands in
   for the family's L4 sheet for this piece, and its breakdown sheet is drawn from it (K11). The chosen views are its
   image-to-3D inputs. The chosen conform is the piece as it stands, its numbers checked against `metrics.md` §5 and
   its `spec.json` against the card (pivot, fit, height; K18).
3. Keep the exported folder with the zone's environment files; never the raw GLB (`Docs/Assets.md` §2a).
4. Carry on by its route: the conformed piece into the kit, or the generator, or the scans (K17), then the conform
   step. Its kit list row gives Source as the workbench piece (`<zone>/<asset>`) and the chosen versions.
5. When a file made from it ships, its `ledger.md` row goes into `Docs/Assets.md` §5 (paths and licence checked) and
   its prompts are kept with it, as the image generation skill's ledger rules say.
6. A zone's list of assets to make comes from the brief and level design's asset list: when the kit list gains an
   asset from either, it joins that list.

## 6. Where each form source sits in the order

The modelling method (`form-sources.md`) by stage. Every source ends in the same conform step (FS6), and nothing from
a source is placed as it comes (`Docs/Assets.md` §1a).

| Stage | Generators (FS2) | Image-to-3D (FS3) | Scan intake (K17, FS4) | SDF (FS5) |
|---|---|---|---|---|
| 1. Grey kit and look development | Each grid family's generator written and tested from the breakdown sheet and level design's terrain files (its rooms' keys and edge types); its grey parts are the family's grey kit (H3) | One-off and organic pieces named on the breakdown sheet; their concepts made (or brought by a piece the director passed: K18); no mesh yet | Picks found in the index by shape and height and written beside the material set board and the breakdown sheet; nothing fetched | Joins and damage named on the breakdown sheet |
| 2. Presentable | Whole states and transitions as parameters (K3, K8); the first tiles built for the dressing pass | Input views by the image generation skill's recipe, then Meshy; the conform step, with the brief's part sizes; the piece beside its concept at the game camera | The surfaces of the material set fetched at 2K (M1); the first rubble and stone pieces fetched, recombined to their target silhouettes and conformed | The joins the first tiles need |
| 3. Shippable | Every state and variant; K12 detail baked; `problems` empty on every variant | Every remaining piece; misses in its conform report fixed or written in the kit list | Every scan-built piece, with its `Docs/Assets.md` §5 rows (§2a) | Damage that changes the silhouette, and nothing else |
| 4. Polish | Fixes as parameters, rebuilt everywhere at once | Pairwise comparisons in both orders where two versions compete (FS7) | — | — |

## 7. Scope, honestly

One GGG area took a specialist weeks to months, the Aqueducts almost a year, and artists held two or three areas at
once (Blake, 2017). For one artist plus image generation, reuse wins: act-wide libraries (F1), theme layers on shared
kits (K7), material variants before new models (M9), and dressing from seeded clusters (S2–S3).

## 8. Changing finished environment art

A change to finished environment art re-runs only the checks it affects. Every change is logged in the art bible's
revision log (what changed and why).
