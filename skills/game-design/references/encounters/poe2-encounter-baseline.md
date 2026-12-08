# Encounters: PoE2's baseline (where each answer is, and what it says)

Which PoE2 source answers which question about monsters, packs, monster modifiers and bosses; PoE2's Act 1 in numbers;
what may be copied; and how a reading is named so it can be checked again.

The encounters domain copies PoE2's encounter model as its data shows it: packs and encounters work as PoE2 handles
them. Where the data is silent, the gap is an open design question: state it as a question with a recommendation,
never as a settled default.

**Where the client and Path of Building disagree**: data the client ships wins at its named build, written beside
Path of Building's value; a formula, or a constant Path of Building enters by hand, stays Path of Building's
(`Docs/CombatMaths.md` §7). A unit or a convention is an open design question.

The research files named below are in the game repo under `Docs/Studio/research/game-design/encounters/` (its scripts
in `scripts/`, their outputs in `scripts/out/`). The game's fuller reading of the client's monster files, chapter by
chapter, is `Docs/Reference/PoE2/monsters.md` and `Docs/Reference/PoE2/monsters/`.

## 1. Which source answers what

Path of Building is Path of Building for PoE2, v0.23.1. "Client" rows are the PoE2 client's files, read at build
0.5.5.8 unless marked.

| Question | Source | Used in | Note |
|---|---|---|---|
| A monster's life, damage, attack time, attack range, speed, skills | Path of Building `Data/Spectres.lua` (93 Act 1 entries; exporter `Export/Scripts/minions.lua`) | `archetypes.md` EA2 | `Spectres.lua`'s numbers are data generated from the client, so the client's `monstervarieties` wins at its build where it differs, written beside; a formula or a constant Path of Building enters by hand stays Path of Building's |
| The level tables, poise, the monster constants | Path of Building `Data/Misc.lua` | `combat-progression/monster-scaling.md` §1–§2 | |
| Body size, attack distances, aggro, XP multiplier, tags, mods, the boss flag | client `data/balance/monstervarieties.datc64` (2,794 rows) | `archetypes.md` | 10 table units ≈ 1 m |
| An area's roster and its boss | client `monsterpacks` + `monsterpackentries` (members, leaders, additional members), `worldareas.Bosses_MonsterVarietiesKeys` | `archetypes.md` §3; `packs.md` §1 | `worldareas.Monsters_…` is empty for G1 |
| Pack sizes | client `monsterpacks` `MinCount`, `MaxCount`, `BossMonsterSpawnChance`, `BossCount`, `AdditionalCounts` | `packs.md` EP2, EP3 | in the game (`Docs/CombatMaths.md` §4, "Pack size") |
| Monster modifiers: the pool, weights, names | client `mods` (Domain 3, PREFIX / SUFFIX / NEMESIS), `archnemesismods` (names) | `monster-modifiers.md` §2 | |
| A rarity's fixed mods: life, XP, the loot bonus | client `mods` `MonsterMagic1–14`, `MonsterRare1–16`, `MonsterUnique1–14`; RePoE for the same rows, as a cross-check only | `monster-modifiers.md` EM1 | |
| A boss's numbers, skills, cooldowns, base states | client `monstervarieties`, `grantedeffectsperlevel.Cooldown`, `metadata/monsters/bossbase.ot`, each boss's `.ot` / `.act` | `bosses.md` | |
| A skill's shape, size and delay | client `grantedeffects.SkillID` → `geometryattack` / `geometrytrigger` / `geometryprojectiles` | `telegraphs.md` | the column meanings used there are an inference |
| A skill's kind and the table that holds it; its sizes, durations, counts and distances | client `activeskills` (kind) → `geometryattack`, `monsterprojectileattack`, `monstermortar`, `tablecharge`, `spawnobject`, … (by `SkillID`); `grantedeffectstatsets` / `…perlevel` (the numbers); `projectiles.ProjectileSpeed` | `telegraphs.md` ET2a, ET2b, ET5 | |
| A hazard's surface and duration | client `groundeffecttypes`; the casting skill's `base_skill_effect_duration` | `telegraphs.md` ET6 | Act 1: 4 s regular, 10–30 s bosses |
| An aura mod's radius | client `mods.BuffTemplate` → `bufftemplates.AuraRadius` | `monster-modifiers.md` EM13 | |
| GGG's own definitions (modifiers, minions, packs, power, ground surfaces, block, slows) | client `keywordpopups.datc64` (the client's text, 1,030 rows) | `monster-modifiers.md` EM6, EM11, EM13–EM16; `packs.md` EP2, EP6 | GGG's wording, not a guess |
| A rare monster's name | client `words.datc64` wordlists 3–5, by monster tags | `monster-modifiers.md` EM15 | the method only; the words are GGG's |
| What every monster and boss inherits | client `metadata/monsters/monster.ot`, `bossbase.ot` (UTF-16) | `telegraphs.md` ET2; `bosses.md` EB5 | |
| The installed client against the 0.5.5.8 reading | `Content.ggpk`, `PathOfExile.exe` (client 0.5.5.10) | `G_completeness_pass.md` §3 | identical for encounters but one Act 2+ skill |
| How GGG designs encounters | GGG's own statements: `exilecon-2026.md`; ExileCon 2026's boss design talk (`bosses.md` EB15) | `references/principles.md` G1–G20, XC14–XC16 | |

