# Boss spec: <boss id> (<title>)

One boss (`references/encounters/bosses.md` EB1–EB15). Our boss, our name and look; PoE2's Act 1 bosses give the model
and the nearest numbers only. Numbers on `monster-numbers.md` (Rarity: unique). The boss's fantasy is an open design
question: state it with a recommendation before anything is built on it.

| Field | Value | Source or reason |
|---|---|---|
| What the fight teaches (EB1) | | G3, G19 |
| Nearest PoE2 boss row (EB2) | | the client's `monstervarieties.datc64` and the build read |
| Life, damage, XP before the unique row | | |
| Unique row | ×29 life, ×0.65 damage, +750% XP | PoE2's rows (`MonsterUnique1/2/5`), which the game keeps for bosses |
| Resistance and weakness (EB11) | | G9 |
| Expected fight length | an open design question, with a recommendation (EB8) | |
| Deaths on a first attempt | about two, intent only (EB7) | |

## Moveset (EB3; one row a skill; shapes per `references/encounters/telegraphs.md`)

| Skill | Phase | Nearest PoE2 skill row, kind and table (ET2a) | Shape and size (m) | Delay (s) | Cooldown (s) | Damage share, type | Avoidable? Blockable? (ET1: an unblockable one has its tell) | Decision it forces | Telegraph (placeholder) |
|---|---|---|---|---|---|---|---|---|---|

## Phases (EB4)

| Phase | Starts at (an open design question, with a recommendation) | Stance, form or weapon | What changes |
|---|---|---|---|

## Base states (EB5)

Life bar; intro (proximity trigger); door (1 force field until death / 2 never reopens); arena or roaming; one or
several bosses; drop delay; checkpoint.

## For level design (EB6)

| Input | Value |
|---|---|
| Fight's kind | walled / open / shrinking / corridor |
| Largest telegraph radius (m) | |
| Charge length (m) | the stat set's `shield_charge_extra_distance`, `skill_maximum_travel_distance` (ET2b) |
| Longest hazard (s) and where it lands | Act 1's bosses 10–30 s (ET6) |
| Move speed | |
| Summons and where they enter | |
| A phase that moves arenas | |
| Rim props the fight uses | |

## Loot (EB10)

The unique row, its own mods and how they stack (stated, checked by the loot report), its first-kill guarantee, any
targeted pool and its drops-per-hour test.

## Excluded (EB12)

No heavy stun, stun bar or scripted stun beat; nothing from the excluded mechanics (`references/principles.md`).

## Today's bosses

None of today's monsters is a boss: the six `Boss_*.asset` are out of play, the boss rules' test stand-ins. Say which
of them, as a stand-in, moves onto this spec's rule for its tests, and how.

## Acceptance (one pass/fail table)

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
