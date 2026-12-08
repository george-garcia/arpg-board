# Monster numbers: <monster id> (<display name>)

The numbers sheet for one monster. Numbers only: behaviour, telegraphs and pack roles go in `monster-spec.md`
(bosses: `boss-spec.md`), filled beside this sheet. Every multiplier is against the level tables
(`combat-progression/monster-scaling.md`), never an absolute number. Today's temporary monsters follow these rules
too, each taking its nearest PoE2 variety's numbers.

> **Armour and evasion are multipliers of PoE2's tables** (`MonsterTables.Armour/Evasion`), like life. The asset
> holds its level-1 armour and evasion, 3 × and 24 × its type's share, and `MonsterRules.Profile` grows them by the
> tables.

| Field | Value | Reason |
|---|---|---|
| Id / content asset | `enemy.<id>` / `Enemy_<Id>.asset` | |
| Archetype | fodder melee / fast swarm / ranged / caster / summoner or support / brute or elite / on-death hazard / gap-closer; boss | `encounters/archetypes.md` EA1 |
| Areas and area levels | | |
| Decision it forces (G1) | | |
| Life multiplier | | PoE2 Act 1 range 0.6–2.5, median 1.2 |
| Damage multiplier | | PoE2 Act 1 0.6–2.7; bosses 2.5–5.0 |
| Attack time / move speed | | G4: fast means fragile |
| Notice range (`AggroRange`) | 10.5 m unless its nearest PoE2 variety says otherwise | PoE2's `MinAgroRange` (the client's `monstervarieties.datc64`, read at build 0.5.5.8; 105 for most monsters, 35–70 for those that start hidden: `Docs/CombatMaths.md` §4); name the variety |
| Range once aware (`AggroRangeMax`) | 10.5 m unless its nearest PoE2 variety says otherwise | PoE2's `MaxAgroRange` (105 for most, 135–300 for bosses); it gives up beyond the larger × 1.5 |
| XP % | = life multiplier unless a reason is given | |
| Damage-type split | phys / fire / cold / lightning / chaos % | |
| Armour / evasion multiplier | × PoE2's armour and evasion tables | its PoE2 type's `Armour` / `Evasion` share (`monstertypes`); round(table × share) (Path of Building's `CalcPerform.lua`; note above) |
| Energy shield | its life × its type's `EnergyShieldFromLife` share, taken off its life | converted, not added (`CalcPerform.lua`) |
| Accuracy | the table's (32 at level 1) | `CalcSetup.lua` |
| Resistances | fire / cold / lightning / chaos | G9: identity, not uniform |
| Ailment threshold multiplier | 1 (default) | |
| Freeze-threshold multiplier | 1 (normal) / 6 (unique boss) | `combat-progression/ailments.md` §5 |

## Attacks
| Attack | Share of damage | Type | Wind-up (s) | Avoidable? (red flash) | Heaviest hit % of par life at its area level |
|---|---|---|---|---|---|

## Rarity
Magic / rare / unique: which multipliers apply (`combat-progression/monster-scaling.md` §4; the magic and rare life
and XP multipliers rest on RePoE's exports, a lead to read again in the client).

## Expected numbers against the par characters (from the reports, never by hand; `combat-progression/balance-reports.md` §3)
TTK per rarity; hits to die from its heaviest hit.
