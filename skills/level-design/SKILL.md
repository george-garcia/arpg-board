---
name: level-design
description: Level design for the ARPG's PoE2-style zones under a fixed north-east camera: beats and layout graphs, tileset gameplay rules (tile classes, sockets, walk widths), greybox, density and pacing, checkpoint, exit and landmark placement, boss arena layout, seed sweeps and layout validation. Use when laying out or changing a zone, or judging a zone's layout before or after it is dressed and lit.
---

# Level design

Level design makes a zone **play**: its route, its spaces, its pacing and how a player finds the way, under a fixed
north-east camera. Path of Exile 2 is the model, followed as closely as its sources allow; Diablo IV is the second
reference. The game is a PoE2-style 3D action RPG in Unity 6 (URP), and its zone generator is PoE2's own, ported from
the client.

## What the craft covers

- A zone's purpose and beats, its layout graphs and the slot list each emits.
- The tileset's gameplay rules: tile classes, sockets (edge types and where they cross), walk rectangles, allowed
  transforms, camera-facing sides, rooms and their points.
- The greybox, in Unity and in Blender.
- Density and pacing; where fights, checkpoints, exits, guidance cues and the landmark go.
- Boss arena layout.
- Seed sweeps and layout validation.
- Judging a zone's layout, including after it has been dressed and lit.

It does not cover materials, final meshes, dressing, lights or shaders. The layout states what it needs from them
(the asset list) and checks that they did not break it (`references/review.md` §3).

Game facts live in the game repository's pages, and this skill points at them instead of repeating them: the map rules
in `Docs/ArtStandards.md` §1, the generator in `Docs/Reference/PoE2/zone-generation.md` and
`Docs/Reference/PoE2/zone-generation-design.md`, combat numbers in `Docs/CombatMaths.md`, league and encounter
content in `Docs/AreaMechanics.md`. Rule ids such as T4, C3, N9, D1, G11, B12 and R5 are this skill's own labels; each
is defined in the reference file named in the table at the end.

## Core principles

These are the rules most often forgotten. Details and checks are in the references.

1. **The game first, the art second.** Layout and player flow override a concept image.
2. **The route.** Required beats sit on the main route. Every dead end pays off and is short. Nothing requires a walk
   back (T2, T10, T11, T3).
3. **Shape.** Zones are elongated, with the exit or boss at the far end. Exits are never on the entrance's border. A
   zone faces the camera, not the world map's compass (T4–T6).
4. **Screen direction.** The main route trends up-screen or across. Fight areas are laid across the screen and entered
   from the south-west, with pack points on their far side (T7, C3, C4). A point never chooses its pack: each draws
   from the area's whole pack list.
5. **The camera side.** South and west of any walk is low (≤ 1 m), cut away, or a roof that fades. Tall masses go
   north and east. There are no silhouettes, so a mass that hides a monster is a layout fault (N9, N10, G8).
6. **Checkpoints** at entrances, exits, every 120 m or less, outside quest and boss doors, visible, each in a safe
   15 m bubble (T19, T20).
7. **Guidance.** One loud cue on the route plus one or two quiet ones; one landmark with a gameplay hook; water as a
   one-way spine (N1–N5).
8. **Density.** Spawns by metres of route at the zone's PoE2 density; more and smaller packs, 21 m or more apart; no
   more than 60 m between fights; fights growing through the zone (D1–D7).
9. **Generation.** Anchors always spawn. A seed that fails with any of the client's errors is an authoring fault,
   because PoE2 never retries a campaign area. Sweep hundreds of seeds (G3, G11, G13).
10. **Size.** A zone's footprint and route copy a named PoE2 reference area, checked on every seed. Never size a zone
    by time (G26).
11. **No movement skill needed.** Everything plays with base movement and dodge only (C9, R5).
12. **Dressing and the walk.** Dressing blocks only through a walk hull, and hulls keep the 5 m core and a 5 m way
    through each room. A body's fit at a point is the generator's body test, not a fixed clearance (G16–G17).
13. **League and encounter features stand in sockets**: socket variants of rooms, offered by weight, filled from the
    area's mechanic requests. Generated packs and checkpoints keep clear of a site (G25).
14. **Boss arenas** start from the fight's kind (walled, open, shrinking, corridor) and answer its questions: phases,
    the lead-up, what comes after. Rim props a fight could use are listed (B12–B14).

