# The height chain

His settings below are Designer values from the Ancient Stone Wall course (parts 3-10) and the Tarnished Metal
breakdown. They are starting points. Designer intensities, blur and warp amounts don't convert to Copernicus
parameters one for one: keep the ratio between layers and the reason, then tune by eye on the rendered material and
by measurement against the reference. Node names are Designer's; `copernicus.md` gives each build.

## 1. Setup and utilities

- **The base.** A float or 16-bit constant at 0.5: "so our height chain isn't at 8 bit (causing stepping) ... a
  neutral start where I can easily subtract and add". He authors every node at 2048 in 16 bit. Author at least
  twice the shipped size and downsample only when packing; where an image size cap forbids it, author at the shipped
  size. The shipped size is in the PoE2 materials reading.
- **Per-stone outputs** (his Flood Fill Get Outputs): every per-stone output from one stone mask (random grey, random
  colour, random gradient, bounding box), each followed by a Distance so its values fill the mortar. A frame just
  inside the texture border, multiplied over the mask, closes stones that cross the border.
- **Per-stone mixing mask** (his Flood_Fill_Mask_Distance): a random-angle gradient per stone scanned into a corner
  ramp; corner amount about 0.5, corner contrast about 0.49; an affected fraction, so some stones get none; a seed.
  "I use these in most of my materials."
- **Split mask**: a half or quarter mask, for isolating sections and symmetry.
- **Average blending**: the mean of up to six inputs with weights, summed in float so nothing clips.
- **The detail layer** (§7) and **slope blur** (`copernicus.md` §6) as HDAs too.

## 2. Base mask: one closed outline

1. A random tile pattern, split off. Size random about 0.82 in X and 0.13 in Y; mortar relative to the smallest
   stone about 0.15, so it is even; scale random about 0.01; rotation tiny, "not enough to actually break that
   connection line".
2. A low warp by Gaussian noise (scale about 20), then a warp by a blurred Crystal 1 (scale about 10) for chippy
   indents. The outlines must stay closed: check the per-stone IDs after every warp.

## 3. Macro zones before detail

1. Per-stone gradient (a vertical gradient through the flood fill), then Distance, then Histogram Select, to pick a
   band of whole stones.
2. Swap bigger stones in with a Copy blend through that mask. Keep one mortar thickness; avoid picks that catch only
   one or two stones.
3. Ornament rows tile horizontally only.
4. Anything pasted in gets an edge-detected outline, so the IDs still see it.

## 4. Per-stone height and tilt

1. Per-stone random grey, Multiply about 0.15.
2. A per-stone random gradient, Multiply "at a low setting", masked so only some stones tilt.
3. Auto Levels, "to make sure we're working with the full range again".
4. Height bands are set with Levels: lower the white to sink an element, raise the black to lift it, then blend Max,
   Min, Add or Copy. A Max blend at a lower level places an element *behind* another.

Large-scale height stays subtle: his blends here run at 0.015-0.3 opacity.

## 5. Edges

1. **Corner stamps.** Polygon blobs, multi-directionally warped by Clouds 2 (about 30) and directionally warped by
   Crystal 1 (scale 5, about 50), slightly blurred; stamped one per stone with a large scale, then Histogram Scan
   (position about 0.77, contrast about 0.32). The result falls off only at each stone's edges and corners.
2. **Stamp rotation only in 90° steps**, from a second per-stone map of the constants 0, 0.25, 0.5, 0.75, so every
   stamp keeps its distance to the edge.
3. **Large and small stones get separate scans**, mixed by the zone mask.
4. **Corner damage**: Distance on the stone mask, max distance about 10.
5. **Edge noise**: Moisture Noise and BnW Spots 2 blended Max, slightly blurred, slope-blurred by itself. Wrap it around each
   stone with a directional warp at "a super high value", driven by the per-stone random grey plus 0.01 of the blurred
   mask.
6. **Carve the edges**: slope blur, source a bevel of the mask, slope the blurred wrapped noise, 32 samples,
   intensity about 0.21, mode **Min**.
7. **Variants**: copy the chain with another bevel, blur and intensity; mix the copies per stone with the mixing mask.
   Multiply the mortar lines back in.
8. **Age**: slope blur the height by a blurred copy of itself, mode Min, "a super low value", two variants mixed per
   stone. Merge with the corner damage on **Copy**: his Min there was "a mistake ... heavier than we wanted".
9. **Micro edge damage**: Fractal Sum Base and Crystal 1 through slope blur Min at about 0.002, masked by Gaussian
   noise shifted per stone. Tuned last.

