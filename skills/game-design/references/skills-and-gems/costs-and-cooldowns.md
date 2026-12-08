# Costs and cooldowns: the curves, sustain, cooldowns with a reason, the floors, spirit

How a skill's mana cost and cooldown are set and checked: PoE2's cost curves, the sustain check, when a cooldown is
allowed, what stops a cost or a cooldown reaching zero, and why the game has no spirit. PoE2 readings are from Path of
Building for PoE2 at v0.23.1 unless a line says otherwise.

The game's rules (`Docs/SkillMaths.md` §3, §4, and §6 for persistent skills): PoE2's cost curves; no cost or cooldown floor beyond PoE2's rounding
(a cost reduction rounds up, a cooldown rounds up to the 33 ms tick), and no content may reach a free skill; basic
attacks have a base cost of 0 that anything may modify; no auras, no persistent skills and no Spirit.

## 1. Cost curves

- **Cost lives on each gem level** (`cost = { Mana = n }`); channelled skills pay per minute (`Data/Costs.lua`,
  `ManaPerMinute`).
- **Growth from level 1 to 20:** attacks about ×7 (82 gems; Boneshatter 9 → 60), spells about ×10–11 (28 gems; Fireball
  10 → 104, Arc 8 → 81, Spark 5 → 56). Spell damage grows ×28 over the same range, so cost per damage falls with level.
- **0.3 lowered the curve's exponent, mostly past level 20,** keeping the campaign "relatively intact"; GGG gave no
  numbers.
- **The game's gems:** each carries 40 authored cost levels; the Act I gems rise ×7 from gem 1 to gem 20 (Pile Driver
  6.6 → 46.2, Overcharge 10 → 70, Scatter Blast 6 → 42: `Content/Gems/Skills/Skill_*.asset`, `Levels[].Cost`).
- **A support's cost multiplier is a "more"** on the skill's cost (`Modules/CalcActiveSkill.lua`). Most 0.5 supports
  are 100%; 115 are 120%.
- **Weapon-granted skills and default attacks cost 0 Mana since 0.5,** "meaning that they can now gain additional
  costs. This includes default weapon Attacks, item-inherent Skills, and any Triggered Skills from Support Gems and other
  sources" (GGG's 0.5.0 patch notes, "Skill Changes"). The game's basic attacks have a base cost of 0, and anything may
  modify it (`Docs/SkillMaths.md` §3). They take supports, so whether a given support adds a cost to them is a
  question each support's spec answers.

## 2. What mana is for (the stance behind the numbers)

- **Mana is friction for casters, not attackers.** GGG has said attacks are "meant to have cheaper costs"; an Int
  character "is supposed to have to deal with [it] to at least some degree"; 0.3 went too far.
- **Costs can differ by skill only because nothing reserves mana** (GGG, ExileCon 2023). The Diablo II designers: the
  mana pool exists to stop skill spam.
- **Mana growth per level is a lever:** Diablo II Resurrected 2.4 halved per-level mana growth on underused skills.
- **Evidence from play** (observed in recorded PoE2 playthroughs, not data): one run (0.4) shows "Out of mana!" 12 times
  in Act I, 7 in bosses, with 98 mana at level 9; a slam warrior (0.1.0) sits under 20% mana 14–18% of the time from
  Keth on, with costs 29–30 and 44–46 against 173 maximum; the default attack costs nothing.

## 3. The sustain check (every skill spec)

1. Cost per second = cost ÷ use time at the gem levels a character of level 1 to 20 can use (levels 1–6 on PoE2's
   requirement table).
2. Against the character's mana regeneration and pool at the same levels (`Docs/CombatMaths.md` §1 for pools; the
   skill sweep computes it).
3. **There is no settled pass band.** Sustain is reported as information (`Docs/SkillMaths.md` §3 "Mana sustain"). A
   band is an open design question: a recommendation goes with the numbers, never a settled band.
4. A sustain check names its seed or harness output, or says it's hand arithmetic.

## 4. Cooldowns only with a reason

- **GGG avoids cooldowns and resource generators as the way to force rotations.** GGG has said: "We don't want to have
  skills … with a long cooldown without a reason that feels very appropriate for the skill" (ExileCon 2023). Earlier,
  quoted by the press: "We really try to avoid using cooldowns".
