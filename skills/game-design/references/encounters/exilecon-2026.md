# Encounters: PoE2 1.0's monsters at ExileCon 2026 (evidence, not rules)

What GGG showed and said about monsters, named rares, bosses and dressing in ExileCon 2026's Act 5 gameplay section.
This is the encounters domain's evidence file: the rules that use it point here (`archetypes.md` EA9 and EA11,
`monster-modifiers.md` EM8, `bosses.md` EB12–EB14), and what it says stays evidence.

**Source**: ExileCon 2026, Day 1 stream, the Act 5 gameplay section, with Mark Roberts (game director) commentating.
What Roberts says is GGG's word; what a frame shows is an observation; a "for us" line is our inference. **Day 1 has no
captions: every quote below is machine-heard and unchecked by ear.** Act 5 isn't in the client at build 0.5.5.8 (its
`worldareas` has no Oriath, Theopolis, Cisterns, Harbour or Patrons row), so this footage is the only source until 1.0
ships (11 Dec 2026). Re-check every line here against PoE2 1.0's data once it is out.

**What this file can't do:** move a number. Monster life, damage and XP stay on
`combat-progression/monster-scaling.md` §1–§5 (Path of Building for PoE2 v0.23.1); 1.0's numbers come with Path of
Building's 1.0 export. The monsters shown are level 54–55, past the game's level-20 limit for now: they are read here
for how encounters are designed, never for a number.

**Its principles**: XC14–XC16 in `references/principles.md` are the game's working principles drawn from this footage.
Each section below says which part is the game's rule and which is only evidence.

## 1. Named rares in place of small bosses (XC14)

- **A boss's minimum grade is epic.** Roberts: "the new minimum grade of a boss is epic". The smaller boss art of
  earlier acts became named rares instead. The game's rule: every boss is epic, as PoE2's, and none of today's monsters
  is a boss (`bosses.md` EB13).
- **What a named rare is.** Roberts: "thematic to the area but kind of abnormal … something that's a bit out there and
  changes the combat flow", carrying "a few mechanics … some narrative … mini quest lines … secrets and specific
  drops". The game's rule: a rare plus one or two authored mechanics and a specific drop.
- **Its modifiers come back later.** Each named rare's custom modifiers are meant to reappear, "maybe through map
  mods". For us (an inference): a named rare's mechanic is authored as a monster modifier, so the same row can later
  roll elsewhere. Past level 20 and the endgame are outside the game's scope for now, so only the authoring choice
  applies.
- **Examples in the run** (seen in the footage and named by Roberts): the Slums' *Fallen Sister* sub-area; the
  Cisterns' rares, the cockroach rare and the Worm King. Each sits in a named sub-area on the minimap, "a lot of these
  sub areas in this act".
- **Its numbers** (an inference): a named rare is a rarity tier's monster, so its life and XP are
  `combat-progression/monster-scaling.md` §4's rare row (PoE2 ×8.0 life, ×5.0 XP, Path of Building v0.23.1) unless its
  spec says why not. Its sheet is `templates/monster-numbers.md` (Rarity) with its one or two mechanics and its drop.
  Its narrative, quest line and secrets wait for the story.

## 2. A monster set per area (XC15)

- **A new set every area.** Roberts: "a whole new set of monsters, a whole new vibe … there's like two areas where it
  has a kind of similar theme, but no more than two". The game's rules: at most two areas share a set; and an area
  copies PoE2's number of monster types, on the production maps only, the Waterlogged Culverts today (`archetypes.md`
  EA11, EA12).
- **Every area distinct.** Act 3's runs of jungle and Vaal are named as the thing not to repeat; "Act 4 and Act 5 both
  have this just every area is different".
- **Reuse through variants and compositions.** A monster from another act may come back "if we can add variants to the
  combat … even if you're just mixing up different compositions". The game's rule: each returning monster names its
  variant or its new composition in the act's monster table.
- **More monsters per area.** Roberts wishes Acts 2 and 3 had more monster types per area. A wish, not a rule: it
  informs the monster count (`archetypes.md` EA12), never a density number. Density is level design's.

