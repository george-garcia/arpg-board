# Occlusion and readability: PoE2's roof fade, see-through cut and outline

PoE2 keeps the player readable with three things and no others (reference 16.1, 16.8; client 0.5.5.10):
**the camera, the roof fade and level design**. There is no occluder fade,
no X-ray or behind-wall silhouette, no foliage reveal; the hovered or locked object gets an outline. Every rule here is
read from the client's files and code unless marked.

Where the rest lives:
- PoE2's readings: `Docs/Reference/PoE2/rendering/16-fades-and-outlines.md` ("16.2" below is its §16.2) and the later reads in
  `Docs/Reference/PoE2/rendering/23-stage-d4-reads.md` ("reference part 23");
- what differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §33;
- the design: `Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md`.

**Order of preference:** the layout keeps camera-side walls low (≤ 1 m on south and west edges;
the kit's camera-side low variants, `Docs/ArtStandards.md` §2 EA10) → the roof fade for roofs and for the tall camera-side objects authored
to fade with it (O3) → PoE2's see-through cut on the rare material that opts in (O1) → a camera-side mass that still hides
a monster is a fault of the layout, mended there. Which pieces fade is a gameplay call (O7).

**Not in the game, and not to be added back** (PoE2 has none of them): the capsule occluder fade with its ease, stipple and dither
(`OccluderReveal`'s reveal globals, `Reveal.hlsl`, `RevealMath`), the character silhouettes (`CharacterSilhouette.shader`,
`SilhouetteFeatures`, the three Render Objects features), the twin-mesh hover outline (`HoverOutline`, `Outline.shader`,
`M_HoverOutline.mat`), the foliage card's bend and squash (`ArpgFoliageReveal`) and `OcclusionFader`.

## Rules

**O1. The see-through cut: PoE2's SeeThroughFade, a material's opt-in.** (`legacy.ffx`:451-481; 17 of PoE2's 206,689
materials.) With d the unit vector from the camera to `player_position`, a pixel is discarded when its distance from that
line is under 0.1 × its distance along it + 0.7 m × the noise (two octaves of `vnoise31` at 3 and 6 a metre: PoE2's 0.03
and 0.06 a unit, averaged) and it lies more than 1.5 m nearer the camera than the player. A side-effect node: it cuts in every
pass but the shadow map's, the depth prepass included, so a cut wall keeps its whole shadow. No amount, no ease, no dither.
- `player_position` is `_ArpgPlayerPosition` (the player's feet, 0.4 m up, w 1), written once a frame by
  `Game.Presentation.PlayerPositionGlobal` on the game camera (PoE2's camera controller, 0x14013336c-0x1401339b3: the local player
  only, so monsters never trigger it).
- A recipe takes it as the graph `General/SeeThroughFade` (`Include/SeeThroughFade.hlsl`); the kit template's `Occluder`
  key draws the same cut (`KitLit.hlsl`), and `KitRecipeConverter` gives an occluder's recipe the graph last. The zones' own
  occluders (`M_WC_WallOccluder`, `M_WC_WallTopOccluder`) are zone materials: keeping or dropping them is a look call.
- Tests: Core `SeeThroughFadeTests` (`Game.Core.SeeThroughFadeMath`, the shader's twin).

**O2. Nothing dithers.** PoE2's fades are discards against a world-fixed noise (O1, O3) or a contact distance; no screen
dither, so FSR 3's accumulation on Low (`post-chain.md` PC8) has nothing to smear and the pattern holds still as the camera
moves. There is no interleaved-gradient dither and no TAA branch for one.

**O3. The roof fade: PoE2's whole.** (16.2 to 16.4, and reference part 23.)
- **Which surfaces fade.** A recipe with `"roofsection": true` takes `Engine/roof_fade` last (`DrawGraphLists`: PoE2's tile-material
  builder 0x1413d27d0 appends `roof_fade.fxgraph`). An object that fades with the roofs (PoE2's type key `enable_roof_fade`,
  0x142ae0bf0: trees, pillars) carries a `RoofFadeObject` with PoE2's keys, and its recipes carry `roofsection` too, since a
  shared Unity material cannot take a per-object graph.
- **The cut.** `roof_fade.fxgraph` at UVSetup: discard where `roof_fade` < 0.01 + 0.98 `vnoise31`(world position × 20 a metre;
  PoE2's 0.2 a unit): a world grain of 5 cm. `AlphaTest` is a side-effect node, so the graph carries the flag `sideeffects` and
  the combination is alpha-clipped with an alpha of 1 (`Combination.SideEffectsOnly`): the cut is in Forward, DepthOnly,
  DepthNormals **and ShadowCaster** (C10's one exception). 1 draws every pixel, 0 none; no blend; bucket 31 has no user.
- **The value.** `Game.Core.RoofFadeRamp`: a key new to the frame's set starts at −0.0001, a recovering one continues from
  clamp(v, 0.0001, 0.9999) − 1; fading steps down 2 × dt and is held in the set while negative, to −3, so a touch dissolves in
  0.5 s, stays gone 1 s more and is back 0.5 s later; unhit past −3 it recovers from +0.0001 and leaves at 1. Drawn amount: 1 + v
  fading, v recovering. A section draws min(Global, its own); `RoofFadeGlobal`'s four states follow HideRoof ground. No snap.
- **The test.** Each frame `RoofFadeSystem` (Presentation, one a zone, `LateUpdate`) takes the viewer's grid cell centre at its
  height; with any of the area's radii (`roof_fade_circle_dn`, `_lr`, `_up`, wu) non-zero, the fan's base points (8 sectors of
  45° from (i + 6) × 45°, rays 9° apart, probes at 1/3, 2/3, 1) and both screen distances −1. From each base the probes
  (`RoofFadeProbes.Build`, 0x1415d8fd0): the first 60 wu along PoE2's **fixed** ray (inverse direction (−0.001, −0.001,
  −0.00062083): the camera's 45° yaw and 48.7° pitch, never the live camera); unless both distances are negative, two more 200 and
  100 wu above it; a down-screen distance D above 0 adds the high probe shifted by D along +y and +x and moves it by (D, D); an
  up-screen distance U above 0 adds the first shifted by −U along y and x and moves it by (−U, −U). **The box is never grown**
  (16.3 step 3 says it is; reference part 23 corrects it). A roof section (its renderer's world bounds, in PoE2's units through
  `PoE2Units`) of the tiles −15 to +16 round the bases is hit when along the ray from any probe t_max ≥ t_min and t_max ≥ 0.
  Objects take the same probes and test on their `roof_fade_bounding_box` (six floats in wu, the object's space, moved by its
  transform) or their renderers' bounds; `disable_automatic_roof_fade` skips the test, `roof_fade_with_parent_tile` draws the
  lower of its own and its tile's. A box of PoE2's sentinel −1 × 6 is no box (`RoofFadeObject.NoBox`). Failing the box, a non-zero
  `roof_fade_cylinder` is tested: its floats are the top's and the bottom's offsets down the object's z and
  the radius (wu), standing vertically through the object (height × its y scale, radius × the smaller ground scale, rotation ignored:
  `RoofFadeProbes.Cylinder`); per base point's probes, `RoofFadeProbes.HitsCylinder` skips a cylinder wholly up-screen of the base
  ((c.x − 0.7071 r) + (c.y − 0.7071 r) > B.x + B.y), meets the line along the fixed unit ray (−0.46653, −0.46653, −0.75146) at its larger
  root, a hit 0 ≤ z < h below the top, else the top's disc strictly inside r; no t ≥ 0 test. Not built: the load-time disable of an object
  that can hide no walkable cell and the tiles' widened ranges.
- **The tile set's keys** (`.tsi`, `TsiHandler::Finish` 0x141fa2f40): `RoofFadeMode` at +0x148, `RoofFadeDistanceUpscreen` at +0x150,
  `RoofFadeDistanceDownscreen` at +0x151, grid units (default 5 each = 54 wu). `RoofFadeSystem.SetTileSet` takes them; the tile set
  comes from the zone generator's data.
- **What a hit fades** (`RoofFadeKeys`, 0x1415bdb10): Global, one key a region; Island, the connected group (PoE2 labels the
  region's cells by left and upper neighbours, 0x1415be180; ours labels roof tiles 4-connected); Tile, the hit tile;
  BoundingBox, the hit section. Forced: `AddForcedRoofFade`/`RemoveForcedRoofFade` (an object), `AddForcedRoofFades(r)`/`RemoveForcedRoofFades(r)`
  (tiles whose centre cell lies within r gu of the caller), `DisableRoofFade`/`EnableRoofFade`; `DisableTile` for a tile flagged 0x80 or a
  `no_roof_fade` footprint. Triggers are placements (O7).
- **The carrier.** One copy of each roof material per key, made when the zone is built, its `_roof_fade` set only when it changes
  (a property block would drop the renderer from the GPU Resident Drawer, C1). A faded roof is never culled.
- **The shade under a faded roof** stays PoE2's: shadow-only lids (`OpaqueShadowOnly`, a renderer `ShadowsOnly`) that never fade;
  without one a roof's shadow dissolves with it.
- Tests: Core `RoofFadeMathTests`, `RoofFadeProbeTests`, `RoofFadeModeTests`; EditorTools `RoofFadeRenderTests` (the example recipe
  `Assets/Game/Art/Materials/Kit/Recipes/R_Example_RoofSection.amat`: 1 draws all, 0 none, a half some; the depth and shadow
  passes; the system fades a roof the ray meets, keeps it enabled, brings it back).

**O4. The outline: two more draws of the object's own meshes.** (16.6, 16.7.) Who: `OutlineTarget`, one hovered object
(the target plate's), the player's locked target (`ClickToMoveInput.LockedTarget`), and any `Outlinable` with its own colour
(alpha above 0) always; `NoHighlight` never. "Wanted" turning on stamps the time, so the 0.5 s ease replays on a new hover;
gaining the lock while hovered does not. Colour (`OutlineColours`, the order of 0x1417e9890): nothing when the highlight byte is off (`NoHighlight`) or
the `disable_highlight` stat is set (`DisableHighlight`); own; a friendly NPC (`Npc` and its `Friendly` byte, on from birth, turned off
only by the server's NPC state) warm white; attackable and not the player's team (0.99, 0.445, 0.445); attackable and the team (0.387,
0.775, 0.45); else warm white (0.815, 0.786, 0.697); w = 1.0 locked + 0.5 `outline_no_alphatest`.
How: `Outlinable.Prepare` (once, as the object is made) finds its mesh and skinned renderers, leaving out an attached
`Outlinable` that excludes itself, and `OutlineDraws.MaterialFor` makes one `Hidden/ARPG/Outline` material per source material (its
base map, alpha test and `_NoOutline`). The frame order's Outline step (after bucket 28, before 31) draws every mask
(pass 0, bucket 29: no colour, no depth test or write, stencil 1 replaced on pass and z-fail) then every rim (pass 1, bucket 30:
depth less-equal with write, stencil not 1; pushed along the normal's screen direction by lerp(0.04, 0.0085, 1 − (1 −
saturate(2 Δt))^7) m, × 3 locked; Vibrance(n, colour) × 20, n = saturate(max(noise, 0.3) × 0.425), the noise triplanar on the
object-space position × 0.8 a metre scrolled 0.155 a second along Unity's −y). The rim shows only outside the silhouette and never
over another outlined body. No motion vectors, no direct-light write, and our own value noise in place of PoE2's `noise_caustic_04` texture
(PoE2's assets are never copied). Tests: `OutlineTargetTests`, `OutlineRenderTests`.

**O5. No character reveal, no silhouette.** A character behind a wall is hidden (16.8). Nothing cuts walls for monsters.

**O6. Grass and crops react by PoE2's disturbance, not a reveal.** The ground scatter's footfall disturbers (`scatter.md` §10)
are PoE2's `DoGrassDisturbance`; the foliage card draws no bend or squash.

**O7. A fade is a gameplay matter.** Every fade built for a zone (which roofs, their mode, forced-fade triggers, an object that fades, a
material with the see-through cut) and the outline change what the player can read in a fight, so each is judged by the
level-design skill's readability rules as well as by its cost: a fade that fails there fails, however well it runs.

**O8. The top-down mode's ray is vertical** (reference 16.3 step 3): `TopDownCamera` on the game camera stands it 3,200 wu
straight above its target at 30° and raises the scene's top-down flag on the roof fade it is handed (`RoofFadeSystem.TopDown`), so every probe
ray runs straight up (inverse direction (−10, −10, −0.0003125), the first probe 60 wu above the viewer); off, the play ray. A tool's mode, as
PoE2's is. *Checks:* `TopDownRoofFadeTests` (Core), `TopDownCameraTests`.

## Cost

Not measured (no zone has a roof or a see-through material yet). Expected: the roof
graph adds one noise and a discard per roof pixel, in every pass; a roof key costs one batch in view (its material copy); the
outline is two draws of each outlined mesh, at most two objects a frame (hover and lock).

## Still to check

- Capture a pack and a ground telegraph beside a roof that fades once a zone has one.
- With no silhouettes, a camera-side mass that hides a monster is mended in the layout, as PoE2 "relies on the camera, the roof
  fade and level design" (16.8).
