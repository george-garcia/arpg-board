# Where environment art meets level design, lighting and technical art

What this craft decides, what it leaves to another craft, and the rules that hold at each meeting point. H1–H4 are
this skill's rules for the layout; the lighting rules named (RG5, RG8, RG12, LH4) are the lighting skill's.

## Whose decision is whose

| Decision | Whose |
|---|---|
| Look development (concept and target images, the grey kit, the in-engine showcase); the art of every tile and kit piece inside level design's sockets and walk rectangles; variants and states; the zone's material set, its recipes and decal atlases; set dressing and storytelling props; foliage and water assets; composition from the game camera; the art bible and the kit list | Environment art |
| Walk rectangles, sockets, the graph, markers, collision on walkable space | Level design |
| Lights, fog, haze and grade; the kinds of light socket and every light's values; the review rig | Lighting |
| Shaders, graphs, renderer features, validators and budgets | Technical art |
| A zone's story (its brief); how dark a zone is; the target image; anything project-wide in the look; anything players will feel; a change to one of the game's written rules | The game's director |

**Which rule wins.** The director's direction first; then the game's rule pages (`Docs/ArtStandards.md`); then this
skill's craft rules; then the research notes. Where the research disagrees with one of the game's written rules, do
not silently follow either: state the departure, where and why, in the art bible's departures section, and treat the
new rule as a proposal until the director has decided.

**The director's calls**, never settled inside the work:
- the story layer of a zone whose brief doesn't settle it (Z5);
- a change to one of the game's written rules;
- anything players will feel: a blocker, a camera-side exception, a crop in a lane;
- placing human or humanoid bodies before their character or monster models exist (`dressing.md` D6), buying an
  asset pack, or anything listed in `Docs/PARKING_LOT.md`.

## 1. Level design (H-rules)

**H1. Level design's grey tiles are authoritative.** Art replaces their look inside the sockets and walk rectangles;
it never moves a walk edge, a socket or a marker. GGG works this way: grey tiles first, final art replacing them
(Blake, 2017); the Vault of Kamasa was reskinned on the same tile shapes so level design didn't "redo all the walking
area" (Blake and Fabian, 2025). *Check:* level design's Unity walk and occlusion checks are re-run on every dressed
seed (`review.md` A1–A3).

**H2. Anything that would change the layout is level design's decision.** Say what the art needs and why; the layout
is changed by level design or not at all. Expect a re-layout round after art replaces the blocks (GGG's Steven: the
level is reconstructed once the art comes back, because composition changes). *Check:* the layout's files are as
level design left them.

**H3. Kit dimensions come early.** The grey kit with real dimensions is made while the layout is still being
designed, so the greybox works with real sizes (`lookdev.md` L1). *Check:* its dimension sheet matches level design's
asset list.

**H4. Separate the walk footprint from the visual skin.** A tileset's footprint and sockets are level design's; its
look is environment art's, so a skin can be swapped without touching the footprint. GGG's Fabian lists the cheapest
variety moves: accent one element, build from a subset, swap materials and colour, cut 90%, mash two sets, change
context or which surface is walkable. *Check:* every kit piece records the footprint it skins (the kit list's "Req"
column).

## 2. Lighting

Lights, fog, haze and grade are lighting's. Where they meet the art:

