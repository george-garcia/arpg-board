# Verdict: Docs/Engineering.md

- **Page:** `Docs/Engineering.md` at game-main 0606671e7 (10 Dec 2026), 464 lines, 50,413 bytes, 100 commits, last changed 2026-12-10.
- **Usage:** 19 board sessions since 7 Dec touched it; 198 files name it (one of the most pointed-at pages in the repo). Board rule
  r-9dfb ("Docs/Engineering.md is binding on all of it") points at it, and Prose.md 1.6 makes it the one home for "how code,
  data and saves are built".
- **Purpose (one line):** the engineering rules for the game's code: layers, singletons, ticking, content data, saves,
  randomness, performance, code style, files, tests, definition of done, and the visual-effects engine rules. Read by every
  engineering session, and by its CI and code comments (e.g. `check_warnings.py`, `PropertyTests.csproj` and
  `ArchitectureTests.cs` cite its sections).
- **How checked:** every backticked file, class, member, path and number was looked up in `Assets/`, `Tools/`, `.github/`,
  `.editorconfig`, `.gitattributes` and the PoE2 rendering reading (§17). 145 statements are in the table below. Every one of
  the 61 test classes the page names in backticks was found as a declaration. Where a long sentence in §8 has many numbers,
  the 25 numeric claims I could reach were each checked against the test source.

**Counts: VERIFIED 119 / WRONG 11 / UNCHECKED 15.**

## Statements checked

