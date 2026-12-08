# <Zone>: readability checklist, round r<N>

Run with gameplay live (the juiced pack, the stand-ins, the telegraph and effect stand-ins, a dropped item), at the
game camera, on the **Low bundle first** (GI off: `screenspace_effects` 1) and then the **Default bundle**, each from a
fresh start on its bundle. One row per step and bundle. "Evidence" is a file in
`validation/` or `captures/`. A step that couldn't be run is `NOT ASSESSED`, with why: it is never a pass.

Rule IDs are `readability.md`'s; measures are `metrics.md`'s. The fourteen steps are the lighting-craft research's
checklist (`Docs/Studio/research/lighting/D_lighting_craft.md` in the game repository).

| # | Step | Rule | How | Low | Default | Evidence |
|---|---|---|---|---|---|---|
| 1 | The player and each monster are found at a glance in greyscale | RD11 | `_grey` and `_thumb` views; M5 for the player; for monsters the glance count (M14, hard check LH2) on the held rows (bodies with a material; the capsules are listed), with their M5 as a record | | | |
| 2 | The walkable area is one connected light shape, with its edges where the walk's edges are | RD3, RD5 | `_two_value` view beside the NavMesh plan; M2, M8 | | | |
| 3 | The way on and the fight still read in the thumbnail | RD2, RD9 | `_thumb` view: name the first three things seen | | | |
| 4 | The telegraph stand-in on the darkest, lightest and wettest floor: greyscale, protan, deutan, tritan; its drawn edge matches the hit area | RD14 | M6; the colour-vision views | | | |
| 5 | The player in the zone's deepest walkable shadow | RD12 | M5 at that spot | | | |
| 6 | A ranged monster's whole body 5.5 m up-screen; presence at the top edge, in fog | RD12, AT1 | M5 on the body; the top-edge capsule listed | | | |
| 7 | A dropped item on the darkest walkable ground | RD17 | M5 with the `loot` region | | | |
| 8 | From each space's entry, the exit or objective is the brightest thing that isn't combat | RD9 | M9 | | | |
| 9 | No decorative light, emissive or highlight outranks gameplay; wet ground and water included | RD1, RD18 | M7 | | | |
| 10 | Every effect at once: bloom and fog don't swallow monsters; effects clear | RD15, RD16 | M4, M5 beside the effect stand-in | | | |
| 11 | The black point: lowest value, p5, near-black share on the floor | RD4, GR6 | M3 on the darkest capture | | | |
| 12 | The bundles against each other: nothing passes on one and fails on the other | RD19 | every capture point on Low and Default, each from a fresh start on its bundle | | | |
| 13 | The fixed walk: no long run that looks the same; no style string that strobes, nothing that pops | RD8, RG10 | M13 on the walk's frames | | | |
| 14 | Steps 1 and 4 again at the dimmest display setting the captures are judged at | GR11 | `metrics.md` §3 | | | |

**Also run every round** (hard checks, `review.md` §2): the GI-off set on its own (LH6); level design's
walk and occlusion check on the lit scene (LH7); `LightGather.WriteReport()` on each bundle (LH8); the rotation sheet
when a tile's lights changed (LH9); each warm kind's reach against the ladder (`rig.md` RG5a); every opening's pool
clear of tall blockers; every light the zone needs is in the gather's report as tiled or dynamic and lights a surface that is drawn (the far
plane, 30 m of view depth, culls surfaces, not lights: the gather keeps a light whose range's bounds meet the view); the hovered or locked object's outline (PoE2's, its colour × 20, drawn in
buckets 29 and 30) under the zone's bloom.

## Result
- Steps failed, with the capture and the fix:
- Departures from a band, with the argument (they go to the lighting spec §9):
- Self-score on the rubric (`review.md` §1), by category: __ / 4, __ / 2, __ / 2, __ / 2. It is not evidence: a
  judge doesn't get it.
