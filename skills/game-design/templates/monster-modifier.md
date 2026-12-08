# Monster modifier: <mod id> (<display name>)

One rolled monster mod (`references/encounters/monster-modifiers.md`). Copy PoE2's row where one exists and name it;
a named rare's mechanic (EM8) uses this template too.

| Field | Value | Source |
|---|---|---|
| PoE2 row | `Monster…1` | the client's `mods.datc64` and the build read; name from `archnemesismods` |
| Kind | prefix / suffix / named rare's mechanic | |
| Level | | mod `Level` |
| Magic, rare, both | | spawn tag `magic` |
| Spawn tags and weights | needs / weighs up on / never on | EM3, EM5 |
| Stats | | the mod's own; a ratio stat with its `gameconstants` multiplier (EM2a) |
| Aura radius and pulse timing (EM13) | m; every … s for … s | `bufftemplates.AuraRadius`; the client's text (`keywordpopups`) |
| Excluded-mechanic filter (EM4) | passes / out (which) | `references/principles.md` |
| What the player must do differently | | G1 |
| How it reads (EM9) | the tell; a placeholder until visual effects makes the permanent one | |
| Hazard it leaves (ET6) | | |
| Loot (EM11) | none beyond the rarity's rows unless the spec says | |

## Acceptance

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
