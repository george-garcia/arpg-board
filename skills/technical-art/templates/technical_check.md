# Technical check · <zone> · <stage> · round <N>

| Field | |
|---|---|
| Date | <date> |
| Build | capture player <build date / commit>, `Builds/PerfCapture/`; VRAM from the development player, `Builds/PerfCaptureDev/` (P5) |
| Hardware | <GPU, CPU, driver>; GPU clock locked: yes / no (P4) |
| Bundles | Low (1080p, FSR 3 at Balanced, 1 / 1.7 a side) and Default (1080p, NIS at the full size) |
| Seeds and points | <seeds>; <n> capture points each (`CapturePoints.Spread`) + the juiced pack |
| GPU scale to min spec | ×<5 or 3> (`budgets.md` B2) |
| **Result** | **PASS** / **FAIL** (<n> failures, <n> warnings, <n> of them lines only placeholder content breaks) |

## 1. Failures
| # | Check | Number | Budget | Where (bundle, seed, point, capture) | Fix | Where the fix lies (art, layout, shader or setting) |
|---|---|---|---|---|---|---|

## 2. Warnings (within +20% of an estimated line, trending up, or broken only by placeholder content)
A line that only placeholder content breaks never fails the check (`technical-check.md` §1): name the placeholder,
give the real content's reading of the same line that shows it within, and write "none to make: placeholder content"
as its fix.

| # | Check | Number | Budget | Where | Suggested fix |
|---|---|---|---|---|---|

## 3. Hard checks (`technical-check.md` §1)
| ID | Check | Result | Evidence |
|---|---|---|---|
| R1 | GPU lines at the min-spec estimate | | `compare.py` report |
| R2 | Counters, VRAM and textures | | CSV; `snaps/memory.csv`, `gpu_memory.csv` |
| R3 | Juiced pack ≥ 50 / ≥ 40 fps | | CSV `juiced` rows |
| R4 | Game camera, both bundles | | captures |
| R5 | Depth priming: nothing missing | | captures |
| R6 | Runtime bundle switch | | captures |
| R7 | Validators | | `validators.txt` |
| R8 | Shader variants | | build variant log |
| R9 | Draw path (SRP Batcher + drawer ≥ 90%) | | CSV |

## 4. Numbers
The `compare.py` report, pasted or linked, with every number marked measured or estimated (B1). GPU per-pass times
from a development build or RenderDoc where taken.

## 5. Systems this stage relied on
| System | Exists / differs / missing | Notes |
|---|---|---|

## 6. Notes for the next round
