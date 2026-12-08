# <Zone>: level spec

Zone folder: `Docs/Act 1 scenes/<zone>/` · Brief: `00_brief.md`

## 1. Purpose and beats
- Purpose in the act (one line), level, what the player learns or gets here.
- What the brief settles (give its section): map type, open ground beside the route, fill rooms and of what, anything
  else that was open (`workflow.md` §2). The fills in §3 and the tileset spec follow it.
- Map type (`Docs/ArtStandards.md` §1): narrow-path / large open / room-built (dungeon mode, G19). Shape: band / bent band / U / T ... (T5, T8)
- Connections: which areas, and which one the route leads to (T6: the zone faces the camera, not the world map's compass)
- How it differs from its neighbours in the act: shape, set pieces, theme (`reference-zones.md`, Act 5, item 1)
- Beats in route order (5–7): beat · where · what it does · required or optional

## 2. Reference zones
Which PoE2 zone or zones, what is copied (`reference-zones.md`'s numbered items), what is deliberately not copied.
The reference area: the nearest PoE2 area of the same kind (terrain or dungeon graphs, narrow or open), its id and its
graph count in skeletons (`tile-generation.md` G1), e.g. `G1_8 Mausoleum of the Praetor: 12`.
Its size (G26, `zone-size.md`): footprint short × long and route in metres, from `poe2_zone_sizes.json`, or the area
or size the brief gives (inside PoE2's band); `terrain/topologies.json`'s `size_reference` names it, e.g.
`G1_8: 107.5 × 122.5 m, route 89.9–258.7 m`. The run times to check in play: `Docs/ArtStandards.md` §1.

## 3. Graphs and slot lists
As many graphs as the reference area's count (§2, G1). Per graph (`terrain/graphs/*.dgr` or `*.tgr`, its row in
`topologies.json`): id, macro shape, the orientations its row allows (G4), entrance and exit candidates, the nodes
that always exist (existence 100, G3), optional nodes and their chance, edge types. Expected slot lists (G2), e.g.
`entrance > fight > quest(arm) > fight > arena > exit`. Overview images of 5 seeds.

## 4. Objectives, boss, checkpoints, exits
Table: marker · node or room · route metres (p10–p90 over the sweep) · rule.
Boss arena: the arithmetic from the kit (B1), beside its plan with the walkable floor outlined. The arena's kind and
where the kind came from (B12); its questions: phases, a phase moving arenas, the lead-up, a reward room or NPC scene
after (B13); rim props a fight could use, or "none" (B14); close or far, and why the shape supports it (B6); where the
boss stands and how the floor stays open round it for a party's effects, and the floor as one walkable region for the
party's revive (B7).
Checkpoints (T19): entrance, exit, every ≤ 120 m, quest and boss doors. (The game has no checkpoint feature in play
yet; say so.)

## 5. Branches
Each branch: where it leaves the route, depth, endcap (payoff), why it exists, how it looks different from the route
(T10–T12). Total branch share (p10–p90).

## 6. Density and pacing plan
Per beat in route order: metres · room or corridor · packs × size · mix · rare chance (area asset) · safe bubbles ·
the rest beat (D1–D11). Sweep totals: packs, monsters p10–p90, monsters a metre against the zone's PoE2 band, max walk
between packs, closest packs, fight growth. The zone's monster total (it feeds XP pacing).

## 7. Guidance and landmark
Guidance vocabulary: loud cue + 1–2 quiet cues (N1–N4). The landmark and its hook (N5). Exit readability (N6). Trails
(N7). Readability requirements on the dressing and the lighting: camera-side heights, roof-fade placements (mode,
HideRoof floor, forced-fade triggers) and crops as side space (N8–N11); lit cues as light-only objects, room by room
(N1). Environments: the zone's base row and each room's or sector's own (`generation-pipeline.md` §1, "Environments
by room or sector").

## 8. Consistency sheet (N13)
Opening widths on the route, bridge widths, the exit cue, the checkpoint look, what each visual element always means.

## 9. Validation summary
Sweep: seeds, client errors and retries (none allowed, G11), targets p10–p90. Greybox seeds: Unity walk (legs, route
m), occlusion %, no-movement-skill notes. Your own score on `review.md` §1.

## 10. Departures from the game's map rules, and open questions
Each place this layout departs from `Docs/ArtStandards.md` §1, with where and why and the evidence
(`space-rules-evidence.md`). Then the design questions this layout rests on, each with its answer once it has one.

## 11. Revision log
date · what changed · why · which metric moved
