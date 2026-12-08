# The order of a hit

PoE2's hit pipeline as Path of Building for PoE2 v0.23.1 computes it, with the game's own order beside it where it
differs. Use it when writing any system spec that touches damage, and to answer "which step does X apply at".

The "Where read" column names Path of Building's file (`CalcOffence.lua`, `CalcDefence.lua`, `CalcSetup.lua`,
`CalcPerform.lua` and `Data.lua` are in `Modules/`, `Misc.lua` in `Data/`). The game's current constants, field names and tests for
each step are in `Docs/CombatMaths.md` §2 (hits and defences) and §3 (ailments); the last column here says only
whether the game follows the step.

## 1. Player hits a monster

| # | Step | Formula | Where read | The game |
|---|---|---|---|---|
| 1 | Base damage | weapon damage per hand (attacks); skill base damage (spells) | `CalcOffence.lua` base damage block | same |
| 2 | Added damage | `+ added × addedDamageEffectiveness`, then `× skill damage %` | `CalcOffence.lua` `calcDamage` inputs | same (`FlatDamageIsAddedAtTheSkillsEffectiveness`) |
| 3 | Conversion | skill conversion first, then global; Physical → Lightning → Cold → Fire → Chaos; total > 100% scaled down; whole percents | `CalcOffence.lua` conversion table | same order, once from the base; one conversion table, not PoE2's skill-then-global pair |
| 4 | Gain as extra | from each type's **post-conversion** amount | `CalcOffence.lua` gain block | same |
| 5 | Sum per final type | — | — | same |
| 6 | Increased and more | `round(sum × (1 + ΣINC/100) × ΠMORE)`, modifiers of the **final type only** (plus `ElementalDamage` for fire/cold/lightning) | `CalcOffence.lua` `calcDamage` (`typeFlags = 0`) | same |
| 7 | Double / triple damage | expected multiplier `1 + P(double) + 2·P(triple)` | `CalcOffence.lua` | not in the game |
| 8 | Crit | separate crit pass; `× (1 + bonus)`, bonus +100% base | `Misc.lua`; `CalcSetup.lua` | same |
| 9 | Average | `(min + max)/2`; lucky `min/3 + 2max/3` | `CalcOffence.lua` | the game rolls a whole number in range (§4) |
| 10 | **Store the pre-mitigation hit for ailments** | per type, non-crit and crit | `CalcOffence.lua` | same: an ailment starts from the hit, a crit's from the crit hit |
| 11 | Monster mitigation | physical: `DR = clamp(PDR + A/(A + 10·hit), −100, 75)`; elemental/chaos: resistance (exposure included) clamped to [−200, max], then penetration that **stops at 0** | `CalcDefence.lua`; `Data.lua`; `CalcOffence.lua` | same |
| 12 | Damage taken | `× (1 + ΣINC taken) × ΠMORE taken`: shock, curses | `CalcOffence.lua` | same shape (`DamageTakenAndShockMultiplyTheHit`) |
| 13 | Average with crit | `hit × (1 − c) + crit × c`; c = crit chance × hit chance (crits need the accuracy roll) | `CalcOffence.lua` crit block | the game rolls crit independently; a crit's second accuracy roll is not built |
| 14 | Hit chance | spells 100%; attacks `clamp(round(1.25A/(A + 0.3E)), 5, 100)`, accuracy × distance falloff (none to 2 m, −90% at 9 m); × (1 − enemy block) | `CalcDefence.lua`; `CalcOffence.lua`; `Data.lua` | same |
| 15 | DPS | average × hit chance × speed | `CalcOffence.lua` | the combat meter |
| 16 | Ailments | from step 10's stored hit against the monster's threshold (`combat-progression/ailments.md`); DoTs then take the monster's resistance (no penetration) and DoT-taken modifiers | `CalcOffence.lua` | same, but freeze's buildup (`combat-progression/ailments.md` §5) |

## 2. Monster hits the player

| # | Step | Formula | Where read | The game |
|---|---|---|---|---|
| 1 | Evade | `clamp(round(1 − 0.95E/(E + 4A)), 5, 100)` hit chance; evade ≤ 95%; applies to every hit except red-flash boss skills (0.3+) | `CalcDefence.lua`; `Misc.lua`; GGG's 0.3.0 patch notes | same; monsters' spells can be evaded, ground damage never; no red-flash skills yet; evasion uses entropy (§4) |
| 2 | [Deflection] | — | — | excluded |
| 3 | Block | base max 50%, hard cap 90%; frontal arc 210°; all non-red-flash hits | `Misc.lua`; `Data.lua`; GGG's 0.3.0 patch notes | max 50%, every hit; no arc |
| 4 | Enemy crit | `+30%`, × (1 − evade) | `Misc.lua` | same (`Docs/CombatMaths.md` §4, monster critical strike) |
| 5 | Damage taken as | shift table | `CalcDefence.lua` | not in the game |
| 6 | Resistance | `1 − (res > 0 ? max(res − pen, 0) : res)/100` | `CalcDefence.lua` per type | same |
| 7 | Armour | `min(90%, A/(A + 10·D) + PDR)` on the **pre-resist** physical hit D | `CalcDefence.lua`; `Misc.lua` | same |
| 8 | Taken modifiers | flat taken, then INC/MORE taken | `CalcDefence.lua` | same shape |
| 9 | Pools | ES (chaos ×2, nothing bypasses) → [mana via Mind over Matter] → life; 0.5 adds Runic Ward | `CalcDefence.lua`; GGG's 0.5.0 patch notes | ES then life, chaos ×2; no Mind over Matter or Runic Ward |
| 10 | Stun | the game's PoE1-style chance-to-stun, kept (`combat-progression/ailments.md` §8) | — | the game's own |
| 11 | Ailments on the player | threshold = 50% of max life | `Misc.lua`; `CalcSetup.lua` | same |
| 12 | Recovery | ES 12.5%/s after 4 s; mana 4%/s; leech | `Misc.lua`; `Data.lua` | same; leech keeps the game's own rates (`Docs/CombatMaths.md` §2) |

## 3. Rules the order implies (each is a test)

- **R-H1** Ailments never see the target's armour or resistance; they see the attacker's pre-mitigation hit (step 10).
  Test: an ignite from a 100 fire hit on a 75%-resist monster burns from 100, then the burn takes 75%.
- **R-H2** Penetration only affects hits, never DoTs, and never pushes resistance below 0. Exposure is the only way below
  0 and affects both. Test: 30% pen on a 20% resist monster gives 0%, not −10%. (`CalcOffence.lua`)
- **R-H3** Exposure applies before the cap, so on a monster at 90% with a 75% cap, −20% exposure leaves it at 70%, not
  55%. (`CalcPerform.lua` adds a BASE resist mod; the cap clamps the sum)
- **R-H4** Armour uses the hit before resistance; the 90% (player) and 75% (monster) cap covers armour plus flat PDR.
- **R-H5** A crit's ailments use the crit hit (+100% included): a crit doubles ignite and shock chance, a crit's freeze
  buildup and an ignite's damage. Nothing extra. (`CalcOffence.lua`)
- **R-H6** Converted damage takes only its final type's modifiers; gain as extra is taken after conversion.

## 4. The game's differences in the order

- Hits are whole numbers rolled in range; Path of Building averages. Deliberate: the game rolls, Path of Building
  estimates.
- DoT ticks every 0.5 s with fractions carried (PoE2: the server tick), and evasion uses entropy (Path of Building
  doesn't model it). Both differ from PoE2 and are kept for now; whether to keep them is an open design question
  (`Docs/CombatMaths.md` §2).
