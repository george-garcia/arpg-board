# Why the game's map rules are what they are

The map rules themselves are in `Docs/ArtStandards.md` §1. This file keeps the evidence behind each, so a layout that
wants to depart from one knows what it is arguing with. Where research disagrees with a map rule, never silently
follow either: state the departure, where and why, in the level spec.

| Topic | The rule (in `Docs/ArtStandards.md` §1 unless said) | Evidence |
|---|---|---|
| Tile and room size | 2.5 m tiles; room-built zones on room units of 7 tiles that share their border tile, so rooms step 15 m and a one-unit room is 17.5 m across its walls; outdoor pieces 3 × 3 tiles (7.5 m) | A PoE cell is 2.5 m; PoE2's standard outdoor tile is 3 × 3 cells = 7.5 m; set pieces 6 × 6 cells; the largest arena piece ≈35 m. PoE2's dungeon tileset configs carry `RoomUnitSize 7`, `RoomOverlap 1` (the mausoleum's `gallows/act1/1_8/master.tsi`); 588 campaign dungeon graphs sit on grids of room units, median 11 × 11. GGG: "rooms overlap by one tile". PoE2's framing matches ours, so its sizes transfer |
| Walk width | Route core 6 m typical (5–8 m), never under 5 m for longer than 7.5 m; chokepoints 3–4 m for at most 7.5 m, no packs; branches 4–6 m | PoE2 paths measure 5–8 m; bridges ≈2–3 m, wall gaps and gates 3–4 m; exterior gateways 4 m. GGG's lead level designer: "not too tight ... wide enough that you can see everything on your screen". Narrower passages read as secondary circulation (the Level Design Book) |
| Fight spaces | Regular 15 m; big fights and open fields 22.5 m across the screen; boss arenas 20–30 m; any pack space ≥ 12 m | PoE2 clearings ≈13 m, squares 14–17 m, fields 18–25 m, boss clearings 20–30 m; GGG's boss footage 15–25 m; our largest player area is 13 m across (`metrics.md` §2) |
| Zone size | A zone's footprint and route length copy a named PoE2 area of the same kind (`zone-size.md`) | Every campaign graph's `Size` and edges, units checked against the tilesets' `RoomUnitSize` and their rooms' headers. **The lesson behind it:** an early test zone was sized from run times using a 6 m/s hero and came out at 577–648 m walked. Times converted to metres by the wrong speed went unchecked; a graph's own size doesn't allow that mistake |
| Blockers | Three classes (tall > 1.2 m, low 0.8–1.2 m, walk-over clutter); clusters at least 7.5 m across may stand at the edges of any route; nothing blocks the middle of a narrow-path core; nothing small dotted about; a tall piece stops shots only where PoE2's like piece does | Riverbank log-pile clusters along the banks; Farmlands dry-stone walls; PoE's yellow and red walkability paint; PoE2 gives a projectile hull to 493 of 1,432 walk-hulled dressing builds over 1.2 m |
| Camera pull-back for arenas | None | PoE2's camera never moved or zoomed in any recorded run, boss fights included |
| Height | No climbing interactions; height only by walkable ramps and stairs | PoE2 zones are flat apart from short ramps and stairs. PoE2's sun shadows are fitted to a square of ground around the view on the stated assumption that "the game is mostly flat" (Alexander Sannikov, ExileCon 2026) |
| Quests in maps | Simple low-poly placeholders on the route; no quest mechanics yet | GGG cut search-and-interact busywork. The layout places quest objects on the route (T2) and records the intended mechanic in the level spec; the greybox builds the walkable state after it |
| Hero speed | PoE2's base walk (`Docs/CombatMaths.md` §1, "Move speed") | Measured from three level-1 Riverbank runs: the ground's scroll speed past the character, by phase correlation at 10 fps, converted with our matched framing; the most common speed was 3.9 m/s in all three (±10%) |
| Checkpoints | This skill's T19; the game has no checkpoint feature in play yet | GGG's checkpoints at entrances, exits, mid-route and bosses |
| Crops and roofs | This skill's N10, N11: roofs fade by PoE2's roof fade; there is no reveal, so walk-through foliage is side space | PoE2's wheat hides units; Una's roof dissolves by area; the roof fade's keys read from the client (`Docs/Reference/PoE2/rendering/16-fades-and-outlines.md`) |
| Exit direction | This skill's T6: exits never share a border with the entrance; a zone faces the camera, not the world map's compass | Four new instances of PoE2's Red Vale all start at the same arrival on screen (lower right) with the route heading up-screen and up-left, though its eight graphs put that arrival on four different sides of their grids. The Grelwood's exit to the Red Vale is up-left on the minimap where the world map has the Red Vale south-west. PoE2's `Topologies` table gives each directional graph a set of run-time orientations, split by where the route heads |

**Why the route heads up-screen (T7).** Down-screen travel shows less ahead (9.5 m ahead against 6.7 m behind), makes
dodging harder, and puts the cursor over the skill bar and flasks.

**The arrival room is composed for the camera.** Keep the entrance in one turn on screen, as PoE2's Red Vale keeps its
arrival bridge. T4 (exit at the far end), T5 (elongated) and T7 (up-screen) hold alongside T6.

**What edges and running water are made of** is an environment-art question. The layout's own rule is only that the
inside of an edge is walkable and followable (T17).

**Rules this skill holds on its own evidence,** beside the game's map rules: the camera numbers from the game's code
(`camera.md`) and tall masses on the far sides (N9); the NavMesh walk of every leg and branch (`review.md` R2); seed
sweeps of hundreds of seeds (G13); and "the game first, the art second" (GGG's lead level designer: "gameplay over
realism 100%").
