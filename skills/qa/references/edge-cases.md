# Edge cases

An ARPG's known failure families, by system. Use the tables to pick charters (one per family the feature touches)
and to write repro tests. Each row gives what to try, this game's examples, and the fastest probe.

Caps and constants come from `GameRules.asset` and `Docs/CombatMaths.md`, never from this file or from memory.

**The heuristics behind every row:** zero, one, many; too big, too small, just right; beginning, middle, end;
interruptions; starving a resource. These are the standard exploratory-testing heuristics (Hendrickson's cheat
sheet), written here from prior knowledge; the sheet itself was not read.

**Oracles:** the spec's claims, `Docs/CombatMaths.md`, the Path of Building golden files (a "comparable product"),
and the previous behaviour.

## 1. Combat and ailments

| Try | This game's examples | Probe |
|---|---|---|
| Ailment chance at zero damage, at exactly the threshold, at many times it | Ignite and shock chance grow with the hit against the threshold; chill has a minimum and a maximum (`Docs/CombatMaths.md` §3: the Ignite chance, Shock chance and Chill rows) | Core: `AilmentRules` with a fixed hit. Property tests already assert that chance never falls as damage rises |
| A monster with 0 ailment threshold (divide by zero) | Ailment chance = hit ÷ threshold | Core test with a zero-threshold `StatSheet` |
| Several ailments on one target at once: freeze + chill + shock + ignite | The freeze bar is harder to fill for a window after a freeze (`Docs/CombatMaths.md` §3, the Freeze row) | `FightSimulator` with a cold-and-fire loadout, fixed seed |
| The same ailment from two sources: strongest-only against stacking; refresh against a new instance | Ignite strongest-only; exposure strongest per element (`Docs/CombatMaths.md` §3, Ignite and bleed stacking; §2, Exposure) | Seeded EditMode test applying two ignites |
| Ailments use the pre-mitigation hit; a crit's ailments use the crit hit | `Docs/CombatMaths.md` §3, the notation line and the Crits and ailments row | Golden-file rows (`PathOfBuildingGoldenTests`) |
| Conversion at 100%, summing past 100%, across a chain; converted damage takes only the final type's modifiers | `Docs/CombatMaths.md` §2, the Conversion row | Golden-file conversion rows; a Core example |
| An ailment applied to a dying or despawned target | | Seeded test: kill on the same frame as the apply |
| Penetration and exposure: penetration stops at 0, only exposure goes below; exposure applies before the cap | `Docs/CombatMaths.md` §2, the Penetration, Exposure and Resistance cap rows | Golden-file resistance rows |
| Excluded mechanics creeping in | The excluded list is in `references/review-method.md` §9 | Read the diff for the words; search the content ids |

## 2. Caps and overflow

| Try | This game's examples | Probe |
|---|---|---|
| Every cap: at it, just under, just over (cap + 1) | Block (`MaxBlockChance`), evade, armour reduction, resistance and maximum resistance, chill's maximum and the minimum under which a chill is discarded, crit chance at 100%, `LootRules.MaxAffixes`. Values: `GameRules.asset` and `Docs/CombatMaths.md` §2 and §3 | A Core example per cap; property tests for "never past the cap" |
| The largest product of "more" multipliers a build can reach | The multiplier ledger (`Docs/SkillMaths.md` §7, the Multiplier ledger row: a report of every "more" and how many stack, with no ceiling) | Core: multiply the ledger's maxima; check the result is finite and in range |
| One pool scaling into damage with no cap | **Diablo IV Season 6** (reported by the press): an elixir bug gave millions of life; life fed damage; one hit showed about −9.2 quintillion, the 64-bit signed minimum (a wrapped overflow) | Find any "X per Y" from a pool or a defence into damage. Test it at the pool's realistic maximum and at 1,000× it |
| int against float paths; the display of huge and negative numbers | Damage numbers, tooltips | Core test with `float.MaxValue`-scale inputs: no NaN, no Infinity, no negative |
| Float precision of timers after hours of play | Durations, cooldowns, area copy lifetimes | Seeded test with a large start time |

## 3. Zero, one and negative values

