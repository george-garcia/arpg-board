# Sources

The outside sources this skill's rules draw on, one line each. Quotes in the references are verbatim from the source
named in the sentence; a paraphrase is never in quotes. Quotes from ExileCon 2026's Act 5 gameplay section are
machine-transcribed (it has no captions) and are marked where they appear. A rule is attributed to GGG or Blizzard
only where a source says it; everything else is said to be measured, seen, or our own reasoning.

The evidence notes behind the PoE2 readings and measurements are in the game repository under
`Docs/Studio/research/environment-art/`: research tracks A–E (which list every source they read, with dates),
`F_video_notes.md` (the talks and interviews, with frames), `G_env_inventory.md` (the recorded zone clears),
`H_art_files.md` (PoE2's art files measured), `I_exilecon_2026_x3.md` (Act 5 at PoE2 1.0),
`K_poe2_dressing_files.md` (PoE2's dressing files and what the client does with their numbers) and
`L_poe2_corner_masks.md`.

**What may be taken from PoE2's files.** What a set of files measures may be copied into our rules, sheets and
validators as numbers and rules: triangle counts, texel densities, texture sizes, module and cell sizes, how many
variants a family has, how a material is layered and packed, naming and tags, file formats and methods. **No mesh,
texture, decal or material file of PoE2's is ever copied, traced, exported, kept, shipped or given to the image
model**, and nothing we model or paint is made from one. A copied number is in GGG's units (100 to a metre for art:
`metrics.md` §6) and is checked on our own camera like any other.

**Looking up a PoE2 number, rule or format.** Before measuring a still or estimating, work down the order of sources
in `Docs/Reference/PoE2Sources.md` and name the file and the build that answered, or say a step had nothing. The
census (`Docs/Reference/PoE2/README.md`) is the index of which folder and kind the client holds; its `--manifest`
lists every file, to check a path before reading it. `Tools/poe2/poe2_client.py --out` writes a client file out and
`Tools/poe2/poe2_dat.py` reads a table. A reading from the earlier extract stands as one of build 0.5.5.8 while the
census's `--compare` shows its file unchanged; an art file only once its path is checked against the client's index;
a count over the whole of `art/` is read again from the client.

## Grinding Gear Games (Path of Exile 1 and 2)

- Blake, environment artist, developer interview, Feb 2017: https://pathofexile.com/forum/view-thread/1833323
- "Grinding Gear Games is Hiring!" (job posts, including the materials artist), Nov 2021: https://www.pathofexile.com/forum/view-thread/3205417
- Blake (head of environment art) and Fabian (environment artist), interview on DarthMicrotransaction TV, 2025: https://www.youtube.com/watch?v=kGJLv6QvFPs
- Steven, lead map designer, interview on DarthMicrotransaction TV, Aug 2025: https://www.youtube.com/watch?v=5vGRGGsac3Q
- Erik Olofsson (creative director), "Building the World of Path of Exile (2)", ExileCon 2019: https://www.youtube.com/watch?v=uPy74M9FNpY
- Alexander Sannikov, "Rendering Path of Exile 2", ExileCon 2023: https://www.youtube.com/watch?v=TrHHTQqmAaM (its parallax cost, "basically again for free", is superseded by his 2026 talk)
- Alexander Sannikov, "Evolving Path of Exile's Renderer", ExileCon 2019: https://www.youtube.com/watch?v=whyJzrVEgVc
- Matt Dymerski (writer and narrative designer), "Storytelling in Path of Exile", ExileCon 2019: https://www.youtube.com/watch?v=BB_7p7Vm6V8
- "The Trials of Game Engineering (feat. GGG)", 2025: https://www.youtube.com/watch?v=SPgZZ-jjvF0
- Mark Roberts and others, "Path of Exile 2: Streamlining the Campaign", 2025: https://www.youtube.com/watch?v=miL0Ms-VwGI
- Rhys Abraham, "Procedural World Generation in Path of Exile", ExileCon 2019: https://youtu.be/EXnoHTqO7TE
- PoE2 0.1.1 patch notes (Shacknews copy), Dec 2024: https://www.shacknews.com/article/142775/path-of-exile-update-011-patch-notes
- "An Interview with our Level Design Department", Apr 2016: https://pathofexile.com/forum/view-thread/1654235
- "Path of Exile 2: Return of the Ancients" content reveal, 2025: https://www.youtube.com/watch?v=vkCu3V81N74
- "Visual Clarity", PoE2 Early Access player feedback thread, Dec 2024: https://www.pathofexile.com/forum/view-thread/3598854

## GGG artists' own pages

- Patrick Manson (environment artist), "Path of Exile 2 | Ogham Farmlands", 2024–25 (10 images): https://www.artstation.com/artwork/kQ589n
- Patrick Manson, "The Grelwood", 2024: https://www.artstation.com/artwork/y4k8XQ
- Patrick Manson, "The Red Vale", 2025: https://www.artstation.com/artwork/98mWXO
- Patrick Manson, "The Ogham Manor Arena", 2025: https://www.artstation.com/artwork/5WYB48
- Patrick Manson, "Canopy Hideout", 2025: https://www.artstation.com/artwork/3EWg0B
- Patrick Manson (and Nick O'Brien, per the portfolio listing), "Pantheon of the Forsaken Gods", 2024: https://www.artstation.com/artwork/9EqV0y (the saved page lacks the listing's "blood pools" text)
- Fabian Seager (environment artist), "Path of Exile: Lioneye's Watch", 2020: https://www.artstation.com/artwork/xJJRyY
- Chander Lieve (concept artist), "Path of Exile 2 – Ezomytes", Nov 2019: https://www.artstation.com/artwork/8l0lBm
- Chander Lieve, "Path of Exile 2 – Manor & Crypt", Nov 2019: https://www.artstation.com/artwork/Ka0aRB
- Andrey Kurnoskin (concept artist), "Path of Exile 2 – Act 1 Assets", Nov 2019: https://www.artstation.com/artwork/W2odz2
- Stan Brown (senior material artist), PoE2 materials for Act 2 areas 1–8, and PoE Heist, Scourge, Siege of the Atlas and Maven Arena materials, 2019–22 (11 pages): https://www.artstation.com/stanbrown (area 1: https://www.artstation.com/artwork/3qkzJv; Maven: https://www.artstation.com/artwork/xJr6b4)

## ExileCon 2026

- "Path of Exile 2 Gameplay: Act 5", Mark Roberts (game director) commentating, 6 Nov 2026: https://www.youtube.com/watch?v=8FKW2rKJyxA, 5:30:24–6:30:24 (Oriath Harbour, the Slums of Theopolis, the Cisterns and the Plaza of Patrons at PoE2 1.0; 42 frames studied, values measured from them; no captions, quotes machine-transcribed)
- Alexander Sannikov (lead engine programmer), "The Engine of Path of Exile", 7 Nov 2026: https://www.youtube.com/watch?v=8CEAhCzmXJM, 3:43:30–4:43:30 (165 frames; transcript checked against the captions; notes in `Docs/Studio/research/technical-art/E_exilecon_2026_x6.md`)

## Blizzard (Diablo III and IV)

- Mahreen Fatima (senior environment artist II), "GDC 2024: Diablo IV – The Art of Open World Sanctuary, Level Art", Mar 2024 (23 slides): https://mahreenfatima.artstation.com/projects/wred8Y
- Sam Gao (senior environment artist), "Diablo 4 art of Open World: Assets and Style", GDC 2024 (35 slides; its 3 embedded clips not seen): https://fallbrumby.artstation.com/projects/1NQRL2
- Diablo IV Quarterly Update, Mar 2022 (Shely, Ryder, Fletcher, Hutchings, McDaid, Head): https://news.blizzard.com/en-us/article/23788294/diablo-iv-quarterly-updatemarch-2022
- "Peeling Back the Varnish: The Graphics of Diablo IV", 2023: https://news.blizzard.com/en-us/article/23964183/peeling-back-the-varnish-the-graphics-of-diablo-iv
- Diablo IV Quarterly Update video clips (Environmental Art, Flooded Depths, Forgotten Places, Wretched Caves), 2022: https://www.youtube.com/watch?v=9fJBEl96lic (and hpE9xWeE_Zw, FGIxl3P-hn8, G2OGDyIlscQ)
- "Diablo IV: Inside the Game – The World of Sanctuary" (Pink, Shely, McMurry, Mueller), 2023: https://www.youtube.com/watch?v=qcQ-JcYMyZ0
- Aaron Aikman, "H2O in H3LL: The Various Forms of Water in Diablo IV", GDC 2024: https://gdcvault.com/play/1034490/Technical-Artist-Summit-H2O-in (the abstract only)
- John Mueller (senior art director), "The Pillars of Hell: Achieving the Artistic Vision of Diablo IV", GDC 2024 (GDC Vault 1034608; its value sheet is used in `readability.md`; notes in `Docs/Studio/research/lighting/F_video_notes.md`)
- Christian Lichtner on the art of Diablo III, write-ups by Game Developer and 80.lv, 2012 and 2015: https://gamedeveloper.com/design/gdc-2012-diablo-iii-s-art-director-shows-off-design-process (the talk itself was not seen)
- Diablo III lore and art panel, Engadget write-up, 2008: https://www.engadget.com/2008-06-30-wwi08-lore-and-art-in-diablo-3.html

## Other studios and craft writing

- Obsidian, "Pillars of Eternity II Update 30: From Blockout to Completion", 2017: https://eternity.obsidian.net/eternity/news/pillars-of-eternity-ii-deadfire-update-30---from-blockout-to-completion-the-environments-of-pillars-ii
- Paul Fish (inXile), "How Isometric Environments Are Made?", 80.lv, 2017: https://80.lv/articles/how-isometric-environments-are-made/
- Sébastien Lagarde, "Game environments – Part C: making wet environments" (Remember Me), via fxguide, 2013: https://www.fxguide.com/?p=43362
- Andrey Mishkinis, "Advanced Terrain Texture Splatting", GameDev.net, 2013: https://www.gamedev.net/tutorials/programming/graphics/advanced-terrain-texture-splatting-r3287
- "Why do things look darker when wet?", Polycount thread, 2015: https://polycount.com/discussion/154210
- Morten Olsen (Insomniac), "The Ultimate Trim: Texturing Techniques of Sunset Overdrive", GDC 2015: https://gdcvault.com/play/1022323/The-Ultimate-Trim-Texturing-Techniques (the abstract only)

## Unity

- URP decals (Decal Renderer Feature and Decal Projector), Unity 6 docs: https://docs.unity.com/en-us/engine/6000.3/manual/visual-effects/decals/renderer-feature-decal/decal.md
- SRP Batcher, static batching and the GPU Resident Drawer, Unity 6 docs: https://docs.unity3d.com/Manual/SRPBatcher.html

## The PoE2 client, its files and our readings of them

- **The installed PoE2 client, build 0.5.5.10**, read with `Tools/poe2/poe2_client.py` and `Tools/poe2/poe2_dat.py`. Its zone generation, read whole (the tile grid and keys, the passes that place rooms' objects, object sets, random doodads, decals and critters, the walk grid and hulls): `Docs/Reference/PoE2/zone-generation.md` with its parts, and `zone-generation-design.md`. Its rendering: `Docs/Reference/PoE2/rendering.md` with its parts.
- **An earlier extract of build 0.5.5.8, Act 1 sets** (no longer kept), measured in `H_art_files.md`. Checked against the client's index at build 0.5.5.10 (`H_art_files.md` §11): of the 162 tile templates measured, 120 are in it and 89 the same size, the crypt's 34 and the mausoleum's 37 of 40 among them; none of the Grim Tangle's 22 or the waypoints' 8; 114 of the 208 woods doodads; no `.tgm` or `.fmt` the two share is the same size, and the client's sets are several times larger (2,263 tile templates and 1,365 doodad meshes under `woods/`). Every PoE2 art path this skill names is in the index. The sets and the whole-folder counts were re-measured from the client: its numbers stand beside the extract's, and the rules built on them (`metrics.md` §2–§5, K1, K12) still hold.
- **PoE2's dressing files across the campaign** (ground layers and scatter, random doodads, decals, rooms, fills, tile doodads, hulls, mounds), measured from the extract and the installed client: `Docs/Studio/research/environment-art/K_poe2_dressing_files.md`, with `K_scripts/` and `K_data/`. Hulls were read again with every key by `poe2_hulls.py` (`kit.md` K20). Scatter beside an authored piece was captured in a recorded Ogham Farmlands clip (K §2.14); random doodads beside one in two Red Vale stills and a 0.4.0 walkthrough (K §2.15).
- **What PoE2's client does with the dressing files' numbers** (units, spacing, turns, scatter at a blend, fixed heights), read from the installed client by disassembly: `K_poe2_dressing_files.md` §2.11 and Table 10, checked by `K_scripts/client_dressing.py`.
- **PoE2's mirrored rooms and pieces** (each placement's flip flag, the hand-mirrored rooms that invert it, `flip_lock` and `IsFlipped()`): `Docs/Studio/research/level-design/K_poe2_mirrored_pieces.md`. The flag and the lock were seen in the files; that a room's `F` inverts its pieces' flags is our reasoning.

## Recordings, screenshots and our own measurements

- Recorded PoE2 zone clears at 1440p, Oct 2026: The Riverbank (5 runs), Ogham Farmlands (2), Ogham Village (1), and later clips; measured in `G_env_inventory.md`. The level-design measurements of the same clears: `Docs/Studio/research/level-design/G_zone_measurements.md`.
- The director's 32 PoE2 screenshots and his notes on them (his art direction): `Docs/Studio/research/environment-art/screenshots/`.
- The game's camera, read from the code (`Assets/Game/Presentation/Camera/IsometricCamera.cs`) and worked through by the camera worksheet script (`metrics.md` §1).
- The min spec, budgets and bundles: technical art's research, `Docs/Studio/research/technical-art/D_performance_budgets.md`, and the technical-art skill's `budgets.md`.
- The modelling method (agents and geometry benchmarks, form sources, the conform step, tools and terms): `Docs/Studio/research/studio/F_modelling_methods/HANDOFF.md`, with `report.md` and `notes/` beside it.
- The method test: one culvert tile built with generators, scans and image-to-3D and judged blind against the old way: `Docs/Act 1 scenes/waterlogged culverts/20_env_test/method_test/README.md`, with its `numbers/`, `judge/` and `scripts/`.

## Tools the craft uses

- The Megascans index: `Tools/assets/megascans.py`, `Tools/assets/fab_console.js` (`Tools/README.md`; `kit.md` K17).
- The asset workbench, on which the director made and passed single assets (a card per asset, from prompt to passed concept, then views, mesh, conform and his second look). The tool is not in the game repository now; `kit.md` K18 says how a passed piece is taken on.
- The terrain runner (`Tools/terrain`), Blender, MeshLab and xatlas for the conform step, Meshy and Hunyuan3D for image-to-3D (`form-sources.md`).

## Not seen, and why

Christian Lichtner's GDC 2012 talk (GDC Vault down); Justin Whitehead's Diablo IV materials section and Fatima's
"Quality and Prioritization" slides (only in the Vault); Sam Gao's three embedded clips (the saved page holds error
pages; they need a live browser); "Embracing Art Performance on Diablo IV" (Vault). Worth retrying when the Vault is
back (`Docs/Studio/research/environment-art/VIDEOS.md`).
