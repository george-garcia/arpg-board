# Weapons and skills: what each class accepts, granted skills, swords, mauls, bows, the arm cannon, Parry

Which skills each weapon class accepts and why skills stay locked to a class, how movement lives in skills, basic
attacks and granted skills, and what PoE2 shows for swords, mauls, bows, crossbows (the arm cannon's nearest model),
shields and the melee sets the game takes as inspiration. PoE2's tables are in `skills-and-gems/poe2-gem-baseline.md`;
the game's gems are in `Docs/SkillMaths.md`. Path of Building readings are of v0.23.1 (`src/`).

The game's rules this file reasons from (`Docs/SkillMaths.md` §2 and §6): no item grants a skill; every weapon's basic
attack levels with the character as PoE2's default attacks do, Chaos Bolt too (a deliberate deviation from PoE2's wand
rule, so that Chaos Bolt is just like all the other basic attacks); supports sit on the character's basic-attack row; two
weapons hit with both at 30% less damage; `ArmCannon` is a weapon tag and `Ranged` is PoE2's ranged-attack type; the game
has no Parry; the game has no dedicated movement skill, and movement follows PoE2 (§1a); sword skills are the game's own
on PoE2's curve, with no stances.

## 1. The rule: skills belong to a weapon class

- **Skills stay locked to their weapon type, and that lock is the weapon's identity** (Jonathan Rogers, 2025): "a lot of
  the
  identity of the weapons is you know comes from that". Cross-weapon play comes from weapon swap or a build-enabling
  unique, not from loosening the lock.
- **Mobility is set per weapon, from its feel:** spear most, then sword, then mace (GGG has said so).
- **Cross-weapon skills come later, with a cost of their own:** GGG has said 0.5's runic skills were limited by a new
  resource
  because mana was too loose a limit. For the game, any skill usable across classes
  needs a limiter the weapon-locked skills don't share (an inference).
- **Every attack spec names the classes it accepts.** The field is
  `SkillDefinition.AllowedWeapons`; none means any melee weapon or bare hands.
- **Five classes:** wands, swords (one- and two-handed), mauls, bows, arm
  cannons (`Docs/ItemMaths.md` §1). Axes, daggers, claws, staffs and one-handed maces are parked: their tags and basic
  attacks stay for old
  saves and tests, with no new content.

## 1a. Movement lives in skills

- **The game's rule:** movement follows PoE2: a skill may carry any movement its PoE2 counterpart has, toward an enemy,
  away from one or anywhere else, with whatever hit or effect goes with it. For example: a leap, a charge, a dash, a
  step back, a backflip, a teleport. The examples are not a limit. Gap closers, escapes and travel attacks are all
  allowed. No skill is required to move: many are used in place, such as a trap thrown where you stand. Whether a skill
  moves depends on its purpose and how it's used, judged with its whole skill set in view. What matters most is how the
  class's skills work together and combo. The game has no dedicated movement skill.
- **Why, from GGG** (said through press coverage): "PoE1 relies on dedicated movement skills such as Flame Dash. In PoE2
  movement is built into skills,
  and some of those skills need a monster target to move to". A dedicated dash skill does Flame Dash's job, which is why
  the game has none. PoE2's dodge roll
  is every class's dodge, no gem (the game's: `Docs/Specs/combat/SPEC-046-dodge-roll.md`), not a reason to keep
  movement out of skills.
- **Mobility per weapon:** spear most, then sword, then mace (GGG has said so).
- **PoE2 1.0 keeps building it in** (ExileCon 2026): "both of the Ready Stance skills have
  movement baked into them", and "dash all over the place is a huge leg up" for melee against casters and bows;
  "swing forwards or backwards while moving" is one of the sword's verbs; Warrior
  skills that "couldn't move while you're attacking" were fixed (the last heard from a machine transcript, not
  verified).
