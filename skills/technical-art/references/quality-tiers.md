# Display options and their two bundles

The game has **no quality tiers**. Path of Exile 2 has none either (reference 06 §6.1, client 0.5.5.10): it has one set of [DISPLAY] options with defaults, one Steam Deck block, and a per-frame block the
options feed. Ours is the same: **one pipeline asset** (`Assets/Settings/PC_RPAsset`), **one renderer** (`PC_Renderer`) and
**one quality level** (`Default`), and PoE2's options, stored as PoE2's own "key=value" lines in `settings.json`
(`GameSettings.Display`, settings version 5; `Game.Core.DisplayOptions`, `DisplayRules`). The menu offers **two bundles**
of option values: **Default**, PoE2's PC defaults (0x14194b8e0), and **Low**, PoE2's Steam
Deck block (0x14194ca67) with Water Detail Low. A first launch writes the defaults in full. Picking a bundle only
writes its values into the options; **every switch reads the option that gates it, never a bundle's name**.
The performance reports up to `Docs/Studio/tech/perf_report_2026-11-11_tier_pass.md` measured an older three-tier table (Low,
Medium, High): read a tier name in them as that table's, not as one of these bundles.

Where the rest lives:
- PoE2's options and what each drives: `Docs/Reference/PoE2/rendering/06-quality-settings.md` ("06 §6.2" below), the
  device, HDR, streaming, the upscalers and dynamic resolution in `Docs/Reference/PoE2/rendering/05b-device.md` ("05b §5.8",
  "§5.12"), the post chain in `Docs/Reference/PoE2/rendering/12-post.md` ("12 §12.2");
- what differs from PoE2 and why: `Docs/Reference/PoE2/rendering-ledger.md` §12 (the options and their two bundles), §13
  and §14 (the post chain, FSR 3);
- the design: `Docs/Studio/tech/rendering_design/03-device-options-post.md`.

## 1. The options and what each one moves

`Game.Presentation.RenderOptions.Apply` puts the options into the frame whenever one changes (PoE2 applies on change,
0x14118f030); `SettingsApplier` calls it from the menus, `RenderOptions.ApplyBundle(name)` from tools, captures and
tests. The frame-order feature's `FrameSwitches` hold the options the passes and the other readers follow, and say so
through `FrameSwitches.Changed`; `RenderOptions.Switches()` finds them.

