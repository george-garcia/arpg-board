# Presenting and judging a material

A material is judged rendered, never on the node preview. Two kinds of render: his presentation, which shows the
height and the surface, and the game check, which decides. Render with Karma from hython; tile the texture at least
three times on every mesh so repeats show.

## 1. His presentation

**Scene 1: a displaced plane.** A high-resolution plane displaced by the full-detail height, centred on 0.5 at a
small scale (his about 0.08-0.12 of the plane). Lights: "three spotlights ... one at the top, one at that bottom
section ... a reasonably neutral skylight", and a directional light for a little more fill.

**Scene 2: a rounded cylinder.** The same material, displaced. Lights: a strong rim light from the side, a sky fill,
a directional light on the left, a spot on the front, a dark backdrop. In his PoE2 renders: a warm key from the upper
left and a strong cool rim from the right. "cylinder is nice because you see a lot of the normal details coming off
on the side."

**Coloured beside clay.** The same mesh twice side by side: the full material on the left, the height and normal
alone on a neutral grey on the right. The clay shows whether the form carries the material or the colour is hiding a
weak height.

**Every change is checked on both scenes**, "because we may have noticed a bigger change that we didn't like on one
surface than the other".

**Review aids**, not for showing:

- A render with the normal at about twice its shipped strength, to read low-value height.
- The plane at three light azimuths, to see the reflections move.
- Roughness held glossy while sculpting the height, then set to its real value before judging.

## 2. The game check

"it may look great on a substance cube/sphere but terrible in-game. So iterations past a certain point should be
made from the context of the engine." This render decides.

- **Camera**: the game's own camera height, angle and distance, at the game's texel density, both from the PoE2
  reading and the game's camera settings.
- **Textures as shipped**: at the shipped size, packed as the format says, through the shipped compression and back,
  with mips. When the shipped compression is not available, measure the uncompressed maps and say so with the
  result.
- **Light**: a dark scene with one coloured local light, as the game is lit; no presentation rig.
- **The reference beside it**: the PoE2 material the work matches, rendered on the same mesh, camera and lights.
- **Measured the same way**: one script measures both sets of maps after the same compression round trip, with one
  classifier for any classes (stone, mortar, sand). What to compare: albedo mean and spread, colour per class,
  per-pixel variation (the residual after a small box blur), gloss per class, the height's distribution and softness,
  the normal's strength, the tile repeat, and the seam (the texture offset by half, gradient energy on the cross
  against the interior). Calibrate a distribution by its median and its tail (p90), not the median alone: a
  matched median can leave the tail far off. The target values are in the PoE2 materials reading; the rules they must
  meet are the "materials" rule records.

At the game's distance the read comes from medium shapes, value and hue contrast between regions, and roughness
contrast. Micro detail that dies in the mips is not worth its cost; detail that should read is thickened ("thickened
some of the implausibly thin lines").

## 3. What to look for

His review checks, in his order:

1. **Uniform effects.** Any effect that looks the same on every stone needs a per-stone mask.
2. **Over-strong damage.** Edges, chips and cracks dial down; the meld and the damage vary stone to stone.
3. **Missing micro detail at the real roughness.** If the surface goes flat at a realistic roughness, a faint fine
   noise is missing.
4. **Evenness.** Soft dip patches and variation across a stone, not only across the texture.
5. **Soft against sharp.** Melded, worn areas beside a few crisp edges.
6. **Far and close.** The far read (shapes, zones, value) and the close read (micro detail, pixel variation).
7. **Accents against each other.** Carvings and focal shapes re-balanced after all the noise is in, and readable over
   the story layers.
8. **Continuity across stones.** No noise, grime or crack running from one stone onto the next, except a crack that
   should.
9. **Tiling.** No seam at the border; no obvious repeat of a feature when tiled three times.
10. **Colour.** No flat blocks of one colour when zoomed in; every colour feature has a whisper of height under it;
    no gradient without a cause.
11. **Roughness.** Nothing pure black or white; rough stone rough; story layers damper or drier as their cause says;
    not "way too shiny".
12. **Rest.** Flat areas left for reflection; busy detail removed where it shows "super obviously".
13. **Nothing the shader adds** (dust, ground darkening, scene light) baked into the maps.

"export it out into where you want to look in your scene. Go have a look at it, be really critical about it and then
come back and make some tweaks and repeat." He lets renders sit a day before calling them done; here, a second full
pass over this list after the last change stands in for it.
