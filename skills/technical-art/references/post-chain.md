# The post chain

PoE2's post chain on URP (client build 0.5.5.10). URP keeps what already matches PoE2 (the Shimmer slot,
SMAA, the final blit, the UI overlay); our passes replace its bloom, tone mapping, grading and vignette through the URP
patch (`Tools/urp/README.md`, hunks A to E).

**Where the rest lives.** PoE2's own: reference §12 (`Docs/Reference/PoE2/rendering/12-post.md`), and for the device,
the upscalers and Reflex `05b-device.md` in that folder ("reference 05b" below). What differs from PoE2 and why:
`Docs/Reference/PoE2/rendering-ledger.md` §13 and §14. The design:
`Docs/Studio/tech/rendering_design/03-device-options-post.md` (§3.2 to §3.5).

## PC1. The order is PoE2's (0x141281550)

Shimmer (bucket 32, `FrameOrderFeature`) → URP's SMAA, ULTRA (hunk A), off under a temporal upscaler → **the post chain**
(`Game.Presentation.PostChain`, hunk B): the desaturation mask (bucket 33 into R8G8B8A8_SRGB, red read) at the render size,
under a temporal upscaler **PoE2's PostUpscale** (AMD's FSR 3, PC8; NVIDIA's DLSS or Intel's XeSS, PC9) to the output's size, bloom, then one tone-mapping draw → URP's final
pass: NIS (the chain's composition, hunk C), a copy of the upscaler's output, or URP's bilinear stretch → URP's UI overlay and the
back buffer's sRGB encode (or URP's PQ encode in HDR10). URP's FSR 1 is not used. Nothing temporal runs but FSR 3, DLSS and XeSS (PC9):
the patch's hunk E draws a camera that asks for TAA with none (PoE2: "no TAA pass of the engine's own"). The client's shaders it was read from: `postprocessuber.hlsl`, `bloomcutoff.hlsl`, `blur.hlsl`, `bloomgather.hlsl`, `smaa.hlsl`;
`check_post_constants.py` holds the fixture to them.

## PC2. Bloom has no threshold

Box mean to a quarter of the frame (integer division, at least 1), the cutoff (colour x max(0, mean(R, G, B) - cutoff) x
intensity, intensity = exposure x 0.3 x `bloom_strength`), a box chain to six levels, every level blurred horizontal then
vertical (9 point taps, weight exp(-o² x 0.2) x (5 - |o|) / 5), the gather of levels 1 to 5 by `hdr_bloom_radius`^level,
added in the uber as colour x `original_intensity` + bloom. With PoE2's defaults (cutoff 0, radius 1) everything blooms in
proportion to its brightness: a flat 0.5 reads 0.574 (`PostChainRenderTests`). An effect's glow is its HDR value x 0.3 x
exposure. Ours keeps a texture a level where PoE2 keeps two textures with mips: a Unity pass can't
read one mip of a texture while drawing into another.

## PC3. The uber's order (`postprocessuber.hlsl`:820-830, :1270-1294)

Radial blur (only while its strength is above 0.001; `PostFx.SetRadialBlur`) → bloom add → x max(1, exposure): **no tone
curve** → desaturation toward `PostLookups.Grey` by the mask → the grade: l = max(R, G, B, 1), lerp(LUT0(c),
LUT1(c), ratio) x l, c = saturate(colour / l)^(1/2.2), 16³ sRGB lookups, the area blend's two (`PostFx.Area`; none binds
the identity and skips the step) → the dither, + rand x 0.001, SDR only → the vignette, x lerp(1 - (d / 0.7071)², 1, 0.15),
always on → the fade → x the scene scale (`scene_brightness`; paper white / 80 in HDR10). The alpha is kept.
`PostRules.Uber` is its CPU twin (`PostChainRulesTests`).

## PC4. The area keys come from the zone, the options from the player

`PostFx.Area` (the post-chain feature's own `PostFx`, its `Fx`; `RenderOptions.PostValues()` finds it, as `Switches()` finds the frame's switches: no static state) holds the area's `camera.exposure` (0.99), `hdr_bloom_cutoff` (0), `hdr_bloom_radius` (1),
`original_intensity` (1) and the two grading lookups with their weight, PoE2's defaults until an area's file
fills them: `EnvironmentSettings` writes them every frame from the area's blended values
(`lighting-support.md` L9); the grade's two names become `Lut0` and `Lut1` and the first name's weight `LutWeight`
(the uber's ratio 1 − weight, PoE2's `post_transform_ratio` = 1 − E+0x5b8), and the defaults come back when the area's
component is disabled. A scene with no area file keeps PoE2's defaults. The options reach the chain through `FrameSwitches` and the per-camera
frame block `ArpgFrameSettings` (S+6 SMAA, +9 to +0xb the mask and bloom at `screenspace_effects` not 0, +0xc bloom
strength, +0x10 radial blur, +0x11 NIS, +0x12 temporal, +0x14 sharpness, +0x24 the output record), never a bundle's name.
A zone's Volume profile does not move bloom, tone mapping, vignette or grading: URP's overrides are out of the fallback
profile (`RenderOptionsSetup.ReplacedOverrides`).

