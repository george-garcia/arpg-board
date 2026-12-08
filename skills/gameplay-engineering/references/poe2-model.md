# PoE2's model: how PoE2 builds it, and how to hold ours against it

What Path of Exile 2's client shows of how it builds a player, a skill, a buff, a stat, an item and a line of text, and
how to use that as the yardstick for our code. The reading itself is `Docs/Reference/PoE2/player.md` and its ten
chapters under `Docs/Reference/PoE2/player/` (cited here as "ch.03 §4" for `player/03-skills.md` section 4), its ledger
of differences `player-ledger.md` (lines L-001 to L-106) and `player-split.csv`. Monsters are
`Docs/Reference/PoE2/monsters.md` and `Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md`. This file summarises
and points; the pages hold the detail.

Every address and count here is build 0.5.5.10's, read on 4 Dec 2026. After a new client build, run
`python Tools/poe2/player_census.py --check` and `python Tools/poe2/poe2_census.py --compare` before relying on one; a
reading of 0.5.5.10 counts only while its file is unchanged.

## 1. Using PoE2 as the yardstick

- **Find the counterpart first.** Before designing a new kind of thing (a system, a component, a timed effect, a skill
  behaviour, a saved field, a seam), find its PoE2 counterpart in `player.md` §2's chapter table (`monsters.md` §8 for a
  monster). Write down the chapter and section, the file, table or address it names, and the build.
- **Work down the source order and stop at the first step that answers**: the committed reference and its ledger, then
  the installed client read now, then Path of Building for PoE2 v0.23.1 for a formula, then captures. A reading the
  reference marks as inferred or provisional is a lead: read it again.
- **Read what the reference lacks now.** Do not leave "someone should read X" behind. Record a new reading with its file
  and build.
- **Copy names, formats, rules, numbers, code and methods; never an asset.** Check:
  `rg -n "Content.ggpk|.ggpk|.dat64" Assets/` finds none.
- **Where a design needs something only the server holds**, say so ("not readable: server", with the chapter), build
  ours from the nearest client reading or from Path of Building for a formula, and say plainly that the choice is
  inferred. Never present a server behaviour as read.
- **Where two chapters disagree on a count**, quote the chapter that read it in code and name the other. Example: ch.05
  §1 counts 191 client buff classes; ch.09 §2 quotes 193 from the monsters reference.

## 2. Objects: three tiers

PoE2 builds every object the same way (`player.md` §3; ch.01 §2, §4, §5):

- **a component class in code**, registered by name, with a shared per-type description and a per-object instance, and
  a client half beside the shared one (`Client<Name>`);
- **a type file** (`.ot` for game objects, `.it` for items, `.ao` for what draws) listing components and their settings,
  inheriting from parents (`extends`, mixins allowed); a key a component does not know is a load error;
- **a table row** that gives one variety its numbers (`characters`, `monstervarieties`, `baseitemtypes` and the per-kind
  tables). A player class is a `characters` row registered in code as a type over the abstract `character.ot`; an item is
  a `baseitemtypes` row on an `.it` type, each kind's numbers in its own table (ch.06 §2 to §5).

The counts suggest the rule (an inference from the counts, not something GGG states): code owns verbs, data owns nouns
and numbers. 61 + 41 component names serve 8,325 object and 277 item types; 893 action classes serve 964 action rows.

What follows for ours:

- **Start every task by asking which tier it is**: a new row (a definition asset), a new setting on a definition (a
  field and its migration), or a new verb (a class). Most PoE2 content is a row with no code. A change that writes a
  class where a row would do says why. The measured sheet's "new public types" row is the first number to look at.
- **Map the tiers this way when reading ours**: an object type is a prefab plus its definition (a prefab variant is
  `extends`); a component description is the Core data a definition bakes into (example:
  `Assets/Game/Data/Definitions/MonsterTypeDefinition.cs:35`, `Bake()`); a component instance is a Gameplay part on the
  actor; the client half is Presentation.
- **A new definition validates its own fields at load** and refuses an unknown or impossible value, as PoE2's component
  refuses an unknown key. Check: the definition's validation test.

## 3. A player skill: one action class, a new object per use

What PoE2 does (ch.03 §1, §4; ch.04 §1 to §5; `player-actions.csv`):

