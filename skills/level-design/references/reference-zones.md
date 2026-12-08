# Reference zones: The Riverbank and Ogham Farmlands (plus Ogham Village and PoE2 1.0's Act 5)

Copy **structure**, never art or data. The measurements are from recorded PoE2 zone clears (scale-corrected, ±25%);
the slot lists are poe2db's topology strings. Widths, room sizes, route lengths and times transfer as they are: our
framing matches PoE2's and the hero walks at PoE2's base speed.

## The Riverbank (PoE2 Act 1, G1_1, level 1): a narrow-path river band

**Slots (poe2db, 5 variants):** entrance, tutorial1, tutorial2, lumberjack (filler banks, 1–3×), crossing / crossingS /
bridge / Snobridge, river_to_riverbed2, _creekbend, _stream, source/sink/join, deadend, arena_riverside or
arena_crossing.

**Measured (5 runs):**

| | |
|---|---|
| Shape | a snaking band; the river doubles back so the exit is only ≈45 m in a straight line from the spawn after ≈270 m of walking (straightness ≈0.2) |
| Spine | the river beside ≈80% of the route, crossed only at 2–4 plank or log bridges (≈2–3 m wide: crossings, never fight spaces) |
| Path widths | typically 5–8 m; clearings ≈13 m |
| Beats in order | shore pocket → Wounded Man (story NPC, under a light shaft) → first chest + red tutorial barrier at a bridge (first quarter) → checkpoint 1 at a bridge (≈45%) → filler banks with log-pile blocker clusters → checkpoint 2, a torch-and-boulder set piece at the arena mouth → the boss clearing → the gate ramp |
| Packs | small (1–5), all melee, 35–70 m apart; one ≈100 m stretch with none (a weakness) |
| Arena | riverside rectangle ≈2:1, ≈20 × 15 m to 25–30 × 12–15 m, river on one long side; exit gate at its up-screen corner |
| Edges | dead forest, roots 1–3 m, rapids; camera side low or bare-branched |
| Time | 4:08–5:27 story runs |
| What the seed changes | the middle (a big clearing with a horde and side loop; a dead-end thicket; a third crossing), the approach's screen bearing |

**Copy:** the river as a one-way spine with bridges as fixed chokepoints (N3); a story NPC at the start; the first
reward on the route in the first quarter (T2); a checkpoint mid-route and one at the arena mouth (T19, B8); a fixed
end piece (the arena) with the exit at its far corner (B9); filler banks as the varying middle (G1).
**Don't copy:** the empty 100 m stretch (D4); the dead end that paid nothing (T10); tutorial barriers (the game has no
tutorial yet, and no quest mechanics in maps).

## Ogham Farmlands (PoE2 Act 1, G1_13_1, level 12): a large open map of walled fields

