# Events and seams: what Gameplay offers Presentation

What crosses from Gameplay to Presentation today (events, two interfaces, reads), which system owns each kind of event,
the seams for screens, effects, sound, text and input, and the event rules to follow now. `Docs/Engineering.md` §1
binds: "Presentation listens to Gameplay events and shows them ... Gameplay never calls into Presentation". The rules
below add practice on top of it. Counts were taken on 4 Dec 2026 with the commands shown; re-run a command before
quoting its figure.

## 1. What crosses the seam, counted

**Events.** `rg -o '\bpublic event\b' Assets/Game/<layer> -g '*.cs' | wc -l`:

| Layer | Public events | Files | Notes |
|---|--:|--:|---|
| Gameplay | **125** | 32 files, 19 types | 80 declared `Action<...>`, 45 `System.Action<...>`: all positional delegates, no payload type |
| Presentation | 25 | 13 | its own (menus, panels: `MainMenu`, `EscapeMenu`), heard by the bootstrap |
| Core | 4 | 2 | |
| Data, Bootstrap, Diagnostics | 0 | | |

Gameplay's by type (partials together): `GroundBursts` 22, `EnemyBrain` 14 (12 in `EnemyBrain.cs`, 2 in
`EnemyBrain.Actions.cs:75,81`), `SkillUser` 13, `PlayerProgression` 10, `ProjectileSystem` 10, `EnemySpawner` 9,
`CombatEvents` 8, `PlayerQuests` 7, `BossBrain` 7, `AreaTravel` 6, `AreaGenerator` 5 (four partials), `Actor` 4,
`LootSystem` 3, `StatusEffects` 2, and one each on `DodgeRoll`, `ManaPool`, `PlayerFlasks`, `GroundHazards`,
`TownPortalInput`.

**Interfaces Gameplay declares and Presentation fills**, called by Gameplay: `IProjectileLook` (`Show`, `Hide`,
`ShowWeight`: `Assets/Game/Gameplay/Combat/IProjectileLook.cs:10-21`), found on each projectile visual
(`ProjectileSystem.cs:444`), and `IPointerBlocker` (`Assets/Game/Gameplay/Commands/IPointerBlocker.cs:6`), filled by
`CharacterPanel`. These are the only Gameplay-to-Presentation calls, and they go through Gameplay's own types, so the
layer test (`LayersOnlyUseTheLayersBeforeThem`, `Assets/Tests/Architecture.Tests/ArchitectureTests.cs:272`) passes.

