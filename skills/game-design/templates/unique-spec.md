# Unique: <name> (`unique.<id>`)

The form for one unique. The rules are in `references/itemization/uniques.md`. A unique **changes a rule or grants
something no rare can**, or it is a labelled **levelling** unique for a band. "They must be the best item for
somebody, but most uniques should not be the best item for everybody" (GGG, ExileCon 2023; `itemization/uniques.md` §1).

| Field | Value |
|---|---|
| Purpose tag | build-enabler (changes a rule) / levelling (band) / chase / utility |
| Who it is the best item for | the build or play style, in one line |
| Level band | e.g. 20–35 (campaign Act II); the area levels it drops in |
| Base | the base it rolls on (its line in `itemization/bases.md`); level requirement = max(base, floor(0.8 × highest modifier level)) (`Docs/ItemMaths.md` §2, §6) |
| **The line no rare has** | the modifier or rule; why no rare affix can give it |
| Other lines | each with its range and the PoE2 ladder row it compares to |
| Budget against the rare it replaces | the best realistic rare on the same base at the band's item level (from the tier-frequency sweep, P50 and P90), and the unique's value on the same axes |
| Drop source and weight | global pool / a boss / a source (the layer and option in `itemization/drop-systems.md`); weight and its basis (the Prohibited Library's PoE1 sheet when it is available) |
| Excluded systems | none of: spirit, charms, stun buildup, armour break, electrocute, pin, deflection, charges |

## Budget (show the working)

| Axis | Rare P50 | Rare P90 | Unique | Note |
|---|---|---|---|---|

A levelling unique may beat the P50 rare in its band and must fall behind the P90 rare by the band's top. **Also say
where its top roll sits against the same-base rare P90 at entry**: above it, the unique beats nine rares in ten the day
it drops. A levelling unique should not be overpowered, so that placement is an open design question, not a default.
Every range and rate on the unique is likewise an open design question: state each as a question with a
recommendation, never as a settled default. A build-enabler is judged by what it allows, not by its axes; say what
the player gives up to use it.

## Path upward

What replaces it, and when (the next unique, a crafted rare, a later tier).

## Trade

Its expected supply (drops per hour of this unique at population scale, from `DropOdds` and the pacing route's kills;
the route is test content until the game's real route exists) and whether any memory or targeting touches it (on a
tradeable item: none; `itemization/drop-systems.md` §3). Then, always: tradeable or bound; the price it would hold against the
rares it replaces; how its source could be farmed (a boss re-run, a low area); any loop; determinism and order where
its line can fire several times in one frame (explosions, on-kill effects).

## Checks

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Purpose | the tag and the line no rare has | both filled | redesign |
| Budget | the table above | levelling: ≥ rare P50 at entry, < rare P90 at the band's top | retune the ranges |
| Requirement | the level requirement | matches the rule | fix |
| Drops | `DropOdds.Unique` at the band's item level | the expected kills per drop is stated | report |
