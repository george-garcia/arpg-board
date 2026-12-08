# Encounters: monster archetypes and an act's monster table

How a monster is designed before its numbers: its archetype, the decision it forces, its nearest PoE2 variety, its
place in packs, and how an act's areas share monsters. PoE2's figures here are read from the client's
`monstervarieties` and pack tables at build 0.5.5.8.

## 1. The archetypes (EA1)

**EA1. Every monster spec names one archetype and its pack roles.** The eight are what PoE2's Act 1 varieties fall into
by their tags, multipliers and skills. The figures are PoE2's data; the grouping into eight is an inference from it.

| Archetype | PoE2 Act 1 life | What marks it in PoE2's data | Usual pack role | Decision it forces (G1) |
|---|---|---|---|---|
| Fodder melee | 0.65–1.15 | role m; `melee`; very slow (move 7–11) or quick (30–37) | drawn member | clear it fast, or not be surrounded |
| Fast swarm | 0.65–1.0 | attack 0.99–1.32 s, move over 40 | drawn member | an area answer, or kite |
| Ranged | 0.7–1.4 | `ranged`, `allows_additional_projectiles`; attack distance 40–65 units | member or added | close the gap or break the line |
| Caster | 1.2–2.0 | `caster` | leader | a kill priority; dodge its spell |
| Summoner or support | 1.5–2.0 | `monster_summons_adds`, `raises_dead` | leader | kill it first or fight forever |
| Brute or elite | 1.5–2.5, size 3–5 | high life, slow, slow slams; armour or block | added member or leader | dodge the telegraphed heavy hit |
| On-death hazard | 0.8–1.35 | `monster_has_on_death_mechanic`, ground effects | drawn member | step off where it died |
| Gap-closer | 1.2–1.5 | dash, leap or charge skills | member or leader | dodge the closing hit |

G1 is in `references/principles.md`. Where the older role names appear (fodder, rusher, swarm, ranged, caster, brute,
support, boss), they map onto these: rusher is the gap-closer, support the summoner; a boss is `bosses.md`'s. A monster
may carry a second archetype where its PoE2 variety does (the Fungal Zombie is fodder melee and an on-death hazard).

**EA2. A monster's numbers come from its nearest PoE2 variety, named.** The variety's row gives its life, damage and XP
multipliers (XP equals the life multiplier for 118 of 120 Act 1 varieties), attack time, attack distance, movement,
body size (`ObjectSize`), aggro ranges, crit, and armour and evasion (its `monstertypes` row). Read them from the
client's `monstervarieties` and from Path of Building's `Spectres.lua`. Any departure from the variety is a deliberate
deviation: record its reason and raise it as an open design question (`references/principles.md`).

**Before saying the game lacks a field, read `EnemyDefinition.cs`**: it has armour, evasion, energy shield, four
resistances and block, one attack, one area ability, a hook, mending, waking and a death pool, and it holds the PoE2
variety's own columns beside them (`Docs/Specs/encounters/SPEC-054-monsters-on-poe2s-model.md` §2). The game's blocks
are whole blocks. PoE2's shield rows let 10% through, and a PoE2 monster blocks only from its front half and at most
50% (`metadata/monsters/monster.ot`: `base_block_angle_degrees` 180 and `object_inherent_base_maximum_block_%_from_ot`
50).

**Its category and its movement tag are its variety's too.** Every monster has exactly one of PoE2's six categories
(`monstercategories`; the client's text: "Every Monster has exactly one Monster Category", `keywordpopups`
`MonsterCategory`) and one movement tag, which gates the speed mods (`monster-modifiers.md` EM5). Its power, which
sets a kill's flask charges, is `monster-modifiers.md` EM16's.

Numbers go on `templates/monster-numbers.md`; behaviour on `templates/monster-spec.md`.