**Not in any file we hold** (checked 20 Nov 2026; say so rather than guess):

- the AI, and a boss's phase thresholds and move choice (the server's `.ais` files: there is no `.ais` in the client);
- how often a campaign area rolls magic and rare packs (`packs.md` §2);
- how an area weights its packs, beyond the unnamed column `packs.md` §2 reads;
- how many mods a magic or rare monster rolls, if `rarity` is the item table;
- how a boss's loot mods stack;
- which member of a rare pack is the rare, and whether a magic pack's monsters share one modifier set (the installed
  client was read for it: not there, so the server rolls it).

Each gap is an open design question for the spec that meets it.

**`MonsterUnique8` is not an attack-damage mod.** Path of Building's exporter reads it as a unique's attack-damage mod
(`Export/Scripts/bossData.lua`), but at build 0.5.5.8 it is `monster_drop_higher_level_gear` 2 with
`monster_grants_gambler_stock` 1: no unique attack-damage mod exists there, so a unique's damage is the −35% row alone.
That the exporter's id is stale is an inference.

**The server's own tables** (`PathOfExile.exe`, client 0.5.5.10): of its 804 `Loaders::` names, 16 load a table the
client's `Content.ggpk` doesn't ship, among them `ArchnemesisModsServer`, `GameConstantsServer`, `ModSets`,
`DropPool`, `UniqueRarity` and `RogueExileItemTemplates`. What they hold (a mod's reward, the count's weights, drop
chances) is a gap no file read can fill (`G_completeness_pass.md` §4).

## 1a. Encounter types PoE2 has that the game hasn't got

PoE2's campaign has encounters beyond packs and bosses (the client's data and its text):

- **strongboxes**, chests that release packs when opened (`strongboxes`, `strongboxpacks`; `keywordpopups`
  `Strongbox`);
- **shrines**, guarded by worshipper packs (`shrines`; `ShrineMonster`);
- **essence monsters**, trapped in crystal, carrying an essence's mods and dropping it (`essences`; `Essence`);
- **rogue exiles**, monsters with a player's skills and gear (`rogueexiles`; `RogueExile`).

The league mechanics (Expedition, Ritual, Breach, Delirium and the rest) are endgame or league content, outside the
domain. None of the four is in the game, and each is a new system. **The game's rule**: essence monsters and rogue
exiles are not adopted; shrines will be, but not yet; strongboxes may be, in the future. The game will have its own
league mechanics instead, added in a similar fashion to PoE2's, on an architecture that keeps each new one from getting
messy: `Docs/AreaMechanics.md`. None of them is in scope for a spec now. When one is, a spec for a shrine or a
strongbox starts from its tables here, and its rewards are itemization's.

