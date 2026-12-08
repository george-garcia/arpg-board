# Skills at run time: a use's life, and where a new skill's code goes

How a skill is used in the scene today, the one way a new skill or mechanic is added to it, and PoE2's shape beside
ours. Every `path:line` was opened on 4 Dec 2026; re-read a line before quoting it. Numbers here are counts, not
budgets. "ch.03" means `Docs/Reference/PoE2/player/03-skills.md`, and so on for the other chapters.

## 1. A use's life, as built

One `SkillUser` component per actor that uses skills (`Assets/Game/Gameplay/Combat/SkillUser.cs:36`), nine partial files,
its own `Update` as a single object (Engineering §1, "Ticking"). A use runs through these moments; the right-hand column
is the PoE2 moment it stands for (ch.03 §4.3).

| Moment | Ours (path:line) | PoE2 counterpart |
|---|---|---|
| **Asked** | an input reader calls `TryUse(skill, aimPoint, enemyUnderCursor)` (`SkillUser.cs:247`); no command object | a request from the input queue (ch.03 §4.3 step 1; ch.01 §6.1) |
| **Allowed?** | busy, dead, can't act, gem unmet, cooldown, mana for the cost (or a held skill's start cost, `SkillUser.Held.cs:104`), the weapon plan, heat (`SkillUser.cs:249-268`); refusal is one `false` | slot 62 and its checks (step 3) |
| **Snapshot** | the skill is rebuilt and copied into the one `_use` (`SkillUser.cs:269-271`): a tree change mid-use applies from the next use | the action reads its skill instance (ch.04 §2.3) |
| **Cost** | taken at once with `_mana.TrySpend` (`SkillUser.cs:280`); a held use pays as it goes (`SkillUser.Held.cs:236`, `:244`) | now, or over the animation's start (ch.03 §6) |
| **Timing** | use time from `SkillTiming` (Core, `Assets/Game/Core/Progression/Supports.cs:199`); the effect point is `useTime * EffectPoint` (`SkillUser.cs:298`; the field `SkillDefinition.cs:161`, default 0.45) | duration D, a clip chosen by D, the hit at the clip's `contact` (ch.10 §5) |
| **Stats** | a new `StatSheet` copied per use (`SkillUser.cs:305`, off hand `:316`): an allocation per use | the action's stat source (ch.03 §4.1) |
| **Cooldown** | started at the use's start in `SkillCooldowns` (`SkillUser.cs:324`; `Assets/Game/Core/Combat/SkillCooldowns.cs:28`), one ready time per skill, no stored uses | a cooldown vector capped by stored uses, groups (ch.03 §7) |
| **Started** | `SkillStarted` (`SkillUser.cs:337`) for animation; a held skill goes to `BeginHeld` instead (`:329`) | slot 52 OnStartAction |
| **Wind-up** | `Update` turns the user and waits on `GameClock` for the effect point (`SkillUser.cs:396`, `:413-417`) | FrameMove, slot 56 |
| **Effect point** | `Execute` (`SkillUser.cs:431`): a rift is cut whole (`:440`), else `Strike` per hand (`:453`), then `SkillUsed` (`:448`) | slot 247 OnContact |
| **Recovery** | `Update` ends the use at `_endAt` (`SkillUser.cs:427`); a dash moves over it (`:420-425`) | until the animation ends, slot 246 |
| **Cancelled** | `TryCancelForMovement` (`SkillUser.cs:346`) by the rules' `MovingCancelsWindup`/`Recovery`; `Cancel` (`:366`) before the effect point refunds the cost when `RefundCostWhenCancelled` (`:372`; `Assets/Game/Core/Combat/AbilityRules.cs:20`), refunds heat and abandons the cooldown (`:373-375`) | slots 76-84; no refund counterpart found in the client |
| **Ended** | `End` (`SkillUser.cs:383`) clears the use and raises `SkillEnded` | slot 114, once |