## How to approach a piece of work

Full steps, checks and tools: `references/workflow.md` and `references/tools.md`. In short:

1. **Settle the open questions first.** The map type, how much open ground lies beside the route, whether that ground
   gets fill rooms and of what, and anything else the brief leaves open. Being wide open does not by itself give a
   map fill rooms. Design nothing until these are known.
2. **Purpose and beats.** What the zone is for, 5–7 beats in order, the map type.
3. **Reference zones.** Pick the PoE2 zone whose structure fits and say what is copied. Name the reference area: it
   sets the graph count and the size.
4. **Graphs and slot list.** As many hand-authored graphs as the reference area has skeletons, each one recognisable
   macro shape, with connections, anchors, optional nodes and typed edges.
5. **Tileset (gameplay only).** The master file, room sets and rooms: rooms on room units of 2.5 m tiles, an edge type
   on every border segment, point groups, fill slots, socket variants.
6. **Spaces, density, guidance.** Fight areas, packs, checkpoints, cues, the landmark, boss rooms.
7. **Sweep.** Lay 300 seeds with the terrain runner and run the layout validation. Fix graphs and rooms until every
   seed lays with no client error and every check passes.
8. **Greybox** five or more seeds in Unity: the floor and walls from the walk grid, the NavMesh walk from the arrival
   to every connection, camera-side ray-casts, captures from the play camera.
9. **No-movement-skill pass**, then **self-review** on the rubric; fix the top gaps.
10. **Asset list**: every piece the kit must provide, with its gameplay constraints.

The steps loop: a failed sweep sends you back to the graphs or rooms. Start from `templates/level_spec.md`,
`templates/tileset_spec.md` and `templates/asset_list.md`; the worked example zone is described in
`templates/example_terrain.md`.

Where the evidence disagrees with one of the game's map rules, do not silently follow either. State the departure,
where and why, in the level spec (`references/space-rules-evidence.md` holds the evidence behind each rule).

## How to judge the result

A layout is good when:

- every check passes on every swept seed, with no client error and no retry (R1);
- every greybox seed walks in Unity from the arrival to every connection, with feet hidden on the camera side at 5%
  or less of route points (R2, R3);
- no required beat is off the main route on any seed (R4);
- the no-movement-skill notes exist and raise nothing that stops play (R5);
- a judge working only from the captures and the numbers scores it 8 or more out of 10 on the rubric in
  `references/review.md` §1.

Any failed hard check caps the score at 6. Once the zone is dressed and lit, check it again: a broken walk leg, a core
under 5 m, collision on walkable floor, a tall camera-side mass that isn't a fading roof, or a fight area where the
player, monsters or telegraphs don't read all break the layout (`references/review.md` §3).
`references/anti-patterns.md` ranks the common failures with the check that catches each.

## Which reference to read for what

| For | Read |
|---|---|
| What the camera frames and hides; turning the camera into metres | `references/camera.md` |
| The hero, skills and monsters as layout constraints; grid scale; planning numbers | `references/metrics.md` |
| A zone's size and PoE2's area sizes (data: `references/poe2_zone_sizes.json`) | `references/zone-size.md` |
| The order of work, what to settle first, what a finished layout consists of, revisions | `references/workflow.md` |
| The terrain runner, the Unity and Blender greybox, the camera script | `references/tools.md` |
| PoE2 zones to copy structure from | `references/reference-zones.md` |
| Route, branches, dead ends, exits, checkpoints, zone shape (T rules) | `references/layout-topology.md` |
| How the generator works, a zone's files, debugging a layout | `references/generation-pipeline.md` |
| Graphs, tiles, rooms, fill, sockets, seeds and sweeps (G rules) | `references/tile-generation.md` |
| Fight areas and corridors (C rules) | `references/combat-spaces.md` |
| Packs, spacing, safe bubbles, escalation (D rules) | `references/density-pacing.md` |
| Cues, landmark, exits, occlusion, roofs, water, edges (N rules) | `references/navigation.md` |
| Boss rooms (B rules) | `references/boss-arenas.md` |
| Scoring a layout, hard checks, checking a dressed or lit zone (R checks) | `references/review.md` |
| Common failures and what catches them | `references/anti-patterns.md` |
| The evidence behind the game's map rules | `references/space-rules-evidence.md` |
| Where the rules come from | `references/sources.md` |