## 3. Who lives in an area follows its story (XC16, not in use until the story is back)

- **The Slums**: "mostly women and children" because the men were conscripted: banshees, sirens, dogs and "slum-born"
  creatures; Ursea, Matron of the Slumborn, is the zone's boss.
- **The Cisterns**: "the level of grossness … let's get away from humans … so we're in bugs and rats".
- **The Harbour**: Twilight Order patrols, people "crucified" and strung up.
- XC16 waits whole for the story: no spec uses it before the story is back.

## 4. Bosses as shown (for boss specs)

- **Odyg the Watch Sergeant** (described by Roberts and seen in the footage): holy magic accented with fire; **each hit
  on him fires a flamethrower from his shields** (a boss that answers being hit); **charging through fire ignites him
  and his clones** (a ground hazard that applies an ailment to the boss). Cedrus heavy-stuns him once in a
  scripted beat: heavy stun on a monster is excluded from the game (`references/principles.md`: only the player's
  sprint stun exists), so that beat is not ours to copy.
- **Ursea, Matron of the Slumborn**, in the Orphanage yard: "we didn't want to pull our punches … you're meant to
  really feel like you're in this horrible place".
- **The Vermin Lord**: fights along a corridor and pushes the player back the whole time, "as opposed to the more
  traditional … square arena"; his rat swarm is a moving wall whose retreat "is telling you I have room to flee"; it
  "normalizes the gameplay between ranged and melee combat" because the player can't run far; his corpse blocks the
  corridor ("if he dies at the intersection, you can run through him"). The boss's mechanics are this craft's; the
  corridor arena is level design's.
- **The Oozing Monument** (seen in the footage): a boss bar on a group of possessed statues in the Plaza of Patrons (§5
  below).
- **No damage, life or time-to-kill reading.** Roberts says the demo's damage was "too low" on purpose for a show
  floor, on pre-made level-54 characters with a full skill bar. Don't measure one from this footage.
- GGG's boss design talk (its boss character sheet, the GeometryAttack and GeometryTrigger tables) is not in this
  file: see `bosses.md` EB15.

## 5. Dressing that is a monster

- **Statues that are monsters.** Roberts: "this black goop thing … has possessed all of the statues here … even that
  statue on the left there, like, looks cosmetic. That is a monster".
- **Destructible nests** (said and seen): cockroach nests in the Cisterns' filth pits that can be destroyed.
- **Breakables named for the zone's junk** (seen): Loose Planks, Bucket, Barrel, Crate, Loose Brick, Trash Pile in the
  Cisterns; urns and barrels in the Harbour.
- **Who decides**: whether a zone has them is game design's and level design's call; environment art makes them read.
  **For us (an inference):** a monster disguised as dressing is a readability case: its spec says how it reads before
  it wakes and what wakes it, and `skills-and-gems/readability.md`'s hitbox = visual applies to its first hit.

## 6. What a spec does with this

| Finding | Standing | What a spec checks |
|---|---|---|
| Named rare (§1) | The game's rule (XC14) | Its numbers sheet: the rare row's multipliers, its one or two mechanics, its drop; no narrative before the story |
| Every boss epic (§1) | The game's rule: every boss is epic; none of today's monsters is a boss | `bosses.md` EB13; no boss spec before the story |
| At most two areas share a set; reuse as variant or composition (§2) | The game's rule (XC15) | The act's monster table: no set in more than two areas; each returning monster names its variant or composition |
| A whole new set every area (§2) | The game's rule: PoE2's count, production maps only | `archetypes.md` EA12 |
| Monsters follow the story (§3) | Waits for the story (XC16) | None until the story is back |
| Bosses that answer hits, hazards that ailment the boss (§4) | Evidence | Boss specs (moveset, telegraphs, phases); no monster heavy stun |
| Dressing that is a monster (§5) | Evidence | The spec says how it reads asleep and what wakes it |

**Today's monsters**: this file is evidence, so the 27 `Enemy_*.asset` (and the six `Boss_*.asset`, which are out of
play) don't move because of it. A spec that applies XC14 or XC15 to an act's monster table says how today's monsters
take them (the checks in `references/encounters/checks.md`).
