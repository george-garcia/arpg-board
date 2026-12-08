# The rules everyone forgets

One entry each; the rule's full text, evidence and check are in the reference named by its label (`SKILL.md`'s table
says which file holds which labels).

## Story, light and value

- Write what happened here before any image; one hook from a real photo; every decay has a cause (Z1–Z3).
- A zone's story is its brief's and the director's. What the brief doesn't answer is put to the director and waited
  for, never invented (Z5).
- Judge every material and value under lighting's review rig, never a light of your own; name sockets by lighting's
  kinds; a source with no piece at its light is lighting's own light-only object, and environment art builds its visible cause
  (`boundaries.md` §2).
- A wall lamp is a bare lamp on an arm, as PoE2's are: no hood, its socket 1.4 m up and 0.40 m off its wall's face,
  and the wall's material, not the prop, keeps that wall in the band, as PoE2's wall does (K15; the lighting skill's
  RG5).
- Walkable floor lighter than edges and background, by value, in greyscale, in motion (V2, V8); darkness from light,
  not dark paint (V3); lit surfaces and candle flames under the characters, points of interest above them, a small
  source's own body as bright only where lighting's row allows and its light doesn't spread, nothing at the effects
  (V4; the director's ladder of light sources); saturated red only for blood and telegraphs (V5).

## Materials and ground

- One named material set per zone, 5–8 base materials, built before the tiles (M1); one main floor per space; never a
  seam on a tile edge (M3); world-space ground laid per corner as PoE2 lays it: the zone's ground types in its ground
  rules, one material a corner of the 2.5 m grid, at most four a cell, no splat or macro variation (M4).
- Paint where each ground type lies on the tiles' and rooms' corners, in the dressing file's `ground`, as PoE2's
  tiles carry a type on every corner; a trim on the corners of an edge's line, never corner rules (M16).
- A ground type's materials of one look are PoE2's weighted variants (two to six; one paving's states, its bond
  moved); its deposits go into the list, a variant, a sprinkle or an edge type of their own along the walls (the Apex
  of Filth's trims), blended by PoE2's 1% height rule, so author each material's height in the main floor's
  distribution (M16); the dressing reads the floor's own corners.
- A per-corner floor blends through the zone's own corner mask atlas, never the test one: PoE2's layout and border,
  fixed by technical art's check, and our own masks of PoE2's kind, hard and eroded, a lone corner one patch
  (`corner_masks.py`; M16 "The corner atlas").
- Wetness darkens mid-tones and fills low spots first; wear and wet follow the route; grass thins along path edges in
  patches, never along tile edges (M5–M6). On PoE2's ground the wet look is each material's own wet graphs and the
  frame's wetness target, never a damp band or a route mask (M19).
- A material is a recipe, PoE2's `.mat`: a base graph and tweak graphs with their parameters, never a Material
  Variant; textures in PoE2's slots and packing; a ground layer carries PoE2's keys (`UVTiling` over the zone's
  `ground_scale`, a height curve that isn't flat), and the ground rules are `.mtd` lines (M7, M17, M18).
- Water is a flat section with a family's shadertype material; its numbers are the area file's `water` section,
  PoE2's keys, environment art's to write (W1, W7); decal families are `.atlas` files (`materials-ground.md`
  "Decals").
- Clean kit pieces; grime, moss and waterlines from shader layers, decals and foliage (M10).

## The kit and its form

- Nothing fades but a roof section, a tall object with PoE2's roof-fade keys and the rare see-through material; the
  camera side's fix is a low variant (K22).
- Kit as PoE2's tiles on the 2.5 m grid, 3 x 3 the standard and 1 x 1 the second grain, whole-tile runs, no filler
  pieces; a tile found by its exact key, its variants the key's bucket, a camera-side low wall a line of its own
  orientations (K1, K5, K21); every family whole, partly collapsed, collapsed, plus ends, corners, breaches (K1–K4);
  camera-facing walls low (E2, K5).
- Every piece names its form source: generators for the grid, Meshy for one-off and organic pieces, Megascans as raw
  material, SDF for joins and damage; never a shape by eye; then the one conform step (K11, `form-sources.md`).
- Generators read level design's files, never retype them, and are tested; a junction needs 1.5 m to show its bend
  (FS2).
- Conform: brief-sized parts measured, decimated without slivers (MeshLab's planar decimation, then the repair that
  moves the surface under 1 cm: ≤ 5% over 8:1, K12), thin sheets stripped, xatlas UVs to the texel target, no source
  texture (FS6).
- Judge a pairwise comparison in both orders; when the order decides, it's inconclusive (`review.md` §5).
- Bevels 2–3 cm on stonework, 1.5–2 cm on props; anything under 8 px at min spec baked (K12, `metrics.md` §2).
- Scan material from the Megascans index, fetched on demand: 2K for surfaces, 4K only for a large or cropped one, raw
  for a model that will be rebaked; nothing placed as it comes (K17).
- A piece the director passed on the asset workbench is taken on from its folder (`handoff.md`, `asset.md`), never
  hunted for; its export is what is kept, and its ledger row and prompts go in when it ships (K18).
- A piece's hulls follow its class by height: clutter none, a low blocker a walk hull, a tall one a walk hull, and a
  projectile hull on its solid core only where PoE2's stop shots (a solid mass from 2 m, never an open frame); the
  walk hull traces its base (K20).

## Dressing

- Clusters: hero, secondaries, fillers, where the story puts them; dense at walls, bare in the walk core (S3–S7).
- Every prop family ships its builds (props 3–5, story props 2–4 with their states, a hero 1), from the library
  first, the workbench only for what it lacks; each family an object set in the zone's environment terrain folder,
  whose builds the generator draws by weight alone, free to repeat on one screen, as PoE2's are (S8, FS9, K18, K21).
  Debris is not exempt: it varies inside its family's builds, as PoE2's does (D7).
- Dress in PoE2's layers and kinds, which the generator places: rooms (`.armobj`), tiles (`.tmd`), weighted fills,
  random doodads by ground type (`.ddt`), scatter bound to a ground material (technical art's `.dlp`), random decals
  (`.dct`), critters (`.clt`); every file through the zone's builder and its Core test; `dress_seed.py` checks each
  seed's dump and reports every layer per screen (S2, S12–S13, D7–D8, M16).
- Apply PoE2's numbers as its client does: scatter grows where its material's blend weight is at least 0.15 and
  shrinks with it by MinEdgeScale, turning ± MaxRotation about its basis, and keeps off a placed piece's walk hull
  only, never its box (the walk test; `allow_on_blocking` grows on a hull too: S12); random doodads keep a clear
  radius and a spacing and mirror on a coin flip, as decals do (D7–D8), and keep off a placed piece only by the walk
  hulls and the clear circles and ramps round the pieces that carry `clear_radius`, `inner_radius` and
  `outer_radius`, never its box (none in Act 1, as in PoE2's: S12, D8).
- A line's `.ao` is PoE2's AOSet: one family, a build drawn by weight on the generator's stream, then the set's own
  turn (radians), orientation, scale and offset (cells), only the innermost set's keys counting, a null member a
  blank (S12); or, as PoE2's 22 mixing sets do, several families' builds.
- A mirrored room or tile mirrors its pieces' meshes (each line's flip toggled) and their hulls, in x before the
  turn; an object whose handedness matters (a portal, an NPC spot, a lever, a lettered set piece) has a `flip_lock`
  type and never mirrors (S12).
- The floor tells the story in quantity: masses, scatter and stains (S5).
- Debris is 3D; cards only for things a few centimetres tall; mass builds are walk-over mounds on a contact-fade
  base, pieces stuck in (D1–D2, D9).
- Only a footprint blocks: debris, scatter and mounds carry none, and no footprint stands on the walk (D10, K19).
- Decals never show a hard line; blood dark, beside its cause (D4–D5).
- Small dressing casts no shadow; instance repeated pieces; never hand-merge whole tiles; one LOD and one dressing
  density on both display bundles (P2–P4).
