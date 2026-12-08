# Sources

The outside sources this skill draws on, how PoE2's sources are read, and how far each can be trusted. The notes that studied them, with URLs, dates and measurements, are in `Docs/Studio/research/game-design/` in the game repository.

## 1. Reading PoE2: the order

Before measuring a still, estimating, or stating a PoE2 number, rule or format as an open question, work down this order. Name the file and the build that answered, or say a step had nothing. Never leave "read or measure X later": look it up. `Docs/Reference/PoE2Sources.md` says what each source answers, its units, and which tables have answered what; a spec that answers a question from a table not listed there adds its line.

1. **What has already been read and committed:** the references, ledgers and census in `Docs/Reference/PoE2/`, and the research notes. A reading counts only when it names its file and build, and an older build's only while the census's `--compare` shows its file unchanged. A reading marked as inferred or provisional, measured by eye, or counted over the old extract's `art/` folder is a lead: read it again.
2. **The installed client,** read directly, for data, formats, rules, timings and GGG's own text. `Tools/poe2/poe2_client.py` reads a file and names the build; `Tools/poe2/poe2_dat.py` reads a data table. The executable is part of the client: "the client doesn't hold it" means the census row for the kind was read and the executable's strings and loaders were searched, and the reading says so. What only the server holds is named as such.
3. **Path of Building for PoE2 v0.23.1** for formulas, how stats combine and the constants it enters by hand. The client's code is read only where Path of Building is silent or looks wrong.
4. **Gameplay captures,** for what only a picture shows (how a thing reads). Then GGG's patch notes and the community sources below.

A PoE2 number Path of Building lacks is in the client's files before it is in a video.

**Where the client and Path of Building disagree:** see `principles.md` §1.

## 2. How to read each

- **Path of Building for PoE2**, tag **v0.23.1** (28 Jul 2026; data is PoE2 0.5, Return of the Ancients). If the clone isn't on disk, clone it outside the repository and read it as text; never run it:
  `git clone --depth 1 --branch v0.23.1 https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2.git ~/pob-poe2` (the default `Tools/pob-oracle/README.md` expects). File paths in this skill are inside the clone's `src/`. Line numbers in older notes came from a later development commit and are a few lines off (`Misc.lua` +1, `CalcOffence.lua` about +160 to +200): re-check any line at the tag. The line maps are in `itemization/poe2-item-baseline.md` §6 and `skills-and-gems/poe2-gem-baseline.md` §10.
- **"Not in `Data/Skills`" doesn't mean PoE2 lacks it.** Path of Building only generates what its builds can use; the skills it leaves out are named in `Export/Skills/SkillGems.txt` ("Potentially Disabled"). Check the client's own tables before saying PoE2 has no such thing.
- **The installed client** is on the desktop's Windows drive, mounted read-only on Linux (`/mnt/c/Program Files (x86)/Grinding Gear Games/Path of Exile 2 - poe2_production`; the environment variable `POE2_INSTALL` names another location). This path is needed because the game is installed under Windows. Read a file with `python Tools/poe2/poe2_client.py <path in the game> --out <a scratch folder outside the repository>` (`--under` for a folder), then its table with `python Tools/poe2/poe2_dat.py <table> --extract <that folder>` (`python Tools/poe2/fetch_schema.py` once on a machine). `.ot` and other text files are UTF-16. The build was **0.5.5.10** on 24 Nov 2026; name the build with every reading. PoE2's files are read, never committed and never given to an image model.
- **Readings of build 0.5.5.8** came from an extract of the client that no longer exists. They stand as readings of 0.5.5.8 while the census's `--compare` shows the file unchanged, except counts over its `art/` folder, which was mostly not PoE2's. Anything new is read in the installed client. Table units: 10 table units to a metre.
- **An official GGG statement** is named by its post and patch ("the 0.3.0 patch notes").
- **A read of the client's files that no committed note holds** goes in with the spec as its script and output, so it can be checked.

## 3. Code and data