| Statement (short) | Kind | Status | Evidence |
|---|---|---|---|
| §1 Layers Core<-Data<-Gameplay<-Presentation<-Bootstrap, one assembly each | fact | VERIFIED | asmdefs: Game.Core refs none; Game.Data->Core; Game.Gameplay->Core,Data; Game.Presentation->Core,Data,Gameplay; Game.Bootstrap->all four |
| §1 Game.Editor editor-only, may reference everything, never referenced by game | fact | VERIFIED | Game.Editor.asmdef includePlatforms Editor, refs all five; no runtime asmdef references it (only editor/test asmdefs) |
| §1 layer list is the whole set of game assemblies | fact (implied) | WRONG | also Game.Diagnostics (refs Core..Presentation), Game.Diagnostics.LevelDesign, Game.LightTest.Editor (Assets/Scenes/Light/Editor) — not named |
| §1 Core is `noEngineReferences: true` | fact | VERIFIED | Assets/Game/Core/Game.Core.asmdef |
| §1 Data bakes ContentCatalog -> GameCatalog | fact | VERIFIED | Data/Definitions/ContentCatalog.cs; Core/Progression/GameCatalog.cs; GameBootstrap.cs:141 `_content.Bake()` |
| §1 Gameplay never draws UI or plays sounds | rule/fact | VERIFIED (partly) | no AudioSource/UnityEngine.UI/OnGUI in Assets/Game/Gameplay; but Gameplay/Combat/ProjectileSystem.cs:161-483 drives CPU ParticleSystem sparks (a visual in Gameplay) |
| §1 Gameplay never calls into Presentation | rule | VERIFIED | Game.Gameplay.asmdef does not reference Game.Presentation; ArchitectureTests.LayersOnlyUseTheLayersBeforeThem (line 270) |
| §1 Removing Presentation leaves a game that plays (headless) | claim | UNCHECKED | no test or build without Presentation found; would need a headless run |
| §1 No Find*/Camera.main/static Instance; exceptions AreaGenerator, light setup, bootstrap | rule | VERIFIED | ArchitectureTests.NothingLooksUpOtherObjects (line 314) with allow-list |
| §1 SessionCarrier found once by the game bootstrap | fact | VERIFIED | GameBootstrap.cs:301 FindAnyObjectByType<SessionCarrier>(); Bootstrap/SessionCarrier.cs |
| §1 SPEC-009 §6.5: flask charges never saved | pointer | VERIFIED | Docs/Specs/itemization/SPEC-009-flasks-belts.md:24 "not saved (full on load)" |
| §1 ICameraFacing hands camera to many-instance things | fact | VERIFIED | Presentation/Camera/ICameraFacing.cs |
| §1 Every actor carries its Combat with combat, ailment, ability, monster settings | fact | VERIFIED (incomplete) | GameBootstrap.cs:146 new Combat(..., _rules.Combat, Ailments, Abilities, Monsters, Heat, MonsterBuffs): also heat and monster buffs |
| §1 Area owns its Flooding | fact | VERIFIED | Gameplay/World/Flooding.cs |
| §1 HitResolver.Resolve(rules, …) | fact | VERIFIED | Core/Combat/HitResolver.cs:165 Resolve(CombatSettings rules, …) |
| §1 No static state that changes | rule | VERIFIED | ArchitectureTests.NoStaticStateChangesAtRuntime (line 418) |
| §1 TickScheduler / ITickable / ILateTickable / TickGroup | fact | VERIFIED | Gameplay/AI/TickScheduler.cs, ITickable.cs, ILateTickable.cs, TickGroup.cs |
| §1 Per-instance Update forbidden for many-copy objects | rule | VERIFIED | ArchitectureTests.ManyCopyObjectsTickThroughTheScheduler (line 291) |
| §1 Architecture.Tests checks layers, per-frame updates, lookups, unseeded randomness, asset loading, LINQ, static state, per-frame allocations/lookups, objects outside pools | fact | VERIFIED | ArchitectureTests.cs tests at lines 270, 291, 314, 333, 381, 405, 418, 444, 472 |
| §1 Allow-list entry that no longer breaks the rule fails | fact | VERIFIED | ArchitectureTests.cs:679-683 |
| §1 Known exceptions tracked as tech-debt tasks (beads) | old process | WRONG | beads are a retired tool; tasks live on the board (Prose.md 1.8); Prose 2.7 forbids retired-tool ids |
| §2 Content is ScriptableObject data under Assets/Game/Content, a folder per kind | fact | VERIFIED | Assets/Game/Content/{Areas,Gems,Items,Monsters,Config,…} |
| §2 Stable id e.g. `skill.cleave` | fact | VERIFIED | Content/Gems/Skills/Skill_Cleave.asset contains skill.cleave |
| §2 Former Ids keep an old id | fact | VERIFIED | Data/Definitions/GameDataAsset.cs:20-23 _formerIds/FormerIds |
| §2 Tuning in content or GameRules | fact | VERIFIED | Data/Definitions/GameRules.cs; Content/Config/GameRules.asset |
| §2 `LootRules.MaxAffixes` is a constant | fact | VERIFIED | Core/Items/LootRules.cs:26 MaxAffixes = 6 |
| §2 Migrations in Editor/Content/ContentMigrations.cs, bump ContentCatalog.CurrentSchema | fact | VERIFIED | Editor/Content/ContentMigrations.cs (+40 *Migration.cs beside it); ContentCatalog.cs:116 CurrentSchema = 95 |
| §2 Menu ARPG > Content > Register All Content In Catalog / Validate | fact | VERIFIED | Editor/Content/ContentTools.cs:30, :130 |
| §2 No magic numbers in gameplay code | rule | UNCHECKED | no machine check found; would need a code audit |
| §3 Saves versioned (SaveData.Version) | fact | VERIFIED | Core/Saving/CharacterSave.cs:11 SaveData, :66 CurrentVersion = 22, :68 Version |
| §3 Old saves need not load until first public build (George, 27 Oct 2026) | George ruling | UNCHECKED | no D-number given; board rule r-7hfz is close ("his saves need no recovering") but not the same statement |
| §3 Older/unknown version loads or is refused cleanly | rule | UNCHECKED | load path exists (CharacterSave.FromSave with loadProblems, GameBootstrap.cs:160-161); refusal of unknown versions not traced |
| §3 SaveFolder.Root = persistentDataPath, or a test-set folder in editor | fact | VERIFIED | Data/Saving/SaveFolder.cs:18-27 (env ARPG_SAVE_FOLDER, #if UNITY_EDITOR) |
| §3 characters/<name>.json, roster.json, characters/deleted, via Data/Saving/CharacterRoster | fact | VERIFIED | CharacterRoster.cs:20 roster.json, :43 "characters", :102 "deleted"; MainMenuBootstrap.cs uses it |
| §3 Legacy character.json becomes first character named Exile | fact | VERIFIED | CharacterRoster.cs:19 LegacyFile; Core/Saving/CharacterNames.cs:17 LegacyName = "Exile" |
| §3 GameSettings as PoE2 [DISPLAY] lines, settings version 5 (D-798) | fact + decision | VERIFIED | GameSettings.cs:17-20 CurrentVersion = 5, comment cites D-798; DisplayRules.cs |
| §3 settings.json via Data/Saving/SettingsStore | fact | VERIFIED | SettingsStore.cs:16 fileName = "settings.json" |
| §3 SettingsRules.Clean makes anything read back safe | fact | VERIFIED | Core/Settings/SettingsRules.cs:22-37 |
| §4 Gameplay randomness through GameRandom; no UnityEngine.Random/System.Random in Core/Gameplay | rule | VERIFIED | ArchitectureTests.GameplayRandomnessIsSeeded (line 333) |
| §4 Terrain generator exception (zone-generation-design.md §4) | pointer | VERIFIED | Docs/Reference/PoE2/zone-generation-design.md:209 "## 4. The random streams and the draw order" |
| §4 `Game.Core.Mt19937` | fact | VERIFIED | Core/World/Ground/Mt19937.cs namespace Game.Core |
| §4 `Game.Core.World.Terrain.TerrainStream` | fact | VERIFIED | Core/World/Terrain/Random/TerrainStream.cs:13 |
| §4 LcgStream, MsvcSort | fact | VERIFIED | Core/World/Terrain/Random/LcgStream.cs, MsvcSort.cs |
| §4 Gameplay/Combat/QueryOrder sorts nearest first, then by position | fact | VERIFIED | Gameplay/Combat/QueryOrder.cs:7-40 |
| §4 GameRandom is PCG32, 64-bit state and stream (D-588) | fact + decision | VERIFIED | Core/GameRandom.cs:1-33; D-588 (14 Nov 2026), not replaced |
| §4 RandomStreams.Seed/For 64-bit; For gives each stream its own sequence | fact | VERIFIED | Core/RandomStreams.cs:15, :25 new GameRandom(Seed(seed,stream), stream) |
| §4 NextULong; NextDouble 53 bits; NextFloat 24 bits | fact | VERIFIED | GameRandom.cs:50, :62 (>>8, /2^24), :69 (/2^53) |
| §4 Range draws without modulo bias (rejection) | fact | VERIFIED | GameRandom.cs:76-86 (int Range); float Range is a plain scale |
| §4 Session seed from OS entropy (GameBootstrap.NewSessionSeed) | fact | VERIFIED | GameBootstrap.cs:324-329 RandomNumberGenerator |
| §4 combat 0x1012, spawner 0x1013, flasks 0x1014 | fact | VERIFIED | GameBootstrap.cs:127 |
| §4 loot's 0x100D–0x1011 and crafting's 0x100F | fact | WRONG (misleading) | loot owns 0x100D, 0x100E, 0x1010, 0x1011 (Core/Items/KillScatter.cs:15-18); 0x100F is crafting (PlayerProgression.cs:78), inside the "loot" range |
| §4 MechanicRoll.FirstStream 0x4D52_0000_0000_0000 OR StableSeed in the low 32 bits | fact | VERIFIED | Core/Mechanics/MechanicRoll.cs:19, :29 |
| §4 AreaRules.StableSeed | fact | VERIFIED | Core/World/AreaRules.cs:220 (FNV-1a) |
| §4 Docs/AreaMechanics.md §4 step 2 | pointer | VERIFIED | Docs/AreaMechanics.md:227 names §4 step 2 as the roll formula |
| §4 LootGenerator.Regenerate remakes an item | fact | VERIFIED | Core/Items/LootGenerator.cs:220 |
| §4 LootSystem.RandomStream / DiscardStream / CurrencyStream / UncutGemStream | fact | VERIFIED | Gameplay/Loot/LootSystem.cs:34, 52, 40, 46 |
| §4 Core's KillScatter, called by the loot system's kill handler | fact | VERIFIED | LootSystem.cs:109 new KillScatter, :139 KillScatter.Discard; Core/Items/KillScatter.cs:60 |
| §4 LootStreamPlayTests, KillLootContentTests | fact | VERIFIED | Performance.Tests/LootStreamPlayTests.cs; Content.Tests/KillLootContentTests.cs |
| §4 PlayerProgression.CraftingStream; Crafting.Replay | fact | VERIFIED | PlayerProgression.cs:78 (0x100F); Core/Items/Crafting.cs:65 |
| §4 IItemIdSource: random ids + clock in game, counter + fixed time in tests | fact | VERIFIED | GuidItemIds.cs, CountingItemIds.cs; GameBootstrap.cs:158-160 GuidItemIds + DateTime.UtcNow |
| §4 Physics query order note (task bca4) | fact + history | VERIFIED | QueryOrder.cs comment; task id is a retired-id breach of Prose 2.7 |
| §4 Spec cites SPEC-006 §6.6, SPEC-011 Q5.4, SPEC-015 §6.4, SPEC-018 §4.3, FR-1-03/04, SPEC-015-BUG-01 | pointers | UNCHECKED | spec files exist (Docs/Specs/itemization/); the section numbers inside were not each opened |
| §5 Each pool lives with its system: EnemySpawner, ProjectileSystem, GroundLoot, TelegraphView, DamageNumbers, GlacialBloomVfx | fact | VERIFIED | all six types exist and mention pools (EnemySpawner.cs 28 hits, GlacialBloomVfx 15, TelegraphView 15, ProjectileSystem 9, GroundLoot 1, DamageNumbers 1) |
| §5 SkillVfx, HazardVfx long-lived particle layers | fact | VERIFIED | Presentation/Feedback/SkillVfx.cs, HazardVfx.cs (both CPU ParticleSystem; see §10 row) |
| §5 Only pools/level builds may Instantiate (Architecture.Tests) | fact | VERIFIED | ArchitectureTests.ObjectsAreMadeOnlyByPoolsAndLevelBuilds (line 472) |
| §5 Renderers and shaders rules (D-899) | George ruling | VERIFIED (source) | D-899 (6 Dec 2026), not replaced; compliance of shaders not checked |
| §5 technical art's constraints.md C1-C4, C9-C11, budgets.md B1 | pointer | VERIFIED (exists) | .claude/skills/arpg-technical-art/references/constraints.md, budgets.md — skills of the retired studio |
| §5 ShadowCaster exception for roof fade (D-784) | decision | VERIFIED (source) | D-784 (22 Nov 2026), not replaced |
| §5 D-798's two bundles in place of tiers | decision | VERIFIED (source) | D-798 (1) "Two bundles" |
| §5 No allocations/LINQ in per-frame paths; cache GetComponent | rule | VERIFIED | ArchitectureTests.NoLinqInGameCode (405), PerFrameCodeDoesNotAllocateOrLookUpComponents (444) |
| §5 200-monster stress test in Performance.Tests (PlayMode) | fact | VERIFIED | Performance.Tests/MonsterStressTest.cs:16, :38 MonsterCount = 200 |
| §5 Fails over 4 ms in editor, 10 ms in batch mode | fact | VERIFIED | MonsterStressTest.cs:30 SimulationBudgetMs = 4.0, :36 CiBudgetMs = 10.0, :166 isBatchMode |
| §5 GitHub runner ~5x slower; CI moved to George's machine 29 Oct 2026, D-188 | history + decision | VERIFIED (history) | MonsterStressTest.cs:33 (6.6 vs 1.3 ms); D-188 (29 Oct) not replaced. History, not a rule |
| §6 InventoryPanel.Gems.cs as a partial example | fact | VERIFIED | Presentation/UI/InventoryPanel.Gems.cs |
| §6 Classes sealed unless designed for inheritance | rule | VERIFIED | 0 `public class`/`public partial class` without sealed/static/abstract in Assets/Game |
| §6 No TODO comments | rule | VERIFIED | 0 `// TODO` in Assets/Game |
| §6 Open work goes in a task (`producer.py new`) | old process | WRONG | no producer.py in the repo; tasks are board records (Prose.md 1.8) |
| §6 Every public member has a designer-readable /// <summary> | rule | UNCHECKED | no machine check found; not audited |
| §6 .editorconfig: 4 spaces, braces on own line | fact | VERIFIED | .editorconfig:9-12 indent_size = 4, csharp_new_line_before_open_brace = all |
| §7 No Misc/Utils/Helpers code folders | rule | VERIFIED (code) | none under code folders; Assets/Game/Art/Materials/Misc/ exists (art, not code) |
| §7 Generated prefabs/materials only through SceneBuilder.AssetLayout; M_*, PP_* | fact | VERIFIED | Editor/Assets/SceneBuilder.AssetLayout.cs:26, :80; all 300 Art/Materials/*.mat start M_; 4 PP_*.asset |
| §7 Never hand-edit .unity/.prefab/.asset with Editor open, never invent GUIDs (George, 9 Nov 2026) | George ruling | UNCHECKED | no D-number; Tools/ci/check_metas.py exists for metas, the rest is not machine-checkable |
| §7 Effect assets in Art/VFX/<Effect>/, Art/Shaders/; generators Tools/vfx/, Editor/VfxGraphs/ (George, 23 Oct 2026) | fact + ruling | VERIFIED (paths) | Tools/vfx/*.py, Assets/Game/Editor/VfxGraphs/; ruling has no D-number |
| §7 Builds deterministic: rebuild leaves git clean | rule | UNCHECKED | needs a rebuild in Unity |
| §7 Tools under Tools/<pipeline>/ with a line in Tools/README.md | fact | VERIFIED (exists) | Tools/README.md; per-tool lines not each checked |
| §7 Large binaries in Git LFS (.gitattributes) | fact | VERIFIED | .gitattributes png/jpg/fbx/wav/… filter=lfs |
| §7 _to_delete/ is git-ignored | fact | VERIFIED | .gitignore:61 |
| §8 Core.Tests, Content.Tests, Architecture.Tests, Performance.Tests exist | fact | VERIFIED | Assets/Tests/*/Game.*.Tests.asmdef |
| §8 Performance.Tests is PlayMode and the only tests that load a scene | fact | VERIFIED | only Game.Performance.Tests has no Editor-only platform; no OpenScene/NewScene/LoadScene outside Performance.Tests |
| §8 the long list of named test classes (61 in backticks) | fact | VERIFIED | all 61 named test classes found as declarations (e.g. Performance.Tests/HeatPlayTests.cs, SkillSweepArenaRun.cs, Core.Tests/ShoveTests.cs); the EditorTools, Diagnostics and LevelDesign test assemblies are not described |
| §8 PlayCameraPlayTests: 16.10 m above, 14.65 m behind | fact | VERIFIED | PlayCameraPlayTests.cs:52-53 |
| §8 KnockbackDistancePlayTests: 30/60/144 fps, 2.2 and 4.4 m | fact | VERIFIED | KnockbackDistancePlayTests.cs:214, :230-236 |
| §8 HandReachPlayTests: reach 1.3 m and 2 m | fact | VERIFIED | HandReachPlayTests.cs:29 |
| §8 AreaCrowdPlayTests: crowd of seventy, counts past twelve | fact | VERIFIED | AreaCrowdPlayTests.cs:32 Crowd = 70; :340, :352 |
| §8 DropHeightPlayTests: slab 2 m, no ground within 1.5 m | fact | VERIFIED | DropHeightPlayTests.cs:30 SlabTop = 2f; LootSystem.cs:55 SnapDistance = 1.5f |
| §8 HeldUsePlayTests at 20, 60, 240 fps | fact | VERIFIED | HeldUsePlayTests.cs:295-301 |
| §8 SkillTreeBehaviour: Spark Bolt fixed at 11, sword 15; PowerShot bow 15 | fact | VERIFIED | SkillTreeBehaviourPlayTests.cs:21, :231; PowerShotTreePlayTests.cs:134 |
| §8 StormSlash/RiftCut sword 10; Rift Cut 100% more, limit ten; StormSlashTree sword 100, six bolts | fact | VERIFIED | StormSlashPlayTests.cs:29; RiftCutPlayTests.cs:316, :420; StormSlashTreePlayTests.cs:19, :411 |
| §8 Cinder Wall limit of three; ArrowRainWalk 70% less; crack 6 m by 1 m; Rending Strike 30% less | fact | VERIFIED | CinderWallPlayTests.cs:274; ArrowRainWalkPlayTests.cs:132; HeldTreePlayTests.Looks.cs:97-113; AttackRebasePlayTests.cs:196 |
| §8 Tooltip probe: Stoked Wall 2.88 s, Ring of Fire 85%, Concentrated Rot 3 s | fact | VERIFIED | Content.Tests/SkillTreeTooltipContentTests.cs:69, :71, :102 |
| §8 ScatterFootstep AudioTypes FootstepMetalJunk, FootstepWoodenPlank | fact | VERIFIED | ScatterFootstepPlayTests.cs:19 |
| §8 Arena category runs only on demand; run_unity_tests.ps1 leaves Arena out | fact | VERIFIED | run_unity_tests.ps1:29 default "!Arena"; SkillSweepArenaRun.cs:22 Category = "Arena"; arena.yml |
| §8 SkillSweepArenaProfile carries Arena and ArenaProfile; arena job asks 'Arena;!ArenaProfile' | fact | VERIFIED | SkillSweepArenaProfile.cs:27, :47; arena.yml:105-107 |
| §8 SweepKeys; Tools/ci/run_arena_pieces.py | fact | VERIFIED | Performance.Tests/SweepKeys.cs; Tools/ci/run_arena_pieces.py |
| §8 Tests that play with saves move them to a temp folder (SaveFolder) | fact | VERIFIED | SaveFolder.cs:7-15; conflicts with board rule r-yq66 ("backs the save up first and restores it") |
| §8 ignoreFailingMessages in a set-up is refused (ArchitectureTests.NoSetUpIgnoresFailingMessages) | fact | VERIFIED | ArchitectureTests.cs:202 |
| §8 dotnet test Tools/ci/CoreTests.csproj and PropertyTests.csproj | fact | VERIFIED | both files exist; tests.yml core job |
| §8 DeterminismTests pins GameRandom streams, area layouts, mechanic roll, pacing, simulated fights | fact | VERIFIED | Core.Tests/DeterminismTests.cs:40, 314, 574, 399, 429 |
| §8 string.GetHashCode banned in game code and tests | fact | VERIFIED | ArchitectureTests.NothingHashesStringsByTheRuntime (353), RuntimeUses().Concat(TestUses()) |
| §8 Zone generator and ground draw one Mt19937 (D-749); GroundCorners.Write resumes from TerrainResult.StreamEnd | fact + decision | WRONG | GroundCorners.cs:130-148: Write(…, int seed) takes a generated zone's corners from the generator's own pass-35 pick (TerrainResult.CornerMaterials) and never picks again; it does not resume StreamEnd (StreamEnd is set in TerrainGenerator.cs:142 and only dumped). D-749 itself not replaced |
| §8 ground.md §9 (arpg-technical-art skill) | pointer | VERIFIED (exists) | .claude/skills/arpg-technical-art/references/ground.md |
| §8 MechanicFeatureRows enter the passes | fact | VERIFIED (exists) | Core/Mechanics/MechanicFeatureRows.cs; effect on passes not traced |
| §8 Property tests with CsCheck in Tools/ci/PropertyTests; CsCheck_Seed replays | fact | VERIFIED | PropertyTests.csproj:24 CsCheck 4.9.1; CoreProperties.cs:13 |
| §8 Golden files Core.Tests/Golden/ from Tools/pob-oracle/ (Docker, refuses PoE1) | fact | VERIFIED | Golden/pob_golden_v0.23.1.json; pob-oracle/README.md:5-22 (Docker, PoE1 canary) |
| §8 Four balance pages are never committed by a PR (CI refuses); batch queue makes them via Tools/studio/reports.py; EditorTools.Tests fails a stale page only on batches | fact + process | WRONG | Tools/studio/reports.py does not exist; Tools/ci/make_balance_reports.sh:1-4 and BalanceReportSnapshotTests.cs CommittedReport ("regenerates the pages and commits them with it … a stale page fails here") say the opposite; no CI step refuses Docs/Balance changes in tests.yml/unity.yml |
| §8 SkillSweep_Arena.md / _Trees.md regenerated on demand only | fact | VERIFIED | arena.yml:13-15, :119-120 |
| §8 Randomness tests at α = 10⁻⁶ (Statistics, RandomnessTests, DropOdds) | fact | VERIFIED | Core/Balance/Statistics.cs:61 TestAlpha = 1e-6; Core.Tests/RandomnessTests.cs; Core/Items/DropOdds.cs |
| §8 CI random order with -randomOrderSeed = the run number | fact | WRONG (detail) | unity.yml:115 Seed = run_number*100 + run_attempt; run_unity_tests.ps1:105 passes -randomOrderSeed |
| §8 Results read from XML/TRX by Tools/ci/check_results.py | fact | VERIFIED | unity.yml:118, tests.yml:61 |
| §8 Slow tests today: balance snapshot, loot report, the arena's two report tests and two stopping-reading tests | fact | WRONG (incomplete) | 8 [Category("Slow")]: BalanceReportSnapshotTests:20, LootReportTests:26, SkillSweepArenaPlayTests:486/518/585/620, and SkillSweepTreePlayTests:55/545 (not mentioned) |
| §8 PRs skip Slow on CI; on-demand run runs everything but Arena | fact | VERIFIED | unity.yml:115 category "!Slow;!Arena" vs "!Arena" on workflow_dispatch |
| §8 Skill × support matrix added when skills-and-gems is built | pending to-do | UNCHECKED | a future promise, not a fact; belongs on the board |
| §8 Feature reviewer agent .claude/agents/feature-reviewer.md preloads arpg-qa | old process | WRONG | .claude/agents/ does not exist; .claude/skills/arpg-qa/ does. Review is the board's (Prose.md 1.9) |
| §8 Test rules (George, 26 Oct 2026); research B_automated_testing.md | ruling + pointer | VERIFIED (exists) | Docs/Studio/research/qa/B_automated_testing.md exists; ruling has no D-number |
| §9.1 CI fails a PR on any compiler warning, UNT analyzers included (Tools/ci/check_warnings.py) | fact | VERIFIED | check_warnings.py:1-15; unity.yml:121 |
| §9.1 pragma disable needs a rule, a why-comment and a restore; CI checks every pragma | fact | VERIFIED | check_warnings.py:12-14, tests.yml:154 |
| §9.1 Tools/README.md documents the UNT analyzers | pointer | VERIFIED | Tools/README.md:292 |
| §9.6 The task's file updated in the same commit (status: done, Outcome) | old process | WRONG | tasks as files are retired; tasks are board records (Prose.md 1.8, 1.9) |
| §9.8 Committed on a task branch, PR opened, CI green | process | UNCHECKED | how work lands is the board's code (Prose.md 1.9), not this page |
| §9.7 Skill test room: crypt lighting, F8 for daylight | fact | UNCHECKED | not traced in code |
| §10 George 23 Oct 2026; D-690 copy everything; D-532 assets never; D-832 skill effects are design | George rulings | VERIFIED (sources) | D-690 amended by D-832 (per _replaced_decisions.json) and the page states D-832's narrowing; D-532 amended by D-592..D-690 but "assets never" stands (board rule r-bjap). Duplicates board rules r-n3wx, r-ywvv, r-6jfn |
| §10 Docs/VfxReference.md, SkillFx.md, SkillFxBrief.md | pointers | VERIFIED (exist) | all three present |
| §10 Every particle system in the game is a VFX Graph | fact | WRONG | CPU ParticleSystem used in 15 code files: SkillVfx.cs (21 refs), Gameplay/Combat/ProjectileSystem.cs (sparks), HazardVfx, BossVfx, GlacialBloomSpell, ProjectileLook, WaterSplashes, FireAir, SceneBuilder.* |
| §10 PoE2 collision counts: ground plane 9,670 (7,232 + 2,438), analytic 241+, walkability 408, depth 37 | client reading | VERIFIED | Docs/Reference/PoE2/rendering/17-effects-in-the-frame.md:364-369 (154+53+34 = 241) |
| §10 Integrator: 4 contacts, 16 velocity sub-steps, 3 position passes; air density 1.29, resistance 0.47 | client reading | VERIFIED | 17-effects-in-the-frame.md:353-356 |
| §10 Gravity 9.81 m/s² | client reading | VERIFIED (converted) | reading gives (0,0,981) units/s²; 9.81 m/s² assumes 100 units = 1 m (not stated in the reading) |
| §10 Min bounce velocity 1.0, sink depth 0.25 | client reading | VERIFIED | 17-effects-in-the-frame.md:354-355 |
| §10 PoE2's update reads the last frame's depth | client reading | UNCHECKED | reading marks it INFERRED (17-effects…md:370); board rule r-efh5: an inferred reading is a lead, not an answer |
| §10 Scene height map `_ArpgSceneHeight`; 08-fades-outlines-effects.md §8.2 | fact + pointer | VERIFIED | Art/Shaders/Include/SceneHeight.hlsl, Presentation/Rendering/SceneHeightMap.cs; Docs/Studio/tech/rendering_design/08-fades-outlines-effects.md exists |
| §10 VFX Graph friction is a decay rate; below ~5 pieces skate | engine claim | UNCHECKED | Unity behaviour, not in the repo |
| §10 173,400 effect draws: 57 % unlit, 2 % six-point, 41 % standard | client reading | VERIFIED | 17-effects-in-the-frame.md:396 (99,181 / 3,311 / 70,908) |
| §10 By kind: trails 83 %, GPU sprites 70 %, GPU meshes 42 % unlit | client reading | VERIFIED | 17-effects…md:391-392: 10,806/13,055 = 82.8 %; 20,041/28,708 = 69.8 %; 21,453/51,143 = 41.9 % |
| §10 tables/effects-lighting.csv | pointer | VERIFIED (exists) | Docs/Reference/PoE2/rendering/tables/effects-lighting.csv |
| §10 Six-point = Unity Six-way Smoke Lit, standard model off | claim | UNCHECKED | no VFX graph audited |
| §10 Effect budgets measured per instance; effect lights cast no shadows | rule | UNCHECKED | no budget file per effect found in this pass |

## Problems found

### Wrong against the code
1. **§8 balance reports (the worst):** the page says no pull request commits the four balance pages, CI refuses one that
   does, `Tools/studio/reports.py` makes them per batch, and EditorTools.Tests fails a stale page only on batches. None of
   this is true. `Tools/studio/reports.py` does not exist. `Tools/ci/make_balance_reports.sh` and `CommittedReport` in
   `Assets/Tests/EditorTools.Tests/BalanceReportSnapshotTests.cs` say the reverse: a change that moves a number commits
   the regenerated pages with it, and a stale page fails on every run. No workflow refuses `Docs/Balance` changes.
   `Tools/ci/unity_slots.py:17` still names the missing `reports.py` too.
2. **§8 ground stream:** "`GroundCorners.Write` resumes it from `TerrainResult.StreamEnd`" is out of date. `GroundCorners.Write(…, int
   seed)` takes a generated zone's corners from the generator's own pass-35 pick and never picks again. `StreamEnd` is only
   set and dumped.
3. **§10 "Every particle system in the game is a VFX Graph":** CPU `ParticleSystem` is in 15 code files, including
   Presentation's `SkillVfx` and `HazardVfx` (which §5 itself calls the shared layers) and Gameplay's `ProjectileSystem` sparks.
   That last one also strains §1's "Gameplay never draws".
4. **§8 Slow tests:** the list leaves out `SkillSweepTreePlayTests`' two Slow tests (8 in all, not 6).
5. **§8 random order:** the seed is `run_number*100 + run_attempt`, not "the run number".
6. **§4 stream ranges:** "loot's 0x100D–0x1011 and crafting's 0x100F" puts crafting's stream inside loot's range. Loot
   owns 0x100D, 0x100E, 0x1010 and 0x1011.
7. **§1 layer list:** it leaves out three assemblies: `Game.Diagnostics`, `Game.Diagnostics.LevelDesign` and `Game.LightTest.Editor`.

### Old-studio process (retired; it belongs to the board, Prose.md 1.8 and 1.9)
- §1 "tracked as tech-debt tasks (beads)". §6 "open work goes in a task (`producer.py new`)": there is no producer.py.
  §8 "feature-reviewer agent (`.claude/agents/feature-reviewer.md`)": the folder does not exist. §9 items 6 ("the task's
  file … `status: done`") and 8 (task branch, PR, CI green). §10 "existing ones are moved over (tracked as tasks)". §8 "A
  skill × support interaction matrix is added when the skills-and-gems domain is built" is a pending to-do.
- Pointers into the retired studio's skills and research (`.claude/skills/arpg-technical-art/references/{constraints,budgets,ground}.md`,
  `Docs/Studio/research/…`, `Docs/Studio/tech/rendering_design/08-…`, `arpg-qa`, `arpg-vfx`). They exist, but the page makes
  them binding detail.

### Prose rules the page breaks (Docs/Prose.md)
- **2.7 (no decision numbers or task ids in hand-written pages):** the page has 16 D-number mentions (12 distinct) and 13
  task ids used as citations (bca4, k7b3, mqp2, wun4, h44j, cn57, uq9b, d5q7, x9s5, c4gw, a4yf, p8es, jm36), plus
  "BACKLOG wun4". It also has spec-review ids (FR-1-03, P9, Q8–Q10).
- **2.3 / 1.3 (a game rule is a record on the board, not prose):** §10 restates board rules r-ywvv, r-6jfn, r-mxwp and
  r-n3wx at length, and §5's D-899 block is George's ruling copied into prose. Its "Building the game" home (r-9dfb) is a
  rule record already.
- **2.2 / 1.4 (a number appears once, in its maths or reference page):** §10 copies the PoE2 client's counts and integrator
  constants (9,670 / 7,232 / 2,438 / 241 / 408 / 37; 173,400 draws, 57/2/41 %, 83/70/42 %; 1.29, 0.47, 1.0, 0.25). The
  copies are right today, but their home is `Docs/Reference/PoE2/rendering/17-effects-in-the-frame.md`. §5's stress
  limits (4 ms, 10 ms) are copies of `MonsterStressTest.cs`.
- **1.6 vs content:** §8's paragraph on lines 192–299 (about 110 lines) is an inventory of PlayMode test classes with their
  fixtures, specs and task ids. That is a catalogue of tests, not "how code is built". It goes stale with every test added,
  and the test files' own summaries already say it.
- History mixed with rules: "before CI moved to George's machine on 29 Oct 2026, D-188", "(minutes on GitHub's 2-core
  runner …)", "the twelve it once remembered", and dated "George, <date>" citations with no record behind them (27 Oct, 9 Nov,
  23 Oct, 26 Oct, 12 Nov, 14 Nov, 17 Nov).

