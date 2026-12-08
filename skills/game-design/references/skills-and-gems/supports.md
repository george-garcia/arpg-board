# Supports: the open design problem

Why PoE's stacked support gems break on top of a finished skill tree, what GGG settled on in PoE2, the precedents for
rare modifiers that change a whole skill, the cookie-cutter test and the options for the game's support redesign. No
support is designed until that redesign: this file holds the problem, the evidence and the options.

Where the game stands (`Docs/SkillMaths.md` §5 and §7, Rare supports): the eight supports in the game are frozen;
later the same eight gems become transformative rare supports, each priced, with power from the transformation, never a
"more" or a doubling. Tree nodes take PoE2's supports as inspiration (§10; the rule is `skills-and-gems/skill-trees.md`
§1a). Template (for later): `templates/support-spec.md`.

## 1. The game's direction for supports

- Supports won't be "more" multipliers: they are giant spikes in power. The example: killing a special boss lets you
  put a spell echo support on a skill, which is literally a 2x power spike.
- Support gems in PoE ultimately do nothing other than provide raw power, which is boring. A support gem may instead be
  a very special way of modifying a full skill.
- They sit on top of a finished tree without breaking it, so support gems will be a bit different from how
  they were in Path of Exile, or else they would be too strong to combine with skill trees.
- **A real choice:** a support that literally doubles your spell casts or gives a 30% more multiplier would
  be cookie cutter and wouldn't offer a real choice.
- **Read together** (an inference): the spell-echo example is a doubling, and the cookie-cutter line rejects a
  doubling. The reconciliation is that a spike is fine when it is rare, earned and priced, so builds still choose
  differently; it fails when every build takes it. §5's test checks exactly that.

## 2. Why PoE's stacked "more" breaks on a finished tree

