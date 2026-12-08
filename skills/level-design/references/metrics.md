# Metrics: what the hero and the monsters impose on a layout

The camera's numbers are in `camera.md`; the zone's size is in `zone-size.md`. The numbers here come from the game's
own data. Where a game page holds a number, this file points at it; redo the derived figures when a source number
changes.

## 1. The hero

| | Value | Where it lives |
|---|---|---|
| Height (the reference figure in every capture) | 1.8 m | PoE2's characters are about 172 world units, 1.7–1.8 m |
| Body | NavMesh agent radius 0.5 m (1 m wide), height 2 m | the scene builder's body setup (`SceneBuilder.Bodies.cs`) |
| Base move speed | see the page | `Docs/CombatMaths.md` §1, row "Move speed" |
| Dodge roll | see the page | `Docs/CombatMaths.md` §1, row "Dodge roll"; `Docs/Specs/combat/SPEC-046-dodge-roll.md` |
| Movement-skill dashes | 6 m by default | each skill's `DashDistance` in its `Skill_*.asset` |

Every figure in this skill that turns time into metres was computed at a base move speed of **3.9 m/s**, which is
also PoE2's base walk as measured from level-1 Riverbank runs (the ground's scroll speed past the character; the most
common speed in all three runs, ±10%). If the hero's speed changes, redo every metre figure that comes from time
(checkpoint spacing, the longest empty walk, `walk_min`).

## 2. The hero's skills: what a fight space must hold

A snapshot read from the skills' assets; the assets are the truth.

| Skill | Reach | Area |
|---|---|---|
| Glacial Bloom | 20 m | burst radius 6.5 m (13 m across) |
| Corrosive Spray | 22 m | 6 m cone |
| Frost Nova | — | 4.5 m radius |
| Cleave / Hydraulic Slam / Rending Strike | melee | 3.2 / 3.2 / 2.6 m arcs |
| Arc | 12 m | chains 5 m |
| Fireball | 16 m | 0.9 m explosion |
| Spark Bolt | 22 m | — |
| Power Shot | 24 m | — |
| Bone Shrapnel | 11 m | — |

The largest player area (13 m across) fits a 12 m fight area only just; 15–18 m areas let it land with room to move.
Projectile reach (16–24 m) is longer than the screen is deep (16.2 m): players fire at what they can see, so the
fight spaces' depth, not skill range, limits engagements.

## 3. Monsters

A snapshot read from the monsters' assets (`Assets/Game/Content/**/Enemy_*.asset`); the assets are the truth. The
notice range and how it works are in `Docs/CombatMaths.md` §4, row "Notice range (aggro)".

| | Range in the data | Default |
|---|---|---|
| Move speed | 0.75 (Zombie) – 4.6 m/s (Graft-hound) | 3.5 |
| Aggro (notice) range | PoE2's 10.5 m (`MaxAgroRange` 105 for most varieties); per-monster values: `Docs/CombatMaths.md` §4 | 10.5 m (`EnemyDefinition.AggroRange`) |
| Ranged attack range | 10–13 m (Reed Spitter 10, Scavenger Slinger 11, Skeletal Archer 11, Crossbowman 13) | — |
| Ranged keep-away | 4–6 m (Spitters and Crossbowman 6, Slinger 5, Construct 4) | 0 |
| Area attack radius | 3–5 m (Scrap Tyrant 5, Reclaimer 4.5) | 3.5 |
| Hook pull | 12–14 m | — |
| Dormant wake distance (monsters that start lying still) | 5 m | `Enemy_Zombie.asset` DormantWakeRange |

What these mean for layout. These are our own deductions from the numbers, not measured in play:

- **Aggro (10.5 m) reaches just past the screen.** Up-screen a monster can notice the hero 1 m beyond the top edge;
  down-screen 3.8 m beyond the bottom. Packs placed behind the player's line of travel attack from off-screen.
- **Ranged attackers (10–13 m) behind the player are always off-screen** (only 6.7 m is visible behind). Up-screen,
  9.5 m is visible and they're drawn in view. Any pack point may draw a ranged pack, because a point never chooses its
  pack, so the layout keeps fights ahead of the hero: rooms entered from the south-west, routes heading up-screen,
  far-side points (C3, C4, T7).
- **Two packs closer than 21 m (twice the aggro range) pull each other.** Packs that share a stretch of route stand
  21 m+ apart unless one fight is meant to chain into the next (D3).