**Subscriptions**, a regex count (`rg '\.[A-Z]\w* \+= [A-Za-z_(]'` and its `-=` twin, numeric lines dropped; it also
counts Presentation's own events, so treat it as a trend, not an audit):

| Where the `+=` is | `+=` | `-=` | Lambdas | Files |
|---|--:|--:|--:|--:|
| Presentation | 159 | 150 | 6 | 51 |
| Gameplay | 40 | 29 | 8 | 18 |
| Bootstrap | 29 | 24 | 6 | 3 |

The pattern a view follows: subscribe in `Initialize`/`Awake`/`OnEnable`, unsubscribe in the matching
`OnDestroy`/`OnDisable` (`SkillVfx.cs:150` and `:183`; `GlacialBloomVfx.cs:37` and `:56`; `AudioDirector.cs:54` with its
subscriptions at `:71-86` and `OnDestroy` at `:89`; `CharacterPanel.cs:54-55` and `:90-91`). The lambdas that can never be
removed sit in the spawner (`EnemySpawner.cs:342-345`) and the bootstrap (`GameBootstrap.cs:206`, `:210`, `:220`,
`:446-447`, `:451`); all die with the scene, which reloads on every area change.

## 2. Which system owns an event

- **The system that decides what happened declares the event and raises it after its state has changed**: a skill took
  effect (`SkillUser.SkillUsed`, raised at the end of `Execute`, `SkillUser.cs:448`), a burst was planted
  (`GroundBursts.Planted`, raised after the burst is in the list, `GroundBursts.cs:87-89`).
- **`CombatEvents` is the one shared hub**, for what any hit can cause: `ActorDamaged`, `ActorDied`, `HitAvoided`
  (`Assets/Game/Gameplay/Combat/CombatEvents.cs:13-17`); five more on it belong to one skill each (`Ruptured`, `Burst`,
  `Spread`, `RotBurst`, `Withered`, `:20-28`).
- **Many events are one skill's**, on the system that runs it: Arrow Rain's eight (`GroundBursts.Rain.cs:92-109`, up to
  seven positional values, `:97`), Rift Cut's four (`GroundBursts.Rifts.cs:64-70`), Cinder Wall's three
  (`GroundBursts.Walls.cs:74-78`), Slag Blast's three (`GroundBursts.Slag.cs:77-81`), the projectiles' `Banked` to
  `SplitOff` (`ProjectileSystem.cs:182-227`).
- **Many emitters, one subscription**: the spawner re-raises each monster's telegraphs and buffs when it first makes the
  monster (`EnemySpawner.cs:342-345`, inside the "made, not pooled" branch, so a pooled monster is not subscribed
  twice), so views subscribe once to the spawner; per-monster events (`ActionBegan`, `Staggered`) are taken by that
  monster's own animator.

Rules:

- **A new event is declared on the system that decides the thing it reports, raised after the state it reports has
  changed, and never raised by Presentation into Gameplay.** Check: `LayersOnlyUseTheLayersBeforeThem`; the raise order
  is read by eye.
- **An event something any hit can cause goes on `CombatEvents`; an event of one mechanic goes on the system that runs
  that mechanic**, beside its other events, and is named for the moment (`BladePlanted`, `WallGone`), not for a screen.
- **When a system owns many short-lived emitters** (monsters, walls), **it re-raises their events once, wired where the
  emitter is made, never where it is taken from a pool**, so views subscribe to the owner once
  (`EnemySpawner.cs:333-346`). Check: a play test that pools and reuses an emitter and counts one call a raise.

## 3. What an event carries, and why a view should not read back

Today the payloads are positional and some are thin, so **views read back** into Gameplay while handling an event:
`SkillUser.LastAreaScale` (`SkillUser.cs:125`, documented "for its visuals"; read at `SkillVfx.cs:257`, `:263`, `:621`,
`SlashVfx.cs:34`), `SkillUser.UsingExecution` (`SkillUser.Tree.cs:24`, "for its look and the tests"; read at
`HeroAnimator.cs:208`, `SkillVfx.cs:259`, `GameHud.cs:336`), `SkillUser.Bursts` (`SkillUser.cs:121`, "for their looks";
`SkillVfx.cs:218-219`), `GroundBursts.TreeOf(id)` (`GroundBursts.Walls.cs:81`; `GroundSkillView.cs:198`), and behaviour
keys read in Presentation (`GameHud.cs:94-96`, `SkillVfx.cs:265`, `:620`). Several events pass a shared snapshot or buffer
with "read it at once" in their summary (`SkillUser.cs:129`, `:133`; `SkillUser.Rain.cs:22`).

PoE2 does this through the action's timeline: presentation events ride the same clip as the gameplay events (Sound
29,621, EffectPack 1,695, ParticleEffect 491 and the rest, `Docs/Reference/PoE2/player/10-animations.md` §3.3), so the
look is timed by the moment that caused it.

"A view never reads back" is a target, not yet a rule of Engineering.md (`architecture.md` §4). Moving the existing
events to typed payloads touches 44 subscriber files and is a planned refactor. For new events:

- **A new event carries everything its views need at that moment** (where, how big after area scaling, which skill as
  its definition, the damage type, the outcome), so no view needs a new property on the system. A property added "for
  its visuals" is not added again. Existing read-backs stay until that refactor. Check: a new public property on a
  Gameplay system whose summary says "for its look", "for its visuals" or "for the screens" is a fault
  (`rg -n 'for (its|their) (look|visuals)' Assets/Game/Gameplay` gains no line; 11 lines on 4 Dec 2026).
