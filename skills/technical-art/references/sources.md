# Sources

The outside sources this skill draws on, one line each, with what was taken from each. Where a source was only read
as an abstract or a search summary, the line says so: treat what rests on it as unverified until the source itself is
read.

## Grinding Gear Games and Path of Exile 2

- **Rendering Path of Exile 2**, Alexander Sannikov (GGG), ExileCon, Jul 2023, https://www.youtube.com/watch?v=TrHHTQqmAaM. Watched with captions: the depth test dropped for parallax (09:03) and decals (10:57–12:00), bent-normal shadows "almost free" (17:31), shore parameters clamped to 0–1 (21:27), GI "about 1 ms" constant (41:24), no TAA (46:26).
- **Evolving Path of Exile's Renderer**, Alexander Sannikov (GGG), ExileCon, Nov 2019, https://www.youtube.com/watch?v=whyJzrVEgVc. Watched with captions: the forward pipeline kept (01:57), the cheap wetness shader (07:12), the "two major light sources" cap (17:19), no baking across tiles (22:35–23:36), water's source and sink (33:45), the multigrid solve (34:44), texture bombing (40:40).
- **Radiance Cascades** (paper draft), Alexander Sannikov, undated, https://github.com/Raikiri/RadianceCascadesPaper. Read in full: PoE2's GI is screen-space, 3 ms on a GTX 1050.
- **The Engine of Path of Exile**, Alexander Sannikov (GGG), ExileCon, 7 Nov 2026, https://www.youtube.com/watch?v=8CEAhCzmXJM (Day 2 stream, 3:43:30–4:33:47). Studied from a transcript checked against the captions, with 165 frames: the source of the UV-space parallax and contact fades (`shaders.md` SH10) and of the technique sheet.
- **The Trials of Game Engineering**, Jonathan Rogers (GGG), a talk to students during PoE2's development, https://www.youtube.com/watch?v=SPgZZ-jjvF0. A transcript of 03:15–08:50 and frames: Forward+, screen-space shadows on every light, GI "for all of our effects" (07:12–08:34).
- **GGG's Path of Exile 1 talk slide on screen-space GI** (2018): "can't rely on it for level/effects design". It is about PoE1's SSGI, not PoE2's GI.
- **GGG's hiring posts.** GGG has no technical artist role: engine and graphics programmers build the renderer and tools, and a materials artist works on top.
- **The Path of Exile 2 client**, as installed (readings name their build: 0.5.5.8 for the older ones, 0.5.5.10 for the rest). Its shader sources, graph and material files, area, tile, ground, decal and scatter formats, and the executable's functions (cited by address). Read with `Tools/poe2/poe2_client.py` and `Tools/poe2/poe2_dat.py` in the game repository; `Docs/Reference/PoE2Sources.md` says what each source answers. Its formats, rules, numbers and methods are copied; its assets never.
- **PoE2's Act 1 tile and material files, measured by our own scripts** (Oct 2026): one LOD everywhere, the no-shadow flag on 13 of 219 materials, shadow-only meshes 6% of tile triangles.

## Blizzard and Diablo IV

- **Peeling Back the Varnish: The Graphics of Diablo IV**, Cantin, Buckley, Todisco, Aikman, Delmont (Blizzard), 2023, https://news.blizzard.com/en-us/article/23964183/peeling-back-the-varnish-the-graphics-of-diablo-iv. Read in full: graphics tech art's cross-zone shaders (terrain blending, foliage interaction, water, status states), puddles in ruts.
- **H2O in H3LL: The Various Forms of Water in Diablo IV**, Aaron Aikman (Blizzard), GDC 2024, https://schedule.gdconf.com/session/technical-artist-summit-h2o-in-h3ll-the-various-forms-of-water-in-diablo-iv/901730. The abstract only; the talk itself was not reachable.
- **Embracing Art Performance on Diablo IV**, Evan Edwards (Blizzard), GDC 2024, https://schedule.gdconf.com/session/embracing-art-performance-on-diablo-iv/899659. The abstract only.
- **Blizzard's job posts** for a Senior Technical Artist, Graphics and Performance (Diablo; an unannounced game), 2025: a separate performance tech artist beside graphics tech art.

