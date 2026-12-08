# Skill report: environment-art

Old skill: `/tmp/claude-1000/s/031595021090/scratchpad/old-skills/.claude/skills/arpg-environment-art/`
New skill: `/home/george/dev/arpg-board/skills/environment-art/`

The prose gate (`python3 /home/george/dev/arpg-board/checks/prose_gate.py`) passes with nothing reported for this
skill. Every rule defined in the old skill is defined in the new one (H1–H4, Z1–Z7, L1–L10, M1–M19, K1–K22, FS1–FS9,
S1–S13, D1–D10, E1–E7, C1–C11, F1–F10, W1–W7, V1–V10, P1–P7, A1–A11), every "Check:" line is carried over (the counts
match file by file), and a number-by-number comparison of each old file against its new one leaves only citation
locators (slide numbers, attribution dates, section numbers of deleted documents) and, in `rules-evidence.md`, two
rule restatements now left to `Docs/ArtStandards.md` (EA8, EA14). Most new references are a little longer than the
old ones, because a short tag became a named person, talk or file in the sentence.

How it was done: the six longest or most self-contained groups of references were rewritten in parallel by six
editors working from one shared brief and set of conventions (`kit.md`; `dressing.md`; `materials-ground.md`;
`form-sources.md` and `foliage-water.md`; `readability.md`, `metrics.md` and `performance.md`; `lookdev.md` and
`reference-zones.md`). `SKILL.md`, `key-rules.md`, `boundaries.md`, `workflow.md`, `review.md`, `rules-evidence.md`,
`sources.md`, `tools.md` and the templates were written by the lead, who then checked every file for lost rules,
lost numbers, leftover process wording, pointers to files that don't exist and cross-references that don't resolve.

## 1. What became of each old file