- **PoE1's own budget (3.15):** under 25% more for supports with extras, about 30–35% for damage-only, 38–48% with real
  downsides; a damage six-link lost about 20–40% (GGG's stated numbers). Awakened supports had pushed a six-link
  about 50% past it.
- **The supports compound:** five 30% "more" give ×3.71. PoE2 0.3's Considered Casting is 35% more
  (seen in the 0.3 reveal): five such would give 1.35⁵ = ×4.48. PoE2 allows five supports a skill
  (Path of Building v0.23.1, `Modules/CalcSetup.lua`, the "more than 5" warning).
- **GGG's diagnosis of PoE1:** "Support Gems increase damage so much that skills without supports do a fraction the
  damage of fully supported skills"; skills ended "balanced around using specific damaging supports"
  (ExileCon 2023). Pure-damage supports crowded out utility ones, "their opportunity cost is
  just too high" (GGG's PoE1 3.15 announcement).
- **On top of a tree** (an inference): if a full tree is worth a net ×T, PoE's support layer multiplies it by another
  ×3–4.5.
  Either the tree is budgeted down to make room (and stops feeling like power) or the total runs far past any band.
  That is why the game's supports must be few and priced, not five slots of "more".
- **The game's code:** a support's modifiers join the user's sheet, so each "more" compounds with every other
  (`Assets/Game/Core/Progression/Supports.cs`).

## 3. What GGG settled on in PoE2: two layers

- **The slide rule (July 2023):** "No support should end up on every skill on a build - If it did, it should be a
  passive or spirit reservation." (on screen at ExileCon 2023). The game has no spirit
  (`references/principles.md`); the
  rule holds without it.
- **Common supports are trade-offs** (Multishot I: 35% less damage, 20% less skill speed), free
  to copy across skills since 0.3, which works only because they are trade-offs: GGG has said that with PoE1-style
  supports "you totally
  would have ended up in exactly the place that we were worried about". One tier per act.
- **Lineage supports keep the scarce choice:** "like unique items, but for supports", endgame drops, many from specific
  bosses, "one of each lineage support per character" (GGG's 0.3 reveal and Q&A). Their
  power comes three ways: a bigger version of a family's effect, a condition that buys power, or a rule change to the
  whole skill (the three ways are an inference).
- **Attributes cap the count:** each support adds +5 to its colour's attribute requirement (shown in the 0.3 reveal;
  observed in a playthrough).
- **The game's direction matches the lineage layer, not the common one** (an inference). Many
  lineage supports are still small multipliers or "+1 to Level" (Dialla's Desire), which the game's rule would reject.

## 4. Precedents for rare modifiers that change a whole skill

| Precedent | What it changes | Price or limit | Lesson |
|---|---|---|---|
| Triskelion Cascade (PoE2 0.5 skill) | an area spell becomes seven areas | 40% less area, 30% less damage, cooldown 800% of the empowered cast time | ties frequency to the skill it changes: copy |
| Earthbreaker, Behead, Focus Ballista (PoE1 3.15) | slam becomes a totem; a strike steals a rare's modifier; ballistas follow your shots | Behead's steal lasts 20 s, replaced by the next | whole-skill supports with written limits: copy |
| Barrage, Arrow Nova supports (PoE1 3.9) | any bow skill fires in sequence; a remote nova | — | "some players love the barrage skill so much they wish everything could be barrage" |
| Kaom's Madness (lineage, pre-1.0) | 3 more fissures | 20% less damage, 20% less skill speed, 30% less area | a big behaviour paid in three currencies |
| Explosive Fervour (0.5 unique) | 10 s with no grenade cooldowns, earned by mixing grenades | earned in combat | a spike that rewards play, not a slot |
| Inhibitor (PoE2 0.2) | shipped without its damage bonus: the behaviour "is the core of the design" | — | behaviour alone can carry a support (it works on charges, which the game excludes: cite the pattern only) |
| Scoundrel's Kiss (Diablo IV S4 unique) | Rapid Fire lobs exploding arrows; keeps its role after a PTR fix; inherits every modifier of the skill | carries its own 15–25%[x] | a rebuilt skill must keep its role |
| Teleport legendaries (Diablo IV, 2019) | a movement skill becomes a damage skill | "a little bit random"; mana instead of a cooldown | |
| Diablo III legendary powers, Kanai's Cube (recalled from community sources, not verified) | powers extracted onto any gear | none: sets grew huge multipliers | sets dictated the skills: avoid |
| Grim Dawn celestial powers | a proc bound to one skill | one per skill; trigger chance and cooldown | exclusivity per skill |
| Lost Ark runes (recalled, not verified); Torchlight's main skill | a proc on one skill; effects only on slot 1 | one per skill; one main skill | pointing big modifiers at one skill stops them multiplying across a loadout |
| PoE1 Awakened ("Support Gem Plus") | stronger copies of supports | level 72, slow to level | "a whole lot of power creep"; "made … in a hurry" (GGG's own words) |
| Hades' Daedalus Hammer | changes one weapon's moves | rare, pick one of three | fits both the tree and the game's supports (an inference) |

## 5. The cookie-cutter test (the game's rule, GGG's slide rule)

A support fails if any of these hold (an inference from §1 and §3):
1. **It sits on most builds of its tier.** The skill sweep's best realistic builds per tier: if one support is in
   more than the share the support redesign sets, it is a passive in disguise (GGG's slide rule). Later, pick rate
   with confidence intervals (as Slay the Spire's metrics do).
2. **It is only a number.** No behaviour change, only "more": rejected. Second Wind's "twice as many Cooldown
   Uses" (shown at ExileCon 2023) and a bare spell echo are the doublings the game's direction names.
3. **It has no price.** Every big change pays in at least one currency that doesn't dilute: area, damage, speed, a
   cooldown tied to the skill's own use time, or a lost mechanic (Triskelion, Kaom's Madness).
4. **It breaks the skill's role** (Scoundrel's Kiss before its fix).

## 6. The tension for the support redesign

Chris Wilson (2021): "we've taken mandatory things and stuck them right at the end game when the correct thing to do is to
have imaginative things earlier and have the relative size of the rewards get smaller"; "players think i need that
giant spike physically to kill monsters". He called the plus supports "a whole lot of power
creep" (ExileCon 2019). The game's direction wants giant spikes earned from special bosses. Its other route, a support
that changes how a whole skill works, sits nearer Wilson's "imaginative things" (an inference). This is an open design
question: state it as a question with a recommendation, never as a settled default.

## 7. Options for the support redesign

**Now.** The supports in the game stay frozen until the support redesign:
no balance work is spent on numbers the support design will replace, and the tree budget tests run without supports.
They are early testing content, so no rule or band is drawn from their numbers.

**The later design** (an open design question, with a recommendation):
- **A. Rare supports only** (the game's direction as written): earned (a boss, a hard encounter), one per skill, a whole
  skill change with a price from §5.3.
- **B. PoE2's two layers:** common trade-off supports plus a rare lineage-like layer.
- **C. Supports as earned tree capstones:** a boss drop unlocks a capstone on one skill's tree, one layer instead of two.
- **D. Item-granted modifiers:** uniques that change a named skill instead of supports.
- *Recommendation (an inference):* A, with Triskelion-style prices and some earned before the endgame, which answers
  Wilson; C as the fallback if two layers prove too much content.

## 8. PoE2 1.0 (ExileCon 2026; evidence for the support redesign, none adopted)

Shown on screen in 1.0 builds before release (GGG's game text unless marked), so unverified until the 1.0 client ships.
In short: supports carry most of 1.0's buffs; a Support Gem Capacity per attribute caps supports across all skills; one
support per Category a skill; tiers can change behaviour; triggering supports switch between attack and spell to fit
the skill; GGG calls supports "enabling or transformative".

- **Support Gem Capacity per attribute, for the whole character:** "Str (8/11), Dex (8/19), Int (7/11)"; one point a
  socketed support of that colour, 8 → 7 → 8 as Brutality moves; other characters "Str (5/10), Dex
  (14/18), Int (7/23)" and "Str (21/23), Dex (11/12), Int (2/5)". Observed on screen; how the caps are set
  is never explained. It sits on top of the per-skill sockets.
- **Socketed in the Skills panel, one per Category a skill:** "You cannot have multiple Support Gems of the same
  Category socketed within one Skill". Each support still shows "+5 Attr (N)"; N is unexplained.
- **Sockets:** 3 open and 2 dark at gem 13; 2 and 3 on others. Observed on screen.
- **Tiers change what a support does:** Brutality I gains 25% as extra physical at 50% less elemental; Brutality II is
  25% more physical, no chaos, no elemental. Gemcutting shows tiers I–V and an uncut support's
  level caps the tier.
- **Attack or spell to fit the skill:** "supports would be the wrong type of damage for the build"; a
  triggered support skill copies the supported skill's level, "Level: 19 (Copied from Vine Arrow)".
- **Penalties removed or reduced:** Chain I "no longer penalises the first hit" (30% less after chaining stays);
  fire, cold and lightning penetration merged into one, 30%.
- **Where 1.0's power went:** "the buff section is the supports" (heard from a machine transcript, not verified).
- **What GGG calls them:** "Support Gems — Can be enabling or transformative" (slide): "transformative" is the game's
  word for its rare supports too.
- **Early supports:** finding one in the first acts must stay "a real upgrade"; recutting and a gold vendor from about
  Act 5 are ideas, not built (heard from a machine transcript, not verified).
- **"support gem pressure is not a thing in PoE 2"**, which is why trap skills can all carry cooldowns there.

**Read against §1–§7** (an inference): 1.0 keeps the two layers of §3 and adds a third limit, a character-wide budget
per
colour. That budget is the closest PoE2 comes to the game's "rare … a real choice": each support is weighed against the
other skills, not only the slot. The behaviour tiers are the closest to "transformative". Neither makes a support a
plain doubling. Five proposals for the support redesign (capacity as price, behaviour tiers, type-fitting
triggers, no trap supports, early supports as spikes), none adopted, are in
`Docs/Studio/research/game-design/P_exilecon_2026.md` §1.3; numbers wait for Path of Building's 1.0 export.

## 9. Supports the melee inspiration's videos show (evidence, none adopted)

Read from community videos of pre-1.0 builds showing the game's own tooltips: unverified until 1.0. They show few
supports: the videos show skills, not builds.
- **Rending Blade** (Gamescom build, a sword support at tier I of the support tree): "Supports Strikes you use yourself,
  causing a gigantic sword to periodically erupt from the earth on Hitting a target in front of you"; "Copying the Level
  of the Sword Slash Gem this is Socketed into"; cooldown 5.00 s, 143% at level 2, "Blade length is 4.5 metres";
  "Category: Rending Blade", "+5 Dex". A support that adds a whole triggered hit on a cooldown: it changes what the skill
  does rather than its numbers, the shape the game's direction wants (§1; an inference). The player kept it on two-hand
  Sword Slash all run.
- **Rapid Attacks I:** "Supported Skills have 15% increased Attack Speed" (Category: Rapid Attacks). A plain stat
  support, the kind the game's direction calls cookie-cutter.
- **Living Lightning** (the Shadow's video, beside Electrocution Trap): "Dealing Lightning damage with the supported
  skill creates Living Lightning minions that attack nearby enemies with Chaining Attacks", chains 3 times, limit 5.
- **The tooltips' rules:** "You cannot have multiple Support Gems of the same Category socketed within one Skill" (as
  GGG's Duelist deep dive showed); a stance is its own sub-skill that supports can't reach ("Unsupportable Skills:
  Bloodied Blade └
  Ready Stance"); Detonate has "No Sockets".
- The support tree's names the Gamescom run's panel lists (none opened): Brutality I, Close Combat I, Ancestral Call I,
  Brutality
  II, Rage II and III (rage: not in the game), Wind Blades, Life Leech I and II.

## 10. PoE2's supports as a tree's inspiration

- **The rule** is a tree rule, written whole in `skills-and-gems/skill-trees.md` §1a: a tree's author looks at the PoE2
  supports that fit
  the skill's PoE2 counterpart for inspiration; a node may take one's idea, change it or come from anywhere else, and
  every node changes how the skill works and comes with a price. PoE2's support list is never copied, and nothing is
  avoided because PoE2 did it.
- **What it doesn't change:** the game's eight supports stay frozen; the support redesign's direction stands (rare,
  special and big, never cookie-cutter); §5's cookie-cutter test and §7's options are the support redesign's, not a
  tree's. A
  tree node that borrows a support's idea is the tree's node: it is budgeted in the tree
  (`skills-and-gems/skill-trees.md` §5), and the
  support it came from is still a support the redesign may design later. An input to the support redesign: many of the
  game's current supports are very cookie cutter; most give raw power, where a support should be more
  focused on changing how the skill works.
- **§5.3 and the tree rule agree:** a support "fails if it has no price"; the tree rule asks the same of every tree
  node, and
  Multishot (Path of Building v0.23.1, `Data/Skills/sup_dex.lua`: 2 more projectiles at 35% or 25% less damage and
  20% less skill speed) is the example both use.
- **What PoE2 0.5 holds** (the installed client 0.5.5.10; the reading is
  `Docs/Studio/research/game-design/skills-gems/s7kd/`):
  633 support gem effects in `skillgems` (GemType 1) and `grantedeffects` (IsSupport), each with its requirement
  (`AllowedActiveSkillTypes`), exclusion (`ExcludedActiveSkillTypes`) and the types it adds, and GGG's line in
  `gemeffects.SupportText`; 565 of them are in Path of Building's 0.5 list by name (`B_poe2_gems.csv`, 567 supports,
  75 lineage), the rest unreleased or test gems ("DNT-UNUSED"). Which fit a skill is Path of Building's rule
  (`Modules/CalcTools.lua`), run by `s7kd/poe2_support_fit.py`.