## 2. PoE2's Act 1 in numbers (the baseline the domain's rules check against)

| Measure | PoE2 Act 1 (client 0.5.5.8 unless marked) | Read from |
|---|---|---|
| Regular monster names | 69 over 15 areas (the Lost Catacombs left out), 2–11 an area | the pack tables |
| Names in one area / two / three / four | 50 / 11 / 7 / 1 | the pack tables |
| Life multiplier, regular | 0.65–2.5 (65–250%) | `monstervarieties`; Path of Building's `Spectres.lua` has 0.6–2.5 |
| Damage multiplier, regular | 0.65–2.7 | as above |
| XP multiplier | = life for 118 of 120 varieties | `monstervarieties` |
| Attack time | 0.99–3.75 s regular (mostly 1.5), bosses 1.5–3.54 s | `AttackSpeed`; Path of Building's `attackTime` has 0.99–3.0 |
| Attack distance | melee 3–20 units (0.3–2 m), ranged 28–65 (2.8–6.5 m) | `MaximumAttackDistance` |
| Pack size, mean | 4.34 (area means 2.50–7.10) | `packs.md` EP2 |
| Packs with a leader / with additional members | 28 / 41 of 72 | `monsterpacks` |
| Bosses | 13 in the areas' rows over 16 areas, Freythorn's King in the Mists besides | `worldareas` |
| Boss life / damage / XP multiplier | 0.98–2.37 / 1.33–4.0 / 2.0–3.0, before the unique row | `monstervarieties` |
| Boss skills / cooldowns | 9–35 skills; cooldowns 3–40 s | `grantedeffectsperlevel` |
| Unique row | life ×29 (+2800%), damage ×0.65 (−35%), XP +750% | `mods`; the game keeps it for bosses |

**Act 1 is level 1–15**, inside the game's level-20 limit for now; later acts' data is read for format only.

## 3. What may be copied

Numbers, tags, formats, rules, code and methods: a variety's multipliers, a pack's composition and counts, a mod's
stats, weights and name, a skill's shape and timings, the boss base's states. **Never** a model, animation, effect,
sound or texture, and nothing from PoE2's files to an image model. A PoE2 monster's **name** is GGG's content, not a
format: our monsters take our own names (the story's, when it is back), never PoE2's.

## 4. How to cite

A reading names its file, its column or row, and the build it was read at:
`data/balance/<table>.datc64 <column or row> (<build>)`, e.g. `monstervarieties.datc64 LifeMultiplier,
Metadata/Monsters/Drowned/DrownedRiverbank (0.5.5.8)`; a client text file by its path (`metadata/monsters/bossbase.ot`,
UTF-16). A script that read it is named beside it (the scripts folder above; run with `python -I` from the repo
root). A Path of Building value names its file at v0.23.1.

The rows above are readings of build 0.5.5.8, whose extract no longer exists. Each stands while the census's
`--compare` (`Tools/poe2/poe2_census.py`) shows its file unchanged, and anything new is read in the installed client
(`Tools/poe2/poe2_client.py`, `Tools/poe2/poe2_dat.py`) and names that client's build.

## 5. Every file checked (the completeness pass)

Every table of the client's data at build 0.5.5.8 (1,025 tables) has a verdict for this domain in `G_checked_tables.csv`
(a rule here and where, read with the reason, another domain's, league, cosmetic, story, empty or unreadable), made by
`scripts/pba2_checked_list.py` from the scripts that read them. The client's files are in `G_completeness_pass.md` §3:
`data/balance/`, `metadata/monsters/` (8,108 files: `.ot`, `.act`, `.ao` and the rest) and `data/statdescriptions/`
(589) of the installed 0.5.5.10 client, compared file by file with the 0.5.5.8 reading, and the executable's table
loaders. A spec that reads a table or file not on that list adds it there with its verdict, so "nothing missing" stays
checkable.

**When the client patches**, a reading stands only while the census's `--compare` shows its file unchanged. For this
domain's files `scripts/pba2_client_diff.py` and `scripts/pba2_client_rowdiff.py` make the same check file by file and
row by row.
