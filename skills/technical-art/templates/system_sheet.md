# System sheet · <system name>

## What it is for
One paragraph a designer can read: what it does on screen, where it is used, what it never does.

## Where it lives
| Part | Path |
|---|---|
| Shader Graph / shader | `Assets/Game/Art/Shaders/...` |
| Shared includes | `Assets/Game/Art/Shaders/Include/...` |
| Recipe(s) or material template(s) (locked properties) | `Assets/Game/Art/Materials/...` |
| Builder / tool | `Assets/Game/Editor/...` |
| Example scene | `Assets/Scenes/Tech/...` |

## How to use it
The steps an artist follows: which recipe or template to start from, which properties to set, units (metres, 0–1),
texture packing expected (by suffix), what not to touch.

| Property | Range | Meaning | Default |
|---|---|---|---|

## Rules it follows
C-, SH-, O-, L- rules from the references it meets (drawer-safe, depth passes, shadow pass, keywords).

## Cost per bundle (measured)
| Bundle | GPU ms (GPU, at what coverage) | Min-spec estimate | Samples per pixel | Variants | Notes |
|---|---|---|---|---|---|
| Low | | | | | |
| Default | | | | | |

## Acceptance test evidence
Each acceptance test with its capture or number.

## Known limits and next steps