## Other studios and craft writing

- **Speaker Q&A: Jodie Azhar on formalising technical art** (Creative Assembly), GDC, 2018, https://gdconf.com/news/speaker-qa-jodie-azhar-advocates-formalizing-technical-art-processes.
- **The Visual Technology of Gears 5**, Colin Penty (The Coalition), slides: budgets per mode, and milestones judged by the share of frames at 60 fps (70 / 80 / 90 / 99%).
- **The Technical Art of Uncharted 4**, Waylon Brinck and Andrew Maximov (Naughty Dog), SIGGRAPH 2016, https://advances.realtimerendering.com/other/2016/naughty_dog/index.html. A search summary of the slides: AO as the visible cone, "BRDF micro shadowing" darkening direct light at the terminator and in cracks. Unity's HDRP Micro Shadows credit the talk (https://docs.unity3d.com/Packages/hdrp/manual/Override-Micro-Shadows.html). The exact fit `saturate(|N·L| + 2·AO² − 1)` is from memory of HDRP's implementation, not re-read.
- **RuneScape: Highlighting & Canopy Cutout**, Mod Saj (Jagex), Mar 2020: obstruction measured, faded over frames.
- **Last Epoch players' complaints about its occlusion fade**, forum posts, 2021. A community source, not a studio's.
- **Water drop 3b: physically based wet surfaces**, Sébastien Lagarde, 2013: wet albedo and porosity.
- **Normal Mapping for a Triplanar Shader**, Ben Golus, Sep 2017, https://bgolus.medium.com/normal-mapping-for-a-triplanar-shader-10bf39dca05a. A search summary only: read the article before writing the swizzle.
- **Biplanar Mapping**, Inigo Quilez, 2020, https://iquilezles.org/articles/biplanar. A search summary: two fetches instead of three, the two dominant planes, artefacts where the normal's three components are equal.

## Unity

