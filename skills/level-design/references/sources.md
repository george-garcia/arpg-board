# Sources

The outside sources this skill's rules draw on, one line each. Quotes in the references are verbatim from the source
named in the sentence (video captions or the post); a paraphrase is never in quotes. Two kinds of quote are weaker and
are marked where they appear: machine-transcribed ones from ExileCon 2026's first day (which has no captions), and
developer statements known only through press or blog coverage ("reported").

The evidence notes behind the PoE2 readings and measurements are in the game repository under
`Docs/Studio/research/level-design/`. PoE2's formats, rules, numbers and methods may be copied; its assets never
(models, textures, sounds, animations, effects). Its literal files are never shipped: its graphs and rooms are
reference and test input, and our zones are authored fresh.

## Grinding Gear Games (Path of Exile 1 and 2)

- Steven, GGG's lead level designer, interview on DarthMicrotransaction TV, Aug 2025: https://www.youtube.com/watch?v=5vGRGGsac3Q
- Rhys Abraham, "Procedural World Generation in Path of Exile", ExileCon 2019: https://www.youtube.com/watch?v=EXnoHTqO7TE
- Mark Roberts, "Path of Exile 2: Streamlining the Campaign", May 2026: https://www.youtube.com/watch?v=miL0Ms-VwGI
- Jonathan Rogers, "Path of Exile 2: Major Endgame Changes", Sep 2025: https://www.youtube.com/watch?v=50ykp-2-_iw
- Mark Roberts, "Boss Design in Path of Exile 2", Gamescom 2024: https://www.youtube.com/watch?v=UehsEJCfuns
- PoE2 Pod with Jonathan Rogers and Talkative Tri, May 2025: https://www.youtube.com/watch?v=01eP5vTQMvI
- "Path of Exile 2: Endgame Content Reveal", Nov 2024: https://www.youtube.com/watch?v=ZpIbaTXJD4g
- "Path of Exile 2: Return of the Ancients Content Reveal", May 2026 (the streamlining segment): https://www.youtube.com/watch?v=vkCu3V81N74
- Jonathan Rogers, "The Trials of Game Engineering (feat. GGG)", 2021 (the editor segment): https://www.youtube.com/watch?v=SPgZZ-jjvF0
- Blake (head of environment art) and Fabian (environment artist), interview on DarthMicrotransaction TV, 2025: https://www.youtube.com/watch?v=kGJLv6QvFPs
- "Changes to Act 3 Areas in Path of Exile 2", 7 Apr 2025: https://www.pathofexile.com/forum/view-thread/3748698
- PoE2 0.2.0e patch notes, 10 Apr 2025: https://www.pathofexile.com/forum/view-thread/3754474
- "Addressing your Early Access Post-launch Feedback", 10 Dec 2024 (and the 0.1.0e notes): https://www.pathofexile.com/forum/view-thread/3611705
- PoE2 0.1.1 patch notes, Jan 2025: https://www.pathofexile.com/forum/view-thread/3695606
- "Major Endgame Changes in Patch 0.3.1", 25 Sep 2025: https://www.pathofexile.com/forum/view-thread/3860076
- PoE2 0.5.0 patch notes (a mirror, read in part), May 2026: https://kami-labs.fr/en/path-of-exile-2/poe2-patch-0-5-return-of-the-ancients-notes-complet/
- PoE2 patch notes 0.1.1c, 0.1.1f and 0.2.0 (checkpoints added and moved; the boss checkpoint), via mirrors
- Dan_GGG, "Procedural Level Generation Bug", 2017 (the inside-out failure): https://www.pathofexile.com/forum/view-thread/1998012
- "An Interview with our Level Design Department", 2016: https://pathofexile.com/forum/view-thread/1654235
- Blake, environment artist interview, 2017: https://pathofexile.com/forum/view-thread/1833323
- Joel_GGG on random areas, 2011: https://www.pathofexile.com/forum/view-thread/12136/page/2
- GGG level-designer job posts, 2021–2022 (e.g. https://www.pathofexile.com/forum/view-thread/3205417)
- A forum relay of notes on a Bilibili interview with Jonathan Rogers, Jul 2025 ("maps too sparse, not too big"); third-hand

## ExileCon 2026

- "Act 5 gameplay", Mark Roberts commentating, Day 1: https://www.youtube.com/watch?v=8FKW2rKJyxA (PoE2 1.0's Oriath Harbour, Slums of Theopolis, the Cisterns, the Plaza of Patrons). No captions; quotes machine-transcribed
- Alexander Sannikov, "The Engine of Path of Exile", Day 2: https://www.youtube.com/watch?v=8CEAhCzmXJM
- Mark Roberts, "Two Decades of Path of Exile Boss Design", Day 2 (same stream)
- The PoE2 Q&A with both game directors and the gameplay demo, Day 1. No captions; quotes machine-transcribed

## The PoE2 client, its data and tools

- **The installed PoE2 client, build 0.5.5.10**, read with the game repository's `Tools/poe2/poe2_client.py` and `Tools/poe2/poe2_dat.py`: its zone generator, its terrain files (graphs `.dgr` and `.tgr`, rooms `.arm`, room sets `.rs`, tileset configs `.tsi`, tiles `.tdt`, edge and ground types `.et` and `.gt`, fill files `.gft`, object files `.ao`), its `WorldAreas`, `Topologies`, `ClientStrings` and `GameConstants` tables, its camera and area settings. The committed readings are `Docs/Reference/PoE2/zone-generation.md` and `Docs/Reference/PoE2/rendering.md` with their parts
- **An earlier extract of build 0.5.5.8** (no longer kept): 588 campaign dungeon graphs, 77 terrain graphs, 7,072 campaign rooms and the tile, dressing and hull files. Counts in this skill that came from it stand as readings of 0.5.5.8
- **Path of Building for PoE2** (v0.23.1), the baseline for the game's formulas: https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2
- **Community parsers of PoE's terrain files**: poe_data_tools (adamthedash) and poeformats (annalithic)
- **poe2db**: topology strings for The Riverbank (G1_1) and Ogham Farmlands (G1_13_1)
- GGG's Steam page for PoE2 (party size: "co-op for up to six players")

## Recordings of PoE2 play

- Recorded PoE2 zone clears, patch 0.5.x (the Riverbank ×5, Ogham Farmlands ×2, Ogham Village ×1), studied frame by frame: the source of every "measured" and "recorded run" figure
- PoE2 screenshots of the Act 1 world map, the Grelwood's exit and four instances of the Red Vale (the evidence for T6)
- One PoE2 capture used to fix the camera's distance, look-at and zoom tilt (`camera.md`)

## Community guides and feedback

- Mobalytics / Lolcohol campaign layout guides, Acts 1–3, 2026
- Definitiv Guide and Campaign Codex research on the Farmlands' layouts
- PoE2 player feedback: forum threads on layouts, melee, minions and visual clarity (2024–25), the AOEAH layout tier list, the Filibuster blog
- GameSpot's Ogham Farmlands walkthrough, Dec 2024 (a first-timer's time)

