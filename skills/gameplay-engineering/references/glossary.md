# Glossary: the craft's terms in plain words, with their nearest web pattern

One term for one thing. Each term has its nearest web pattern (JavaScript, React-style components, NestJS), because
plans and explanations of this code are read by someone who thinks in web terms, and one line on where the comparison
breaks. Three breaks hold for almost every row, so they are said once here and repeated only where a row adds to them:

1. **There is no request, only a frame.** A web server waits for a request and answers it. A game steps everything about
   60 times a second whether anyone asked or not: monsters think, projectiles fly, timers run out.
2. **Hot paths may not allocate.** Web code makes new objects freely (a DTO per request, an immutable copy per state
   change). Here, anything a frame or a hit runs must make nothing new, because the garbage collector's pause is a
   visible stutter (Engineering §5).
3. **Results must replay.** The same seed and the same inputs must give the same fight, bit for bit, so a bug can be
   played again and a test can pin it (Engineering §4, §8). Nothing on the web asks that of a request handler.

Each row's example is a real file; the line was read on 4 Dec 2026.

## 1. The shape of the code

| Term | In plain words | Nearest web pattern | Where it breaks |
|---|---|---|---|
| **Layer** | One of the five assemblies, each allowed to see only those before it: Core, Data, Gameplay, Presentation, Bootstrap (Engineering §1) | A monorepo's packages with import-boundary lint (Nx module boundaries, ESLint's import rules) | Five fixed layers in one direction, not a graph of feature modules; and our check reads compiled code, so it also sees allocations and Unity calls |
| **Core** | Pure C# rules with no Unity in them: combat maths, items, loot, saves | A framework-free domain package (the "business logic" folder) | It must also run byte-for-byte the same under .NET on CI and Unity's Mono in the game |
| **Gameplay** | The rules running in the scene: actors, skills, AI, loot | NestJS services holding the logic | A service lives one request; a Gameplay system lives the whole area and is stepped every frame |
| **Presentation**, a **view** | What you see and hear: bars, panels, effects, sounds; it listens to Gameplay and draws (e.g. `Presentation/Feedback/RainView.cs:141` subscribing to `RainFalling`) | Presentational components | A view is not a pure function of props: it keeps its own time and pooled state, and nothing re-renders it for you; it updates what an event tells it |
| **The bootstrap** (the composition root) | The one place that makes the systems when a scene starts and hands each what it needs (`Bootstrap/GameBootstrap.cs:150-183`, a run of `Initialize` calls) | A hand-written NestJS module: providers constructed and injected by hand | No container resolves anything, and Unity makes components itself, so "injection" is an `Initialize` call after creation, not a constructor argument |
| **System** | A plain object the bootstrap makes and hands over, owning one job for the area (`Combat`, `ProjectileSystem`, `LootSystem`) | A singleton-scoped provider | Never reached through a global (`static Instance`, `Find`): it is passed in, or the code that wants it does not get it (Engineering §1) |
| **Actor** | Anything that fights: the player, a monster; it carries its own `Combat` | An entity in a store | It is a live object in the scene with a body, a position and physics, not a row |
| **Input reader** | The code that turns keys and clicks into what the player wants (today `Gameplay/Commands/ClickToMoveInput.cs:18`, `PlayerSkillInput.cs:15`) | A controller | No request and response: an intent may take many frames to play out, and most of what happens was asked for by nobody |
| **Command** | Player intent as data ("walk to this point", "use row 3 at this aim point"); a target, not built (`architecture.md` §4) | A Redux action, or a command object on a queue | It must be replayable in order with its frame, and a server must be able to check it |
| **Seam** | A contract between layers: what one side offers, what the other may read | A published API or an interface between packages | Both sides ship in one build; the cost of a bad seam is every later change editing both sides, not a version bump |
| **Event**, its **event payload** | What Gameplay announces ("a rain is falling here") and the values it carries. Today 125 public events in Gameplay, mostly positional (`GroundBursts.Rain.cs:92` passes six bare values) | A DOM or Node event with its detail object; a DTO | The payload must not allocate (a struct, not an object per message), and it must carry everything a view needs, because a view that reads back into the system (`Actor.cs:59`: "Read it while handling a damage event") ties the two together |
| **Hub file** | A file over 500 lines that most features edit (`SkillUser`, `ProjectileSystem`, `ContentMigrations`) | A routes file or a giant reducer everyone touches | Parallel changes collide there by construction; the fix is a seam that lets a feature add a file, not a lock |
| **The `SkillShape` switch** | The 11-way branch on a skill's shape (`Data/Definitions/SkillDefinition.cs:6`; branched in `Gameplay/Combat/SkillUser.cs:468`) | A reducer's switch on the action type | Each case runs real-time behaviour over many frames, and each new shape adds columns to every skill asset; PoE2 writes one class per player skill behind a registry instead |
| **Partial file** | One type split across files (`SkillUser.Tree.cs`); Engineering §6 allows it for large types | Splitting one big component into several files that still share state | It is still one type with one state; a partial per skill grows the hub, it does not split it |
| **Allow-list** | The named exceptions to a machine rule, each with its reason, in `Assets/Tests/Architecture.Tests/ArchitectureTests.cs` | An `eslint-disable` registry kept in one file | Adding one is a decision (Engineering §1), and an entry that no longer breaks the rule fails the test until removed |

