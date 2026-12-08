# Encounters: the domain in one page, checks and never-do list

What the encounters domain covers and rests on, what every monster spec carries, the checks before review (on top of `references/specs.md` §6) and what never to do.

## 1. The domain in one page

- **The baseline:** PoE2's encounters as its data holds them: packs and encounters work as PoE2 handles them. Path of Building v0.23.1's `Spectres.lua` gives a variety's life, damage, attack time and range. The client's files give the rest: `monstervarieties` (size, distances, aggro, tags, mods), the pack tables, `mods` and `archnemesismods` (the monster mod pool and names; each rarity's fixed rows and loot bonus), the bosses' rows and `bossbase.ot`, and `geometryattack` / `geometrytrigger` (shapes, sizes, delays) (`poe2-encounter-baseline.md`). Readings taken at build 0.5.5.8 stand while the census's `--compare` shows the file unchanged. Act 1 (levels 1–15) is the yardstick. PoE2's monster and boss names, looks and fights are GGG's and never copied.
- **What the domain covers:** archetypes and an act's monster table (`archetypes.md`), packs (`packs.md`; the system's spec is `Docs/Specs/encounters/SPEC-052-monster-packs.md`), monster modifiers and their loot bonus (`monster-modifiers.md`; `Docs/Specs/encounters/SPEC-053-monster-modifiers.md`), boss specs (`bosses.md`), telegraphs as data (`telegraphs.md`).
- **What it does not cover:** density and placement (level design's), the arena's room (level design's; this domain gives its inputs, `bosses.md` EB6), a finished effect (visual effects'), a monster's look (character art's).
- **Every monster spec carries** (`templates/monster-spec.md` with `templates/monster-numbers.md`): its archetype and nearest PoE2 variety, the decision it forces, its pack roles and tags, and one row per attack (shape, size, wind-up, cooldown, avoidable, reacted or learned, telegraph). Packs: `templates/pack-spec.md`; mods: `templates/monster-modifier.md`; bosses: `templates/boss-spec.md`; an act: `templates/act-monster-table.md`. A spec with an empty row is not finished.
- **The game's rules for encounters:**
  - Every boss is epic, and none of today's monsters is a boss: no area ends in a boss, and each ends at its way on, as PoE2's bossless areas do. What the six former boss monsters become is an open design question.
  - An area copies PoE2's number of monster types, on the production maps only (the Waterlogged Culverts today).
  - Eight archetypes. XC15's set is an area's roster. Gap lengths, hazard durations, phase thresholds and fight length are set per spec from PoE2's rows; the thresholds and fight length are stated as open questions in each boss spec. Pack weights are the pack spec's.
  - Magic monsters take 1 mod and rares 2–4, evenly. Each mod adds +100% loot rarity, PoE2's stated floor from the client's `keywordpopups.datc64` (`Docs/CombatMaths.md` §4).
  - Waiting for the story: XC16 and a named rare's narrative.

## 2. Checks before review

1. Every monster, pack, mod and boss number names its PoE2 row (Path of Building's file, or the client's table, row and build) or says why it departs, as a deliberate deviation with its reason.
2. Every damaging attack has its full row (`telegraphs.md` ET1–ET5); every hazard its duration as an open question (ET6).
3. Every mod passed the excluded-mechanic filter (`monster-modifiers.md` EM4) and its spawn tags (EM3).
4. A boss spec gives level design its arena inputs (`bosses.md` EB6) and proposes phase thresholds and fight length as numbers, stated as open questions (EB4, EB8).
5. The act's monster table checks XC15 per monster (`archetypes.md` EA11).
6. Loot: the rarity's rows and the boss's mods, stated and checked by the loot report (EM11, EB10).
7. Today's monsters and bosses take every rule the spec builds, with the rule or in a named content migration (`references/specs.md` §6, check 10).
8. A pack's size is worked in a line by `packs.md` EP2 (a leader also listed as an additional member is there at its chance, not always) and set against its area's band (EP3); any change made to fit is an open question.
9. The one-shot check takes the maximum roll × a crit (×1.3); damage shares come from the borrowed rows' multipliers, or say why not (EB3, EB7).
10. Every size in metres, every body-only cue stated as ET3's exception, every hazard's duration asked with a recommendation (ET1, ET3, ET6).
11. A read of the client's files that no committed note holds goes in with the spec as its script and output, so it can be checked.
12. "The game has no X" only after reading its definition (`EnemyDefinition.cs`, `BossDefinition.cs`).

## 3. Never

- Never state a monster, pack or boss number from memory or from a still when the client's files hold it.
- Never copy a PoE2 monster's or boss's name, look, model, animation or effect; never design a boss whose story is needed before the story exists.
- Never a monster heavy stun, stun bar, armour-break, stun or charge mod; never assume hinder or aggravate.
- Never a telegraph whose shown area differs from its hitbox (`skills-and-gems/readability.md` R1); never an unmarked unavoidable hit (`references/principles.md` G2).
- Never a pack drawn member by member from the area's pool once packs are authored (`packs.md` EP1); never move pack size to pass the pacing gate.
- Never let a rare's minions out-live a magic monster (G5); never modifier inheritance on kill (EM7).
- Never decide density or a monster's placement (level design's), or a boss's arena size from its look.
