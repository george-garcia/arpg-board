# <Zone>: capture sheet, round r<N>

What is captured, from where, and how it was measured, so every later round is compared like for like and a judge
can read the numbers from files. How captures are taken is in `metrics.md` §3.

**Scene:** <path> · **Build:** <commit, capture player build> · **Seeds:** <n, n> · **Output:** 1920×1080 PNG,
HUD off · **Display judged at:** <monitor mode, brightness setting> · **Options recorded with every frame:** the
bundle, `screenspace_effects` and `screenspace_effects_resolution`

## 1. Capture points
The dressed captures' game-camera positions (which are the layout's greybox positions), so target, dressed and lit
frames line up. Add points only for the hard spots.

| Point | Seed | Where (space, tile) | Why | Stand-ins placed |
|---|---|---|---|---|
| p01 | | entry | first view of the zone | player |
| p02 | | fight area A | a fight, from its entry | the fight set: player, pack, ranged body, both telegraphs, effect, item; the three capsules as probes (`readability.md`, "The stand-ins") |
| p03 | | fight area A, deepest shadow | hard spot | player, two lone bodies 3 m away, the dark capsule |
| p04 | | a passage or an entry | travel | the same |
| grey | | a fight area, while the floor is a placeholder | the player on a floor of its own albedo; the light's hue on a neutral patch | player, a mid-grey patch |
| reach | | each warm kind's lamp or light-only object, alone, no player's light | the ladder (`rig.md` RG5a) | none |
| hook | | the zone's memorable image (from its brief), framed whole from walkable ground beside it | the image the zone is remembered by, in every round's set and the judge's | player |
| … | | | | |
| walk | | the fixed walk, <n> s at run speed, frames every 0.5 s | rhythm, flicker | player |
| overview | | one per seed, screen-up north-east | | |

## 2. The set, per capture point
| File | Bundle | GI | Fight | Post | For |
|---|---|---|---|---|---|
| `<point>_low.png` | Low | off (`screenspace_effects` 1) | stand-ins | on | the base frame |
| `<point>_default.png` | Default | on (`screenspace_effects` 2) | stand-ins | on | bundle parity (LH5) |
| `<point>_default_gioff.png` | Default at `-perf-option screenspace_effects=1` | off | stand-ins | on | the GI-off pair (LH6) |
| `<point>_low_nofight.png` | Low | off | none | on | the zone's own ceiling (RD15) |
| `<point>_low_nopost.png` | Low | off | stand-ins | off | post adds nothing the read depends on (GR1) |
| `<point>_target.png` | | | | | the target image, for the points that have one |

**Every bundle's frame is the same scene with that bundle's options applied** (`RenderOptions.ApplyBundle`; technical
art's `quality-tiers.md` Q1, Q2): nothing in the zone's files differs by bundle, and the zone's lights keep their
shadows on Low.

Each frame also gets its views in `captures/views/`: `_grey`, `_two_value`, `_thumb`, `_protan`, `_deutan`,
`_tritan` (`previews.py views`), and each pair or set gets a contact sheet (`previews.py sheet --labels`).

## 3. Regions and masks
`validation/regions.json`: for each capture, the `floor`, `edge`, `player`, `monster`, `telegraph`, `effect`,
`beacon`, `source` and `loot` regions, as boxes or as the harness's rendered masks (`<image>.<layer>.png`). Floor and
edge regions come from the layout's walk rectangles for the seed, not from where the light happens to fall.
`monster_rows` says how each monster box is read (held, probe, presence, cut), what it is, and whether it stands
inside the player's light by construction (`measure.py`'s header).

## 4. What was run
The scripts are in the game repository at `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/` (to be moved into the game repo's Tools/); `$S` below stands
for that folder. They need NumPy, Pillow and DaltonLens, and run with `python3 -I`.
```
python3 -I $S/measure.py frame captures/*_low.png captures/*_default.png \
    --regions validation/regions.json --bands validation/bands.json --out validation/
python3 -I $S/measure.py pair captures/p02_low.png captures/p02_default.png \
    --regions validation/regions.json --out validation/pair_p02/
python3 -I $S/measure.py sequence captures/walk/*.png --out validation/walk/
python3 -I $S/measure.py target captures/p02_low.png captures/p02_target.png \
    --out validation/target_p02/
python3 -I $S/glance.py pack captures/*_low.png --regions validation/regions.json \
    --out validation/glance/ --key validation/glance_key.json      # then two fresh readers, then `glance.py score`
```

## 5. The files a judge reads
`captures/` (frames, views, sheets), `validation/measurements.md`, `validation/bands_check.txt`,
`validation/bands_check_gi_off.txt`, `validation/pair_low_default.md`, `validation/glance.md`, `validation/light_counts.md`,
`validation/unity_walk_<seed>.txt`, `validation/rotation/`, the targets §1 and §5, the target image, the previous
verdict. Never the lighting spec's self-score or the image prompts.
