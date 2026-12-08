# Monster spec: <monster id> (<display name>)

Behaviour, readability and pack role for one monster (the encounters domain, `references/encounters/`). Its numbers go
on `monster-numbers.md` beside it. Every rule named is in `references/encounters/archetypes.md`, `references/encounters/telegraphs.md`, `references/encounters/packs.md` or
`references/encounters/monster-modifiers.md`. A spec with an empty row is not finished; "none" with a reason is an answer.

| Field | Value | Source or reason |
|---|---|---|
| Archetype (EA1) | fodder melee / fast swarm / ranged / caster / summoner or support / brute or elite / on-death hazard / gap-closer | |
| Nearest PoE2 variety (EA2) | `Metadata/Monsters/…` id | the client's `monstervarieties.datc64` and the build read; Path of Building's `Data/Spectres.lua` |
| Decision it forces (EA3, G1) | | |
| Pack roles (EP1) | drawn member / leader / additional member; which packs | |
| PoE2 tags it carries (EM3) | `melee`, `ranged`, `caster`, `allows_additional_projectiles`, `*_affinity`, … | the variety's `Tags` |
| Movement tag (EM5) | `very_slow_movement` / `slow_movement` / `medium_movement` / `fast_movement` (with `very_fast_movement`) | the variety's `Tags`; gates the speed mods |
| Category (EA2) | Humanoid / Beast / Undead / Construct / Demon / Eldritch | `monstercategories`, exactly one |
| Power (EM16) | about 1 (strong 2–3, weak 0.5), with its reason | sets a kill's flask charges |
| Body size (EA6) | `ObjectSize` and metres | |
| Speed × life against PoE2's Act 1 median (EA4) | | flag above 2× |
| Areas and act table row (EA10–EA11) | | variant or composition if a third area |
| Waking (dormant, alert) | | |
| Reads asleep / what wakes it (EA9) | only for a monster disguised as dressing | |

## Attacks (ET1–ET6)

One row an attack, every column filled.

| Attack | Nearest PoE2 skill row, its kind and table (ET2a) | Shape | Size (m; PoE2 units; the stat set's radius, reach or distance, ET2b) | Wind-up or delay (s) | Cooldown (s) | Damage share and type | Avoidable? (marked if not) | Reacted or learned (ET5) | Telegraph: animation, ground mark (a placeholder, ET9) |
|---|---|---|---|---|---|---|---|---|---|

## Hazards it leaves (ET6)

| Hazard | Surface (`groundeffecttypes`) | Size | Duration (the casting skill's `base_skill_effect_duration`; an open design question with a recommendation: Act 1's regular hazards 4 s, ET6) | Damage | Reads by |
|---|---|---|---|---|---|

## Mods it may not roll (EM3–EM5)

Which PoE2 monster mods its tags exclude, and any shut out by the excluded-mechanic filter (EM4).

## Today's monsters

Which of the 27 `Enemy_*.asset` take this spec's rule, and how they move onto it.

## Acceptance (one pass/fail table)

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
