# Readability: telegraphs, hitboxes, attention, keywords

The gameplay half of how a skill reads: what a skill spec must state so its effect can be built honestly against it.
The look half (layers, materials, light, the effect itself) belongs to visual effects, and Glacial Bloom's effect is
left as it is. The same statements hold for a placeholder effect and for the permanent one.

## 1. The rules every skill spec answers

| # | Rule | Basis | How to check |
|---|---|---|---|
| R1 | **The hitbox matches the visual.** What the swing or burst looks like it hits is what it hits | "whatever it looks like you should hurt with your swing as what you actually hurt" (GGG's Jonathan Rogers, on PoE1 3.7); Riot: "the hitbox must match the visible effect" | the spec gives the hit shape and size in metres (arc radius and angle, burst radius, projectile radius); the effect is built to those numbers |
| R2 | **Delayed damage has a telegraph** | the FX brief makes the Telegraph stage required for delayed damage, GroundBurst and slams (`Docs/SkillFxBrief.md` §4) | the spec states the delay (Glacial Bloom: 1.77 s, `SkillDefinition.cs` `BurstDelay`) and that the telegraph covers the true radius |
| R3 | **A telegraph is fully reliable and shows target and type** | Into the Breach: telegraphed attacks "are reliable the information is always going to be accurate"; showing the attack type as well as the target "hugely constrained the possibilities" | no hidden roll can make a telegraphed area miss or hit outside its mark |
| R4 | **Attention follows importance**: damage, crowd control, dodgeability; the most important moment draws the most attention | Riot's clarity goals | the spec names its tier (`skills-and-gems/power-budget.md` §1): Spam gets the least visual weight |
| R5 | **The player's spam never hides a monster's telegraph** | spammed skills "must stay readable" (Eleventh Hour Games, on Last Epoch) | the spec's Spam skills carry no ground marks that could be read as a monster's |
| R6 | **A cue always means one thing** | action-RPG readability practice (Elden Ring's red-glowing weapons) | the spec lists any cue it reuses and keeps its meaning |
| R7 | **Damage matches the danger the player perceives; windows match the reward** | action-RPG readability practice | the spec's wind-up and recovery read as heavy when the hit is heavy |

These are craft rules; a row that quotes a developer has that developer's weight behind it. The rules apply to the
player's skills here; monsters' telegraphs are `encounters/telegraphs.md` and principles G2 and G8
(`references/principles.md`).

## 2. Telegraph by animation first

- GGG shows no damage numbers, so combat reads from the scene, and "the team will telegraph through animation before
  they telegraph through effects where possible" (Chris Wilson, at ExileCon's action RPG roundtable).
- At the same roundtable, Max Schaefer: "I'd like to have the tell be the animation and the action and not some large
  piece of geometry on the ground"; Brevik accepts ground markers "a little bit less visible"; a panellist: "Don't do
  red". No one argued for ground markers as the default (the last point is an inference from the discussion).
- **So a skill spec gives its timing first** (the wind-up to the effect point, the recovery, any delay) and lets the
  animation carry the tell; a ground mark is added only where the delay is longer than an animation can show (Glacial
  Bloom's 1.77 s). This is an inference from the above, not a rule a studio stated.
- The game splits every use at its effect point: moving in the wind-up abandons it and refunds the cost, moving in the
  recovery cuts it short (`AbilityRules.cs`; `SkillDefinition.cs` `EffectPoint`). The spec states its effect point,
  so the swing's contact frame and the hit agree.

**Reference timings** (first reference points, all observed in recorded PoE2 playthroughs, not data): a maul slam lands
1.00–1.05 s after the press with a 2.33 s attack, half of presses dodge-cancelled (a 0.1.x run); the dodge starts
0.14–0.15 s after the press and is upright at 0.60–0.70 s; a default sword attack takes 0.77 s (0.48 s dual-wielded); a
single-projectile spell 0.8 s; Flame Wall about 0.7 s to the wall. Reaction time of 0.2–0.25 s is from memory, not
verified: any telegraph shorter than reaction plus escape time can only be learned, never reacted to.

## 3. Variants and tree nodes must show

- **A variant without a visual change felt broken.** "if we didn't have a graphical change the skill Rune just felt
  well it felt kind of weak or even broken", and the office gravitated to runes with graphics; slide: "Runes > stats!"
  (Blizzard, on Diablo III, 2010).
- **So every behaviour node in a tree states what the player sees change** (shape, count, timing, a new stage), and the
  spec names it for visual effects. A node that only changes a number needs none.
- **Where a node's permanent effect doesn't exist yet, a stand-in shows its change:** drawn from the game's existing
  effects where one can show it (new looks are visual effects' work), else the plainest new one that does. The spec's
  readability section marks every stand-in as a placeholder to be replaced by a permanent look; no placeholder effect
  is permanent. A stand-in meets R1 (its edge is the hit's true size) and nothing more is asked of its look.
- **Clarity can cut a tree:** Into the Breach dropped four-tier, 18-node weapon upgrade trees because its telegraph and
  UI rules couldn't describe them: "we had to start building weapons that could be described by the UI". A node whose
  result the player can't predict from its tooltip is the warning sign (applying this to skill trees is an inference).

## 4. Keywords and tooltips

- **Name every mechanic players reason about, one meaning per name.** A set with unnamed mechanics left players asking
  "why doesn't the set have mechanics"; keywords exist "to make sure that players can focus on the mechanics" (Mark
  Rosewater, on Magic: the Gathering; applying it to skill tags is an inference).
- **GGG:** "consistency is the primary goal of gem tags" (GGG's 0.3.0 patch notes). A tag a tooltip shows or a support
  checks promises a mechanic the skill honours; tag rules are `skills-and-gems/tags-and-keywords.md`.
- **Mark multipliers apart from additions.** Diablo IV labels `[x]` and, from Season 4, `[+]` for additive bonuses.
  PoE's "more" and "increased" wording does the same; keep it consistent in every tooltip.
- **Fewer, stronger modifiers; merge conditions** (Diablo IV Season 4). A tree reads by its few notables, not by many
  small lines: GGG has said extra layers "devalued the notables".

## 5. The gameplay fields a spec fills for the FX brief

From `Docs/SkillFxBrief.md` §2: the numbers the look must match. These are design's numbers; the effect, placeholder
or permanent, is built to them.

| Field | Where it lives | Note |
|---|---|---|
| Gameplay shape | `SkillDefinition.Shape` (Projectile, MeleeArc, Chain, Movement, GroundBurst; `SkillDefinition.cs`) | a new shape is gameplay work first, before any effect |
| Hit sizes | `ArcRadius`, `ArcAngle`, `ExplosionRadius`, `BurstRadius`, `ProjectileRadius`, `ChainRange` | area scales radius by √(area) (`Supports.cs`, `AreaRadiusScale`): say so if the look must grow with it |
| Timings | `UseTime` or attack speed, `EffectPoint`, `BurstDelay`, `FixedTime`, `Cooldown` | the effect point is the contact frame |
| Speed and count | `ProjectileSpeed`, `ProjectileCount`, `SpreadAngle`, `ChainCount` | counts grow with supports and nodes: the look must survive the top count |
| How often it's used | the tier (`skills-and-gems/power-budget.md` §1) | sets density and the effect budget (`Docs/SkillFxBrief.md` §2) |
| Moving while using | `UsableWhileMoving` (`SkillDefinition.cs`) | at 70% less (`Docs/SkillMaths.md` §6 "Usable while moving") |

## 6. Checks before review

1. R1–R7 each answered in the spec's readability section, with the numbers.
2. Every behaviour node names its visible change, or says "number only".
3. No tooltip keyword with two meanings; no tag shown that the skill doesn't honour.
4. The delay of every delayed hit is at least the telegraph the spec promises; the sweep's area matches the drawn area.
5. Simple and good beats complex (`references/principles.md` XC11): each extra tooltip stat line or tree node says
   what it adds that a simpler version doesn't.

## 7. PoE2 1.0 (ExileCon 2026)

What GGG said and showed at ExileCon 2026, before 1.0's release (11 Dec 2026). Check it again when PoE2 1.0's data is
out.

- **"Dialogue is telegraphing. Telegraphing is balance. Less is more"**: one or two voice lines a dangerous skill;
  Arbiter of Ash's many variants broke "pattern recognition".
- **The damage area matches the effect**, typed by hand against a ruler; a mismatch "Kills you all the time". The same
  rule as §1's hitbox = visual.
- **Telegraph time is changed late if it helps:** "I need an extra second of telegraphing … if it makes the combat
  better, doesn't matter how late it is, you change it"; telegraph effects wait for the final animation.
- **Wind-up buys speed:** GGG's boss sheet, "the longer this moment, the faster the next moment can be"; a big slam
  leaves "a brief moment for the player to punish" (read off a slide on screen: an approximate reading).
- **State shows on the icon and the bar:** skill icons change in Ready Stance; a shade counter was added to the buff
  bar after testers missed it; poison and Corrupted Blood are drawn on the life bar.
- **Bright first, tone down later:** stealth's effects were pushed "ultra bright" because otherwise "it was just really
  hard to see what was happening"; stealth darkening was "way, way, way too dark" at night, so detection ranges are
  brightened instead.
- **A tooltip has a size limit:** five stat tabs on Perforate is "too much to think about".
- **The Death Summary** shows damage by type, attackers and hits, mitigation and debuffs; its gap is damaging debuffs.
  This is a matter for the interface, not for a skill spec.

## 8. How the melee inspiration reads (pre-1.0 evidence)

Observed in pre-1.0 videos of the Duelist and the Shadow and in Kondyss's Gamescom 2026 run, not read from data. They
show how a state and its pay-off read, for states of the game's own design; the stance and stealth themselves are
PoE2's (`references/principles.md`).

- **A held state shows on the bar:** in Ready Stance the spenders' icons change (Sword Slash's turn red, Charged
  Slash's becomes a swirl) for as long as it is held, and change back the frame it is spent (Kondyss's run).
- **Stealth shows the danger on the ground:** each enemy's detection circle, and a red field-of-view cone as you close
  in; entering the cone ends stealth (the Shadow's video).
- **The spectacle is in the pay-off:** a Readied Charged Slash throws chaining bolts to the screen's edges; Shades
  collapse on a boss; the filler strikes are short streaks (Kondyss's dual Sword Slash). This is an inference.
- **Variants as tooltip tabs** (Base | Readied; Normal Strikes | Final Strike | Explosion): the player reads the state's
  change before using it. GGG's limit, five tabs is "too much" (§7).
