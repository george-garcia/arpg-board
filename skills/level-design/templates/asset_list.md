# <Zone>: asset list (what the layout needs from the kit)

Every piece the layout needs, with its gameplay constraints. The look is free within these bounds. PoE2's roof fade,
see-through cut and outline exist in the game; this file places them. A feature they don't give, or a layout tool that
is missing, is listed at the end.

| # | Piece | Family / class | Footprint (m) | Walk core / walk rectangles | Edge types (border segments) or sockets | Heights (camera side / far side) | Collision | States (whole, partly broken, broken; ends, corners) | Roof fade (roofsection; mode, HideRoof floor or trigger: N10) | Used by (tile/room) |
|---|---|---|---|---|---|---|---|---|---|---|

## Blocker clusters (large open maps only)
Cluster · pieces · overall size · height · where (fill / room) · must read as one mass.

## Guidance and landmark pieces
Cue · where · loudness (1–5) · its light, if any: a light-only object in which room's doodads, at which point, marking
what (N1) · the landmark's silhouette and hook.

## Requirements on the dressing
- Camera-side heights ≤ 1 m unless the piece is a roof that fades (`roofsection`, N9, N10); nothing else clears the
  camera side (there are no silhouettes).
- Walkable against not walkable, by value (N8).
- The generator reads the zone's terrain folder (the master `.tsi`, the room set `.rs` and the rooms `rooms/*.arm`,
  with their tile keys, edge types on every border segment, corner grounds and points). The kit is built to those
  files; a number that needs to change is changed there, not locally in the kit (`tile-generation.md`).
- A pipe junction has about 1.5 m of far band at its bend (G15): turn the main into the wall there, not down.
- Dressing goes in its own fragment of the terrain (`doodads.ddt`, `decals.dct`, the rooms' `.armobj`:
  zone-generation design §3.2), placed inside the rooms and tiles the terrain folder names. A piece blocks the walk
  only through its walk hull, and the sweep's route widths on the walk grid fail a hull that narrows the walk core
  (G16–G17). New fill rooms or section lines change the layout, so they are added in the layout's files.

## Features the built systems don't give
One line each; write "none" with the reason when a kind isn't needed.

| Kind | Where (tiles, rooms, pieces) | Need | Why | How to tell it works |
|---|---|---|---|---|
| A fade or camera-side exception the roof fade, see-through cut and outline don't give (N9–N11; say what PoE2 does instead) | | | | |
| A layout tool | | | | |