- **Keep-away (6 m) plus attack range (10–13 m)** means a ranged monster wants to stand 6–13 m from the hero: the
  fight space needs at least that much depth on the far side of the entry point.

## 4. Spaces

The sizes are the game's map rules: `Docs/ArtStandards.md` §1 (the 2.5 m tile grid and room units; walk widths;
fight spaces; the three blocker classes; blockers on narrow-path maps; no climbing). The evidence behind each is in
`space-rules-evidence.md`. This skill adds:

- **Camera-side heights:** 1 m or lower, or cut away, or a roof that fades (`camera.md` §3; N9, G8).
- **Tall blockers stop shots only where PoE2's like piece does**, through a projectile hull, not always: 34% of
  PoE2's tall walk-hulled dressing carries a projectile hull.
- **Fight areas against the screen.** The screen shows 16.2 m of depth and 20.7 m across. A 15 m fight area fits if
  it is entered from its south-west side (the hero sees 9.5 m ahead) or laid with its long axis across the screen
  (north-west to south-east); a 22.5 m area must be laid across. PoE2 fights in 20–30 m arenas with the same framing
  and no pull-back, so larger spaces are fine as long as the fight's threats start on screen (C4, B8).

## 5. Grid scale

Measured in PoE2's files: one tile cell is 250 world units and a PoE2 human about 172 units (1 unit ≈ 1 cm), so **a
cell is about 2.5 m**, not the 25 m community documentation implied. In those files:

| Piece | Size |
|---|---|
| Standard outdoor tile | 3 × 3 cells, about 7.5 m |
| Set pieces | 6 × 6 cells, about 15 m |
| The largest PoE2 arena piece | 14 × 14 cells, about 35 m |
| Greybox ledges | 1.25 m |
| Cliffs | 5 m |
| Exterior gateways | 4 m |
| The Farmlands' walled fields | 18–25 m, about 3 × 3 of the standard tiles |

Our generator is PoE2's own, so an outdoor zone lays PoE2's terrain graphs (`.tgr`) and a room-built zone its dungeon
graphs (`.dgr`) on room units, both on 2.5 m tiles. Room-built zones use rooms of 7 tiles sharing one, a 15 m step
(`tile-generation.md` G19–G23). The walk inside a tile is its walk grid, 23 cells to a tile
(`Docs/Reference/PoE2/zone-generation/18-walkability-and-spawn.md`). Because our framing matches PoE2's, PoE2's tile
sizes, room sizes and widths transfer without scaling.

## 6. Derived planning numbers

These are our own working numbers, reasoned from the sources named. Tune them in playtests.

| Number | Value | Why |
|---|---|---|
| Checkpoint spacing | ≤ 120 m of route (≈30 s of walking) | GGG added checkpoints at entrances, exits and mid-route; PoE2's Farmlands has one about every 60–70 m of route, the Riverbank about every 130 m |
| Safe bubble (no spawns) at an entrance or checkpoint | 15 m radius | beyond the 9.5 m visible ahead plus a step; GGG stopped spawns near map entrances; Diablo III guaranteed a monster-free entrance area |
| Longest walk with no encounter | ≤ 60 m (15 s) on the main route | Blizzard raised Diablo IV's density to cut downtime between packs; PoE2's longest empty stretches are 20–40 m (Farmlands), ≈25 m (Village), ≈100 m (the Riverbank's tutorial) |
| Monsters a metre of main route | the band of the zone's PoE2 area: halls 0.07–0.20 (the crypts), open ground 0.15–0.34 | PoE2's `WorldAreas` density calibrated on captures; `density-pacing.md`, D1 |
| Pack spacing | packs in one room or on one stretch of route ≥ 21 m apart; along the route, what the density gives (PoE2: 16–35 m in the Village and Farmlands, 20–60 m in the Riverbank) | §3 aggro (two packs closer than 21 m pull each other); D3 |
| Pack size, magic and rare chance | the area's own data | `Assets/Game/Content/Areas/Area_<Zone>.asset`; `Docs/CombatMaths.md` §4, row "Pack size" |
| Far-side pack points | only in fight areas ≥ 15 m, in the far half from the route's entry; like every point they draw from the area's whole pack list | §3; C4 |
| Branch share | 20–40% of the main route | `Docs/ArtStandards.md` §1; there is no PoE2 measure behind it |
| Exit at the far end | route distance to the exit ≥ 90% of the farthest reachable point | GGG's Azak Bog fix |