- the chain `skillgems` → `gemeffects` → `grantedeffects` → `activeskills` → `actiontypes` → a registry that finds a class
  by a 16-bit hash of the action type's name (902 registrations, 773 distinct classes);
- two bases, `Action` and `StandardAction`; behaviour sits in virtual slots named by moment: start, each frame, the
  standard event, contact, finish, channel release, resume;
- nearly one hand-written class per skill, on a dozen shared middles (projectiles 121, melee 47, area spells 45, slams
  35, auras 34); any skill becomes a trap, mine or totem through shared wrappers;
- a new action object per use, cloneable, several alive at once, rebuilt from the server mid-use;
- no class holds a number: each asks its stats at its moments.

Ours: every skill runs in one `SkillUser` (nine partial files) through `switch (definition.Shape)` at
`Assets/Game/Gameplay/Combat/SkillUser.cs:468`, the shape an 11-value enum
(`Assets/Game/Data/Definitions/SkillDefinition.cs:6`); a use allocates its sheet at `SkillUser.cs:305`. The player's
skills and the monsters' new model are two models on purpose (`skills-runtime.md`).

- **Design a new skill behaviour as if it were an action class.** Name its PoE2 action type and the middle class it sits
  on (`player-actions.csv`'s `vtable` and base columns), list the moments it acts at, and keep its per-use state in one
  place a second simultaneous use would not overwrite. "One use at a time" is the difference most likely to bite
  triggers and detached parts (a judgement, not measured).
- **A skill's code reads every number from its stats or its definition at the moment it acts; it holds none as a
  constant.** Check: `rg -n "[^0-9a-zA-Z_.][0-9]+.[0-9]+f" Assets/Game/Gameplay/Combat --glob "SkillUser*.cs"` on the
  changed lines finds no new literal a designer would tune.
- **Allocate nothing per use on the hit path, even where PoE2 allocates an object per use.** PoE2's per-use object is a
  shape to copy; its allocation is not. A per-use object is pooled or a struct. Check: the stress test's garbage figure.
- **Cost, cooldown and channel follow PoE2's records when a skill needs them**: a 14-field cost record paid now or over
  the animation's start, stored uses and shared cooldown groups, a channel's start cost from its minimum time (ch.03 §6,
  §7, §9). Their numbers come from the maths pages and specs; their structure is this craft's.

## 4. One buff model

What PoE2 does (ch.05 §1 to §5, §7, §8, §12, §13): a `buffdefinitions` row (3,218 rows; its merge rule is a column, 16
modes in use), an instance in the owner's one `Buffs` list (source, time left, rate, stacks, values), and a class only
where the row names an implementation (191 of 416 implementations have a client class). The server adds and removes
every buff (messages 0x1eb to 0x1ed); the client runs timers at a rate it computes (floored at 0.25) and a buff's stats
never enter the client's stat container. Ailment buildup is four meters on the `Actor` (heavy stun, freeze, electrocute,
pin), filled per hit and decayed per frame. Charges are buff rows.

Ours: one component holds ailments, stun, heavy stun, snare, marks and a skill debuff as fields
(`Assets/Game/Gameplay/Combat/StatusEffects.cs:13`), and Onslaught is its own class
(`Assets/Game/Core/Combat/Onslaught.cs:8`). That stays as built until one container is designed (`architecture.md`).

- **Specify a new timed effect as its PoE2 row first**: the `buffdefinitions` row it copies, its merge mode, its category
  (which time stats scale it, ch.05 §4), its stats, and whether its row names an implementation. Add code only for what
  the row cannot say.
- **Keep a timed effect's add and remove in one Gameplay place a server could own, and its display apart from it.**
  Check: `rg -n "StatusEffects" Assets/Game/Presentation` shows reads, never writes.

## 5. Stats are the join

What PoE2 does (ch.02): one flat vocabulary of 27,299 integer stats (the code checks the count at start-up, §4), the
operation and the condition spelt in the stat id (§2); each fighting object's stats are a tracked container of
per-source contributions, removed by source (§5, §6.1); 4,492 virtual-stat calculators recompute incrementally in a
fixed dependency order, gated by context flags (§7, §8); a skill's container is a child of its owner's (§11.1); locality
is a flag on the stat (`IsLocal`, `IsWeaponLocal`, hand aliases; §10, ch.06 §8). On the client an object's totals are the
server's (§9.4).