## 2. Time and the frame

| Term | In plain words | Nearest web pattern | Where it breaks |
|---|---|---|---|
| **Frame** | One step of the whole game, about 16 ms at 60 a second | One iteration of an event loop, or one `requestAnimationFrame` | Everything shares the same 16 ms: a slow system makes the whole game stutter, not one slow request |
| **Tick** | One update of an object; through `TickScheduler` (`Gameplay/AI/TickScheduler.cs:48`, `ITickable` at `ITickable.cs:4`) every frame or at an interval | A `setInterval` callback, or a cron job per object | Hundreds of objects tick in a fixed order inside one frame, and the order is part of what replays; never a timer per object (Engineering §1) |
| **The clock** | The one reading of game time (`Gameplay/AI/GameClock.cs:15`; it reads Unity's `Time.timeAsDouble` at :25) | `Date.now()` | Game time stops on pause and steps by frames; the target is one clock handed over, never read globally |
| **Fixed tick** | Stepping the simulation at a fixed interval whatever the frame rate. We have none: Gameplay steps on frame time, and whether to have one is an open choice | A fixed-rate game loop, or a server tick rate | Players feel it; one seeded fight measured 16-19% apart between 20 and 60 frames a second |
| **Hot path** | Code that runs every frame or every hit: `Update`, ticks, the damage code | The inner loop of a request handler under load | It may not allocate or look anything up (Engineering §5); the check reads only a method's own body, not what it calls |
| **Allocation**, **garbage** | Making a new object on the managed heap; the collector later pauses to clean up | Creating objects in JavaScript | The pause is a visible hitch; a closure, a LINQ call or string building in a hot path counts |
| **Pool** | A store of made-once objects that a system hands out and takes back (`EnemySpawner.cs:30`, a stack per monster kind) | A connection pool | Each system owns its pool, there is no shared one (Engineering §5); a pooled object lives many lives, so it must be reset cleanly each time |
| **Headless** | The game playing with no Presentation at all; a fight was measured the same to the byte with Presentation switched off | Running the API without the front end | Removing Presentation's objects outright broke the fights (measured), so headless is a property to prove with a test, not a given |

## 3. Data

| Term | In plain words | Nearest web pattern | Where it breaks |
|---|---|---|---|
| **Definition** | A content asset in Data that says what a thing is (`Data/Definitions/SkillDefinition.cs:81`), with a stable id like `skill.cleave` | A row in a CMS, or a JSON config record | Definitions never change at run time; an asset edited by code is a bug (Engineering §2) |
| **Instance** | A thing as one actor has it now (`Gameplay/Combat/ActiveSkill.cs:13`: the definition, its tree choices, its supports) | An object built from a config | Rebuilt when used or shown, never written back into the definition |
| **Core data** | What a definition bakes into: plain records Core can read (`SkillData` in `GameCatalog`) | A DTO generated from the CMS | Baked once at load, read-only after |
| **Catalog** | Every definition by id: `ContentCatalog` (`Data/Definitions/ContentCatalog.cs:14`) bakes to `GameCatalog` (`Core/Progression/GameCatalog.cs:7`) | A read-only repository | No queries at run time: everything is loaded once and read by id |
| **Content migration** | A change to the shape of content: a step in `Editor/Content/ContentMigrations.cs:19` and a bump of `ContentCatalog.CurrentSchema` | A database migration | It rewrites asset files in the repo, not rows, and the schema is one integer, so two branches collide on the number |
| **Save version** | The number on a save (`SaveData`, `Core/Saving/CharacterSave.cs:11`; version 22 at :66); any change to what is saved bumps it | A schema version on a stored document | The file is on a player's disk you can never reach, so an old one must load or be refused cleanly forever (Engineering §3) |
| **Stat sheet**, **modifier** | A modifier is one change to a stat ("+10% fire damage"); the sheet is the stats folded together for a use (`Core/Stats/StatSheet.cs:13`) | A computed selector over a store | It is read many times a hit, so how it is folded is a performance choice |
| **Timed effect** | A buff, a debuff or an ailment, generically | A state slice with expiry | Today one type per ailment; one container is the target |

## 4. Randomness

| Term | In plain words | Nearest web pattern | Where it breaks |
|---|---|---|---|
| **Seed** | The starting number for the dice; the session's comes from the operating system (`GameBootstrap.cs:143`) | A random-seed option in a test framework | Every gameplay draw descends from it, so a fight can be played again |
| **Stream** | One system's own dice, made from the seed and a stream number (`Core/RandomStreams.cs:25`) | Separate seeded generators per feature | A system that borrows another's stream moves that system's results: a skill used must never change a drop (Engineering §4) |
| **Determinism** | Same seed and inputs, same result (`GameRandom`, `Core/GameRandom.cs:13`) | A pure function, or snapshot-stable output | It must hold across .NET and Mono and across whatever ran before (sorted physics queries, `Gameplay/Combat/QueryOrder.cs:15`), and today only at the same frame times |
| **Pinned hash** | A number summing a seeded run, held in `Core.Tests/DeterminismTests.cs:14`; a change that moves it says why | A snapshot test | It moves for any change in draw order, even a harmless one, so moving it needs a stated reason |

## 5. Tests and checks

| Term | In plain words | Nearest web pattern | Where it breaks |
|---|---|---|---|
| **Core test**, **EditMode**, **PlayMode** | Plain C# tests (fast); editor tests; tests that play the scene frame by frame | Unit tests; integration tests; end-to-end tests | A play test costs a median 670 ms against 1 ms for a Core case (measured), so a rule moves to Core first |
| **Play test** | A PlayMode test that loads the scene and plays frames (`MonsterStressTest` is one) | A Playwright test | Time is counted in frames at a fixed step, never read off a clock |
| **Golden file** | Expected numbers generated from Path of Building, never typed by hand (`Core.Tests/Golden/`) | A fixture file of expected API responses | It is never regenerated to make a test pass |
| **Characterisation test** | A test that pins what the code does today before it moves | A snapshot test written before a refactor | It pins today's surprises too; one is changed only once it is confirmed a bug |
| **Architecture tests** | Machine checks over the compiled game code (`Architecture.Tests`), each with its allow-list | Lint rules in CI | They read IL, so they see allocations and lookups a linter cannot, but only in a method's own body |
| **The measured sheet** | `measured_sheet.py`'s output: what a branch did to the code, row by row (`judging-code.md` §1) | A bundle-size or coverage report on a pull request | No figure has a calibrated threshold: read, never gated |
| **Stress test** | The 200-monster benchmark with its frame budget (`Performance.Tests/MonsterStressTest.cs:24`; Engineering §5) | A load test | It measures one scene and casts no skill |

## 6. The craft's own words

| Term | In plain words | Nearest web pattern | Where it breaks |
|---|---|---|---|
| **Use**, **hit** | One use of a skill; one hit landing | One request; one database write inside it | A use can land many hits over many frames, and both run on hot paths |
| **Recipe** | The one way to add a kind of thing, as an ordered list of files (`recipes.md`) | A generator template (`nest g resource`) | It names files to edit and read, not code to paste; copied code would rot |
| **Design note**, **decision record** | A plan before a new system or a changed seam; a short record of one choice and what was rejected | An RFC; an ADR | A choice players feel is recorded only once it has actually been made, never as decided in advance |
| **Structure reading** | A reading of what landed over a period, for its shape | A tech lead's periodic code-health review | Nobody has read the whole codebase, so written findings are the memory between readings |
| **Authority** | Which side decides an outcome: the client or our server | Server-side validation | Even in one process today, a rule a player could profit from is written so the server can own it, so moving it later is a move, not a rewrite |