**Slots (poe2db, 16 variants):** hunting_grounds (entrance), end ×2, block_exit (1–2), village_transition or
village_transition_extended, hamlet, quest (Una's Hut), block (3–4), boss (×2: the Crop Circle). Ten of the sixteen
strings are near-identical; variation is the order of hamlet / quest / block / boss and the extended transition.

**Measured (2 runs, the fork family):**

| | |
|---|---|
| Shape | a straight band ≈3:1 (≈190–230 × 60–80 m), entrance + waypoint at one end, exit crossroad at the other |
| Structure | a grid of walled fields ≈18–25 m each (about 3×3 PoE tiles), joined by 3–4 m gaps and gates in 0.8–1.5 m dry-stone walls; a true dirt road (6–8 m between fenced tall maize) only near the exit |
| Beats in order | entrance pocket + waypoint + checkpoint → fields (one pack each) → wagon pile next to a long hut narrowing or blocking the lane → fork: Una's Hut (quest, checkpoint at the porch) on one arm → wheat field with the Crop Circle ambush (a ≈10 m flattened disc, fast dog pack + rare) near the end → checkpoint → exit crossroad (an X of 5–6 m lanes between fenced maize; exit arm ≈15 m to the gate, checkpoint at the door) |
| Packs | one per field, 15–25 m apart, 3–8 each (PoE2's mean 6.1), ranged ones across a field; 0.20–0.31 monsters a metre of route |
| Checkpoints | 4–5 on ≈275 m: entrance, Una's porch, before the Crop Circle, exit door (+ the hamlet) |
| Edges | fenced tall maize (a hard, opaque edge), dry-stone walls, dark woods |
| Crops | wheat is walk-through side space that hides player and monsters (only a faint 3–4 m pale patch round the player); maize is never entered |
| Huts | Una's roof dissolves (stipple, ≈0.2 s) inside an area round the hut; other huts never fade |
| Time | ≈3 min to the exit fighting on the way; 5:54–8:43 full clears |

**The Farmlands recipe** (what every open-field zone should be able to reproduce):
1. **A road, or a chain of lanes, as the walkable core** on the main route (N4); route edges carry a road edge type.
2. **Walk-through fields as side space**: fields as rooms of 15–22.5 m (2 × 2 to 3 × 3 of the 7.5 m pieces) off the
   road, each with one pack; tall crops never on the route or in fights (N11).
3. **One forced detour around a large blocker cluster**: a wagon pile or wreck as one big readable mass across the
   road (a one-of-a-kind piece or a fill cluster), the route stepping into the fields round it.
4. **One fork with the quest hut**: the hut sits on a short arm (≤ 30 m, T11) whose end pays off (the quest and a
   checkpoint at the porch), the other arm continuing to the exit.
5. **A recognisable exit piece opposite the entrance** (T4, T6): one fixed room with the exit and a checkpoint,
   flanked by "blocked" decoy arms that read as closed.
6. **One ambush set piece in the last third** (a cleared circle in a crop field: 12 m, a fast pack) (D7).

## Ogham Village (PoE2 Act 1, G1_13_2, level 13): a set, burning village

A bent band from a palisade gate to the arena along the castle wall (the tall north edge); a safe pocket at the
entrance with waypoint and checkpoint; hut islands with lanes between them (the player is never put behind a roof);
squares ≈14–17 m; checkpoints at the entrance, mid-route and the arena neck; a ≈28–30 m arena with one 6 m neck from
the south-west and the exit up stairs behind the boss.
**Copy:** the tall wall on the far side as the edge to follow; the arena neck with its checkpoint (B8); hut islands as
large blocker clusters making loops.

## PoE2 1.0's Act 5 (ExileCon 2026 footage): structure only

From one demo run at monster level 54–55. **Not measured:** the stream's scale was never calibrated against a
character, so take no metres from it; the quotes are machine-transcribed. Act 5 is not in the installed client at
build 0.5.5.10 (`WorldAreas` has no `G5_` row), so this footage is the only source until a client with Act 5 is read.

| Zone | Structure |
|---|---|
| Oriath Harbour | A wet quay at night; lanes and yards of setts; the boss yard is the Twilight Watchpost, an open square with banners on its edge; the act's first safe area is a building in the zone (Cedrus' Hideaway: stash, waypoint, well), with a spyglass vista from its top (N5) |
| Slums of Theopolis | Rubble lanes between ruined walls and collapsed roofs, with named sub-areas off them, each a set piece with a story (Wretched Men's cages, The Fallen Sister's garden cottage, a smugglers' den); the boss yard is the Orphanage, a square ringed by burning debris on its edge |
| The Cisterns | An orthogonal maze of right-angled walkways along deep pits and channels, under a rampart; the walk is lit only by grate light from above, a chain of pools (N1); the boss, the Vermin Lord, fights along a corridor (B12); the exit is a hatch into the next zone's floor (N6) |
| Plaza of Patrons | Daylight after three night zones; terraces joined by balustrades and a long roof as the edge between levels; statues that are monsters (D11) |

**Copy:**
1. **Every area distinct, at most two alike.** Act 5's areas each change theme, monsters and "vibe"; Act 3's runs of
   jungle and Vaal are what GGG names as the thing not to repeat. For a layout, our reading is that a zone's macro
   shape and set pieces differ from its neighbours'; the level spec says how.
2. **Set pieces as named sub-areas** with a story and often a rare (N14, T10).
3. **The boss yard in a city:** an open square inside the lanes, its props and fire on the rim (B4).
4. **The corridor boss** where the boss pushes the player back (B12, with its intersection rule).
5. **Light as the loud cue** where an interior has no road or river (N1); **a transition the world tells**: under a
   wall and out through a hatch (N6).
6. **A safe area can be a place inside a zone:** Act 5's first is a building in its first zone (stash, waypoint,
   well), not a town of its own; where a zone holds one, it sits in a safe bubble (D5, T20).

**Don't copy:** the Cisterns' maze as a whole (T9: it cost a first-timer a loop even with checkpoints); a run of
neighbouring zones on one theme.

The Cisterns are the nearest PoE2 structure to a sewer zone such as the Waterlogged Culverts (walkways along pits and
channels under a wall, light from above as guidance, a hatch as the way out). That match is our own judgement. Read
them for the spine and the light, not the maze.

## Using them

In the level spec, name the reference zone or zones, list what is copied (by the numbered items above) and what is
deliberately not. Metres carry over unchanged. Name the reference area (the nearest PoE2 area of the same kind) and
its graph count: the zone gets that many graphs (`tile-generation.md` G1) and copies its footprint and route length
(G26, `zone-size.md`). Of the zones above, the Riverbank has 5 graphs and Ogham Farmlands 15, in two families: a long
band of fields (01–08) and a wide square (09–16); Ogham Village has 12.
