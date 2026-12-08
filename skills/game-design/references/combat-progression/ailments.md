# Ailments

The game's ailment rules: PoE2's buildup system (ignite, shock, chill, freeze, exposure), bleed and poison, the kept
PoE1-style stun, and what is excluded, with the PoE2 readings behind each formula and the values to test against.

The formulas are read from Path of Building for PoE2 v0.23.1 (constants in `Data/Misc.lua`, the calculation in
`Modules/CalcOffence.lua`; other file names below are Path of Building's too). The video evidence is a community
ailments video recorded on PoE2 0.4.x (Spud the King, "POE2 Players don't understand AILMENTS: All 14 Explained",
27 May 2026), called "the 0.4 video" below: its narration is a community claim, and a number read off its screen is
an observation. The game's current constants, field names and tests for every rule here are in
`Docs/CombatMaths.md` §3 (exposure in §2).

Notation: **T** = the target's ailment threshold; **D** = the attacker's **pre-mitigation** hit of the relevant type
(after the attacker's modifiers, before the target's armour, resistance or penetration: `CalcOffence.lua` stores the
pre-mitigation hits). For a crit, D is the crit hit (+100% included).

## 1. The ailment threshold

| Target | T | Where read |
|---|---|---|
| Normal monster | `monsterAilmentThresholdTable[level] × (1 + inc) × more` | `Misc.lua`; `CalcOffence.lua` |
| Magic / rare | Path of Building adds nothing. Whether PoE2 does is open | — |
| Unique boss | Path of Building adds nothing to T. Freeze uses poise: +500% more for uniques, a further +213% for map bosses (×18.8 together) | `ConfigOptions.lua` |
| Player | 50% of max life | `Misc.lua`; `CalcSetup.lua`; the 0.4 video's narrator agrees |

T against monster life: 1.00 at L1, 1.04 at L10, 1.07 at L15, 1.10 at L20, 1.17 at L30, 1.64 at L70, 2.11 at L80.
So in Act I, T ≈ the monster's base life × its level-table ratio.

The game's T is the level table, not the monster's actual life. A monster with a 2.5 life multiplier is not 2.5 ×
harder to ignite in PoE2's data: Path of Building applies no variety multiplier to T. This is an inference from
`CalcOffence.lua`, not verified in play. The proposed full form is T = the level table × the monster's own
`AilmentThresholdMultiplier` (default 1) × rarity (1 until evidence); the game has no such field yet. Whether tough
monsters should resist ailments more is an open design question; the recommendation is no (the table only).

## 2. Ignite (fire)

- **Chance per hit:** `min(100, (20 × D_fire / T + flat) × (1 + inc) × more)`; computed for the non-crit and crit hit
  and combined by crit chance. Exponent 1, so linear. (`Misc.lua`; `CalcOffence.lua`)
- **Damage:** 20% of the fire hit per second for 4 s (80% of the hit over the duration), × ignite magnitude
  modifiers; dealt as fire after the target's fire resistance (no penetration). (`Misc.lua`; `Data.lua`) The 0.4
  video's narrator confirms 20%/s for 4 s = 80%.
- **Stacking:** one ignite deals damage, the strongest (`CalcSetup.lua`). The game keeps the waiting ones and the
  next takes over. That queue differs from PoE2 and is kept for now; whether to keep it is an open design question.
- **Flammability:** the debuff that shows the chance; fire that isn't a hit builds it, ×0.8, and ignites at 50%; lasts
  8 s on monsters, 4 s on players (`Misc.lua`; Path of Building's modules don't use these constants). On the 0.4
  video's screen, 23% flammability from a ground fire did not ignite; above 50% it ignited "almost every attack":
  consistent. Provisional: not tested in the game, which has not built flammability (no ground fire uses it yet).
- **Test values:** a fire hit of T ignites 20% of the time; 2.5 T ignites 50%; a crit of the same base doubles the
  chance (because D doubles).

## 3. Shock (lightning)

- **Chance per hit:** `min(100, (25 × D_light / T + flat) × (1 + inc) × more)`. (`Misc.lua`; `CalcOffence.lua`)
  The 0.4 video's narrator agrees: "1% chance for every 4% of the threshold".
- **Effect:** a flat **20% increased damage taken** × shock magnitude modifiers (the 0.4 video: +10% magnitude makes
  it 22%, not 30%), at most 100%. Not size-based: the PoE1 curve `50 × (D/T)^0.4` is gone. (`Misc.lua`;
  `CalcSetup.lua`)
- **Duration:** 8 s on monsters, 4 s on players. One shock at a time. (`Misc.lua`; `CalcSetup.lua`)
- **Test values:** a lightning hit of T shocks 25% of the time; 4 T always shocks.

## 4. Chill (cold)

- **Size:** `100 × D_cold / T × (1 + magnitude inc) × more`, capped at **50%**; slows action speed. (`Misc.lua`;
  `CalcOffence.lua`)
- **Minimum: 30%.** A cold hit whose raw chill would be under 30% (D < 0.3 T) does not chill. The evidence:
  - GGG's 0.3.0 patch notes: chills below 30% are discarded (was 5%). Read through a summariser, not the original
    text.
  - The 0.4 video's narrator: "you need to hit at least 30% of this threshold to even apply chill."
  - Read off the 0.4 video's screen: on Mighty Silverfist, a unique boss, chill read only **15% to 25%** over
    ~40 s of hits, never outside that band; a normal monster read 32%. That is exactly the 30–50% band halved by
    uniques' **50% less slow effect** (`ConfigOptions.lua`, MonsterUnique11). Strong support for the 30% minimum
    *before* the target's slow reduction.
  - Path of Building's applicability check (chill if D > T/100, in `CalcOffence.lua`) is stale; a 0.1.0 video
    (siddgang, "Ultimate Freeze & chill guide", 16 Dec 2024) showed 2–10% chills, the pre-0.3 behaviour.
  - **Rule:** chill if `100 × D/T × magnitude ≥ 30`; the applied slow is then `min(50, that) × (1 − target's slow
    reduction)`. Uniques: −50%. This rule is an inference from the evidence above, not a reading of PoE2's data.
- **Duration:** 8 s on monsters, 2 s on players. (`Misc.lua`) The 0.4 video's narrator confirms 8 s.
- Non-hit chills (chilled ground) use a base of 30. (`Data.lua`'s chill table)
- **Test values:** cold D = T gives 50% (cap); D = 0.4 T gives 40%; D = 0.25 T gives no chill; on a unique, D = T gives
  25%.

## 5. Freeze (cold buildup)

- **PoE2:** buildup per hit = `2.1 × D_cold / P × (1 + inc) × more × 100%`, P = the poise threshold (the poise
  table in `Misc.lua`); frozen at 100%. (`Misc.lua`; `CalcOffence.lua`)
- **The game's rule, P7 (a deliberate deviation: the stun meter is excluded, so there is no poise table):** buildup =
  `1.05 × D_cold / T`. In Act I's levels P/T is 2.00 (L1), 2.03 (L10), 2.01 (L15), 1.97 (L20), so 2.1/P ≈ 1.05/T. A
  single cold hit of 0.952 T or more freezes. Bosses get their own freeze-threshold multiplier: unique ×6 (PoE2's
  +500% more poise), map boss further ×3.13. The step from poise to T is an inference.
- **Duration:** 4 s on monsters, 2 s on players. (`Misc.lua`) The 0.4 video's narrator confirms 4 s.
- **After a freeze:** the target's freeze threshold is +500% for 14 s (`Misc.lua`; Path of Building doesn't use
  these constants). The 0.4 video's narrator says the meter turns red (immobilisation protection) for "around 8
  seconds, I guess" (not timed; the video pauses on the freeze). The 0.1.0 video's in-game text (a poe2db tooltip):
  "each freeze increases target's ailment threshold against future freezes". The window was then timed at 14.0 s on
  PoE2 0.4.0's boss bar, which confirms Path of Building's constant. The game's rule: every enemy, ×6 to freeze
  again for 14 s from the freeze, flat, not stacking.
- **Decay:** monsters' buildup decays after 8 s without new buildup, at 5% a second; players' after 2 s at 50%/s.
  (`Misc.lua`, where the constants are labelled poise decay) Read off the 0.4 video's screen: on the unique boss the
  freeze bar rose 18% → 97% over 34 s of continuous light hits and never fell; the narrator: "if I stop attacking, he
  will lose freeze build-up slowly". Consistent with the constants; the decay rate itself is not verified in play.
- **Unfreezing resumes the action** that was interrupted (the 0.4 video's narrator): a frozen slam lands when the
  freeze ends. For encounters: telegraphs must survive a freeze.
- **Test values (P7):** D = 0.96 T freezes in one hit (0.952 T is the edge); D = 0.5 T needs two; a unique boss needs
  D ≥ 5.7 T for one hit; a crit doubles the buildup of that hit.

## 6. Bleed and poison (flat chance; not hit-size based)

- **Bleed:** chance stat only. 15% of the pre-mitigation physical hit per second for 5 s; ×2 (`AilmentMagnitude MORE
  100`) against a moving or aggravated monster; players never take the moving bonus (PoE2 0.5). One bleed acts.
  (`Misc.lua`; `CalcSetup.lua`; GGG's 0.5.0 patch notes) The 0.4 video's narrator confirms all of it.
- **Poison:** chance stat only. 20% of pre-mitigation physical + chaos per second for 2 s, dealt as chaos. One poison
  by default; mods add more. (`Misc.lua`; `CalcSetup.lua`) In the 0.4 video a ~400 cold-and-physical bow hit
  poisoned for 40 in total; the narrator's guess of the physical share wasn't shown on screen, so this confirms only
  that poison ignores the non-physical part.
- **Aggravate:** an open design question. Never write it as decided.
- **ES bypass:** the 0.4 video's narrator says poison and bleed go "directly into your life pool"; Path of Building
  has no type bypassing ES. Open: don't build it.

## 7. Exposure

- −20% to one element's resistance; only the strongest per element; a BASE resistance modifier, so it counts before the
  cap and can go below 0, to −200. (`ConfigOptions.lua`; `CalcPerform.lua`)
- Effect on monsters by rarity: magic −15%, rare −30%, unique −50% (GGG's 0.3.0 patch notes; `ConfigOptions.lua`
  for unique).
- Duration comes from the source (in PoE2, support gems 8 s, Exposing Cry 5 s). The 0.4 video shows Frost Bomb's
  tooltip: cold exposure −20%.
- No skill in the game applies exposure yet (`Docs/CombatMaths.md` §2).

## 8. Stun (the game's own, kept)

The game keeps its PoE1-style chance-to-stun unchanged: 9 GameRules fields, the `AilmentTests` stun cases. PoE2's
light and heavy stun, the stun meter, pin and electrocute are excluded, and daze is not in the game either (an
undecided status effect, never assumed: `references/principles.md`). If a proposal would need any of them, it's the
wrong proposal. The one exception, the player's heavy stun from a hit while sprinting, is in
`Docs/CombatMaths.md` §3 (the Stun row).

## 9. Open questions for this file

1. Magic and rare ailment thresholds (Path of Building: none).
2. The post-freeze window is settled: 14.0 s, timed on PoE2 0.4.0's boss bar (§5).
3. Whether tough monster varieties get a higher T (recommendation: no, the table only).
4. Whether poison and bleed bypass energy shield in 0.5.
5. The 0.5.1–0.5.5 patch notes have not been read for ailment changes.

## 10. PoE2 1.0 (ExileCon 2026)

Evidence only: the 0.5 rules above stand until Path of Building's 1.0 export. Everything here is what GGG's
developers said or showed at ExileCon 2026; quotes marked "heard" come from an automatic transcript and are not
verified against the recording.

- **Bleed lasts 8 s** "because … when it's longer, it means you can actually react to it being there. You can consume
  it. You can build up blood loss" (heard). One bleed at a time builds **blood loss**, which blood skills consume;
  Haemorrhage **compresses** a bleed, faster damage with the blood loss kept.
- **Necrotic poison:** poison converts into necrotic poison, which "stacks infinitely", then consumers. Poison is
  drawn on the life bar.
- **Decay:** "all the chaos dots now apply a thing called decay"; Soul Extraction removes it for a large chaos hit
  (+334.5 chaos a second against Decay at gem 9).
- **Corrupted Blood:** an enemy with it "takes double damage from all sources, consuming the corruption"; on the
  player, part of the life bar takes double damage until healed past full (heard).
- **Elemental ailments harder to apply, stronger:** "If you make it a bit harder now it can be much stronger … not
  every build just gets it easily" (heard). XC4: this is the game's direction too, but no ailment number moves before
  Path of Building's 1.0 export.
- **Impale** applies "way more stacks" from every source; extracted impales can carry poison, lightning or chaos.
  Impale isn't in the game.
- Electrocute, heavy stun and pin all remain in 1.0 (excluded here).