- **URP manual, 6000.6:** rendering paths comparison; Forward+ limitations; light limits.
- **Universal Renderer asset reference, 6000.6:** depth priming modes and requirements.
- **GPU Resident Drawer and its performance considerations, 6000.6:** requirements, exclusions (MaterialPropertyBlock, an Animator hierarchy), GPU cost, the depth-priming fix.
- **URP asset reference, 6000.6:** shadows, soft-shadow filters, upscalers, the opaque texture, the variant log.
- **Render Objects: draw a character behind walls, 6000.6.**
- **Upgrade to Unity 6.4:** Compatibility Mode removed.
- **Preview of Screen Space Reflections for URP,** forum posts by Unity staff, May–Jul 2026.
- **Docs for Shader Graph Keywords, the Dither node, Material Variants, AssetPostprocessor, Texture2D.Compress and RenderMeshIndirect** (17.x / 6000.6).
- **Docs for ProfilerRecorder, the Rendering Profiler module and FrameTimingManager** (6000.0): counters readable in release players.
- **URP 17.6 package source** (Unity 6000.6.5f1, `Library/PackageCache/com.unity.render-pipelines.universal@2309ae255609/`): `AmbientOcclusion.hlsl` (material AO goes to indirect light only, SSAO to direct by strength), `ScreenSpaceReflectionRendererFeature.cs` (behind `URP_SCREEN_SPACE_REFLECTION`), `ShaderGraph/Includes/ShaderPass.hlsl` (`SHADERPASS_SHADOWCASTER` = 3), `UniversalRenderPipelineAsset.cs` (upscaler enum: FSR = 3).
- **Core RP 17.6 package source** (6000.6.5f1): `Runtime/GPUDriven/GPUResidentDrawer.Validator.cs` (the drawer refuses unless BRG stripping is Keep All); `Runtime/GPUDriven/Culling/InstanceCuller.cs` (a flipped instance's bin sets `BatchDrawCommandFlags.FlipWinding`), `ShaderLibrary/UnityDOTSInstancing.hlsl` (`LoadDOTSInstancedData_WorldTransformParams`: w is -1 for a flip-winding instance), `ShaderLibrary/SpaceTransforms.hlsl` (`GetOddNegativeScale`). The flip behaviour is measured by `MirroredMeshRenderTests`.
- **The editor's own list of profiler counters** (`ProfilerRecorderHandle.GetAvailable`, Unity 6000.6.5f1): 100+ render and memory counters with their release-player availability flag (`profiling.md` §2).
- **Memory Profiler 1.2.0, manual and source:** "You can only take a memory snapshot in development Players"; what "Graphics (Estimated)" is and is not; `AllMemorySummaryModelBuilder`, `UnityObjectsModelBuilder`, `SnapshotDataService`. The reader's numbers were checked against Windows' GPU process counter on 24 runs.
- **Profile Analyzer 1.4.2, manual and source:** aggregates marker data over a set of Profiler frames and compares two sets; `ProfilerWindowInterface.PullFromProfiler`, `ProfileAnalyzer.Analyze`, `ProfileData.Save`. Run on three captures.
- **Mesh Collider component reference**, https://docs.unity3d.com/Manual/class-MeshCollider.html. A search summary: "Convex mesh colliders are limited to 255 triangles"; not yet checked in 6000.6.5f1.
- **"Ingame Graphics Settings and Shader Stripping"**, forum thread, Oct 2024, Unity 6.0, https://discussions.unity.com/t/ingame-graphics-settings-and-shader-stripping/1541140. No Unity staff in it: variants are stripped for features no pipeline asset in the build enables.
- **"Deferred+"**, forum thread with Unity staff, Jan–Feb 2025, https://discussions.unity.com/t/deferred/1579636.

## Hardware and the market

- **Steam Hardware & Software Survey**, Valve, Sep 2026.
- **Comparable games' system requirements** (PoE2, Diablo IV, Last Epoch and others), store pages as of Oct 2026.
- **GPU benchmark comparisons, GTX 1060 against RTX 3070 Ti and RTX 5070 Ti** (PassMark, BestValueGPU, 2026): https://www.videocardbenchmark.net/compare/3548vs5878/GeForce-GTX-1060-vs-GeForce-RTX-5070-Ti ; https://bestvaluegpu.com/comparison/geforce-gtx-1060-vs-geforce-rtx-5070-ti/ ; https://www.videocardbenchmark.net/compare/3923vs4413/GeForce-GTX-1060-5GB-vs-GeForce-RTX-3070-Ti. Search summaries: a 5070 Ti is about 3.3× (PassMark) to 6.6× (BestValueGPU) a GTX 1060; a 3070 Ti about 2.6× to 3.5×.
- **GPU comparisons, RTX 2060 6 GB against RTX 5070 Ti** (the recommended GPU's ratio, `budgets.md` B2), read 12 Nov 2026: https://www.chipversus.com/compare/geforce-rtx-5070-ti-vs-geforce-rtx-2060 ; https://bestvaluegpu.com/comparison/geforce-rtx-2060-vs-geforce-rtx-5070-ti/ ; https://technical.city/en/video/GeForce-RTX-2060-12-GB-vs-GeForce-RTX-5070-Ti ; https://howmanyfps.com/graphics-cards/comparisons/geforce-rtx-2060-vs-geforce-rtx-5070-ti. Search summaries, the pages themselves not opened: PassMark 32,587 against 14,114, × 2.3; BestValueGPU "266.7% faster", × 3.7; games at 1080p "115% faster" against the 12 GB card, × 2.2 (Technical City); "220% faster on average across 100+ games", × 3.2 (HowManyFPS).

## Libraries, packages and tools

- **NVIDIA Image Scaling SDK v1.0.3** (`NIS_Scaler.h`, `NIS_Config.h`; MIT): the scaler and sharpener of the Default bundle (`post-chain.md`).
- **AMD FidelityFX SDK v1.1.0 / FSR 3.1.0**, in Nico de Poel's MIT Unity port (`Packages/fidelityfx.fsr` v1.0.0): the Low bundle's upscaler.
- **NVIDIA DLSS** through Unity's NVIDIA module (`com.unity.modules.nvidia`); **Intel XeSS SDK 2.0.1** (`libxess.dll`); **NVIDIA Reflex** through NVAPI; **SMAA**.
- **Unity VFX Graph package source** (`VFXAbstractParticleOutput`, `VFXSortingUtility`, `VFXAssetEditor`): where the sort and update settings of an effect output live (`effects.md` EF4).
- **Unity's HLSLcc translator** (`src/toGLSLInstruction.cpp`, `TranslateAtomicMemOp`) and **glslang**: why a raw buffer's atomic breaks on Vulkan and Metal (`constraints.md` C18).
- **Unity docs and behaviour also relied on:** the profiling guide (measure ms and medians, not average fps), BatchRendererGroup, mip streaming, QualitySettings in play mode, `IPreprocessShaders`, the Texture2DArray constructor with `MipmapLimitDescriptor`, Adaptive Probe Volumes, URP's Decal Projector and its DBuffer and Screen Space techniques, the Rendering Debugger.
- **Toksvig's normal-variance mip method** and **Kaplanyan et al. 2016** (specular anti-aliasing, 2σ² added to α²): the ground's and kit's specular filtering.
- **The MSVC standard library** (`std::mt19937`, `std::minstd_rand`, `uniform_int_distribution` and its `_Rng_from_urng`, Lemire's method), **FNV-1**, **MurmurHash2** and **MurmurHash64A**: needed to reproduce the client's random streams and ids bit for bit.
- **Hazel's non-linear spherical-harmonics evaluation** (the GI's read); **xatlas** (unwrapping derived pieces).
- **An outside screen-space radiance cascades implementation** measured at 2 / 6 / 26 ms (`lighting-support.md` L7); **Blizzard's fix of Diablo IV's lifted blacks after its open beta** (L6).
- **Diagnostic tools:** RenderDoc, PIX, Nsight, nvidia-smi, Project Auditor, Unity's Frame Debugger, Render Graph Viewer and Rendering Debugger, Windows' "GPU Process Memory" counter.
- **Meshy and Hunyuan3D:** image-to-3D tools, named as sources of derived pieces (`tools.md` T9).
- **CC0 placeholder material used in tests and examples:** the textures Bricks075B, Ground054, BrownMud02 and SparseGrass; PolyHaven's Mossy Cobblestone, castle wall slates and rusty metal 02; Kenney's Impact Sounds.

## Our own notes on these sources (game repository)

The detailed readings behind the rules, with file names, addresses, timestamps and frames:

- `Docs/Reference/PoE2/rendering.md`, its parts in `Docs/Reference/PoE2/rendering/`, and `Docs/Reference/PoE2/rendering-ledger.md` (what ours does differently from PoE2 and why).
- `Docs/Studio/research/technical-art/`: A the role and workflow at GGG and Blizzard; B PoE2 and Diablo IV surface techniques; C Unity 6 URP implementation; D min spec, budgets and profiling; E ExileCon 2026's engine talk; F PoE2's GI shaders; G its renderer shaders; H its footstep audio; I its ground corner pick; J its ground mask choice for a cell; K how its generator writes ground types into corners; L its frame order round the water; M its roof fade; N its ground scatter placement; O its ground fade extras; P its water extras and its area lights.
- `Docs/Studio/research/environment-art/F_video_notes.md` (Sannikov's 2019 and 2023 talks, with timestamps), `H_art_files.md` (the Act 1 file measurements) and `K_poe2_dressing_files.md` (the dressing-file survey); `Docs/Studio/research/lighting/` (`F_video_notes.md`: Rogers's talk; `A_ggg_lighting.md`, `B_radiance_cascades.md`, `G_capture_measurements.md`: GGG's lighting, the GI, the capture measurements); `Docs/Studio/research/level-design/K_poe2_mirrored_pieces.md` and `M_poe2_tile_corner_ground.md`.
- `Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md` §2–§4 and the test of it on one culvert tile (`Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md` §2–§4, §6): the modelling method for pieces derived from scans, image-to-3D or SDFs. The conform step, the texel densities (roots 65–87 px/m, wheels 133–186), the paper fringe, the source and conformed face counts, the weathering group.
- `Docs/Studio/tech/technique_sheet_exilecon_2026.md` and `technique_sheet_poe2_ground_parallax.md`: techniques from the talks, set against what we have.