Ours is described in `stats-and-modifiers.md`: about 122 float ids, a modifier of stat, op and tags, evaluated on every
read, the character's sheet rebuilt when dirty, a skill's sheet a copy of its user's.

- **Express a new number as a stat before a field or a flag.** Anything a skill, item, buff or passive could change is a
  stat, as every PoE2 number is. A definition field is for what nothing scales.
- **When content copied from PoE2 names a stat id, map it once at import** to our id, op and tags, in one place, with
  the PoE2 id kept as provenance (the `PoE2Source` fields, e.g.
  `Assets/Game/Data/Definitions/MonsterTypeDefinition.cs:16`). Check: `rg -n "PoE2Source" Assets/Game/Data/Definitions`
  shows the field on every imported definition.
- **Name a modifier's source when it is added** if anything may need to remove it alone (a buff ending, an item
  unequipped), as PoE2's container keys each contribution by source. Today the struct has no source field; see
  `stats-and-modifiers.md`.

## 6. Supports: an expression over skill types, to a fixed point

PoE2 (ch.03 §3.3, §3.4, §8): a support's fit is a postfix AND/OR/NOT expression over 290 skill types, re-run until the
types that fitting supports add have settled; duplicates are kept out by an exclusivity key; the merged stats are the
server's. Ours: three masks (`Assets/Game/Data/Definitions/SupportDefinition.cs:16`, `:18`, `:20`) over `Tags`
(`Assets/Game/Core/Stats/Tags.cs:17`), checked once.

- **A change to how supports fit is checked against the fixed point**: a support that adds a type must be able to make
  another support fit. Check: a Core test with two supports where the second fits only through the first's added type.

## 7. Text is data keyed by stat ids

PoE2 (ch.07 §2, §5, §9): a line is a whole sentence in a `.csd` description keyed by stat ids, its variant chosen by
conditions on the values, values kept in game units and converted at print by a named function, lines in the file's
order, all-zero prints nothing, and ids and numbers cross the network, never text. Ours builds English from fragments in
code (`Assets/Game/Core/Items/ModifierText.cs:283`, `BuildStatNames`).

- **Add no new sentence fragment to `ModifierText`.** A new line's text follows ch.07 §9's ten points. Check:
  `git diff origin/main -- Assets/Game/Core/Items/ModifierText.cs` adds no fragment string. The rule for wording until
  text is data is in `events-and-seams.md`.

## 8. A use times itself, and the animation follows

PoE2 (ch.10 §4, §5): a player's action computes its duration, the clip whose duration band holds it is chosen and
stretched exactly to it, and the hit is that clip's contact event (a median 0.50 of the clip; 0.43 to 0.64 by speed
tier). The timelines' events (contact, `LockCancelling`, `StartTargetUpdate`, `Move`) are the gameplay timing. Monsters
run the other way: the action takes its animation's length (`monsters.md` §3). Ours: the hit lands at a fixed fraction
(`Assets/Game/Data/Definitions/SkillDefinition.cs:161`, `EffectPoint = 0.45f`; used at `SkillUser.cs:298`), and
presentation fits its clip to it.

- **Gameplay owns a use's timing as data** (duration, contact, cancel and aim windows). Presentation picks and stretches
  a clip to it and never decides when the hit lands. Check: `rg -n "Animator|AnimationClip" Assets/Game/Gameplay` finds
  no read that times a hit.

## 9. Input is a request

PoE2 (ch.01 §6.1; ch.08 §4): input becomes a request: a skill key with an entity id or a ground cell (messages 421 to
429), a move direction, a weapon swap. Never a position, a time or a result. It is sent and, unless in lockstep, run
locally at once. Ours acts on components directly (`Assets/Game/Gameplay/Commands/PlayerSkillInput.cs`,
`ClickToMoveInput.cs`); the queue is one slot with stored aim (`Assets/Game/Gameplay/Actors/QueuedPress.cs:7`), which is
PoE2's shape.

- **A new input reaches Gameplay as a request shaped like PoE2's** (what, at whom or where), never as a device read
  below the input reader. Check:
  `rg -n "UnityEngine.InputSystem|Input.Get" Assets/Game/Gameplay --glob "!**/Commands/**"` finds no new file. On 4 Dec
  2026 it found three known exceptions: `Gameplay/Actors/PlayerFlasks.cs:3`, `DodgeRoll.cs:5`, `DodgeRoll.Sprint.cs:3`.

