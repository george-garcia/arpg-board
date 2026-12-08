# How a zone's layout is made

GGG's own pipeline first, then the order of work this skill uses, then what to settle before designing and how to
revise a zone later.

## 1. GGG's pipeline (what we copy)

From an interview with GGG's lead level designer (2025) and Rhys Abraham's ExileCon 2019 talk, unless another source is
named.

1. **Idea, or a merge of two existing kits.** "most new maps start from reference or from combining two (or three)
   existing areas' kits ... cut out what we don't need. embellish the things that are different". A brand-new concept
   is "a bit of a longer process". Blizzard does the same with culture kits and toggleable dressing layers.
2. **Greybox the tiles and rooms, not a whole map.** "we then effectively block out the shapes of of all the individual
   tiles and rooms that we need uh using very basic geometry like real brutalist style um blocks". GGG's environment
   artists also block out grey placeholder tiles so designers can start early.
3. **Talk to environment art every day; know what the kit costs.** "level designers aren't artists ... [missing]
   shapes and geometry ... or even materials ... can set us back a couple of weeks".
4. **Flow and combat playtest on the greybox.** Diablo III: block out a space, check the camera works, play, adjust,
   repeat. Blizzard: a playable blockout fast, playtest, revise; polish later.
5. **Art pass, then the level designer rebuilds with the art.** "they will turn all of our brutalist blocks into uh
   gorgeous art. We get that back and then we will reconstruct the level again because ... composition changes". GGG's
   head of environment art: layout and player flow override the concept.
6. **Tile conversion and procedural tuning.** "build this level so that it makes sense in a procedural sense ... rooms
   that make sense to generate very frequently ... other rooms if they generate far too frequently it just doesn't
   make sense".
7. **Generation QA.** Generate, validate, restart on failure; flag graphs under 60–70% first-try success; record area
   size, monster and chest counts per area. GGG's designers ran thousands of layouts per area into a spreadsheet.
8. **A second designer, then watch players.** Pass the map to another level designer; the best feedback is "just
   watching someone play ... not hearing what they've got to say".
9. **Boss arenas: build the room first, then draw the fight from it** (`boss-arenas.md`).

## 2. What to settle before designing

Design nothing (no graphs, no tileset, no sweep) until these are known from the zone's brief. If the brief leaves one
open, it is a question for whoever owns the brief, not something to assume. Give a recommendation with each question
and say what it rests on.

1. **The map type:** narrow-path, large open or room-built (`Docs/ArtStandards.md` §1; `tile-generation.md` G19), and
   the PoE2 zone or zones it should play like (`reference-zones.md`).
2. **The open ground beside the route:** how much the map type and the brief leave, and where (bays, pockets, flanks
   of a wide route).
3. **Fill rooms:** whether that ground gets fill slots and fill rooms, and of what, with roughly what blank share
   (`tile-generation.md` G18). Never assume either way. If the graphs later leave different open ground than
   expected (more, less, or elsewhere), ask again before adding or dropping fills.
4. **Anything else the brief leaves open:** the beats, the landmark, the boss or its arena's kind (B12), exits and
   connections, and any density or pacing the player will feel.

**What the layout does not decide.** Pack sizes, magic and rare chances and the monster pool are the area's data. A
mechanic or a number players will feel beyond that data, any quest mechanic (quests are placeholders for now) and any
new movement ability are design decisions made elsewhere; the layout states what it assumed.

**Inputs.**
- The zone's brief (`Docs/Act 1 scenes/<zone>/00_brief.md`) and any concept art it names. Concept art is reference
  for mood and set pieces only.
- A grey kit with real dimensions and the lighting targets, if they exist. They inform the layout; they never change
  it.
- The area's game data: `Assets/Game/Content/Areas/Area_<Zone>.asset` (level, pack sizes, magic and rare chances,
  monster pool) and the monsters' `Enemy_*.asset` (`metrics.md` §3).
- **Not** the game's older placeholder maps (their layouts, kits, tilesets, the files under `Retired/story-v1/`).
  This craft supersedes them and must not learn from them. If a layout is to be compared against an old map, read the
  old map only after the new layout is done.

## 3. The order of work