- **The review rig is the light the dressed zone is judged under until it is lit.** The "basic light" of
  `Docs/ArtStandards.md` §2 EA16 and EA27 is one neutral rig that lighting supplies for every zone: a white key at a
  fixed direction to the camera, a neutral grey ambient, no fog, haze, grade or bloom (the lighting skill's RG12; its
  values in that skill's `metrics.md` §4). It is in from the first dressing pass (`dressing.md` S1), every material
  and value is judged under it, and the zone's own rig replaces it when the zone is lit. Environment art never lights
  a zone and never retunes the rig: a floor that fails V2 under it is a material fix (`readability.md` V7). *Check*
  (RG12's): every value-band capture names the review rig; a zone's own key never appears in a capture of the dressed
  zone before it is lit.
- **Sockets are named by lighting's kinds.** Lighting defines the kinds and their values; environment art names
  sockets by kind. Every light-carrying prop gets an empty `LightSocket_<kind>` at its flame or lamp, with a kind
  from the zone's table (the lighting skill's RG5: `candle`, `torch`, `brazier`, `lantern`, `opening`, `glow`,
  `beacon`, `exit`, and the zone's own in its lighting spec), listed in the kit list's light sockets table, so the
  light is spawned at it. This follows Obsidian's light anchors on props; the spawner is technical art's (its
  `lights.md`). A source with no kit piece at the light's position is a light lighting places with no prop under it (a
  light-only object, the lighting skill's RG11; older notes call it a marker), never a socket: environment art builds
  its visible cause. A kind the zone's table lacks is lighting's to add, never a name invented
  here (`kit.md` K15). The socket is a mount: the object's `Lights` block (`<object>.lights.json`, PoE2's) names it
  by `bone_name` and holds every value, which are lighting's; the kind suffix picks no value.
  *Check* (RG5's): every `LightSocket_<kind>` in the kit list uses a kind in the zone's table.
- **No mist sheets or light-shaft cards** (`kit.md` K16). PoE2's fog is the area's own fog, lit by every light on
  both display bundles (`Docs/Studio/tech/rendering_design/05-gi-fog.md`), so neither is a kit piece. A fog card is an
  effect and belongs to the vfx skill.
- **EA3 on the lit frame is lighting's hard check LH4; environment art reads its result.** This skill's A4 measures
  the floor over its edges under the review rig; lighting's LH4 measures it again in the lit captures
  (`review.md` §3).
- **What lighting needs from the art** (the art bible §4 and the look-development files): the value band and palette
  intent (V1), the mood images (L3), the materials that are wet or emissive, and the "Notes for the lighting skill"
  sections of `Docs/Studio/research/environment-art/F_video_notes.md` and `G_env_inventory.md`.
- **Emissive materials are light sources in PoE2.** Sannikov, 2023, says so; at ExileCon 2026 he showed the GI pass
  giving "emissive surfaces + ao + indirect lighting" from what is on screen. Flag every emissive material with its
  intended brightness so lighting can pair it with a light. The emissive's value, its bloom and its light are then
  set together in the kind's row, which is lighting's (the lighting skill's RG8). What a candle's, a lamp's or a
  point of interest's material may glow, by its step on the ladder of light sources (the lighting skill's RG5a;
  `Docs/ArtStandards.md` §3 LT18), is `readability.md` V4.

`Docs/ArtStandards.md` §2 EA16 and EA27 still say "basic light". Both are true of the review rig (in from the first
dressing pass; final lighting is lighting's), so read "basic light" as the review rig, and EA27's socket as one of a
kind lighting defines.

| Where the crafts meet | The split | The lighting skill's rule | In this skill |
|---|---|---|---|
| Socket kinds | Lighting defines the kinds and values; environment art names sockets by kind | RG5 (check: every `LightSocket_<kind>` in the kit list uses a kind in the zone's table); RG11 (markers) | `kit.md` K15; the kit list's light sockets and visible causes tables; `dressing.md` S11 |
| "Basic light" | The review rig, supplied once by lighting; the zone's own rig replaces it | RG12, values in its `metrics.md` §4 | `dressing.md` S1; `workflow.md` stage 2; `readability.md` V1, V7; `review.md` A4; `lookdev.md` L7; the material set board; the art bible §4 |
| Mist | None: PoE2's fog is the area's, with no sheets | its `atmosphere.md` | `kit.md` K16 |
| Light-shaft cards | None: every light lights the fog on both bundles | its `atmosphere.md` | `kit.md` K16 |
| EA3 on the lit frame | Lighting's, as hard check LH4; environment art reads the result | its `review.md` LH4 | `review.md` §3; `readability.md` V7 |

## 3. Technical art

Environment art never writes shaders. A material is a recipe over technical art's graphs (PoE2's `.mat`:
`materials-ground.md` M17), and the validators and budgets a piece is held to are technical art's.

When the look needs a shader, a shader feature, a renderer feature or a tool that doesn't exist, the need is technical
art's to build. State it with what it is for and an acceptance test written as a capture or a number someone else can
check, and list it in the art bible's departures section. Until it exists, work on the existing graphs and templates
and mark the gap in the kit list.

The systems the look stands on, and where the technical-art skill describes each:

| System | For rules | The technical-art skill's reference |
|---|---|---|
| The layered ground (world-space, height blend, per-corner ground types) | M4, M16 | `ground.md` |
| Wetness, puddles, route wear and the worn-grass threshold | M5–M6, W5 | `ground.md` |
| The kit material (contact dust and fade, top-down accumulation, vertex grime, per-placement variety) | M9–M10, K13 | `kit.md`, `contact-fade.md` |
| Direct-light micro-shadowing from AO (and bent normals) | M8 | `kit.md` |
| Ground decals with no hard line, in instanced atlas families | D4–D5, P3 | `decals.md` |
| Depth-faded parallax rubble ground | D1–D2, P4 | `decals.md` |
| Water: flow, murk from layered sediment, shore bands, controlled highlights | W1–W6 | `water.md` |
| The ground pass after generation (wet and wear mask) | M4, M6, S2 | `ground.md` |
| Import validators (budget class, textures, shadows flag, axis share, slivers) | P1, K10, K12–K13 | `tools.md` |
| The dressing builder (placements, instancing) | S2, P3–P4 | `tools.md` |
| The roof fade and the see-through cut | K22 | `occlusion.md` |