- **A payload that is a shared snapshot or buffer says "read it at once" in the event's summary**, and no subscriber
  stores it past the handler; a new event prefers values or a small struct to a shared buffer (`SkillUser.cs:129-134`).
  Check: a subscriber field typed `ResolvedSkill` or `Vector3[]` set inside a handler is a fault.
- **A new event with more than three values takes one `readonly struct` passed `in`** (named fields, no allocation), not
  a longer positional `Action<...>`. Existing events keep their shape. Positional signatures of six and seven values
  (`GroundBursts.Rain.cs:92`, `:97`) break every subscriber when one value is added (reasoned from the signatures, not
  from a recorded breakage). Check: the IL scanner's allocation rule still passes.
- **Every `+=` in Presentation has its `-=` in the matching teardown** (`Awake`/`OnDestroy`, `OnEnable`/`OnDisable`,
  `Initialize`/`OnDestroy`); Presentation never subscribes a lambda to a Gameplay event. Check: in the diff, `+=` and
  `-=` per file match; a lambda on a Gameplay event in Presentation is a fault.

## 4. Screens

What is built: a panel **acts** by calling Gameplay (`_progression.Equip`, `.Craft`, `.TakeNode`), the allowed
direction; it **redraws** on the owner's change event (`PlayerProgression.Changed`,
`Assets/Game/Gameplay/Progression/PlayerProgression.cs:41`; heard at `CharacterPanel.cs:54`, `InventoryPanel.cs:110`,
`GemVendorPanel.cs:40`; `PlayerQuests.Changed` at `QuestRewardPanel.cs:41`) and then reads state directly. There is no
view-model seam, and a skill's tooltip text is built in Gameplay
(`Assets/Game/Gameplay/Progression/GemTooltip.cs`, 517 lines).

- **A new screen acts through a Gameplay method with plain values and redraws on its owner's change event** (marking
  itself dirty), never by polling Gameplay state every frame. A new kind of change gets its own event on the owner (the
  model: `OnslaughtChanged` split from `Changed` so it does not mark the save dirty, `PlayerProgression.cs:44-46`). This
  craft covers the Gameplay side (what the event says, what a screen may call), not the screen itself. Check: a
  screen's `Update` that reads a Gameplay system without a dirty flag is a fault.

## 5. Effects

Every effect view today is a placeholder to be replaced, and CPU particle layers are to move to VFX Graph (Engineering
§10). What effect views are known to need from events first: the skill's id on impact and explosion; damage type, crit
and direction on a hit; an ailment applied and ended; wind-up start.

- **A new effect-facing event carries the moment's facts** (where, size, direction, damage type, the skill's definition,
  crit), **never a colour, an asset or a look choice.** An effect view is a placeholder under Engineering §10 and is
  not extended into a framework. When an effect needs a value, add the value to the event, not a property the view
  reads. Check: `rg -n 'Color|Material|Gradient'` on the new event's signature finds none.

## 6. Sound

One class plays every sound: `AudioDirector` (`Assets/Game/Presentation/Audio/AudioDirector.cs`, 369 lines), with
sixteen subscriptions at `:71-86` and a boss's seven at `:311-317`; it picks a clip and a pitch with `UnityEngine.Random`
(`:227-229`), which Engineering §4 allows for cosmetic randomness in Presentation. Gameplay names no `AudioSource`,
`AudioClip` or sound (`rg -n 'AudioSource|AudioClip|SoundBank|Sfx\.' Assets/Game/Gameplay` finds none). PoE2 uses FMOD:
2,973 `.bank` files in the client, and its animations carry Sound and SoundParam events on the action's timeline
(`player/10-animations.md` §3.3). Audio middleware is not chosen; Unity audio sits behind `AudioDirector`
(`libraries.md` has FMOD's and Wwise's terms).

