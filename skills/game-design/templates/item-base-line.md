# Item base line: <class> (<defence type or weapon kind>)

The form for one class's whole line of bases, from its first drop level to its last. Numbers come from PoE2's formulas
(`references/itemization/poe2-item-baseline.md` §1) unless a deviation row says otherwise. The rules for making a line
are in `references/itemization/bases.md`.

| Field | Value | Source / reason |
|---|---|---|
| Class and slot | e.g. body armour (`ItemType.Chest`, `EquipSlot.Chest`) | |
| Defence type or weapon kind | armour / evasion / energy shield / hybrid; or physical / caster / ranged | |
| Base-stat formula | e.g. armour = 37.2 + 7.06 × drop level (body); × slot factor; × 0.55 a pure value on a hybrid | the `itemization/poe2-item-baseline.md` §1 row, and the Path of Building file it is read from |
| Weapon line (weapons) | DPS = a + b × drop level; attack time; crit; range; damage split; two-hander or ranged factor | `itemization/poe2-item-baseline.md` §1; `itemization/item-budgets.md` §3 |
| Bands | campaign (normal) / advanced / expert, and the drop levels in each | PoE2's band edges and PoE2's base density (`itemization/bases.md` §1 step 2) |
| Requirements | level = drop level; attributes = linear in level by class (state the line) | `itemization/poe2-item-baseline.md` §2 |
| Implicit | none / the implicit and its range | `itemization/bases.md` §3 (PoE2 has none on campaign armour) |
| Movement penalty | none / −x% | `itemization/bases.md` §3 (PoE2's) |
| Archetypes inside the line | e.g. a high-crit and a high-damage sword at the same band | `itemization/bases.md` §1 step 4 |
| Excluded features | none of: spirit, charms, stun buildup, armour break, electrocute, pin, deflection, charges | `references/principles.md` |

## The line

| Base id (`item.<class>.<name>`) | Name | Drop level | Band | Base stats (computed, whole numbers) | Requirement (level / Str / Dex / Int) | Implicit | Drop weight |
|---|---|---|---|---|---|---|---|

Show the working for one row in a line under the table (the formula with the drop level put in).

## Deviations from PoE2

| Row | Ours | PoE2 | Reason | Status: a deliberate deviation (its reason recorded), or an open design question (with a recommendation) |
|---|---|---|---|---|

## Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Formula | every row recomputed from the formula | equal after rounding | fix the row |
| Gaps | drop levels | no gap wider than PoE2's density (`itemization/bases.md` §1 step 2) | add or move a base |
| Old saves | former ids | every parked base keeps its id at drop weight 0 | restore the id |
| Feeds combat | the base's stats in the par loadout | survivability and time-to-kill reports run (information only until real builds) | report |
