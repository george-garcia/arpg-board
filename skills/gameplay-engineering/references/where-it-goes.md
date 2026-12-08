# Where it goes

The first question of any piece of work, then one table: each kind of code, its layer, folder and type suffix, and a real
file to copy the shape of. `Docs/Engineering.md` §1 (layers), §2 (data), §6 (one public type per file) and §7 (folders)
bind and are not restated here. Every path was opened on 4 Dec 2026. How to add each kind, step by step, is
`recipes.md`.

## 1. The first question

**Row, setting or verb.** Before writing a line, say which of three the work is: **a new row** (content: a definition
asset, no code), **a new setting on a definition** (a field on an existing definition, with its migration), or **a new
verb** (a class: a rule, a shape, a behaviour). Take the lowest that works: a row before a setting, a setting before a
verb. PoE2 adds most of its content as rows with no code.

**A setting beats a stat when only one kind of thing reads it and nothing scales it** (a skill's wall length, a cannon's
maximum heat: `ItemDefinition.MaximumHeat`, named in `Assets/Game/Core/Items/HeatSettings.cs:8`). **A stat beats a
setting when gear, trees or supports can change it**: a stat is what the modifier store folds; a field is not.

## 2. The table

Paths are under `Assets/Game/` unless they start with `Assets/` or `Tools/`.

| Kind of code | Layer and folder | Type and suffix | A real example |
|---|---|---|---|
| A formula | Core, the folder of its subject (`Core/Combat`, `Core/Items`, `Core/Progression`) | `static class XRules`; settings come in as a parameter | `Core/Combat/WallRules.cs:10`; `HitResolver.Resolve(CombatSettings rules, …)` at `Core/Combat/HitResolver.cs:165` |
| A tunable number | Core class, held by `Data/Definitions/GameRules.cs` | a field on a `[Serializable] sealed class XSettings`, its source in its summary | `CombatSettings` (`Core/Combat/CombatRules.cs:11`, "Path of Exile 2: 10" at :13), held at `GameRules.cs:35` |
| Per-actor state that changes with time | Core, beside its rules | `sealed class` with `Advance(deltaTime, …)` and `Clear()`; no Unity types | `LeechState` (`Core/Combat/Leech.cs:68`, `Advance` :89, `Clear` :108) |
| A per-hit value | Core | `struct`, passed by `in` | `DamagePacket` (`Core/Combat/DamagePacket.cs:7`), taken as `in DamagePacket` at `HitResolver.cs:166` |
| A definition (content shape) | Data, `Data/Definitions` | `sealed class XDefinition : GameDataAsset` with `Bake()` into Core data | `SkillDefinition` (`Data/Definitions/SkillDefinition.cs:81`, `Bake` :138 into `Core/Progression/SkillData.cs:4`) |
| Core data (what a definition bakes into) | Core, its subject's folder | `sealed class XData` (or a `struct` for small rows) | `SkillData`; `MonsterVarietyData` (`Core/Combat/MonsterVariety.cs:40`) |
| The catalog bake | Data | `ContentCatalog.Bake()` into `GameCatalog` | `Data/Definitions/ContentCatalog.cs:140`; `Core/Progression/GameCatalog.cs` |
| A content migration | Editor, `Editor/Content` | a numbered step in `ContentMigrations.Steps`; a large one in its own `XMigration.cs` | `ContentMigrations.cs:25` (the steps), `[89]` at :420 calling `Editor/Content/MonsterActionMigration.cs`; the schema constant in `ContentCatalog.cs` |
| A save change | Core, `Core/Saving` | `SaveData.CurrentVersion` and a load path | `Core/Saving/CharacterSave.cs:66` (version 22) |
| A system | Gameplay, by feature | a plain class or a component, made or found once by the bootstrap and handed its parts through `Initialize(…)` | `CombatEvents` and `Combat` made at `Bootstrap/GameBootstrap.cs:137` and :147; `ProjectileSystem` initialized at :175 |
| A system's wiring | Bootstrap | lines in the scene's bootstrap; no logic | `GameBootstrap.cs:137-224` |
| Many objects ticking | Gameplay | `ITickable` / `ILateTickable`, registered through a `TickGroup` | `Gameplay/AI/TickScheduler.cs:48` and :92; `Gameplay/AI/TickGroup.cs:11` |
| A Gameplay event | Gameplay, the system that raises it | `public event Action<…>` on the system's events object, with a summary saying who listens | `Gameplay/Combat/CombatEvents.cs:10` |
| A view | Presentation, `Presentation/Feedback` (effects), `Presentation/UI` (screens) | a component the bootstrap initializes with the systems it listens to; subscribes there, unsubscribes on disable | `Presentation/Feedback/GroundSkillView.cs` (initialized at `GameBootstrap.cs:195`; subscribes :165-169, unsubscribes :177-181) |
| An input reader | Gameplay, `Gameplay/Commands` | `XInput` component; meant as the only place a device is read (drift in §4) | `Gameplay/Commands/PlayerSkillInput.cs:72` |
| A pool | the system that spawns, never shared | a `Stack` per kind inside that system | `Gameplay/AI/EnemySpawner.cs:30` (one stack per `EnemyDefinition`), `ClearPools` :268 |
| A tree behaviour's parameters | Gameplay, the skill runtime | keys read in `SkillUser` and copied into a plain struct | `Gameplay/Combat/SkillUser.Tree.cs:32-38` filling `ProjectileCastRules` |
| A rule test | `Assets/Tests/Core.Tests` (EditMode, references Game.Core only) and the .NET run `Tools/ci/CoreTests.csproj` | `XTests`; a bug test starts failing | `Core.Tests/OnslaughtTests.cs`, `Core.Tests/ShoveTests.cs` |
| A property test | `Tools/ci/PropertyTests/` (.NET only: Unity cannot compile CsCheck) | a property in the file for its area | `Tools/ci/PropertyTests/CoreProperties.cs`, `SkillTreeProperties.cs` |
| A golden row | `Core.Tests/Golden/` from `Tools/pob-oracle/scenarios.json` | a scenario, regenerated in Docker | `Core.Tests/PathOfBuildingGoldenTests.cs` reading `pob_golden_v0.23.1.json` |
| A test on the shipped content | `Assets/Tests/Content.Tests` (EditMode, no scene; references Core, Data, Gameplay) | `XContentTests` | `Content.Tests/MonsterVarietyContentTests.cs`, `WandTreeContentTests.cs` |
| A test of an editor tool, bench or report | `Assets/Tests/EditorTools.Tests` (EditMode) | `XTests` | `EditorTools.Tests/HeatKitSaveTests.cs`, `DpsBenchToolsTests.cs` |
| A play test | `Assets/Tests/Performance.Tests` (PlayMode, the only suite that loads a scene) | `XPlayTests`; `XAreaChangeTests` for a real change of area | `Performance.Tests/KnockbackDistancePlayTests.cs` (fixed frame time at :90) |
| An architecture rule | `Assets/Tests/Architecture.Tests/ArchitectureTests.cs` | a check over the compiled code and its allow-list | allow-lists at :114 (lookups), :147 (hot-path work), :170 (object making) |

