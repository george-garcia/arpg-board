# <system name>

**Domain:** combat-progression / itemization / skills-and-gems / encounters · **Status:** draft / open questions outstanding / agreed (date)

## 1. Purpose
What the system is for and the player-facing promise, in two or three sentences. The decision it forces (`principles.md` G1).

## 2. PoE2 baseline
| Rule | PoE2 0.5 formula / value | Where it was read (Path of Building v0.23.1 file, the client's table and build, or an official post and its patch) |
|---|---|---|

## 3. Our deviations
| Rule | Ours | Reason | Decided (date), or "open question" with a recommendation |
|---|---|---|---|
(None is allowed without a reason. Excluded systems never appear: spirit, charms, PoE2 stun of any kind, armour break,
electrocute, pin, deflection, charges.)

## 4. Data
| GameRules field / content field | Type | Old | New | Migration |
|---|---|---|---|---|
Valid level range and clamp rule.
Today's monsters: if the spec sets a monster rule, how the 27 `Enemy_*.asset` and the six `Boss_*.asset` (out of play; the boss rules' test stand-ins) take it, moved with the rule or in a named content migration. They follow every rule until real monsters replace them.

## 5. Interactions
Damage buckets touched (increased / more / taken); ailments; other systems; the more-ledger row if a more is added.

## 6. Edge cases
Zero and negative values, caps and floors, level 1 and 100, overlapping sources, crits, rarity.

## 7. Acceptance tests (numbers)
| # | Inputs | Expected output | Source of the expectation | Tolerance |
|---|---|---|---|---|

## 8. Reports that must pass
Which reports (`combat-progression/balance-reports.md` §2), seeds, and bands; what is report-only.

## 9. To check in play
Where, with which build, what to feel for.

## 10. Revision log
| Date | Change |
|---|---|