| Source | Version | What it answers, and how far to trust it |
|---|---|---|
| Path of Building Community for PoE2, `src/` (MIT; generated data © GGG) | tag v0.23.1, PoE2 0.5 | The baseline for formulas and constants. Main files: `Data/Misc.lua` (generated: monster tables, GameConstants, Character.ot, Monster.ot), `Modules/Data.lua` (`data.misc`, partly hand-entered), `CalcOffence.lua`, `CalcDefence.lua`, `CalcSetup.lua`, `CalcPerform.lua`, `ConfigOptions.lua`, `Build.lua`, `Data/Bases/*.lua`, `Data/ModItem.lua`, `Classes/Item.lua`, `Export/Scripts/bases.lua`, `Data/Spectres.lua`, `Data/Essence.lua`, `Data/Skills/act_*.lua`, `sup_*.lua`, `other.lua`, `Data/Gems.lua`, `Modules/CalcTools.lua`, `CalcActiveSkill.lua`, `TreeData/0_5/tree.lua` |
| The installed PoE2 client (`Content.ggpk` and its bundles) | the build its own log names; 0.5.5.10 on 24 Nov 2026 | Any PoE2 data, format, rule, timing or GGG text. For data Path of Building also holds, the client wins at its build where they differ. Tables read so far for game design include `gameconstants`, `Character.ot`, `Monster.ot`, `keywordpopups`, `monstervarieties`, `monstertypes`, the `monsterpack*` tables, `mods`, `archnemesismods`, `rarity`, `grantedeffects`, `grantedeffectsperlevel`, `grantedeffectstatsets`, `geometryattack`, `geometrytrigger`, `geometryprojectiles`, `summonedspecificmonsters`, `monstershapeshift`, `monsterheights`, `bosslifescalingperlevel`, `worldareas`, `clientstrings`, `metadata/monsters/*.ot` and `metadata/characters/` |
| Path of Building Community (PoE1) | commit of 8 Sep 2026 | Comparison only, never the baseline. `Docs/FormulaAudit.md` was checked against it and is history |
| RePoE's PoE2 export, repoe-fork.github.io/poe2/ (`default_monster_stats.json`, `skills.min.json`, `skill_gems.min.json`) | game version 0.5.5.5, fetched Oct 2026 | A cross-check and a finder, never the source of a number. Holds PoE2 base XP per monster level and the skills Path of Building doesn't generate. Its life and armour columns matched Path of Building at all 100 levels, and its skills matched on all 40 levels of the six skills compared |
| RePoE's PoE1 export (`mods`, spawn weights) | PoE1 3.29.3.3 | PoE1's real affix weights, the baseline for item drop tables (`Docs/Studio/research/game-design/itemization/G_poe1_affix_weights.csv`, `G_poe1_weight_shapes.csv`) |
| poe2db.tw (Experience; Monster and Monster_Modifiers; Stackable_Currency, Crafting, Minimum_Modifier_Level; skill pages) | 0.5.x, patch often not stated | A cross-check and a finder. XP to next level, PoE2's monster drop bonuses, what each orb does, header lines Path of Building lacks (projectile speed) |
| poe2db's pre-1.0 datamine of the Duelist's sword skills | before PoE2 1.0 (11 Dec 2026) | Provisional: re-check after Path of Building's 1.0 export (`skills-and-gems/poe2-gem-baseline.md` §11) |
| The PoE2 wiki, poe2wiki.net | read 30 Oct 2026 | Community-written. Rules no data file holds: what sets a level, who can dual wield |
| A PoE1 currency drop table from the Taiwanese PoE wiki (forum thread 1848036) | 2014 | Community-written and never confirmed by GGG: the shape of PoE1's currency economy, not today's rates (`Docs/Studio/research/game-design/itemization/G_poe1_currency_weights.csv`) |
| The Prohibited Library's PoE1 sheets | PoE1 | Community-measured unique and base weights |

## 4. Official GGG

| Source | Date | Notes |
|---|---|---|
| Content Update 0.2.0 notes and the 9–10 Apr 2025 follow-ups (forum threads 3740562, 3750853, 3753015) | Apr 2025 | |
| "Item Changes in PoE2", forum thread 3774647 | 30 Apr 2025, 0.2.0g | The loot pass: rarity over quantity, tiered drops, guarantees |
| Content Update 0.3.0, The Third Edict, patch notes, forum thread 3826682 | about 29 Aug 2025 | Read through a summariser |
| Content Update 0.5.0, Return of the Ancients, patch notes, forum thread 3932540 | posted 21 May 2026, updates to 29 May | Best-base weighting, Greater orb floors, Divine more common; the Jeweller's Orb line ("Updates for 26/5/26") and the "0 Mana" line (Skill Changes) |
| 0.5.5 Forbidden Rites notes | 2 Sep 2026 | Not read for combat constants: open |
| GGG developer statements through the press (Jonathan Rogers, Mark Roberts, Chris Wilson) | 2023–2026 | Reported speech, not GGG's own text |

Patch dates conflict a little between sources: 0.5.0 is given as 22 May 2026 in one and 29 May 2026 in another. The latest live patch at the time of reading was 0.5.5 (2–3 Sep 2026), after v0.23.1.

## 5. Talks and videos

Narration by a player or guide-maker is community opinion. A number read off the screen, a tooltip or footage is an observation of the build shown. A developer speaking is GGG's or Blizzard's own word.