| Option (PoE2's key) | What ours moves | Default | Low | PoE2 source |
|---|---|---|---|---|
| `upscale`, `upscale_resolution`, `upscale_quality` | the asset's render scale: Bilinear and NIS at the step's scale (1 / 3.6.. 1), FSR at its ratio (1 / 3.. 1); in a player never below 600 lines (`FramePacing`). NIS is the post chain's composition (NVIDIA's SDK: sharpening at the full size, scaling at 0.5.. 1 a side, else URP's bilinear stretch); Bilinear URP's stretch; FSR AMD's FSR 3 in the chain (`post-chain.md` PC8); DLSS (Unity's NVIDIA module) and XeSS (Intel's, Direct3D 12) in the chain at each library's own size for the mode (PC9); one the device can't run reads NIS (0x14118ee1f) | NIS, UltraQuality: 1.0 | FSR, Balanced: 1 / 1.7 | 0x141075578, 0x14106accc, 0x14123f6d0 |
| `upscale_sharpness` | NIS's sharpness (s' = s + (1 - m)(1 - s) x 0.5 by the scale m), and FSR 3's RCAS, on whenever it is above 0 (0x14106aa0b) | 0.15 | 0.15 | 0x141195bdf |
| `shadow_type` | the shadow atlas S and each of its four maps, S / 2: the sun's map and every PoE2 light's (URP's high tier) | High: 4,096, maps 2,048 | Low: 2,048, maps 1,024 | 0x141192f62, 0x141265f74-fb4; Off loads as Low (0x14193f0a4) |
| `screenspace_effects` | 2 runs PoE2's GI (`GiFeature` active, the surfaces' read and the second output on: `radiance-cascades.md`); 1 or more runs the Shimmer and the rest | 2 | 1 | size block +0x38; 0x141195b46 |
| `screenspace_effects_resolution` | the GI's resolution shift Q (`GiLayout`: 16 px probes at 1080 lines at 0) and, at 1 or 2, the re-projector's view-space match; the screen-space shadows' level | 0 | 0 | 0x141192dd0 |
| `water_detail` | 0: the water's cheaper trace and foam (`_ArpgFrame.x`), a stand-in until the half-size water (`water.md` §6) | 1 | 0 | frame struct +0x3a |
| `light_quality` | the zone lights' and the effect pool's cap index, 0 to 2, a stand-in until the lights' own gate (`lights.md`) | 2 | 0 | 0x1411a9c5d |
| `texture_quality` | the Ground, Kit and Decal mip groups drop their largest mip at Medium and Low | High: none | Medium: one | 0x14118f56a |
| `texture_filtering` | anisotropy n forced on above 1, else trilinear; PoE2's screen offers 1, 2, 4, 8 and 16 (0x14095e4fa..0x14095e67e) | 8 | 8 | 0x14105c250 |
| `vsync_mode` | `QualitySettings.vSyncCount` (Off 0, Adaptive and Locked 1) | Locked | Locked | 0x14193f1b0 |
| `use_dynamic_particle_culling2` | PoE2's dynamic culling's aggression moves only while it is on (`ParticleCulling.Tick`, `effects.md` EF9); off, the aggression is 0 and a tile drops only arrivals past its 512 slots | off | on | 0x1410597a8 |
| `use_dynamic_resolution`, `dynamic_resolution_fps` | PoE2's controller (`Game.Core.DynamicResolution`, driven by `FramePacing` in players from `FrameTimingManager`: sqrt(0.9 / r), the mean of three, held inside 0.82..0.98, between the output's 1 / 7.2 (300 lines under Bilinear and NIS) and the options' render size) by the render scale | on, 60 | off, 60 | §5.12, 06 §6.2 |
| `framerate_limit`, `background_framerate_limit` (`_enabled`) | `Application.targetFrameRate`, the background cap while the window has no focus (`FramePacing`); both lower the dynamic resolution's target | off, off | off, off | 06 §6.2 |
| `bloom_strength`, `time_manipulation_effects` | bloom's intensity (exposure x 0.3 x strength) and the uber's radial blur (the post chain) | 1.0, on | 1.0, on | 12 §12.2 |
| `hdr`, `scene_brightness` | the output record (`ArpgFrameSettings`): scene scale `scene_brightness` in SDR, paper white / 80 x it in HDR10; HDR10 runs only where the player setting lets Unity offer it | off, 1.0 | off, 1.0 | 05b §5.8, 12 §12.9 |
| `reflex_mode` | NVIDIA Reflex through NVAPI: the driver's low-latency mode (Off, LowLatency, LowLatencyWithBoost), its sleep at the top of the frame, the frame limit 1,000,000 / `framerate_limit` with the cap on (`ReflexLoop`, `post-chain.md` PC10); none off an NVIDIA GPU or under `--no-nv` | LowLatency | LowLatency | 0x141073240, 0x14118f2c7 |
| `upscale_quality_xess` | XeSS's quality (0x14106c240: PoE2's Performance is XeSS's Quality) and so its render size (PC9) | Performance | Performance | 0x14106c240 |
| `ui_brightness` | carried; nothing reads it yet (the UI will) | PoE2's | PoE2's | 06 §6.2 |

Not options, the same on every bundle: PoE2's sun fit (the box light's feature) and one sun cascade, the shadow pick of four maps by type and score (a zone's lights cast on Low too: `lighting-support.md` L4), the frame order, no SSAO, the
GPU Resident Drawer, the SRP Batcher, depth priming Forced, MSAA off, LOD bias 1 and max LOD 0 (no PoE2 option drops a
LOD, so Low has no max LOD 1), URP's shadow-resolution tiers 256 / 1,024 / S / 2 (saved 2,048; the
player's light asks for the medium one, though it casts no map: Q10), and every dressing piece shown (no PoE2 option thins dressing: `DressingTiers` shows all
and is due to be removed).

