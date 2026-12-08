# Interaction matrices

Most balance problems come from unforeseen interactions or the fine print of affixes (GGG's Laz, 2012). A matrix
makes "every keyword and affix" mechanical instead of a matter of what you thought to try. An agent's exploration
is otherwise bounded by its imagination.

## Which matrix applies

Pick the rows by what the feature touches.

| Matrix | Run it on | Against |
|---|---|---|
| Skill × support (applicability first, then behaviour) | Any skill, support or skill-tree feature | The gems on main at the change's commit; `Docs/SkillMaths.md` and the specs in `Docs/Specs/skills/` |
| Affix × item base; affix tag × skill tag | Any affix, base or item feature. Run the skill-tag half on a skill feature too | `Docs/ItemMaths.md` and the specs in `Docs/Specs/itemization/` |
| Par loadout × monster modifier, and combinations of modifiers | Any combat or monster feature. It is the first matrix to run on one | The par loadouts (A Iron Warden, B Flesh Reaver, C Hybrid Conduit, in `BalanceReportTools`) and the monster mods that can roll (`Docs/CombatMaths.md` §4, the Monster mods rows) |
| Damage type × ailment × target rarity | Any ailment or rarity change | `Docs/CombatMaths.md` §3 |

**Count the real combinations before choosing a tier.** When a rare rolled 2–3 mods from eight, every real
combination (8 singles + 28 pairs + 56 triples) was small enough to run exhaustively. The pool and the count a rare
rolls have since changed (`Docs/CombatMaths.md` §4; `RareMinMods` and `RareMaxMods` in `Core/Combat/Monsters.cs`), so recount from that page: run all of them if the set is still
small, and go pairwise if it isn't.

## The three tiers

This split is our own design; it has not been measured against another.

1. **Exhaustive for applicability.** A cheap truth table over every pair: every skill × every support (allowed or
   refused, and the refusal's tag reason against the spec), every affix × every base. Invariant-only: no exception,
   finite non-negative numbers, applied or refused for a stated reason. Cheap enough to run over all pairs in Core.
2. **Pairwise for behaviour.** Every value pair of every two factors is covered, not the full product. Most faults
   in the systems NIST studied came from one or two interacting factors, and nearly all from six or fewer. That
   claim is from memory of NIST's combinatorial-testing work (Kuhn et al.); the source was not opened, so verify the
   shares before quoting them. With about 30 supports × 100 affix kinds the pairwise set is near 3,000 cases instead
   of the full product. That figure is an illustration, not a count.
3. **Targeted triples for known risks.** Chains you name by hand: several "more" sources together (the multiplier
   ledger's largest product), conversion × gain-as-extra × ailment, crit × ailment × threshold, leech or recoup ×
   damage over time, multiple projectiles × area supports.

Add **one "fine print" test per affix and unique:** read its exact wording and test the condition it names
("while", "on hit", "against"), not only its stat.

## Keeping it small

- **Equivalence classes by tag.** A support interacts with a skill's tags (attack, spell, projectile, area, melee,
  duration, damage types). Test it against one representative skill per tag set it accepts.
- **Invariants over all pairs, exact numbers over a few.** Check exact values only for chosen pairs, against the
  spec's worked numbers or the golden files. A property that holds doesn't prove a value: pair each with an example.
- **One affix at a time, then pairs.** Affixes that only add a stat are linear: single-factor tests are enough.
  Pairwise is for conditional affixes.
- **Monster modifiers against the par loadouts,** then against two modifiers at once, through the fight simulator.
  Look for time-to-die and time-to-kill outliers. Report them as balance evidence, never as a verdict.

## Building it in NUnit

Unity's NUnit fork (`com.unity.ext.nunit`, in the project's package cache) has `[Pairwise]`, `[Combinatorial]` (the
default full product), `[Sequential]` with `[Values]` or `[ValueSource]`, and `[TestCaseSource]` for generated rows
(seen in the package's `nunit.framework.dll`). So a Core.Tests fixture can take damage type × ailment × rarity as
generated rows, not one hand-written test per cell.

Generate the rows **from content data** (the catalog's ids and tags), never from a hand-typed list. A new support or
affix then joins the matrix by itself.

**Log which cells ran.** Write which cells ran, and which applied or were refused. A missing row is a coverage gap,
and coverage gaps were Riot's main source of misses.

## A matrix as a permanent test

A matrix built for one review is a probe. A matrix that should guard every future change belongs in the codebase's
test suites, with its row generator (`Docs/Engineering.md` §8 asks for a skill × support matrix in which every pair
is tested or marked not applicable). Which cells are meant to pass comes from the spec, not from the tester.
