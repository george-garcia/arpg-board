# Combos and triggers: the combo rule, the trigger rule, branching

How to design a combo so every skill still works alone, how to make a triggered skill safe, and the branching
arithmetic every trigger spec shows. Template fields: `templates/skill-spec.md` ("How it works alone", "Setups and
payoffs"). PoE2 readings are from Path of Building for PoE2 at v0.23.1 unless a line says otherwise.

## 1. The combo rule

The game's rule (`Docs/SkillMaths.md` §7): every skill works alone first; combo tags (Setup, Payoff, Detonator) go
only on skills in a combo.

1. **Each skill works alone first.** GGG's own correction after 0.2, as reported by the press: assuming players use
   many skills, they didn't check each skill as a possible main endgame skill, and called it a "mistake". A spec gives
   the skill's damage, coverage and cost used alone before any setup or payoff.
2. **Then its setups and payoffs,** each with a combo tag from one fixed list (`skills-and-gems/tags-and-keywords.md`
   §4).
3. **Combos are optional, rewarded, never forced.** GGG has said: "you don't feel like you have to do combos you feel
   like you want to do combos"; a skill that would be the only button ends on the cutting-room floor. Diablo III cut
   Zeal to a rune for the same reason.
4. **Check combos at endgame, not only in the campaign.** GGG has said 0.2's Armour Piercing then High Velocity Rounds
   "is just worse than you just using high velocity rounds", which it called "really bad"; "the combos that work early
   game still work late game". For the game, check at the levels balanced now (to 20).
5. **Monsters must be able to break combos,** or play degenerates into "1 2 3 1 2 3"; fast monsters aren't comboed
   (GGG's words). Combos are situational.
6. **A combo needs its finale.** GGG has said: "when I do A B C D and do my combo piece does it land or is it just like
   meh"; some combos lack "the finale piece". A setup with no payoff is a design gap, not a balance one (an inference
   from the same interview).
7. **A consumer upgrades the debuff rather than removing it,** which stops the combo repeating at once and makes a
   rotation by itself (GGG, in the Third Edict Q&A). A pattern, not a rule; the example is armour break, which the game excludes.

**Hooks that need no excluded mechanic** (PoE2's own examples, from GGG's reveals and PoE2's data):
- **Ground effects** as the shared interface: Whirling Slash absorbs ground fire and Twister inherits it; Permafrost
  shots leave crystals that pay off on monster movement.
- **Objects left behind** and one detonator: spears in the ground set off by Thunderous Leap; the Duelist's Buried
  Blades charged by lightning (pre-1.0 Duelist data).
- **A debuff other skills read:** Bleeding and Blood Loss shown on the monster's life bar, paid off by Blood Hunt;
  Haemorrhage ruptures Bleeding, Rending Dash consumes Wind Blades (pre-1.0 Duelist data).
- **Infusions, freeze then shatter, oil then ignite.** The game's freeze and ignite rules are in
  `Docs/CombatMaths.md` §3.
- **Stances:** hold a button to enter; other skills change from the stance. They are the Duelist's signature system:
  an example of a state other skills read, never the game's to copy. The game has no sword stances
  (`references/principles.md`).

**Built on excluded mechanics, never ported:** armour break, heavy stun and Primed for Stun, electrocute, pin, charges,
Parried as PoE2 makes it (`references/principles.md`).

## 2. The trigger rule

Big skills will be triggered by spammed ones later, so many casts overlap. `Tags.Triggered` exists
(`Assets/Game/Core/Stats/Tags.cs`); nothing in the game triggers a skill yet.

The rule, each line with its evidence. `Docs/SkillMaths.md` §7 holds the game's short form: an internal cooldown;
triggered skills pay their cost, aren't casts and trigger nothing; energy by cast time; every trigger spec states
r = p × M.

1. **An internal cooldown on every "on hit", "when struck" and "on cast" trigger** (Blizzard's practice: Diablo IV
   0.2 s).
2. **Triggered skills aren't casts:** they don't count where a modifier says "when you cast". Diablo IV fixed endless
   Teleport by making an evade affix count "only … intentional cast" (Blizzard's own account).
3. **Triggered skills don't trigger others** (the provenance tag).
4. **Triggered skills pay their cost,** sometimes more than a hand cast (GGG, on PoE1 3.15); in 0.5, triggered skills
   from supports cost 0 Mana so added costs apply (GGG's 0.5.0 patch notes).
5. **What it takes to trigger scales with the triggered skill's cast time:** PoE2's meta gems gain energy per event, and
   the energy needed grows with the socketed spell's base cast time. GGG has said: "if it has a long cast … it will take
   a lot longer to trigger" (Cast on Critical: Path of Building for PoE2, `Data/Skills/act_int.lua`). This is what
   makes the planned spammed-to-big trigger balanceable without spirit; that is an inference, not verified.
6. **A trigger on an ailment uses buildup,** so a weak cheap skill can't farm it: GGG has said ignite buildup made
   ignite triggers safe. The game's ailment rules are in `Docs/CombatMaths.md` §3.
7. **In PoE2 a trigger's limiter is its spirit cost.** GGG has said: "If it has a spirit cost then we can balance
   around it". The game has no Spirit, so it needs another limiter: rules 1 and 5, a mana cost per trigger, or a slot.
   Which one is an inference from the options, not a settled rule.

## 3. Branching: the arithmetic every trigger spec shows

- Each triggered event re-triggers with chance p on each of M targets: **r = p × M.** For r < 1 the expected events per
  root are 1 ÷ (1 − r): 2 at r = 0.5, 5 at 0.8, 10 at 0.9, 20 at 0.95. At r ≥ 1 the cascade is unbounded.
- **Any loop that can reach r ≥ 1 needs a structural break** (provenance tag, internal cooldown, decay, slot cost);
  tuning numbers alone won't do it.
- **Splitting and copying multiply too:** Blizzard has said stacked Flameweaver firewalls split Firebolts
  multiplicatively and crashed Diablo IV's servers; Hurricane scaled "basically infinitely". A projectile that splits or
  a copy that copies counts as a branch.
- Grim Dawn shares one cooldown across a multi-summon's units so proc chances don't multiply with unit count (a
  community account, not the developer's).

## 4. Tests

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Worst trigger loop | every support in the catalog plus any item proc, every pair, in the skill sweep | events per root < 1 ÷ (1 − r_max) for the r the spec states; no r ≥ 1 | add a structural break (§3); never retune alone |
| Triggered isn't a cast | a "when you cast" modifier with a triggered skill | it doesn't fire | fix the provenance check |
| Triggered can't trigger | a triggered skill with a trigger support | the support doesn't fit or does nothing | fix fit or the tag |
| Trigger rate vs cast time | the same trigger with a short and a long spell | rate ∝ 1 ÷ cast time, as the spec says | retune the energy rule |
| Combo alone | each skill's DPS alone against its DPS in its combo | alone is viable (inside the band, `skills-and-gems/power-budget.md` §4); the combo is rewarded, not required | rebalance the base before the payoff (GGG's fix: cut the stacked part, keep the base) |

## 5. Checks for every spec

- How it works alone, then its setups and payoffs with their combo tags.
- Every trigger: its internal cooldown, provenance, cost, rate rule and branching factor with the arithmetic.
- No combo hook built on an excluded mechanic.
- A combo names its setup, its convert or build step and its consumer, and the skill each lives on, so it takes at least
  two skills; unlimited stacking alone isn't a combo (`references/principles.md` XC5).

## 6. PoE2 1.0's combos (ExileCon 2026)

Everything in this section is what GGG showed and said at ExileCon 2026, before 1.0's release (11 Dec 2026). Check it
again when PoE2 1.0's data is out.

- **Resource combos run in three steps: apply, convert or build, consume.** Poison converts to necrotic poison that
  stacks without limit, then a consumer: "at least two skills required as part of a combo". Bleed builds blood loss;
  Haemorrhage compresses the bleed and keeps the blood loss; Rending Dash consumes it, "to kind of double dip". Chaos
  damage over time builds decay; Soul Extraction pulls it out for burst. Darkness is applied by Engulf in Darkness,
  then spent from stealth. This is the shape of the Setup and Payoff tags (§1).
- **Traps go off in the order placed,** "each trap can interact with at least three others", eight types. GGG plots the
  synergies on a graph and counts each trap's ins and outs so there are no dead ends: "lots of different reasons to use
  different traps in lots of different orders, not just like linear developer-approved synergies". A check worth
  borrowing for a combo set: every member both sets up and pays off something.
- **A setup skill weak alone, on purpose:** Ethereal Knives backflips out of stealth "to make you not want to use it
  when you're not in stealth … It's sort of intended to be a combo piece", and GGG may undo it. The counter-example to
  §1's "works alone first". An inference, not verified: it fits a class of many setup skills, not a gem someone plays
  as a main.
- **Several hits in one use beat alternation:** Shadow Extraction hits twice, three times dual wielding, "50% more
  shades … one attack that has more hits in it".
- **Triggered skills:** a support's triggered skill takes the supported skill's level and its attack or spell type; "a
  trap exploding is a literal triggered skill". §2's internal cooldown and cost still apply here; 1.0 adds nothing on
  branching.
- **Shared keywords:** Buried Blades became one keyword after starting as per-skill code, "I love keywords"; any
  chaining lightning skill, "including bow", charges them.

## 7. The melee inspiration's chains: the Duelist and the Shadow (pre-1.0 evidence)

Read from the tooltips shown in pre-1.0 videos of the Duelist and the Shadow and in Kondyss's Gamescom 2026 run. These
are observations from footage, not data: check every quoted number again when PoE2 1.0's data is out. Each chain is
three or more skills, and each member both sets up and pays off (the trap graph's rule, §6). They show how a chain is
built and timed, never a chain to copy: Buried Blades, Ready Stance, Shades, stealth and their pay-offs are PoE2's
mechanics, and a chain of the game's puts down, changes and cashes in its own (`references/principles.md`).

| Chain | Put down | Change | Cash in | Act I tiers |
|---|---|---|---|---|
| Buried Blades (Duelist) | Earthrend: "a blade to erupt at its terminus", or "a series of blades along the length of the fissure" from Ready Stance | Charged Slash or Blade Conduit: "Charges Buried Blades on Hit" (blades "charge for 4 seconds when Hit by Lightning beams") | Blade Plunge: "All Buried Blades explode after you finish Channelling"; holding longer "primes" them | III, I, V: runnable by the end of Act I at gem 5 |
| Bleeding (Duelist) | Bloodied Blade, Perforate, a Blood-Enhanced Cyclone bleed | Haemorrhage: "Bleeding targets Hit have their Bleeding Ruptured, causing the Bleeding damage to be dealt more quickly" (200% of the hit, 400% on the Final Strike, gem 5) | Rending Dash: "Consumes the target's Blood Loss" (70% of it at 10% of maximum life a second) | I or V, III, V |
| Ready Stance (Duelist) | hold Bloodied Blade or Sand Scour | warcries and Rending Dash keep it | the spenders' variants: Charged Slash's spin and chaining projectiles, Haemorrhage's Final Strike at once, Earthrend's row of blades, Perforate's drill at once, Sword Slash's shockwave | I, then I–V |
| Shades (Shadow) | Blade of Night, Null Trap or Duplicity: Engulf in Darkness | Shadow Extraction consumes it, "manifesting a Shade" (once more on a rare, twice more on a unique) | Shadow Assault's Final Strike: the other Shades "teleport to the target and repeat the dash"; Eclipse keeps Shades from expiring | III, VII, V: not before tier VII |
| Impale (Shadow) | Shrapnel Trap, Ethereal Knives, Whirling Blades, Cluster Trap impale | — | Freezing Trap ("Extracts Impale 1 time on Hit": ice shards), Electrocution Trap, Blade Vortex extract | I, I |
| Poison (Shadow) | Viper Strike (100% more poison magnitude) | Pestilent Volley: knives "Spread the largest active Poison" in a gas cloud | Fire Trap, a Detonator: "The cloud will detonate if hit by a Detonator skill or Ignited Ground" | I, III, V |
| Stealth's traps (Shadow) | Shroud into stealth | traps thrown in stealth wait | leaving stealth sets them off in the order thrown (Shrapnel's impale, then Freezing's extraction, then Concussive's shatter); Detonate does it on a boss, "with more damage and area of effect" | I, then I–IX |

- **Cheap entries, short windows.** Ready Stance is a held button and stealth a dash; each is spent by the next skill
  (`skills-and-gems/weapons-and-skills.md` §9). This is an inference from the footage.
- **The stance upgrades rest on excluded mechanics** (Blood Stance on Parried or a frenzy charge, Sand Stance on a heavy
  stun or a frenzy charge); the chains above don't, except that Duplicity is a parry skill and Electrocution Trap's lock
  is electrocute.
- **What players ran at Act I's levels** (Kondyss, observed from the effects on screen): Parry, a held Bloodied Blade
  into Ready Stance, a Readied Charged Slash. P4wnyhof, a community creator: the Buried Blade chain is open "with level
  5 skills".