**A new file goes in the row that names its kind**, or the change says why none fits. Check: the measured sheet's row 1
(files by layer) and row 3 (new public types by layer) show where a branch put its code.

**New Gameplay code takes Core data where the bake gives it, not the definition.** Engineering §1 has Data bake into
Core data, and SPEC-054 §5 says Gameplay never reads a monster's definition past the bake. Drift: 22 Gameplay files name
a definition type (`SkillDefinition` 53 times, `EnemyDefinition` 18, `BossDefinition` 10), the enemy pools keyed by
`EnemyDefinition` among them (`EnemySpawner.cs:30`). A new read of a definition in Gameplay needs a written reason.
Check: `rg -l '\w+Definition\b' Assets/Game/Gameplay | wc -l` (22 on 4 Dec 2026) does not grow without one.

## 3. One meaning per suffix, and where the code drifts today

The intended meaning first, then what `rg` found on 4 Dec 2026. Report drift; do not fix it inside a feature. A rename
moves the skill sweep's content hash (`Assets/Tests/Performance.Tests/SweepKeys.cs:10` hashes the gameplay code), so it
is a refactor with its own plan.

**`Rules`: a static class of formulas over values handed in.** 53 types end in `Rules`; 44 are `public static class` in
Core, as meant. Drift (`rg -n 'class \w+Rules\b' Assets/Game`):

- tunables named Rules: `LootRules` (`Core/Items/LootRules.cs:22`), `ProgressionRules`
  (`Core/Progression/ProgressionRules.cs:5`) and `VendorRules` (`Core/Items/VendorRules.cs:9`) are sealed classes "Edited
  in the Game Rules asset": settings by the next meaning;
- authored data named Rules: `GroundRules` (`Core/World/Ground/GroundRules.cs:10`, a zone's ground) and the generator's
  `SectorRules`, `PopulationRules`;
- the container: `GameRules` (`Data/Definitions/GameRules.cs:12`) is the ScriptableObject holding every XSettings;
- a mutable struct in Gameplay: `ProjectileCastRules` (`Gameplay/Combat/ProjectileCastRules.cs:13`), a tree's parameters
  translated;
- nested in another type's file (against Engineering §6's one public type per file): `AilmentRules`
  (`Core/Combat/Ailments.cs:172`), `MonsterRules` (`Monsters.cs:140`), `CombatRules` (`CombatRules.cs:100`, below
  `CombatSettings`), `MonsterAuraRules`, `MonsterPulseRules`, `MarkRules`, `IdleWalkRules`, `SupportRules`,
  `MonsterActionRules`, `MonsterGroundRules`.

Check: `rg -n 'public (sealed )?(class|struct) \w+Rules\b' Assets/Game` lists every non-static Rules; a new one is drift.

