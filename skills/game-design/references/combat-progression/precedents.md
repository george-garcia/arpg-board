# Precedents: other ARPGs

What other ARPGs did with the same combat and progression questions: what to copy, what to avoid, and how sure each
claim is. PoE2 is the baseline; Diablo IV is secondary evidence. Unless a row says otherwise, a Diablo IV row is
something Blizzard's developers said or changed in the patch named.

## 1. PoE2 against Diablo IV

| Question | PoE2 (baseline) | Diablo IV (latest found) | The game's call |
|---|---|---|---|
| Armour | A/(A + 10 × hit), physical only; 90% / 75% caps (Path of Building's data) | 2.5.0: a rating with diminishing returns on all damage; formula unpublished | PoE2: gives brutes and bosses a reason to exist |
| Resistance cap and penalty | 75% (90 hard); −10% per act to −60% (Path of Building's data) | 70% cap (1.2.0); per-tier penalties removed in 2.5.0 | PoE2, applied on act completion |
| Crit bonus | +100%; monsters +30% (Path of Building's data) | ×50% base | PoE2 |
| Healing pace | flasks charge from kills; leech rate-capped | potions 4 charges, 35% instant; Life on Hit on a cooldown | PoE2, plus D4's rule: sustain must not scale with density |
| DR stacking | additive into PDR, capped | multiplies the rating (2.5.0) | PoE2 |
| Level structure | 100, XP penalty, fixed area levels | 60→70 + Paragon; selectable difficulty | PoE2 |
| Difficulty dial | content is the difficulty | menu tiers (Torment I–XII) | PoE2 for the campaign |

## 2. Patterns to copy

E1 to E11 come from Diablo IV's developers; X1 to X5 from the source named.

| # | Pattern | From |
|---|---|---|
| E1 | Label every modifier additive or multiplicative, in data and tooltips | D4 `[+]`/`[x]` |
| E2 | Every conditional bucket has a free base value | D4 1.2.0 |
| E3 | Lift additive sources when mores crowd them out; report each par build's additive vs more share | D4 2.0 |
| E4 | Clamp formulas to their level range | D4's level-200 bosses |
| E5 | Show defences as one number per damage type (EHP per type) | D4 Toughness (S11) |
| E6 | Cap sustain that scales with density: every on-hit/on-kill recovery has a rate cap or cooldown; test at the densest pack | D4 Life on Hit cooldown |
| E7 | Monsters with clear roles; each elite modifier has its own telegraph | D4 S11 |
| E8 | Raise threat with speed and cooldowns, not only life and damage, for later tiers | D4 Intensity |
| E9 | One fixed benchmark run ("the bench") per area level, reported every pass | D4 Pit equivalences |
| E10 | Pacing targets as numbers, re-checked | D4 15–17 h to cap "ideal", 9 h "missed" |
| E11 | Balance changes at fixed points; nerfs paired with an alternative | D4 1.1.0 lesson |
| X1 | Every number shows how it was built (base, × inc, × more) | Path of Building's breakdowns |
| X2 | Anti-one-shot: armour stronger below a health threshold. Not adopted; a note only | Last Epoch 2020 (Eleventh Hour Games, "Overhauling Defenses in Last Epoch") |
| X3 | Publish the balance framework so everyone shares one definition of "too strong" | Riot Games, "/dev: Balance Framework Update" |
| X4 | Double it or cut it in half to explore | Sid Meier, in Soren Johnson's "Sid's Rules" |
| X5 | Systematic tuning with a power number tracked over playtests | Ian Schreiber, *Game Balance Concepts* |

## 3. Pitfalls to avoid

All from the developers' own accounts: Diablo IV's from Blizzard, Diablo II's from Erich Schaefer's "Postmortem:
Diablo II".

| # | Pitfall |
|---|---|
| F1 | Level scaling that cancels progress (D4 launched scaling to the player; dropped it by 2.5.0) |
| F2 | Endgame tiers that outrun the formulas (level-200 bosses) |
| F3 | Number inflation that forces a rescale (Item Power cut in 2.0) |
| F4 | Defences that don't matter (D4 S11 admitted it) |
| F5 | Nerf rounds with no alternatives (1.1.0) |
| F6 | Many low-impact conditional bonuses |
| F7 | Too many difficulty dials |
| F8 | Balancing verbally ("10% weaker") at a scale where nobody can predict gear (Diablo II) |
| F9 | No complete design document; tools left inferior (Diablo II) |

## 4. Unverified (don't cite as fact)

D4's damage-bucket formula, launch armour cap, Torment penalties, the 2.5.0 rating formula; Grim Dawn's 70%
absorption; Last Epoch's current armour formula; Machinations and Monte Carlo (prior knowledge,
not opened).
