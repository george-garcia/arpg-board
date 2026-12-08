# Pack spec: <pack id>

One authored pack, on PoE2's model (`references/encounters/packs.md` EP1–EP8). Copy the nearest PoE2 pack's row where
one fits and name it; sizes are counted as EP2 counts them.

| Field | Value | Source |
|---|---|---|
| Nearest PoE2 pack | `G1-…` | the client's `monsterpacks.datc64` and the build read |
| Areas that list it, and its weight in each | | the pack's `_8` weight in each area (`references/encounters/packs.md` §2) |
| Drawn members: `MinCount`–`MaxCount` | | |
| Member kinds and weights | kind: weight, … | |
| Leader: chance, count, kinds | | EA5: the tougher kind |
| Additional members: kind × count | | always present |
| Mean size (EP2: members + leader at its chance + additional, a leader listed twice counted once; summons never count) | arithmetic in a line | |
| Beat it gives (regular, set piece, escalated: EP5) | | |
| Rarity: which member takes it, and a rare pack's minions' one mod from each rare (EP6, EM14) | | |
| Placement needs for level design (EP8) | needs a ranged band / big room (a point's kind never picks the pack: every point draws the area's whole list) | where it stands is level design's |

## Acceptance

| Test | Measure | Pass if | On a fail |
|---|---|---|---|
| Size distribution | 10,000 rolls, fixed seed | mean within 0.05 of the line above | fix the data |
