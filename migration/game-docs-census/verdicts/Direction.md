# Verdict: Docs/Direction.md and the 44 direction rules

| | |
|---|---|
| Page | `Docs/Direction.md` (game-main at 0606671e7, 10 Dec 2026) |
| Size | 25 lines, 20 non-blank, 299 words, 1,815 bytes; 4 commits (last 5a2712088, 10 Dec 2026) |
| Usage | 22 board sessions since 7 Dec touched it; 6 files point at it (`AGENTS.md:12` "Read first" row 2.1, `Docs/PARKING_LOT.md:7`, `Docs/Prose.md` 1.2, `Docs/Rules/direction.md` r-24b7, `Tools/ci/unity_skip.py:46`, `Tools/ci/test_check_prose.py` fixtures) |
| Rules | 44 rules in force, area "direction". The board generates `Docs/Rules/direction.md` from them (239 lines). `Docs/Rules/README.md` lists only this one area |
| Method | Read-only. Checked against `Assets/`, `Tools/`, `Docs/Reference/PoE2/`, the page's git history, DECISIONS.md and `_replaced_decisions.json`. No Unity run, so nothing was checked by playing |

## 1. Purpose

**Page.** George's standing direction for the game: what is built, in what order, and what is on hold. `Docs/Prose.md` 1.2
names it as the one home for that kind of statement, and AGENTS.md's "Read first" table sends every session there first.
Most of the 22 sessions read it because AGENTS.md row 2.1 tells them to, not because they edit it.

**The rules.** Standing rules that used to sit in this page's "Standing rules" and "PoE2's sources" sections. They were
moved to board records on 9 Dec 2026 (d4cc45f18, f5909bae7, 5a2712088). Every one is "judged in review", and no test names any of them.

## 2. The page's statements

Statuses: VERIFIED, meaning the fact or ruling checks out against the cited code, data, reading or decision; WRONG, meaning the code, a later ruling or the
page itself contradicts it; UNCHECKED, meaning it can't be checked read-only, with the reason given.