**The held use** (charge or channel) runs on its own Core clock, `HeldUseClock`, instead of a wind-up
(`SkillUser.Held.cs:20`): each frame `UpdateHeld` (`:159`) asks the clock for every event due, in order (`RunHeld`,
`:182-190`), and `OnHeld` (`:192`) acts on each: released, hit, tick, follow-up, stopped, ended. That loop is the nearest
thing ours has to PoE2's timeline events, and it is the same pattern the monsters' `ActionClock` uses
(`Assets/Game/Core/Combat/MonsterActions.cs:232`).

**Time.** The use's moments are on `GameClock`; the frame step still reads `Time.deltaTime` in five places of the skill
runtime (`SkillUser.cs:424`, `SkillUser.Held.cs:167`, `SkillUser.Heat.cs:108`, `SkillUser.Beam.cs:264-265`,
`ProjectileSystem.cs:505`). New code reads time through the clock (`architecture.md` §4).

Rules:

- **A use's moments keep their order**: allowed, snapshot, cost, cooldown start, started, effect, ended. A new check
  goes in `TryUse` before the cost is taken, never after: a refused use must leave mana, heat and cooldown untouched
  (`SkillUser.cs:247-338`). Check: a play test that refuses the new check's case and reads mana, heat and `CooldownLeft`
  unchanged.
