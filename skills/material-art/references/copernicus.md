# Copernicus for his Designer techniques

How each Substance Designer node or trick he uses is done in Houdini 22's Copernicus, by the COP's internal name.
Each row is marked:

- **SideFX documents it**: the mapping is on SideFX's page "Copernicus for Substance 3D Designer users"
  (`/opt/hfs22.0/houdini/help/copernicus/substance_designer.txt`).
- **from the node's help**: the COP exists and its help page states the behaviour used.
- **untested build**: our own build from several COPs or a wrangle. Cook it once against a known input before
  trusting it, and replace the mark when it is proven.
- **tested**: cooked in a material build and measured; the note holds what the cook showed.

Designer intensities, blur amounts and warp amounts have no unit in common with COP parameters, which work in image,
pixel or local space. Copy his settings as a direction and a ratio, never as numbers; calibrate by eye and by
measurement.

## 1. Traps that break every graph

- Set **Border to Wrap** on every `xform2d`, `distort`, `streakblur` and `feather`, or the material stops tiling.
  `feather` may need Include Border and two passes to tile (from the node's help).
- `blur` has no Border parameter in Houdini 22: it reads the border of the layer it is given. Tiling needs every
  source layer's border set to Wrap with `layerproperties`; constants are not wrap-bordered, so each gets one.
- Check the layer type on the first node: the height must stay float or 16-bit to the output.
- Seeds: every per-stone instance and every noise copy gets its own seed. A copied chain with the same seed is no
  variant.

## 2. Generators and patterns

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| Uniform Color | `constant` | SideFX documents it | The height base at 0.5; colours stored linear |
| Tile Generator / Tile Random | `tilepattern` (outputs tiles, id, uv) | SideFX documents it | Inset gives even mortar; its `id` stands in for a flood fill |
| Tile Sampler | `shapescatter` | SideFX documents it | Round rotations to 90° steps; per-stamp value variance |
| Splatter, curve splatter | `shapescatter`, `curvescatter` | SideFX documents it | Hand-drawn curves: `rasterizecurves` or `maskfromcurves` (untested build) |
| Shape | `sdfshape` into `sdftomono` | SideFX documents it | |
| Paraboloid shape | wrangle `1 - r*r` inside the unit disc | untested build | His erosion stamp |
| Shape A minus B, ring | `sdfblend`, or `blend` Subtract | untested build | |
| Gradient Linear | `ramp` | SideFX documents it | |
| Perlin, Clouds, Fractal Sum Base, Gaussian Noise | `fractalnoise` | SideFX documents it (Perlin) | The others are `fractalnoise` settings: untested build |
| Banding in stone (veins, fibres) | wrangle: a frame per stone (island uv rotated by `rand(id)` and stretched along the band) into `sample` of a noise, then contour lines of the sampled noise | tested | A `remap` band of a noise gives blobs, not bands |
| Crystal 1/2 | `crystalnoise` | from the node's help | Blur it slightly before warping with it |
| BnW Spots, Gaussian Spots | `worleynoise`, `cellularnoise` or `cellpattern`, then `remap` | tested (`worleynoise`) | Jitter 1.0: the default leaves the cells on a visible grid. `worleynoise` and `fractalnoise` element sizes differ about four times at the same value: size each by eye |
| Moisture Noise, grunge bitmaps | `grunge_moisture` and the other `grunge_*` COPs; `file` for a scan or bitmap library | from the node's help | Match blob scale and distribution to his bitmap |
| White Noise | wrangle hash per pixel; two seeds | untested build | For the colour "sharpen" |

## 3. Levels, masks and blends

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| Levels, Curve, Histogram Range | `remap` | SideFX documents it | Output min above 0 and max below 1 give the floor and the cap |
| Histogram Scan | `remap` Operation Threshold | SideFX documents it | Threshold = position; width ≈ 1 - contrast is untested |
| Histogram Select | wrangle `1 - smoothstep(range*(1-contrast), range, abs(x - position))`, or two `remap` thresholds multiplied | untested build | His main mask maker |
| Auto Levels | `equalize` | SideFX documents it | A fixed `remap` is steadier once the range is known |
| Min Max | `statistics` | SideFX documents it | Also the tool for measured checks |
| Quantize, Invert, Edge Detect, Mirror, Sharpen, Grayscale Conversion | `quantize`, `invert`, `edgedetect`, `mirror`, `sharpen`, `mono` | from the node's help | |
| Dilation / Erosion | `dilateerode` | from the node's help | Thins crack lines |
| Blend Copy, Multiply, Add, Subtract, Max, Min, Divide | `blend` modes; opacity is the Mask parameter or the `mask` input | from the node's help | Divide of after over before gives a "what this step changed" mask |
| Add Sub | wrangle `bg + (fg - 0.5) * 2 * k` | untested build | |
| Average Blending (N inputs, weights) | `average` (Layer Merge, Operation Average); weighted: wrangle; or `maskcombine` | from the node's help (unweighted) | Sum in float so nothing clips |
| Switch, Pixel Processor, FX-Map | `switch`; `wrangle` or `opencl` | from the node's help | |
| Highpass | `blur`, subtract from the source, add 0.5 (wrangle); or `filterfrequencies` | untested build | No highpass COP |
| Gradient Map | wrangle with a colour ramp | untested build | Prefer exposed constants: they stay editable |

## 4. Per-stone IDs (his flood fill)

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| Flood Fill | `segmentbyconnectivity` and `uvmapbyid` | SideFX documents it | `segmentbyvalue` also exists |
| Flood Fill to Random Grayscale / Color | `randommono` / `randomrgb` (or `idtomono` / `idtorgb`), or a wrangle hash of the id | tested (VEX hash; the seed-input route untested) | Wired with the id as its source, `randommono` gives one constant: pass the id through its seed input, or hash it in VEX (`rand(id * k + seed)`). A new seed is a new "flood fill instance" |
| Flood Fill to BBox Size / Position | `uvmapbyid` Mode Size / Center | from the node's help | `statisticsbyid` for per-stone stats |
| Flood Fill to Gradient (random angle) | `uvmapbyid` UV Map, then wrangle `dot(uv - 0.5, dir(rand(id)))` | untested build | Per-stone tilt and mixing |
| Distance after each output (fill the mortar) | `extrapolateboundaries` (Exterior Unchanged) or `feather` then `remap` Threshold | SideFX documents it | Do it after every per-stone output |
| Close outlines at the texture border | multiply a frame just inside the border over the mask | untested build | His 0.995 square frame |
| Color to Mask on Position (exact stones) | `idtomask` ID Pattern | from the node's help | When a procedural pick catches extra stones |
| Flood Fill Mapper (a stamp per stone) | wrangle over id and island uv: stamp by `rand(id)`, rotation in 90° steps, scale and jitter | untested build | |
| Flood_Fill_Mask_Distance | one wrangle HDA: random-angle gradient per stone, scanned into a corner ramp; affected fraction, angle variation, corner amount and contrast, blend-in, remove corner stones, seed | untested build | Used about ten times per material |
| Split Mask | `ramp` thresholded into halves or quarters | untested build | |

## 5. Warps, blurs and slope blur

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| Warp | `distort`, direction from `slopedir` of the noise | tested | Distort traces its Scale times the slope's length: bring `slopedir`'s own Scale down first (see §6) |
| Directional Warp | `distort` Direction Type Angle, the map into `scale` | untested build | |
| Vector Warp by the per-stone random colour | `distort`, direction from `randomrgb`(id) through `rgbtouv` remapped to -1..1 | untested build | The per-stone shuffle under every detail layer |
| Multi-Directional Warp | two to four `distort` at different angles, then `average` | untested build | Two opposite directions keep drips anchored |
| Slope Blur, modes Blur, Min, Max | `slopedir` of the slope map into `distort` direction, **Streak** Blur, Min or Max; Scale ≈ intensity; Pixels per Step and Maximum Steps ≈ samples | tested | Streak Min erodes like his slope blur Min. See §6 |
| Mosaic | two to four passes of `distort` by `slopedir` of the noise | untested build | Thins crack lines; breaks up copies |
| Blur HQ | `blur` | tested | No Border parameter: it tiles only when its source layer's border is Wrap (§1) |
| Non-Uniform Blur | `blur` with a map in its size input | from the node's help | No blades or anisotropy |
| Non-Uniform Blur, anisotropic at 270° (drips); Directional Blur | `streakblur` (angle, length, `scalelength` input, weight ramp) | SideFX documents it (Directional Blur) | `grunge_drips`, `grunge_leakingstreaks` for ready-made drips |
| Bevel | `feather` (Feather Direction Circle) | SideFX documents it | |
| Inward or negative bevel | `monotosdf`, then a `remap` ramp | untested build | His peaks per stone and in-cuts |
| Safe Transform, Transformation 2D | `xform2d` with Wrap; `hextile` for tiling a pattern | from the node's help | Integer tiling only |
| Quad Transform | `cornerpin` | untested build | |
| Cartesian to Polar | `uvtopolar` with a sample | untested build | Breaks tiling; place it by hand |
| Sampling a map at other coordinates (Pixel Processor sampling) | `sample`: the UV layer into its `uv` input, the map into `texture` | tested | Banding in a frame per stone (§2) |

## 6. Slope blur, built

Distort pushes along the slope direction and streaks along the path: Min keeps the smallest value met (it erodes a
shape: his edge carving), Max the largest (edge roughness on recessed features), Blur the mean.

1. Slope map (a blurred noise) into `slopedir`.
2. That direction into `distort`, source = what is being blurred (a bevel of the mask, or the height).
3. Streak Min, Blur or Max. Small Scale; enough steps that the streak is smooth.

Tested. Distort traces its Scale times the length of the slope vector, so a long slope eats whole edges even at a
small distort Scale. Bring `slopedir`'s own Scale down first, then set distort's: a working start for edge carving
is 0.02 on `slopedir` and 0.004 on distort, 32 steps. Calibrate on one slope-blurred crystal before building on it.

## 7. Normals, AO and lighting masks

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| Height to Normal | `heighttonormal` | from the node's help | DirectX or OpenGL is a flip of green: use the format the material's graph reads |
| Normal Blend | `combinenormals` | from the node's help | |
| Ambient Occlusion (HBAO) | `heighttoambientocclusion` | SideFX documents it | |
| Curvature, Smooth, Sobel | `curvature` (convexity, concavity); `blur` first for smooth; `edgedetect` for a Sobel-like edge | from the node's help (curvature) | Sharp Max smooth for the colour driver |
| Light node (normal-lit mask) | `light` on the normal, then `remap` | from the node's help | Directional growth masks |
| Shadows node | `heighttoshadow`, then `remap` to crush | from the node's help | Shadows cast by the height |
| Bitmap or normal to height | `normaltoheight` | untested build | |

## 8. Colour

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| HSL | `hsv` (value replaces lightness) | SideFX documents it | One uniform shift, masked |
| Color Variation (value and hue from grayscale maps), LT Color | wrangle, below | untested build | His most used colour node |
| Dust node | wrangle: up-facing normal Y × convexity × noise, curvature multiplied back so gaps stay clean | untested build | Only where the shader adds no dust |
| Dirt node | wrangle: (1 - AO) × concavity × grunge | untested build | |

Colour variation, as a wrangle sketch (inputs: base colour, value map, hue map, mask; mode 0 analogous ±30°, 1
complementary 180°):

```
vector hsv = rgbtohsv(base);
hsv.z *= 1 + vint * (vmap - 0.5) * 2;
float target = mode ? 0.5 : (hmap > 0.5 ? 1.0/12 : -1.0/12);
hsv.x = frac(hsv.x + hint * hamount * target * (hmap - 0.5) * 2);
@C = lerp(base, hsvtorgb(hsv), mask);
```

Saturation is kept. `randomrgb` has complementary and analogous colour schemes for picking harmonic targets.

## 9. Output and structure

| Designer | Copernicus | Mark | Notes |
|---|---|---|---|
| Output, Dot | `null` and `rop_image`; `null` and `fetch` | tested | Write the height at 16 bit. `rop_image` writes PNGs converted to sRGB and divided by alpha: use them only to look; measure from the `.picnc` or the float layer data |
| Base Material preview | `previewmaterial` | SideFX documents it | A quick look only; judging is rendered (`judging.md`) |
| Custom node, package | subnet or HDA | SideFX documents it | One HDA per utility |
| Tiling borders (Designer tiles by default) | `layerproperties`, Border Wrap | tested | On every source layer, constants included (§1) |
| Frames | network boxes | SideFX documents it | Frame, name and colour each section; expose the few sliders a material family needs (age, sand amount) |