| Old file | Bytes | Became | Bytes |
|---|---|---|---|
| `SKILL.md` | 32,301 | `SKILL.md` (scope, principles, approach, judging, reference table; 149 lines) | 12,375 |
| | | + `references/key-rules.md`: the "rules everyone forgets" list, every line kept | 8,467 |
| | | + `references/boundaries.md`: whose decision is whose, H1–H4, the meeting points with lighting (old §9) and technical art (old §8), which rule wins and the director's calls (old §7) | 10,346 |
| | | + `references/tools.md`: the scripts paragraph, one row per script | 4,713 |
| | | + its inputs (old §2), order of work (old §4) and deliverables (old §5) went into `references/workflow.md` | |
| `references/process.md` | 12,638 | `references/workflow.md` (the pipelines copied, inputs, stages 0–4, what the finished work consists of, pieces the director passed, form sources by stage, scope) | 19,209 |
| `references/rulebook-decisions.md` | 38,898 | `references/rules-evidence.md` (each EA rule's skill rules and evidence; every earlier rule's fate; the dropped list; settled questions; the ruling on bright sources; EA17, EA6, EA29; the rules that follow the rendering design). Its lighting-split table went to `boundaries.md` §2; its table of technical requests became `boundaries.md` §3's table of technical art's systems | 26,957 |
| `references/kit.md` | 55,243 | `references/kit.md` (K19 and K20 given their own heading, "Footprints and hulls") | 58,386 |
| `references/dressing.md` | 52,112 | `references/dressing.md` (an opening block naming the evidence bases once; an index table of C1–C11) | 57,937 |
| `references/materials-ground.md` | 40,083 | `references/materials-ground.md` | 45,567 |
| `references/form-sources.md` | 27,301 | `references/form-sources.md` (FS8 retitled "Working rules for making form") | 29,229 |
| `references/foliage-water.md` | 16,708 | `references/foliage-water.md` | 18,420 |
| `references/readability.md` | 14,829 | `references/readability.md` (V4 split into the ruling, the ladder's steps, what a material may glow, the check) | 16,461 |
| `references/metrics.md` | 13,601 | `references/metrics.md` | 15,503 |
| `references/performance.md` | 6,782 | `references/performance.md` | 8,338 |
| `references/lookdev.md` | 11,723 | `references/lookdev.md` | 13,947 |
| `references/reference-zones.md` | 10,766 | `references/reference-zones.md` | 11,701 |
| `references/review.md` | 9,605 | `references/review.md` | 10,176 |
| `references/sources.md` | 20,825 | `references/sources.md` (one line a source, grouped; the numbered table, access column and tag legend dropped; what may be taken from PoE2's files and how to look a PoE2 number up kept) | 14,295 |
| `templates/art_bible.md` | 4,882 | `templates/art_bible.md` (§14 gained a table for what the look needs from technical art) | 5,080 |
| `templates/kit.md` | 3,987 | `templates/kit.md` | 3,984 |
| `templates/kit_breakdown_sheet.md` | 1,327 | `templates/kit_breakdown_sheet.md` (a column for each part's form source, FS1) | 1,411 |
| `templates/material_set_board.md` | 1,727 | `templates/material_set_board.md` | 1,882 |
| `templates/review_checklist.md` | 2,393 | `templates/review_checklist.md` (A11 added to the list; it was in `review.md` but not the checklist) | 2,569 |
| `scripts/` (23 files) | 268,148 | Not copied. Referred to at `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/`, first mention in each file marked "(to be moved into the game repo's Tools/)" (§3) | — |

## 2. Belongs in a game page

Facts kept in the skill because no game page holds them, with the page each should move to.

**Game pages that point at the old skill and will break when it is deleted**
- `Docs/ArtStandards.md` line 6 and line 57 point at `.claude/skills/arpg-environment-art/` for each EA rule's full text and at its `references/rulebook-decisions.md` for the evidence. The full text is now this skill's references and the evidence is `references/rules-evidence.md`.
- `Docs/Assets.md` line 114 (§2a) points at `.claude/skills/arpg-environment-art/references/form-sources.md` FS4–FS6.
- `Tools/README.md` (lines 65–84) and `Docs/Assets.md` §2a still describe `Tools/studio/workbench.py`, which is not in the repository.

**From the lead's files**
- The earlier art rules and what the evidence did to each (`rules-evidence.md` §2–§3): the evidence page behind `Docs/ArtStandards.md` §2, if the director wants it beside the rules.
- The director's ruling on bright sources (`rules-evidence.md` §5): `Docs/ArtStandards.md` §2 EA3, whose third clause still reads "nothing environmental brighter than the characters' brightest".
- What each script does (`tools.md`): `Tools/README.md`, when the scripts move.
- The folder a passed workbench piece holds, its stages and family rules (`workflow.md` §5, `kit.md` K18): `Tools/README.md`.

**From the references**
- K20's PoE2 hull statistics (485 of 1,432 tall builds with a projectile hull, the by-height and by-kind counts, hull-to-box ratios, shares by name and by layer): Docs/Studio/research/environment-art/K_poe2_dressing_files.md or Docs/Reference/PoE2/zone-generation/08-objects.md.
- K15's reading that all 150 PoE2 lamps are shadowless point lights (152 lights in 150 files at 0.5.5.10): Docs/Reference/PoE2/rendering/08-lights.md.
- K17's Megascans facts (22,619 listings, 393 GB at 2K, 20 UE-only listings left out, the mid/high/raw tier rule): Docs/Assets.md §1a or Tools/README.md.
- K18's workbench folder layout, stages and family rules: Tools/README.md, which still describes the missing Tools/studio/workbench.py.
- K5's provisional low-wall tile-list lines, and K21's piece catalog behaviour and the culverts' six greybox pieces: Docs/Reference/PoE2/zone-generation-design.md §3.3–§3.4.
- K22's note that the culverts' occluder materials stay until the low walls stand: the culverts' art bible.
- C1–C11, PoE2's dressing numbers accepted as rules, with their C-number assignments: Docs/ArtStandards.md §2 (EA17 names only that debris repeats as PoE2's does); the readings are in K_poe2_dressing_files.md Table 10.
- The class table (prop 3–5, story 2–4, hero 1, scatter 3–15, mound 3–7, decal at least 1): Docs/ArtStandards.md §2 or Docs/Content.md.
- The families.json keys (zone_kind, "footprint": true, class): Docs/Reference/PoE2/zone-generation-design.md §3.2, which lists the folder but not this file's keys.
- The scatter and random-layer rulings (scatter keeps off a piece's walk hull only; random doodads keep off as the client does; mixing AOSets copied with no limit; scatter and random layers the same on both display bundles): Docs/Reference/PoE2/zone-generation-differences.md or ArtStandards §2.
- The silt-drift ruling (the culverts' drifts use the parallax contact fade plus the wetness multiplier): the culverts zone's own documents.
- PoE2's ground variant counts from the 0.5.5.8 extract (two to six variants, most often three; weights 30 40 30 / 40 35 25; two-variant 40 60; 1,680 ground types; the Keth and penitentiary examples), and where PoE2 puts deposits (Seepage's list; the Apex of Filth's trims at 25 each, increment 32): Docs/Reference/PoE2/rendering/14-ground-and-grass.md §14.8.
- Stan Brown's material-set readings (5–8 base materials per area, 52 across 8, hue within about 15°, swatch luma 40–140 against game frames 17–34 and 46–80) and the Lioneye's Watch pairs: a page under Docs/Studio/research/environment-art/.
- Our own measurements on the culverts (worn-grass threshold 0.5 → 76% against 22%, 0.8 → bare road; grit p50 0.42 under brick 0.84; the wet look's p50 fell 2.5–4.9 levels, split held at 2.09; 15 recipes): the culverts' own zone pages.
- The decal texture standard (BC7, 512² cells, matched to the ground's value range) and the 0–1 clamped parameter rule: Docs/ArtStandards.md §2 (EA20 and EA12 are one-liners).
- Whose the ground_scale values are (the area file is lighting's, these values environment art's): held only in rendering_design/07-ground-grass-decals.md §7.6; could go in Docs/ArtStandards.md.
- Method test results per form source (FS1 table), the conform measurements (FS6 tables) and the junction bend-room finding of 1.5 m: Docs/Studio/tech/ or a research note beside the method test's README.
- Megascans library holdings on 17 Nov 2026 (five medieval barrels, about eight crates ...; FS9 step 1): Docs/Assets.md §1a.
- Tool terms and install pins (Meshy 20 credits and 36.5-40 s a piece; Hunyuan3D-2mv 160 s, 5.7 GB, pinned package versions; pymeshlab GPL-3.0 and xatlas 0.0.11 installed outside the repository): Docs/Assets.md §1a or Tools/README.md.
- The Act 1 foliage library (F1): no page exists; it needs one under Docs/Act 1 scenes/.
- The culverts' water choices (Red Vale flow keys 0.15 and 0.30; the sump M_WC_Sump.amat Legacy_Water, gutters M_WC_Gutter.amat FlowingWater): the culverts' zone documents.
- PoE2 campaign flow-key readings (0.15 stillest water, 0.4 rivers, 1.5 and up for towns and ports, by area id; only two of 870 files set water_wind_intensity): Docs/Reference/PoE2/rendering/13-water.md.
- PoE2 foliage observations (tufts ≤ 0.8 m at walk sides, nothing between 1 m tufts and trees): Docs/Reference/PoE2/.
- The min spec (GTX 1060, Low bundle, 1080p output, 60 fps, Forward+ with the SRP Batcher and GPU Resident Drawer): no top-level game page states it. Target: Docs/Engineering.md §5.
- The camera worksheet's derived figures (px/m per screen row, screen area by facing, floor hidden per metre of wall, the one-screen footprint): Docs/ArtStandards.md §2 or a camera page.
- The class budget table and texel-density proposals (metrics.md §3, §5): Docs/ArtStandards.md §2 EA14 only gives examples.
- The environment-content bundle table (performance.md): Docs/ArtStandards.md §2 EA15.
- V2's gap figures (Riverbank 79/64, Village 70/63, screenshots 26/20): G_env_inventory.md.
- V4's statements on what a source's body and material may read (candles, lamps, points of interest): Docs/ArtStandards.md §3 LT18 holds the ladder but not these.
- "100 PoE units = 1 m for art": Docs/Reference/PoE2Sources.md (units).
- Z7's dread-curve values (play-area p50: Cisterns 14, Slums 21, Harbour 23, Plaza 32) are in Docs/Studio/research/environment-art/I_exilecon_2026_x3.md §5 and restated in both lookdev.md and readability.md.
- Z5's nine story questions are method and stay; if wanted as a game rule the place is Docs/ArtStandards.md §2 EA2.

## 3. Scripts

All are in the game repository at `/home/george/dev/ARPG/.claude/skills/arpg-environment-art/scripts/` and none was
copied. Their own comments still carry decision ids, task ids and pointers to deleted documents, to be cleaned when
they move.

| Script | Purpose | Still needed |
|---|---|---|
| `camera_worksheet.py` | Prints the camera worksheet: what the play camera shows of the ground, each face direction and small detail, at the min-spec and output resolutions | Yes. It still assumes the 810p min-spec image (§4) |
| `value_band.py` | Luma percentiles of marked regions in captures; fails V2's 10% split and V4 | Yes |
| `game_camera_preview.py` (Blender) | A piece at the game camera beside the 1.8 m figure, two-value game and plan silhouettes, at each rotation | Yes |
| `silhouette_diff.py` | Compares two such previews: overlap, changed pixels | Yes |
| `material_board.py` (Blender) | The material set board | Yes. Its docstring still names the earlier texture packing |
| `corner_masks.py` | Draws and checks the zone's corner mask atlas in PoE2's layout | Yes |
| `variant_masks.py` | The mask atlas of an earlier variant floor that no floor reads now | Only for the noise and PNG helpers `corner_masks.py` imports from it |
| `dress_seed.py` | Checks a zone's dressing files and each generated seed's dump; reports each layer per screen beside PoE2's numbers | Yes |
| `poe2_hulls.py` | Reads PoE2's walk and projectile hulls on its dressing builds: the evidence for K20 | Only to re-measure K20's tables |
| `clip_checks.py` | A walking clip's frames: one-frame glints, wet beside a dry twin, aligned strips (W6) | Yes, for testing a feature against its clip test. Reads the frames `Tools/perf/make_clips.ps1` leaves (a Windows script) |
| `floor_checks.py` | A walking clip's frames put back onto the floor: holes, the walk laid flat, what the route's wear changed (M6) | Only while a splat floor exists; the per-corner floor has no route mask |
| `kit/parts.py` | The generator library's parts API and thresholds | Yes |
| `kit/culvert.py` | The culvert family's generator and its `problems` check | Yes |
| `kit/conform_step.py` (Blender) | The conform step for any form source | Yes |
| `kit/conform_checks.py` | The conform step's numbers and the sliver repair, in pure Python | Yes |
| `kit/tests/test_conform_checks.py`, `kit/tests/test_culvert.py` | Tests of the two above | Yes, with them |
| `tests/test_corner_masks.py`, `test_dress_seed.py`, `test_poe2_hulls.py`, `test_silhouette_diff.py`, `test_value_band.py`, `test_variant_masks.py` | Tests of the scripts named | Yes, with them |

## 4. Could not resolve, and contradictions

No citation was left whose rule could not be determined. These are the contradictions and stale statements found;
each says what the new skill does about it.

**Between the skill and a game page (the director's to settle)**
- `Docs/ArtStandards.md` §2 EA3's third clause ("nothing environmental brighter than the characters' brightest") against `readability.md` V4 and `Docs/ArtStandards.md` §3 LT18 (points of interest may read above the characters; a small source's own body may; a mass of candles' foot may go over). The skill follows V4 and LT18 (old `rulebook-decisions.md` §6, lines 214–230).
- `Docs/ArtStandards.md` §2 EA22 still says "no foliage shadows on Low"; old `foliage-water.md` line 62 (F10's title) said the same while its body, old `performance.md` P4 and its line 81 say scatter and foliage shadows are the same on both bundles. The skill follows the body.
- `Docs/ArtStandards.md` §2 EA8 still says "runs are 2.5, 5, 7.5 or 15 m; one mesh per cell"; K1 and ArtStandards §1 make the 3 x 3 tile the standard piece.
- `Docs/ArtStandards.md` §2 EA9 says broken states on "at most 25% of placements"; K3 says 25% of a set's weight (old `kit.md` line 33).
- `Docs/ArtStandards.md` §2 EA15 and EA28 still speak of "the gate" and "G2".
- **Min-spec render size.** Old `metrics.md` line 16, `performance.md` line 7 and `rulebook-decisions.md` line 169 set the min spec at 0.75 render scale with FSR1 (an 810p image). The technical-art skill's `quality-tiers.md` §1 now gives Low FSR at 1 / 1.7. Every "at min spec" threshold in this skill (2 px = 2.9 cm, 8 px = 11.5 cm, 69 px/m) and `camera_worksheet.py` still assume 810p. The numbers are kept and the mismatch is stated in `metrics.md`, `performance.md` and `rules-evidence.md` §4. They need re-deriving, or the director's word that 810p stays the reference.
- **Shadow casters.** Old `performance.md` line 58 and `metrics.md` line 150 say ≤ 300 on Low; the technical-art skill's `budgets.md` §2 says ≤ 700. 300 is kept as the research proposal, with the budget sheet's line named as the one to meet.

**Inside the old skill**
- Old `SKILL.md` line 206 ("LODs are tiers", P2–P4) against old `performance.md` P4 and EA15 (one LOD and one dressing density on both bundles). `key-rules.md` and `SKILL.md` follow P4.
- Old `templates/art_bible.md` line 35 names V3 for reserved red; the rule is V5. Corrected.
- Old `templates/material_set_board.md` line 20 points at "metrics §4" for texel density; it is §3. Corrected. Old `sources.md` line 80 points at `metrics.md` §5 for units; it is §6. Corrected.
- Old `templates/review_checklist.md` line 9 names `validation/value_<seed>.csv` where old `review.md` line 31 names `validation/value_band.csv`. The checklist now uses `value_band.csv`, and gained A11, which it lacked.
- Old `SKILL.md` line 253, old `readability.md` line 141 and old `reference-zones.md` line 119 call a light with no prop "lighting's marker"; the lighting and level-design skills now call it a light-only object (the lighting skill's RG11). The new files say "a light lighting places with no prop under it (a light-only object)".
- Old `process.md` line 114 and old `review.md` line 34 send a shipped workbench piece's prompts to `Tools/imagegen/prompts/<zone>/`, which does not exist. The new files say the prompts are kept with the piece, as the image generation skill's ledger rules say.
- Old `templates/art_bible.md` line 66 and old `foliage-water.md` line 10 point at `Docs/Act 1 scenes/_act1_foliage.md`, which does not exist. The new files say there is no such page yet.
- Old `review.md` line 6 gives the camera as 20.1 m from a look-at 1 m up with a 1.39 m lead-in; the technical-art skill gives 21.4 m from a point on the ground 0.51 m toward the camera. These are the same camera stated two ways, not a contradiction.

**Found by the editors, file by file**
- kit.md old line 33 (K3): "a set draws by weight alone" cited only a decision id; written as "as PoE2's object sets do". Docs/ArtStandards.md §2 EA9 says "at most 25% of placements" where K3 says 25% of the set's weight.
- Docs/ArtStandards.md §2 EA8 still says "runs are 2.5, 5, 7.5 or 15 m; one mesh per cell"; K1 (and ArtStandards §1) make the 3 x 3 tile the standard piece.
- kit.md old lines 179 and 227 (K15): "the kind suffix no longer picks a value" and "before the cap culls them" sit oddly beside the technical-art skill's lights.md (the socket spawner and its per-screen cap "still in use, to be replaced") and the level-design skill's "no cap a screen". Both kept as written.
- kit.md old line 219 cites wall_lamp.md §4 for the wall taking the top of the frame; that file's §5 is the section titled for it. §4 kept.
- kit.md old lines 273–275 (K17): "the download endpoint had not yet been tried" may be stale (Docs/Assets.md §5 has Megascans rows from the same date); kept as "as far as this skill records".
- Megascans root: Tools/README.md and Docs/Assets.md §2a say C:\Megascans; megascans.py defaults to ~/Megascans on Linux, which is what the skill says.
- Workbench: Tools/studio/, the store Tools/imagegen/work/workbench/ and Tools/imagegen/prompts/ do not exist, while Tools/README.md and Docs/Assets.md §2a still point at workbench.py. K18 says so and gives no commands.
- K16 says the noise-mist template is gone; the technical-art SKILL.md still lists "noise mist" among its surfaces.
- dressing.md old line 539: "the arena brief" names a document mentioned nowhere else; wording kept.
- dressing.md old line 38: the check on "the dressing spec"'s where rule; that JSON spec went with the old generator, so the check now points at the art bible's story-clusters table.
- dressing.md old lines 61 and 527: checks read "the dressing report" for density per band and foreground distances, which dress_seed.py's report does not print; both checks kept, with that said.
- dressing.md old lines 321–322 against Docs/ArtStandards.md §2 EA15: D7 says Low may drop scatter shadows, then density; EA15 says one dressing density on both bundles. D7 kept as written (technical art's scatter.md §6 says the same and that neither is built).
- dressing.md old line 224 against dress_seed.py: the text gives the underground median as 16 (0.6–31); the script's POE2_RULES holds 16.3 (0.6–31.1). Text numbers kept.
- dressing.md old line 477: "26 checks" of client_dressing.py; the survey note now says 36 (ten added later). Written as "26 checks for these readings".
- dressing.md old line 331: "45–90% on open ground" is ambiguous (shown or dropped); the files evidence (old line 446) shows it is the share shown, and the new text says so.
- dressing.md: the survey note gives the disassembled client only as "build of 14 Nov 2026", with no build number.
- dressing.md old line 36: the quote "what wars were waged here?" is attributed to screenshot 0006, but the director's notes hold it only loosely in the closing paragraph.
- materials-ground.md old lines 104 and 182 (M7): the old skill says ColourHeight is colour with height in alpha and NormalAOGloss is normal, occlusion, gloss; Docs/Reference/PoE2/rendering/14-ground-and-grass.md §14.6 reads PoE2's wiring as the reverse for two channels (occlusion in ColourHeight's alpha, height in NormalAOGloss z), and technical art's ground.md §10 says our layer set keeps its own packing. Old wording kept as our layout, with the page's reading beside it.
- materials-ground.md old line 379 (M18): "PoE2's 524 files sit at 0.004"; the reference says 478 of the 524 that set it. Both numbers written.
- materials-ground.md old line 257 (M15) reads as if weathering by world height is built; technical art's kit.md §10 and shaders.md call it planned, and no KitWeathering graph exists. Written as planned.
- materials-ground.md old lines 6, 206–207: "until technical art retires MeshDecalBatch" is out of date (neither it nor M_DecalMesh_Template exists). Written as: there is no mesh decal batch.
- materials-ground.md old line 156: "until a GI technique is picked" is out of date (the GI runs on the Default bundle only). Rewritten; that baked AO and the grime band carry contact shading wherever it does not run is the editor's inference.
- materials-ground.md old line 114 (M8): "ask technical art for a micro-shadow term" is out of date; it exists in the kit shader and as the bent-normal contact shadow on the per-corner floor.
- materials-ground.md old line 90: the quoted heading "Retired from the per-corner floor" is not in technical art's ground.md; pointed at its §4 and §10 instead.
- materials-ground.md old line 282: "on round 4 the tiles are the greybox kit's" restated as the current state; not verified.
- materials-ground.md old line 143: which ExileCon techniques the director picked is not in the file; the technique sheet is pointed at.
- materials-ground.md old lines 9, 56, 65, 86, 118: section pointers that did not resolve (metrics §4–§5 for texel density; "research D §2, §3, §6"; "versatile assets" cited to the wrong note) were re-pointed by topic or file.
- foliage-water.md old line 62: F10's title says "no foliage shadows on Low"; its body, old performance.md P4 and line 81 say scatter shadows are the same on both bundles. New F10 follows the body. Docs/ArtStandards.md §2 EA22 still carries "no foliage shadows on Low".
- foliage-water.md old line 36 (F5): the formula uses cos(47.7° − φ) while the camera is 48.7°; copied unchanged, probably a slip.
- foliage-water.md old line 10 (F1): Docs/Act 1 scenes/_act1_foliage.md does not exist; the new file says there is no such page yet.
- foliage-water.md old line 96 (W2 check) asks for "a markup mask and source/sink markers" per tile, while the level-design skill describes traced water cells and WaterPortMarker; kept as written.
- form-sources.md old lines 55-57 (FS2): "which round 4 doesn't have yet" restated as the culverts' current layout having no edge types yet; that the library therefore does not read them is the editor's inference from culvert.py.
- form-sources.md old line 192 (FS6): the old text says the validators do not exist yet; technical art's tools.md now has T2 built and T9 planned, and the new file says so.
- form-sources.md FS9 step 4: the sentence that the method stands without the workbench tool (the scan's render is the lead image, the missing builds are edits of it) is the editor's restatement, to be checked.
- Min-spec render size. Old metrics.md line 16 and performance.md line 7 set min spec at 0.75 render scale with FSR1 (810p). The technical-art skill's quality-tiers.md §1 and budgets.md §1 now have Low at 1/1.7 with FSR 3. Every "at min spec" threshold (2 px = 2.9 cm, 8 px = 11.5 cm, 69 px/m) and camera_worksheet.py still assume 810p. Numbers kept and the mismatch stated in both files; they need re-deriving, or the director's word that 810p stays the reference.
- Shadow casters. Old performance.md line 58 and metrics.md line 150 say ≤ 300 on Low; the technical-art skill's budgets.md §2 says ≤ 700 on every tier. 300 kept as the research proposal, with the sheet's line named as the one to meet.
- Small-prop shadows inside old performance.md: P2 (line 18) says props under 1 m "cast only above Low"; the bundle table (line 82) and metrics.md line 120 say off on both bundles. New text: none on either bundle. The technical-art skill's tools.md T2 validates cast-shadows-off only under 0.5 m.
- Candle-mass foot. Old readability.md V4 (lines 55-58) puts every lit surface under the characters; Docs/ArtStandards.md §3 LT18 and lighting's RG5a let the foot of a mass of candles go over. LT18's exception added to V4; value_band.py has no box for it, so such a foot marked "lit" would fail the script.
- V9 and SSAO. Old readability.md line 124 says "Our URP has no GI by default" and its check turns SSAO off; now the GI runs on Default only and there is no SSAO on any bundle. The check now reads "with the GI, SSAO and fill lights off"; to be confirmed.
- Docs/ArtStandards.md §2 EA15 still says "before the gate".
- Old readability.md line 141 calls a grate with no prop "lighting's marker"; the level-design skill now calls it a light-only object.
- Old sources.md points at metrics.md §5 for units; it is §6.
- old lookdev.md line 77 (Z6) puts the Culverts' crew, repairs and scavengers all in the brief's §5; the scavengers are in §3 (brief lines 42, 46). New text gives both sections.
- old lookdev.md line 64 (Z5) points at draft starter questions in G_env_inventory.md §4, written from Docs/Act1Zones.md, which no longer exists and names zones Docs/Direction.md says are retired; pointer kept with that caveat.
- old reference-zones.md line 61 cites "E2's exception" with no file; E2 is in dressing.md.
- old reference-zones.md line 119 says lighting's "opening" markers; lighting's RG11 now calls these light-only objects.

## 5. Dropped as process

Nothing in this list carried a craft rule; where a sentence mixed the two, the craft half stayed and is named.

**From `SKILL.md`**
- "You are the studio's environment artist"; "Read `CLAUDE.md` first, then `Docs/Studio/PIPELINE.md`"; "Preload arpg-imagegen" (now: images are made with the image generation skill, which this role is given alongside this one).
- "You write only in `<zone>/20_env/`, plus `reviews/` and `changes/` … and `requests/`"; "touching any shared file" as something to ask about first.
- The gates: "approved at G1", "George approves at G2. A pass never approves itself", "no blocking review note is open (fixed or escalated)". What makes the work good stayed (`workflow.md` §4, `review.md`).
- "How to ask is the studio rules every session's prompt carries"; "the new rule is a candidate, followed only once he has answered" (kept as: state the departure and treat it as a proposal until the director decides).
- The technical-request filing process and its ids ("file `<zone>/requests/TR-NNN.md` (from, to, need, why, priority, acceptance test, status)", "the standing requests … TR-001…"). Kept: the need is technical art's to build and is stated with an acceptance test; the systems the look stands on are listed by name.
- The origin-tag legend, and "Sources are numbered in `references/sources.md`".
- "Plumbing (the Unity lock, captures, the NavMesh walk) is yours".
- Every decision id, task id and dated attribution in the rules list and the lighting section.

**From `process.md`**
- The gate column of the phase table (G0, G1, G2) and "the gates are ours"; "raise review notes on the greybox"; "an early read from the reviewers if George asks for one"; "hand the pass on for its reviews (level design's veto, lighting, technical art), which the pass's chain starts"; "Answer every review note in its file: Fixed, Declined or Escalated"; "G2 is George's: the pass's chain stops at his gate"; "a change request (`changes/CR-NNN.md`)".
- The workbench commands (`workbench.py list`, `where`, `export`), "commit the export", "a review note to engineering", and the pull-request sentence about `workbench.json` paths. Kept: when a passed piece is ready, what its folder holds, what is checked, what is recorded.

**From `review.md`**
- "The judge is a fresh agent (never a fork)" (now: independent, not given the artist's reasoning); "Exit rules: PIPELINE §6" (the rule itself kept: 8 or more; after two rounds without a full point, one structural change; then the director's question); "Environment art writes notes per PIPELINE §4", BLOCKING and SUGGESTION as a filing process (kept as: a fault to be fixed when a written rule is broken, otherwise a suggestion); "Self-review before hand-over".

**From `rulebook-decisions.md`**
- The approval history: who approved what on which day, "the producer's to change", task ids for each wording change, "Status: Approved / Accepted / Answered" columns, the "From now on: ask George" paragraph, `pending_rules.md` and its retirement, the proposals P3–P6 as proposals (their content is now in `Docs/ArtStandards.md`), and the table of technical requests by id.

**From `sources.md`**
- The S-numbers, the access column (studied, text, abstract, measured), who took each source into which rule and by which task, and the director's quoted permissions with their decision ids (the permissions themselves are stated plainly).

**From the templates**
- "Owner: environment art"; "approved at G1"; "Questions for George (each a human gate on the pass's bead: its id, then his answer)" (now: open questions for the director); "self-review and hand-over checklist".

**From the references, by editor**
- kit.md: all decision, task and ledger ids, a change-request id, source and origin tags, talk timestamps, attribution dates; "taken into the rules by…", "rig version 11", "round 4", rendering-stage names; K5's "level design's change request is open" (the rule stays marked provisional, our own recommendation); K15's "a review note to lighting" (now: needs a kind from lighting, never invented here); K17's "a failed fetch is a bug task for engineering" (now: a fault in the tool, never worked around); K18's workbench commands, "ask him, in prose", "the task that ships the piece names them in its write list", "a review note to engineering", the pull-request and Settings-test sentence; K22's "a layout note" and "gameplay veto" (now level design's to change or refuse).
- dressing.md: all origin and source tags; talk timestamps and slide numbers; decision ids (about 15) and about 30 task ids, including those in evidence headings; hand-off and ledger ids (a change request, three technical requests, a ledger line), each replaced by the system or fact; S1's "pass 3 replaces it" (now "when the zone is lit") and its step 6 "review notes" (now "a critical look over the whole"); "a review note to level design" (now level design's decision); "ask for them as a request"; "the level designer's agreement" and "readability veto" (now level design's call); history sentences turned into present-tense statements (no rule C6 and why; no occluder fade).
- materials-ground.md: nine decision ids and all task ids; a technical request's "accepted" line and "ask technical art for … (TR)" wording (now: technical art's to build, stated with an acceptance test); ledger ids; rendering-stage names; brief and pipeline section citations; all source and origin tags and talk timestamps; dated attributions to the director (his calls stay as plain statements with his quotes); history sentences turned into the present state; the answer numbers at the front of two of his quotes.
- form-sources.md: the adoption line with its quote and decision number; task ids; the niche as a "review note" (now level design's decision); "technical art's sign-off"; "seen at the pass's captures, the judge and G2"; workbench commands and workbench.json keys; "paid only with approval" (now the director's call); "the agent" wording of FS8 (retitled "Working rules for making form").
- foliage-water.md: "files requests for what's missing"; source and origin tags, timecodes, slide numbers; decision numbers; rendering-stage names; ledger ids; "put them to George"; "file the choice as provisional"; the history of where flow keys once sat.
- readability/metrics/performance: all source and origin tags, slide numbers, timestamps, frame file names; decision ids, task ids, attribution dates, "PIPELINE §1", "gap 12/15", rendering-stage names; TR-005, TR-006, TR-009 replaced by the system each named (decal atlas, parallax rubble, import validator); "a review note to lighting" became "the value is still lighting's to set"; "technical art's sign-off" became a statement that the decision is technical art's; "before the gate" in P5's title.
- lookdev.md: pipeline citations and "pass 1" timing; Z5's "ask George ... wait", "ask in chat", "never edits the brief" as session rules (restated as whose call); decision ids on Z5, Z7, L7, L10; L6's "show George before work that costs many hours" (now: the target image is the director's call, settled before costly work); "review notes" and "technical requests" hand-on lines; all source and origin tags and video timestamps.
- reference-zones.md: "All OBSERVED [S40], [S41] unless tagged", per-bullet tags, decision id on the wheat reveal, stream timestamps.

## 6. Counts

- Old: 43 files, 645,879 bytes. Of these, 20 are Markdown (SKILL.md, 14 references, 5 templates): 377,731 bytes; 23 are scripts and their tests: 268,148 bytes.
- New: 23 files, 396,953 bytes: SKILL.md (12,375 bytes, 149 lines), 17 references (369,652 bytes), 5 templates (14,926 bytes). No scripts.
