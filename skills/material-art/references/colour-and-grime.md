# Grime, colour and roughness

All three are read off the finished height. Settings are his Designer values: starting points, not numbers to copy
(see `height-chain.md`). Every colour starts from a value picked on scan albedo, or on the reference measured in
the PoE2 materials reading; "if you don't have a concrete reference that you need to follow" is the only time he
pushes colours by eye.

## 1. Grime masks

They come from the final height, AO and curvature, and feed colour and roughness. They are never added to the height
or the normal: that "can sometimes detract ... instead of adding value".

- **Crevices**: inverted AO → Mosaic by Gaussian noise → the same Gaussian multiplied over at 0.5 → a grunge
  multiplied over.
- **Main break-up**: the dirt node with a high dirt level, times grunges, then grunges, curvature and a thresholded
  Fractal Sum Base subtracted, tightened with Levels. Warp the grunges first by a colour map of the height's regions
  (quantize the height to about 8 levels, edge detect, per-region random colour, Distance), which "stops the noise
  continue running seamlessly across hard edges and lines".
- **Dust**: the dust node times a grunge. Check the material's graph first: where the shader adds dust, this mask
  only drives roughness and colour variety, never a baked dust layer.
- **Grunge libraries are a core input**: bitmaps, scans and grunges of your own. Shift every grunge per stone or per
  region before it is used.

## 2. Albedo

"Our color will be defined off what's happened to our material." Every height mask becomes a colour driver. In a
complex material the colour chain is about as long as the height chain.

**Drivers** (built first):

1. A normal at the same strength as the shipped normal. Curvature with sharp and smooth versions, blended Max at
   about 0.48, so the smooth one fades back the harshest detail. Plus AO and a per-stone random grey. Averaged.
2. A second average of every noise that shaped the height, each multiplied by its own mask (six inputs in his wall).
3. Each layer's drivers come from the height *before* that layer was added: the stone colour never sees the lichen.

**Base**:

1. A constant picked from scan albedo (or the reference).
2. Colour variation driven by the first driver: every stone slightly different. Analogous mode, saturation kept,
   value about 0.27, hue about 0.19.
3. Colour variation again by the second driver.
4. More coloured copies through Histogram Select masks of the drivers (his: position 0.5, range 0.25), blended Copy.
   "the trick to this is going to be to add layers of this with different colors and interesting masks".
5. A new hue family: a second scan colour through its own per-stone pick (a new per-stone seed, Histogram Select on
   its random grey).

**The second component**, independent of the height: several grunges averaged, shifted per stone, into colour
variation in Complementary mode with more intensity, then *curbed* by a Histogram Select of the per-stone random grey
(about 0.45 / 0.18 / 0.24), because on its own it is "a bit all over the place".

**Pixel-level variation**: two white noises with different seeds into colour variation (value map and mask): "like
a sharpen except ... random values and random hue". Repeat it lighter after the story layers. Why: "on a lot of scan
albedo materials when you zoom right in ... there's no ... solid blocks of the same color pixels". A small sharpen
can finish it; the variation still has to be in the main chain.

**Dust** (only where the shader adds none): a world-space normal's up-facing slopes, curvature multiplied back so the
gaps stay clean, a dirt-scan colour kept light. "having that kind of general dust ... really helps to tie it in".

**Story layers**, each from the story questions, each with its own colour layer, roughness change and a whisper of
height:

- **Lichen**, two sizes: a tiled grunge shifted per stone, Histogram Select, warps, a light slope blur by the blurred
  height "to get some flakiness". Growth masks from the light node (normal-lit) and the shadows node (cast by the
  height). Limit where it grows ("not essentially everywhere") with an inverted, scanned large grunge and Moisture
  Noise through Histogram Select. Colour picked from a lichen scan.
- **Drips**: seed points from thresholded spots multiplied by the gap mask; a one-sided directional blur straight
  down; warp only along the drip axis (two opposite directions averaged), or the drips leave their crack. Colour: an
  HSL copy of the albedo, darker, slightly green, more saturated. Older drips under the lichen.
- **Moss**: BnW Spots slope-blurred by Fractal Sum Base; mask from the averaged curvature and AO through Histogram
  Select and blur, broken by Moisture Noise; inverted AO Max-blended in to fill empty mortar ("A few of these gaps are
  okay"). Blur the albedo under it slightly first, so the moss doesn't take on the stone. Use a soft (Sobel-like)
  curvature in its mask, or it follows every stone edge. A damp, darker halo from a blurred, crunched moss mask.
  Drips from the moss as their own colour layer.
- **Sand, soot, oil, wear**: the same pattern, masked by what the story says and by the height (sand fills the low
  areas first and raised edges poke through).

**Rules for the albedo**:

- A gradient only where the context explains it: "you wouldn't throw a gradient where there's no logical reason for
  there to be one". Never one standing in for scene light or ground darkening.
- Keep focal carvings readable: he moved the moss mask until the snake head was clear.
- Keep colours editable: exposed constants rather than gradient maps.
- Push the "out there values" only so far that they read as a hint.

**Metal albedo** (Tarnished Metal): scan-picked base; an HSL variant (darker, less saturated) multiplied at about
0.16 through a warped-cloud noise; a value/hue variation at 0.5; a more saturated, darker HSL on the rubbed high
points (height → Highpass → Histogram Scan of the top values, since "the highpass evens that out"); a desaturated
copy through the scratches; grunge-driven hue shifts at about 0.15; green in the crevice grime; a dirt gradient from
scan values in the break-up grime; light dust in the small bumps; a final sharpen.

## 3. Roughness

**Stone**:

1. Base: a light constant, because stone is rough.
2. Add the dust mask.
3. The greyscale of the finished colour, Add Sub at about 0.08, "to tie in a little bit of that color detail".
4. Every story layer: lichen less reflective, moss and drips damper, the damp halo out a little. Tone down anything
   that looks "too fresh" when the rest is dry.
5. A Histogram Select of the colour noise subtracted at about 0.09, "a little bit more to bounce off".

"stone can be one of those materials where ... you want to be weary how much extra stuff you add say in comparison
to ... reflective metal." "it's okay to have a rough material be rough."

**Metal**: a 16-bit constant base; directional scratches subtracted at about 0.015 through a Perlin mask; a scratch
generator tilted 45°, tiled twice, broken by a grunge; grunges at about 0.02; shine on the upper surfaces from a
facing-normal mask mixed with the height, scanned and broken, subtracted at about 0.05; every grime mask added. His
first versions were "way too shiny" until checked against reference and in context.

**For every material**: a final Levels pulls black and white in, "so nothing is full black or white which would
look super unnatural". If the format stores gloss rather than roughness, invert at packing, not in the chain.

**Metallic**: white where it is metal, grime lightly subtracted, fully off where chipped or corroded. Too much grime
in it gives "far too much gray value".

## 4. Normal and AO

Straight from the final height. One strength for every normal made in the graph, "so it's nice and consistent".
AO from the same height. The strength and convention that ship are set against the reference's measured normal
strength and the format's convention, not by eye.
