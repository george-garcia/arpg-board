# Balance maths

The arithmetic a designer needs to predict a change before running a report: curve shapes, effective HP and time to
kill, damage-reduction forms, increased against more, valid level ranges and quick predictions.

## 1. Curve shapes

- **PoE2 monster stats compound** (geometric growth per level; Path of Building's `Data/Misc.lua` tables): life
  +16.9%/level over 1–15, +10.4% over 15–30, +7.8% 30–45, +6.6% 45–65, +8.9% 65–85 with ×1.25 steps at 70, 75, 80.
  Damage +8.4% over 1–15, falling smoothly to ~3% by 60–85, never stepping.
- **Player base stats grow linearly** (life +12/level). The gap is closed by gear, gems and passives, so itemization
  must deliver compounding power.
- **Linear area scaling** has falling per-level growth: life +30% at 1→2, +6.1% at 14→15. Against PoE2's tables such
  a model tracks the damage curve within ~7% to area 15 and falls 42% behind on life. The game scales monsters by
  PoE2's tables (`Docs/CombatMaths.md` §4), not linearly.
- **Sawtooth difficulty** (Ian Schreiber, *Game Balance Concepts*, "Level 7: Advancement, Progression and Pacing"):
  difficulty jumps on entering an area, player power climbs through it, a boss spikes it, a power reward follows. New
  areas on a slightly increasing curve. Big rewards spaced apart.

## 2. Effective HP and time to kill

```
hits to die       = pool / mitigated hit                          (PoB NumberOfDamagingHits)
total hits        = hits to die / (1 − not-hit chance)            (evade, block)
EHP               = total hits × incoming hit
seconds to die    = total hits × monster attack time / action speed   (PoB default 0.7 s)
EHP vs one type   = life / (1 − resistance); 75% → ×4; 70% takes 1.2× what 75% takes; 50% takes 2×
TTK (seconds)     = monster life / (player DPS × hit chance × (1 − mitigation))
```
This is Path of Building's model (the survival section of `CalcDefence.lua`). PoB's "typical monster hit" is 1.5 ×
the damage table spread over five types (chaos 40% of each); bosses ×4, pinnacle ×8 (`Data.lua`). **PoB's
convention, not GGG data.**

## 3. Damage-reduction forms

| Form | Formula | Behaviour | Who |
|---|---|---|---|
| Hit-relative | A / (A + k × hit), k = 10 | strong against small hits, weak against slams; half reduction at A = 10 × hit | PoE2 (Path of Building's `Data.lua`) |
| Level-relative | % fixed by area level | same % against every hit; tunable per area | Last Epoch 2020 (Eleventh Hour Games, "Overhauling Defenses in Last Epoch") |
| Flat | hit − armour × absorption | strong against many small hits; inflates away | Grim Dawn (a community reading) |
| Capped resistance | 1 − res, cap 75%, penalty by act | steepest EHP lever | all three |

Armour table, k = 10 (k = 5 second, for comparison): 100 armour stops 50% / 67% of a 10 hit, 9% / 17% of a 100 hit;
1000 armour stops 50% / 67% of a 100 hit. **Slams are armour's counter by design**: keep brutes' heavy hits
readable.

## 4. Increased against more

- Increased sums once per final type; each more multiplies. A new +30% increased is ×1.30 on nothing, ×1.15 on
  +100%, ×1.075 on +300%. A 30% more is always ×1.30.
- Stacked mores: 5 × 30% = ×3.71; 8 × 30% = ×8.16; 8 × 50% = ×25.6. **Damage inflation is set by how many independent
  more slots a build can stack, not by any single number.**

### The more-ledger (rule M1)

Every source of "more" (support, skill-intrinsic, unique, ailment like shock's taken bucket) is a row in the ledger:
id, value, condition, level band, bucket. A report computes the largest product one build can reach per level band. A
new more source without a ledger row is a blocking fault in a spec. The ceiling per band belongs to skills and gems
(`skills-and-gems/power-budget.md` §5); where none is set, the report prints the product with no pass or fail. The
ledger itself is this skill's inference from other games' multiplier problems, not a PoE2 rule.

### Base value rule (M2)

A mechanic that scales damage does something at zero investment (crit +100%, shock 20%, exposure 20%): the first
point spent never multiplies zero. (The lesson of Diablo IV's 1.2.0 patch.)

## 5. Valid level ranges (rule V1)

Every formula that takes a level declares its range and clamps outside it; its tests check both ends. Diablo IV's
defence curve broke against level-200 bosses and needed a level-100 clamp (Blizzard has said so). The game's tables:
1–100.

## 6. Quick predictions (use before running a report)

- Life × k on monsters → TTK × k, XP unchanged unless XP% follows life (in this game it does:
  `combat-progression/progression-and-xp.md` §1), pacing unchanged per kill but slower per minute.
- Monster damage × k → hits to die ÷ k (before armour's hit-size effect: armour gets weaker as k grows).
- Player life × k → hits to die × k.
- Armour factor 5 → 10 → physical damage taken rises: at A = hit, DR 17% → 9%.
- Resistance penalty −10% at 75% capped → damage taken ×1.4 (from 25% through to 35%).

## 7. What GGG said about scaling at ExileCon 2026

- **Player damage exponential, defences linear:** "player damage grows exponentially, whereas player defenses grow
  linearly. That means monsters have to do the opposite. And that means that if a monster hits another monster past the
  early game, it's going to tickle. Minions have completely different damage scaling under the hood". The same shape
  as §1's curves; it is why monster-on-monster damage needs its own scaling (Nightmare's shades "scale like totems").
- **Crit at 100% is just more damage:** "You just have an increased damage versus a crit damage, they mean the same
  thing"; 1.0 caps the practical chance near 60% by taking it off the tree. A note for §4: a crit layer is only a
  separate multiplier while the chance stays well below 100%.
- **The tree multiplies items:** "the tree is supposed to always be multiplicative with your items" (heard from an
  automatic transcript, not verified against the recording). For the passive tree's budget beside the damage
  allowance (`Docs/CombatMaths.md` §1).
