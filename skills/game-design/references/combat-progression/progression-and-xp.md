# Progression and XP

XP tables and penalties, the death penalty, the resistance penalty per act, player pools and attributes: the PoE2
readings, how the game takes them, and what to check after a change. The game's current values and field names are
in `Docs/CombatMaths.md` §1 (pools and attributes), §2 (the resistance penalty) and §4 (XP and the death penalty).

## 1. XP

| Rule | Value | Where read |
|---|---|---|
| XP to next level | PoE's table: 525 from 1, 24,297 from 10, 187,025 from 20; 4,250,334,444 total | poe2db's Experience page (0.5); the game's table is the same at all 99 steps |
| Base XP per monster level | 17 (L1), 31 (L5), 120 (L10), 308 (L15), 623 (L20), 1,750 (L30), 8,439 (L50), 34,639 (L70); flat 100,000 for 80–99 | RePoE's PoE2 export, the XP column of its default monster stats. One source: the 80–99 plateau and the kink at 65 are unconfirmed, and the column is a lead to read again in the client |
| Kill XP | base[monster level] × monster XP% × rarity XP × level penalty | PoE's structure; the game copies PoE's XP |
| Monster XP % | = life multiplier (98% of varieties) | computed from Path of Building's monster data |
| Level penalty | safe zone 3 + floor(L/16); beyond it ((L+5)/(L+5+d^2.5))^1.5 | Path of Building's `Build.lua`. PoE1 code copied into Path of Building for PoE2: a PoE1 rule, assumed in PoE2 |
| Effective monster level above area 70 | area − T(area − 70) × 0.06, T(n) = n(n+1)/2 | `Data.lua`; endgame only |
| From character level 95 | × 1/(1 + 0.1(L − 94)) × {0.935, 0.885, 0.813, 0.7175, 0.6} | `Build.lua`; endgame only |
| XP floor | none in code | `Build.lua` (no floor); the game has none either |

**After an XP change** the pacing gate must pass, or the change is logged with the retune (`references/tuning-workflow.md`).
XP-curve changes are the most expensive to retest (Diablo II's lesson: Erich Schaefer, "Postmortem: Diablo II"):
always attach a pacing diff.

## 2. Resistance penalty

None until Act I is completed; −10% for each act completed; −60% in the endgame. Applied on completing an act, not per
area. Fire, cold and lightning only; chaos takes no penalty. (Path of Building's `ConfigOptions.lua` and
`CalcSetup.lua`) Path of Building's list is written for six acts (Act 1 0% … Act 6 −50%, endgame −60%); how PoE2
0.5's four acts plus interludes map onto it is unconfirmed. In the game: `Combat.ResistPenaltyByActsCompleted`,
indexed by acts completed; an act is completed when the character first enters an area of a later act
(`AreaRules.ActsCompleted`), and the penalty stays after going back. Act I quest rewards (PoE2: +10% cold resistance
in Clearfell, area 2) belong to quest design, not to this rule.

## 3. Player pools

- Life 16 + 12/level + 2/Str; mana 30 + 4/level + 2/Int; accuracy 6/level − 6 + 6/Dex; base evasion 7.
  (`combat-progression/poe2-baseline.md` §1) With 11/11/7: life 50 at level 1, 218 at 15.
- **Change pools in the same pass as the monster tables, never alone:** PoE2's hits to die (next line) come from its
  pools and its monster tables together; PoE2 level-1 life is 42–58 against a monster's base hit of ~9. This is an
  inference from the data, not a GGG statement.
- **Naked hits to die against a 1.0 monster's table hit** rise across PoE2's Act 1 (4.6–6.3 at L1 → 8.1–8.7 at L15);
  the game's should rise too. The numbers are computed from the data; "should rise too" is an inference.
- Passive-tree attributes don't exist yet: the passive tree is not built, and `TreeAllowance`
  (`Assets/Game/Core/Progression/TreeAllowance.cs`) stands in for its requirement and damage allowances
  (`Docs/CombatMaths.md` §1). Until the tree exists, every report states the attribute totals its par loadouts
  assume.

## 4. Death penalty

- **PoE2:** the endgame costs XP on death (widely cited 10%, of what is unverified; Omen of Amelioration "prevents 75% of
  Experience loss", poe2db); some arenas exempt (0.2.0). Campaign: a death starts a new instance with the same seed
  (a 2023 statement, may have changed). Bosses reset to full life on death (GGG's 0.2.0 notes).
- **GGG's stated reasons:** death should have real consequences and signal "not ready for the next step" (Mark
  Roberts, through the press); "dying less punitive" by banking rewards (0.5.5).
- **The game:** the campaign takes PoE2's campaign rule: no XP or item loss, and only the boss resets
  (`Docs/CombatMaths.md` §4, the Death penalty row, holds the respawn points). Its spec is not written yet. The
  endgame half is an open design question until the endgame is designed.
- Write the death-penalty spec with `templates/system-spec.md`. Principle G13 (`references/principles.md`): death
  costs time, not the play session.

## 5. Attributes and starting values

The game has Strength, Dexterity and Intelligence, copying PoE2: Str +2 life, Dex +6 accuracy, Int +2 mana, nothing
per level. Requirements on items are in `Docs/ItemMaths.md` §2, on gems in `Docs/SkillMaths.md` §1.

**The game has no classes.** PoE2's spreads (Path of Building's `tree.lua`, every class totals 29): pure 15/7/7,
7/15/7, 7/7/15; hybrid 11/11/7, 11/7/11, 7/11/11.

**Until classes exist:**
- New characters start on **11/11/7** (PoE2's Mercenary), so level-1 life is 50, mana 48, accuracy 66.
- Each par character takes the PoE2 spread nearest its build: a Strength build 15/7/7 (Warrior), a Dexterity
  build 7/15/7 (Ranger), an Intelligence build 7/7/15 (Sorceress). Which characters are par is an open design
  question (`combat-progression/balance-reports.md` §3).
- **Revisit when the game gets its own classes:** each class then takes its own spread, using PoE2's per-class table
  (`combat-progression/poe2-baseline.md` §8) as the baseline.

## 6. Valid ranges

Character level 1–100; area level 1–100 (effective level above 70). XP tables have 100 rows; clamp outside.