## Blizzard (Diablo II–IV)

- "Diablo IV Open Beta Retrospective", Apr 2023: https://news.blizzard.com/en-us/article/23938289
- Diablo IV Season 2 / patch 1.2.0 dungeon changes (critical path, endcaps), Oct 2023; known through coverage
- Diablo IV Quarterly Update, Mar 2022 (environment art) and its clips: https://news.blizzard.com/en-us/article/23788294
- Mahreen Fatima, GDC 2024 level-art write-up: https://mahreenfatima.artstation.com/projects/wred8Y
- "Diablo IV, Inside the Game: The World of Sanctuary", Feb 2023: https://www.youtube.com/watch?v=qcQ-JcYMyZ0
- Diablo III randomisation (Bashiok's posts; the Rift patch 2.4.3 safe entrance), 2011–2016
- Erich Schaefer, Diablo II postmortem, 2000
- Diablo II wilderness rules (Maxroll's D2R map reading)
- PCGamesN reports quoting Blizzard on Diablo IV: the far camera option (2024) and raised monster density (2023)

## Other games and craft writing

- Leah Miller, "Rewarding Exploration with Collectibles and Gatherables", GDC 2019: https://www.youtube.com/watch?v=GlvGeiw3TDQ
- Torchlight II: level-design Q&A, world-building post, outdoor chunk docs (Runic, 2011)
- Last Epoch, "Level Design Changes, Coming in Convergence", 2023
- The Level Design Book (metrics, flow, wayfinding, encounter, pacing)
- Hades level design (Kotaku; a DigiPen interview)
- Grim Dawn dynamic level design (Crate)
- Diablo 1 and Enter the Gungeon generator analyses (Boris the Brave)
- RuneScape, "Highlighting & Canopy Cutout" dev blog, 2020

## Tools the craft uses

- The game's terrain runner (`Tools/terrain`), the Unity greybox (`Assets/Game/Editor/LevelDesign`), Blender for greybox renders (`tools.md`)
