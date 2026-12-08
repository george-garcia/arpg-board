# Precedents: Diablo IV's Loot Reborn, Diablo II and III, Last Epoch, Grim Dawn

What other ARPGs did with items, what to copy and what to avoid. This is secondary: PoE2 is the baseline. Each fact
is what the game's own developers said or shipped unless the line says otherwise; the **Copy** and **Avoid** lines are
this skill's own conclusions. The decisions themselves, with their cost and whether they were reversed, are in
`itemization/design-ledgers.md`.

## 1. Diablo IV (Loot Reborn, Season 4, May 2024, and after)

- **Season 4:** "obliterate, don't sort"; fewer, more impactful items; rares 2 affixes, legendaries 3; conditional
  affixes cut; values raised; Greater Affixes 1.5 × the affix's **maximum**, World Tier 4 only; tempering (6 families,
  durability limits); masterworking (12 ranks, every fourth boosts an affix); Codex of Power; enchant cost capped.
- **Trade and binding:** legendaries and uniques tradable "starting in season 4"; **any craft (tempering, masterworking,
  enchanting) binds the item to the account**; Uber Uniques never trade; by 2.5.0 the temper screen asks to bind.
  Season 4 footage also shows "Account Bound" on uncrafted items (seen on screen).
- **2.0 (Oct 2024):** Item Power cut to 540 / 750, Ancestrals 800, at least one Greater Affix, "room for growth";
  Torment replaces world-tier item gates, best items from T1.
- **2.5.0 (Dec 2025):** chosen tempers; 4 base affixes; masterwork becomes quality to 25 plus a +50% capstone; rares and
  legendaries arrive later so players avoid "long periods" of one rarity.
- **3.0 Lord of Hatred (Apr 2026):** white, blue and yellow items return as crafting bases; uniques roll part of their
  affixes; the Horadric Cube is a crafting bench; a 25-rule loot filter; Talisman sets 2/2/2.
- **1.1.0 nerf rule (Jul 2023):** "we don't plan on doing a patch like this ever again"; no nerf without a compelling
  alternative; meta changes at predictable times; game-breaking bugs fixed at once; notes a week ahead.
- **Copy:** bind at craft so crafting can be deterministic; a drop-only chase layer with its own cue; capped repeat-cost
  sinks; readable numbers, no trap affixes; measure droughts and floods; explain changes at season boundaries.
- **Avoid:** layers stacked until a rescale is forced (925 → 540/750); smart loot in a trade game; making iconic items
  common; the swing itself (affix counts 4 → 2/3 → 4 in two years).

## 2. Diablo II

- Slot-machine loot with cues; random treasure "makes each player's game their own"; "It was always about the loot"
  (David Brevik). A trading economy was a main motivation, and the server decides all drops.
- Duping at launch; Stones of Jordan became money and were duplicated; patch 1.10 (28 Oct 2003) added unique item IDs
  and Uber Diablo (a sink needing 75–125 SoJs).
- Kept white and grey drops: without low tiers the high tiers lose meaning (Erich Schaefer, ExileCon 2023).
  Chris Wilson: PoE cut D2's non-gear drops (≈ 60% of what hits the ground) and calls it a mistake.
- Magic-find diminishing returns (factors 250 / 500 / 600) and treasure classes: `itemization/drop-systems.md` (from a
  community write-up of the game files).
- **Copy:** item ids from day one; sinks that destroy. **Avoid:** a sink with a mandatory prize.

## 3. Diablo III

- **Launch:** "10 years from now" item curve, too stingy; first legendary after 104 hours for one player; too many drops
  of maths-problem items (Str 1–100, trap stats); auction houses (about 50% used them regularly; the gold AH did more
  harm); closed 18 Mar 2014.
- **Loot 2.0 / Reaper of Souls:** "LESS IS MORE · ITEMS SUPPORT BUILDS · RARITY = POWER"; Smart Drop as a periodic chance
  (no share given); primary and secondary budgets; narrow, visible ranges (real floors 50–94% of max; "75 to 100" was an
  illustration); legendaries at any level with a viable worst roll; ≈ 1 legendary an hour, then ×2, ×4, "ten to fifteen
  times".
- **Copy:** narrow and visible ranges; utility outside the power budget; floors. **Avoid:** sets carrying skill changes;
  the AH; generosity that empties rares; Ancient / Primal power layers. Without trade the game has
  to hand out items, and rares lose value.

## 4. Last Epoch (Eleventh Hour Games)

- **Two economies (1.0, 21 Feb 2024):** Merchant's Guild (trade) or Circle of Fortune (self-found; everything it finds is
  untradeable); "shockingly close to 50/50"; balancing both "not necessarily possible".
  The Jan 2024 beta still had direct player trade.
- Merchant's Guild: Favor only from kills and quests, scaled by enemy XP; listing and buying both cost Favor; no
  resale; rank gates by item tier. These are pre-launch numbers, "subject to balance changes".
- Crafting: Forging Potential (each craft ≈ 1–15 FP; the last craft always succeeds); crafting caps at T5, T6–T7 only
  drop.
- Drop rates balanced "mainly around self-found" (EHG's FAQ, 2021).
- **Copy:** drop-only top tiers; origin-based tradeability; Favor-style friction against bots. **Avoid:** two balance
  targets; mutable items without versioned state.

## 5. Grim Dawn (Crate)

- Monster Infrequents (v1.1.7.0, 25 Mar 2020): always 2 affixes, better rare odds, 30 boss MIs; "a fine line" between a
  drop so common it bores and one that frustrates; MI farming too near "the 'cheat' end".
- No trade; GDStash as the symptom. Affix Transmutation, the first general reroll, ten years after launch
  (a community report).
- **Copy:** floors; a fixed module layer over random affixes (components). **Avoid:** scarce targeted drops with no
  outlet.

## 6. Cross-genre (Mark Brown, GMTK 2020)

This is a critic's analysis, not a developer's account. Input randomness (seen before acting: identified rares, map
mods) vs output randomness (after acting: drops, orbs); output randomness breeds "anger and resentment"; Tetris's
7-bag and Spelunky's mercy rule; keep only the output randomness that helps. Tools: `itemization/drop-systems.md` §4.