## 6. Carvings

1. **The recess first.** Bevel at -0.05 with round corners, Levels; slope blur (Blur, 32 samples, about 0.35) by the
   blurred edge noise for chipped walls; Subtract at about 0.28. Sibling masks go through one shared chain.
2. **The carving inside it**, following how it would be built. Masks come from as late in the chain as possible.
3. **Exact stone picks** when a procedural select catches extras: a mask by the per-stone position value (range 0.04).
4. **Depth**: carvings sit low (his snake Add about 0.08, lattice Add about 0.19). Multiply the mortar mask into
   every carving: mortar "wouldn't have been carved". Remove carving where the stone edge chipped away.
5. **Chipping per carving**: slope blur in Blur mode by Clouds 2, about 0.1, each carving its own chain so each
   wears differently.
6. **Repeats**: build one section, mirror it, tile it horizontally with an integer count (his was 3); never scale it
   sideways after tiling.
7. **The look**: loose placement for "very old rough stone carving"; forms soft "but ... nicely rounded ... We
   don't want it to look like it's ... melted". Hand-made shapes (sculpt, paint, vector) are fine inputs; the
   cutting stays in the graph.

## 7. The nine detail layers

"lots of little layers that build on each other." Rules for every layer:

- Shift the noise per stone (a vector warp by the per-stone random colour), "so ... we don't have the erosion going
  directly from one brick onto the next".
- Mask it per stone with a fresh seed, and give that mask a floor and a cap (Levels output black above 0, white
  below 1): "at least a little bit ... everywhere ... capping the strength".
- Blur non-uniformly, with the blur map's black raised so some softening reaches everywhere.
- Judge low-value layers in the normal, with roughness kept glossy while sculpting so pits and cracks show.

The pattern of one layer, worth building as an HDA: noise at a scale → per-stone shift → optional flow (a small
distort by the slope of the blurred height) → optional chipping (slope blur by crystal, low, through a noise mask)
→ non-uniform blur → isolate (highpass, threshold or curve) → blend into the height through the per-stone mask →
optional ageing blur of the height by the blurred isolate. Expose noise, scale, seed, shift amount, strength, mask
seed, floor and cap.

| # | Layer | Build | Into the height |
|---|---|---|---|
| 1 | Flaking | Inward bevel of the mask for peaks per stone, Levels, Blur; slope blur by blurred Clouds 2 (many samples, low intensity); a second slope blur on Fractal Sum Base, the two mixed per stone; per-stone shift; non-uniform blur by a grunge, floor raised | Subtract through a per-stone mask; a sharper copy from before the blur, Subtract about 0.07 |
| 2 | Sculpted erosion | Paraboloid stamps (amount about 50) scaled by Gaussian noise, inverted into basins and ridges; multi-directional warp by Clouds; per-stone shift | Multiply about 0.22, masked by per-stone grey blended with a blurred height |
| 3 | Single pits | BnW Spots 2 stamps, warped by a blurred copy of themselves and by the blurred height (about 10); non-uniform blur by itself; slope blur by a blurred Crystal (32 samples, about 0.02, Blur) through a Gaussian mask | Subtract about 0.24 on a Histogram-Select subset of stones |
| 4 | Small pits, two sizes | BnW Spots 2 shifted by a gradient map of the height; Highpass (about 6); a steep curve from about 0.67 isolates the dots | Subtract heavy, then lower. Blur the dots and use them as the map of a non-uniform blur on the height *after* the subtract: it "ages it right up". Second copy smaller, with the strong ones on other stones |
| 5 | Meld | Slope blur of the height by its blurred self, Blur mode, near 0 | Placed before the cut lines are subtracted so they stay crisp; then Auto Levels |
| 6 | Fine grunge | Grunge bitmaps or scans, warped lightly by the height; masked per stone with the floor raised | Inserted *upstream* of the pitting, "so that it's affected by the pitting" |
| 7 | Carving edge damage | Slope blur by Crystal, then Levels raising the black, blended **Min** at full opacity; through a Gaussian mask. Recessed features flip to slope blur Max, lowered white, blend Max. A non-uniform blur placed *before* the slope blur varies the chips | Mask out noise that crosses into a cut, then multiply the clean cut lines back |
| 8 | Surface micro cracks | The edges a strong, low-sample slope blur of Crystal and Clouds leaves, isolated by Highpass and Levels; thinned by dilation; shifted per stone; warped by the height; textured by slope blurs of themselves and a directional warp by crystal | Multiply, very faint, through a new per-stone mask |
| 9 | Main cracks | Tiny random dots → Distance (flat cells) → Edge Detect → three warps (Gaussian, blurred Crystal, a larger noise); thickness from a second edge detect mixed by high-contrast noise; inverse bevel, blur and Mosaic to thin; offshoot cracks; a small height step per crack cell; slope-blur texture (Clouds, Crystal, a micro pass about 0.0005) | Max blend, shifted per stone (by the stones, not the cracks); Multiply about 0.36 through a blurred Histogram-Select subset |

