# Data and saves: content baking, the schema, ids, validation, and a save's sections

How content becomes the data the rules read, how its shape changes, and how a character is written and read back. The
binding rules are `Docs/Engineering.md` §2 (Data and content) and §3 (Saves); how to author a piece of content is
`Docs/Content.md`. This file says what those do not: where each piece lives in the code, what collides when two branches
change the same thing, and what PoE2's split asks of saves.

In web terms: the bake is a build step that compiles the content files into typed, read-only objects at start-up; the
schema number and its migrations are database migrations; the save version is an API version on a stored document.
Where it breaks: the migrations rewrite the content assets in the repo (there is no database), and the schema is one
integer, so two branches that each add a step collide on the same number.

## 1. Where each piece lives (read 4 Dec 2026)

| Piece | Where | Notes |
|---|---|---|
| A definition's identity | `Assets/Game/Data/Definitions/GameDataAsset.cs:14-23` | `Id` and `FormerIds`; `AssignId` keeps former ids (`:26-34`); a hand-made asset takes its id from its file name once (`OnValidate`, `:55`) |
| The catalog | `Assets/Game/Data/Definitions/ContentCatalog.cs:14` | Lists every definition by kind (`:108-125`); a runtime id is the array index (`:11`) |
| The bake | `ContentCatalog.cs:140` (`Bake`), called at start in `Assets/Game/Bootstrap/GameBootstrap.cs:141` and `MainMenuBootstrap.cs:36` | Builds Core's `GameCatalog` (`Assets/Game/Core/Progression/GameCatalog.cs:7`: "built once at load, read-only afterwards") and throws a sentence on any broken rule (`:199` to `:350`) |
| Ids checked | `ContentCatalog.cs:378` (`CheckKeys`) | Unique ids, and a former id leading to one thing only (`:383-390`), once per kind |
| Validation | `Assets/Game/Editor/Content/ContentTools.cs:127` (ARPG > Content > Validate) | Bakes, then the loot, mechanic and monster checks and the rules' own `Check` methods; Register All at `:30`, Migrate Content at `:55` |
| The schema | `ContentCatalog.CurrentSchema` (89 at `ContentCatalog.cs:104` on 4 Dec 2026; read the constant), its history in the summary above it | Raised by one per shape change |
| Migrations | `Assets/Game/Editor/Content/ContentMigrations.cs` (1,179 lines): `FirstMigratable = 14` (`:22`), `Steps` (`:25`), `Run` (`:1160-1176`) | Run by every scene build (`Assets/Game/Editor/Build/SceneBuilder.Build.cs:114`) and by Migrate Content; 36 `*Migration*.cs` files beside it write content |
| The save's shape | `Assets/Game/Core/Saving/CharacterSave.cs:11` (`SaveData`), version 22 at `:66`, its history `:13-65` | Plain fields, lists of `SavedItem`, `SavedSupport`, `SavedInstance`, `SavedQuest`; fields only old versions used stay on it (`:100-111`) |
| The mapper | `CharacterSave.ToSave` (`:239`), `FromSave` (`:354`) | One static class; 14 lines test a version |
| The disk | `Assets/Game/Data/Saving/SaveSystem.cs:24-49`, `SaveFolder.cs:12-26`, `CharacterRoster.cs` | Written to `.tmp` then moved (`:26-30`); a newer version is refused (`:48`, and `CharacterRoster.cs:156`); the test override is `ARPG_SAVE_FOLDER` (`SaveFolder.cs:15`) |
| Settings | `Assets/Game/Core/Settings/GameSettings.cs:20` (version 5), `SettingsRules.cs:24-37`, `Data/Saving/SettingsStore.cs` | Not part of a character (Engineering §3) |
| Save tests | `Assets/Tests/Content.Tests/SaveCompatibilityTests.cs`, `CharacterRosterTests.cs`; Core tests that call `ToSave`/`FromSave` (`rg -l 'FromSave\|ToSave' Assets/Tests`) | |

## 2. Baking

**A value a Core rule reads reaches it through the bake**: a field on the definition, its field on the Core data, and
its line in the definition's `Bake` (an item field is three edits; today the item loop is `ContentCatalog.cs:142-199`).
Gameplay still reads some definitions directly (a skill's definition;
`Assets/Game/Gameplay/Progression/PlayerSkillBar.cs:110` bakes a skill in the scene). A new field a rule reads is never
left on the definition alone. Baking the whole skill into Core is an option, not chosen. Check: the measured sheet's
layer row shows Core and Data edited together for a new field.

**A content rule a designer can break fails the bake with one sentence that names the asset and what to do**, and ARPG >
Content > Validate reports it; a rule over shipped content also gets a `Content.Tests` test (Engineering §2, §8;
`ContentCatalog.cs:199-391`). GGG's integrity checks and V Rising's content tests are the same idea. Check: the new
`throw` or problem line names the asset (`rg -n 'InvalidOperationException\("' <file>`);
`Assets/Tests/Content.Tests/ContentValidationTests.cs` passes.

**The bake runs once per scene start and the result is never written to.** Gameplay keeps the `GameCatalog` it is
handed and indexes it by runtime id; it never holds an index across a bake or saves one (`GameCatalog.cs:6`;
`ContentCatalog.cs:11`). A saved field holding an `int` content index is a defect.

## 3. Ids and Former Ids