## 10. Time

PoE2 (ch.08 §2, §3): lockstep (the world steps on 33 ms server frames, queued and played faster when behind) or
predictive (steps on the drawn frame); simulation and interpolation are separate steps; pause is the server's message.
Ours: one static clock over `Time.timeAsDouble` (`Assets/Game/Gameplay/AI/GameClock.cs:25`), every tick on the drawn
frame, pause by `Time.timeScale` (`Assets/Game/Bootstrap/GameBootstrap.cs:577`).

- **Read time only through the clock in new code**, and say in a design whether the rule would differ under 33 ms
  frames. Check: `rg -n "Time.(time|deltaTime|timeAsDouble|timeScale)" Assets/Game/Gameplay Assets/Game/Core` adds no
  line; on 4 Dec 2026 it listed 28 lines in 14 files, the clock among them.

## 11. The server's half and the client's

PoE2 (ch.09 §2, §3; `player-split.csv`): the client holds every table bar 15, every type's shared and client halves, the
action classes and all presentation, and predicts. The server holds the AI, every roll, the hit's verdict and damage,
every buff's add and removal, object creation, instances, quest flags, passive points, XP and every persistent store.
The rule the evidence draws (ch.09 §2, an inference): what the client lacks is a roll whose seed it must not know,
anything economic, anything persistent, and the AI.

The game is online on PoE2's standard: what PoE2's client does not hold runs on our server. Today ours holds all of it
on the player's machine: the save (`Assets/Game/Core/Saving/CharacterSave.cs`), crafting
(`Assets/Game/Core/Items/Crafting.cs`), drops (`Assets/Game/Core/Items/DropOdds.cs`), the AI (`Assets/Game/Gameplay/AI/`).
SPEC-054 already rules "Core stays server-ready". No server shape, library or date is chosen.

- **For a new system or rule, find its row in `player-split.csv`** and note which side PoE2 runs it on. A rule the server
  holds there is built so that it could run without Presentation and without trusting a client value.
- **Never make a rule depend on something the PoE2 client receives rather than computes** (an object's stat totals, a
  skill's merged stats, inventory sizes, the server's frames; `player.md` §5) in a way a client copy could not be
  corrected.
- **Randomness a server would hold draws from its own named stream**, never one a view or a client prediction draws
  from. Check: the determinism hashes (`testing.md`).

## 12. The term map: PoE2's word, ours, same or different

"Same" means the same shape; "different" means a ledger line in `player-ledger.md` and a row in `architecture.md`'s
difference table.

