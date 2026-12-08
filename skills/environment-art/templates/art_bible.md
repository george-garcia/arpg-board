# <Zone>: art bible

Reads: the zone's brief (`00_brief.md`), level design's layout (settled, or the current draft for look development),
lighting's targets if they exist. Rules are named by their label in the environment-art skill (for example Z1, M3) and
by section in the game's rule pages; never restated.

## 1. Zone logic (Z1–Z5: written before any concept)
- **What happened here:** <one paragraph: the event, how long ago, who was here, who is here now>.
- **Culture and technology:** <whose place this is; what they built with; which threads of its `00_brief.md` it carries>.
- **The zone's internal rules:** <gravity, materials, what is plausible here; consistency over literal realism (Z4)>.
- **Questions put to the director and his answers** (Z5): <date · question · answer>.

## 2. The hook (Z2)
<One sentence: the one memorable feature that justifies this zone, and the real photo it came from (file in
`lookdev/reference/`).>

## 3. Decay and its causes (Z3)
| Kind of decay | Cause (weathering, water, fire, physical damage, infection, corruption) | Where it shows | How it is built (shader layer, decal, state mesh, foliage) |
|---|---|---|---|

## 4. Palette and value band (V1–V5)
- Palette strip: `lookdev/palette_value.png` (swatches, hex, the job of each colour).
- Value band, measured with `value_band.py` on the reference board and the target image, then on the showcase's and
  the dressed seeds' Unity captures under lighting's review rig (V1; the skill's `boundaries.md` §2):

| Layer | Luma p5 | p50 | p95 | Notes |
|---|---|---|---|---|
| Walkable floor | | | | |
| Edges and blockers | | | | |
| Background / unreachable | | | | |
| Characters (stand-ins) | | | | |
| Flames under the characters (`flame`: candles, clusters, embers, and any lamp or fire its row keeps under) | | | | V4 |
| Lamps and points of interest above them (`lamp`, `poi`) | | | | V4: the kind's row in the zone's lighting spec |

- Reserved colours: saturated red only for blood and telegraphs (V5); <others reserved for gameplay>.

## 5. Material set (M1–M8, M17–M19)
Board: `lookdev/material_set_board.png` (`templates/material_set_board.md`). Each material: name, use (main floor,
secondary ground, wall, rock, wood, metal…), source (CC0 scan, Blender graph, generated), texture set in PoE2's slots (M7),
variants, value p50, its recipe (the `.amat` and its graph list: M17) and, for a ground layer, its PoE2 keys (`UVTiling`, the
height curve, its wet graphs: M18, M19). The ground rules' types are `.mtd` lines naming these materials (M18). The zone's
`ground_scale` and its other area keys are in §11's area-key list.

| Material | Use | Source | Variants | Value p50 | Recipe (graphs) | Ground keys (`UVTiling`, curve, `Puddles`, `WetBlend`) |
|---|---|---|---|---|---|---|

## 6. Kit families and their states (K1–K14)
Full list: the kit list. Here, one line per family: what it is, the states it ships, the module grid, its camera-side
treatment, its decay cause.

## 7. Theme layers (K7)
| Layer | What it adds | Pieces and decals | On by default in this zone? |
|---|---|---|---|

## 8. Transition pieces (K8)
| Join | Pieces | Ground blend |
|---|---|---|

## 9. Story clusters (S1–S8)
Name families, not pieces: the generator draws each placement's build from the family's set (`terrain/families.json`, S8, the skill's `kit.md` K21).

| Cluster | Hero | Secondary | Fillers | What it says happened | Where it may go (slot, tile class, wall side) | Decals |
|---|---|---|---|---|---|---|

## 10. Foliage set (F1–F9)
From the act-wide foliage library (F1). Species, density per biome (walkable / non-walkable), heights in and near the
walk, wind direction (one per zone). No reveals: PoE2 has none (the skill's `kit.md` K22).

## 11. Water and the area keys (W1–W7)
Rivers, streams, gutters, puddles: which tiles' sections, which recipe and family (A: a shadertype; B: mesh water with its own
graphs), flow direction (level design's water lines), specular control. The area file's `water` section and ground keys
(`ground_scale`, the scroll) as environment art writes them, each with its PoE2 source, and provisional until the
director has seen them (W7; M18).

## 12. Density rules (S7)
Per tile class: clutter per 10 m² in the walk core / the margins / against walls; cluster count per tile; decal count.

## 13. Camera-side treatment (E1–E6)
Per edge type from level design's tileset spec: what forms the camera-side edge (≤ 1 m), what forms the far side,
foreground pieces and their distance (E5), the unreachable space.

## 14. Departures from the game's rules or the skill, and what the look needs that doesn't exist
| Rule | Departure | Why | The director's decision |
|---|---|---|---|

| Feature the look needs (a shader, a renderer feature, a tool) | What it is for | Acceptance test (a capture or a number) |
|---|---|---|

## 15. Open questions for the director (each with his answer once given)

## 16. Revision log
| Date | Round | What changed | Why (a rule found broken, a judge's gap, the director) |
|---|---|---|---|
