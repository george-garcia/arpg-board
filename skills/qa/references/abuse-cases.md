# Abuse cases: loops, locks and exploits

The designer predicts the abuse cases; the tester hunts the ones the designer missed. GGG's designer James described
balance as choosing the right metrics and quickly seeing how something can be abused (2020). Laz, GGG's unique
designer, said most balance problems come from unforeseen interactions or the fine print of affixes (2012). Every
family below gets a charter when the feature can touch it (`templates/test-charter.md`).

## 1. PoE2's guards: what a loop needs before it is safe

Every loop guard in PoE2's data is one of four kinds. These readings are from Path of Building for PoE2 v0.23.1,
read at a later commit (`bb52d6b`): re-check the line numbers at the tag before quoting them.

| Guard | PoE2's example | Where in Path of Building |
|---|---|---|
| **A type exclusion** (triggered things can't trigger) | 81 of 531 support entries list `SkillType.Triggered` in `excludeSkillTypes`; the `InbuiltTrigger` type "prevents trigger gems and trap/mine/totem from applying" | `Data/Skills/sup_*.lua`; `Data/Global.lua` (skill types) |
| **A cooldown or tick cap** | A trigger's cooldown is the larger of the triggered skill's and the trigger's, rounded up to whole server ticks of 33 ms (`ServerTickTime = 0.033`): no trigger fires more than about 30 times a second | `Modules/CalcTriggers.lua`; `Modules/Data.lua` |
| **A cap on instances** | Leech is 2% a second per instance (`LeechRateBase = 0.02`), each instance's total capped at the pool's `MaxLifeLeechInstance`; one leech instance per resource in 0.5 | `Modules/Data.lua`; `Modules/CalcOffence.lua` |
| **A cost tied to the target's value** | Cast on Elemental Ailment gains energy per **monster power** (`cast_on_freeze_gain_X_centienergy_per_monster_power_on_freeze` = 1000, that is 10 energy a monster power) | `Data/Skills/act_int.lua` |

The game's own versions of these guards are in the game pages: the trigger rule (`Docs/SkillMaths.md` §7, the
Trigger rule row), the 33 ms tick on cooldowns (`Docs/SkillMaths.md` §4, the Cooldown row) and leech
(`Docs/CombatMaths.md` §2, the Leech row).

**The Cast on Freeze lesson** (from press coverage; the shape of the fix is confirmed in Path of Building's data).
Before PoE2's 0.1.0d (Dec 2024), each freeze gave a flat 100 energy, so cheap freezes from low-cost skills fired the
socketed spell on nearly every freeze. GGG tied the gain to the target's monster power (about 10 energy a freeze on
a normal monster; bosses guarantee a trigger) and raised the threshold.

**The rule we draw from it:** a resource gained per event is tied to the event's value, or cheap events break it.
This is our own reading of GGG's fix, not something GGG stated.

**Every cycle you find names its guard.** A cycle with none blocks, even if no one has run it yet.

## 2. The families to hunt

