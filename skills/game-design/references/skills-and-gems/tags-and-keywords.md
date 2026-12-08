# Tags and keywords: the rules, the weapon tags, how supports fit

The rules for a skill's tags and player-facing keywords, the game's weapon tags, how a support's fit is judged, the
combo tags and the hidden provenance tag. PoE2 readings are from Path of Building for PoE2 v0.23.1 (`src/`).

## 1. The tag rules

1. **Families stay separate:** what the skill is (delivery, shape), weapon, element, ailment, timing, provenance
   (Triggered), and the state at the hit. The game's `Tags` already groups them this way
   (`Assets/Game/Core/Stats/Tags.cs`, a 64-bit mask; new tags take unused bits, never by renumbering).
2. **A tag promises a mechanic the skill honours,** so a support never fits and then does nothing.
   Test: for every tag a support requires, the skill has a behaviour the support changes.
3. **A tag a support or node adds is a buff,** budgeted like one: every tag something rewards is a hidden
   power axis.
4. **Fit is judged on the skill's own tags.** In the game, "Fit is judged against the skill's own tags: a support
   never makes another fit" (`Assets/Game/Core/Progression/Supports.cs`); added tags still join the final tags.
   **PoE2 differs:** a support's added types can make another fit, and Path of Building loops until no
   more are accepted (`Modules/CalcActiveSkill.lua`). Keeping the game's rule removes an order-dependence abuse class
   and is the recommendation. The game differs from PoE2 here on purpose until the support redesign
   (`Docs/SkillMaths.md` §5, Fit); taking PoE2's loop is an open design question: state it as a question with a
   recommendation, never as a settled default.
5. **Tags shown to players are keywords: one name, one meaning.** This is Mark Rosewater's lesson for Magic: The
   Gathering, applied to the game by inference. Prefer names players know (Projectile, Pierce, Chain, Bleed, Reload).
   Internal tags players never reason about stay off tooltips.
6. **Every keyword that something else rewards adds interactions nobody planned** (Rosewater again): the skill
   sweep ranks the top skill–node–support combinations per skill, and each tag a tree node may add widens
   that search, so tag-adding nodes are few and budgeted. This is an inference.
7. **Consistency is the goal of gem tags.** GGG has said so in the 0.3.0 patch notes (Rake lost Travel).

## 2. The weapon tags

| Class | Tag today | Bit | Notes |
|---|---|---|---|
| Wand | `Wand` | 23 | Chaos Bolt is the wand's basic attack, not tagged by weapon (`Skill_ChaosBolt.asset`: Spell, Projectile, Chaos) |
| Sword (1H, 2H) | `Sword` | 16 | one tag for both; PoE2's two-hand-only sword gems need a hand condition, not a tag |
| Maul | `Mace` | 18 | a maul is a two-handed mace; no one-handed mace base exists |
| Bow | `Bow` | 24 | |
| Arm cannon | `ArmCannon` | 27 | "a hit from an arm cannon: a weapon tag like `Bow`" (`Tags.cs`), in `AnyWeapon`; the cannon's weapon tag is `Iron \| ArmCannon` (`ItemType.cs`); `SkillDefinition.Shoots` reads Bow or ArmCannon; Cannon Shot's `AllowedWeapons` is ArmCannon (`Skill_CannonShot.asset`) |
| (not a weapon) | `Ranged` | 11 | PoE2's ranged attack: an attack that fires projectiles (Bow Shot, Cannon Shot, Power Shot), set by the skill, never by the weapon, never on a spell (`Tags.cs`) |
| (parked) | `Axe`, `Dagger`, `Claw`, `Spear`, `Staff` | 17, 19–22 | kept for old saves and tests, no new content |
| (unused) | `Crossbow` | 25 | no base uses it; the cannon isn't a 1:1 crossbow |
| (removed system) | `Flesh`, `Iron` | 12, 13 | from the removed affinity system |

All from `Tags.cs`. The cannon has its own weapon tag, and bit 11 kept its number and took PoE2's meaning, so a
modifier with condition `Ranged` scales bow and cannon attacks and nothing else, `Projectile` those and projectile
spells, `ArmCannon` the cannon's alone. Content and saves store bits (`SkillDefinition.TagBits`), so no bit is ever
renumbered.

## 3. How supports fit today

- `RequiresAny` (at least one), `RequiresAll` (every), `Excludes` (none), `ExclusiveGroup` (one per behaviour), and no
  duplicates on one skill (`Supports.cs`). These are Unreal's Any / All / No tag queries.
- PoE2's equivalent is `requireSkillTypes` / `excludeSkillTypes` / `addSkillTypes` with postfix AND / OR / NOT, and one
  support per `gemFamily` on a skill.

## 4. Combo tags (the fixed list)

- PoE2 0.5 counts, over 400 skill gems in Path of Building's gem data: Payoff 25, Conditional 19, Remnant 14,
  Detonator 10, Staged 8, Merging 4, Hazard 4; the Duelist (pre-1.0) adds Trigger and Sustained.
- The game's list takes only the ones it will honour, each with one meaning (rule 5), e.g. **Setup** (leaves a ground
  effect, debuff or object), **Payoff** (consumes or reads one), **Detonator** (sets off an object). A name enters the
  list with the combo rule (`skills-and-gems/combos-and-triggers.md`; `Docs/SkillMaths.md` §7, Combo rule), and only on
  skills in a combo.
- A tag reading a debuff names the debuff (Bleeding, Chilled), from the ailments the game has only
  (`Docs/CombatMaths.md` §3).

## 5. Hidden tags and provenance

- `Triggered` (bit 8, `Tags.cs`) is the provenance tag the trigger rule needs ("Triggered skills can't
  trigger").
- PoE2 adds `Triggered` to triggered skills and keys "cannot support triggered skills" on it (seen on Second Wind's
  tooltip in GGG's ExileCon 2023 footage).

## 6. Checks for every spec

- Every tag on the skill names the mechanic it honours (rule 2).
- Every tag a support, node or item adds is in the skill's budget line (rule 3).
- Weapon tags are among the five classes' (§2); a parked tag only for an old save.
- Player-facing tags are keywords with one meaning (rule 5).
- A new tag, keyword or mechanic names the existing one it couldn't be: shared keywords over class-only ones (XC7;
  no "steel charges").