| Try | This game's examples | Probe |
|---|---|---|
| 0 life, 1 life, 0 attack time, 0 cooldown, 0 cost | | A Core example; property-test generators include 0 |
| Increased below −100% (a negative multiplier gives negative damage or healing); −100% "less" | The property tests found exactly this: a "reduced ailment chance" past −100% gave a negative chance. Fixed: `AilmentRules.ChanceFromHit` floors at 0 | Property test over modifiers from −300% to +300% |
| A crumb of a pool: shield or life at a denormal value | The property tests found that chaos damage against a 1.3E-41 energy shield left it negative. Fixed: `HitResolver.Split` clamps | Property test with tiny floats |
| Negative resistance down to its floor | The resistance penalty by act; exposure (`Docs/CombatMaths.md` §2) | Golden resistance rows; a Core example at the floor |
| Level 1 with no gear; the level cap; monster levels beyond the tables (clamp); the XP penalty at gaps of 0, 3, 4 and 50 levels | The XP table runs to level 100; Act I is levels 1–15. The table and the level penalty's safe zone are in `Docs/CombatMaths.md` §4 (the XP to next level and Level penalty rows) | `ExperienceTests`; a test per clamp end |

## 4. Death, and dying mid-action

| Try | This game's examples | Probe |
|---|---|---|
| Dying mid-cast: does the cast finish? Does a projectile in flight still hit? | | Play-mode repro with a fixed seed; the behaviour lives in Gameplay |
| Damage over time ticking after death; who gets the kill and the XP | Ignite on a monster that dies to another source | Seeded EditMode test |
| Killing the boss and dying on the same frame | | A `FightSimulator` trial with both at 1 life (record the seed) |
| A monster dying mid-wind-up: is the telegraph cleared? | The Reclaimer's 1.4 s and 2 s wind-ups (the old skill's figures, not re-checked against the monster's data) | Play mode |
| A flask used on the death frame | | Seeded test |

## 5. Areas, transitions and time

| Try | This game's examples | Probe |
|---|---|---|
| A hit or an ailment across an area transition or a town portal | Ailments on the player across a portal | Play mode; `AreaTravelTests` for the Core side |
| Re-entering an area copy just before and just after it expires | Copies are kept 8 minutes (`InstanceSeconds` in `Assets/Game/Core/World/AreaLayout.cs`): try 7:59 and 8:01 | Core: the area copy rules with a fixed clock |
| Pause, alt-tab, a large frame-time spike (a big dt) | | Play mode with `Time.captureDeltaTime`, as the repo's play-mode tests set a fixed frame rate |
| Pausing mid-action, then at once acting again, repeated. The escape menu disables the player's controls (`GameBootstrap.OnPauseChanged`), and a component that ends its state in `OnDisable` loses it, so a pause can work as a free cancel of a lock and turn into a loop | A dodge-roll bug: roll, Esc, Esc, roll kept the dodge window up for 98% of game time | Play mode, real Escape presses through `EscapeMenu.Update`. Count the timed state's share of game time over a chain |
| A press on the very frame a timed state ends (its last frame), not only before and after it | A dodge-roll bug: Space on a roll's last frame was dropped, because `Update` returned after ending the roll | Play mode, a virtual key queued one frame before the end. A test that calls the API directly (`TryRoll`) skips the input path and misses it |
| Dormant monsters waking during a transition | The drowned rising as the player passes (a monster's **Dormant Wake Range**, `Docs/Content.md`; the old skill gave 5 m, not re-checked) | Play mode |
| A hook pull into walls or off the navmesh; area effects at area edges | The Chain Raider's hook | Play mode, a seeded area layout |

## 6. Saves and save versions

The save rules are in `Docs/Engineering.md` §3. The current version is the constant `CharacterSave.CurrentVersion`:
read it from the code, never from a page.

| Try | This game's examples | Probe |
|---|---|---|
| An older or unknown save version | Until the first public build old saves don't have to load, but each must load or be refused cleanly, never crash or half-load (`Docs/Engineering.md` §3). The migration tests (in `SaveTests`, `SaveCompatibilityTests`, `GemTests`, `ContentIdTests`, `AreaTravelTests`, `QuestTests`) build the old save in code; from the first public build a real file per version is needed | Load a save with a lower and a higher `Version` than the current one |
| The current version round-trips | Every field a feature adds to the save comes back after save and load | `SaveTests`. A property test `Load(Save(x)) == x` would cover it in general; it is a suggestion that has not been written |
| A save naming a renamed content id | An id never changes once players have saves; a changed id's old value goes in `FormerIds` on the content (`GameDataAsset`; `Docs/Content.md`, Ids) | `ContentIdTests`, `ContentValidationTests` |
| Save mid-combat; quit mid-fight; load | | Play mode, with saves in a temporary `SaveFolder` (`Docs/Engineering.md` §8). Back up any real character's save the run touches and restore it afterwards |
| A corrupt, truncated or missing settings file | `SettingsRules.Clean` | `SettingsTests` with garbage input |

## 7. Tooltips and spec claims

| Try | Probe |
|---|---|
| The number a tooltip shows against the number Core computes | Read the tooltip's source and compare with a Core example on the same inputs |
| Every acceptance number in the spec | The review's acceptance table (`references/review-method.md` §3) |