### Conflicts with the board's rules in force
- **r-yq66** ("A test that touches a character's save backs the save up first and restores it afterwards") contradicts
  §8 and the code: `SaveFolder` sends a test's saves to a temporary folder and "never relies on cleaning up after itself".
  The code and the page agree with each other. The board rule is the stale one, and George should settle which stands.
- §10's "PoE2's update reads the last frame's [depth]" is stated as fact. The reading marks it INFERRED, and rule r-efh5
  says an inferred reading is a lead to read again, not an answer.

### Decisions cited
D-188, D-279, D-314, D-588, D-736, D-749, D-784, D-798 and D-899 are not listed as replaced. D-690 is amended by D-832,
and the page already states D-832's narrowing. D-532 is amended by D-592 to D-690, which widen what may be copied, but its
"assets never" still stands (board rule r-bjap). None of the citations is to a decision overturned on the point the page
makes. Under Prose 2.7 they should still come out of the page.

### What I could not check
- Behaviour claims that need Unity running: a headless game without Presentation; deterministic rebuilds leaving git clean;
  VFX Graph friction below ~5; six-point lighting as Unity's Six-way Smoke Lit; per-effect budgets and shadowless effect lights.
- Rules no script enforces: no magic numbers; a designer-readable `/// <summary>` on every public member.
- The section numbers inside the specs the page cites (SPEC-006 §6.6, SPEC-011 Q5.4, SPEC-015 §6.4, SPEC-018 §4.3). The spec
  files exist, but the sections were not opened.