The order in the graph: base and carvings → 1 → 2 → 3 → 6 → 4 → 5 → Auto Levels → 7 → 8 → 9 → review passes →
finish. Layer 9's stone subset is the slider between new, aged, worn and destroyed stone.

## 8. The review pass

A full pass "with fresh eyes": "it's taking the time to go back and review it ... that keeps pushing it". Turn on
tessellation, look at every layer in the normal, then:

1. **Anything applied uniformly gets a per-stone mask.** His meld got one: "one of the keys is some variance". Some
   gaps close, some stay broken.
2. **Anything too strong comes down.** He lowered the edge damage (bevel about -0.004, less slope blur).
3. **Set roughness to a realistic value and look again.** His micro detail vanished; Fractal Sum Base multiplied
   over at 0.01 brought it back.
4. **Too even**: soft dip patches from BnW Spots 1, Histogram Scan (about 0.27), non-uniform blur by itself, a slight
   blur, multiplied slightly.
5. **Chips in the wrong place**: a non-uniform blur before the slope blur, with its own blur map.
6. **Soft against sharp**: melded areas beside "some harsher edges that ... look like you could cut your finger on
   them", tuned "until it just feels right".
7. **Distance**: zoom out and in; raise the normal strength well above shipping (his about 10) to read everything.
8. **Re-balance the accents** against each other once all the noise is in: it "has changed the appearance".

Net result in his course: "dialed down a lot of the ... overall damage".

## 9. Finishing the height

1. After the colour is on, look again: strengthen the pits and the stone-to-stone height if they no longer read.
2. Re-crunch the edges the blurs softened: BnW Spots and Fractal Sum Base, multi-directionally warped, as the slope
   map of a slope blur Min on the height (32 samples, a tiny intensity), blended Copy below full.
3. A whisper of height under colour features: lichen "where you don't even really see it", the height-independent
   colour noise lightly into the fine detail.
4. Moss and sand sit in the gaps with a Max blend at a level that never pokes through a carving.
5. **Auto Levels last**: "any height adjustments you make can throw off any generators that may run off it
   afterwards". Then a small blur (his Blur HQ about 0.19), "so you don't get those very very sharp angles" on a
   tessellated surface.
6. Keep this full height for the normal and AO. When the format packs a height for blending, remap a copy to the
   reference's distribution for the pack, then add back the fine detail of the tops: a highpass of the full height,
   masked to the tops and kept out of the gaps. A softened copy alone loses it. Calibrate the pack to the reference's
   gradient (its median slope per pixel) as well as its range.

## 10. Ornament and metal

From the Tarnished Metal breakdown, for relief panels, metal and anything with motifs:

- **Sections from shapes**: a smaller square subtracted from a larger, bevelled, then a curve for a dip, so the strip
  width and spacing stay one parameter each.
- **Small additive steps** on the 0.5 base at low opacity; ridges and studs by stamps, height set by the Levels
  white, Max-blended.
- **Depth in layers**: copies of a motif at different scales, each Max-blended at a lower Levels white so later ones
  sit *behind*.
- **Seating a motif**: blur and expand it, subtract it for an outline, then add the unexpanded motif at a low value,
  so back copies are cut in and front copies stand out.
- **Break the repeats** of a copied motif with Mosaic by Gaussian noise; slope blur the result by itself (his: 4
  samples, Blur mode, high intensity), blurred and subtracted, for a sculpted look.
- **Where a transform breaks tiling** (polar swirls, scaled copies), place it so the edges meet, or cut the edge by
  hand.
- **Edge chips**: slope blur of a blurred Crystal 1, Min-blended with depth set by Levels; mask it off flat columns
  where it shows "super obviously".
- **Hammered surface**: Clouds 1 at scale 5, blurred at two strengths, multiplied at low opacity through a mask that
  differs per zone (full in the gaps, mid elsewhere, just above black on flat panels).
- **Corrosion pits**: Gaussian Spots, Histogram Scan, slope blur by Clouds 2, Levels, subtracted.
- **Leave flat rest areas**: "some flat space for rest and to show some nice reflection data".