## PC5. NIS is NVIDIA's SDK as PoE2 runs it

`PostChainNis.compute` over the vendored `NIS/NIS_Scaler.h` (v1.0.3, MIT; `Docs/Assets.md`), constants from
`Game.Core.NisConfig` (NIS_Config.h ported). It runs when `upscale` is NIS and the frame would change: s' = s + (1 - m)(1
- s) x 0.5 with m the scale (0x14123f6d0), a plain copy at equal sizes and s' 0. Sharpen-only at the full size (blocks 32 x
32), the scaler between 0.5 and 1 a side (32 x 24); below 0.5 the SDK refuses and URP's bilinear stretch draws.
`PostChain.LastComposition` says which ran. NIS_HDR_MODE 0, full precision (PoE2 uses 16-bit where the device has it).

## PC6. The mip bias is PoE2's

`_GlobalMipBias` = log2(min(rx, ry)) - 1 under a temporal upscaler, 0 under Bilinear and NIS whatever the scale
(`PostRules.MipBias`, hunk D; reference 05b §5.9). URP's own (log2 of the render scale) does not apply: a Low frame under FSR 3 at
1 / 1.7 samples textures at log2(0.588) - 1 = -1.77; the defaults (NIS at the full size) at 0.

## PC7. Dynamic resolution and the caps run in players

