# Anti-patterns, ranked, each with the check that catches it

Ranked by (1) whether a studio changed a shipped game over it, (2) how widely players agree, (3) agreement across
games. The rule that fixes each is in brackets.

| # | Anti-pattern | Evidence | Check that catches it |
|---|---|---|---|
| 1 | **Dead-end branches with no payoff that look like the main route**: players take them and walk back | GGG removed the Drowned City and Utzaal dead ends; Blizzard re-laid nine-plus Diablo IV dungeons and added endcaps; GGG's lead level designer: dead ends must reward and be short; one recorded Riverbank run had a 46 s empty pocket; a ≈6k-upvote Diablo IV post and PoE2 tier lists | `unpaid_dead_ends` = 0; dead-end depth ≤ 30 m; branch edges narrower than the route and without the route's cue [T10–T12] |
| 2 | **Required objectives in side rooms, or "find N things" hunts** | Diablo IV moved objectives onto main paths; GGG's Infested Barrens bottleneck and extra Soul Cores; GGG dropped "kill all rares" | every required slot on the route in the sweep [T2, D9] |
| 3 | **A large square zone with the boss or exit anywhere** (high search time) | Azak Bog made rectangular with the boss at the far end; GGG cut its 15 largest maps | `exit_far_share` ≥ 0.9, `aspect` ≥ 2 [T4, T5] |
| 4 | **Oversized zones with sparse content between beats** | GGG's Act 3 shrinks; maps called too sparse (reported at third hand); Diablo II's Act IV layouts scrapped as too empty; a ≈100 m empty Riverbank stretch | footprint and route inside the reference area's range (`zone-size.md`, G26); `max_walk_between_packs_m` ≤ 60 [D4] |
| 5 | **A long walk back after the last objective** | Torchlight II's end portals; GGG moved the end checkpoint next to the final altar; Diablo IV beta complaints | exit within 20 m of the last objective [T3, B9] |
| 6 | **Mazes and convoluted layouts** | Hidden Grotto's "claustrophobic maze-like spaces" opened up; PoE2 0.3's "simpleton maps"; maze maps at the bottom of tier lists; Diablo III avoided Diablo II's Maggot Lair | ≤ 3 choices per junction; dead ends ≤ 4 (`dead_ends`); one macro shape per graph [T8, T9, T13] |
| 7 | **Narrow corridors as fighting space; ranged packs in tight spaces** | a GGG environment artist dislikes "real skinny hallways"; GGG cut ranged monsters in Lost City and Azak Bog; melee and minion threads | fights only in 12 m+ rooms [C1]; how many ranged packs an area draws is set by its pack list, not the layout (C5 is retired) |
| 8 | **Attacks from off-screen**: ranged monsters behind the player, routes running down-screen | Diablo IV added a far camera because of it; only 6.7 m is visible behind the hero | `downscreen_share` ≤ 0.25; far-side pack points in their room's far half, `pack_points_on_near_side` = 0 [T7, C3, C4] |
| 9 | **Uneven density**: empty stretches beside overpacked rooms; pulling several packs at once | GGG admitted inconsistent room density; its move to more, smaller packs | packs by metres of route at PoE2's density; packs sharing a stretch of route ≥ 21 m apart [D1–D3] |
| 10 | **The environment hiding the player or monsters**: tall camera-side walls, roofs, tall foliage | PoE2 cuts up-screen-facing walls; Diablo IV keeps the foreground off the play space; PoE2 clarity threads; wheat hides units in PoE2 | `occluded_feet_share` ≤ 0.05; Unity ray-cast; no route in crops; roof fades [N9–N11, G8] |
| 11 | **Blockers that stop movement but not projectiles, with no visible reason** | PoE's green / yellow / red walkability paint; Last Epoch's pillars | every non-walk slot typed low or tall, each tall one saying whether it stops shots as PoE2's like piece does [C8] |
| 12 | **Hard-to-see or badly placed checkpoints; no checkpoint for long stretches** | GGG added and moved checkpoints repeatedly | `max_checkpoint_gap_m` ≤ 120; a checkpoint at entrances, exits, quest and boss doors [T19] |
| 13 | **Anchors that can vanish**: the boundary collapses, walkable ground ends up outside (inside-out) | GGG's Cemetery inside-out seed | anchors never optional; no "extends outside the TileMap" error, `unreachable_cells` = 0 [T16, G3] |
| 14 | **Layouts that need a movement skill** | Hidden Grotto | Unity walk PathComplete with base movement; the no-movement-skill pass [C9, R5] |
| 15 | **Graphs that rarely generate first time** (rooms too close, missing keys) | PoE flags graphs under 60–70% first-try success | no client error and no retry on any swept seed [G11] |
| 16 | **Set pieces dropped into finished layouts** | Betrayal's set pieces became inaccessible | set pieces are graph nodes, overlays or feature rooms [G14] |
| 17 | **Same-looking zones that differ only by texture** | Diablo IV forums; Blizzard's toggleable dressing and transition tiles as the counter | each zone has its own hook landmark and guidance vocabulary [N1, N5] |
| 18 | **Rules nobody can learn**: realism or variety breaking consistency | "it doesn't have to be realistic. It just has to be consistent" | the consistency sheet in the level spec [N13] |

## Good patterns, for contrast (the ones to reach for)

Elongated zones with the target at the far end; required beats on the route; checkpoints at entrances, exits and
every ≈100–120 m, visible; branches that pay off and are short or loop back; soft guidance (a road, a river, light at
exits); a readable walkable boundary; even density with more, smaller packs; character-first contrast; footholds
before big fights; fight areas growing through the zone; generator guardrails (anchors that always spawn, failures
treated as authoring faults, sweeps).