| # | Line | Statement (short) | Kind | Status | Evidence |
|---|---|---|---|---|---|
| P1 | 3 | "George's standing direction for the game: what we build, in what order, and what is on hold" | purpose | VERIFIED | `Docs/Prose.md` §1 row 1.2 gives this page that home |
| P2 | 3 | "His rules in force are records on the board, read in [the rules pages](Rules/README.md)" | pointer | VERIFIED | `Docs/Rules/README.md` exists and lists "direction: 44 rules" |
| P3 | 7 | "Gameplay before graphics. Combat and itemization first" | ruling, no D-row | WRONG | No D-row says this. The text dates from the pre-studio CLAUDE.md (302934284, 15 Oct 2026), which D-256 classes as "testing". D-257 (1 Nov) took "graphics upgrades" off hold. D-791 and D-832 copy PoE2's graphics, rendering and map generation now. The code agrees with the later rulings: `Assets/Game/Core/World` has Terrain 655, Ground 44, Lighting 23, Water 12 and Effects 11 .cs files, and `Presentation/Rendering` has 97. Combat has 82 and Items 67. r-pkdq also contradicts this line |
| P4 | 7 | "very low-poly placeholder art is fine" | ruling, no D-row | WRONG | Comes from the first commits (302934284). D-003 superseded Act1.md's "very low-poly placeholder biome kits", and `Docs/Assets.md` §1 "Style" says "realistic, photoscanned or hand-made PBR only … Stylised packs … only for blockouts" |
| P5 | 8–9 | "basic features, screens …, item base types, skills and balance come first; real art, maps and graphics come last" | ruling D-001 | WRONG | D-001 is not listed as replaced, but D-257 lifted the graphics hold and D-791 and D-832 order the graphics and map systems taken now. The code shows that work has been done (P3). The line no longer describes the order George has ordered since |
| P6 | 9–10 | "Today's maps, dressing and third-party assets are placeholders: don't dress, fix or optimise them further" | ruling D-001, D-147 | WRONG | As written it covers the Culverts. Line 24 of the same page allows asset work there, and later rulings dress them (D-725 silt drifts, D-729 water, D-886 round-4 kit). Their own kit is in `Assets/Game/Art/Zones/WaterloggedCulverts/Tiles/*.tdt`. The page contradicts itself |
| P7 | 11 | "Everything made since 24 Oct 2026 is production; everything before it was testing" | ruling D-256 | VERIFIED | D-256 ("the studio started on 24 Oct 2026"). Git agrees: the first studio-skill commit is ef24fa954 (24 Oct 2026) |
| P8 | 12 | "Today's monsters are temporary" | ruling D-256, D-736 | VERIFIED | D-736. `Assets/Game/Content/Monsters` holds 27 `Enemy_*.asset`, and e9174df0e (22 Nov) took the boss mark off them (D-759). The other half of D-736 is in r-kq9w, so one decision is split across two homes |
| P9 | 16 | "George's own redesign of the skills, supports and items is on hold" | ruling D-897 | VERIFIED | D-897 (5 Dec 2026), not replaced |
| P10 | 16–17 | "The ten Act I gems, two per weapon class, are open to design, build and redesign freely" | ruling D-369, D-400, D-517, D-897 | VERIFIED | All ten are in `Assets/Game/Content/Gems/Skills`: Skill_CinderWall, Blight, StormSlash, RiftCut, SlagBlast, PileDriver, ArrowRain, LongDraw, Overcharge, HeatRay. The five classes are in `Core/Balance/SkillSweep/SweepWeaponClass.cs:27-31` (wand, two swords, two-handed maul (ItemType.Mace), bow, arm cannon) |
| P11 | 17 | "No other new gem" | ruling D-260, D-897 | VERIFIED | Skills added since 6 Nov (`git log --diff-filter=A`) are the ten plus Skill_ScatterBlast. ScatterBlast is a rename of Skill_BoneShrapnel in 58136e5e7 (D-424), not a new gem. The 8 supports are unchanged |
| P12 | 17–18 | "The other gems and supports … stay playable and balanced, and change only where George has ordered it (the melee rework)" | ruling D-897, D-817 | UNCHECKED | Whether they are playable and balanced needs a Unity run. "The melee rework" cites D-817, which `_replaced_decisions.json` lists as amended by D-832. Its build PR #964 was closed before merge (D-832), and no later commit builds it (git log --grep "melee rework" ends 29 Nov). The parenthesis points at an order whose state the page doesn't give |
| P13 | 19 | "The map side starts on the Waterlogged Culverts" | ruling D-151, D-152, D-501 | VERIFIED | `Assets/Scenes/Zones/CulvertsTestSlice_s0.unity`, `_s1.unity`; `Content/Areas/Area_WaterloggedCulverts.asset`; `Art/Zones/WaterloggedCulverts/`. D-151 is listed as replaced by D-501, which confirms it |
| P14 | 19–20 | "The other maps and their assets are retired" | ruling D-147, D-161, D-501, D-584 | WRONG | Only the art was retired. `Assets/Game/Content/Areas` still holds 19 other areas (Mourning Quay, Silt Crossing, Black Reedbanks, Gravefen Road, …). `Assets/Scenes/Act1.unity` is the scene the play tests load (`FlaskAreaChangeTests.cs` GameScene). The story-v1 boss prefabs (Monster_Chainwright, Reclaimer, GateCommander, FatherAldous, RootboundElder) are still in `Prefabs/Characters/Monsters`. D-584 kept Act I on grey placeholders, which the page doesn't say. It also leaves out D-501's exception for the test zones |
| P15 | 20 | "the culverts' earlier scenes (`WC_Example`, `WC_Full`) with them" | file claim D-151, D-501 | VERIFIED | No file named WC_Example or WC_Full exists under the repo. The names survive only in old Docs/Studio and culverts judge notes |
| P16 | 21 | "On hold …: anything that needs the story …: maps, NPCs, quests and quest items" | ruling D-257 (listed replaced by D-501, which confirms it) | VERIFIED | Since 1 Nov, `Content/Npcs` and `Content/Quests` have only two commits: f47092470 (gem data model, 7 Nov) and e9174df0e (boss mark off, 22 Nov). Neither is new story content |
| P17 | 22 | "new gems, bar the ten" | ruling | VERIFIED | Same as P11. Says the same thing as line 17 on the same page |
| P18 | 22 | "anything past level 20 (new art, models, effects, builds and balance; merged data stays)" | ruling D-257, D-258 | VERIFIED | Merged data stays: gem tables keep 40 rows (`Tests/Content.Tests/HeldGemRowsContentTests.cs:54`, "2 * SkillGems.MaxLevel … 40 rows"; D-360). **Wording problem:** "builds" contradicts D-897 and r-k6ga ("there are no set builds") |
| P19 | 22–24 | "everything past item level 20: the balance, simulations and tests of weapon and armour sets cover item levels 1 to 20 only" | ruling D-516 | WRONG | The code doesn't do this. `Docs/Balance/LootReport.md:11-31` and `:37-46`, held current by the test TheCommittedLootReportIsCurrent, simulate 10,000 rares and 10,000 magic items at item levels 30, 45, 60 and 82. `Tests/EditorTools.Tests/LootReportTests.cs:80` rolls at 82, and T05 (:86) checks every ladder at the cap. `Core/Items/LootGenerator.cs:37` has MaxItemLevel = 82. The skill sweep reports an "any item level" column beside the item-level-20 one (`SkillSweepReport.cs:164-173`). Either the code or the line has to change |
| P20 | 24 | "Lock in Act I first" | ruling D-257 (paraphrase) | UNCHECKED | Nothing measurable. It restates the level-20 hold |
| P21 | 24–25 | "Asset work on the Waterlogged Culverts, the proving ground and test zones like it is allowed" | ruling D-257, D-501 | VERIFIED | D-257's words. `Assets/Scenes/ProvingGround.unity` and the Culverts scenes exist |

