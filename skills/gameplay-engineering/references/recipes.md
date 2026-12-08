# Recipes: the one way to add each kind of thing

Each recipe is a checklist of files in `Docs/Engineering.md` §1's order: the Core rule and its test, the definition's
fields and the migration, Gameplay's wiring, the event, the look's hook, the bench's model, then the tests by kind. Each
names a real commit that did it, the hub files it will grow (files over 500 lines, with their size on 4 Dec 2026), what
catches a mistake, and what people miss. No code is copied here: open the example. See a commit's whole footprint with
`python3 SCRIPTS/touch_points.py --commits <sha>`, where `SCRIPTS` is
`/home/george/dev/ARPG/.claude/skills/arpg-gameplay-engineering/scripts` (to be moved into the game repo's Tools/).
Where a kind of code lives and what its suffix means is `where-it-goes.md`.

## 1. For every recipe

- **Say which recipe the change follows and where each piece went.** A change no recipe covers (a new system, a changed
  seam, a refactor of a shared system) gets a design note first (`templates/design_note.md`).
- **Work in the checklist's order, and start with a test that fails.** Engineering §8 asks it of a Core bug fix. Keep
  the failing run's count as evidence that the test failed before the fix.
- **A formula or a constant taken from Path of Building gets a golden row, never a hand-copied number.** Add a scenario
  to `Tools/pob-oracle/scenarios.json`, regenerate it into `Assets/Tests/Core.Tests/Golden/pob_golden_v0.23.1.json`, and
  `PathOfBuildingGoldenTests` reads it (Engineering §8). Path of Building runs only in Docker (`Tools/pob-oracle/README.md`
  step 1). "It needs Docker" is never a reason to skip the row or to type the number by hand; if Docker is missing, the
  missing scenario is named as open work. Commit `8d99b131e` (Onslaught) is the shape: scenario, Lua, golden file and
  test in one change. Check: `git diff --stat origin/main -- Tools/pob-oracle Assets/Tests/Core.Tests/Golden` is
  non-empty.
- **Every invariant a change creates gets a property test** (a cost never below 0, a buildup never negative, a duration
  never past its cap) in `Tools/ci/PropertyTests/` (`CoreProperties.cs`, `SkillTreeProperties.cs`,
  `MechanicRollProperties.cs`), run with `dotnet test Tools/ci/PropertyTests/PropertyTests.csproj`. A failing seed becomes
  a fixed case in Core.Tests (Engineering §8). Check: the measured sheet's row 4 (tests added by suite) shows
  PropertyTests, or the change says why it makes no invariant.
- **Keep the game pages true, and change no number in them.** `Docs/CombatMaths.md`, `Docs/ItemMaths.md`,
  `Docs/SkillMaths.md` and the specs hold the numbers and what they mean. If a change makes a row there untrue, name the
  file and the row so it is corrected; never leave it stale and never edit a number to match the code. Facts in
  `Docs/Engineering.md` (its §8 inventory, its examples) are corrected in the same change; its rules are not reworded.
  Check: `git diff --name-only origin/main -- Docs/CombatMaths.md Docs/ItemMaths.md Docs/SkillMaths.md Docs/Specs` shows
  no number changed by a build.
- **After a content or builder change, play it** (Engineering §9 item 3): the proving ground, the change seen working.
- **A change that moves a balance page runs the page's tool on the branch, notes what moved, and restores the page
  before committing** (`git restore Docs/Balance`): the generated pages are made by the batch run (Engineering §8). Any
  change to gameplay code, settings or the content a part reads moves the skill sweep's keys
  (`Assets/Tests/Performance.Tests/SweepKeys.cs:10`), so its arena reruns those parts. A feature accepts that; a
  refactor names it in its plan first (`refactoring.md`). Check: `git diff --name-only origin/main -- Docs/Balance` is
  empty at commit.
- **Before finishing, run the measured sheet** (`python3 SCRIPTS/measured_sheet.py --base origin/main`) and read its hub
  rows, copies, allow-list entries and highest complexity. Every figure is a report with no calibrated threshold. An
  allow-list entry added is named with its reason.
- **Run the Unity tests the change touches.** `bash Tools/ci/run_unity_tests.sh` runs whole platforms by category and
  takes a Unity slot itself; a filtered run of one class goes through `python3 Tools/ci/unity_slots.py run -- <Unity> ...`
  (`Docs/Project.md`, "Batch Unity on the desktop"). Then `Tools/ci/check_warnings.py` on the log (Engineering §9 item 1).

## 2. The recipes

Each recipe's steps keep the order above; a step a recipe does not need is left out.

### A stat

Example: commits `8d99b131e` (Onslaught's stats), `1a4c21dc6` (the monster mods' stats).

1. Core: append the id to `Core/Stats/StatId.cs` under a dated section ("appended only, never renumbered", :144).
   Content assets store an enum by its number (Unity's serialization) and saves by its name
   (`Core/Saving/CharacterSave.cs:1075`), so a reorder breaks content and a rename breaks saves. Fold it where the sheet
   is built (`Core/Progression/CharacterStats.cs` for the hero, `Core/Combat/Monsters.cs` for monsters); the formula that
   reads it goes in its `XRules`; a Core test (`Core.Tests/OnslaughtTests.cs`).
2. Text: its line in `Core/Items/ModifierText.cs` (`DescribeValue`, :71, complexity 61). Add the branch and report the
   complexity; wording is heading into data (`architecture.md` §4).
3. Data: where it rolls (an affix line, a gem's line), a migration writes it on content
   (`Editor/Content/OnslaughtMigration.cs`); `Core/Items/LootValidator.cs` if items may carry it.
4. Bench: `Core/Balance/FightSimulator.cs` only if the spec says the simulator must read it.
5. Tests: Core; a golden row; a property; Content.Tests on the shipped lines; a play test only if it acts in the scene
   (`Performance.Tests/OnslaughtPlayTests.cs`).

- Hubs: `ContentMigrations.cs` (1,179), `PathOfBuildingGoldenTests.cs` (920), `ItemDataModelTests.cs` (950),
  `FightSimulator.cs` (926).
- Check: `PathOfBuildingGoldenTests`, `Content.Tests/ContentValidationTests.cs`, `DeterminismTests` if a seeded output
  moves.
- Missed: ask first whether a field would serve better than a stat (`where-it-goes.md` §1).

### A modifier

A new line of an existing kind (stat, op, value, condition tags: `Core/Stats/Modifier.cs:20`) is a **row**: a
`ModifierEntry` on a definition (`Data/Definitions/ModifierEntry.cs`), written by a migration, no code. A new op or a new
kind of condition is a **verb**:

1. Core: `ModifierOp` (`Modifier.cs:3`), its fold in `Core/Stats/StatSheet.cs`, item-local folding in
   `Core/Items/LocalFold.cs`, range checks in `Core/Items/LootValidator.cs`; Core tests for each op on each place it folds.
2. Text (as a stat's step 2); golden and property tests.

- Hubs: `ItemDataModelTests.cs` (950), `DamageAndDefenceTests.cs` (781).
- Check: `ItemDataModelTests`, `LootRulesTests`; the per-hit cost table in `stats-and-modifiers.md` §6;
  `ArchitectureTests`' hot-path list (:147) catches an allocation.
- Missed: widening the modifier toward Path of Building's (sources, override types, "per X") is the open stat-model
  choice, not a feature's.

### A timed effect (a buff, a debuff, an ailment)

Today a type per effect, as built; one container is the target (`architecture.md`). Examples: commit `8d99b131e`
(Onslaught, the hero's); `7af12dbaa` (Blight's debuff, a monster's).

1. Core: per-actor state with `Advance` and `Clear` (`LeechState` has both, `Leech.cs:89` and :108;
   `Core/Combat/Onslaught.cs:34` has `Advance` only), its rules (`Core/Combat/DebuffRules.cs:11`), its stats; Core tests of
   start, stack, refresh, expiry and death.
2. Gameplay: the hero's own effects live with `Gameplay/Progression/PlayerProgression.cs`; a monster's in
   `Gameplay/Combat/StatusEffects.cs` (an `ITickable`, `StatusEffects.cs:13`). Nothing ticks itself (Engineering §1).
3. Event and look: an event when it starts and ends; the look in `Presentation/Feedback/StatusLook.cs`, the HUD mark in
   `Presentation/UI/GameHud.cs`.
4. Bench: `Core/Balance/FightLasting.cs` (commit `7af12dbaa`) if the simulator counts it.
5. Tests: Core; a property (duration never past its cap); a play test; an area-change test for what must or must not
   survive one (`Performance.Tests/OnslaughtAreaChangeTests.cs`; the session carried across is
   `Bootstrap/SessionCarrier.cs`).

- Hubs: `Ailments.cs` (894), `DeterminismTests.cs` (672); `StatusEffects.cs` (432) is edited by most skill features.
- Check: `OnslaughtTests`, `AilmentTests` (Core); `DeterminismTests` when a seeded fight moves; the area-change test.
- Missed: a pooled monster's effects cleared on reuse; what the effect does on death and on area change.

### A skill shape (a wall, a rift, a rain)

Today `SkillShape` and partial classes, as built. A new shape is a decision, not a routine step: read
`skills-runtime.md` §5 first. Example: commit `7af12dbaa` (Cinder Wall and Blight).

1. Core: the shape's rules and geometry (`Core/Combat/WallRules.cs:10`, `WallShape.cs`); Core tests
   (`Core.Tests/CinderWallRulesTests.cs`).
2. Data: a `SkillShape` value (`Data/Definitions/SkillDefinition.cs:6`), the definition's fields and `ResolvedSkill.cs`;
   the gems' content by migration (`Editor/Content/WandSpellsMigration.cs`).
3. Gameplay: the shape's runner as a partial of the system that owns ground skills
   (`Gameplay/Combat/GroundBursts.Walls.cs`), the use's branch in `SkillUser.cs`, hits through `Combat.cs`; projectiles
   crossing it in `ProjectileSystem.cs`.
4. Event and look: events on `CombatEvents` or the system (`GroundBursts.WallRaised`); the view
   (`Presentation/Feedback/GroundSkillView.cs`), wired at `GameBootstrap.cs:195`. Effect views are placeholders.
5. Bench: the simulator's model (`FightSimulator.cs`, `FightLasting.cs`), the DPS bench's rows
   (`Core/Balance/DpsBenchRow.cs`, `Editor/Content/DpsBenchTools.cs`), the sweep's
   (`Core/Balance/SkillSweep/SkillSweepCellRow.cs`).
6. Tests: Core; Content (`WandSpellsContentTests.cs`); EditorTools (`WandSpellsBenchTests.cs`); PlayMode
   (`CinderWallPlayTests.cs`); its line in Engineering §8's inventory.

- Hubs: `ProjectileSystem.cs` (1,511), `SkillUser.cs` (927), `ContentMigrations.cs`, `FightSimulator.cs`,
  `ArchitectureTests.cs` (698), `SkillSweepArena.cs` (1,094), `GameBootstrap.cs` (770).
- Check: `ArchitectureTests` (object making, hot paths), `AreaCrowdPlayTests` (an area hits every enemy inside), the
  sweep.

### A tree behaviour

Example: commit `48607cf96` (Cinder Wall's and Blight's trees).

1. Core: the behaviour's key in `Core/Progression/SkillTrees/SkillTreeBehaviours.cs`, its parameters and bounds
   (`SkillParameter.cs`, `ParameterBounds.cs`), its maths in the shape's rules (`WallRules.cs`, `DebuffRules.cs`); Core
   tests (`Core.Tests/WandTreeRulesTests.cs`, `SkillTreeTests.cs`).
2. Data: the nodes on the tree's content by a partial of the tree migration
   (`Editor/Content/SkillTreeMigration.WandTrees.cs`).
3. Gameplay: **read the key once, in `SkillUser`, and copy it into a plain struct** that the runner takes
   (`Gameplay/Combat/SkillUser.Tree.cs:32-38` filling `ProjectileCastRules`); a large tree gets its own class
   (`Gameplay/Combat/CinderTree.cs`).
4. Event and look: `CombatEvents.Withered` and `RotBurst` came with this commit; the readability stand-ins in
   `SkillVfx.cs`, `StatusLook.cs`.
5. Bench: `Core/Balance/SkillSweep/TreeHandModel.cs`.
6. Tests: Core; a property (`SkillTreeProperties.cs`); Content (`WandTreeContentTests.cs`); EditorTools
   (`SkillSweepTreeTests.cs`); PlayMode (`CinderWallTreePlayTests.cs`, with its `.Looks.cs` for the stand-ins).

- Hubs: `SkillUser.cs`, `SkillTreeTests.cs` (556), `SkillVfx.cs` (784), `SkillSweepArena.Trees.cs` (786),
  `StatusEffects.cs`.
- Check: `rg -n 'Has\(|Param\(' Assets/Game/Gameplay --glob '!**/SkillUser*.cs'` shows keys read outside `SkillUser` (not
  yet a test); the tree sweep.
- Missed: the tree's readability look is checked in its play test; a row of `Docs/SkillMaths.md` the change makes
  untrue.

### A monster skill or mod

On the model of `Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md`. The player's skills and the monsters' are
two models on purpose. PoE2's monster data is copied, not designed.

- **A monster skill is a row**: a `MonsterSkillDefinition` (`Data/Definitions/MonsterSkillDefinition.cs:12`; 152 assets,
  data only: SPEC-054 §9a) read from the client by `Tools/poe2/monsters_import.py` into
  `Docs/Reference/PoE2/monsters-import.json` and written by a content migration (`[88]` `MonsterVarietyMigration`, `[89]`
  `MonsterActionMigration`: `ContentMigrations.cs:415`, :420). Its action plays on a timeline on the variety
  (`Data/Definitions/MonsterActionTimeline.cs`; Core's `ActionClock`, `MonsterActions.cs:232`; `MeleePatternRules` is the
  one authority for a melee hit, SPEC-054 §9b), run by `Gameplay/AI/EnemyBrain.Actions.cs`.
- **Its kind** (`GeometryAttack`, `MonsterProjectileWeapon`, …) **is a verb**. No kind field exists yet (SPEC-054 §9); a
  kind not built is built by the first monster that needs it, on its own table's row copied whole (SPEC-054 §2.5, §3).
  Example: commit `36c6c2f78` (the action model).
- **A monster mod**, until the spec's mod stage lands: a row in `MonsterModPool.Rows`
  (`Core/Combat/MonsterModPool.cs:224`), rolled by `MonsterRules.RollMods` (`Monsters.cs:404`); examples: commits
  `1a4c21dc6`, `f9a2626ac`, `631015000`, `63a2ddf04`. That stage rewrites how a mod reaches a monster (stats onto the
  sheet unless a buff template takes them; auras; daemons as hidden varieties: SPEC-054 §2.11); a new mod after it
  follows that.
- Bench: `FightSimulator.MonsterBlow` and `LevelPacing` read the timelines (SPEC-054 §9b).
- Tests: Core (`MonsterActionRulesTests.cs`, `MonsterModTests.cs`); Content against the import
  (`MonsterVarietyContentTests.cs`, `MonsterModContentTests.cs`); the import's own (`Tools/poe2/test_monsters_import.py`);
  PlayMode (`MeleeHitPlayTests.cs`); `DeterminismTests` and `RandomnessTests` for the rolls.
- Check: `test_monsters_import.py` against the client; the content tests against `monsters-import.json`;
  `RandomnessTests`' bands for the rolls.
- Hubs: `EnemyBrain.cs` (1,000), `MonsterModTests.cs` (694), `ContentMigrations.cs`, `FightSimulator.cs`,
  `DeterminismTests.cs`.
- Missed: the ledger line for every difference from PoE2 (`Docs/Reference/PoE2/monsters-ledger.md`) and the balance log
  entry.

### A content field and its migration

Example: commit `36c6c2f78` (`EnemyDefinition.Actions` and the rest, migration 89).

1. Data: the field on the definition, with a `[Tooltip]` and a summary (Engineering §6), and its bake into Core data
   (`Bake`, `SkillDefinition.cs:138`; `ContentCatalog.Bake`, :140).
2. Editor: the next numbered step in `ContentMigrations.Steps` (:25), its body in a file of its own
   (`Editor/Content/MonsterActionMigration.cs`) so the hub grows by one line; bump `ContentCatalog.CurrentSchema`. Code
   never writes content outside a migration (Engineering §2). Run it, then ARPG > Content > Validate.
3. Gameplay reads the Core data, not the field.
4. Tests: Content.Tests on the shipped assets, by id and by meaning, not by index or by cutting a property path.

- Hubs: `ContentMigrations.cs` (1,179; edited by most features), `ContentCatalog.cs` (458).
- Check: ARPG > Content > Validate; `Content.Tests/ContentValidationTests.cs`; the migration run twice changes nothing.
- Missed: `Docs/Content.md` if the shape it describes changed (Engineering §9 item 5); a renamed id keeps its Former Ids
  (Engineering §2); the play check; another branch taking the same schema number (`data-and-saves.md` §4).

### A saved field

Examples: commits `58136e5e7` (the heat kit's save), `4b7a67a18` (a version bump, to 22).

1. Core: the value on `Core/Progression/CharacterState.cs` and its write and load in `Core/Saving/CharacterSave.cs`;
   bump `SaveData.CurrentVersion` (:66); an older or unknown version loads or is refused cleanly (Engineering §3). Ids
   and plain values only.
2. Gameplay: the owner restores it on load (`Gameplay/Progression/PlayerProgression.cs`).
3. Tests: Core (`Core.Tests/SaveMigrationTests.cs`: the old version's file); an EditorTools round trip
   (`EditorTools.Tests/HeatKitSaveTests.cs`); a test that writes saves uses `SaveFolder`'s temporary folder (Engineering
   §3, §8).

- Hubs: `CharacterSave.cs` (1,148), `PlayerProgression.cs` (757), `GameBootstrap.cs`.
- Check: `SaveMigrationTests` loading the previous version's file; a save of an unknown version refused with a message.
- Missed: what must outlive a session is the server's in PoE2's split (`architecture.md` §7); another branch taking the
  same save version.

### A setting (a tunable number)

Example: commit `58136e5e7` (`HeatSettings`, held at `GameRules.cs:40`).

1. Core: a field on the subject's `XSettings` class, or a new class held by `Data/Definitions/GameRules.cs`; its summary
   names its source (PoE2 and Path of Building's file and line, or the spec); the rule takes the settings as a
   parameter, never a static (Engineering §1).
2. Data: the value in `Assets/Game/Content/Config/GameRules.asset`. A new field reads as the code's initial value until
   the asset is saved with it; changing an existing default in code does not change the asset, whose stored value wins
   (Unity's serialization). The number itself comes from the spec or the maths page.
3. Tests: Core with the settings handed in; a golden row for a PoE2 constant.

- Check: the rule's Core test with the settings handed in; `ArchitectureTests`' static-state check catches a static read.
- Missed: the sweep's keys move; the maths page's row for the number.

### A system and its wiring

A design note first. Example: commit `7af12dbaa` (the ground skills' views wired), and `GameBootstrap.cs:137-224` as
built.

1. Core: its rules, tested.
2. Gameplay: a plain class where it needs no transform, else a component. It takes everything through `Initialize(…)`;
   many objects tick through `TickScheduler` and a `TickGroup` (`TickScheduler.cs:48`, :92); its dice are a named stream
   of the session's seed (`RandomStreams.For(session, …)`, a new stream constant beside Engineering §4's list), never a
   seed of its own.
3. Bootstrap: made or found once and handed to what needs it (`GameBootstrap.cs:147` `Combat`, :217 `LootSystem`); no
   `Find*` (`ArchitectureTests`' `AllowedLookups`, :114).
4. Event and look: its events object, its views wired in the bootstrap's presentation block (:187-202).
5. Tests: Core; a pinned hash in `Core.Tests/DeterminismTests.cs` for a seeded system (Engineering §8); a wiring play
   test through the real bootstrap (`Performance.Tests/ProvingGroundWiringPlayTests.cs`); Presentation switched off
   moves no reading (`SkillSweepArenaPlayTests.PresentationOffMovesNoReading`).

- Check: `ArchitectureTests` (lookups, static state, unseeded randomness, per-frame updates outside the scheduler);
  `DeterminismTests`' pinned hash.
- Hubs: `GameBootstrap.cs` (770), `DeterminismTests.cs`, `ArchitectureTests.cs`.
- Missed: Engineering §1's list of what the bootstrap hands over is a fact to update; a system made by a scene builder
  needs the scene rebuilt (Engineering §9 item 3).

### An event

Example: commit `48607cf96` (`CombatEvents.Withered`, `RotBurst` and their `Raise` methods).

1. Gameplay: the event and its `RaiseX` on the raising system's events object
   (`Gameplay/Combat/CombatEvents.cs:10`), its summary saying what it carries and who listens; raised after the state it
   reports has changed. Gameplay never calls Presentation (Engineering §1).
2. Look: the view subscribes when the bootstrap initializes it and unsubscribes on disable (`GroundSkillView.cs:165-169`,
   :177-181).
3. Payload: many of today's carry actors (`ActorDamaged`, `CombatEvents.cs:13`), so a view reads the actor back. A new
   event carries the values its views need (`events-and-seams.md` §3).
4. Tests: a play test that listens; a raise in a hit path allocates nothing (no closure per hit, Engineering §5).

- Check: `ArchitectureTests` (layers, hot paths).
- Missed: the unsubscribe. A destroyed view still listening is reached on the next raise; Unity then throws a
  `MissingReferenceException` as soon as the handler touches the destroyed object (expected behaviour, not reproduced
  here).

### A pooled object

Example: `Gameplay/AI/EnemySpawner.cs:30` (a stack per definition; `ClearPools` :268).

1. The pool lives in the system that spawns (Engineering §5: there is no shared pool); it makes an object only when none
   is put away.
2. Reuse empties every per-actor state (`Clear`): ailments, cooldowns, locks, leech.
3. `ArchitectureTests`' `AllowedObjectMaking` (:170) names the pool's making method with its reason; adding an entry is a
   decision, named with its reason.
4. Tests: a pooled body kept and a cleared pool forgotten (`Performance.Tests/ActorBodiesPlayTests.cs`); the 200-monster
   stress test (`Performance.Tests/MonsterStressTest.cs`; budgets in Engineering §5).

- Check: `ArchitectureTests`' object-making check (an `Instantiate` outside a pool fails); the stress test.
- Missed: state left from the last life (an effect, a target, a registration) surviving reuse.

### A play test

Example: commit `449b0dacc` (the Core rule `Core/Combat/Shove.cs` and `ShoveTests` first, then
`Performance.Tests/KnockbackDistancePlayTests.cs`).

1. The rule's Core test first; the play test checks the scene's side only (Engineering §8).
2. Fixed frame time (`Time.captureDeltaTime` set at :90, reset at :97), and every frame rate the behaviour depends on.
3. The proving ground; a fixture monster with life enough not to revive mid-test; saves moved to `SaveFolder`'s temporary
   folder; an error the test logs fails it (Engineering §8).
4. Its line in Engineering §8's inventory.

- Check: the class run alone and in random order (`-randomOrderSeed`, Engineering §8) gives the same result.
- Missed: a test that relies on cleaning up after itself. A run can be cancelled mid-test, so a test must not need its
  tear-down to leave the machine clean.

### An area mechanic

`Docs/AreaMechanics.md` §5 holds this recipe; §6 lists what a mechanic may not do.