| Family | The loop | What breaks it | This game's candidates |
|---|---|---|---|
| **Recursive triggers** | On hit, trigger X; X hits; X triggers again | A type exclusion; a cooldown; a tick cap | Any "cast on" or "on hit" support |
| **Resource loops** | A cost reduced to 0 or below; gain on hit × many hits (projectiles × chains × pierce) | A cost floor; one leech instance; caps | Mana cost after reductions; leech |
| **Cooldown resets** | On kill, reset a cooldown; the skill kills again | An internal cooldown on the reset | Reset affixes |
| **Charge and flask uptime** | Kills give flask charges; a flask runs at 100% uptime | Charges per monster power (fractional); a duration floor | Flask charges from monster power (`Docs/CombatMaths.md` §4, the Flask charges per kill row) |
| **Chain reactions** | An ailment or explosion spreading on death across a pack (also a performance case) | Spread limits; no spread from spread | Anything that proliferates on death |
| **Mutual sustain** | Two healers mending each other forever | The mender can't target menders; the mend falls with repeats; a cooldown | The **Orchard Harvester** mends the most hurt monster near it (`MendShare`, `MendCooldown` on `EnemyDefinition`): put two in one pack |
| **Crowd-control lock** | Effects chaining so the player never acts | An immunity window after a control effect; diminishing duration | The **Chain Raider's hook + the Rootbound Husk's snare + a stun** landing together. The freeze bar's harder window after a freeze is PoE2's version of this guard for monsters (`Docs/CombatMaths.md` §3, the Freeze row) |
| **Farming and reset loops** | Re-entering an area copy to reset a boss or its loot; quitting before death to dodge the death penalty | The copy lifetime; boss state kept in the copy; the death rule | Area copies are kept about 8 minutes (`AreaLayout`); the death rule is in `Docs/CombatMaths.md` §4 (the Death penalty row) |
| **Economy arbitrage** | Buying for less than selling | Price rules | Vendor prices against gold from kills (`Docs/ItemMaths.md` §7) |
| **One stat scaling into another** | Life into damage, armour into damage, with no cap | A cap on the converted share | Diablo IV Season 6 (`references/edge-cases.md` §2) |

## 3. How to probe each family

Fastest first: many cheap tests, few slow ones.

1. **Static, from data.** Draw the event graph the feature adds: hit, crit, kill, ailment applied, skill used, flask
   used, damage taken, healed. Every cycle in the graph names one guard from §1. Content data
   (`Assets/Game/Content/**`) and the spec give the edges. You read them; you don't edit them. This step is our own
   method and has not been checked against how other studios do it.
2. **The fight simulator**
   (`FightSimulator.Run(rules, ailments, player, enemies, trials, seed)`): seeded, event-stepped, one random stream
   per purpose, the game's own hit, ailment and stun code. Its fixed policy is stand-and-trade, with no flasks,
   regeneration or leech, so it probes damage, ailment and lock families, not sustain loops. Run the par loadout with
   the candidate combination for a long fight (`maxSeconds` up to 600) and watch for **unbounded growth** in any
   counter: stacks, triggers a second, damage a hit, time between the player's actions. Quote the seed.
3. **Seeded EditMode tests** for what the simulator doesn't model (sustain, flask charges, healing): build the
   actors in Core with a fixed `GameRandom` seed and step time in fixed increments. No scene loading in EditMode
   (`Docs/Engineering.md` §8).
4. **Play mode** only when the behaviour lives in Gameplay (`EnemyBrain`, the hook's pull, the snare's root): a
   fixed seed, conditions with timeouts, never sleeps. Point `SaveFolder` at a temporary folder
   (`Docs/Engineering.md` §8). Back up any real character's save the run touches and restore it afterwards.
5. **The largest numbers.** For every scaling the feature adds, take the product of every maximum it can stack with
   (the multiplier ledger, `Docs/SkillMaths.md` §7). Assert the result is finite, non-negative and under the type's
   limit.

**What a lock looks like in numbers:** the longest window in which the player can't act, over N seeds, against the
spec's or `GameRules`' immunity window. Report the distribution (p50, p95, max) with the seeds.

**What a loop looks like in numbers:** a counter that grows without bound over the fight, or a rate (triggers a
second, heals a second) above every guard's cap.

## 4. Writing it up

- A reproduced exploit has the kind **exploit** and proposed severity S2 (an unguarded loop or lock), unless it
  crashes or loses progress (S1).
- The finding names the cycle, the missing guard, the evidence (seed, counter growth, the test) and proposes a guard
  **in words**, taken from §1. The number and the content change are a design decision; the finding doesn't make
  them.
- Say so when the guard you propose would change a mechanic that a spec or a written decision promised (an excluded
  mechanic, an accepted proposal). That trade-off is a design call, and the finding should put it in plain view.
