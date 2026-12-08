# Sources

The outside sources this skill's rules draw on, a line each, and where our own notes on them are kept. In the
references a sentence says in plain words whose statement a thing is: GGG's or Blizzard's own (a talk, a post, a
developer's words), read from the PoE2 client (with its build), seen or measured in a shipped game or on a capture,
a working practitioner's method, or our own reasoning. Quotes are verbatim from the source named in the sentence; a
paraphrase is never in quotes. Two kinds of quote are weaker and are marked where they appear: machine-transcribed
ones (ExileCon 2026's first day has no captions; the GDC Vault talks were transcribed by machine and their numbers
checked against the slides), and statements known only through press coverage or a summarising read.

PoE2's formats, rules, numbers and methods may be copied; its assets never (`Docs/Reference/PoE2Sources.md`, "The
order and the copying rule").

## Where our notes on the sources are (game repository)

- `Docs/Studio/research/lighting/`: `A_ggg_lighting.md` (how GGG lights PoE2 and PoE1), `B_radiance_cascades.md`
  (radiance cascades and the alternatives in URP), `C_unity_urp_lighting.md` (the URP toolbox in Unity 6.6 and what
  6.7 adds), `D_lighting_craft.md` (Diablo IV, Diablo II: Resurrected, other top-down games, Riot's clarity rules; a
  checklist, a rubric and 13 measures), `E_game_today_and_role.md` (the game's lighting as it stood),
  `F_video_notes.md` (the video study), `G_capture_measurements.md` (the director's 23 PoE2 stills and the studied
  frames, measured), `H_poe2_area_settings.md` (PoE2's per-area lighting settings, read from its files),
  `VIDEOS.md` (the list of videos and captures), `frames/` and `data/`. Each note has its own numbered sources table
  with URLs and how each source was read.
- `Docs/Studio/research/technical-art/E_exilecon_2026_x6.md` (the study of "The Engine of Path of Exile", every
  slide as a frame), `F_poe2_gi_shaders.md` (PoE2's GI in the client's shaders, build 0.5.5.8),
  `G_poe2_renderer_shaders.md` and its group notes (the rest of the renderer's shaders: post chain, shadows and
  lights, low resolution and volumetrics, effects, surfaces, water).
- `Docs/Studio/research/environment-art/I_exilecon_2026_x3.md` (ExileCon 2026's Act 5 gameplay: four zones at the
  game camera, values per zone and layer; 42 stills in `frames/exilecon-2026/X3/`). Its quotes are
  machine-transcribed. Environment art's other research notes each have "Notes for the lighting skill".
- `Docs/Reference/PoE2/rendering.md` with its parts in `rendering/` and `tables/`: PoE2's rendering read whole from
  the installed client 0.5.5.10, executable included (units and axes, the frame, area settings and their keys,
  lights, shadows, GI, fog, post, water, ground, fades and effects). A unit is a centimetre.
- `Docs/Studio/tech/rendering_design.md` and its parts: our rendering rebuilt on PoE2's;
  `Docs/Studio/tech/rendering_differences.md`: where ours differs.
- `Docs/Reference/PoE2/zone-generation.md` and its parts, and `zone-generation-design.md`: PoE2's generator read
  from the client 0.5.5.10 and ours on it (the eight orientations, rooms' points and sectors, the environment
  areas, objects on rooms and tiles).

## Grinding Gear Games (Path of Exile 1 and 2)

- Alexander Sannikov, "The Engine of Path of Exile", ExileCon 2026: https://www.youtube.com/watch?v=8CEAhCzmXJM
- Alexander Sannikov, "Rendering Path of Exile 2", ExileCon 2023: https://www.youtube.com/watch?v=TrHHTQqmAaM
- Alexander Sannikov, "Evolving Path of Exile's Renderer", ExileCon 2019: https://www.youtube.com/watch?v=whyJzrVEgVc
- Erik Olofsson, "Building the World of Path of Exile 2", ExileCon 2019 (the Act 1 areas): https://www.youtube.com/watch?v=uPy74M9FNpY
- Rhys Abraham, "Procedural World Generation in Path of Exile", ExileCon 2019 (the environment-settings volumes): https://www.youtube.com/watch?v=EXnoHTqO7TE
- Jonathan Rogers, "The Trials of Game Engineering (feat. Grinding Gear Games)": https://www.youtube.com/watch?v=SPgZZ-jjvF0
- Mark Roberts, "The Bosses and Monsters of Path of Exile 2", ExileCon 2023 (a live demo of seven fights); "Two Decades of Path of Exile Boss Design", ExileCon 2026; "Boss Design in Path of Exile 2" (2024). Transcribed by machine; the telegraphs measured
- ExileCon 2026 Day 1: Act 5 gameplay, the keynote's gameplay and the gameplay demo: https://www.youtube.com/watch?v=8FKW2rKJyxA (no captions)
- Blake (lead environment artist) and Fabian (environment artist), interview on DarthMicrotransaction TV, 2025: https://www.youtube.com/watch?v=kGJLv6QvFPs
- Steven (lead level designer), interview on DarthMicrotransaction TV; the "Return of the Ancients" reveal; Matt Dymerski, "Storytelling in Path of Exile", ExileCon 2019
- "Global Illumination and Point Light Shadows Preview", GGG, Aug 2018 (PoE1), and its video: https://www.pathofexile.com/forum/view-thread/2198905
- "Grinding Gear Games is looking for a Game Lighting Artist", job post, Jun 2018: https://pathofexile.com/forum/view-thread/2164364
- "Path of Exile lighting overhaul", a contract lighting artist's portfolio post: https://polycount.com/discussion/210516/path-of-exile-lighting-overhaul
- PoE2 0.1.1 patch note preview, Jan 2025 (lighting, visibility and fog lines): https://www.pathofexile.com/forum/view-thread/3695606
- Alexander Sannikov's demo clips, 2017–2026 (screen-space GI, radiance cascades, holographic, sparse and polygonal cascades, three water clips), and his draft paper "Radiance Cascades: A Novel Approach to Calculating Global Illumination": https://github.com/Raikiri/RadianceCascadesPaper
- SimonDev, "Exploring a New Approach to Realistic Lighting: Radiance Cascades": https://youtu.be/3so7xdZHKxw
- ArtStation pages of GGG artists (Patrick Manson's PoE2 zones, Fabian Seager's Lioneye's Watch, Stan Brown's material sets), studied frame by frame
- Player reports and settings guides: PCGamesN's and GamesFuze's PoE2 settings guides; a player's forum thread on PoE2's darkness, Feb 2025; poe2db and poedb on light radius and darkness

## The PoE2 client and the director's captures

- **The installed PoE2 client, build 0.5.5.10**, read with the game repository's `Tools/poe2/poe2_client.py` and
  `Tools/poe2/poe2_dat.py`, and with lighting's own readers (`/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/read_env.py`, `read_lights.py`,
  `poe2_env_defaults.py`; to be moved into the game repo's Tools/). What was read:
  - **The area settings** (`metadata/environmentsettings/`: 870 `.env` files and their grading textures) and **the
    cube maps they name** (`art/2dart/cubemaps/`, `art/2dart/lookup/`), read into `H_poe2_area_settings.md`. Its
    tables T1 to T9 and T11 come out the same on the client as on the earlier extract; T10 was re-read, because the
    client holds all 365 cube maps where the extract held 135. The keys' meanings, types and defaults were first
    guessed from their names; they are now the client's own registration
    (`Docs/Reference/PoE2/rendering/tables/area-keys.csv`, 149 rows), and a reading by name in the note is a lead
    where the two differ. The textures (cube maps, grading lookups) are assets: never copied, traced, shipped or
    given to an image model.
  - **The data tables** (`data/balance/*.datc64`): `MonsterVarieties` gave the attack distances in
    `G_capture_measurements.md` §7, and `Characters` the classes' object files
    (`Docs/Studio/research/lighting/data/poe2_hero_heights.py`). Both tables differ in bytes between 0.5.5.8 and
    0.5.5.10; re-read from the client on 24 Nov 2026, the columns read give the same output.
  - **The client's shaders** (`shaders/`; the `renderer/*.ffx` files are UTF-16, so convert a copy before searching
    it), byte-identical between 0.5.5.8 and 0.5.5.10: `renderer/shadows.ffx` (`ShadowMap`, a mapped light's shadow;
    a point light's paraboloid map and the zero it returns behind the map; the blocker search and the seven taps);
    `renderer/nodes/utilitynodes.ffx` (`parabolic_projection`); `renderer/lighting.ffx` (the four mapped lights an
    object, `ComputeDynamicLighting`; the tiled point lights and their four shadow channels, `ApplyPointLights`; the
    point light's falloff and its "player light" parameters, `ComputePointLightParamsNew`, `GetPointCutoffRadius`,
    `PointCutoffFunc`: every point light's falloff, the props' and the player's); `screenspaceshadows.hlsl` (the
    screen-space pass: 64 lights a channel, two a pixel, the size under which a light casts none).
  - **The executable and the rest of the client**, read whole for `Docs/Reference/PoE2/rendering.md`: the area
    keys' registration and defaults, the objects' `Lights` blocks and the frame's gather, the shadow pick and the
    screen-space march, the cubes, the GI, the fog, the post chain and the water.
  - **The objects' lights:** every `Lights` block under `metadata/`, read with `read_lights.py`: 2,321 lights in
    2,100 files on the earlier extract, **2,329 in 2,107 on the client 0.5.5.10**. The objects this skill names (the
    bastille wall torch, the lanterns, the crypt's candles, Orb of Storms, Flame Wall, Solar Orb) are byte-identical
    in the client, and the torches, lanterns, lamps, sconces, braziers and candles are all point lights with no
    `casts_shadow` (152 lights in 150 files). **The lights in the skeletons** (`.ast`): `read_lights.py --ast` reads
    the client's skeletons only. On the client it decodes 1,248 lights in 1,065 skeletons against the 1,252 in 1,068
    their count bytes give (four lights in three skeletons are named so the decoder misses them, and it names those
    files). Flame Wall's and Mana Tempest's skeleton lights are the same as on the extract, the lightning spells'
    skeletons carry none, and one of Doryani's rigs, his orb
    (`art/particles/monster_particles/act3_four/doryani/mb/orb/rig.ast`), carries a light.
  - **The defaults** the client's executable gives an area file's keys, read by disassembly with
    `poe2_env_defaults.py` (needs capstone and pefile in a scratch environment).
  - A data table is written out with `poe2_client.py --out <folder>` and read with
    `Tools/poe2/poe2_dat.py --extract <that folder>`. Lighting's two readers take `--extract <folder>` only to
    reproduce a reading taken on a folder.
- **The earlier extract of build 0.5.5.8** (no longer kept as a source). A reading taken on it stands as a reading
  of that build only while its file is unchanged in the client; one counted over its `art/` folder, which is mostly
  not PoE2's, is a lead to read again. Where the client contradicts a rule, the rule is rewritten from the client,
  with the file named.
- **The director's PoE2 captures:** four "right darkness" stills (a candle-lit tomb interior, the Black Chambers,
  Clearfell at night, a day exterior), GI on and off sets of one view at three settings, the graphics options page,
  boss effects in the Black Chambers' arena, an 11 min 20 s recorded run through the Black Chambers, two clips of a
  fire wall and a lightning orb with GI off and on, and stills of monsters in the dark and inside the player's
  light. They are not in the repository; they are listed in `VIDEOS.md` part 3 and measured in
  `G_capture_measurements.md`, with study frames under `Docs/Studio/research/lighting/frames/`. His earlier PoE2
  screenshots are in `Docs/Studio/research/environment-art/screenshots/`.
- **Path of Building for PoE2** (v0.23.1) for formulas; RePoE's export as a cross-check only.

## Blizzard (Diablo II: Resurrected, Diablo III, Diablo IV)

- John Mueller, "The Pillars of Hell: Achieving the Artistic Vision of Diablo IV", GDC 2024: https://www.gdcvault.com/play/1034608/The-Pillars-of-Hell-Achieving
- Sam Gao, Justin Whitehead, Mahreen Fatima, "Diablo IV: The Art of Open World Sanctuary", GDC 2024: https://gdcvault.com/play/1034222/-Diablo-IV-The-Art
- Aaron Aikman, "H2O in H3LL: The Various Forms of Water in Diablo IV", GDC 2024: https://gdcvault.com/play/1034490/Technical-Artist-Summit-H2O-in
- "Resurrecting a Classic: Bringing Diablo II into the 3rd Dimension", GDC 2022: https://gdcvault.com/play/1028028/Resurrecting-a-Classic-Bringing-Diablo
- Kevin Todisco, "An Overview of the Diablo II: Resurrected Renderer", GDC 2022: https://gdcvault.com/play/1028027
- Christian Lichtner, "The Art of Diablo III", GDC 2012
- "Peeling Back the Varnish: The Graphics of Diablo IV", Blizzard, 2023: https://news.blizzard.com/en-us/article/23964183/peeling-back-the-varnish-the-graphics-of-diablo-iv
- Diablo IV Quarterly Update, March 2022, and four of its clips (Environmental Art, Flooded Depths, Forgotten Places, Wretched Caves): https://news.blizzard.com/en-us/article/23788294/diablo-iv-quarterly-updatemarch-2022
- TechRadar on those stills, "Diablo 4 looks gritty and dark – so dark you'll need to squint to see anything", Mar 2022
- Mike Marra, senior lighting artist on Diablo IV, four ArtStation pages (Scosglen, Wardrobe and Character Selection lighting among them): https://marranara.artstation.com/projects/Gedndz
- Inven Global's interview with Diablo II: Resurrected's leads, Sep 2021 (settings never change what a player can see); Game Developer's report of Drew McCrory's GDC 2022 talk
- The Diablo Wiki's record of the Diablo III art controversy

## Other games and craft writing

- Riot Games: "Clarity in League", 2021: https://www.leagueoflegends.com/en-us/news/dev/clarity-in-league/ ; the League of Legends VFX Style Guide, 2017; "VALORANT Shaders and Gameplay Clarity", 2020: https://www.riotgames.com/en/news/valorant-shaders-and-gameplay-clarity
- Jason Keyser (Riot) and Hadidjah Chamberlin (Blizzard), "Applying artistic principles to VFX design for games", GDC 2017: https://www.youtube.com/watch?v=-L2JvngkkWw
- Vivian Yen, "Let There Be Light: How We Do a Lighting Pass", Ratloop Games Canada, 2020: https://ratloopgamescanada.com/dev-blog/lighting
- Adam Alexander, "Working on Lighting for Video Games", 80.lv, 2018: https://80.lv/articles/working-on-lighting-for-video-games
- Drew Hartel, "15 tips for better lighting keys", Creative Bloq, 2019 (looking at a key cold)
- Salvador Sánchez, "Lighting Fundamentals" (a workshop by a lighting artist at Playground Games): https://www.youtube.com/watch?v=PhXLuYUYULU
- "So, You Want To Be A Lighting Artist In The Games Industry?", a Staffordshire University lecture: https://www.youtube.com/watch?v=MkWIHLL5pyQ
- Game accessibility guidelines (the visual guidelines): https://gameaccessibilityguidelines.com/full-list/
- Peter Angstadt, "How to reduce visual confusion in your game", Game Developer, 2015
- No Rest for the Wicked: Carmen Schneidereit, senior lighting artist, three ArtStation pages (https://carmenlights.artstation.com/projects/x34NKm); "Wicked Inside", Moon Studios' showcase, 2024 (https://www.youtube.com/watch?v=8CKdGPGglY8); 80.lv's interview with Moon Studios, 2026
- V Rising Dev Update #3: Art & Mood, Stunlock Studios, 2021: https://blog.stunlock.com/v-rising-dev-update-3-art-mood/
- "Behind the art of Hades", MCV/Develop, 2021
- A UE4 dungeon lighting showcase (one finished scene, no talk)

The two lighting artists' ArtStation pages (Schneidereit's and Marra's) were studied as page text, stills, fifteen
clips and three embedded videos. They are all rights reserved and marked NoAI: study material only, so nothing from
them goes in the game or to an image model.

## Unity

- Unity 6.6 URP 17.6: the manual and the package source (the game embeds and patches URP: `Tools/urp/README.md`).
  `toolbox.md` says which names were checked against URP 17.6
- "URP 3D sample deep dive: Lighting techniques", Maxime Grange, Unity, 2024 (its labels are Unity 2022 LTS's): https://www.youtube.com/watch?v=ec595aEk1AA
- The Tonemapping Volume Override reference for URP, Unity 6000.7 and 7000.0
- "Unity needs better tonemappers (especially for HDR)", a Unity Discussions thread, 2025–2026 (users, no Unity staff)
- Unity 6.7 (not released): beta documentation and one staff thread, https://discussions.unity.com/t/surface-cache-gi-preview/1720494

## Tools the craft uses

- The capture and profiling harness and `LightGather.WriteReport()` (technical art's `profiling.md`, `lights.md`)
- The scripts in the game repository at `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/` (to be moved into the game repo's Tools/), run with
  `python3 -I` (NumPy, Pillow and DaltonLens):
  - `measure.py`: the capture measurements M1–M13 and the bands check (`metrics.md`).
  - `glance.py`: M14, hard check LH2: packs thumbnails for fresh readers, scores what they found and holds the share
    against PoE2's own in `templates/glance_reference.json`.
  - `floor_control.py`: a monster's box against the same box moved onto ground beside it, for a view with no
    monster-free twin (`metrics.md` says what M5 can't do).
  - `previews.py`: greyscale, two-value, thumbnail and colour-vision views, a labelled grid, contact sheets.
  - `hdr_clip.py`: turns an HDR10 recording into the picture a player sees, averages a segment, and reads the light
    an effect adds by distance.
  - `camera_scale.py`: reads a figure's size and ground distances off a frame through the game camera, PoE2's, as a
    pinhole.
  - `read_env.py`: reads PoE2's area settings from the installed client; their numbers may be copied into a zone as
    content, their textures never; an unset key shows its registration default and a dead key is marked.
  - `read_lights.py`: every PoE2 object's lights in the installed client, from its `Lights` block or, with `--ast`,
    its skeleton; `--extract` reads a folder only to reproduce an old reading.
  - `poe2_env_defaults.py`: the defaults PoE2's client gives an area file's keys, by disassembly (capstone and
    pefile).
- The image generation skill, for colour keys and the target image

## Known gaps

- **Nothing public describes PoE2's fog, volumetrics or tonemapper.** The client shows how they work
  (`Docs/Reference/PoE2/rendering/11-fog-and-mist.md`, `12-post.md`); the area files and the footage show how areas
  use them.
- **How PoE2's GI is applied in a forward renderer is not published.** The shaders show it: every surface samples the
  GI's atlas itself in the forward pass (`Docs/Studio/research/technical-art/F_poe2_gi_shaders.md` §7.3).
- **The values PoE2's engine passes to its shaders** were in no shader file; they were read from the executable: the
  GI's probe spacing (16 px at 1080 lines at `screenspace_effects_resolution` 0), its slab (`thickness_angle`, 50
  units) and sky (`env_map_intensity`, from the area keys), bloom's cutoff (0) and weights, the shadow atlas
  (`shadow_type`: 4,096 on the defaults, 2,048 on Low, each map half of it). **PoE2's costs in milliseconds are in no
  file:** ours are measured on our frame (technical art's `budgets.md`).
- **No Rest for the Wicked's day-to-night change is unseen.** Its clock runs at about 90 real minutes a day and no
  clip on its lighting artist's pages is long enough to show it.
- **Unity 6.7** is not released; what the skill says about it is from beta documentation and one staff thread.
