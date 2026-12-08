# The technical check: judging art against measured budgets

How to check a zone, or any piece of art, on technical grounds: what is measured at each stage, the hard checks, how
placeholder content is treated, and what to look for in a layout, a dressed zone and a lit zone. The budgets
themselves are in `budgets.md`, the harness in `profiling.md`, the validators in `tools.md`. The report's layout is
`templates/technical_check.md`.

## 1. The check

Profile the zone with the harness against `budgets.md`, run the validators, and switch bundles at run time. Keep the
harness CSVs and any GPU frame captures beside the report.

**What is measured, by the stage the art has reached:**

| Stage | Measured |
|---|---|
| 1. Greybox (the layout) | Tile and room counts; generation time per seed; the greybox's draw calls and triangles at each capture point; the roof fades and reveals the layout needs against what exists; whether every system the layout implies can be built |
| 2. Dressed | Everything in `budgets.md` §1–§2 at the capture points and the juiced pack, on both bundles; validators on every piece; the bundle switch (R6); the depth-priming test (R5); that every system the art relies on exists |
| 3. Lit | Lights per screen and shadowed lights against the caps; shadow and post GPU lines; the fog and SSR costs per bundle; the tonemap black-point check (`lighting-support.md` L6); the bundle switch |

**Hard checks.** Any failure fails the check, except a line that only placeholder content breaks (below).

| ID | Check | Evidence |
|---|---|---|
| R1 | Every `budgets.md` GPU line: the estimate at the bundle's own hardware (B2: Low at min spec; B2a: Default at the recommended GPU, which `budgets.md` still words for the old Medium and High tiers) within the line, or within +20% with the fix named (a warning). A feature's line (the haze, reflections, local-light shadows; ambient occlusion has no line, as SSAO is on no bundle) is checked on a run with it minus a run without | `compare.py` report; `compare.py --cost-of` for a feature's line |
| R2 | Every counter line (draw calls, SetPass, triangles, shadow casters, VRAM, lights) within budget, measured directly (B3). The light lines are caps with no margin, read from URP's own count of the view (`profiling.md` P7) | the CSV; for lights, its `visible_own_lights`, `visible_pooled_lights`, `shadowed_lights`, `shadow_maps`, `shadow_maps_dropped` and `shadow_atlas_scale` rows, with the view's `lights/*_urp.txt` naming the lights; for VRAM and textures, `snaps/memory.csv` from the development player's Memory Profiler snapshots on each bundle, with `gpu_memory.csv` beside it (`profiling.md` §6) |
| R3 | The juiced pack: median ≥ 50 fps and p99 ≥ 40 fps at the min-spec estimate | the CSV's `juiced` rows |
| R4 | Judged at the game camera, 1080p output, on both bundles (Low and Default) | the report's capture list |
| R5 | Depth priming: no missing, invisible or flickering object at any capture point with priming Forced (C9) | captures |
| R6 | Runtime bundle switch Low → Default → Low at three points (one frame: `PerfCapture -perf-tierswitch`): nothing pink, missing or broken (Q2). Aim one of them at any surface that reads something only some bundles make (a scene copy, reflections, the haze): `run_capture.ps1 -TierSwitch -At x:z`, and compare each step with a fresh start at that bundle (`shotdiff.py`). A stale texture left over from the bundle before is what this catches (it caught the Showcase's old water). Each step is shot 1.5 s after the switch, so what eases across a bundle change has settled (`profiling.md` P2) | captures at each step |
| R7 | Validators clean on every piece added (T1–T3; T9 on a piece derived from a scan, image-to-3D or an SDF once that validator is built: it is planned, `tools.md` T9) | `validators.txt` |
| R8 | Shader variants within budget (T5) | the build's variant log |
| R9 | Draw path: on the new content, SRP Batcher + drawer draws ≥ 90% of draw calls (C12) | the CSV |

The capture scripts (`Tools/perf/run_capture.ps1` in the game repository) are PowerShell 7 and run on Windows,
because the capture players are DirectX players and GPU budgets are measured there.

**Placeholder content never fails a check by itself.** Placeholder content is what was made before the production
art and will be removed. The checks meet two pieces of it today: the old Showcase scene (PoE2's four-map pick and the
screen-space march light it now), and the juiced pack's sixty placeholder monsters (12,000 to 25,000 triangles, no
LODs). A hard-check line (R1 to R9) that only such content breaks is **passed**:

- The report lists it under Warnings, not failures: its number, the line, where it was read, and in the fix column
  "none to make: placeholder content". The result is PASS when nothing else fails.
- "Only" is shown by measurement, not assumed: the same line, read in the same build on real content (the technical
  showcase, a zone's greybox or dressed slice, its own rig, the game's own monsters), is within it. A line that real
  content breaks as well fails as before. A line with no real content measured on it is NOT ASSESSED, never passed on
  the placeholder's account, and the result is not PASS while it stands.
- A change that moves a placeholder's numbers (a camera, a bundle setting, a shadow method) is judged by what it does
  on real content; the placeholder's move is written beside it as a note.
- When real content takes the placeholder's place (the game's own monsters in the juiced pack, a zone's rig in place
  of the old one), the line is read again and fails like any other.

**Not failures:** anything about how it looks; an estimated line over by less than 20%; a counter within budget but
trending up (a note); a line that only placeholder content breaks (a warning, above).

**The report says:** pass or fail; for a failure, the number that failed, the budget line, the capture, and the fix;
whether the fix lies in the art or the layout, or in a shader or a setting; every number marked measured or estimated,
on which GPU (B1); each line passed as placeholder-only, with the real content's reading that shows the placeholder
alone breaks it.

## 2. What to look for in each kind of art

A finding is a failure only on technical grounds: a budget breach, a validator failure, a break on the Low bundle, or
a requirement no system can meet (a tall camera-side mass with nothing to fade it). Everything else is a suggestion.

- **A layout (greybox):** roof fades and reveals needed against what exists (`occlusion.md`); tile and room counts;
  generation cost; camera-side heights that would need fades; any system the layout needs that does not exist.
- **A dressed zone:** material instances on templates only (SH2); no MaterialPropertyBlocks or Animators above static
  meshes (C1–C2); per-piece budgets (validators); decals by family atlas; wet and water surfaces on the right
  template; shadow casting by class (C13); a derived piece's source label, no source texture, baked texel density and
  collision proxy (`tools.md` T9), and its surface on the triplanar mode (SH15).
- **A lit zone:** shadowed lights per screen; effect lights unshadowed; the fog and SSR per bundle; the area's two
  cubes baked (there are no reflection probes: `lighting-support.md` L5); black point.

A system's acceptance tests are its definition of done: numbered, and checkable at the game camera or in a tool (a
capture pair, a number, a Frame Debugger count, a cost line on the budget sheet).