**Page counts:** 21 statements checked: VERIFIED 13, WRONG 6, UNCHECKED 2. The page carries no D-numbers or task ids
(Prose 2.7 holds). It isn't in `LINE_PAGES` (`Tools/ci/check_prose.py:284` lists only AGENTS.md and Prose.md), so no
line of it has an id or a holder.

## 3. The 44 direction rules

Kind: S = a real standard; H = history or contains history; P = process or session operations, not about the game; G = a fact about game design.

| # | Rule | Statement (short) | Kind | Status | Evidence, duplicates, contradictions |
|---|---|---|---|---|---|
| 1 | r-zeyh | "Where a robust, industry-standard package or design does the job, we use it" | S (Why is H) | UNCHECKED | Judged. Its Why is board history (board tasks t-cvt5 and t-hmv2) and names r-tdqt, which is not in force in this area. **Duplicates r-9c7t** (r-zeyh is the wider one) |
| 2 | r-2gvx | "Paid asset packs are used only once George decides to buy them" | S | VERIFIED | `Assets/ThirdParty` holds only AmbientCG, PolyHaven, Sketchfab and Mixamo, all free. D-498 and D-624 refused paid items. **Duplicates r-6hbg** ("anything paid … asked first") |
| 3 | r-8yk2 | "No ripped or copyrighted game asset is used" | S | VERIFIED | No GGG asset file found. The only PoE2-format files are our own: test fixtures `Tests/Core.Tests/Terrain/Fixtures~/greybox/Metadata/Terrain/Studio/Greybox/Objects/*.ao` and the `wc_tile_*.tdt` Culverts tiles. Overlaps r-bjap's "its assets never are" |
| 4 | r-9sxn | "Screenshots of other games may be given to image models … never copies a specific asset" | S | UNCHECKED | Image-model inputs can't be inspected. The old clause "PoE2's files never reach an image model or the build" (D-619, D-595) went into no direction rule. `Docs/Assets.md` still holds the image-model part |
| 5 | r-ca8z | "Images … generated with ChatGPT or Codex (Tools/imagegen) may ship …" | S | VERIFIED | `Tools/imagegen` exists (`Tools/README.md:34`). The old condition "every generated file that ships is recorded in Assets.md §5" was dropped from the rule. Assets.md still holds it |
| 6 | r-nsdq | "A free online asset may be used for the maps only when its licence allows a commercial game (CC0, CC-BY with credit, the Unity Asset Store's free assets)" | S | WRONG | `Docs/Assets.md` §1 (lines 20-28) also allows "Fab listings under the Fab Standard License" and Mixamo (D-004). The rule's closed list contradicts the page that governs licences. The old condition "recorded in Assets.md before it is committed" was dropped (D-003, which is listed as replaced by D-257 and D-651) |
| 7 | r-qjyg | "AI-generated meshes may be used as starting material" | S | VERIFIED | D-650 (15 Nov) lifted the ban. **Overlaps r-rk4p** |
| 8 | r-rk4p | "Library assets and generated meshes are reworked into our kit, never dropped in" | S | VERIFIED | D-651. `Docs/Assets.md` §1a holds the same text (the statement appears twice) |
| 9 | r-9dfb | "engineered like a AAA game from the ground up, prototype or not; Docs/Engineering.md is binding" | S | VERIFIED | `Docs/Engineering.md` exists (sections 1-10). "prototype or not" is leftover phrasing |
| 10 | r-cuga | "Work never waits for an object, a piece of art or content to exist before building what it will need" | S | UNCHECKED | Judged. **Duplicates r-pkdq**: both come from the old bullet "Build it now, never 'once an asset needs it'" |
| 11 | r-kq9w | "Today's temporary monsters follow every new rule until real monsters replace them" | S | VERIFIED | D-736 (named 27 `Enemy_*.asset`). All 27 in `Content/Monsters` carry PoE2 aggro fields. **Splits D-736 with Direction.md line 12** |
| 12 | r-pkdq | "Whatever Path of Exile 2 does, a system, a rule, a check or a setting, is built now and in full" | S | VERIFIED | The code follows it (Core/World/Terrain 655 files; the rendering ledger). **Contradicts Direction.md lines 7-10** ("graphics come last") and pulls against the item-level and level holds. Read against r-sp37 and D-832 (skills are designed, not copied), it has no stated scope |
| 13 | r-24b7 | "Everything in Docs/Direction.md is George's ruling, and a change to any of it is his to approve" | P | WRONG | P3 and P4 trace to no ruling: they come from the pre-studio CLAUDE.md of 14-15 Oct. A rule about a page is Prose.md's job (1.2), not a game rule |
| 14 | r-k6ga | "There are no set builds … a character is whatever the player puts together" | G | VERIFIED | D-897. The SkillSweep "bare builds" (`SkillSweepBuildRow.cs:3`) are test characters, not set builds. **Contradicts Direction.md line 22's "builds"** |
| 15 | r-6hbg | "George is asked first before anything paid, … account or key, … Unity version or render pipeline" | S | UNCHECKED | D-285. Whether he was asked can't be seen from the repo. `Packages/manifest.json` holds `com.unity.ai.assistant 2.20.0-pre.2` (needs a Unity account) and `com.unity.pipeline 0.8.0-exp.1`. D-285's shipped-dependency terms (no GPL or AGPL, pinned version, recorded source) are now in no rule and no Docs page outside Docs/Studio research |
| 16 | r-9c7t | "Where a library or tool would do a job better, it is used or said so" | S | UNCHECKED | D-285. **Duplicate of r-zeyh** |
| 17 | r-fwh3 | "Development tools … installed freely …; one the project keeps using gets a line in Tools/README.md" | S | VERIFIED | `Tools/README.md` exists and lists imagegen, pob-oracle and poe2 |
| 18 | r-pudj | "A package that replaces code replaces it in the same change, and is shown in use" | S | UNCHECKED | D-285. Judged per change |
| 19 | r-8kvn | "Nothing that Path of Exile 2's sources could answer is invented" | S | UNCHECKED | Judged. **Duplicates r-tb79** |
| 20 | r-bjap | "Tags, formats, rules, numbers, code and methods may be copied from Path of Exile 2's files; its assets never are" | S | WRONG | Comes from D-532 and D-599. D-532 is listed as amended by D-592, D-593, D-595, D-597, D-599, D-614, D-619 and D-690. The rule leaves out D-595: PoE2's layout files (.dgr graphs, .arm rooms) "are never shipped, as files or rewritten", and transcribing one into our data still counts as shipping it. As worded, the rule allows what D-595 forbids. The Culverts tiles are our own, so the code is fine |
| 21 | r-dbs6 | "PoE2 is the default model for loot, damage maths, defences, encounters …; PoE1 only where a page says so" | S | UNCHECKED | Judged |
| 22 | r-mbzf | "Path of Building for PoE2's open source … tag v0.23.1, is the baseline for formulas" | S | VERIFIED | `Tools/pob-oracle/README.md` and `regenerate.py` pin v0.23.1 (D-108). Whether a newer tag matters for client 0.5.5.10 needs the web. **Duplicated by r-y8c3, r-mwp5 and r-4sdn step 3** |
| 23 | r-tb79 | "Where a detail is unclear, it follows PoE2, … George is asked only for what none of them holds" | S | UNCHECKED | **Duplicates r-4sdn (the order) and r-8kvn** |
| 24 | r-sp37 | "Our skills and gems are our own design. Copying is meant for the graphics side." | S | WRONG | Read alone, the second sentence contradicts r-bjap and D-832 itself ("copy … for data and rules (formulas, loot, encounters)"). Only the rule's Why narrows it. D-832's substance (take magnitudes, trade-offs, costs and timings, never core mechanics; PoE2's damage, cost and cooldown formulas still apply) went into no rule. It survives only in `Docs/Reference/PoE2DesignWork.md` and the old `.claude/skills/arpg-game-design` |
| 25 | r-26p6 | "Where the client and PoB disagree on data the client ships, the client wins … written beside PoB's in the maths page" | S | VERIFIED | D-804. `Docs/CombatMaths.md:13-17` has CLIENT rows at 0.5.5.10 and PathOfBuildingGoldenTests.ClientReadings. The rule drops D-804's "logged in the BalanceLog" |
| 26 | r-cvvn | "'The client doesn't hold it' is said only after the census row … and the executable's strings and loaders were searched" | S | VERIFIED | D-803. `Docs/Reference/PoE2/census.csv`, `kinds.csv` and `loaders.csv` exist. `build.json` records 1,642 census rows, 71 kinds and 804 loader names |
| 27 | r-efh5 | "A reading marked inferred or provisional, or measured by eye, is a lead … not an answer" | S | UNCHECKED | Judged. Such marks exist, e.g. `rendering/17-effects-in-the-frame.md:46` "INFERRED" |
| 28 | r-mwp5 | "The installed client is read for data …; for formulas … its code only where PoB is silent or looks wrong" | S | UNCHECKED | **Duplicates r-4sdn steps 2-3 and r-y8c3** |
| 29 | r-pwah | "An answer taken from PoE2's sources names the file and the build" | S | VERIFIED | Followed: `build.json` "build": "0.5.5.10", and CombatMaths.md:14 names the build |
| 30 | r-qbqw | "George's captures are a source only for what only a picture shows" | S | UNCHECKED | **Duplicates r-4sdn step 4** |
| 31 | r-2s5y | "A committed reading counts only when it names its file and build, … older build only while the census's --compare shows its file unchanged" | S | VERIFIED | `Tools/poe2/poe2_census.py:21` and `:1078` define `--compare` |
| 32 | r-kfp8 | "Where the client and PoB disagree on a unit or a convention … George decides" | S | UNCHECKED | D-804. No disagreement case was traced |
| 33 | r-rkqr | "George's old extract of build 0.5.5.8 is not a source …" | H and S | VERIFIED | D-805. `build.json` "extract": "… the record of 0.5.5.8 and no longer a source". Mostly history: it ends with the readings that are already committed |
| 34 | r-rq6s | "RePoE's PoE2 export is a cross-check only, never the answer" | S | WRONG | The code takes RePoE as the answer: `Core/Progression/ExperienceTables.cs:5,25` (monster experience from "the RePoE PoE2 export, fetched 26 Oct 2026") and `Editor/Content/CurrencyMigration.cs:12` (stack sizes and drop levels, "RePoE 0.5.5.5"). D-316 allowed this and isn't listed as replaced. The rule is right; the data has to be read again from the client |
| 35 | r-ukeh | "Where the client and PoB disagree on a formula, or on a constant PoB enters by hand, PoB's stands" | S | VERIFIED | D-804. CombatMaths.md:16, where the golden file "stays Path of Building's own output" |
| 36 | r-4sdn | "PoE2's sources are worked down in this order: … references, ledgers and census under Docs/Reference/PoE2/, and the research notes; … the client; … PoB v0.23.1; … captures; … community sources each skill's sources list; … George" | S (old-studio parts) | VERIFIED | D-803. The paths exist (the PoE2 references, `*-ledger.md`, `census.csv`). **Old-studio process:** "the research notes" means `Docs/Studio/research`, and "each skill's sources list" means `.claude/skills/arpg-*/references/sources.md`, the replaced studio's eight skills. **Holds r-tb79, r-mwp5, r-qbqw and r-y8c3 inside it** |
| 37 | r-y8c3 | "PoB for PoE2 v0.23.1 is read for formulas, how stats combine and the constants it enters by hand" | S | VERIFIED | v0.23.1 as in r-mbzf. Its own Why admits it was split out to fill a gap. **Duplicate of r-mbzf, r-mwp5 and r-4sdn** |
| 38 | r-4r6x | "A session never reads, prints or types passwords, API keys, tokens or licence files" | P | UNCHECKED | A rule for sessions, not the game. Belongs to the board or harness |
| 39 | r-7hfz | "A game George left running in the editor may be stopped, and his saves need no recovering" | P | UNCHECKED | Session permission. Belongs in a runbook or the board |
| 40 | r-yq66 | "A test that touches a character's save backs the save up first and restores it afterwards" | S | WRONG | The tests and Engineering.md do it differently. Play tests move saves to a temporary folder (`SaveFolder.Override`, `Tests/Performance.Tests/FlaskAreaChangeTests.cs:55-75`, asserting "the real characters were never touched"). `Docs/Engineering.md:300-301` says a test "never relies on cleaning up after itself", which rules out backup-and-restore |
| 41 | r-6jfn | "Effects are made of dense GPU particles rather than hand-placed pieces" | S | VERIFIED | Mostly true: `Spell_GlacialBloom.prefab` has 11 VisualEffect and 1 ParticleSystem; there are 4 VFX graphs in `Art/VFX/Graphs`. 9 other prefabs still carry CPU ParticleSystems (Projectile_Default, two fire props, six story-v1 boss prefabs). D-675 calls today's effects placeholders |
| 42 | r-mxwp | "Effects collide and are lit as PoE2's are: mostly against the ground plane and the walkability field, the depth buffer rarely, and most effect draws unlit" | S, client fact | VERIFIED | `Docs/Reference/PoE2/rendering/17-effects-in-the-frame.md` §17.7: the walkability collider is in 408 materials, the depth buffer in 37, and "the common collider is the ground plane". §17.8 (:382, :390-391): unlit is "the common case". By draw: 38,913 of 62,564 quads, 11,279 of 17,930 mesh particles, 20,041 of 28,708 GPU quad passes and 10,806 of 13,055 trails, about 59% overall. GPU mesh passes are the exception (21,453 of 51,143 unlit). `rendering-ledger.md` R-510 ("about half") is an older count that disagrees |
| 43 | r-n3wx | "A skill effect's content, its shapes, timing, colours and how it reads the skill's mechanic, is design" | S | UNCHECKED | D-832. Judged |
| 44 | r-ywvv | "Visuals run on the GPU and gameplay on the CPU" | S | VERIFIED | AsyncGPUReadback appears only in `Editor/Rendering/CubemapBake.cs` and `Presentation/World/ZoneFinish.cs`, never in Gameplay or Core. Its source D-059 is listed as replaced (widened) by D-690 |

**Rule counts:** 44 rules checked: VERIFIED 22, WRONG 6, UNCHECKED 16.

## 4. Problems found

1. **The page contradicts its own rules and later rulings on order.** Lines 7-10 put graphics and maps last. r-pkdq,
   D-257 ("graphics upgrades are off hold"), D-791 and D-832 order PoE2's graphics and map systems taken now, and most of the code since then
   is that work (Core/World about 745 files, against Combat 82 and Items 67). Only George can say which holds. As things stand, the page's first
   section describes October 2026.
2. **Two statements trace to no ruling** (P3's "Gameplay before graphics" and P4's "very low-poly placeholder art is fine").
   That makes r-24b7 untrue, and P4 contradicts D-003 and Assets.md's style rule.
3. **Holds the code doesn't follow.** The item-level-20 freeze (P19) is contradicted by the loot simulation at item levels 30-82 and
   by the cap tests. "Other maps retired" (P14) hides that 19 story-v1 areas, Act1.unity and the story-v1 boss prefabs are
   still the live test content (D-584).
4. **Line 10 against line 24 inside the page.** "don't dress, fix or optimise" vs "asset work on the Waterlogged Culverts … is allowed".
5. **Duplicates inside the page.** "No other new gem" (line 17) and "new gems, bar the ten" (line 22). "Lock in Act I first" restates the level hold.
   D-736 is split between line 12 and r-kq9w.
6. **"builds" in the level-20 hold** contradicts D-897 and r-k6ga.
7. **"(the melee rework)"** points at an order (D-817, amended by D-832) whose implementation PR was closed unmerged. The page doesn't say
   whether that order still stands.
8. **The rules: one catch-all area.** All 44 game rules are in the area "direction" (Rules/README.md lists no other). Under Prose.md
   1.2 and 1.3, direction (order and holds) and rules are different kinds of statement, yet the sources, assets, saves,
   secrets and effects rules all sit under "direction".
9. **Rule duplicates.** About 9 clusters: {r-zeyh, r-9c7t}; {r-2gvx, r-6hbg}; {r-qjyg, r-rk4p}; {r-cuga, r-pkdq};
   {r-8kvn, r-tb79, r-4sdn}; {r-mbzf, r-y8c3, r-mwp5, r-4sdn}; {r-qbqw, r-4sdn}; {r-8yk2, r-bjap}; {r-kq9w, Direction line 12}.
   The sources order alone is spread over about 9 rules that restate one another.
10. **Rules the code or another page contradicts.** r-rq6s (RePoE is the answer in ExperienceTables.cs and
    CurrencyMigration.cs); r-yq66 (tests isolate saves and don't back them up); r-nsdq (narrower than Assets.md §1); r-sp37 (vs r-bjap and D-832);
    r-bjap (leaves out D-595's layout-file limit).
11. **Not game rules.** r-4r6x and r-7hfz are session operations, and r-24b7 is a rule about a page. r-rkqr is mostly history.
    r-4sdn and r-y8c3 lean on the old studio's `Docs/Studio/research` and `.claude/skills/*/references/sources.md`.
12. **Rulings lost in the 9 Dec move.** These now live in no direction rule and no non-Studio Docs page:
    - D-285's shipped-dependency terms (no GPL or AGPL, pinned version, recorded source);
    - D-506's Elden Ring and Clair Obscur look references;
    - "Design decisions are George's: a mechanic, a number players will feel, a look";
    - D-595's layout-file limit.

    D-832's skills limits survive only in PoE2DesignWork.md and the old skills. D-690's "copy everything about PoE2's effects" survives only in
    Engineering.md:387.
13. **Could not check:** whether the other gems are playable and balanced (needs Unity); whether George was asked before the
    preview packages went in; image-model inputs; whether PoB v0.23.1 is still the right tag (needs the web).

## 5. Verdicts

**Docs/Direction.md: REWRITE.** Its purpose is right and needed: Prose.md 1.2 gives it a home, AGENTS.md sends every session to it, and 22
sessions read it. But 6 of its 21 statements are wrong against the code or later rulings, and its first section describes an order of work that
George's own later rulings and the code have left behind. What must change:
- Lines 7-10: George must restate the order of work against D-257, D-791, D-832 and r-pkdq, or retire r-pkdq. Drop
  "very low-poly placeholder art is fine", which no ruling holds.
- Line 10: exempt the Culverts, the proving ground and the test zones from "don't dress, fix or optimise", or delete the clause.
- Lines 19-20: say that Act I's other areas stay as grey placeholders (D-584) and that the test zones are kept (D-501), or have them retired in fact.
- Line 22: drop "builds" (D-897).
- Lines 22-24: either cut the loot simulation and cap tests to item level 20, or word the hold as George ruled it, with validity checks running to the cap.
- Line 18: say what the melee rework order is now, or drop the parenthesis.
- Say each hold once (the new-gem hold appears twice). Put all of D-736 in one home.

**The 44 direction rules:**
- **Keep as they are (11):** r-2gvx (or fold it into r-6hbg), r-8yk2, r-ca8z, r-rk4p, r-9dfb, r-kq9w, r-k6ga, r-fwh3, r-pudj,
  r-26p6, r-2s5y.
- **Keep, then fix the code (1):** r-rq6s. The rule is right; ExperienceTables.cs and CurrencyMigration.cs must be read again from the client.
- **Rewrite (5):** r-nsdq (match Assets.md §1 or point to it), r-bjap (add D-595's limit), r-sp37 (say copying covers graphics,
  data and rules, and that skills are designed, as D-832 does), r-yq66 (tests move saves to a temporary folder and never touch the real
  ones, as Engineering §8 and the tests do), r-mxwp (fine, but name the GPU-mesh exception or "about 59%").
- **Merge (16):**
  - r-9c7t into r-zeyh.
  - r-cuga into r-pkdq, once its scope against r-sp37 and the holds is settled.
  - r-qjyg into r-rk4p.
  - r-8kvn, r-tb79, r-mwp5, r-qbqw, r-y8c3 and r-mbzf into one sources-order rule (r-4sdn), with its old-studio steps ("research notes",
    "each skill's sources list") replaced by the board's own homes.
  - r-efh5, r-pwah, r-cvvn, r-kfp8, r-ukeh and r-dbs6 can stay as separate one-line rules but should move to a "PoE2 sources" area.
- **Retire or move out of the game rules (4):** r-24b7 (untrue, and a rule about a page belongs in Prose.md), r-4r6x and r-7hfz (session
  operations: board or harness), r-rkqr (history; build.json already records it).
- **The rest stay as standards, judged:** r-zeyh, r-9sxn, r-6hbg, r-6jfn, r-n3wx, r-ywvv. Split them out of "direction" into areas (assets, tools,
  PoE2 sources, effects, saves).
- **Restore:** have George confirm whether the rulings lost on 9 Dec (D-285's dependency terms, D-506, D-595, the "design decisions
  are George's" line) still stand. If they do, each becomes a rule.

**Totals:** page VERIFIED 13, WRONG 6, UNCHECKED 2. Rules VERIFIED 22, WRONG 6, UNCHECKED 16. Altogether VERIFIED 35, WRONG 12, UNCHECKED 18.