- **Gameplay never names a sound, a clip or a bank.** An event a sound needs carries the parameters a sound designer
  would wire (the surface, who, how hard, how many), so FMOD, Wwise or Unity audio can sit behind `Presentation/Audio`
  unchanged. Check: the `rg` above finds none; the layer test.

## 7. Text

Item and modifier lines are built by `ModifierText`, in Core (`Assets/Game/Core/Items/ModifierText.cs`, 327 lines),
called from `ItemTooltip` (Core) and `GemTooltip` (Gameplay). It joins English fragments in code: stat names from enum
identifiers (`:11`), increased/reduced and more/less by sign with `Math.Abs` (`:79`, `:81`), plurals by `== 1` (`:124`,
`:128`), a `+` by `Signed` (`:110`), patched with `.Replace` (`:38`, `:48`). PoE2 holds every line as a whole sentence in
data, keyed by stat ids, picked by conditions on the values, its values in game units converted at print time by a
named function (`player/07-text.md` §2, §5, §9). The fourteen ways ours differs are L-067 to L-080 in
`player-ledger.md`; text from data is the target.

- **Until text is data**: new wording is added as a case of `ModifierText`'s switch keyed by its `StatId`, a whole
  phrase per case, with no new `.Replace` patch on another case's output and no new string building in Gameplay or in a
  per-frame path. Each new case is one more line for the later move, so it stays one case per stat. The wording itself
  comes from design. Check: `rg -c '\.Replace\(' Assets/Game/Core/Items/ModifierText.cs` does not grow (5 lines on 4 Dec
  2026).

## 8. Input

No `InputAction` is used: the one asset, `Assets/Settings/Input/InputSystem_Actions.inputactions`, is named by no game
code (`rg -l 'InputAction\b|InputActionAsset' Assets/Game` finds none). Devices are polled directly: in Gameplay **18
lines, 22 reads** of `Keyboard.current`/`Mouse.current` in six files (`ClickToMoveInput.cs` 6 lines, `PlayerSkillInput.cs`
5, `DodgeRoll.cs` 3, `KeyboardMoveInput.cs` 2, `TownPortalInput.cs` 1, `PlayerFlasks.cs` 1), and seven Gameplay files
import `UnityEngine.InputSystem` (those six and `DodgeRoll.Sprint.cs`); in Presentation 27 reads in 20 files, each
window its own key. Input components call `Mover`, `SkillUser.TryUse` and `DodgeRoll` directly; the one command-like
record is `QueuedAction` (`Assets/Game/Gameplay/Actors/QueuedAction.cs`). PoE2: a key becomes a request (skill key,
entity or ground cell) in an action queue (`player/01-character.md` §6.1, `player/08-time-and-network.md` §4).

- **A window's own key (open, close) stays in that window, in Presentation. A key that changes the game** (move, use,
  drink, roll, travel) **is read only by an input reader in `Gameplay/Commands/`** and reaches the system as a call with
  plain values. Rebinding and a controller are not in scope. Check:
  `rg -l 'Keyboard\.current|Mouse\.current' Assets/Game/Gameplay` gains no file outside `Commands/` beyond today's
  `DodgeRoll.cs` and `PlayerFlasks.cs`.

## 9. Elsewhere

The ticking seam (Presentation's objects never register with Gameplay's scheduler or draw from its dice) is in
`architecture.md` §4 and `simulation.md` §7. Where an event's payload values come from in a use is `skills-runtime.md`
§3. The headless proof as built is `SkillSweepArenaPlayTests.PresentationOffMovesNoReading` (switched off, not removed).

In web terms: Gameplay's events are an event emitter that UI components subscribe to in a mount effect and unsubscribe
from in its cleanup; "the event carries everything" is "the event object carries the data, the listener does not call
back into the store". It breaks on cost: these fire many times a frame on hot paths, so a payload is a value or a
struct, never a new object per raise.
