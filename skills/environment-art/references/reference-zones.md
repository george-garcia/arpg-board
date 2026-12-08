# Reference zones: what PoE2's zones are made of, and what to copy

The readings come from the director's recordings of PoE2 zone clears and his PoE2 screenshots, inventoried for art in
`Docs/Studio/research/environment-art/G_env_inventory.md` (frames in `frames/inventory_*` beside it), and from GGG
artists' own pages (`F_video_notes.md` in the same folder). Everything below was seen in those recordings and
screenshots unless the sentence says otherwise.

Values are Rec.709 luma 0–255 on the director's captures. His recordings lift blacks (void ≈26–31) while his
screenshots are much darker (floor ≈26), so **copy the order and the gaps between layers, never the absolute
numbers**, and measure our own capture path the same way with
`/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/value_band.py` (to be moved into the game repo's Tools/).

## 1. The Riverbank (Act 1, area 1)

- **Kit:** about 10 families of 2–5 variants: white-water river, 1–2 m dark bank drops, ≥5 dead-tree shapes, fallen
  trunks, root and driftwood tangles, stumps, log stacks, boulders, ≥4 plank bridge builds, tan grass tufts 0.4–0.8 m;
  two one-off end pieces (the encampment barricade, the exit palisade stair). No walls, huts, crops or living foliage.
- **Ground:** soft material changes by scatter density and stone size; hard changes only where height changes; no seam
  on a tile edge; the path is a paler gravel band that bends with the route, its centre bare. No puddles.
- **Camera side:** low: water, a 1–2 m bank, or bare see-through branches. **Far side:** trunks and root walls.
- **Weather:** rain, one direction, always on. Cold flat overcast; warm light only at goals (chest beam, checkpoint
  torch, camp).
- **Values:** floor p50 79, edges 64, background 51, characters 76 (p95 105); the brightest large surface is the river
  (unwalkable).
- **Story:** a lumber and mill zone: log stacks, sawn stumps, the camp barricade; the boss is a miller (the zone's
  breakdown is in `Docs/Studio/research/environment-art/B_poe2_breakdowns_and_zones.md`).
- **Copy:** a small kit repeated (8–12 families, 3–5 variants each); bridges that look broken but keep a full 2–2.5 m
  deck; the path drawn by ground, not by props.

## 2. Ogham Farmlands (Act 1; the director's favourite)

- **Kit** (from the recordings and from GGG environment artist Patrick Manson's ArtStation page on the zone):
  - dry-stone walls, 0.8–1.5 m high, 0.6–0.9 m thick, mossy tops: straight runs (two lengths), L-corner, gateway
    pillar with capstone, broken ends stepping to rubble, a collapsed run (Manson shows 4 forms + the collapsed gap);
  - wooden stake fences (one run style, uneven tops, heavy posts) with a stile and a gate ajar; 1.2–1.5 m picket fence
    on the walk side of every maize stand;
  - crops as square sections: tall walkable wheat 1.5–1.8 m filling whole walled fields wall to wall, scraggly
    harvest wheat, maize 2.5–3 m behind fences, weeds; a crop circle made with geometry nodes;
  - wagons whole / bare hoops / jammed pile; carts upright / tipped and briar-grown / loaded; thatch: standing hut,
    flat collapsed disc, collapsed longhouse with crossed rafters;
  - briarthorn: dark vines with red thorns, 1–1.5 m tangles, always touching a prop, wall base or zone edge;
  - posed livestock carcasses in herds (≈8 cows, ≈12 sheep and 5 lambs; ≥4 coats, ≥4–5 poses), broken troughs,
    rotting feed, flies; a well; scarecrow frames (one design, 2–3 poses).
- **Ground:** cobble-in-mud road following the route (straight and junction tiles), ragged 1–2 m cobble-to-dirt
  transitions with tufts on the seam, darker soil and tufts along wall feet. Dry in the recordings; Manson's road shows
  puddles and cart ruts and a wet pen mud.
- **Camera side:** walls ≤ 1.5 m; maize never between the camera and the lane. **Far side:** walled fields, maize.
- **Wheat reveal:** a pale disc ≈3–4 m round the player, ≈20–30 luma above the wheat, no silhouette. How PoE2 draws it
  is technical art's to read: it belongs to PoE2's grass
  (`Docs/Studio/tech/rendering_design/07-ground-grass-decals.md`) and is not a fade. The game has no foliage reveal
  (the technical-art skill's `occlusion.md` O6).
- **Values:** floor p50 73 (p5–p95 53–102), edges 57, wheat 57, characters p95 ≈113; overcast, no hard sun shadows;
  grey-brown desaturated grade; the only bright accents are the waypoint, checkpoints and VFX.
- **Story:** blight and abandonment: dead cattle by their troughs, a flattened crop circle, collapsed huts, briar
  creeping over carts; the next zone (the Village) burns.
- **Copy:** walls are the structure; every family ships states, not just variants; story clusters with one sentence
  each; at least one blight cluster per 3–4 fields.

## 3. Ogham Village (Act 1)

- **Kit:** round wattle huts in four states (whole, burning, collapsed, roofless ring); burning timber frames; ≥5
  wagon and cart variants; woven fences; stake obstacles; firewood stacks; a watch tower; the 8–10 m castle wall with
  lantern alcoves; tall maize; the executioner's stage.
- **Ground:** curved wheel ruts that bend with the route; no puddles.
- **Camera side:** **not** always low. Full hut roofs and maize sit at the bottom of the screen, but only where lanes
  run up-screen between them, so the player is never behind one (the exception in `dressing.md` E2).
- **Weather and light:** smoke and embers in one direction; warm brown haze; fire is the key light; values stay
  compressed even beside fire (fire p95 ≈127).
- **Values:** floor 70, edges 63, background 53, characters 79.
- **Copy:** damage states over new assets (hut whole → burning → collapsed → burnt ring).

## 4. Underground: Tomb of the Consort (Act 1) and The Black Chambers (Act 3)

The Waterlogged Culverts' nearest references (brick and iron underground, flooded), with Act 5's Cisterns (§6).
- **Edges:** camera-side walls cut to black caps; black void beyond the tiles; tall carved walls on the far side.
- **Ground:** one patterned flagstone set with scatter and rubble for variety; floor emblems and cracks in the tomb
  (≥4 motifs in the director's screenshot 0030; his note on 0031: "not a plain floor").
- **Light:** lit islands: floor p50 ≈65–90 (≈118 by a brazier), walls ≈50–60, void ≈30; warm braziers against cold
  ambient.
- **Flooded pits (Black Chambers):** dark, still water **below** the walkway, its value close to the walls (p50
  ≈53–59), faint ripples, no bright highlights, never walkable.
- **Copy for the Culverts:** the void is the darkest value and the floor the brightest non-VFX area; water below the
  walk and darker than it; one flagstone or brick set per space with a story layer on it (`dressing.md` S5).

## 5. Other zones in the director's screenshots (his art direction)

The quoted words are the director's notes on the screenshots
(`Docs/Studio/research/environment-art/screenshots/notes.md`); the counts were read from the stills. The stills are
not kept in the game repository; `G_env_inventory.md` describes each one.
- **Red Vale (0006):** "the ground tells a story": masses of rusted weapons fused into blobs, rust stains, mud,
  shrubs, leaves, sticks, all of it floor decoration, every stretch unique. It is the direction behind `dressing.md`
  S5.
- **Clearfell (0009):** "a big logging operation": sticks everywhere, ≥4 log-pile builds, 3 stump types. It is the
  direction behind `dressing.md` S8.
- **Vaal city, Act 3 (0022–0029):** every surface adorned and every piece has a reason; walls composed in layers
  (frieze, relief panels, a story inlay, a base course, objects at the foot); 3–4 slab sizes, no two neighbours alike;
  the culture's beliefs and technology shown in its objects. It is the direction behind the K-rules of `kit.md` and
  `lookdev.md` Z6.
- **Tomb of the Consort (0030–0031):** urns grouped by the dozen in 3–4 shapes; a themed floor (§4 above).

## 6. Act 5 at PoE2 1.0 (ExileCon 2026): Oriath Harbour, the Slums, the Cisterns, the Plaza of Patrons

One demo run per zone on GGG's stream, with the game director, Mark Roberts, commentating; notes, frames and values
are in `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md`. The stream's encode is darker than the
director's recordings: **compare its layers and zones with each other only.** Everything below was seen on the stream
unless the sentence gives it as Roberts' words; his quotes are machine-transcribed, because the stream has no
captions.
- **Harbour (night, rain):** wet setts in running bond, worn steps, plank stairs and piers to black water; houses read
  as big tile roofs at the screen's edges; sandbag courses, a log palisade, tents, barrels massed on the low side,
  lanterns on posts along the walk, banners in the boss yard. Rain over the whole frame, and Roberts says GGG had to
  make "wet versions of all the monster textures" because dry monsters "look strange" in it.
- **Slums (night, dry):** broken flags with **terracotta tile shards** from the collapsed roofs above: the floor
  carries the collapse. Ruined walls, collapsed roofs with rafters showing, dead trees, cages. Each sub-area is a
  minimap label with one story (the Wretched Men's cages; the Fallen Sister's pristine cottage and garden, the zone's
  brightest floor; the Orphanage boss yard with fire on its edge, not its floor).
- **Cisterns (underground):** ashlar and brick walkways along deep pits of **dark, glossy red-brown filth** and
  cockroach nests, black water under plank bridges; tall brick walls into black; an orthogonal maze. **The walk is lit
  only by patterned light through overhead grates**: each pool is the brightest non-VFX area; between pools the walk
  falls dark. Roberts: "Horrifically gross … just filthy".
- **Plaza (first daylight):** a themed floor (pale slabs in a diagonal lattice of brick bands, grass in the joints),
  balustrades and a terracotta roof as the level edge, planters with autumn trees, urns, statues that are monsters
  (Roberts: "looks cosmetic. That is a monster"); entered through a round grated hatch from the Cisterns.
- **Values (play-area p50):** Cisterns 14, Slums 21, Harbour 23, Plaza 32. Dark by intent at the act's start,
  brightening "further and further west" as Oriath's classes rise (Roberts). Floor over edge ×1.4–5.1 (×2–5 in nine
  of twelve frames); underground background 1–4.
- **Story:** Roberts: "you have to just think about everything, like what happened here, what were they building, what
  were they making, why were they doing it … you need 10 times[,] 100 times even the level of decorations" of a
  natural zone. He also says every area is distinct, with no more than two sharing a theme.
- **Copy:** dressing density by function in a settlement (trade, work, war), far denser than a wild zone; the floor's
  scatter matching what fell on it; one warm zone hue against grey-brown; story spots with a name and one picture.
- **Copy for the Waterlogged Culverts** (with §4): the walk lit through grates and drains overhead. The grates are
  kit pieces: the visible causes of lighting's `opening` lights, with the cookie masks lighting makes their pools
  from (`kit.md` K15; the lighting skill's RG5, RG11). Pits and water beside the walk are dark and glossy (wet by
  specular, not by value: filth and water p50 10–14 under a walk of 51–56); the void is black. A wet zone needs wet
  versions of its monsters, which are the character makers' and technical art's to provide.

The story questions a zone must answer are in `lookdev.md` Z5; the answers belong to the zone's own files.