**`renderer_type`** (`RendererType`, `RendererRules`, `RendererStartup`): PoE2's back end, DirectX11, DirectX12 (the default on
Windows) or Vulkan, read at start-up only. The build lists Direct3D 12, Direct3D 11 and Vulkan; a player whose option names another API
than the one running starts again once with Unity's `-force-d3d11`, `-force-d3d12` or `-force-vulkan` and quits, and a start already
forced never starts again. A back end that failed is never tried again, as PoE2's handler 0x142d6fd70 (build 0.5.5.10) falls back
to DirectX11 and writes it into the option: an unforced start on any but the build's first (`RendererRules.BuildOrder`, held to Player
Settings by `RendererBuildOrderTests`), a forced start on another API than the one forced, or an unforced start whose last new start
never came up (`RendererRelaunchMark`, a file beside the settings) is a fall: the option takes the API that runs, saved at once, and the
game plays on with no new start. Both bundles keep DirectX12: the Steam Deck's Vulkan is the client's Wine rule, not a display choice.

**Texture streaming** (`TextureStreamingRule`, `TextureStreaming`): Unity's mip streaming, in players and play mode, every
house-suffixed texture under `Assets/Game/Art/Zones/` imported streaming (`TextureImportRules` v2). Each frame the budget is PoE2's
target, min(70% of dedicated VRAM at most 8 GiB, Unity's desired texture memory (what this frame's renderers want, the never-streamed
included) + the `texture_quality` headroom: 1 GiB High, 256 MiB Medium, 0 Low); a texture drops at most seven mips (Unity's ceiling, a 2,048
texture's 16 × 16 stub). A preload group's textures are held at full size (`PreloadGroupCatalog`).

**Play mode keeps nothing it writes**. Unity 6.6 puts the quality settings back itself when play mode ends and leaves
them clean (measured: streaming, its budget and stub, the wait, the mip limits), so `ProjectSettings/QualitySettings.asset` never
takes them. It does not put back an asset's fields, so `PlayModeRenderSettings` (editor) takes every pipeline asset and renderer,
its features with it, leaving edit mode and puts them back on its return: without it a Low play run left the editor at a render
scale of 1 / 1.7 with half-size shadow maps, for the next save to write. It never overwrites the quality settings: that marks them
changed, and the save then writes URP's in-memory LOD cross-fade (copied from the pipeline asset) over the file's; the file saves
the pipeline's value (`RenderOptionsSetup`), so no save rewrites it.

## 2. What stands in, and what is gone

- **FSR** is AMD's FSR 3.1.0 inside the post chain (`post-chain.md` PC8): SMAA goes off under
  it, the projection takes PoE2's jitter, URP draws motion vectors for it, and the mip bias is log2(min(rx, ry)) - 1. There is no
  FSR 1 of URP's. On a device FSR 3 does not run on (Direct3D 11) the options take NIS instead, as PoE2's apply
  does (0x14118ee1f). **NIS** is NVIDIA's own, and **there is no TAA** (PoE2 has none; do not add it back): the
  game camera runs SMAA ULTRA and PoE2's post chain.
- **The area's fog** is PoE2's screen-space fog on every bundle (`fog.md`): PASS Downscaled is always built, so no
  option switches it. There is no volumetric haze of ours.
  **URP's SSR** is never switched by an option: the one renderer has it active, so a build strips its keyword-off
  variants (URP's prefilter, `ShaderBuildPreprocessor`), and switching it off at run time would draw with no variant to
  match. It runs on every bundle, a stand-in until the water's own ray replaces it. A feature that sets a
  shader keyword is switched by an option only once the build keeps both of its states.
- **The player's light** is the same point light on both bundles with no map: PoE2's screen-space march is its shadow
  (Q10).
- **A zone's lights keep their shadows on Low**: PoE2's four-map pick gives them their
  maps on both bundles; there is no `LightBudget`.

## Rules

**Q1. An option changes settings, never assets.** Shadows, scale, mips and features switch by option; nobody authors a
second set of art for Low (our own reasoning, not verified; the environment-art skill holds the same rule). *Check:* the showcase on the Low bundle still tells
its story.

**Q2. Switching bundles at run time breaks nothing.** No pink, no missing feature, no leak, and each step matches a
fresh start. With one asset every variant a bundle reaches is in the build. *Check:* `technical-check.md` R6: Low → Default → Low
in play at the game camera (`PerfCapture -perf-tierswitch`); `Performance.Tests/OptionsSwitchPlayTests` (the proving
ground through the post chain, defaults → Low → defaults → Low: no pink, no black frame, the defaults' frame the same
after the round trip, the player's light casting); `EditorTools.Tests/RenderOptionsSetupTests`.

**Q3. Every option's lever has a reason and a cost.** A lever without a measured or estimated cost is not shipped
(`budgets.md`). *Check:* §1's table and `budgets.md` §1's bundle columns.

**Q4. The GPU Resident Drawer is A/B tested on the Low bundle** at the min-spec estimate; kept unless it loses by more
than 5% GPU time with no CPU gain that matters.

**Q5. Deferred+ is a benchmark only**, in a dungeon stress scene with 40 to 60 lights once a dungeon kit exists.

**Q6. One frame: one pipeline asset, one renderer, one quality level, holding PoE2's defaults.** A feature is added or
changed on `PC_Renderer` and ARPG > Tech Art > Apply Render Options run again (`Assets/Game/Editor/Rendering/RenderOptionsSetup.cs`);
an option turns a feature off with `SetActive` (an inactive feature records no pass and holds no render texture, which
is what the per-tier renderers were for), never with a second renderer or a quality level. *Check:*
`RenderOptionsSetupTests.TheProjectHasOneFrameHoldingPoE2sDefaults` fails while `RenderOptionsSetup.Problems()` lists any.

**Q7. A LOD Group has at least two LODs, or the piece has none** (the validator's rule, kept though no option drops a LOD
now: a one-LOD group draws nothing above max LOD 0's level if that ever changes; measured 11 Nov 2026).

**Q8. Mip limits go by group, and a texture's group by its folder.** The groups are `RenderOptions.GroundGroup`,
`KitGroup` and `DecalGroup` (PoE2's reducible kinds); the global limit stays 0, so a texture in no group keeps every
mip. `TextureMipGroups.For(path)` names a texture's group. *Check:* the snapshot's `textures_mb` on Low against Default.

**Q9. The wet ground's sparkle test is accepted only with the anti-aliasing it ships with.** It passed with
TAA on every tier (65 one-frame glints per 10,000 pixels on wet setts without anti-aliasing, 0.0 with TAA; measured
11 Nov 2026). The game has no TAA (PoE2 has none), so the front-sun walk
(`Tools/perf/clips_tr002.json`) was filmed again in the release capture player on both bundles, beside its dry twin
(`_Wetness` 0, a local edit), and measured with `Tools/perf/sparkle.py`'s one-frame glints (a glint
is 30 luma above the aligned frames before and after), frames 60-70, 115-125 and 195-205:

| Crop (1920 x 1080) | Defaults: SMAA ULTRA, NIS 0.15 (wet / dry) | Low: SMAA, FSR 1 at 1 / 1.7 (wet / dry) |
|---|---|---|
| setts X800 Y400 320 x 240 | 25.6, 5.6, 5.9 / 0, 2.0, 0 | 2.1, 0.6, 0.0 / 0, 0.7, 0 |
| sand X200 Y650 320 x 240 | 63.4, 32.0, 31.9 / 8.1, 0, 0.1 | 13.9, 3.0, 2.4 / 0.6, 0, 0 |
| shore X880 Y150 320 x 200 | 6.0, 6.6, 28.3 / 0, 0, 0.5 | 0.7, 0.0, 0.5 / 0, 0, 0 |

**On the defaults the wet ground glints again without TAA** (measured 25 Nov 2026, RTX 5070 Ti): the test
fails there, and Low, at its smaller render, holds. PoE2 ships without TAA and filters its specular instead (`shaders.md`
SH7): the fix is the material model's specular filtering without TAA (`material-model.md`), not TAA back. *Check:* the walk
filmed again with that filtering in, `sparkle.py --crop setts 800 400 320 240 --crop sand 200 650 320 240`, wet within 2x of dry.

**Q10. The player's light has no shadow map**: on both bundles the player's light is
a point light with no map, shadowed by PoE2's screen-space march on channel 0 (`ScreenSpaceShadowsFeature`, which runs at
`screenspace_effects` 1 and 2, both bundles), its threshold 130 units. Its shape never changes with a bundle;
there is no `PlayerLightTiers` and no Low spot. The scene builder's torch takes `MarchedLight`.
*Check:* `Performance.Tests/PlayerLightShadowTests`, `OptionsSwitchPlayTests`; `Diagnostics.Tests/LightCountersTests`.