| Source | Shows | Notes |
|---|---|---|
| Spud the King, "POE2 Players don't understand AILMENTS: All 14 Explained" (YouTube `s51y3RJQmPI`, 31:35, 27 May 2026) | PoE2 0.4.x, recorded a little before the 0.5 patch notes | The ailment video the game's ailment readings use; measurements in `Docs/Studio/research/game-design/H_ailment_videos.md` |
| siddgang, "Ultimate Freeze & chill guide" (YouTube `_ZHHC4UR4u0`, 13:27, 16 Dec 2024) | PoE2 0.1.0 | Superseded by the one above; kept for the 0.1 tooltips |
| 50 itemization talks and videos, 2013–2026 (GGG at GDC 2019 and ExileCon, Blizzard at BlizzCon and GDC, Eleventh Hour Games, Diablo IV campfire chats, David Brevik, Chris Wilson) | | Studied in `Docs/Studio/research/game-design/itemization/J_video_notes.md`. Where the videos disagree with written summaries of them, the videos win |
| 41 skills and gems talks and videos (48 sections), 2010–2026 | | Studied in `Docs/Studio/research/game-design/skills-gems/E_video_notes.md`; quotes checked against captions by machine |
| Six PoE2 playthroughs | 0.1.0 to pre-1.0 | Measured in `Docs/Studio/research/game-design/skills-gems/G_skill_evidence.md`. Weigh the runs as its "How far to trust each run" says: one run drops off part-way, one was twinked, and three predate 0.3's support tiers |
| ExileCon 2026: keynote, PoE2 Q&A, gameplay demo, the Duelist and Shadow talk, boss design; and MisoxShiru's interview with Rogers and Roberts | 6–10 Nov 2026; PoE2 1.0 as shown before release | Studied in `Docs/Studio/research/game-design/P_exilecon_2026.md` and `exilecon-2026/`. Evidence for 1.0, not baseline. The Q&A has no captions: its quotes were heard by machine |
| ExileCon 2026, Act 5 gameplay with Mark Roberts commentating | 6 Nov 2026; PoE2 1.0's Act 5, monster level 54–55 | Studied in `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md` §8. Day 1 has no captions: every quote was heard by machine and not checked by ear. Act 5 isn't in the 0.5.5.8 client's `worldareas` |
| P4wnyhof, "Every PoE 2 Duelist Skill Is Out. Here's the One to Start With" (YouTube `QX2rSwbGJ6o`, 20:55, 27 Nov 2026) and "I Played Every Shadow Skill. Here's the One to Start POE 2 1.0 With!" (`-0orsiT_rbE`, 21:22, 21 Nov 2026); Kondyss, "Path of Exile 2: Duelist Act 1+ Gameplay (Gamescom 2026)" (`4GVKw5rnREo`, 98:34, 29 Aug 2026) | pre-1.0 builds | The melee inspiration: read, never copied. Tooltips are the game's own text (gem levels 1–7 in the Gamescom video, 13 in the Shadow video, 1–20 in the Duelist video). The client 0.5.5.10 and Path of Building hold none of these sets, so the readings are unverified until 1.0's client is read (after 11 Dec 2026). Studied in `Docs/Studio/research/game-design/skills-gems/P_duelist_shadow_standard.md` |

## 6. Design practice and other games

| Source | Used for |
|---|---|
| Ian Schreiber, *Game Balance Concepts*, "Level 7: Advancement, Progression and Pacing" (2010) | Curves and pacing |
| Soren Johnson, "Sid's Rules" (2009) | Double it or cut it in half |
| Erich Schaefer, "Postmortem: Diablo II" (2000) | XP and density changes are the costliest to retest |
| Eleventh Hour Games, "Overhauling Defenses in Last Epoch" (2020) | Defence design |
| Riot Games, "/dev: Balance Framework Update" (2020) | A balance framework |
| Diablo IV patch notes and campfire chats, 1.0 (Jun 2023) to 3.0.0 (Apr 2026) | Secondary research: `combat-progression/precedents.md`, `itemization/precedents.md`, `skills-and-gems/precedents.md` |
| Diablo I–III, Last Epoch, Lost Ark, Grim Dawn, Torchlight, Wolcen, Hades and others | Precedents and ledgers of what studios did and what it cost (the `precedents.md` and `design-ledgers.md` files) |

## 7. The game itself

"The game today" always means the code and data as read now: `Assets/Game/Content/Config/GameRules.asset`, `Assets/Game/Core/Combat/`, `Core/Progression/`, `Core/Items/`, `Core/Stats/Tags.cs`, `Data/Definitions/`, `Assets/Game/Content/`, and the maths pages `Docs/CombatMaths.md`, `Docs/ItemMaths.md`, `Docs/SkillMaths.md`. The first monsters, items, skills and supports were early test content and are never a reason or a baseline.