`FramePacing`: the frame-rate cap, the background cap while unfocused, PoE2's controller (`Game.Core.DynamicResolution`)
on the GPU's frame time against max(1 / min(target, cap), the 20-frame busy mean), and the 600-line render floor, by the
pipeline's render scale. The editor keeps the options' scale (its frame times are the editor's). A capture measured at a
fixed size runs with the option off or on hardware far inside its budget.

## PC8. FSR 3 is AMD's 3.1.0, as PoE2 runs it

PoE2 0.5.5.10 ships AMD's FidelityFX SDK v1.1.0 (FSR 3.1.0): its six core `fsr3upscaler` headers are the SDK's unchanged
and its back end reports SDK version 0x401000 (0x141066160). Ours is the same AMD code in Nico de Poel's MIT Unity port
(`Packages/fidelityfx.fsr` v1.0.0; `Docs/Assets.md`), driven by `Game.Presentation.PostUpscale`:

- **When:** `upscale` FSR on a game camera, on a device with compute and reversed depth, never on Direct3D 11 (PoE2's
  0x1410749cb): there the options take NIS instead, as PoE2's apply does (0x14118ee1f). The scene view, and a render under
  64 pixels a side (AMD's pyramid needs six mips: `PostRules.FsrMinimumRenderSide`), keep SMAA and the stretch. D3D12 is
  the player's first API.
- **The context:** one a camera, PoE2's flags (HDR colour; dynamic resolution when `use_dynamic_resolution` is on; no auto
  exposure; no jitter cancellation) plus inverted depth; largest render size ceil(output x FSR's scale, lifted by the 600-line
  render floor), output size; made again when either or the flags change (0x14106a459, 0x141065c40).
- **The dispatch** (0x14106a8d2-0x14106aae2): the colour, the scene's depth, URP's motion vectors scaled by -(render size)
  (UV deltas become render pixels pointing back, PoE2's convention), no exposure, reactive or transparency texture, the
  jitter, RCAS sharpening whenever `upscale_sharpness` > 0, the frame time, pre-exposure 0.2, the far and near planes
  swapped for the reversed depth, the vertical field of view, view-to-metres 1.
- **The jitter** (hunk F, `PostChainFeature.OnCameraPreCull`): entry frame mod N of PoE2's table, Halton(2, 3) - 0.5 from
  index 2, N = min(ceil(8 ratio²), 72) (`PostRules.Jitter`, `JitterTests`).
- **The inputs:** an empty pass asks URP for motion vectors and depth (`ConfigureInput`). URP's motion-vector pass draws
  them in a pass of its own, opaques only: PoE2 writes them as a second colour output of buckets 7 to 12, 29 and 30.
- **The permutation:** one a wrapper, PoE2's (HDR, render-size motion vectors, no Lanczos lookup: its back end reports
  waveLaneCountMin 0, 0x1410663a0) plus inverted depth; no 16-bit floats (PoE2 takes `FFX_HALF` where the device has
  them). Sharpening switches per dispatch.
- After FSR 3, bloom and the uber draw at the output's size into the chain's own texture (reference §12.6), which URP's final pass
  copies.

## PC9. DLSS and XeSS are PoE2's vendor upscalers

PoE2 0.5.5.10 offers `upscale` DLSS and XeSS beside FSR (reference 05b §5.11). Both run in `PostUpscale` where FSR 3 does, take the
same jitter (PC8's: render pixels, the pair FSR 3 takes; XeSS's sign checked against Intel's sample), URP's motion vectors
scaled by -(render size) and the scene's reversed depth, and draw into the chain's output-size texture; the frame is then
the same as after FSR 3 (SMAA off, mip bias, bloom and the uber at the output's size).

- **DLSS** (`DlssUpscale`): Unity's NVIDIA module (`com.unity.modules.nvidia`; `ENABLE_NVIDIA_MODULE` by the
  Presentation assembly's version define), never Streamline. PoE2's options record (0x141076a45-0x141076abf): the
  mode by `upscale_quality` (`VendorUpscale.DlssModeOf`: 0 to 3 ultra performance, 4 maximum performance, 5 balanced,
  6 maximum quality, 7 DLAA), HDR, auto exposure off, pre-exposure 0.2, no sharpening, default presets; the render size is
  DLSS's own (`GetOptimalSettings`), and a dynamic size outside DLSS's range draws the stretch that frame. One context a
  camera, made again when the mode or a size changes. NVIDIA GPUs, Direct3D 11 and 12.
- **XeSS** (`XessUpscale`, the native plugin `ArpgVendor`): Intel's XeSS SDK 2.0.1, Direct3D 12 only, as PoE2's.
  The quality by `upscale_quality_xess` (`VendorUpscale.XessQualityOf`, 0x14106c240: PoE2's Performance is XeSS's
  Quality); flags inverted depth only (0x14106c2dd: no exposure texture, motion vectors not jittered, no auto exposure);
  velocity scale -(render size) (0x143185880); exposure scale 1 (PoE2's value was not read: provisional); the render size XeSS's
  own (`xessGetOptimalInputResolution`). One context, inited again when the output, the quality or the flags change
  (PoE2's cache at 0x143a24ee8), after the frames before it have finished. The plugin event asks Unity for the states XeSS
  needs (`IUnityGraphicsD3D12v8::RequestResourceState`) and runs on Unity's own command list.
- **Where they can't run** the options read NIS (`VendorUpscale.Runnable`, 0x14118ee1f): DLSS off an NVIDIA GPU or under
  PoE2's `--no-nv`; XeSS off Direct3D 12, in the editor, or with no `libxess.dll` (a checkout without LFS); PSSR always.
- **Files:** `Assets/Game/Presentation/Rendering/Upscalers/` (`VendorFeatures`, one a post-chain feature, holds what the
  process found), the plugin's source and build in `Upscalers/Native~/` (README), Intel's DLL and notices in
  `Upscalers/Redist~/`, which `VendorRedistBuild` copies into every Windows player. Measured runs and fallbacks:
  `Docs/Studio/tech/vendor_upscalers.md`.

## PC10. Reflex is PoE2's

`reflex_mode` (Off, LowLatency, LowLatencyWithBoost; PoE2's default LowLatency) runs NVIDIA Reflex through NVAPI in the
native plugin, as PoE2's frame does (reference 05b; 0x141058d00, 0x141076bb0, 0x14105bac0, 0x14105b9e0): at the top of
the player loop, before input, the options when they changed (mode, and the frame limit 1,000,000 / `framerate_limit` when
the cap is on, 0x14118f30e; markers never used to optimise), Reflex's sleep, a new frame id and the simulation-start marker;
the simulation-end marker before rendering, and a trigger-flash marker on a left click while Reflex is on (PoE2 also asks a
flag, 0x1445e257c, which was not read: provisional); render-submit start before the frame's first camera, render-submit end and
present start after its last, present end before the next frame's (render thread, plugin events). Players only, on a driver
that answers Reflex's sleep status; `--no-nv` turns it off. The NVIDIA marks and the "NVIDIA Reflex" name the licences ask
for are not in the game yet.

## PC11. Depth of field, where PoE2 draws it

- **The gate:** PASS DoF runs only with the area's `dof_enabled` and the renderer's "depth of field allowed" byte (S+8) both set
  (`PostFx.DepthOfField`). The client's settings reader zeroes the byte and its writer was not found (reference §12.12), so a scene that wants
  it carries `DepthOfFieldScene` (PoE2's login scene and four hideouts set the key; ours: the example). There is no depth-of-field player option: PoE2's client shows none.
- **The passes** (`PostChain.DepthOfField`, `Hidden/Game/PostChain` passes 6 and 7; `shaders/depthoffield.hlsl`): after the upscale and
  before bloom, the two quarter-size layers at once (four taps two pixels apart a quarter pixel, the near and far masks, each layer
  over its own alpha), then each blurred horizontally and vertically (σ = max(0.4, quarter width × scale ÷ 24,000) held to 0.5..4, 2σ
  taps a side; the far layer by `dof_blur_scale`, the near by `dof_blur_foreground_scale`; `DepthOfFieldRules`). The uber puts them back
  after the radial blur and before the bloom add (`ApplyDof`, `DoFRecombine`). The keys are world units; the shader takes metres.
- **Evidence:** `DepthOfFieldRulesTests` (Core), `AreaDeviceFrameTests.DepthOfFieldBlursPastItsBandOnlyWhenAllowed` (both bundles).

## PC12. PASS GameplayEffects' stages beside the Shimmer

- **Where:** the frame order's Shimmer composite (`Hidden/Game/Shimmer`, `FrameOrderFeature.ShimmerPass`), before SMAA as PoE2's pass 2.
  It runs whenever the Shimmer or a stage has work; with the Shimmer off (`screenspace_effects` 0) the frame's copy is read as it is.
- **What:** `Include/GameplayEffects.hlsl`, `postprocessuber.hlsl`'s ENABLE_GAMEPLAY code copied whole on PoE2's world position (PoE2Units),
  under our names: the **decay map** (PoE2's Synthesis: burn, void and memory looks by `decay_map_type`), the **overlay** (lerp by alpha ×
  intensity; PoE2's setter and ease, a falling intensity landing at once), the **darkness sphere** (Ritual's: a smoky wall past the radius
  while the camera's target is inside 1.05 × it, a dark ball from outside) and the **map shroud** (Affliction's Azmeri fog: B of its map
  how clear, 0 shrouded).
- **Who drives it:** `GameplayEffects` (`FrameOrderFeature.Gameplay`, PoE2's scene records); in a scene `DecayField`, `ScreenOverlay`,
  `DarknessSphere`, `MapShroud`. The noise textures are ours (`Art/Shaders/Textures/Gameplay`, ARPG > Tech Art > Build Gameplay Effect
  Textures), handed in by `RenderOptionsSetup` through `FrameOrderFeature.GameplayTextures`, which the Shimmer pass reads every frame (a
  new array binds on the next frame, no `Create()` between); the decay map is spread from sources at a speed (`DecayFieldRules`) where PoE2's game
  code writes it.
- **A decay stops at its rectangle (ours):** PoE2's uber reads `decay_map_sampler` and `stable_map_sampler` with `SamplerLinearWrap`
  and tests no rectangle (`postprocessuber.hlsl`:418-423, client 0.5.5.10), which holds only while the map spans all the camera sees; a
  `DecayField` is a square of a few metres, so a wrapped read tiles its decay over the whole ground. Outside `decay_map_minmax` a pixel
  takes the uber's no-decay branch (`ArpgGeInDecayRect`), and inside it both maps are read clamped, as PoE2's minimap reads the same maps
  (`minimap_pixel.hlsl`:100, :104, `SamplerLinearClampOffsetNoBias`). The stabiliser's wave, which can force a decay anywhere in PoE2, goes with it: none outside the rectangle.
  Where PoE2's game code sets the rectangle was looked for and not found (the scene's decay record +0x740..+0x7c0, copied by 0x1411aea80
  from +0x768 or +0x7b0 by the byte at +0x7c0; no store to those fields was found beside it).
- **Evidence:** `DecayFieldRulesTests` (Core), `AreaDeviceFrameTests` (the overlay, the sphere, the shroud and the decay, both bundles;
  `GroundOutsideTheFieldsRectangleNeverDecays` reads where a wrapped map would put copies of a 2 m field's middle; the noise textures set
  after `Create()` bound on the next frame).

## Cost

Measured 25 Nov 2026 (release capture player, RTX 5070 Ti, 1080p, Showcase's six points and the juiced pack): see
`Docs/Reference/PoE2/rendering-ledger.md` §13c (Direct3D 11, before FSR 3), §14c (Direct3D 12 with FSR 3 on Low: 1.27 ms,
worst view 2.59; the defaults 2.61, worst 3.84) and `budgets.md` §1's post row.

*Checks:* `Core.Tests/PostChainRulesTests`, `Core.Tests/JitterTests`, `EditorTools.Tests/PostChainRenderTests` (a flat patch
through FSR 3 on Low), `CameraSetupTests`, `UrpPatchTests` (hunk F),
`Performance.Tests/OptionsSwitchPlayTests`; `Tools/poe2/rendering_read/post/check_post_constants.py` (local, on the
client).
