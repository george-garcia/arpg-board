# Judging a layout: the rubric, the hard checks, and checking the zone once it is dressed and lit

## 1. The rubric

Judge from evidence, not from the designer's reasoning or the spec's own claims. The evidence is:

- greybox captures from the play camera (`camera.md`: yaw 45, pitch 48.717, 30° field of view, 20.1 m from a look-at
  1 m up pulled 1.39 m toward the camera; with the 1.8 m figure) for at least 5 seeds;
- one overview per seed (screen-up = north-east);
- the sweep summary and the Unity walk reports;
- the previous verdict, if there was one.

Score out of 10 and list every gap, ranked and actionable. A layout is good enough at **8 or more** with every hard
check (§2) passing. A judge who has not seen how the layout was reasoned gives the most honest score.

| Category | Points | 0 | Full marks |
|---|---|---|---|
| **Topology and flow** | 0–3 | Square or blob zone; target anywhere; empty or long dead ends; required beats off the route; a walk back at the end | Elongated band or bend with the exit or boss at the far end on every seed; every dead end short and paid; required beats on the route; no walk back; one recognisable macro shape per graph; ≤ 3 choices at junctions |
| **Combat spaces and density** | 0–3 | Fights in corridors; fights behind the line of travel or with no point on their far side; empty stretches or pack blobs; fight spaces too small for the hero's areas | Fight areas 15–22.5 m (12 m minimum) laid across the screen and entered from the south-west; far-side pack points in their rooms' far half (any point draws any pack); packs spread by route metres at the zone's PoE2 density and pulled into rooms, 21 m+ apart, no stretch over 60 m without a fight, corridor runs ≤ 45 m; escalation through the zone with a rest beat; arenas sized from the kit |
| **Navigation and readability** | 0–2 | The way on is unclear from the play camera; tall walls on the camera side; branches look like the route; exits unreadable | A loud guidance cue on every route edge plus 1–2 quiet ones; a landmark with a hook; exits lit, on the far side, with a checkpoint; checkpoints at entrances, exits, ≤ 120 m apart, visible; camera side low; edges readable |
| **Generation robustness** | 0–2 | Seeds fail or vary wildly; anchors optional; missing tile keys or rooms | 300+ seeds swept with no client error and no retry on any seed (G11); route length p10–p90 inside the target; no unexplained outliers; NavMesh PathComplete on every greybox seed; occlusion ≤ 5% |

**Scoring guidance:**
- Score what the captures and numbers show, not what the spec claims.
- Score lower if the work regressed from the previous round.
- For every gap: where (seed, capture, coordinates), what's wrong, why (the rule's id from this skill), and the fix.
- If two rounds of fixes fail to gain a full point, stop polishing and make one structural change (a different graph
  shape, a different room set) instead.

## 2. Hard checks (any failure caps the score at 6 until fixed)

| ID | Check | Where to read it |
|---|---|---|
| R1 | Every swept seed lays with none of the client's errors and passes every validation check (`terrain zone-check`, `terrain sweep`: zone-generation design §6.1) | `seed_sweep_summary.json`, the zone-check log |
| R2 | Every greybox seed's Unity walk is PathComplete from the arrival to every connection (`LevelDesignGreybox` on the seed's dump) | `unity_walk_<seed>.txt` |
| R3 | Camera-side occlusion: feet hidden ≤ 5% of route points in Unity | the same reports |
| R4 | No required beat off the main route on any seed | the sweep's `required_off_route` |
| R5 | The **no-movement-skill pass**: walk each greybox seed with base movement and dodge only, and write down every pinch under 3 m, every place a dodge was needed to get through, and every spot where the next direction wasn't visible. A second person repeating the walk is better than one | the notes (`no_movement_skill.md`) |

## 3. Checking the zone once it is dressed and lit

Dressing and light can break a layout that passed as a greybox. Re-check the zone after each. A failure below breaks
one of this skill's rules or the game's map rules (`Docs/ArtStandards.md` §1) and must be fixed, not noted; name the
rule when raising it.

**After dressing**
- Walk cores and fight areas unchanged: re-run the Unity walk on the dressed scene. Any leg broken, or any core under
  5 m on the route, fails (C9).