**A hit at a level is worked as Path of Building works it**: floor(the level's damage) × the multiplier, then floor of
× (1 − spread) and × (1 + spread) (`Modules/CalcActiveSkill.lua`); a monster spell by the effectiveness formula,
rounded (`Modules/CalcTools.lua`). Beside it the spec gives what the game's own scaling rolls, if it differs.

**A variety's stances are PoE2's too** (its `Mods2` stance mods, e.g. `StanceMovementSpeed192` on run stances):
dropping one is a deviation and an open design question, never a default.

**EA3. The decision comes before the numbers** (G1): a monster that forces none is filler. The table's last column is
the default; a spec may name another, never none.

**EA4. Fast means fragile, tough means slow** (G4, which GGG has said and PoE2's data shows): in PoE2's Act 1 the fast
kinds (move over 40) are life 0.65–1.5 and the 2.0–2.5 kinds move 9–32. Flag a spec whose speed × life is above twice
the median of PoE2's Act 1 varieties. Measure against PoE2's varieties, never against the game's temporary monsters
(§4).

**EA5. A pack's leader is the tougher kind.** This is observed in PoE2's Act 1 packs: its leaders are mostly 1.2–2.25
life (casters, summoners and elites; two lower, the Ribrattle 0.8 and the Venomous Crab Matriarch 0.85), its drawn
members mostly 0.65–1.15 (a few elites drawn at 2.0–2.5: the Death Knight, Knight-Gaunt, Bramble Burrower). A spec
whose leader is weaker than its members says why.

**EA6. Size is data**: `ObjectSize` 2–5 for regular Act 1 monsters (bosses 3–12; the Devourer 12); every player class
is 2. Level design places bodies by it and lighting's melee ring reads it, so a spec gives it. Size also lengthens a
monster's melee reach (`metadata/monsters/monster.ot`; `telegraphs.md` ET2).

## 2. What the archetype owes the player (readability)

**EA7. Every damaging attack follows `telegraphs.md`** (G2; `skills-and-gems/readability.md` R1): a wind-up, an
indicated area equal to its hitbox, a way out; an unavoidable hit is marked and listed.

**EA8. Fast attackers have gaps; speed mods never on already-fast monsters** (G7, which GGG has said): in PoE2's Act 1
the fastest attackers (0.99–1.32 s) are mostly the 0.65–1.0-life fodder (the Bone Stalker, 1.05 s at life 1.5, is the
exception). There is no global number for a gap's length or for an area's ranged share: each is set per spec from the
nearest PoE2 variety's attack time, and stated in the spec as an open design question with a recommendation.

**EA9. A monster disguised as dressing says how it reads asleep and what wakes it.** Its first hit follows EA7. GGG
showed such monsters at ExileCon 2026 (`exilecon-2026.md` §5); the rule is our inference from that. Whether a zone has
them is game design's and level design's call.

## 3. An act's monster table (EA10–EA12)

**EA10. Each act has one monster table** (`templates/act-monster-table.md`): every area, its roster (names and
archetypes), its pack list and its boss. It is where XC15 (`references/principles.md`) is checked.

**EA11. At most two areas share a set; a monster in a third area comes as a variant or in a new composition.** GGG has
said this of PoE2 1.0's later acts (`exilecon-2026.md` §2), and it is the game's rule (XC15). **The reading**: a set is
an area's roster as a whole. PoE2's own Act 1 has 8 of its 69 names in three or four areas, so "no monster in more than
two areas" would be stricter than PoE2; the third-area appearances are in the story's clusters and mostly as a leader
or added member, which is XC15's "new composition". So: no two areas' rosters are the same set beyond two areas, and
every monster beyond its second area names its variant or composition in the table. Check: the act's monster table, per
monster.

**EA12. How many monsters an area has: PoE2's count, on the production maps.** PoE2's Act 1 areas have 2–11 regular
names, median 6, mean 6.5, and the later acts' areas more (GGG's game director wished Acts 2 and 3 had more,
`exilecon-2026.md` §2). An area copies PoE2's count, for the maps defined as production only: today the Waterlogged
Culverts. The older placeholder areas are not reworked for it. Each new production area's spec takes PoE2's count for
its area's place in the act and names the PoE2 area it reads.

## 4. Today's monsters

The 27 `Enemy_*.asset` are temporary, but they follow every rule. No asset has an archetype field
(`EnemyDefinition.cs`), and the act table is for the real Act I. A spec that builds one of EA1–EA12 into code or
content also says how today's monsters move onto it (the checks in `references/encounters/checks.md`). Today's
monsters are never a model for these rules: do not derive a rule from them.
