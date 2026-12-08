# Profiling: the harness, the tools, reading counters

**Where the rest lives** (paths in the game repository). The harness is ours and PoE2 has no counterpart to copy; what
it times is PoE2's frame on URP:

- PoE2's frame: `Docs/Reference/PoE2/rendering.md` (§1.3, the frame in outline) and `Docs/Reference/PoE2/rendering/02-frame.md`.
- What differs from PoE2 and why, and what each part measured or left not assessed: `Docs/Reference/PoE2/rendering-ledger.md`
  (each stage's "Measured, and not assessed").
- The design of the frame the captures run on: `Docs/Studio/tech/rendering_design/01-frame.md`.
- The game's performance rules: `Docs/Engineering.md` §5. The lines a capture is judged against: `budgets.md`.

## Rules

**P1. GPU numbers come from release players, never the editor.** The editor adds its own windows, scene view and heap
work; Unity says to profile builds on target hardware. The capture player is a **release**
(non-development) Windows build: the players are DirectX builds, and GPU budgets and look calls are judged on Windows,
which is why the capture scripts are PowerShell 7 files (§4). *Check:* every CSV row's build is the capture player, not "editor".

**P2. Fixed bundle, fixed output, fixed points.** One bundle of display options per run (`-perf-tier Default|Low`; an old "High" or "Medium" runs the defaults), 1920×1080 windowed output (the tier's render
scale on top), vsync off, no frame cap; capture points chosen by the same rule from the same ground, so two runs compare
(`CapturePoints.Spread`: the NavMesh vertex nearest the start, then farthest-point sampling, ≥ 8 m apart). A runtime
tier switch (`-perf-tierswitch`) is shot 1.5 s of game time after each step, never sooner: a release player draws
thirty frames in a few hundredths of a second, before anything that eases across the change (the zone's own lights
fade over 0.6 s) has settled, and the shot then differs from a fresh start for no fault. *Check:* two
runs on one build give the same points (the harness tests) and medians within 5%.

**P3. Warm up, then record.** 60 frames to settle (shader warm-up, streaming, the camera's arrival), then 300 frames per
point; the juiced pack fights for 4 s, then records 30 s (our own reasoning, not verified; the 4 s is ours). GPU
times arrive a few frames late.

**P4. Fix the GPU clock where possible.** The development machines' GPUs boost; a locked clock (`nvidia-smi -lgc`, needs an admin shell)
makes runs comparable. When it isn't locked, run each configuration twice, interleaved (A, B, A, B), and report both.

**P5. Memory and Profiler frames come from the development capture player, and from nowhere else.** Unity takes a
memory snapshot only in a development player, and only a development player records Profiler frames, so a
second, development build of the same scenes exists for those two jobs. Its frame times are never budget numbers (P1):
its CSV rows say `development` in the build column. *Check:* a VRAM number names its snapshot; a GPU or CPU budget
number's row never says `development`.

**P6. The VRAM number is the Memory Profiler's "Graphics (Estimated)", and says so.** It is Unity's own estimate from
each resource's size and format, not a reading of the card ("the VRAM usage is likely to be similar, but not
guaranteed"). The player's dedicated video memory as Windows counts it is recorded beside it on every run (§6), and a
report gives both. Measured 11 Nov 2026 on four scenes and three tiers (`Docs/Studio/tech/perf_report_2026-11-11_vram.md`):
Windows' count sat 41 to 92 MB above the estimate every time (what no Unity object owns: the swap chain, the driver's
own), and the development and release players' counts were within 1 MB of each other, so a development snapshot stands
for the release player. *Check:* Windows' count is above the estimate, by less than about 150 MB; an estimate above
Windows' count, or a wider gap, is looked into before either number is used.

**P7. Lights are counted by URP, for the capture camera, every frame.** A light line (`budgets.md` §2) is checked on
what URP's culling kept for the view and on what its shadow pass drew, never on a scene's light list or on what a
component believes: a list counts a light whose range reaches no pixel, and the effect pool counts lights it holds off
screen. `Game.Diagnostics.LightCounters` reads both while the frame is recorded (§2) and draws nothing (URP 17.6.0, `UniversalLightData.visibleLights`,
`AdditionalLightsShadowCasterPass.Setup`, `AdditionalLightsShadowAtlasLayout`). *Check:* at
`Scenes/Tech/LightKindsExample`'s `pp_e_counted` the CSV reads 10 own, 3 pooled and 3 other lights on every tier (its
two shadowed spots and the characters' rim, a second directional light), and 2 shadowed lights and 2 maps on Medium
and High, 0 on Low; at `pp_f_overflow`, 6 shadowed lights and 11 maps on Medium at `shadow_atlas_scale` 2, and at 1 on
High; `LightCountersTests`. Counting costs nothing that can be measured: with and without it the GPU median moved by
0.00 to 0.01 ms and the main thread by 0.02 ms either way, inside the noise (12 Nov 2026, five interleaved rounds).

**P8. What a tier's local-light shadows cost is read against a build without them; they can't be switched on for a
run.** URP keeps shader variants per pipeline asset when it builds a player. An asset with additional-light shadows
off keeps no variant that reads one (`m_PrefilteringModeAdditionalLightShadows` Remove). An asset with them on keeps
only the variants that read them (SelectOnly, unless the off variants are asked for), and at run time the keyword
then stays on with an empty atlas (URP 17.6.0, `ShaderBuildPreprocessor`, `UniversalRenderPipelineAssetPrefiltering`,
`AdditionalLightsShadowCasterPass.SetShadowGlobalKeywordsAndConstants`). Two things follow:
- **Off to on needs a build.** Setting the switch on Low's asset in a running player draws the maps and nothing
  samples them: measured 12 Nov 2026, `shadow_maps` read 6 and not one pixel of the frame changed
  (0.0% over 16 levels). No error, nothing pink. So the harness has no "on": what a shadow would cost on a tier
  that has none is a second capture player built with that tier's asset changed, run in interleaved rounds against
  the first (`Docs/Studio/tech/data/player_shadow_2026-11-12/run_rounds.ps1`).
- **`-perf-local-shadows off` takes away the maps, not the reading.** On every tier the surfaces still run the
  variant that reads a local shadow, against an empty atlas. The difference from the tier as it is, is what the
  shadows in view cost on a tier that has them (`budgets.md` §1a's line). It is not what the tier pays for having
  them at all; that needs the second build too.
*Check:* a cost reported for local-light shadows on a tier names its two builds, or says the tier already had them;
with the shadow on, `shotdiff.py` against the run without shows pixels changed where the shadow falls.

## 1. The harness

| Part | Where | What |
|---|---|---|
| Driver | `Assets/Game/Diagnostics/PerfCapture.cs` | Started by `-perfcapture` on the player's command line (a `RuntimeInitializeOnLoadMethod` that does nothing otherwise). Sets the tier, output size and vsync; loads each scene; aims the scene's camera at each capture point at the game camera's pose (a `LateUpdate` at execution order 10000, after the game camera); records; runs the juiced pack in the proving ground; writes one CSV; quits |
| Options | `CaptureOptions.cs` | `-perf-tier Default|Low` (a bundle of display options), `-perf-scenes A,B`, `-perf-points 6`, `-perf-warmup 60`, `-perf-frames 300`, `-perf-juiced-seconds 30`, `-perf-width`, `-perf-height`, `-perf-out <folder>`, `-perf-label <text>`, `-perf-hold <seconds>` (keep the last scene drawn before quitting, for the video-memory reading of §6), `-perf-lightcounters off` (leave URP's light rows out: only to measure what the counting costs), `-perf-gi-read off` (the surfaces read nothing of the GI while its passes run, `GiFeature.SurfaceRead`: the read's cost is a Default run minus one with this, the passes' this minus one at `-perf-option screenspace_effects=1`; `run_capture.ps1 -NoGiRead`); in the development player only (P5): `-perf-memory` (a Memory Profiler snapshot per scene, §6) and `-perf-profile` (the Profiler's frames of each scene's first point, §6) |
| Settings A/B | `PipelineOverrides.cs` | `-perf-proposed` applies the render-setup proposal to the tier's pipeline asset at runtime (1 cascade at 24 m, LOD cross-fade off, depth priming Forced, soft shadows and opaque copy by tier); `-perf-drawer on|off` the GPU Resident Drawer A/B; everything is put back when the capture ends, so an editor run never leaves the assets changed. `-perf-features-off <name,name>` switches renderer features off on the tier's renderer by name (`PostChain`, `ScreenSpaceReflection`...; `ScreenSpaceAmbientOcclusion` is on no tier) and `-perf-local-shadows off` stops local lights casting while they still shine: what a feature or the local shadows cost on a tier is a run as the tier is minus a run without (`budgets.md` §1a's Medium and High lines; `compare.py --cost-of`; what "off" leaves in, and why there is no "on": P8). `-perf-local-atlas <pixels>` sets the local lights' shadow atlas size for the run. A feature the tier's renderer lacks is logged and nothing changes. `-perf-shots` saves a screenshot at each point into `<out>/shots/`. `-perf-tonemap none|neutral|aces` (`SceneOverrides.cs`) puts a global volume above every other whose only override is the tonemapper, so a scene graded under one mode is shot under another without a rebuild. `-perf-mirror Name=all|half|baked` (`run_capture.ps1 -Mirror`) mirrors the named object's children as the runtime flips a piece (their local x scale negated, `MirrorTwin.Mirror`), every other one of them (flipped and unflipped copies in one view: what the drawer's split costs), or turns each into its baked twin, the same picture at a positive scale (`MirrorTwin.BakeInPlace`): an `all` run's shots against a `baked` run's show what a negative scale changes on the tier (`constraints.md` C16) |
| Scene A/B | `SceneOverrides.cs` | `-perf-rubble-steps <n>` sets the march steps of every rubble material in the loaded scene (0 = the height contact fade alone, a material's own default; 12 marches every patch, SH10; the tier still halves or drops them); `-perf-scale Name=factor[,Name=factor]` multiplies the X and Z scale of named objects, so a patch can fill the screen and its cost per screen rise above the noise; `-perf-shadow-tier Name=low|medium|high[,Name=tier]` gives named lights one of URP's three shadow-resolution tiers, whose map size is the tier's pipeline asset's (`quality-tiers.md` §2), so one light's maps can be made smaller without touching the others'; `-perf-hard-shadows Name[,Name]` draws named lights' shadows hard, one comparison sample a pixel (URP picks the filter per light at run time, so no other build is needed); `-perf-shadow-casters Name=characters+large` lets only those classes cast in a named light's shadow (characters, large kit at 1 m and over, ground, small pieces: `SceneOverrides.Classify`), through URP's custom shadow layers and a test layer (bit 7) no light reaches, and logs what was in the light's reach by class; one light a run (`run_capture.ps1 -HardShadows`, `-ShadowCasters`); `-perf-spot-lights Name=outer/inner` draws a named point light as one spot pointing straight down with that cone in degrees, the same colour, intensity, range and shadow, so its shadow is one map where a point light's is six (`-SpotLights`; read its cost against the Low-off player run with the same switch, so the light's shape and its shadow come apart). `-perf-box-light on|off|noshadow`: the box light is on every tier's renderer as shipped; `off` takes it off for the run, so URP's own sun map and its fade by distance draw (what it is measured against), `noshadow` keeps it and takes the sun's shadow away (the sun's map's cost is a run as shipped minus one with this), and `off-noshadow` does both (URP's own sun map's cost is an `off` run minus this one; what the box changes for local lights, their shadow distance and no fade, is a `noshadow` run minus this one). Every run's CSV has `map_casters` (casters whose bounds land on the main-light map the frame sampled, URP's or the box's) and, with the box on, `box_casters` (the casters its planes keep), `box_w_m`, `box_h_m`, `box_depth_m` and `box_footprint_m2` (PoE2's fit: its depth along the light and its winning turn's footprint on the ground) and `box_map` (`-BoxLight`). `-perf-wind off|nopush` (`-Wind`): `off` draws every waving ground-scatter pattern still (the wind's cost is a run as shipped minus this), `nopush` keeps the wind and drops the push; a clip's three runs go to `Tools/perf/wind_measure.py`, which splits the motion into push and wind (`scatter.md` §6b). All are put back when the capture ends: in the editor the shared material is the project's asset |
| Extra views | `CaptureOptions.cs`, `PerfCapture.cs` | `-perf-at x:z` (repeatable) adds a capture view on the floor at that world point, recorded as `at0`, `at1`… before the spread points (several in one argument, comma-separated, which is how `run_capture.ps1 -At "0:0,4:0"` hands them over); a scene with no NavMesh (an example scene) is measured at these and its named views alone: one patch or piece in view without marking the scene (a scene's own named views are its `PerfPoint_<name>` objects). With `-perf-tierswitch` the first one is also where the runtime tier switch is watched and shot, so the switch can be aimed at the surface a tier change could break (as it was at the Showcase's water) |
| Points | `CapturePoints.cs` | Farthest-point sampling over the NavMesh's vertices (bakes the scene's NavMesh surfaces first if no data is loaded) |
| Statistics | `FrameSeries.cs` | Median, p95, p99 (linear interpolation between ranks), max, share within 16.7 ms |
| Assembly | `Game.Diagnostics.asmdef` | Outside the five layers, references Core → Presentation; compiled only when `UNITY_EDITOR` or `ARPG_PERF_CAPTURE` is defined, so the shipping game never contains it. Tests: `Assets/Tests/Diagnostics.Tests` |
| Build | `Assets/Game/Editor/Profiling/CapturePlayerBuild.cs` | ARPG > Profiling > Build Capture Player: release Windows player of ProvingGround, Showcase and the generated zone (`GeneratedZone.unity`, the game's generator through its bootstrap; it stands where the greybox `WC_LDTEST2_s0` did in older captures; it shoots with the HUD drawn), the technical examples and PoE2's lights example (the one scene with an area fog: its cost is `-perf-hide WA_ScreenspaceFogEnv_Template`; `-perf-hide` finds what is spawned `DontSave` too, and hides again after the first frame and at each view) into `Builds/PerfCapture/` (git-ignored), with `ARPG_PERF_CAPTURE`; needs Player Settings > Frame Timing Stats (on). ARPG > Profiling > Build Capture Player (Development) builds the same scenes as a development player into `Builds/PerfCaptureDev/` (P5; batch: `CapturePlayerBuild.BuildDevelopment`). A build leaves the Input System's project-wide actions in `ProjectSettings.asset`'s `preloadedAssets` and reserialises a few settings files: discard them unless a setting was meant to change. Measured 25 Oct 2026: a build rewrites the URP assets' shader prefiltering fields (`m_Prefilter*`), `DefaultVolumeProfile`, `UniversalRenderPipelineGlobalSettings`, `GraphicsSettings`, `QualitySettings`, `UnityConnectSettings` and `ProjectSettings.asset`'s `preloadedAssets`: `git restore` them, and when a settings change is meant, re-apply only its lines |
| No player in the worktree | `CapturePlayerBuild.Build` | **A fresh worktree has no capture player: build it, never mark a capture NOT ASSESSED for that.** With a Library borrowed from a worktree that has built one (`Builds/PerfCapture` beside it) the batch build takes about 9 minutes; a cold Library compiles every variant and needs the machine quiet (no other Unity, 14 GB free). The only reasons a capture is NOT ASSESSED are a busy machine (P1) or hardware this machine lacks. **Plan the set's time first:** one `run_capture.ps1` run of four scenes at 6 views and 300 frames took about 15 minutes; `-Points 3 -Frames 150` and fewer scenes a run cut it. Await each run with a timeout longer than it takes (a `$` command in the REPL with `.timeout(1800000)`): at the shell's default 10 minutes it moves to the background and the next run starts beside it, and two players at once spoil both runs' timings |
| A player that hangs | `PerfCapture` logs each step (the scene loaded, the overrides, the run-time NavMesh bake, the points found) | **Read the log's last line before guessing**: the Surface FX example froze in `PointsFor`'s run-time `NavMeshSurface.BuildNavMesh()` (a scene without baked NavMesh data is baked once there), whose `CollectObjects.All` took the area's weather attachment, a quad with 100 km bounds, and voxelised forever; hiding every group (`-Hide`) did not help because the attachment spawns from the area. The attachment now carries a `NavMeshModifier` that ignores it (`fog.md`). No debugger is installed; a step log and a rebuild (about 3 minutes with a warm Library) found it |
| Run | `Tools/perf/run_capture.ps1` (on Windows, in PowerShell 7: §4) | Backs up the character saves, runs the player per tier and label, restores the saves, collects the CSVs into `Tools/perf/out/` (git-ignored). `-Hide`, `-Decals`, `-RubbleSteps`, `-At`, `-Scale`, `-FeaturesOff`, `-NoLocalShadows`, `-LocalAtlas`, `-ShadowTier` and `-NoLightCounters` pass the A/B options through. `-Memory` and `-Profile` run the development player with `-perf-memory` or `-perf-profile`. `-Hold <seconds>` passes `-perf-hold`. Every run appends the player's video memory as Windows counts it to `out/gpu_memory.csv` (§6). **A watchdog on every run** (`-Watchdog`, 900 s by default, 0 off): a player still running then is killed and logged to `out/hangs.csv` with its log's last line, and the script goes on (`box_light_check_r1.md` W2: one player hung for 38 minutes) |
| Compare | `Tools/perf/compare.py` | Reads CSVs and `Tools/perf/perf_budgets.json` (`budgets.md` in machine form), scales GPU ms to the tier's own hardware (B2: Low by `--gpu-scale` to min spec, Medium and High by `--gpu-scale-recommended` to the recommended GPU), prints a Markdown report with pass / warn / block per line, and a side-by-side when given two labels. The light lines are caps: one over is a block, with no warn margin. Its verdicts are per line and know nothing of where content came from: a block it prints on a line only placeholder content breaks is a warning in the check's report (`technical-check.md` §1). `--cost-of <name> --with <label> --without <label> --rounds <n>` checks what one thing costs (a renderer feature, the local shadows) against its line in the file's `costs`: the labels are `<label>1` to `<label>n`, interleaved runs (P4), and the verdict is on each scene's mean over its views, the median of the rounds. It reads `snaps/memory.csv` the same way, so VRAM and textures are checked against their lines like any counter |
| Shots compared | `Tools/perf/shotdiff.py` | Pairs two runs' `-Shots` screenshots by scene and point (`--a <label>_<tier> --b <label>_<tier>`) and prints, per view, the share of pixels whose largest channel difference is over 16 grey levels and the mean difference; `--sheet` writes a contact sheet (a, b, the differing pixels marked). It leaves the juiced pack out (a live fight is never the same picture twice). Run the same build and tier twice first: flames, water and TAA alone differ by up to about 1.5% of pixels at a view, and that is the floor a change is read against |
| Memory | `Assets/Game/Editor/Profiling/MemorySnapshotReport.cs` | ARPG > Profiling > Read Memory Snapshots (batch: `MemorySnapshotReport.Run -perf-snaps <folder>`): opens every `.snap` in `Tools/perf/out/snaps/` with the Memory Profiler's own reader and writes `memory.csv` (harness rows) and `memory_types.csv` (§6) |
| Profiler captures | `Assets/Game/Editor/Profiling/ProfileCaptureReport.cs` | ARPG > Profiling > Analyze Profiler Captures (batch: `ProfileCaptureReport.Run -perf-profiles <folder>`): runs the Profile Analyzer over every `.raw` in `Tools/perf/out/profiles/` and writes a `.pdata` beside each and `markers.csv` (§6) |

**The juiced pack** (in the proving ground): the player invulnerable on the proving ground's autopilot
(it fights with its skill bar), its mana kept full the whole fight, the monsters healed each frame so all sixty stand to the end
(every hit, ailment and number still plays), and the spawner's dice, clocks and Unity's random started from one seed
(`PerfCapture.JuicedSeed`) so every run fights the same pack: `Game.Diagnostics.FightPreset`, the preset any measured
or scripted arena run puts on (each switch its own: a run that counts kills or damage keeps the monsters mortal and takes the
mana alone). Without it the hero ran dry mid-fight and the pack
thinned as it died, so a run drew less than the worst case and varied: juiced rows measured before 26 Nov 2026 are not comparable with later ones. The pack: 40 ordinary monsters in four packs of ten, 15 magic in three packs of five, 5 rares, at
area level 30, provoked, in a 7 m ring; three soft-shadowed spot lights on every bundle (a zone's lights keep their shadows on Low as PoE2's do; with the sun's map they are the four maps of `budgets.md` §2, so the worst case is a legal screen; the player's own light is the scene's and has no map). Differences from the research scenario it follows (`Docs/Studio/research/technical-art/D_performance_budgets.md`): the
autopilot's skill bar (not four chosen skills), no scripted enemy ground effects beyond what the monsters cast. Its rows
are labelled point `juiced`. **It is a load shape, not a content test:** every current monster, weapon, skill and damage number is a placeholder that won't ship, so the juiced pack stands in for the worst case's size (≈ 60 skinned monsters, ~20 effects, 3 shadowed lights) and is re-based when the real monsters, skills and effects exist. The zone capture points are the main measurement.

## 2. Counters a release player exposes (Unity 6000.6.5f1, read from the editor)

Recorded every frame through `ProfilerRecorder` (flag *AvailabilityNonDevelopment*):

| CSV metric | Counter | Notes |
|---|---|---|
| `frame_ms`, `cpu_main_ms`, `cpu_render_ms`, `gpu_ms` | `FrameTimingManager` (needs Frame Timing Stats in the player) | GPU total only |
| `setpass` | SetPass Calls Count | |
| `draw_calls` | Draw Calls Count | 6.6 has no "Batches" counter; it splits draws by path instead |
| `srp_batcher_draws`, `brg_draws` | SRP Batcher / BRG Draw Calls Count | BRG = the GPU Resident Drawer's draws |
| `triangles`, `vertices` | Triangles / Vertices Count | all passes |
| `shadow_casters` | Shadow Casters Count | |
| `visible_skinned` | Visible Skinned Meshes Count | |
| `render_textures_mb`, `device_video_memory_mb` | Render Textures Bytes, Video Memory Bytes | Video Memory Bytes is the **card's total** (16 GB on the RTX 5070 Ti), not what the game uses: VRAM in use comes from the Memory Profiler (§6) |
| `system_memory_mb`, `gc_reserved_mb` | System Used Memory, GC Reserved Memory | Memory category |
| `own_lights_in_view`, `own_lights_lit`, `own_lights_culled` | the scene's `ZoneLights` (not a Unity counter) | The zone's own lights whose reach touches the view, how many shine, how many the cap dropped (`lights.md`). Rows only for a scene that has a `ZoneLights`; the same run writes each view's lit-or-culled report to `<out>/lights/<label>_<tier>_<scene>_<point>.txt` |
| `pooled_lights_lit` | the scene's `EmissiveLightPool` | The effect pool's lit lights. The pool doesn't test the view yet, so it can read above 0 with no pooled light on screen: the pool's line is checked on `visible_pooled_lights` |
| `visible_lights`, `visible_own_lights`, `visible_pooled_lights`, `visible_other_lights` | `LightCounters`: URP's light list for the capture camera (not a Unity counter; P7) | Every realtime light URP's culling kept for the view besides the main light, then the same lights by owner: under the scene's `ZoneLights`, under its `EmissiveLightPool`, and the rest (a light placed by hand, the hero's own, a second directional light). Rows for every scene. The view's first recorded frame is also listed light by light in `<out>/lights/<label>_<tier>_<scene>_<point>_urp.txt` (owner, type, name, range, whether it casts), which names the lights behind a count that is over its line |
| `shadow_maps_asked` | the same | Atlas maps the lights in view ask for (a spot 1, a point 6), whatever the tier draws |
| `tiled_lights`, `marched_lights` | the same, from the scene's `LightGather` and the screen-space march (-1 where the scene has none) | PoE2's tiled point lights the gather kept (256 at most) and the lights the march shadowed this frame, every channel's |
| `shadowed_lights`, `shadow_maps`, `shadow_maps_dropped`, `shadow_atlas_scale` | the same, from URP's shadow pass and its atlas layout, which have no public readout and are read by reflection | Lights that cast a shadow in the frame, the sun's counted with the local ones (PoE2's four at most); maps drawn, the sun's among them; maps URP left out because they would not fit at a usable size; and the factor URP divided every map's resolution by to fit the atlas (1 = not shrunk). On a tier that draws no local shadow (Low) they read 0, 0, 0 and 1. If a URP update moves a member the reader uses, the player's log names it and these rows are left out, never written as zeroes; `LightCountersTests` fails first |

Not in release players: VRAM in use, Used Textures, the dynamic/static/instanced batching breakdown. VRAM
in use is measured two other ways (§6): a Memory Profiler snapshot of the development player, and Windows' own counter
for either player.

**GPU time per pass** is not exposed in a release player. Get it from a **development** build of the same scenes with
the Profiler's GPU module or RenderDoc / PIX / Nsight on one frame per capture point, and report it beside the release
totals, scaled the same way (B2). The URP pass names to read: the depth prepass, main-light shadowmap, additional
shadows, opaques, skybox, transparents, decals, the quarter-size buckets (`FrameOrder Downscaled (19, 20)`: the area's fog), SSR, post-processing (SSAO is on no tier; its marker, `SSAO`, should read nowhere).

## 3. Tools and what each is for

- **Profiler** (CPU timeline, Rendering module): which thread bounds the frame; `Gfx.WaitForPresentOnGfxThread` on the
  main thread means GPU-bound.
- **Frame Debugger**: why draws don't batch ("Hybrid Batch Group" = the drawer), SetPass, pass order, whether the depth
  prepass is shared (C9).
- **Render Graph Viewer**: which passes run and which are culled per camera.
- **Rendering Debugger**: overdraw, shadow cascades, lighting complexity.
- **Memory Profiler 1.2.0** (`com.unity.memoryprofiler`, pinned in `Packages/manifest.json`): a snapshot of everything
  a development player holds in memory. Its Summary tab's "Graphics (Estimated)" is the budget sheet's VRAM in use, and
  its Unity Objects tab the textures, render textures and meshes behind it (§6). Run it at each technical check, on
  every tier.
- **Profile Analyzer 1.4.2** (`com.unity.performance.profile-analyzer`, pinned): takes a range of Profiler frames
  and gives each marker's median, quartiles and count per thread, and compares two captures side by side. Use it when a
  CPU line moves (`cpu_main_ms`, `cpu_render_ms`, the juiced pack) to see which markers moved it (§6). It reads
  Profiler frames, so it works on the development player and the editor only; the budget numbers themselves stay the
  release player's CSV (P1).
- **RenderDoc / PIX / Nsight**: GPU ms per pass on one frame.
- **Project Auditor**: settings and code issues before each milestone.
- **The 200-monster stress test** (`Performance.Tests`): the CPU limit, Engineering §5.

## 4. Running it

```
ARPG > Profiling > Build Capture Player            (in the editor; ~10–30 min the first time, shader compiles)
pwsh -File Tools/perf/run_capture.ps1 -Tier Low -Label baseline       (on Windows)
pwsh -File Tools/perf/run_capture.ps1 -Tier High -Label baseline      (on Windows)
python Tools/perf/compare.py Tools/perf/out/*.csv --gpu-scale 5 > report.md
```

Where the captures run: performance budgets are measured on Windows (P1), so `run_capture.ps1` and
`make_clips.ps1` run there, in PowerShell 7 (`pwsh`), with the player on Windows. On Linux, build
the player (a Windows player builds on Linux: measured, 25.7
minutes) and read the CSVs with `compare.py`; the capture scripts never run there.

Without the open editor (in a worktree of its own, checked out with its LFS files), on Linux through a
Unity slot (`Docs/Project.md`, "Batch Unity on the desktop"): `python3 Tools/ci/unity_slots.py run -- <Unity> -batchmode
-quit -projectPath <worktree> -executeMethod Game.EditorTools.CapturePlayerBuild.Build -logFile <log>`. Measured 10 Nov
2026, on Windows: about 10 minutes for the worktree's first import and 14 for the build; the player lands in the worktree's own
`Builds/PerfCapture/`, which the scripts use. Afterwards `git restore Assets/Settings ProjectSettings Assets/Scenes`
and move the stray `.vsconfig` and `<folder>.slnx` out.

The same batch call builds the development player with `CapturePlayerBuild.BuildDevelopment` (measured 11 Nov 2026 in
a worktree that already had its `Library/`: under a minute).

To compare settings (a proposal), change the URP assets, rebuild the capture player, run with another label, then
`compare.py --baseline baseline --candidate proposed`. Put the URP assets back afterwards unless the change is meant to stay.

## 5. Clips

Motion checks (sparkle, crawl, the fade's ease and pop) can't be judged from stills, so the harness also records clips.
`-perf-clips <json>` reads a clip file (`Assets/Game/Diagnostics/ClipPlan.cs`; the showcase's is
`Tools/perf/clips_showcase.json`) instead of measuring: per clip, a scene, a subject (the player stand-in; empty moves only
the camera), a path of floor points with optional speed and hold per point (walk 3.9 m/s by default, the game's base move
speed; a dodge is a short leg at 10 m/s, **a stand-in: the game's dodge is a placeholder** unless a skill changes it), a length, decal batches to spin about their own centres (`spin`), and a light multiplier on the sun
and ambient (`light`). The camera holds the game pose on the subject's feet. Game time advances exactly 1/30 s a frame
(`Time.captureFramerate`), after a second at the first pose for the fade's ease to settle, and every frame is
saved as a JPEG into `<out>/clips/<tier>/<clip>/`.

**For the GI tests** (`Docs/Studio/tech/gi_tests_check_r1.md` T2 to T4), a clip can also take: `png` (PNG frames:
a JPEG's blocks sit on a dark gradient); `flash`, `flashFrame`, `flashFrames` (a scene object, by name at any depth, shown
only for those recorded frames and hidden through the settling second: a spell's flash at a known frame); `fixedCamera`
(the camera stays over the path's first point while the subject walks); `flatFloor` (the camera looks at the first
point's floor height all the way, so a camera-only pan over a wall's top does not jump onto it); and `offsetX`, `offsetY`
(the camera moved by that many pixels at the look-at's distance: a one-pixel shift). The effect pool comes out of a run with
`-perf-hide <its object>` (`EffectLights` in the light test's scenes). `Tools/perf/sparkle.py --ext png` reads PNG frames.
An example that uses them all: `Docs/Studio/tech/data/rc_proof_check_r1/` (`clips.json`, `scripts/rc_walk.py`).

`Tools/perf/make_clips.ps1` runs the player on Low and High, then encodes each clip into an MP4 (H.264, crf 26) and a
24-frame contact sheet in `Docs/Studio/tech/captures/clips/`. For an A/B, `-Suffix <name>` keeps a variant's frames
and files apart (`out/<name>/clips/`, `<clip>_<tier>_<name>.mp4`) and `-RubbleSteps` passes the march through; call the
script from PowerShell itself on Windows (`& Tools/perf/make_clips.ps1 -Tiers High,Low`), since `pwsh -File` hands
`-Tiers` over as one string. Judge single frames from the JPEGs (they stay in
`Tools/perf/out/`, git-ignored): compare consecutive frames of one spot for sparkle and crawl, and every frame of a fade's
start for a pop. Anyone who can't play video reads the frames the same way.

`Tools/perf/sparkle.py <frames folder> --frames A B --crop <name> X Y W H...` puts numbers on it: per crop, the top-1%
change between consecutive frames after sub-pixel alignment (the environment-art skill's measure), and thin bright lines (pixels at
least 35 brighter than their 7×7 median, outside clipped blobs such as a sun's disc) with how many of them flicker from
frame to frame. Always measure a crop of plain ground in the same frames beside it: that is the line a fix is held to.
A short clip file (`Tools/perf/clips_tr002.json`: the front-sun walk over the tile test's pool and the walk along the
grass strip's route) re-records one system's checks in a few minutes. A clip films through the scene's own camera,
so that camera must run what the game's does: post-processing on, SMAA ULTRA and PoE2's post chain
(`GameCameraPose.ApplyFrame`; `quality-tiers.md` Q9). `-perf-aa off` (`run_capture.ps1 -Aa off`) draws it without SMAA.
A capture player built from a fresh checkout skips the generated scenes it lacks (the Culverts greybox) with a warning.

**Look for drifts that grow with time.** A texture dragged by `flow * time` (or any position-dependent speed × time)
shears a little more every second wherever the speed varies; a still taken seconds after load hides it, a clip at 30+
seconds shows it (the water's sediment and foam, found and fixed this way: `water.md` §4). Use the two phase-reset
layers (`FlowMap.hlsl`) for anything dragged by a varying field; a uniform scroll (the mist) can't shear.

## 6. Memory snapshots and Profiler captures

Both use the development capture player (P5) and Unity's own packages, pinned in `Packages/manifest.json`:
**Memory Profiler 1.2.0** and **Profile Analyzer 1.4.2**. Neither has a public API (every type is internal), so the
two editor scripts reach them by reflection and take every number from the package: the Memory Profiler's file reader,
Summary builder and Unity Objects builder; the Profile Analyzer's pull from the Profiler, its analysis and its `.pdata`
writer. `EditorTools.Tests/ProfilingToolsTests` finds every member they use and fails when a pinned version changes,
so an update is re-read before the next profiling run, not during it.

**VRAM in use** (`budgets.md` §2's line; a technical check runs it on every tier, `technical-check.md` R2):

```
ARPG > Profiling > Build Capture Player (Development)
pwsh -File Tools/perf/run_capture.ps1 -Tier Low -Label vram -Scenes Showcase -Frames 60 -Memory -Hold 3     (on Windows; per scene, per tier)
ARPG > Profiling > Read Memory Snapshots      (batch: -executeMethod Game.EditorTools.MemorySnapshotReport.Run)
python Tools/perf/compare.py Tools/perf/out/snaps/memory.csv
```

- **One scene per run.** The snapshot is taken after the scene's last capture point, when every view has been drawn at
  the tier (point `all`), and for the proving ground at the end of the juiced pack while its monsters still stand
  (point `juiced`). One scene per process keeps each snapshot, and each video-memory peak, one scene's own.
- **What the reader writes.** `snaps/memory.csv`, in the harness CSV's columns, megabytes:

  | Metric | Where the Memory Profiler window shows it |
  |---|---|
  | `vram_mb` | Summary tab, "Graphics (Estimated)": the budget line (P6) |
  | `textures_mb` | Unity Objects tab, the Graphics column of every texture type except render textures: the line's "of which textures" |
  | `render_textures_gfx_mb`, `meshes_mb` | the same column for RenderTexture and Mesh |
  | `gfx_objects_mb` | the Unity Objects tab's Graphics total; the rest of `vram_mb` has no owner object |
  | `mem_total_mb`, `mem_native_mb`, `mem_managed_mb`, `mem_mapped_mb`, `mem_untracked_mb` | the Summary tab's total and its other categories |

  and `snaps/memory_types.csv` (every type that holds graphics memory, with its object count, largest first) and
  `snaps/memory_objects.csv` (each snapshot's 25 largest objects by name). A texture whose native size is about its
  graphics size keeps a CPU copy (Read/Write on): twice the memory for one texture.
- **By hand.** Copy a `.snap` into `<project>/MemoryCaptures/` (or Window > Analysis > Memory Profiler > Import) and
  open it: the Unity Objects tab lists each texture by name, which is where a block's fix starts.
- **The card's own count.** `run_capture.ps1` samples Windows' "GPU Process Memory" counter for the player (the
  figure Task Manager's GPU columns show; dedicated memory is what sits on the card) and appends a row to
  `out/gpu_memory.csv`. `last_dedicated_mb` is the last sample: with `-Hold 3` and one scene per run, that scene
  loaded and drawn. `peak_dedicated_mb` covers the whole run, the boot scene included: every player starts in the
  build's first scene, the proving ground, so a small scene's peak is the proving ground's, never its own. Read the
  last sample for a walked scene and the peak for the juiced pack. It works on the release player too (the same call
  without `-Memory`), so a release run's row is the check on P6.

**Profiler captures** (which markers moved a CPU line):

```
pwsh -File Tools/perf/run_capture.ps1 -Tier Low -Label before -Scenes ProvingGround -Profile      (on Windows)
ARPG > Profiling > Analyze Profiler Captures  (batch: -executeMethod Game.EditorTools.ProfileCaptureReport.Run)
```

- The player writes the Profiler's frames of each scene's first spread point (`p0`), or the first `-perf-frames` frames
  of the juiced pack, to `out/profiles/prof_<label>_<tier>_<scene>_<point>.raw`. The run's own CSV carries the
  Profiler's cost: never read budget numbers from it.
- The report loads each `.raw` into the Profiler, has the Profile Analyzer pull and analyse it, and writes a `.pdata`
  beside it and `profiles/markers.csv`: per capture, for the main and render threads, the 40 markers with the most
  self time over the capture, with the Analyzer's total, median, mean, min, max, quartiles and calls per frame.
- **To compare two runs:** Window > Analysis > Profile Analyzer > Compare, and load the two `.pdata` files; or put the
  two captures' rows of `markers.csv` side by side.
- The Analyzer keeps its working files in a `ProfileAnalyzer/` folder at the project's root (its own behaviour, in
  the window too). It isn't git-ignored: move it out before committing, like the `.vsconfig` a batch run leaves.