| Step | What you produce | Check |
|---|---|---|
| 1. Purpose and beats | The level spec §1: what the zone is for in the act, 5–7 beats in order, the map type | You can state the zone's purpose, beats and map type in three lines. Every beat is on the main route or a branch with a reason (`layout-topology.md` T1–T3) |
| 2. Reference zones | The PoE2 zone or zones whose structure fits (`reference-zones.md`): what is copied and what is not. The reference area (the nearest PoE2 area of the same kind: terrain or dungeon graphs, narrow or open), its graph count and its size | Structure and size are copied (footprint and route, `zone-size.md`), never art. The level spec names the reference area, its count and its size, which the sweep takes as `--size-area` |
| 3. Graphs and slot list | In the zone's terrain folder: as many hand-authored layout graphs (`graphs/*.dgr`, `*.tgr`) and topology rows (`topologies.json`) as the reference area has skeletons (G1), each a recognisable macro shape, with its connections (group-8 `default` and `entranceN` points), anchors, optional nodes and typed edges; the ordered slot list each emits | `layout-topology.md`'s checks; `tile-generation.md` G1–G6 |
| 4. Tileset (gameplay only) | The master `.tsi`, room sets `.rs` and rooms `rooms/*.arm`, described in the tileset spec: rooms on room units with an edge type on every border segment (G19–G21), their point groups and fill slots, fill rooms and fill sections (G18), the socket variants and feature fill rooms that league and encounter content stands in (G25) | Fill slots and fill rooms match what was settled in §2. Every edge the graphs need has rooms that serve it (a seed that fails names the client's error). Every number the kit reads is in the terrain files, not only the spec |
| 5. Spaces, density, checkpoints, guidance | Fight areas, the density plan (the sweep's density band, D1), checkpoint and cue placement in the graphs and rooms, the landmark, boss rooms | `combat-spaces.md`, `density-pacing.md`, `navigation.md`, `boss-arenas.md` |
| 6. Sweep | `terrain zone-check` and `terrain sweep` over 300+ seeds; read the summary; fix graphs and rooms until every seed lays with no client error and every check passes | `seed_sweep.csv`, `seed_sweep_summary.json` |
| 7. Greybox | 5+ seeds through the Unity greybox on their dumps (`tools.md`) | Every NavMesh leg PathComplete; camera-side occlusion under 5% (feet) |
| 8. No-movement-skill pass | Walk each greybox seed with base movement and dodge only (`review.md` R5) | The notes exist and raise nothing that stops play |
| 9. Self-review | Score the layout on `review.md`'s rubric; fix the top gaps | You'd give it 8+ |
| 10. Asset list | Every piece the kit must provide: dimensions, sockets, blocker clusters, states, tall sides (`templates/asset_list.md`); the features the built systems don't give | Each piece traces to a tile class or room in the tileset spec; a pipe junction has its far band (G15) |

**The steps run in order, but loop.** A failed sweep sends you back to step 3 or 4; a gap found in judging sends you to
whichever step owns it. Don't start step 7 until the sweep passes, and don't call the layout done until the greybox
passes in Unity.

## 4. What a finished layout consists of

| Piece | Contents |
|---|---|
| The level spec (`templates/level_spec.md`) | Purpose and beats; map type and shape; reference zones; graphs and expected slot lists; objective, boss, checkpoint and exit placement; branches with their reasons and endcaps; density and pacing plan; guidance vocabulary and landmark; consistency sheet; revision log |
| The tileset spec (`templates/tileset_spec.md`) | Tile classes; sockets (side edge types and crossing offsets); corner ground types (a type on every corner of a piece's 2.5 m grid, G24); walk rectangles; allowed transforms; camera-facing side and tall-occluder flags; rooms and their markers |
| The terrain folder | The machine-readable layout source in PoE2's formats (`generation-pipeline.md` §3) |
| Generation dumps | `tilemap_<seed>.json` per greybox seed |
| Validation | `seed_sweep.csv` and `seed_sweep_summary.json`; `unity_walk_<seed>.txt` per greybox seed (every leg PathComplete, camera-side occlusion); the no-movement-skill notes |
| Captures | Per greybox seed: play-camera shots with the 1.8 m figure, an overview, the NavMesh plan |
| The asset list (`templates/asset_list.md`) | Every piece the kit must provide, with its gameplay constraints; requirements on the dressing; features needed that the built systems don't give |

**A layout is good when:**
- every check passes on every swept seed (R1) and every greybox seed walks in Unity (R2–R3);
- the no-movement-skill notes exist and raise nothing that stops play (R5);
- an independent judge scores it 8 or more on `review.md` §1.

## 5. Revising a zone after release (how GGG does it)

- **Measure first.** GGG reviewed clear times across the campaign for outliers and fixed the slowest act first, by
  removing dead ends, cutting search and shrinking areas. It cut the 15 largest maps for taking "considerably longer
  than others".
- **Small changes keep the map.** "If a map would change so drastically ... it should just get pulled and then
  re-released".
- **Clutter comes out when a monster kit turns lethal in tight space** (the cold-spectre floor: "removing a lot of
  detail ... to make it less claustrophobic and more open").
- **Keep a revision log** in the level spec (what changed, why, which metric moved), as GGG's Act 3 post does.