**A new kind of content derives from `GameDataAsset`, takes an id `kind.snake_name`, and gets its own
`CheckKeys("<kind>", ...)` line in `Bake`.** An id never changes once saves exist, and a rename moves the old id to
Former Ids (Engineering §2; `Docs/Content.md`, "Ids"; `GameDataAsset.cs:8-12`). A loader that finds a saved key resolves
it through the former ids too (`CharacterSave.cs:359-360` builds its index from `Key` and `FormerKeys`). Check:
`rg -c 'CheckKeys\("' Assets/Game/Data/Definitions/ContentCatalog.cs` grows by one with the kind;
`Assets/Tests/Core.Tests/ContentIdTests.cs` passes.

## 4. The schema and migrations

**A change to the data's shape raises `ContentCatalog.CurrentSchema` by one, adds that number's step to
`ContentMigrations.Steps` and a line to the history in `ContentCatalog`'s summary, in one commit** (Engineering §2;
`ContentMigrations.cs:16-17`; `ContentCatalog.cs:16-104`). Check: `Run` throws "No migration step for data version" on a
gap (`ContentMigrations.cs:1168-1169`); a scene build runs it.

**Two branches take the same schema number by construction.** After merging main, compare your number with main's and
renumber your step, its history line and anything citing it. Measured: `ContentMigrations.cs` was among the hub files of
3 of the last 12 gameplay features. Check:
`git show origin/main:Assets/Game/Data/Definitions/ContentCatalog.cs | rg 'CurrentSchema ='` reads one below the
branch's.

**A merged step is history: never edit it; a fix is a new step** (`ContentMigrations.cs:16-17`, "safe to read on its own
a year from now"). Content written by a migration's C# is the asset's source of truth once it has run; the numbers in
the step are the spec's, copied once. Check:
`git diff -U0 origin/main -- Assets/Game/Editor/Content/ContentMigrations.cs | rg '^-[^-]'` finds no removed line.

**A new migration grows the hub file only by its step's line**; the body goes in a `<Feature>Migration.cs` of its own
beside it, as the 36 already do. Check: the measured sheet's "lines added to files over 500" row shows
`ContentMigrations.cs` at a few lines.

## 5. Saves

**What is saved is ids and plain values**: content by key, enums by name, 64-bit seeds as decimal text, never a runtime
index, a Unity reference or a display name (Engineering §3; `CharacterSave.cs:223`, "Stored by name, so reordering the
StatId enum never corrupts a save"; `SavedProvenance.Seed`, `:165-166`). Check: read each new `SaveData` field;
`SaveCompatibilityTests` passes.

**Any change to what is saved raises `SaveData.CurrentVersion` by one, adds its history line**
(`CharacterSave.cs:13-65`), **and loads the previous version or refuses it cleanly**: a message, never a crash or a
half-loaded character (Engineering §3). Today a newer file is refused (`SaveSystem.cs:48`), an unreadable one logs and
starts fresh (`:42-45`), and an item whose key is gone is skipped (`CharacterSave.cs:373-376`). The save version is one
integer, so the renumbering of §4 applies to it too. Check: a round-trip test (`ToSave` then `FromSave` equal) and one
that loads the previous version's shape; from the first public build, a real file the previous version wrote
(Engineering §3).

**A test that touches a save writes under a temporary `SaveFolder` and never relies on cleaning up.** A real character's
save is backed up before anything plays it and restored after (Engineering §3, §8). Check:
`rg -n 'ARPG_SAVE_FOLDER|SaveFolder' <test file>`.

**A new saved system today adds its fields to the one `SaveData` and its code to the one mapper**, as quests and travel
did (`CharacterSave.cs:548`, `:598`), **with its own private `Load<Section>`/`Save<Section>` pair** so the section reads
on its own. PoE2's client keeps nothing of a character between sessions; the server holds the whole save
(`Docs/Reference/PoE2/player/09-client-and-server.md` §3.2; `player-split.csv` row "a character between sessions"). So
keep disk access behind `Data/Saving` and the mapping in Core with no Unity type, so the same mapping can run on a
server: saved state is plain data behind one door. Check:
`rg -ln 'File\.(Write|Read|Move|Delete|Open)\w*\(' Assets/Game/Core Assets/Game/Gameplay` lists only the terrain's three
file readers (`Core/World/Terrain/Files/FolderTerrainFiles.cs`, `Greybox/GreyboxZonePack.cs`, `Greybox/GreyboxKit.cs`),
none for a save.

**Never add a second store of character state on the player's disk** (a cache, a side file) for anything PoE2 keeps on
the server: items, gold, XP, quest flags, passive points, area copies. Per-machine conveniences are the only local files
PoE2 keeps (options, filters, saved searches: ch.09 §3.2), and ours are `settings.json` and the roster. A new file under
`SaveFolder.Root` needs a written reason.

## 6. Refactors on offer (neither chosen)

| Option | Gain | Cost and risk |
|---|---|---|
| Split `CharacterSave` into its shape, a mapper per section, and the upgrades; or drop the old load paths Engineering §3 allows until the first public build (versions 1 to 21 still load: `MigrateStones`, `FromLegacy`) | a saved system adds a section, not edits to one 1,148-line class; the mapper's complexity (`FromSave` 44, measured) falls | low to medium. The split moves no behaviour. Dropping paths refuses old characters, cleanly, and needs an explicit yes first |
| A schema id per feature in place of one integer | parallel content changes stop colliding (§4) | medium; a wrong order corrupts content silently, so the order of steps needs its own rule |

Either is a refactor with its own plan and its behaviour pinned first (`refactoring.md`), never part of a feature.