- **How a spec applies it:** because the game's skills are its own design, a skill's movement is designed for its
  purpose in the game's own
  set. Its PoE2 counterpart's movement (its `can_perform_skill_while_moving`, a travel or leap, a step back) is what it
  may carry and what sizes it (the dash band, the step's length, a usable-while-moving flag), named with its source as
  any number is (`references/principles.md`); it is never carried over because the counterpart has it, and the mechanic
  that goes with
  it (what the move sets up or spends) is the game's own. A skill with no PoE2 counterpart (the arm cannon's) has its
  movement
  judged by its purpose in the weapon's whole set. Movement is never
  added skill by skill, or until each weapon has some: the set and how it combos come first. A tree node may move
  a skill (Rending Strike's Lunge; Pile Driver's Advancing Ram).
- **How PoE2 places it, read in the client** (0.5.5.10; the gem-by-gem table is
  `Docs/Studio/research/game-design/skills-gems/O_poe2_movement.csv`, the reading beside it
  `O_movement_placement.md`). Client data unless marked:
  - **Ranged sets move by using their skills while moving**, not by built-in movement: spells 37 of 43, crossbow 23 of
    25, bow 14 of 19. What stands is a charge-up, a buff or a placed thing.
  - **A ranged set builds in few moves, and at Act I's tiers (1–5) only the bow's escape:** the bow's Escape Shot (tier
    1, leaps back) and Spiral Volley (tier 13, spins forward as it fires); the spells' Lightning Warp (tier 9, a finisher
    that teleports into an enemy under the cull threshold) and Comet and Lightning Conduit, which hop back when aimed
    close (tiers 11, 13); the crossbow none.
  - **Melee sets stand to strike, with a short step on most strikes and slams** (`melee_conditional_step_distance`,
    0.5–2.6 m at 0.1 m a unit; 1.0 m on the default strikes: the game's `MeleeStep`), and move in a few gap closers and
    escapes, more for the more mobile weapons: quarterstaff 12 of 21, spear 6 of 22 (and 7 throws that move), talisman
    5 of 16, mace 3 of 18 (Rolling Slam's advance at tier 1, Leap Slam at 7).
  - **A dash to an enemy reaches 3.0–7.5 m and needs the enemy** (`base_melee_dash_range`: Killing Palm, Cull The
    Weak, Rake, Blood Hunt; Flicker Strike and Lightning Warp teleport to one); **a leap or a charge goes to a point**
    (Leap Slam, Vaulting Impact, Thunderous Leap, Stampede, Shield Charge).
  - **A move is a setup or a payoff in the set's combo, rarely a skill alone:** a dash that grants a charge on a kill or
    consumes an ailment, a leap or dash that sets off what a standing skill placed (Gathering Storm through Tempest
    Bells; Thunderous Leap on Rapid Assault's spearheads), an escape that sets up the next skill (Escape Shot's freeze
    for Snipe; Disengage's charge for Spear Throw). The examples are GGG's text; the pattern is an inference.
  - **Escapes are short and cheap:** most moves have no cooldown; the backward ones that cut into other skills 1.5–2 s
    (Disengage, Cross Slash). The dodge roll stays every class's; Blink and two others replace it, gems of no weapon.
  - **Swords:** PoE2 0.5 ships none (the client's sword rows are `[DNT-UNUSED]` placeholders, leads only); the
    pre-1.0 set paired Charged Slash and Earthrend's Buried Blades with Rending Dash, a travel attack that pays them off
    (from community sources, pre-1.0).
- **Where the game stands** (`Docs/SkillMaths.md` §6, Usable while moving and Melee step): every gem's moving flag
  matches its PoE2 row, Storm
  Slash's and Rift Cut's taken from Cleave and Rending Strike for want of one; the melee step is on the basic attacks and
  Pile Driver only (Hydraulic Slam 0 against Earthquake's 1.0 m); none of the ten Act I gems builds in movement; movement
  lives in Lunge (a 4 m step to the enemy, inside PoE2's dash band) and Advancing Ram, both tree nodes. Open design
  questions, each to be stated as a question with a recommendation, never as a settled default: the step copied onto
  Hydraulic Slam, Cleave, Rending Strike and
  Storm Slash; Storm Slash usable while moving; a travel node in Rift Cut's tree; a Leap Slam form in Hydraulic Slam's
  tree when it is written. Those four belong to the redesign of the melee sets as a whole, not to a gem-by-gem change.
  The recommendations that stand beside them: Overcharge kept braced; no built-in movement for the wand, bow and
  cannon; no
  movement gem in the ten.
- **The melee inspiration:** the Duelist's, the Shadow's and the Druid's sets, read for how
  they combo, move and pay off and for the numbers the game's are sized against, their mechanics never copied; the
  Duelist's
  and the Shadow's are read tooltip by tooltip in §9.

## 2. Basic attacks and granted skills

**The game's rules** (`Docs/SkillMaths.md` §5 and §6; `Docs/Specs/combat/SPEC-012-basic-attacks.md` §4):
- Every weapon gives a basic attack, named on the tooltip. No item grants any other skill: any other item skill is a new
  gem.
- Wands have no damage stats; every wand's basic attack is a spell, Chaos Bolt, without Withered.
- The basic attack is a skill gem that fills a row of its own, can't be removed, comes only from the equipped weapon and
  takes supports, which sit on the character's basic-attack row. It levels with the character, as PoE2's default attacks
  do. It has no tree for now.
- One copy of each skill gem.

**In the code:** a basic attack's level is `SkillGems.LevelAt` from the character's level
(`Assets/Game/Gameplay/Progression/PlayerSkillBar.cs`). A weapon's skill
must be among the catalog's basic attacks or the game stops at startup (`ContentCatalog.cs`). Five skill rows
(`CharacterState.cs`); support sockets per skill are a rule, 3 today (`ProgressionRules.cs`,
`GameRules.asset`), at most 6 (`CharacterState.cs`).

**PoE2's model:**
- **Level from item level:** level 1 at item level 1–2, 2 at 3–5, … 13 at 52–57 (the community wiki's gem socket page);
  the gem requirement column carries the same steps on: 14 at 58, 15 at 64, 16 at 66, 17 at 72, 18 at 78. On screen in 0.5:
  requirement 84 grants level 19, requirement 90 grants level 20, on eight
  uniques (GGG's 0.5 reveal). So the item-level curve **is the gem requirement column** (0, 3, 6, 10, 14, 18, 22, 26,
  31, 36, 41, 46, 52, 58, 64, 66, 72, 78, 84, 90; `skills-and-gems/poe2-gem-baseline.md` §1).
- **Weapon-granted skills are balanced about three levels above their stated level,** because a good weapon stays in
  use (GGG has said so).
- **Granted skills fill skill rows and take supports** (0.2's panel: Parry and the spear's two skills each with two
  support sockets and an item-set level). In July 2023 the "Default Attack" row took none
  (ExileCon 2023): the game's basic-attack row takes supports, departing from that 2023 row on purpose.
- **Sockets on granted skills:** poe2db's table gives 2 / 3 / 4 / 5 at skill levels 1 / 10 / 15 / 20.
  A streamer's complaint (23 May 2026): the fifth support is gated behind the level-20 copy, so a popular unique's
  level-20 version is worth far more. A GGG developer that day: Jeweller's Orbs on
  granted skills "will be the goal", "for now you can't currently".
  The 0.5.0 patch notes' "Updates for 26/5/26" section then added "Lesser, Greater and Perfect
  Jeweller's Orbs can now be used on items with skills on them to increase the number of sockets on the item's granted
  skills. Using a Jeweller's Orb on Items with multiple skills will affect all skills on that item" (forum thread
  3932540). So the developer was right on 23 May, and the feature shipped with 0.5.0 on 29 May.
  The lesson (an inference): **sockets tied to an item-granted
  skill's
  level make one item level worth a whole support.** The game's basic-attack row follows PoE2's socket ladder on a level
  that comes from the character, never from an item (`Docs/SkillMaths.md` §5, Sockets per skill).
- **GGG's 2019 lesson:** "a level 10 version of the skill … by late game … is going to start losing
  efficiency quite quickly", so ascendancy-granted skills levelled with the character (ExileCon 2019). The game's basic
  attacks level with the character for the same reason.
- **Item-granted skills on uniques** are the most expensive content GGG makes (GGG has said so). Every
  new granted skill is a new gem's worth of design.

**What a granted-skill spec must say:** what sets its level, whether supports, +gem levels and the
tree apply, its cost (PoE2's are 0 Mana since 0.5, so added costs can apply: the 0.5.0 patch notes, "Skill Changes"),
and what two held weapons grant.

## 3. Swords (pre-1.0)

- **Sword Slash** is the default attack: 100 / 191 / 312% at gem levels 1 / 10 / 20, the curve of every 0.5 default
  attack (RePoE's export, a cross-check). Dual-wielded it shows 0.48 s and no cost (GGG's Duelist deep dive;
  a playthrough's tooltip reads 0.77 s with one weapon).
- **Fifteen sword gems at one level each** (mostly 13), from poe2db's pre-1.0 datamine
  (`Docs/Studio/research/game-design/skills-gems/F_poe2_sword_skills.csv`). Every sword number is **provisional until
  PoE2 1.0 (11 Dec 2026) and Path of Building's 1.0 export**.
  Four gems scale ×1.41 from 13 to 20, Sword Slash's curve (GGG's Duelist deep dive).
- **Each sword setup has a playstyle:** one-hand, two-hand and dual wield; dual wield is the one that parries
  (GGG has said so). Two-hand-only gems exist (Blade Plunge, Worldcutter, Infernal Step): adopting
  them needs more two-hand sword bases.
- **Dual wield is two hits** for the game: both weapons hit, each at 30% less damage
  (`Docs/Specs/combat/SPEC-012-basic-attacks.md` §5).
- **Stances** (PoE2's; the game has none): entered by holding the button; warcries and Rending Dash keep it;
  GGG's entries run through frenzy charges, heavy stun or Parried, all excluded or dependent; supports, uniques and
  blood pools are other routes (GGG's Duelist deep dive and Q&A).
- **The 1.0 set as tooltips show it** (§9): sixteen skills, Blood Rage new at tier IX and Rain of Steel at XIII;
  Slicing Winds is in the Gamescom build's list but not vaal.tools' November one; Ready Stance's rule is its own
  tooltip text; Haemorrhage ruptures 200% (Final Strike 400%) at gems 5 and 20 against GGG's Deep Dive 250% (500%) at 13.
  Observed on pre-1.0 builds, not verified.

## 4. Mauls

- A maul is a two-handed mace: Mace Strike two-handed, 1.5 m reach
  (`Docs/Specs/combat/SPEC-012-basic-attacks.md` §4).
- PoE2 0.5 has 14 mace gems (+1 two-hand only, Supercharged Slam). Boneshatter and Sunder run on mechanics the game
  excludes (stun,
  armour break).
- **Timings from play:** Rolling Slam's first slam lands 1.00–1.05 s after the press, attack time 2.33 s, half of
  1,158 presses dodge-cancelled (one playthrough on 0.1.x); Mace Strike 0.65–0.85 s between hits. Observed, not
  data.
- The dodge roll cancels any skill, which is what lets slow skills exist (GGG, ExileCon 2023).

## 5. Bows

- Bow Shot: 100 / 191 / 312%, 32.6 m/s, usable while moving (Path of Building, `Data/Skills/other.lua`).
- PoE2 0.5 has 18 bow gems (+2 spear-or-bow, +2 spear/bow/crossbow). No bow run in the playthroughs:
  no bow skill has a measured timing.

## 6. The arm cannon

**The game's rules:** closer to a revolver than a 1:1 crossbow; two-handed in the rules, drawn in one hand;
sustained damage on the
crossbow's line; attack speed is its main investment. Cannon Shot
fires 1.4 a second with no rounds or reload; **the identity is the later skills: "large blast explosions, lasers, and
reloading ammunition"**. The cannon's resource is heat, which replaced the cartridge of rounds; the forced vent is its
reload and Cannon Shot is never stalled by it: `Docs/SkillMaths.md` §6 (the arm cannon's heat, the arm cannon's gems),
`Docs/Specs/skills/SPEC-022-arm-cannon-heat.md` and `Docs/ItemMaths.md` §1.

**PoE2's model for ammunition skills** (Path of Building data unless marked):
- An ammunition gem is two skills: "Load X" pays the mana and sets the bolts; the hidden shot carries the damage
  (`Data/Skills/act_str.lua`: Load High Velocity Rounds and its shot).
- Reload = the base's `ReloadTimeBase` ÷ reload speed (`Data/Bases/crossbow.lua`, 0.8 s;
  `Modules/CalcOffence.lua`). Sustained rate = bolts ÷ (firing time + reload), with chances not to consume a
  bolt and to reload instantly (`Modules/CalcOffence.lua`).
- One-bolt heavy rounds are slow and strong; rapid ammunition trades multiplier for speed. Recoil exists as
  data on High Velocity Rounds (to re-check in Path of Building v0.23.1 before relying on it).
- **Grenades:** a 2023 grenade had a 3.00 s cooldown, 3 uses refilling one every 3.0 s, and a 4.0 s fuse
  (observed in GGG's 2023 Mercenary walkthrough). In 0.5 a grenade-only crossbow base with a revolver cylinder, the
  Trarthan
  Cannon, "Cannot load or fire Ammunition" and fires 1.40 a second: an item that redefines
  what a class fires. Explosive Fervour (10 s without grenade cooldowns, earned by mixing grenades) is a
  whole-skill change, not a "more".
- **The 2023 matrix:** the crossbow base set the shot (burst, rapid, power) and the ammunition its element and
  behaviour, a 3×3 grid close to a tree (GGG's walkthrough; "close to a tree" is an inference). Rapid Shot held 18 bolts,
  fired about 9.5 a second and reloaded in about 0.40 s (observed in the same footage).

**The reload test** (for every cannon skill that reloads or vents): **a reload must not push the player out of the
fight.**
DOOM cut reload because it "briefly made the player unable to attack and force us to disengage"; Hades turned a
move-while-fire gun into standing fire, a grenade and a reload (both from their developers). A
reload usable while moving, or one that is itself an attack, passes; a standing pause that makes players retreat fails
(an inference from DOOM's lesson).

## 7. Shields and Parry

- **The game has no Parry.** Shields grant no skill; block is passive.
- **PoE2:** the buckler grants Parry ("Grants Skill: Parry", 0.2 tooltip). Parry is **held, not
  timed**: timing is unreadable against packs, so it always parries and the follow-up handles the pack; the skill test
  is opportunity cost and clear feedback (GGG has said so). Parried enemies take more attack damage from the
  follow-up. Parry builds heavy stun on the player,
  which the game excludes. For 1.0: not mandatory, made reliable by enlarging the character against parryable hits;
  dual swords, bucklers and the armour/evasion shields can parry (GGG's Duelist Q&A).
- A playthrough's Parry: 0.75 s (pre-1.0, observed).
- **A rule that carries over:** which attacks a defensive skill covers must be readable (GGG has said so).

## 8. PoE2 1.0's swords, Parry and traps (ExileCon 2026; nothing here replaces a 0.5 reading until Path of Building's 1.0 export)

- **Ready Stance:** entered by holding the beach skill, Bloodied Blade: "Holding down the Skill places you in Ready
  Stance, or Blood Stance if it inflicted Bleeding" (game text); spent by using a skill it modifies, "use
  the skill, enter ready stance, and use another skill"; skill icons change while in it. It
  grew out of real martial stances animation couldn't afford, then "this short window of opportunity after using a
  skill". How long a stance lasts isn't said. The Duelist's signature system: evidence of how
  a window between skills reads and is timed, never a mechanic of the game's.
- **Blood and Sand Stance:** Blood from Bloodied Blade bleeding a Parried target; Sand from Sand Scour heavy-stunning;
  a frenzy charge bypasses either, "we don't necessarily want to lock you into having to parry".
  Both run through excluded mechanics; the game has no sword stances.
- **Parry** is "inherent to having a one-handed sword in your offhand"; "Dual Wield Sword Parry applies Parried";
  1.0 adds parried duration and range and a Ready Stance parry that dashes in and applies Parried;
  dual wield's reason "beyond numbers" is that an off-hand sword parries.
- **Dual wield:** penalties "changed for a number of skills", no numbers; skills add hits ("Performs an
  additional main hand Hit while Dual Wielding"); Perforate gets "100% more Area of Effect with Two Handed
  Weapons".
- **Bloodied Blade, gem 1:** 9 mana, +0.50 s added attack time, 60% damage, one- or two-hand sword; gem 19: 57 mana,
  178%, requires level 84 (game text).
- **Melee range:** "the idea of true melee … is not necessarily what is best … adding things that feel linked to the
  use of a sword … that do have that short to medium range"; the sword's verbs and shapes, "make sure that
  no two skills feel exactly the same".
- **Lightning on swords:** "difficult to do absolutely nothing elementally … I wouldn't necessarily want to freeze my
  sword … lightning".
- **Fixed attack time** is gone from melee "aside from a couple exceptions like Leap Slam" (heard from a machine
  transcript, not verified).
- **Traps are a weapon class in 1.0** (two-handed, ranged), Shrapnel Trap their basic attack, every trap skill on a
  cooldown with uses, plain attack damage. Not a game weapon class; recorded for the "skills belong
  to a weapon class" rule (§1), which 1.0 extends rather than breaks.
- **Gem level against character level** (game text): 8 → 26, 9 → 31, 11 → 41, 13 → 52, 19 → 84, 20 → 90.

## 9. The melee inspiration: the Duelist and the Shadow (evidence, pre-1.0)

**The game's rule:** the Duelist and the Shadow are the standard: they both have the most up-to-date combos,
movement and style; the Druid is also a good standard, its transformations its own. The study is
`Docs/Studio/research/game-design/skills-gems/P_duelist_shadow_standard.md`: every tooltip of the
Duelist's sixteen and the Shadow's twenty-one skills that two community videos and a Gamescom 2026 run show, with the
raw findings, CSVs and 125 frames beside it. The client 0.5.5.10 holds none of these sets (only `[DNT-UNUSED]`
placeholders: Shroud, Blade Vortex, a stance Perforate), nor does Path of Building v0.23.1, so until the 1.0 client is
installed (PoE2 1.0 releases 11 Dec 2026) they are community videos showing the game's own tooltips: observed, not
verified.

**Inspiration, never a template.** The game's sword skills and sword mechanics are its own, with PoE2's sword skills,
dagger skills and Druid skills as the core inspiration. That does not mean the game's daggers copy every PoE2 skill and
mechanic, or that its swords implement the same abilities and
stances. So the sets below are read for how a set of the game's combos, moves and pays off, and for the magnitudes,
trade-offs, costs, timings and effect shapes a mechanic of the game's is sized against. The mechanics they name (Ready
Stance
and the other stances, stealth and ambush, Buried Blades, Shades, the Druid's transformations) are PoE2's and are never
copied, nor is a set's line-up of roles skill for skill. What the sets show (inferred from the
tooltips, with GGG's words from §8):

- **A core mechanic the tier-I skills set up:** the Duelist's Ready Stance, "Channel to maintain a readied stance that
  causes many Sword Skills to have stronger effects. Most Skills end Ready Stance when used, but Warcries and Marks can
  be used while maintaining Ready Stance" (Bloodied Blade's tab; Rending Dash keeps it too); the Shadow's
  stealth, entered by Shroud's dash and spent by an ambush. Both are a short window spent by the next skill. The pattern
  (a set built round one mechanic its first skills set up) is the inspiration; the mechanic each set uses is its own, and
  the game designs its own.
- **Variants inside the skill**, as tooltip tabs (Charged Slash "Base | Readied"; Haemorrhage's Final Strike "performed
  immediately if you use this Skill from Ready Stance"; Viper Strike's dash "If the target is further away").
- **Chains of three, each member a set-up and a pay-off:** Earthrend plants Buried Blades, Charged Slash charges them,
  Blade Plunge explodes them ("PLANT BLADES, CHARGE THEM, EXPLODE THEM"); bleed, Haemorrhage's rupture, Rending Dash's
  Blood Loss; Engulf in Darkness, Shadow Extraction's Shades, Shadow Assault's collapse; impale then extract; poison,
  Pestilent Volley's spread, Fire Trap's detonation (`skills-and-gems/combos-and-triggers.md` §7).
- **Movement in a few skills, by purpose and often conditional:** the Duelist moves in four of sixteen (Bloodied Blade
  whirls forward, Sand Scour steps back, both at tier I; Rending Dash dashes "through an enemy or target location" and
  keeps the stance; Cyclone moves while channelled at 40% less speed); the Shadow's dagger in nine of ten (Shroud dashes
  to a location and can cancel other skills, its cooldown reset on a kill; Viper Strike dashes only to a far target;
  Blade of Night and Shadow Assault only when ambushing; Ethereal Knives and Pestilent Volley hop back; Shadow
  Extraction and Whirling Blades spin forward; Duplicity teleports behind an attacker); the trap weapon in none; the
  Druid in five of sixteen (client 0.5.5.10). Every class moves at tier I or III. No tooltip gives a length: the
  distances are by eye until the 1.0 client is read.
- **Escapes and openers cut into other skills** ("can be used while using other Skills to interrupt them": Engage, Sand
  Scour; "to cancel them": Shroud).
- **Cooldowns on the movers, traps and buffs, none on the fillers:** Shroud 7.40 s (gem 13), Rending Dash 4.90 s (gem
  5), traps 3–8 s with two or three uses, Intimidate 8 s; Bloodied Blade, Charged Slash, Perforate, Viper Strike and
  Shadow Assault have none (`skills-and-gems/costs-and-cooldowns.md` §6b).
- **Dual wield per skill:** "both weapons Hit separately with" 20%, 25%, 30% or 35% less damage, or an extra hit, poison
  or projectiles instead. The game's two weapons hit both at 30% less (§3).
- **Act I's rows** (the Gamescom build, gems 1 and 5): Bloodied Blade 9 → 15 mana, 70 → 100%; Charged Slash 4 →
  8, 60 → 85%; Sand Scour 8 → 13, 85 → 121%; Engage 10 → 17, 65 → 93%; at gem 5 Earthrend 8, 43%; Haemorrhage 7, 57%;
  Perforate 7, 71%; Rending Dash 19, 86%, 4.90 s; Blade Plunge 12.4 a second, 100%. Damage rises ×1.42–1.43 from gem 1 to
  5 on every tier-I gem, the default attacks' curve (`skills-and-gems/poe2-gem-baseline.md` §4). The run itself was dual
  Sword Slash,
  Parry on a boss's swing, a held Bloodied Blade into Ready Stance, and a Readied Charged Slash.
- **What the exclusions leave:** the set-up and pay-off chains mostly survive; the Blood and Sand Stance
  upgrades don't (Parried, frenzy charges, heavy stun), nor Blood Rage, Herald of Blood (spirit) or Electrocution Trap's
  lock. Ready Stance, a held button, needs nothing excluded, but it is the Duelist's signature system and not the game's
  to
  take.