- **Duelist cooldowns sit on movement, warcry, buff and nova skills only:** Rending Dash 4.5 s, Intimidate 8 s, Blade
  Conduit 6 s, Echoing Strikes 12.8 s (pre-1.0 Duelist data: check it again when PoE2 1.0's data is out).
- **Never share a cooldown implicitly** (Diablo II Resurrected's biggest fixes cut or un-shared casting delays). A
  shared cooldown is stated where it exists: PoE1's Steelskin "Shares a cooldown with other Guard skills"; 2023's Fist
  of War shared one across all skills so the player chooses.
- **The game:** `SkillDefinition.Cooldown`, seconds from the use's start (`SkillDefinition.cs`; `SkillUser.cs`),
  rounded up to the 33 ms tick by `SkillTiming.Cooldown` (`Supports.cs`): 0.5 s lasts 0.528 s, 0.495 s stays
  0.495 s (`Docs/SkillMaths.md` §4). A spec states the base, and its acceptance numbers state the ticked value. No
  Act I gem has a cooldown (`Cooldown: 0` in each asset).

## 5. Floors

**The game:**
- Cost, cooldown and use time follow PoE2's order and rounding: `Docs/SkillMaths.md` §3 ("Cost modifiers", "Minimum
  cost") and §4 ("Cooldown", "Fastest use") hold the game's rules as built; the code is `SkillTiming` in
  `Supports.cs`. Read those rows rather than a copy here.
- A wind-up cancelled refunds its cost (`AbilityRules.cs`).

**PoE2:**
- **Cost:** reductions round **up**, increases round down, and the result is never below 0
  (`Modules/CalcOffence.lua`: increased and reduced cost, then the more and less multipliers). So against increased,
  reduced, more and less a cost of 1 or more stays at 1 or more until reduction reaches 100% (arithmetic:
  ceil(0.5 × 1) = 1). Two later steps aren't rounded up: cost efficiency divides with no rounding (1 ÷ 1.5 = 0.67), and
  Life/Mana Mastery's share of the mana cost floors it, which can take 1 to 0. The game has neither a cost-efficiency
  stat nor a life cost. No other floor found.
- **Cooldown:** rounded up to the 33 ms server tick unless the skill stores several uses (`Modules/CalcOffence.lua`;
  `Modules/Data.lua`), so a positive cooldown is at least one tick; a 0.1 s minimum applies only with Temporalis. No
  floor as a share of the base.
- **Speed:** action rate capped at the server tick rate, about 30 a second (`Modules/CalcOffence.lua`).

**Diablo IV** (Blizzard's own account): cooldown reduction made skills near-instant and "begins to dwarf" other
choices; Season 4 capped cooldown reduction from **gear** at 75% and area at 100%, while the skill tree and legendary
powers may still pass the cap.

**So:** PoE2 has no floor the game can copy beyond the tick and the round-up rule, and the game takes those two and
sets no floor of its own. A floor value is an open design question: state it as a question with a recommendation,
never as a settled default. Tests either way: cost and cooldown under every reduction the game can stack.

## 6. Persistent skills: spirit is excluded

The game has no auras or persistent skills now and no Spirit; every class budgets mana. Auras are an open design
question for later, and the evidence below is what that question starts from.

- **GGG's reason for spirit, in its own words:** in PoE1 players reserved mana "to the line", so skills couldn't be
  balanced by mana cost; spare sockets and mana became permanent buffs. Spirit freed mana costs to vary and gave
  triggers and minions a budget; "If it has a spirit cost then we can balance around it" (ExileCon 2023).
- **Chris Wilson calls self-reserved auras "fine";** the aurabot problem was one player's sacrifice boosting a party.
- **The gates GGG and Blizzard named:** reservation, a cooldown, or earning it (GGG); a skill slot, "the weight of an
  ability" (Blizzard, on Diablo IV); Blizzard's three models: one aura at a time (D2), a slot plus a cooldown or
  duration (D3), cooldown buffs (D4).
- **The options:** PoE1 mana reservation; life reservation; none (cooldown or duration buffs); a hard slot count; move
  buffs to the tree or items. A new flat budget fed by quests and items is spirit renamed: proposing one is an open
  design question, stated as a question with a recommendation, never as a settled default.
- **No skill spec has designed a persistent skill yet.** When one is proposed, how it is paid for is decided then.

## 6a. PoE2 1.0's cooldowns (ExileCon 2026)

What GGG showed at ExileCon 2026, before 1.0's release (11 Dec 2026). Check it again when PoE2 1.0's data is out.

- **Trap skills all have cooldowns with uses** (Shrapnel Trap 3.00 s, 4 uses, cost 0; Electrocution Trap 4.00 s, 3
  uses), balanced against fast throws (read from the game text on screen). GGG: this failed in PoE1 "due to support gem
  pressure, but support gem pressure is not a thing in PoE 2".
- **A cooldown that resets on kill:** Shroud, 8.00 s, "While not in Stealth, killing an enemy resets this Skill's
  Cooldown", so hit-and-run works when a pack dies and "you can't spam it on bosses".
- **Cooldowns don't recover in stealth;** "even just a 100 millisecond cooldown … you can only use it once from
  stealth" (this quote is from a machine transcript, not checked by ear).
- Matches §4 (cooldowns only with a reason): each 1.0 cooldown above comes with its reason.

## 6b. The melee inspiration's costs and cooldowns (pre-1.0 evidence)

Read from tooltips shown in pre-1.0 videos of the Duelist and the Shadow: observed from footage, not data, so check
every number again when PoE2 1.0's data is out. They are magnitudes and trade-offs to size the game's own mechanics
against, not a list of skills to rebuild (`references/principles.md`).

- **Cooldowns sit on the movers, the traps and the buffs; the fillers and strikes have none.** Shroud 7.40 s at gem 13
  (8.00 s at gem 1, §6a), reset on a kill; Rending Dash 4.90 s at gem 5, 4.5 s at 13; traps 3.00–8.00 s with two or three
  uses (Freezing 6.00 s, 2; Concussive 6.00 s, 3; Fire 6.00 s, 2; Poison 3.00 s, 3; Electrocution 4.00 s, 3; Null 5.00 s;
  Cluster 8.00 s); Contingency Plan 50.00 s refreshes them; Intimidate 8.00 s, Whispers of the Damned 6.00 s, Blood Rage
  8.70 s, Echoing Strikes 12.80 s at gem 1 and 12.00 s at gem 5. None on Bloodied Blade, Charged Slash, Sand Scour,
  Engage, Haemorrhage, Perforate, Viper Strike, Blade of Night or Shadow Assault.
- **Some cooldowns fall with gem level:** Rending Dash 4.90 → 4.5 s (gems 5 → 13), Echoing Strikes 12.80 → 12.00 s (1 →
  5), Shroud 8.00 → 7.40 s (1 → 13). Whether 0.5's gems do the same wasn't checked: read 1.0's level rows when its data
  is out.
- **Act I's costs** (Kondyss's Gamescom 2026 run, gems 1 → 5): Bloodied Blade 9 → 15 mana, Charged Slash 4 → 8, Sand
  Scour 8 → 13, Engage 10 → 17; at gem 5 Earthrend 8, Haemorrhage 7, Perforate 7, Rending Dash 19, Intimidate 30,
  Echoing Strikes 27, Blade Plunge 12.4 a second. The cheapest tier-I strike, Charged Slash at 4, was Kondyss's on most
  packs (an inference from the effects on screen).
- **An added attack time is a price:** Bloodied Blade "+0.50s" (1.27 s dual, 1.4 s two-hand, the slowest on Kondyss's
  bar) and Sand Scour "+0.25s" pay for their stance entry in time, not mana.

## 7. Checks for every spec

- Cost per level with its source; growth against PoE2's ×7 (attacks) or ×10–11 (spells), or a reason.
- Sustain at the gem levels a level-1 to level-20 character can use.
- A cooldown only with its reason written; never shared unless the tooltip says so.
- Cost and cooldown under every stacked reduction: no cost reaches 0 and no cooldown collapses (the game sets no
  floors, §5).
- No reservation, aura or persistent skill of any kind: the game has none now (§6).