| PoE2 | Ours (file) | | Ledger |
|---|---|---|---|
| object type (`.ot`), `extends` | prefab built from code + its definition; prefab variant | similar | |
| component (shared half), per-type description, per-object instance | Gameplay part; Core data baked from a definition (`MonsterTypeDefinition.cs:35`) | similar | |
| a fighting object's components (Life, Stats, Buffs, Pathfinding, Actor, Player) | one `Actor` with typed parts (`Assets/Game/Gameplay/Actors/Actor.cs:18`) | different | L-001 |
| `client { }`, `Client<Name>` | Presentation | same in role | L-044 |
| table row | definition asset (`GameDataAsset.cs`) | same | |
| `characters` row, `PlayerClass`, `player_class` | none (`Core/Progression/CharacterState.cs` holds the level) | missing | L-002, L-008 |
| `grantedeffects` / `activeskills` (a monster's) | `MonsterSkillDefinition` (`Data/Definitions/MonsterSkillDefinition.cs:12`) | same | `monsters-ledger.md` |
| `actiontypes` row + registered action class | `SkillShape` (`SkillDefinition.cs:6`) + switch (`SkillUser.cs:468`) | different | L-024, L-038, L-039 |
| an action object per use | `SkillUser`'s fields, one use at a time; a sheet per use (`SkillUser.cs:305`) | different | L-031, L-040 |
| moment: contact | `EffectPoint` fraction (`SkillDefinition.cs:161`) | different | L-025, L-100 |
| cost record; stored uses; cooldown group | one mana number; one ready time | different | L-026, L-027, L-034 |
| `triggerstats`, Triggerable/Triggered | none | missing | L-037 |
| skill type (290) | `Tags` (`Core/Stats/Tags.cs:17`) | similar | L-029 |
| support fit expression, fixed point | three masks (`SupportDefinition.cs:16`) | different | L-028, L-032 |
| stat (int, op and condition in the id) | `StatId` + `ModifierOp` + `Tags` (`StatId.cs:254`, `Modifier.cs:28`), float | different | L-016, L-017 |
| tracked container, contributions by source | `StatSheet`; `CharacterStats` rebuilt when dirty (`CharacterStats.cs:7`) | different | L-012, L-013 |
| virtual-stat calculator, dependency order, context flags | `StatSheet.Evaluate` per read (`StatSheet.cs:162`) | different | L-014, L-019 |
| skill container, child of owner's | a copy (`Supports.cs:168`) | different | L-015 |
| `IsLocal`, `IsWeaponLocal`, hand aliases (on the stat) | `AffixScope` (on the line; `Core/Items/AffixScope.cs:7`), `LocalFold.cs` | different | L-018, L-056, L-057 |
| `buffdefinitions` row + instance + optional class | `StatusEffects` fields per mechanic (`StatusEffects.cs:13`); `Onslaught` class | different | L-045, L-048 |
| buildup meters on the Actor | heavy stun for the hero only | different | L-053, L-054 |
| `bufftemplates` (monster auras) | `MonsterAura` enum and table (`Core/Combat/MonsterAura.cs`) | different | L-046, L-047 |
| `.it` type + `baseitemtypes` + per-kind tables | one flat `ItemDefinition` (`ItemDefinition.cs:9`); `ItemType` enum | different | L-055, L-062 |
| named inventories, sizes from the server, weapon sets | `EquipSlot` 12 slots; a fixed grid | different | L-005, L-059, L-061 |
| stat description (`.csd`) | `ModifierText` fragments (`Core/Items/ModifierText.cs:283`) | different | L-066 to L-080 |
| request (421 to 429), predicted | direct calls (`PlayerSkillInput.cs`) | different | L-009, L-089 |
| action queue, one slot, stored aim | `QueuedAction` / `QueuedPress` | same shape, narrower | L-004 |
| dodge roll as a starting skill | `DodgeRoll` component (`Actors/DodgeRoll.cs:21`) | different | L-003 |
| stance (Actor state) | Presentation only (`HeroAnimator.cs`) | different | L-006 |
| server frame, lockstep or predictive | `GameClock` (`GameClock.cs:25`), `TickScheduler` per drawn frame | different | L-081 to L-085 |
| pause as a message | `Time.timeScale` (`GameBootstrap.cs:577`) | different | L-086 |
| evasion counter per defender, seeded from ids | float counter from a random start (`Core/Combat/HitResolver.cs:272`) | different | L-082, L-087 |
| the server's save, rolls, AI, quest flags, XP | `CharacterSave.cs`, `Crafting.cs`, `DropOdds.cs`, `Gameplay/AI/`, `Core/Quests/` | different | L-091 to L-096 |

## 13. What is read and what is not

**Read** at 0.5.5.10: the ten chapters' subjects, each with its scripts in `Tools/poe2/player_read/` (`player.md` §1,
§2).

**Not readable, because only the server holds it** (`player.md` §7, ch.09 §5). Name it so a design says what ours is
built from instead:

- the merge of supports, items, passives and buffs into an object's and a skill's stats (ch.02 §15, ch.03 §12);
- the per-minute cost drain; whether a cost is deducted; trigger firing and energy (ch.03);
- every buff's add and removal, and most merge modes' meaning beyond the rows (ch.05);
- 71 action types with no client class, meta and trigger skills among them (ch.04, "What it leaves");
- the AI, every roll, the hit's verdict and damage, the server frame's length when it changes (ch.08, ch.09).

**Needs a capture, not a static read**: how `networking_type` reaches the world. The client builds the instance world in
lockstep and no path to another mode was found (ch.08 §2). A capture settles it; never infer the mode from the code
alone.

**Readable, not reached yet**: the enemy bar's freeze, electrocute and pin updates (ch.05), the `characters` table's
unnamed columns (ch.01), a reader of `canonical_stat` (ch.07), message names (none in the client; ids by number, ch.08
§6).
