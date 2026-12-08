# <Zone>: kit list

Every piece, one row. Each row traces to its row in level design's asset list (`Req`). Dimensions in metres; the module
grid is 2.5 m, runs of whole cells, no filler pieces (K1). Budgets: the skill's `references/metrics.md` §5. Validators:
technical art's; paste the one-line result. Every piece names its form source in Source (the skill's
`references/kit.md` K11, `references/form-sources.md` FS1) and keeps its conform report (`.json`, FS6) beside its
`.blend`. A piece built from library material names its listing and tier in Source (K17) and its target silhouette
(FS4); a piece the director passed on the asset workbench names its asset key, the chosen mesh's model and the chosen
conform's version (K18).

| Piece | Family | Variant | State | Req | Source (form source, FS1: generator module, part type and `Config`; Meshy or Hunyuan3D with its input views; Megascans name, id and tier; SDF piece; workbench `<zone>/<asset>` with its chosen mesh and conform) | Conform report (tris, px/m against target, slivers, parts against the brief) | Footprint (x × z) | Height (camera side / far side) | Module | Sockets / pivots | Tris LOD0 / LOD1 | Textures (size, set) | Material (its recipe, `.amat`: M17) | Collision class (tall / low / none; its hulls by K20) | Shadows | Rotations allowed | Backs deleted? | Light socket | Validator |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Families and their builds (S8, FS9)
| Family | Class (`prop` 3–5, `story` 2–4 + K3 states, `hero` 1, `mound` 3–7, `scatter` 3–15, `decal`) | Builds (piece ids, as `terrain/families.json` and the builds' `FixedMesh` name them) | Where each build came from (listing id and tier; kitbash with its listings; workbench `<zone>/<lead>_b<n>`; generator seed) | Fitting scans the index had (FS9 step 1) | Passed by the director |
|---|---|---|---|---|---|

## States per family (K3)
| Family | Whole | Partly collapsed | Collapsed | Ends | Corners | Breaches | Low camera-side variant (≤ 1 m) | Broken-state share in the seed sweep |
|---|---|---|---|---|---|---|---|---|

## Debris kit (D1, D7)
| Piece | Size (longest side) | Tris | Atlas | Layers that place it (scatter pattern, random section, clusters) | Footprint (none, D10) |
|---|---|---|---|---|---|

## Mounds (D9)
| Piece | Size (x × z) | Height | Tris | Contact-fade material (a recipe over a contact-fade graph, or technical art's template until its recipe exists) | Pieces stuck in | Footprint (none) |
|---|---|---|---|---|---|---|

## Decal families (D4, D8)
| Family | Atlas (`.atlas` file, its group) | Cells | Size range (m) | Placed by (the zone's `.dct` by ground type, or beside its cause) | Decal recipe | Draw distance |
|---|---|---|---|---|---|---|

## Light sockets (the skill's `references/boundaries.md` §2, `references/kit.md` K15)
Kinds from the zone's table (the zone's lighting spec; the lighting skill's RG5). What each socket lights is the
kind's row, not this file's.
A wall lamp is a bare lamp on an arm, no hood or back plate, its socket 1.4 m up and 0.40 m off its wall's face,
the arm sized for it (`references/kit.md` K15; the lighting skill's RG5).
| Piece | Socket name (`LightSocket_<kind>`, the `bone_name` its `Lights` block names) | Kind's row in the zone's table | Height on the prop / offset from the surface / forward | Flames | Where its props stand (the row's rule) |
|---|---|---|---|---|---|

## Visible causes of lighting's markers (K15)
| Marker (lighting's rig) | Kind | Piece that shows its cause | Cookie mask (orthographic, along the beam, with metres) |
|---|---|---|---|

## Fades (K22)
No mist sheets or shaft cards (K16: PoE2's fog is the area's). Every piece that fades, and why.
| Piece | Roof section (`roofsection`), roof-fade object (`enable_roof_fade` and its box), see-through cut (`General/SeeThroughFade`) or shadow-only lid | Its recipe | Why (the camera side's low variant can't serve) |
|---|---|---|---|