- No dressing with collision on walkable space; walk-over clutter has no collider.
- Camera side: nothing over 1 m south or west of a walk unless it is a roof that fades (N9, N10; `camera.md` §3).
  Re-run the occlusion check. There are no silhouettes, so a mass that hides a monster or a pack where it stands
  fails.
- Roofs: every walk-in building's roof is built as the layout places it (`roofsection` pieces, the tile set's mode,
  HideRoof floor or a forced-fade trigger: N10). Tall crops and canopies: the route and fights avoid them (N11; no
  reveal exists).
- Blockers read as blockers and walkable reads as walkable, mainly by value (N8).
- Guidance cues are built as specified and placed where the layout says (N1–N7); the exit is the brightest gameplay
  object in its screen (N6).
- Blocker clusters are at least 7.5 m across; nothing blocks the middle of a narrow-path core.

**After lighting**
- The player, monsters and telegraphs read against the floor in every fight area (capture each fight area with a pack
  of stand-ins). A fight area where they don't fails.
- Exits and checkpoints are lit as the brightest gameplay objects; route lights lead along the main route, not down
  branches (N6, T12).
- No light pools that make walkable ground read as blocked or the reverse (N8).
- Fog never hides the far side of a fight area: ranged monsters must be visible at 8 m up-screen (C4).

**The fades and the outline** (PoE2's roof fade, see-through cut and outline:
`Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`). Check them wherever a zone first uses them.
- **The roof fade:** capture each roof that fades with the 1.8 m figure and a pack of stand-ins under and behind it,
  from the play camera, walking in and out. A roof that stays drawn while it hides the player, a pack or a telegraph,
  or one that opens too late to read a fight under it, fails (N10). So does a mode or a trigger that opens the wrong
  roofs (a Global region fading the whole zone's roofs from one hut).
- **The see-through cut** (a material's opt-in): it clears the line to the player only. Capture the player behind each
  cut piece; a cut that leaves the player hidden fails. A monster hidden behind it is a layout fault (N9).
- **The outline** (the hovered target and the player's locked target): it reads on the floor and over the water and
  doesn't hide a telegraph under it.
- No silhouettes and no reveals exist. Wherever the player or a monster stands behind a mass that doesn't fade, the
  fix is in the layout (N9), not a missing feature.

**Water surfaces** (wherever the zone water's look, foam or quality bundle changes):
- Capture the game's telegraph across the water's edge, and figures standing in the water, on both quality bundles
  (Default and Low), with `WaterReadCapture` (`Assets/Game/Editor/LevelDesign/`). Capture in URP's natural draw order
  and with each order forced.
- Measure it with `water_read.py`
  (`Docs/Act 1 scenes/waterlogged culverts/10_level_test/engine_water_r4/scripts/`), which applies lighting's
  telegraph-against-ground measure to the mark against the same pixels without the stand-in. A telegraph whose part
  over water falls under 20 on that measure, where its part over dry floor reads, fails. A hide that comes only with
  one draw order fails too: the camera's position picks the order.
- The water is PoE2's: drawn before every effect (bucket 15, queue 2993), opaque, depth written, no alpha blend at the
  edge. The tool finds the water by that queue and reads the order from the queues first, the distance only where
  they share one.
- **Then take the same points in play.** An editor render has no history, and the Low bundle upscales with FSR 3,
  which accumulates over frames (the Default bundle has no temporal pass), so the editor read alone leaves Low's foam
  in motion unjudged. The editor read also draws no screen-space fog (the area's weather runs only in play), so where
  a zone's area file carries fog only the play read counts for the figures.
- For the play read, `WaterReadCapture.BatchPlan` bakes the stand-ins and the masks into copies of the scenes and
  builds the read's release player (`-wr-build`); `run_play.py` (same scripts folder) runs it on each bundle at 60
  and 30 fps, with and without the stand-ins, every case at the same game time so the runs line up frame for frame;
  `water_read_play.py` reads them with the same measures: the telegraph standing, appearing (its first frames) and
  seen from a walking player, and the figures in the water. The same failure rule holds in play.
- What the last read of the culverts' water found: the telegraph reads at 36 or more everywhere, on both bundles, in
  the editor and in play, and forcing the order no longer changes it; on Low the part of a figure under the surface is
  hidden (the body above reads).

## 4. Self-review

Before calling a layout done, score it on §1, run §2, and fix the top gaps. Keep your own score apart from what an
independent judge sees.
