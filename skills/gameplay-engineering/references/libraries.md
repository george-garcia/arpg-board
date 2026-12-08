# Libraries: the steps before a package, and the register

How to decide whether the game takes a package, a library or a tool, and the register of every candidate read so far.
The standing rule: prefer the professional tool over a hand-rolled workaround; a shipped dependency needs a licence that
suits a commercial game (MIT, BSD, Apache or Unity's own; no GPL or AGPL), an exact pinned version and a record; anything
paid, needing an account or key, or changing the Unity version or the render pipeline is the owner's decision before
anything is installed. Versions move quickly: Addressables went from 2.x to 5.0 inside 2026. So this file holds a
method and dated readings, never a list to trust.

What holds today: audio stays Unity's own behind the seam; text heads toward the string seam (`architecture.md` §4);
the Burst trigger's figures are proposed and uncalibrated; no rebinding and no controller for Act I. The project moves
to Unity 6.7 LTS when it is released: re-read every row of the register then. The Unity 7 alpha is not for the project;
an option that depends on it is tried in a scratch project first.

## 1. The steps

**Before adding a package, or hand-writing a stand-in for one, write a library case and follow these steps.** The case
is `templates/library_case.md`; its outcome updates the register (§2).

1. **Read the version for our editor**, 6000.6.5f1, on the maker's page and, for a Unity package, in what the editor's
   own Package Manager offers: `Editor/Data/Resources/PackageManager/Editor/manifest.json` in the editor install. The two
   disagree: Unity's registry lists Addressables 5.0.0 as `latest`, while 6000.6's Package Manager offers 2.11.2
   (measured). Write the version, the page and the date.
2. **Check the licence** against the standing rule above.
3. **Name the code it replaces**, which goes in the same change, and show the package in use, not only installed. A
   package with nothing to replace waits for its trigger (§2).
4. **Say what it costs**: CI (the Core job builds `Game.Core` with no Unity, `Tools/ci/CoreTests.csproj`, so a Unity
   package never enters Core); replay (anything that times gameplay must run on the game's clock and scheduler, so a
   fight replays from its seed: Engineering §4, `simulation.md`); the layer rules (which assembly may reference it,
   Engineering §1, and whether `Architecture.Tests` must learn it).
5. **Say who decides**: this craft for gameplay tools and free packages; the owner for scope, money, accounts and
   binding-rule changes; screens' and sound's libraries belong to those crafts.
6. **Install it as its own change**: one manifest change at a time. Pin the exact version; `Packages/packages-lock.json`
   is committed with it; record it in `Docs/Project.md`'s package table ("Unity packages"), or under
   `Assets/Plugins/<name>/` with its licence for a non-Unity DLL; say why.

Check: a case exists for every manifest change (`git log -- Packages/manifest.json`), and the register has its row.

**A stand-in is written only after the case says why the package loses.** Never quietly work around a tool that would do
the job better. The case names what the package would do, why ours is better here, and the evidence. Example:
`IlScanner` is kept over NetArchTest and ArchUnitNET because those check only the first of the ten rules, which the
assembly definitions already enforce, and the other nine need opcodes (`ArchitectureTests.cs`). Check: a new
hand-written utility of the kind a package covers (a pool, a tweener, a logger, a serialiser, a container) points to
its case.

**Keep gameplay timing off libraries that own time.** No tween library and no `async` in `Game.Gameplay`: gameplay timing
runs on the game's clock and `TickScheduler` so a fight replays; Unity's `Awaitable` serves the few waits there are (a
scene load, work on another thread). Check:
`rg -n 'async |await |DOTween|PrimeTween|LitMotion' Assets/Game/Gameplay` finds none.

**Check a trigger when a change touches its area.** Each register row's trigger is a measurement or a decision. A change
in the area (loading, text, the camera, a hot loop, sound, networking) reads the row and says whether the trigger is
met; a met trigger becomes a library case, not an install.

**Development tools need no case**, each with its line in `Tools/README.md`:

- Roslynator and .NET's own analyzers, on the Core build first (`Tools/ci/CoreTests.csproj`), one rule at a time, since
  every new warning fails CI (Engineering §9); into Unity only after, because an analyzer DLL in `Assets` must arrive
  with its label and platform settings right (`Assets/Tests/Architecture.Tests/AnalyzerSetupTests.cs`);
- `Measure.Method` from the installed Performance Testing package when a change touches a Gameplay hot path (only
  `Measure.Custom` is used today, `Assets/Tests/Performance.Tests/MonsterStressTest.cs:130-146`);
- BenchmarkDotNet under `Tools/ci` when a profile names a Core hot path (its numbers rank changes on .NET's JIT; they
  are not frame times);
- Stryker.NET outside CI (`testing.md` §5);
- jscpd and Roslyn for the measured sheet, already in use; Meziantou.Analyzer after Roslynator.

**Not without the owner:** SonarAnalyzer (a source-available licence), NDepend (paid), PrimeTween (the Asset Store's
EULA and an account).

## 2. The register

"Read" is the version and where it was read; re-read a row before quoting it as current.

**Candidates with a trigger**

| Candidate | Read (date) | Licence, cost | Replaces | Trigger | Who decides |
|---|---|---|---|---|---|
| Addressables | 2.11.2 offered by 6000.6's Package Manager, bundled, minimum 2.11.2; registry also lists 3.x to 5.0.0 (4 Dec 2026) | Unity's own, free | the serialized `ContentCatalog` reference; three `SceneManager.LoadScene` calls | the game scene's load time or memory fails a budget; content patches without a full build are wanted; or Localization is adopted | this craft proposes; a change to Engineering.md is the owner's |
| Localization | 1.5.13 in the editor's manifest (4 Dec 2026; 1.5.14 on the registry, 5 Nov 2026) | Unity's own, free; brings Addressables | `ModifierText`'s joined fragments, `DisplayName` fields, label literals | a second language is decided (meanwhile the string seam) | the owner (scope) |
| Cinemachine | 6.6.0, a core package, not installed | Unity's own, free | `IsometricCamera`'s follow, smoothing and shake | the first authored camera move (a boss introduction, a cutscene, a blend) | this craft |
| Burst and Jobs | Burst is built into 6000.6; `com.unity.burst` 2.0.0 is a shim (`"type": "shim"`, type forwarders only), resolved as built in (`Packages/packages-lock.json:45-50`); docs in the 6000.6 Manual; Collections 6.6.0, Mathematics 1.4.0 resolved | Unity's own, free | one hot loop at a time, in Gameplay only; Core stays plain C# | the stress test's editor median on the developer's desktop passes 3 ms, or a profile names one loop of ours over 1 ms (proposed, uncalibrated) | this craft; the trigger itself is not yet agreed |
| USS transitions | built in | Unity's own | the one eased value in `BossBar.cs` | UI motion is wanted | screens |
| LitMotion | version not read | MIT, free | the same | UI motion is wanted | screens |
| PrimeTween | 1.5.3 (17 Nov 2026) | Asset Store EULA; an account | the same | UI motion is wanted | the owner |
| FMOD | terms read 4 Dec 2026: Indie (budget under $600k) free under $200k revenue a year, else $2,000 a game; Basic $6,000; Premium $18,000; logo required on every licence (waiver $6,000 or $12,000, none for Indie); credit line; project registered; licence before commercial release, early access included. PoE2 uses FMOD (2,973 `.bank` files in the client) | proprietary; account | `AudioDirector`'s voices and picking, `SoundBank`, `SoundBankTools` | real sound design starts | the owner |
| Wwise | terms read 4 Dec 2026: Indie (budget under $250K) free; Pro from $8,000; Premium from $25,000; Platinum from $45,000; trial non-commercial, 200 media assets; account and registered project | proprietary; account | the same | the same | the owner |
| Networking (Netcode for GameObjects 2.14.0 pre-release on 6000.6; Netcode for Entities 6.6; Unity's GhostObject netcode 7.2.0 needs 6000.7; Mirror; FishNet; Photon Fusion and Quantum; a server on Core) | 5 to 9 Nov 2026 | various | nothing yet | online play is in scope; the server's shape, the library and the order of systems are not chosen; what needs 6000.7 is compared after the 6.7 migration | the owner |
| Input System Actions | 1.20.0 pinned (`Packages/manifest.json:8`); 1.20.1 released for 6000.6 | Unity's own | the direct `Keyboard.current` and `Mouse.current` reads | with input as commands; rebinding and controllers are scope | this craft; the owner for scope |
| Json.NET | 3.2.2, installed (`Packages/manifest.json:10`), used by editor tools | MIT | `JsonUtility` in saves, only if its limits bite | a save needs dictionaries or polymorphism | this craft; a format change is a save-version change |

**Installed tools this craft leans on** (read 4 Dec 2026): Test Framework 1.8.0, Performance Testing 6.6.0, Code
Coverage 1.3.0 (`Packages/manifest.json:14-16`); Microsoft.Unity.Analyzers 1.28.0 (`Tools/README.md:283`); CsCheck 4.9.1
(`Tools/ci/PropertyTests/PropertyTests.csproj:24`).

**Looked at and not adopted.** Do not re-argue one without new evidence, which its case names.

| Candidate | Why not | Revisit if |
|---|---|---|
| A dependency container (VContainer 1.19.0, Reflex 14.4.0) | the bootstrap's hand wiring is a composition root whose `Initialize` order is itself information; a container hides it and adds a thing to police | a second kind of game scene needs the same systems wired differently; first split the bootstrap's wiring by feature |
| UniTask | `Awaitable` is built in; no game code is `async` | Addressables arrives and many loads are awaited together |
| MessagePipe, R3 | they bring UniTask and a container; the job is where an event lives and what it carries | R3 for binding screens is a screens question |
| Unity Behavior 1.0.17 | maintenance only since 1 May 2026; a component per monster that updates itself is what the ticking rule forbids | never for gameplay; monsters' behaviour is data on SPEC-054's model |
| `com.unity.logging` | deprecated beyond Unity 6.2 | no |
| ZLogger | needs NuGetForUnity and several DLLs; build a thin logger instead, its interface in Core | a profile shows logging costing frame time |
| MemoryPack, MessagePack for C#; binary saves | a readable save is worth more than its size in development; a format change is a save-version change | a measured save time or size fails |
| ZString | no profile shows text allocating every frame | one does |
| NetArchTest, ArchUnitNET | they check the first of the ten rules only | no |
| DOTween | its own licence; Pro paid per person | Pro is wanted |

## 3. What this file is not

Not a decision: every "adopt at a trigger" row is a case to write when the trigger is met. Not the seams: those are in
`architecture.md` §4. Not screens' or sound's choices: this craft covers Gameplay's side of each seam.