- **An abandoned use (cancelled before its effect point) undoes what the use took**: cost by the rules' refund flag,
  heat, the cooldown, any count the use advanced (Execution's, `AbandonExecution`). A new mechanic that advances state
  at the start adds its own undo in `Cancel`'s abandoned branch (`SkillUser.cs:369-377`). Check: a play test cancels the
  use before its effect point and reads every counter back.
- **Timed steps inside a use come from a Core clock that yields its events in order** (`HeldUseClock`, the monsters'
  `ActionClock`), so the order is unit-tested without a scene; never from a second ad hoc timer in `Update`
  (`SkillUser.Held.cs:182-221`). PoE2's moments are a timeline's events (ch.10 §3.2), which an ordered clock models.
  Check: a Core test of the clock's event order.

## 2. Shapes and behaviour keys

**Shapes.** `SkillShape` has **11 values** (`Assets/Game/Data/Definitions/SkillDefinition.cs:6-59`: Projectile, MeleeArc,
Chain, Movement, GroundBurst, Beam, Wall, Debuff, Rift, Rain, RainStrip). The one switch is `SkillUser.Strike`
(`SkillUser.cs:468-505`), with Rift taken out before it (`:440`) and Beam inside `Strike` before the switch (`:460`);
`MeleeArc when SpendsHeat` is a case of its own (`:473`). `SkillShape.` is named in 11 files: `SkillUser.cs` 16,
`GemTooltip.cs` 10, `SkillVfx.cs` 4, `ArenaAutopilot.cs` 4, `AudioDirector.cs` 2, `SkillUser.HeldTree.cs` 2, and one each
in `SlashVfx`, `HumanoidAnimator`, `SkillUser.Rift`, `.Rain`, `.Beam` (`rg -c 'SkillShape\.' Assets/Game`). So a new shape
edits the enum, the switch, the tooltip, the autopilot and every view that switches on it.

**Behaviour keys.** A skill tree's node names a behaviour by a string key; code asks `skill.Has(key)` and
`skill.Param(key, name)`. Keys are constants in Core,
`Assets/Game/Core/Progression/SkillTrees/SkillTreeBehaviours.cs` (296 lines): **57 keys** for **12 skills** (Spark Bolt
8; Heat Ray, Pile Driver, Rift Cut 6 each; Arrow Rain, Blight, Cinder Wall, Power Shot, Rending Strike, Slag Blast,
Storm Slash 4 each; Long Draw 3), **55 parameter-name constants**, and the `Implemented` list (`:277-291`). Counted on 4
Dec 2026 (`rg -c 'const string \w+ = "behaviour\.'`). Where the key constants are named, by occurrence:

| Where | Occurrences | Files |
|---|--:|---|
| Gameplay | 188 | `SkillUser.Tree`, `SkillUser.HeldTree`, `SkillUser.Beam`, `SkillUser.Bolts`, `SkillUser.Rain`, `SkillUser.Rift`, `SkillUser` (the partials alias the class as `B`, e.g. `SkillUser.Tree.cs:3`); `LastingUses` 29; `ActiveSkill` 2 (`ActiveSkill.cs:83-84`); `GemTooltip` 6 |
| Presentation | 6 | `GameHud.cs:94-96` (Execution's pips), `SkillVfx.cs:265`, `:620` |
| Data | 1 | `ResolvedSkill.cs` |
| Editor | 71 | the `SkillTreeMigration*` files that write the trees |

## 3. Translation at the edge

The cleanest idea in the runtime: **a skill's keys are read once, where the use is made, and turned into a plain struct
with named fields; the systems below read the struct's numbers, never a key.** The translators today:

| Translator | Struct | Consumer |
|---|---|---|
| `SkillUser.CastRules` (`SkillUser.Tree.cs:28`) | `ProjectileCastRules` (`ProjectileCastRules.cs:13`) | `ProjectileSystem.BeginCast(in ProjectileCastRules)` (`ProjectileSystem.cs:319`), kept on the cast's group (`:117`) |
| `SkillUser.SlagOf` (`SkillUser.Tree.cs:114`) | `SlagTree` | `GroundBursts.Slag` |
| `LastingUses.Wall` / `.Debuff` / `.Blades` (`LastingUses.cs:19`, `:59`, `:84`) | `WallUse` with `CinderTree` (`:38`), `DebuffUse`, `RiftBlades` | `GroundBursts.Raise` (`GroundBursts.Walls.cs:102`), `StatusEffects`, `GroundBursts.CutRift` (`GroundBursts.Rifts.cs:90`) |
| `SkillUser.PlantBurst` (`SkillUser.cs:610-620`) | `GroundBurstAim` | `GroundBursts.Plant` (`GroundBursts.cs:78`) |

Power Shot's split reuses Spark Bolt's fork fields through the same struct (`SkillUser.Tree.cs:56-69`): the struct names
a mechanic, not a skill, so a second skill can drive it. `LastingUses` is a static translator the skills window also
reads (`SkillUser.cs:544`, `:562`), so the use and its tooltip agree.

Rules:

- **A behaviour key is read only in a translator** (`SkillUser`'s partials, `LastingUses`) or in `ActiveSkill`'s
  per-skill state, and turned there into a struct; nothing below `SkillUser` reads a key. Check:
  `rg -l '\b(B|SkillTreeBehaviours)\.[A-Z]' Assets/Game/Gameplay Assets/Game/Presentation` lists no file beyond today's 12
  (the table above); a new one is a fault. Worth making a machine check.
- **The struct names the mechanic** (forks, a burst, a split, a ring), **not the skill**, and its fields are numbers and
  flags in game units; a second skill with the same mechanic fills the same fields (`SkillUser.Tree.cs:56-69`).
- **A new projectile mechanic travels on the cast** (`ProjectileCastRules`, given once to `BeginCast`), not as another
  field on every `Projectile` or another optional parameter of `Fire`. `Fire` already takes 18 parameters
  (`ProjectileSystem.cs:377-380`) and the `Projectile` struct holds per-skill fields. Check: the measured sheet's lines
  added to `ProjectileSystem.cs`; a new `Fire` parameter needs a written reason.
- **Presentation does not read a behaviour key.** It needs what the key changes (a strike count, a reach) in the event
  that shows it (`events-and-seams.md` §3). Today's reads (`GameHud.cs:94-96`, `SkillVfx.cs:265`, `:620`) are debt, not
  precedent. Check: `rg -n 'SkillTreeBehaviours' Assets/Game/Presentation` gains no line.

## 4. Projectiles, ground effects, walls

- **`ProjectileSystem`** (`ProjectileSystem.cs`, 1,511 lines, one class): every fired thing as a struct in one array
  (`Projectile`, `:21`), its own `Update` stepping them backwards, volley leads first (`:503-515`), `Step` the most complex
  member of Gameplay but one (complexity 63, measured). A visual per slot, told through `IProjectileLook` (`:164`, `:444`,
  `:1453`), and it still holds renderers, trails and sparks itself (`:161-163`), which is known debt (`refactoring.md` §5).
- **`GroundBursts`** (`GroundBursts.cs` plus five partials, 1,560 lines): bursts in a `List<Burst>` (`:49`), then one
  partial per ground mechanic: `.Walls` (Cinder Wall), `.Rifts` (Rift Cut), `.Rain` (Arrow Rain), `.Slag` (Slag Blast),
  `.Payoffs` (death payoffs). Its `Update` (`:93-119`) erupts due bursts in planting order, then calls each partial's tick
  **by name** (`:112-116`) and sleeps only when **every** list is empty (`:117-118`). Each mechanic keeps a
  `List<struct>`, no objects.
- **Queries.** An area query fills a scratch buffer grown when full, sorts with `QueryOrder` and skips an actor already
  caught (`GroundBursts.cs:43-50`; `SkillUser.cs:40-48`). An area reaches every body in it: there is no hit cap unless
  the skill's spec states one (the rule is quoted at `SkillUser.cs:40-41`).

Rules:

- **A new ground mechanic is a new `GroundBursts.<Mechanic>.cs` partial** with its own list of structs, its tick called
  from `Update`, **and its list added to the sleep test**. Missing the second leaves a mechanic that stops ticking when
  everything else on the ground is gone (`GroundBursts.cs:112-118`). Check: a play test that runs the new mechanic's
  whole life with nothing else on the ground.
- **An area query in a skill uses the system's own grown buffer, `QueryOrder` and the caught-once list**, never a new
  allocating query, and never a hit cap the skill's spec does not state. Check: `Architecture.Tests`' per-frame
  allocation rule; a crowd play test (more bodies than the buffer's 64) hits all.

## 5. Where a new skill's code goes

A new skill of an existing shape is mostly data: its definition, its gem levels, its tree (`Docs/Content.md` says how
content is added). Code is needed for a **new mechanic**. In order:

1. **The rule** in Core with its tests: the number or the geometry (`RainRules`, `RiftRules`, `PowerShotRules` are the
   models). The numbers come from the spec.
2. **The key**, if a tree node turns it on: a constant in `SkillTreeBehaviours` and its `Implemented` entry.
3. **The translator**: a partial `SkillUser.<Mechanic>.cs` (or a `LastingUses` method when a tooltip must read the same
   struct) that reads the key and fills a struct.
4. **The consumer**: the system below takes the struct. A use's own state goes in that struct, not in new `SkillUser`
   fields.
5. **The events** the look and sound need (`events-and-seams.md`).
6. **The tests** by kind (`testing.md`); the bench's model if the skill is benched (`FightSimulator`, Core).

Rules:

- **One partial per mechanic.** A new mechanic adds a file (`SkillUser.<Mechanic>.cs`, `GroundBursts.<Mechanic>.cs`) and
  touches `SkillUser.cs` only for the switch case and the call. Check: the measured sheet's lines added to `SkillUser.cs`
  and `ProjectileSystem.cs` (a report, no threshold).
- **No content id in code.** Never branch on a skill's id or display name; a look or a rule bound to one skill holds a
  serialized reference to its definition or reads a data flag. Check:
  `rg -n '"skill\.|"enemy\.|\.Id == "|DisplayName ==' Assets/Game/Gameplay Assets/Game/Presentation Assets/Game/Bootstrap`
  finds none (none on 4 Dec 2026).
- **A new shape is a decision, not a recipe step.** It edits the enum, the switch, every view and screen that switches
  on shape (11 files) and every skill asset by migration. Before adding one, check whether the mechanic fits an existing
  shape plus a struct (Arrow Curtain became `RainStrip`, `SkillDefinition.cs:58`). If it does not, write a design note
  first (`templates/design_note.md`) that names PoE2's family for it (§6). Check: `rg -c 'SkillShape\.'` in the diff.

## 6. PoE2's way, and where ours stands

What the client shows (build 0.5.5.10):

- **One action class per skill**: of the 449 action types behind player gems, 225 sit directly on `StandardAction`, the
  rest on a dozen middles (`ActionProjectile` 53, `AreaSpellBase` 29, `MeleeBase` 18, `SlamBase` 18); 893 registered, built
  by name hash from a registry (ch.04 §2, §4).
- **Moments as virtual slots**: 256 on `StandardAction`, 75 named (made, allowed, started, each frame, the animation's
  events, released, interrupted, finished) (ch.03 §4.2 to §4.4).
- **A new object per use**: the creator returns a new action each time; Clone (slot 244) and resume from the server's
  data (slot 134); several alive at once (ch.04 §2.3).
- **The hit is the clip's contact event**: the duration picks a clip by band, the clip is stretched to it, its `contact`
  (a median 0.50 of the clip, per tier 0.43 to 0.64) lands the hit through OnContact (ch.10 §3.3, §5).
- **Client and game classes**: the client builds a client subclass that adds drawing, prediction and resume (ch.04
  §3.4); 71 action types have no client class at all (the server's).

Ours against it, line by line, is `architecture.md` §8. What follows here:

- **Existing skill code does not move toward PoE2's shape inside a feature.** A new skill uses today's runtime by §5. A
  change that restructures `SkillUser`, `ProjectileSystem` or `GroundBursts` is a refactor with its own plan.
- **A new kind of skill** (a new shape, a trigger, a trap, mine or totem wrapper, a cost kind, stored uses) **is
  designed toward the target** in `architecture.md` §8, in a design note, so it does not have to move twice. Costs,
  cooldowns, cancel windows and aim tracking are design: they come from a spec and are never decided in code.

## 7. Two models of "an actor uses a skill", on purpose

The monsters run on the model in `Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md`. A monster's actions are
timelines in data (`MonsterActionTimeline` on the variety), played by `EnemyBrain.Actions.cs` on Core's `ActionClock`
(`MonsterActions.cs:232`): contacts land hits, melee patterns sweep, the aim freezes (`EnemyBrain.Actions.cs:75`, `:81`,
the `ActionBegan` and `ActionEventPassed` events). SPEC-054 §9 lists the stages still to come. The player's skills are
`SkillUser`'s (§1).

- **The two stay two models.** A monster's new ability goes on SPEC-054's model (`MonsterSkillDefinition`, a timeline,
  `EnemyBrain.Actions.cs`); a player skill goes on `SkillUser`; neither borrows the other's runtime, and no new code
  merges them. Shared Core rules (`SkillTiming`, `HitResolver`, the damage maths) are not a "model" and stay shared.
  Check: `rg -n '\bSkillUser\b' Assets/Game/Gameplay/AI` finds only `ArenaAutopilot.cs` (the arena drives the player,
  `:19`, `:72`); `rg -n 'ActionClock|MonsterAction' Assets/Game/Gameplay/Combat` finds none.

Why two on purpose: the monsters' model must be proven first, and the skill specs are written against today's player
shape, which makes merging the highest-risk change of all. The direction it points (a judgement, not a decision):
SPEC-054's ordered clock and data timelines are PoE2's shape for both sides, so a later merge would be the player moving
onto it, not the reverse.

## 8. What not to build on

**New code does not extend what is being replaced or retired**: `EnemyBrain`'s old ability fields and `BossBrain`
(`Assets/Game/Gameplay/AI/BossBrain.cs`, retired into skills by SPEC-054 §4), `SkillVfx` and the placeholder `*View`
classes, and the old `AreaGenerator` rooms. A fix to keep the game playable is fine; a new feature on them is not.
Check: the measured sheet's lines added to `BossBrain.cs`, `SkillVfx.cs`, `AreaGenerator*.cs`; a change that grows one
says why.

What is safe to build on: `SkillUser`'s use moments (§1), the translators (§3), `ProjectileSystem`'s cast groups,
`GroundBursts`' partials, `Combat` as the one place a hit lands (`Combat.cs:138`), `StatusEffects`, and Core's
`SkillTiming`, `SkillCooldowns`, `HeldUseClock`.

In web terms: `SkillUser` is a reducer with one big `switch (action.type)`, and the translators are selectors that turn
loose state into the props a child component needs. It breaks on time: a use is not one dispatch but a process spread
over frames, which is why PoE2 gives each use its own object.
