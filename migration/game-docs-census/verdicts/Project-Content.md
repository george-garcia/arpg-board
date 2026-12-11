# Verdicts: Docs/Project.md and Docs/Content.md

Reviewed read-only against the board's copy of the game repo at GitHub's main (0606671e7, 10 Dec 2026). Evidence is
file:line in that tree unless said otherwise. A row may group several names that were all checked the same way; a
row's status is the status of every claim in it.

---

## 1. Docs/Project.md

- **Lines:** 513 (54,544 bytes, 88 commits, last changed 10 Dec 2026)
- **Usage:** 25 board sessions since 7 Dec touched it (the most-used page in this group); 26 files name it, among them
  AGENTS.md 2.13 ("Folder layout, tools, CI runners"), Engineering.md:5 and :377, and arena.yml.
- **Purpose:** the map of the repo (folders, assemblies, generated-asset layout, editor tools, rendering code, packages,
  libraries) plus the CI and runner runbook. Readers are sessions looking for where code lives or how CI runs.

### Checked statements (87 rows: 59 VERIFIED, 16 WRONG, 12 UNCHECKED)

| Statement (short) | Kind | Status | Evidence |
|---|---|---|---|
| "Engineering standards ... Docs/Engineering.md" | navigation | **VERIFIED** | Docs/Engineering.md exists; §9 Definition of done at line 366 |
| "Task workflow for each session: CLAUDE.md" | old-studio process / navigation | **WRONG** | CLAUDE.md is one line, `@AGENTS.md`, since e3c5edbfd (#1228, 6 Dec); the session rules it pointed at were removed |
| `Retired/<version>/` at the root; `Retired/story-v1/README.md` | file/path | **WRONG** | No `Retired/` in the tree; removed by e3c5edbfd (#1228) "Retired/story-v1 ... removed" |
| `Docs/Studio/research/` holds research notes, one folder per area | file/path | **VERIFIED** | 11 folders exist: engineering, environment-art, game-design, imagegen, level-design, lighting, producer, qa, studio, technical-art, vfx |
| Assets table: Core = pure C#, `Balance/`, `World/Terrain/` with `Greybox/` and `Pack/`, assembly `Game.Core` | file/class | **VERIFIED** | Folders exist; Game.Core.asmdef has noEngineReferences: true |
| "The old runtime tile generator (`World/Layout/` ...) left in D5b" | history | **VERIFIED** | No World/Layout in tree. History, and D5b is a rendering-stage id (Prose.md 2.7) |
| Assets table rows Data, Gameplay, Presentation, Bootstrap, Editor and their assembly names (5 rows) | file/class | **VERIFIED** | Game.Data/Gameplay/Presentation/Bootstrap/Editor .asmdef names match |
| Rows Content, Prefabs, Art, Plugins, ThirdParty, Audio/UI, Settings (7 rows) | file/path | **VERIFIED** | All exist; Plugins/K4os.Compression.LZ4 holds the DLL and LICENSE.txt; Settings/Input exists |
| Scenes row: Splash first, MainMenu second in the build; Act1, ProvingGround, Showcase; SkillTestRoom and GeneratedZone not in the build; the menu items | file/behaviour | **VERIFIED** | ProjectSettings/EditorBuildSettings.asset:9-21 (Splash, MainMenu, ProvingGround, Showcase, Act1); MenuItems in SceneBuilder.Splash.cs:20, .MainMenu.cs:24, .SkillTestRoom.cs:24, .GeneratedZone.cs:22, ThirdPartyNoticesBuild.cs:53; UI/ThirdPartyNotices.txt exists |
| Scenes row is complete | file/path | **WRONG** | Leaves out Assets/Scenes/Tech (15 scenes), Scenes/Light (LightTest_s0/_s1 and its own Game.LightTest.Editor assembly) and Scenes/Zones (CulvertsTestSlice_s0/_s1) |
| Microsoft.Unity.Analyzers 1.28.0, MIT, Default.ruleset | number/file | **VERIFIED** | Tools/README.md:285; Assets/Microsoft.Unity.Analyzers.dll and Assets/Default.ruleset exist |
| Tests row: 7 test assemblies (Core, Content, Architecture, EditorTools, Diagnostics, LevelDesign; PlayMode Performance) | file/class | **VERIFIED** | Exactly these 7 asmdefs under Assets/Tests |
| "Core <- Data <- Gameplay <- Presentation <- Bootstrap. Core never references Unity" | behaviour | **VERIFIED** | asmdef references follow that order; Game.Core.asmdef noEngineReferences: true, references none |
| Layout file `Editor/Assets/SceneBuilder.AssetLayout.cs` and its folders (Monsters, Environment {Kits,Dressing,Props,Swamp}, Items {Drops,Held,Parts}, World/Travel_*, Materials folders, PP_*) | file/path | **VERIFIED** | File exists; all named Prefabs/ and Art/Materials/ folders exist; Art/Rendering/PP_Game, PP_Showcase |
| `Prefabs/Environment/Pieces/Piece_*` | file/path | **UNCHECKED** | AssetLayout.cs:16,54 names the folder, but no Piece_ prefab is tracked; cannot tell if any are generated |
| "listed in `SceneBuilder.Kits`" / "`SceneBuilder.Kits`" | class | **WRONG** | No Kits class or file anywhere in Assets/Game/Editor |
| Build pipeline order in `SceneBuilder.Build.cs` (monster bodies -> content -> ... -> save) | behaviour | **UNCHECKED** | File exists; the step order was not read |
| Region files `SceneBuilder.RegionOne`, `DrainAndMoor`, `ChapelBranch`, `RegionTwo/Three/Four`, story v1 zone briefs | file/class | **WRONG** | None exist; retired by b8abbcf18 (#337, "Retire story v1's maps and assets") |
| `Content/`: BalanceReportTools, LootReportTools, Core `LootBalanceReport`, `Content/Reports/LootReport.asset` | class/file | **VERIFIED** | All found (BalanceReportTools.cs:36, LootReportTools.cs:24) |
| `Characters/`: `SceneBuilder.ActOneBodies`, `SceneBuilder.ThirdPartyBodies`, ARPG > Assets > Monster Preview | class/file | **VERIFIED** | Editor/Characters/SceneBuilder.ActOneBodies.cs, .ThirdPartyBodies.cs; MonsterPreview.cs:22 |
| ARPG > Assets > Kit Preview, the kit test room | behaviour | **WRONG** | No such menu item; removed in b8abbcf18 (#337) |
| `LevelDesign/`: LevelDesignGreybox, ZoneTerrainImport, ARPG > Level Design > Import Culverts Test Zone; ZoneLayoutImport gone | class/file | **VERIFIED** | ZoneTerrainImport.cs:36; ZoneLayoutImport absent |
| `VfxGraphs/`: VfxGraphBuilder, SharedShaderGraphs, SG_VfxIce, VfxGraphProbe, VFX_MeshDebris/MeshField/Sprites/SpritesAdditive, VfxSpriteLayer; menu VFX > Build Shared Graphs | class/file | **VERIFIED** | All found; SharedVfxGraphs.cs:39 |
| That assembly is named `Unity.VisualEffectGraph.EditorTests` | file | **VERIFIED** | Editor/VfxGraphs/Unity.VisualEffectGraph.EditorTests.asmdef |
| `Import/` ThirdPartyImport | class | **VERIFIED** | Editor/Import/ThirdPartyImport.cs |
| One pipeline asset, one renderer with depth priming Forced, one quality level `Default` | number/file | **VERIFIED** | PC_Renderer.asset:178 m_DepthPrimingMode: 2 (Forced); QualitySettings.asset:10 one level "Default" |
| Two bundles, PoE2 defaults and Low (George, D-798) | ruling | **VERIFIED** | DisplayBundles.cs:21 Names = { DefaultName, LowName }; D-798 in DECISIONS.md, not replaced |
| RenderOptions, FrameSwitches, RenderOptionsSetup (Tech Art > Apply Render Options), TextureMipGroups, settings saved in settings.json | class | **VERIFIED** | Classes found; RenderOptionsSetup.cs:154. settings.json key=value format UNREAD (counted here as the class part) |
| Box light on every bundle (George, D-677), BoxLightShadowFeature; pipeline assets' 24 m | ruling/number | **VERIFIED** | BoxLightShadowFeature found; PC_RPAsset.asset:57 m_ShadowDistance: 24; D-677 not replaced (its "Low, Medium and High" wording predates D-798's two bundles) |
| LOD cross-fade, static batching, terrain holes, mixed lighting off (approved 25 Oct 2026) | ruling | **UNCHECKED** | Settings not read; no D-number given |
| SettingsApplier; PlayModeRenderSettings restores the pipeline asset | class | **VERIFIED** | Both found; PlayModeRenderSettingsTests.cs exists |
| Light layers: RenderLayers, builder's SetLightLayers | class | **VERIFIED** | SceneBuilder.Lighting.cs, SceneBuilder.Build.cs |
| Water read: Game.Diagnostics.LevelDesign, ARPG_WATER_READ, WaterReadCapture.BatchPlan | class/file | **VERIFIED** | Game.Diagnostics.LevelDesign.asmdef defineConstraints "UNITY_EDITOR \|\| ARPG_WATER_READ"; WaterReadCapture.Play.cs |
| Profiling harness: Game.Diagnostics, ARPG_PERF_CAPTURE, run_capture.ps1, compare.py, make_clips.ps1, PerfViews, MemorySnapshotReport, ProfileCaptureReport, ProfilingToolsTests, both capture player menus | class/file | **VERIFIED** | Game.Diagnostics.asmdef "UNITY_EDITOR \|\| ARPG_PERF_CAPTURE"; all files found; CapturePlayerBuild.cs:63,67 |
| Layered ground: SG_GroundLayered, SurfaceShaderGraphs, M_Ground_Template, GroundPass, GroundPassWriter, ZoneFinish, GroundRulesJson, Scenes/Tech/GroundExample | class/file | **VERIFIED** | All found |
| Kit template: SG_KitLit, KitLit.hlsl, M_Kit_Stone/Metal/Wood, KitMaterials, SurfaceGlobals, RoofFadeSystem, OutlineTarget, KitExample and a plain twin | class/file | **VERIFIED** | All found; Scenes/Tech/KitExample and KitExample_Plain |
| Decals and water: GroundDecalManager, SG_DecalProjector, SG_ParallaxRubble, SG_NoiseMist, WaterFields, WaterSceneBake, _ArpgFrame, SurfaceFxExample | class/file | **VERIFIED** | All found |
| TextureImportRules; ShaderVariantPolice logs to Logs/ShaderVariants.txt | class | **VERIFIED** | ShaderVariantPolice.cs:35 LogPath |
| ShaderVariantPolice "fails over 512" | number | **WRONG** | ShaderVariantPolice.cs:29-32: warns over Budget = 32, fails over HardCap = 128 |
| DressingBuilder, DressingPlan, DressingTiers (no option thins dressing, D-798), TechShowcase_s0/_s1, Art/Zones/TechTest | class/file | **VERIFIED** | All found |
| Lights: LightsBlockReader, ArpgLight, ObjectLights, LightGather, PlayerLight, PoE2LightsExample | class/file | **VERIFIED** | All found; Editor/Rendering/PoE2LightsExampleScene.cs |
| Old light code (ZoneLights, ZoneLightRig, EmissiveLightPool, PooledLight, LightKindsExample) "is retiring" | pending to-do | **VERIFIED** | All still in the tree; a to-do, not a fact about the game |
| GI: GiFeature, Presentation/Rendering/Gi/, Art/Shaders/Gi/; earlier proof "gone" | class/history | **VERIFIED** | Folders and GiFeature found |
| Content is data; migrations in Editor/Content/ContentMigrations.cs | file/behaviour | **VERIFIED** | File exists; ContentTools.cs:57 Migrate Content |
| Package versions: Memory Profiler 1.2.0, Profile Analyzer 1.4.2, Code Coverage 1.3.0, Json.NET 3.2.2 (D-296) | number/ruling | **VERIFIED** | Packages/manifest.json:8-15; D-296 in DECISIONS.md, not replaced |
| StudioJson replaced JsonReader | class | **VERIFIED** | StudioJson used in Editor; no JsonReader left |
| Settings Manager 2.1.1; Editor Coroutines the built-in copy | number | **VERIFIED** | packages-lock.json:191 2.1.1; editorcoroutines source "builtin" |
| Visual Scripting and collab-proxy removed | file | **VERIFIED** | Neither in manifest or lock |
| "All four are Unity's own packages ... Unity Companion License" | licence | **UNCHECKED** | Package licence files not read |
| K4os.Compression.LZ4 1.3.8, SHA-256 2c921b60…d39760, MIT | number/file | **VERIFIED** | sha256sum of the DLL = 2c921b60…d39760; LICENSE.txt beside it. Version number not read from the DLL |
| MsvcSort ports MSVC STL sort; fixtures in Core.Tests/Terrain/Fixtures~/random/; "MSVC 14.51" | class/number | **VERIFIED** | MsvcSort found; fixtures msvc_vectors.cpp/.txt exist. 14.51 not checked |
| URP 17.6.0 embedded and patched; Tools/urp/embed_urp.py, UrpPatchTests, Tools/urp/README.md | number/file | **VERIFIED** | Packages/com.unity.render-pipelines.universal/package.json:4 "17.6.0"; files exist |
| GameRandom.cs is a PCG32 port, Apache 2.0 (D-588) | file/ruling | **VERIFIED** | GameRandom.cs:1-3 notice; D-588 not replaced |
| Test suites' descriptions (Content, Architecture, Diagnostics, EditorTools, LevelDesign) | behaviour | **UNCHECKED** | Assemblies exist; what each checks was not read test by test |
| Stress test: 200 monsters, 300 frames, CPU budget | number | **VERIFIED** | MonsterStressTest.cs:38 MonsterCount = 200, :43 MeasuredFrames = 300 |
| "1.48 ms before the architecture audit, 1.29 ms after (Oct 2026)" | history | **UNCHECKED** | A measurement on one machine; no record to check against |
| Unity slots: Tools/ci/unity_slots.py, ~/.cache/arpg/unity-slots, DESKTOP_GB 14, RUN_GB 8, (RAM - DESKTOP_GB) // RUN_GB, ARPG_UNITY_SLOTS, `status` | number/file | **VERIFIED** | unity_slots.py:39,44-45,74,82,187 |
| Who takes a slot: "the balance reports (`Tools/studio/reports.py`) ... give the batch back to the next look of the landing order" | file/process | **WRONG** | Tools/studio removed (#1228); the slot test now checks Tools/ci/make_balance_reports.sh (#1224); the landing order is gone. unity_slots.py:17 still has the stale name |
| "The Unity lock (`Tools/locks/unity_lock.py`)" | file | **WRONG** | Tools/locks removed by #1228 |
| Memory measurements of 3 Dec 2026 (7.65 GB, 9.5 of 29.7 GB, 4.4 GB) | history | **UNCHECKED** | Measurements; only the constants they produced are in the code |
| Runner service limits MemoryHigh=5G, MemoryMax=6G, MemorySwapMax=2G | number | **VERIFIED** | register_linux_runner.sh:117-119 |
| memory_fault.py annotation text, 20% over five minutes | number/behaviour | **VERIFIED** | memory_fault.py:28 SIGN, :29 THRASH_PERCENT = 20.0, avg300 |
| "The batch queue reads it ... (`batch.py` `MACHINE_SIGNS`): it runs the job again" | process | **WRONG** | batch.py removed with Tools/studio (#1228); memory_fault.py:14 still cites it |
| Self-hosted runners (George, D-188); core asks for `linux`, CORE_LABEL, CORE_ON_GITHUB | ruling/behaviour | **VERIFIED** | tests.yml core runs-on; D-188 not replaced |
| `Docs/CiSpeed.md` (cited 4 times), `Tools/ci/speed/` | file | **WRONG** | Both removed by 16e1c1963 (#1224, 6 Dec) |
| `Docs/Studio/production/linux-migration.md` §5 | file | **WRONG** | Removed by #1228 |
| "Two workflows: Tests ... and Batch (`batch.yml`) ... Neither runs on main ... A push to a task branch runs nothing" | behaviour | **WRONG** | There are three: tests.yml, unity.yml (was batch.yml, renamed in #1224) and arena.yml; tests.yml and unity.yml run on every pull request into main |
| core job contents (CoreTests.csproj, property tests, PoE2 readers, metas, pragmas) | behaviour | **VERIFIED** | tests.yml steps; "the studio's scripts and roster, the Unity lock" are no longer run (#1224), so that part is WRONG in passing |
| The batch queue (George, D-843; Tools/studio/batch.py, gascity/land.py every two minutes): "A pull request runs only core, and GitHub won't merge one" | ruling/process | **WRONG** | D-843 is listed as replaced by D-844, D-846; batch.py and land.py removed; commit #1224: "That queue is gone: pull requests are merged by hand, so both checks now report on the pull request itself" |
| **changes**: unity_skip.py allowlist, test_unity_skip.py | behaviour | **VERIFIED** | unity.yml changes job; unity_skip.py:31 ALLOWLIST. It still lists removed folders (Docs/Tasks/**, Tools/studio/**) |
| **suites**/**unity** "in Batch", on "the landing order's batch branches"; batch.py `SUITES_JOB` | behaviour/file | **WRONG** | They are in unity.yml and run on pull requests; SUITES_JOB exists nowhere |
| Two jobs side by side, artifact names, check name "All suites (Unity EditMode and PlayMode)", UNITY_CI | behaviour | **VERIFIED** | unity.yml suites matrix [EditMode, PlayMode], artifacts unity-test-results-<platform>, job unity |
| Hang watchdog at 15 minutes, -QuietMinutes/--quiet-minutes, 0 turns it off | number | **VERIFIED** | unity_watchdog.py:163 default 15.0; :12 |
| Job limit 1,440 minutes; LFS *.asset pull; Library/Bee cleared; `!Arena`; check_warnings.py logs | number/behaviour | **VERIFIED** | unity.yml timeout-minutes: 1440, "git lfs pull --include '*.asset'", Remove-Item Library/Bee, -Category '!Slow;!Arena' |
| Watchdog history (hangs of 90/306/362 min; 1.0 and 2.0 min quiet stretches; run 47195904454) | history | **UNCHECKED** | CI run history not available read-only |
| No com.unity.ai.inference (D-892); EngineFloatModePlayTests; FORCE_SENTIS_ANALYTICS gone | ruling/file | **VERIFIED** | Not in manifest or lock; EngineFloatModePlayTests.cs exists; no FORCE_SENTIS_ANALYTICS left; D-892 not replaced |
| **repeat** in unity.yml: inputs, `-Filter`, artifact `unity-repeat-<platform>-<run>`, never `Arena` | behaviour | **VERIFIED** | unity.yml repeat job |
| **arena**: arena.yml started only by `arena.py start --bead`, a `gh:run` gate, "the studio's gate sweep closes it" (D-882, D-828) | ruling/process | **WRONG** | arena.py and arena.yml still exist, but the gate sweep they rely on (Tools/studio/gascity/gates.py) was removed by #1228, and beads/Gas City are the retired studio's process |
| run_arena_pieces.py, QUIET_MINUTES 240, SweepKeys, SweepStore, SplitAndKeptRunsWriteTheReportOfARunInOneGo, SkillSweepArenaProfile, PresentationOffMovesNoReading | number/class | **VERIFIED** | run_arena_pieces.py:43; tests found in Performance.Tests |
| SweepStore in `%LOCALAPPDATA%/ARPG/skill-sweep` | file | **UNCHECKED** | String not found in Assets C#; the path may be built from parts |
| Arena timings (6.4 h, 177.5/275.1 min vs 317.8/455.9; 8 cores, 15.2 GB) | history | **UNCHECKED** | Run history; not checkable read-only |
| Linux runner set-up script, desktop-linux2, ~/actions-runner(-desktop-linux2), ~/.local/opt/powershell, .NET 8 via dotnet-install.sh | file/behaviour | **VERIFIED** | register_linux_runner.sh:8-42 |
| Unity 6000.6.5f1 | number | **VERIFIED** | ProjectSettings/ProjectVersion.txt |
| Batch-mode stress budget 10 ms (`MonsterStressTest.CiBudgetMs`) | number | **VERIFIED** | MonsterStressTest.cs:36 |
| Laptop/desktop hardware and timings (Ryzen 7 6800H vs 9800X3D, 5.9 vs 4.0 min, 1.48 vs 0.75 ms, 6.9 min import, 14 minutes queued) | history | **UNCHECKED** | Measurements of one day; no record in the repo |
| Windows runner set-up steps (labels ci/arena, --no-default-labels, run as George's user, PATH needs) | runbook | **UNCHECKED** | GitHub runner settings not readable from the repo |
| Parallel jobs don't collide: SaveFolder ARPG_SAVE_FOLDER | class | **VERIFIED** | Data/Saving/SaveFolder.cs |

About 190 separate names (files, classes, folders, menu items, constants) were checked behind those rows. A script
looked up every backticked path: 143 resolved to a tracked file and the rest were looked up one by one above. Every
class name was grepped across Assets/, Tools/ and .github/.

### Problems found

1. **The CI half of the page (lines 264–512) describes a system that was removed on 6 Dec.** Commit 16e1c1963 (#1224)
   renamed batch.yml to unity.yml, made both required checks run on every pull request, and deleted Docs/CiSpeed.md
   and Tools/ci/speed. Commit e3c5edbfd (#1228) deleted Tools/studio (batch.py, land.py, reports.py, the gate sweep)
   and Tools/locks. The page still describes the batch queue, the landing order, "a pull request runs only core",
   "Batch (batch.yml)", SUITES_JOB, MACHINE_SIGNS and the Unity lock, and it cites CiSpeed.md four times and
   linux-migration.md once. Its ruling D-843 is listed as replaced (by D-844 and D-846).
2. **Old-studio process throughout.** It covers beads (`arena.py start --bead`, `arena:full`), the `gh:run` gate
   and "the studio's gate sweep" (deleted, so the arena's start-and-wait mechanism is now broken), Gas City, "the
   feature reviewer", "the producer", "CLAUDE.md for task workflow", and `.claude/skills/arpg-*/references/*.md` cited
   about 12 times as the design homes. Those skills no longer load: #1228 removed their SKILL.md files.
3. **Stale code map.** The story-v1 region files (`SceneBuilder.RegionOne` … `RegionFour`), `SceneBuilder.Kits`,
   ARPG > Assets > Kit Preview and `Retired/story-v1` are all gone. The Scenes row leaves out Scenes/Tech,
   Scenes/Light (with its own assembly, Game.LightTest.Editor) and Scenes/Zones.
4. **One wrong number:** ShaderVariantPolice fails over 128 variants a pass (HardCap; it warns over 32), not 512.
5. **Statements that belong in another home (Docs/Prose.md §1):**
   - Rendering design restated: bundles, box light, GI, lights, water. The rendering design and ArtStandards own
     these, and the page already links to them.
   - George's rulings with D-numbers (D-798, D-677, D-296, D-588, D-188, D-843, D-892, D-830, D-882): they belong in
     Direction.md or rule records.
   - History and one-machine measurements: 1.48/1.29 ms, memory peaks, laptop vs desktop timings, hang durations,
     arena run times.
   - Pending to-dos: "the light code … is retiring", "until the water traces its own ray", "DBuffer is revisited on
     need".
   - Step-by-step runner set-up runbooks: they belong in Tools/README.md or Tools/ci, beside the scripts.
6. **Prose.md 2.7 violations.** The page is full of task ids (y4ys, n8rm, zh6t, wy5u, vkx9, m95j, x4yy, mww5, tt54,
   fvy0p, nzf6, ve6p, vx8e, n2fd, b5gd, yk2b, ar-jxmia, q6kdu, x9s5, kw5u, hxy4, ean7, vue9, m4xh, …), rendering-stage
   ids (D1b, D5, D5b) and decision numbers.
7. **Copied numbers** (Prose.md 2.2): 24 m, 200 monsters, 300 frames, 10 ms, DESKTOP_GB/RUN_GB, 15 and 240 minutes,
   package versions. Where they are right, they are copies of constants that live in code or the manifest.

What I could not check: run histories and timings (they need the GitHub Actions API or the machines), GitHub runner
labels, the build pipeline's step order, and package licence texts.

### Verdict: **SPLIT** (and rewrite each part)

The map of the repo is accurate, and AGENTS.md sends sessions to this page for it (it is the most-used page here):
the Assets table, the dependency rule, the generated-asset layout, the editor-tool map, packages and managed
libraries. That half is about 85% verified and should stay as Project.md. These changes are needed:

- Delete the region files, SceneBuilder.Kits, Kit Preview and Retired/.
- Add Scenes/Tech, Scenes/Light and Scenes/Zones.
- Fix 512 to 128.
- Replace the CLAUDE.md line.
- Cut the rendering paragraphs down to one line each, naming the folder and linking the design page, with no
  restated decisions or to-dos.
- Remove every task id, stage id and D-number, every measurement and history line, and the skill-reference citations.

The CI and runners half (lines 264–512) must be **thrown out and rewritten from the three workflows as they are now**:

- tests.yml, unity.yml and arena.yml, the slots and the watchdog: describe them from the files, no copied constants.
- Put the result beside the scripts (Tools/ci README or Tools/README.md), and have AGENTS.md 2.13 point there.
- The arena's bead/gate start no longer works without the deleted gate sweep. It is a defect to file as a task on the
  board, not a paragraph to keep.

---

## 2. Docs/Content.md

- **Lines:** 227 (28,462 bytes, 51 commits, last changed 7 Dec 2026)
- **Usage:** 3 board sessions since 7 Dec; 42 files name it (code comments, environments.json, AGENTS.md 2.3, Engineering.md:5).
- **Purpose:** how game content is laid out as data: the content folders, ids, and how to add and check content (items,
  gems, trees, monsters, areas, mechanics, NPCs, quests). Readers are sessions adding or changing content.

### Checked statements (51 rows: 41 VERIFIED, 2 WRONG, 8 UNCHECKED)

| Statement (short) | Kind | Status | Evidence |
|---|---|---|---|
| All content is ScriptableObject data under Assets/Game/Content; code never names a content file by path | behaviour | **UNCHECKED** | Folder verified; "never" not swept across all code |
| Folder table, 25 rows: folder, example file and id (ContentCatalog, Config, Gems/Skills, BasicAttacks, Supports, Trees, the six item folders, Uniques, Currency, AffixPools, Enemies, Bosses, Buffs/Definitions and /Templates, Packs/<Area>, Areas, Npcs, Zones, Quests, Animation, Audio, Testing, Reports) | file/id | **VERIFIED** | All 24 example assets exist where named; the 17 with an id carry exactly that `_id` (e.g. Skill_Cleave.asset:15 `_id: skill.cleave`); Packs sit in Packs/WaterloggedCulverts/ |
| Mechanics/: "None yet (D-768): the folder comes with the first"; Mechanics/Chances/ | file/ruling | **VERIFIED** | No Mechanics folder in Content; D-768 not replaced |
| Zones/<Name>/: `<Name>.terrain.bytes`, `ground_rules.json`, ZoneTerrain_WaterloggedCulvertsTest | file | **VERIFIED** | Zones/WaterloggedCulvertsTest/ holds all three |
| Environments/environments.json "No row yet"; EnvironmentTransitions' six rows; Corruption for PoE2's Abyss | number/file | **VERIFIED** | environments.json "environments": []; Core/World/Area/EnvironmentTransitions.cs:53-62 six rows incl. Corruption |
| Currency: the five orbs | number | **VERIFIED** | Items/Currency: Transmutation, Augmentation, Regal, Exalted, Chaos |
| Ids: lowercase kind-first; **Former Ids** redirect | format | **VERIFIED** | `_id` and `_formerIds` fields on every content asset checked |
| Uncut gems `gem.uncut_skill`, `gem.uncut_support`; Uncut Gem Drop Chance and weights; Gem Share Of Drops 0 | id/number | **VERIFIED** | GameCatalog.cs:96; GameRules.asset:127-131 (GemShareOfDrops: 0) |
| Loot Sweep 10,000 per item level; Content.Tests 1,000 per level | number | **VERIFIED** | ContentTools.cs:19,162; ContentValidationTests.cs:39 |
| Loot Sweep "about 45 s"; Balance Reports "about 20 s"; Skill Sweep "about 10 s" | number | **UNCHECKED** | Timings need the editor |
| Pacing: Content.Tests fails beyond two levels behind or ahead (a little more in the first four) | number | **UNCHECKED** | ContentValidationTests.cs names it; the bound was not located |
| Balance Reports: 10,000 seeded fights per row; EditorTools.Tests fails when stale | number/test | **VERIFIED** | FightSimulator.cs:443 DefaultTrials = 10000; BalanceReportSnapshotTests.cs TheCommittedBalanceReportIsCurrent |
| Balance reports' method in "the arpg-game-design skill's `reports.md`" | old-studio process | **WRONG** | Skills no longer load: their SKILL.md files were removed in #1228; only reference files remain |
| Loot Report, `Reports/LootReport.asset`, LootReportSettings | file/class | **VERIFIED** | Files and menu (LootReportTools.cs:24) found |
| DPS Bench: 1,000 seeded fights; `Testing/DpsBench.asset` | number | **VERIFIED** | DpsBench.asset:16 Trials: 1000 |
| Skill Sweep grid (1, 1) to (20, 6); supports at (10, 4) | number | **VERIFIED** | SkillSweepGrid.cs:8; SkillSweepResult.cs:19 |
| Test loadouts use only content that drops; DropOdds | behaviour | **VERIFIED** | DropOdds found in Content.Tests |
| Attribute requirement: PoE2 weights; Int 100 asks 0, 9, 14, 21, 28, 35 at gems 1–6 | formula/number | **VERIFIED** | SkillGems.cs:128-135 (PoB CalcTools.lua formula) with RequiredLevels {1,3,6,10,14,18}: worked out to 0, 9, 14, 21, 28, 35 |
| Sword gems Str/Dex 50/50, mace Str 100, bow Dex 100 | number | **VERIFIED** | Skill_RendingStrike.asset:504-505 50/50; Skill_PileDriver 100 Str; Skill_PowerShot 100 Dex. That Pile Driver is the mace gem was not checked |
| `Data/Gems.lua` reqStr/reqDex/reqInt | PoB source | **UNCHECKED** | Path of Building is not in this repo |
| Tree tiers open at gem levels 1, 3, 5 | number | **VERIFIED** | SkillTreeRules.cs:14 TierOpensAt = { 1, 3, 5 } |
| Tree node counts: SparkBolt 15; RendingStrike, PowerShot, PileDriver, LongDraw, HeatRay, SlagBlast, ArrowRain, CinderWall, Blight, StormSlash, RiftCut 11 each (12 trees) | number | **VERIFIED** | Node ids counted in each Tree_*.asset: 15 and 11 ×11 |
| Burst Arrow and Plunging Shot add the `Area` tag | behaviour | **VERIFIED** | Tree_PowerShot.asset:29,154 AddedTags: 16; Tags.cs:25 Area = 1<<4 |
| Behaviour keys `window_added`, `range_added`; SkillTreeBehaviours, ParameterBounds, SkillTreeBounds, SkillTreePaths, TagSet.Meets, ResolvedSkill.Multiplied, CharacterStats, DurationScale, AddedScale, BoltChainRange, BoltShare, DeathPayoff, BladeDelay, BladeTornMore, RainStrip, GroundBursts, DebuffTargets | class/field | **VERIFIED** | All found in Core and the tree assets |
| Heat Ray's Reference Attack is Cannon Shot; Meltdown deals 250% | number | **VERIFIED** | Skill_HeatRay.asset:583 points at Skill_CannonShot's guid; Tree_HeatRay.asset:149-150 hits 2.5 |
| Affix fields; AffixPoolTests against SPEC-008-affixes.csv | class/file | **VERIFIED** | Content.Tests/AffixPoolTests.cs; CSV exists |
| Currency Drop Chance, Over Level Penalty in GameRules; CurrencyContentTests | field | **VERIFIED** | GameRules.asset:145-146; test found |
| Unique Purpose required, Band Min/Max, Former Bases | behaviour | **UNCHECKED** | Fields not grepped |
| Movement Penalty at most 5% | number | **VERIFIED** | ItemDefinition.cs:38-39 [Range(0f, 0.05f)] |
| Arm cannon Maximum Heat 100; Cartridge Size unused but kept | number | **VERIFIED** | Item_Cannon_33.asset:35 MaximumHeat: 100; ItemDefinition.cs:41 CartridgeSize |
| Basic Attack (Chaos Bolt for wands), was Granted Skill (D-354) | ruling/field | **VERIFIED** | ItemDefinition.cs:55-56 [FormerlySerializedAs("GrantedSkill")]; every wand points at one Basic Attack; D-354 not replaced |
| Best Base Weight ×3 | number | **VERIFIED** | GameRules.asset:143 BestBaseWeight: 3 |
| Area fields, Packs (SPEC-052), Starting Area; Lower Catacombs a dead end | behaviour | **VERIFIED** | SPEC-052 file exists; Area_LowerCatacombs.asset:49 Exits: [] |
| Biome picks the kit (`SceneBuilder.Biomes`) | class | **VERIFIED** | Editor/Build/SceneBuilder.Biomes.cs |
| Mechanic Cap at most 32 | number | **VERIFIED** | MechanicRoll.cs:25 MaxCap = 32 |
| "there are none yet: task `c53a` brings the loot system's reward entry" | pending to-do | **UNCHECKED** | A task id (Prose.md 2.7); a plan, not a game fact |
| Pell's Sells Gems is off (D-329) | ruling/number | **VERIFIED** | Npc_Pell.asset:19 SellsGems: 0; D-329 not replaced |
| The orchard's grandmother stands by its entrance | content | **VERIFIED** | Npc_OrchardGrandmother.asset exists (where she stands not checked) |
| The Silt Road starts with the game | content | **VERIFIED** | Quest_TheSiltRoad is the only quest with StartsWithGame: 1 |
| Quest reward is a chosen gem (George, Oct 2026: a placeholder) | ruling | **UNCHECKED** | No D-number; reward code not read |
| The Reclaimer has Curse Count 0 and no Minion | number | **VERIFIED** | Reclaimer boss asset: CurseCount: 0, Minion: {fileID: 0} |
| Monster fields Swarm Size (Bloodsap Swarm), Rooted (Spore Bulb), Area Snare (Rootbound Husk), Dormant Wake Range | field | **VERIFIED** | EnemyDefinition.cs:365-385; Enemy_BloodsapSwarm SwarmSize: 3; Enemy_SporeBulb Rooted: 1; Enemy_RootboundHusk AreaSnare set; Enemy_Zombie DormantWakeRange: 5 |
| **Mend Share** every **Mend Cooldown** (the Orchard Harvester); **Has Hook** (the Chain Raider and the Chainwright) | field | **WRONG** | These fields were retired on 6 Dec by a24781f87 (#1231): the mend is now an `OursMend` skill (Enemy_OrchardHarvester), the hook an `OursHook` skill (Enemy_ChainRaider, Enemy_ScrapTyrant) |
| "A monster's hook throw or mend plays its body's first special-action clip" | behaviour | **UNCHECKED** | Likely stale after #1231 (they now play their skill's own animation, e.g. `ourshook`); not traced |
| Reed and Dune Spitters share one body, told apart by Tint | content | **VERIFIED** | Both Prefab guid c394ccc8…; different Tint |
| Black Reedbanks Dormant Chance 0.85 | number | **VERIFIED** | The Black Reedbanks area asset (Areas/*Reedbank*.asset:45) DormantChance: 0.85 |
| Way On Device "Great Valve", "Gate Mechanism"; Way On Opens "The water drains away" | content | **VERIFIED** | Area_WaterloggedCulverts.asset:49-50; Area_SealedGate.asset:53 |
| A worked device is saved from save version 12 | number | **VERIFIED** | CharacterSave.cs:30 ("12: whether each kept area copy's way-on device ... has been worked") |
| SceneBuilder.WayOn | class | **VERIFIED** | Editor/Build/SceneBuilder.WayOn.cs |
| Footstep sound `FootstepMetalJunk`, files `footstep_metal_junk_*.ogg`; ScatterFootstepTests | file/test | **VERIFIED** | Audio/footstep_metal_junk_0.ogg…; SoundBank.asset; EditorTools.Tests/ScatterFootstepTests.cs |
| Content menu items (Register All, Validate, Migrate, Loot Sweep, Act I Pacing, Balance Reports, Loot Report, DPS Bench Report, Skill Sweep Report, Refresh Sound Bank Clips) | file | **VERIFIED** | ContentTools.cs:30,57,130,162,215; BalanceReportTools.cs:36; LootReportTools.cs:24; DpsBenchTools.cs:27; SkillSweepTools.cs:38; SoundBankTools.cs:19 |

About 130 separate claims sit behind those rows: 24 example assets and 17 ids, 12 tree node counts, about 40 field,
class and test names, and every number in the page except the timings.

### Problems found

1. **Monster fields that no longer exist:** Mend Share, Mend Cooldown and Has Hook were retired on 6 Dec (a24781f87,
   #1231). The mend and the hooks are now monster skills of ours (`OursMend`, `OursHook`). The clip sentence about
   them is probably stale too.
2. **Old-studio process:** "the arpg-game-design skill's `reports.md`" is a skill that no longer loads.
   "task `c53a` brings the loot system's reward entry" is a pending to-do with a task id.
3. **Prose.md 2.7:** the page carries decision numbers D-354, D-329 and D-768, the task ids c53a and h5ds, and "D3's
   rebase" (a stage id). The rulings behind them (no item grants a skill; no one sells gems; mechanics not yet
   adopted) belong in Direction.md or rule records. This page should only point at them.
4. **Prose.md 2.2, numbers copied from data** (all correct today, but duplicates): Black Reedbanks 0.85, Best Base
   Weight ×3, Maximum Heat 100, the 5% movement cap, tiers 1/3/5, Meltdown 250%, the attribute ladder 0–35, the
   cap of 32, 10,000 and 1,000 sweep sizes, (1,1)–(20,6) and (10,4).
5. **Design content in a layout page:** lines 96–129 (the catalogue of every tree, its node counts and how each node
   works) restate the skill specs SPEC-025 to SPEC-051. It belongs there, or in SkillMaths.md.
6. **One new step is missing:** "run each report and commit it" can now be one call to
   Tools/ci/make_balance_reports.sh, which writes all four reports in one Unity slot (#1224).

What I could not check: the menu timings, the pacing bound's exact constant, the Unique fields, the quest reward code,
and whether code anywhere names a content file by path.

### Verdict: **REWRITE** (keep its purpose)

The page is mostly true (41 of 51 rows verified, and every folder, example file, id and
checked number matches the data). It has a clear single purpose that AGENTS.md 2.3 points at. These changes are
needed:

- Fix the monster paragraph: drop Mend Share, Mend Cooldown and Has Hook, and say mends and hooks are monster skills.
- Drop the skill reference and the c53a to-do.
- Replace the D-numbers, task ids and "D3" with plain words, or with links to Direction.md and rule records.
- Replace copied numbers with the asset or field that holds them.
- Move the tree catalogue (lines 96–129) into the skill specs.
- Mention make_balance_reports.sh.