**`Settings`: designer-tuned numbers, a field each, held by `GameRules`, each with its source in the summary.** The six
on `GameRules` (`GameRules.cs:35-51`: Combat, Abilities, Heat, Ailments, Monsters, Areas). A number copied from PoE2
names it ("Path of Exile 2: 10", `CombatRules.cs:13`; Path of Building's file and line where it came from, as at the
`MinPhysicalReduction` summary); a number of our own names its spec (`HeatSettings.cs:13-21`). Drift: four other
meanings share the suffix: the player's options file (`Core/Settings/GameSettings.cs:11`, Engineering §3); an area's
look values in Presentation (`FogAreaSettings`, `GiAreaSettings`, `WaterAreaSettings`, `GroundAreaSettings`); tool
configuration assets (`Data/Definitions/DpsBenchSettings.cs:13`, `LootReportSettings.cs:13`); and small structs
(`CaveMesher.WallSettings`, `ArpgFrameSettings`). Four of the six on GameRules sit in another type's file
(`AilmentSettings` `Ailments.cs:12`, `CombatSettings` `CombatRules.cs:11`, `MonsterSettings` `Monsters.cs:17`,
`AreaSettings` `Core/World/AreaLayout.cs:8`). Check: a new tunable is a field on one of `GameRules`' classes or a new
class held there; `rg -n 'public \w+Settings \w+ = new' Assets/Game/Data/Definitions/GameRules.cs`.

**`Data`: Core data baked from a definition, read-only after the bake.** Most of the 19 `XData` types are that. Drift:
`SaveData` (`Core/Saving/CharacterSave.cs:11`) is the save file; `ItemData.cs` also holds `ItemInstance` (:133), a rolled
item, not baked data. Check: `rg -n 'class \w+Data\b|struct \w+Data\b' Assets/Game`.

**`Definition`: a content asset, `GameDataAsset` in `Data/Definitions`, one file a piece of content.** All 17
`XDefinition` classes sit there, 16 on `GameDataAsset`. Drift: `ZoneTerrainDefinition` (`ZoneTerrainDefinition.cs:16`) is
a plain `ScriptableObject`; and content assets without the suffix: `TestLoadout` (on `GameDataAsset`),
`BasicAttackTable`, `ZonePieceCatalog`, `SoundBank`, `HeroAnimationSet`, `MonsterAnimationSet`, `GameRules`. Check:
`rg -n ': (GameDataAsset|ScriptableObject)' Assets/Game/Data/Definitions`.

**`State`: one actor's or one site's changing values, stepped by `Advance` and emptied by `Clear`.** The suffix is the
weakest of the six: eight types carry it with four meanings (a saved character, `CharacterState`
`Core/Progression/CharacterState.cs:6`; a state machine, `DodgeRollState` `DodgeRollState.cs:10`; per-actor values,
`LeechState`, `AilmentState` `Ailments.cs:453`, `DefenceState` `HitResolver.cs:4`; and an enum, `MonsterModState`
`MonsterModPool.cs:42`), while most per-actor state has no suffix (`Onslaught`, `HeatGauge`, `SkillCooldowns`,
`ActionLocks`, `HeldUseClock`, `Flask`). The step verb drifts too: `Advance` in `Leech.cs:89`, `Onslaught.cs:34`,
`HeatGauge.cs:214`, `Ailments.cs:775`; `Step` in `HuntersMark.cs:90`; `Tick` and `Update` in the world's code; emptying
is `Clear` (`SkillCooldowns.cs:44`, `ActionLocks.cs:70`) or `Reset(…)` with arguments (`HeatGauge.cs:76`,
`DodgeRollState.cs:338`). **New per-actor state uses `Advance` and a no-argument `Clear`, which a pool calls on reuse.**
Check: `rg -n 'public \w+ (Advance|Tick|Step|Update)\(' Assets/Game/Core`.

**`Refusal`: an enum of the reasons an action is refused, returned instead of throwing.** The one suffix used one way:
eight enums (`Core/Items/CraftRefusal.cs:4` and five more files; `EquipRefusal` and `GemRefusal` nested in
`Core/Progression/ProgressionSystem.cs:7` and :32, against one type per file). Check: `rg -n 'enum \w+Refusal' Assets/Game`.

## 4. Other drift found on the way

- **A system is not always a plain object.** `CombatEvents` and `Combat` are made with `new` (`GameBootstrap.cs:137`,
  :147); `ProjectileSystem` and `LootSystem` are components (`ProjectileSystem.cs:16`, `Gameplay/Loot/LootSystem.cs:13`)
  the bootstrap initializes (:175, :217). Both are "made or found once and handed over". **A new system that needs no
  transform is a plain class**: it can then run with no scene.
- **Devices are read outside the input readers**: `Gameplay/Actors/DodgeRoll.cs:93` and :132,
  `Gameplay/Actors/PlayerFlasks.cs:126`. Check:
  `rg -l 'Keyboard\.current|Mouse\.current' Assets/Game/Gameplay --glob '!**/Commands/**'` finds those two files; it must
  not find a third.
- **Presentation ticks on Gameplay's scheduler and draws its offsets from Gameplay's dice** (measured;
  `TickScheduler.cs:48`). A new view does not register with `TickScheduler`. Check:
  `rg -l 'ITickable|ILateTickable' Assets/Game/Presentation` lists seven files; it must not grow.