- George's dated rulings that have no D-number (27 Oct, 9 Nov, 23 Oct, 26 Oct): the record behind them could not be found.

## Verdict: REWRITE

The page has a real purpose with one home (Prose.md 1.6), heavy use (19 sessions, 198 pointers) and a board rule pointing at
it. Most of its engineering facts hold: 119 statements verified, including the layer asmdefs, every Architecture.Tests rule it
names, PCG32 and the stream constants, the save files, and the stress-test limits. So it should not be retired. It cannot be
kept as it is, though: 11 statements are wrong, one of them a whole procedure (balance reports) that sends a session to a
script that does not exist and the reverse of what the tests enforce. It also carries retired-studio process and breaks
Prose 2.7, 2.3 and 2.2 throughout. What must change:

1. **Fix the wrong facts:** rewrite the balance-report bullet to match `make_balance_reports.sh` and `CommittedReport` (commit
   regenerated pages with the change; stale fails everywhere), and drop `Tools/studio/reports.py` (also from
   `Tools/ci/unity_slots.py`). Correct the ground-stream sentence (the generator's pass-35 pick). Correct "every particle
   system is a VFX Graph" to the real state. Make the Slow list complete or drop it, since the test attributes are the truth.
   Fix the random-order seed and the 0x100F wording. Name all the game assemblies in the layer list, or say which are tools.
2. **Remove the old-studio process:** beads, `producer.py`, the feature-reviewer agent, "the task's file … status: done", the
   task-branch and PR step, "tracked as tasks", and the pending skill × support matrix. Work, review and landing are the
   board's (Prose 1.8 and 1.9). Rewrite §9 as "done" for code only (warnings, pragmas, tests, saves, scenes).
3. **Strip ids:** all D-numbers, task ids, BACKLOG ids and review ids (Prose 2.7). Write out what each stood for where it matters.
4. **Move the rules out to records:** each George ruling here (§3's saves policy, §5's D-899 renderer rules, §7's editing
   rules, §10's VFX rules) becomes or links to a board rule record. §10 already duplicates r-ywvv, r-6jfn, r-mxwp and r-n3wx.
   Keep in the page only how code meets them.
5. **Move the numbers out to their homes:** PoE2 client counts and constants stay in the rendering reading §17.7/§17.8, and the
   page links there. The stress budgets stay in `MonsterStressTest.cs`, and the page names the test.
6. **Cut §8's test inventory** (lines 192–299) to one sentence on what Performance.Tests holds and how PlayMode tests set
   themselves up (fixed frame rate, simulated input, `SaveFolder`). The test classes' own summaries carry the rest.
7. **Drop the history** (CI moving machines, GitHub runner speeds, "once remembered") and the undated or unrecorded "George,
   <date>" attributions.
8. **Ask George to settle the r-yq66 conflict** (back up and restore saves, against a temporary save folder) before the
   rewrite states either one.

Possible SPLIT inside the rewrite: §10 (visual effects, about 100 lines) is less about how code is built and more about the
effect engine and how effects look. Its engine rules could stay here in short form, with the PoE2 readings linked and the
look rules ("Darken, then add", "Restraint and shape") moved to the VFX craft or design page that owns effect design under
D-832. I recommend REWRITE first. The split can be George's call.
