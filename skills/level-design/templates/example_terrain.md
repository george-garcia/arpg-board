# The worked example: a room-built zone in PoE2's formats

The example terrain folder lives in the game repository:

```
Docs/Act 1 scenes/waterlogged culverts/10_level_test/round4/terrain/
```

It is written by its builder, `Game.Core.World.Terrain.Greybox.CulvertsTestZone`
(`Assets/Game/Core/World/Terrain/Greybox/CulvertsTestZone.cs`), with `terrain make-zone culverts-test`, and its test
checks the committed files byte for byte. Nobody edits it by hand; when the builder changes, the builder's output is
the one that counts.

It is a dungeon: a `.dgr` zone copying Mud Burrow (`G1_3`, the smallest dungeon in Act 1, read from the client at
0.5.5.10) in its size and its four graphs. It holds the layout's files only (zone-generation design §3.2): the
dressing (`doodads.ddt`, `decals.dct`, the rooms' `.armobj`) is a separate fragment joined in when the zone's pack
is built. Its tiles, ground types and edge types are the shared greybox kit
(`Metadata/Terrain/Studio/Greybox/...`, `GreyboxKit`), which stands in until a zone's real kit replaces it.

"part NN" below is a file in `Docs/Reference/PoE2/zone-generation/`; "design" is
`Docs/Reference/PoE2/zone-generation-design.md`.

| File | What it is | Its format |
|---|---|---|
| `culverts.tsi` | The master file: the tile set's generation numbers (`RoomUnitSize 7`, `RoomOverlap 1`, `StoreyHeight`, the outer border `OuterBufferSize` and `OuterGroundType`, `AllowInteriorOverlapFixes`) and the files it names: its room set and the kit's tile list, fill list, edge combinations, overlays and materials | part 03 §1 (`.tsi`, version 3); the fragments joined: design §3.2 |
| `rooms.rs` | The room set: each room the zone may lay, by virtual path, the untyped rooms with a weight in front of them | part 03 §2 (`.rs`, version 2) |
| `rooms/*.arm` | The rooms. Three typed rooms whose type names the graphs' nodes ask for: `drain_mouth.arm` (the arrival `default` and the way back `entrance1`), `outfall_hall.arm` (the final fight, with its pack points) and `maintenance_shaft.arm` (the way on, `entrance2`, the main exit). Then nine untyped rooms, `culvert_<units>_d<n>.arm`: the greybox kit's rooms filed under the zone's root, sized in room units, with their doors. Each holds its own tile key, a grid of tile keys, an edge type on every border segment and its point groups (group 0 pack spots, 1 and 2 chests, 8 the player's spots) | part 04 (`.arm`, version 36): §2 the file, §3 tile keys, §4 the border, §5 point groups |
| `graphs/*.dgr` | The four layout graphs (`gallery`, `dogleg`, `zigzag`, `loop`): each one's size, master file, nodes (position, type name, existence chance) and edges (each with its edge type, `Metadata/Terrain/Dungeon/rooms.et`) | part 02 (`.dgr`, version 25); laid by parts 12, 13 and 19 |
| `topologies.json` | Ours: the area's topology rows (one per graph, the orientations each may be laid at, `0` and `7` here) and `size_reference`, the PoE2 area the zone copies (G26) | design §3.5 (`TopologyRow`), §3.2 |

`topologies.json` as the example has it:

```json
{
  "version": 1,
  "size_reference": "G1_3",
  "rows": [
    { "id": "culverts_gallery", "graph": "graphs/gallery.dgr", "orientations": [0, 7] },
    { "id": "culverts_dogleg", "graph": "graphs/dogleg.dgr", "orientations": [0, 7] },
    { "id": "culverts_zigzag", "graph": "graphs/zigzag.dgr", "orientations": [0, 7] },
    { "id": "culverts_loop", "graph": "graphs/loop.dgr", "orientations": [0, 7] }
  ]
}
```

The files name each other by **virtual path** under the zone's root,
`Metadata/Terrain/ARPG/Act1/WaterloggedCulvertsTest/` (`CulvertsTestZone.Root`): every line of `rooms.rs` and each
graph's `MasterFile:` line. The kit's files and the room edge `Metadata/Terrain/Dungeon/rooms.et` (a path the client
hard-codes: design §3.2) are not the zone's own.

## Starting a zone from it

1. Copy the example's `terrain/` folder into the new zone's terrain folder.
2. Rename `culverts.tsi` to `<zone>.tsi`, and give the zone its own virtual root: change
   `Metadata/Terrain/ARPG/Act1/WaterloggedCulvertsTest/` and `culverts.tsi` in every graph's `MasterFile:` line and
   every line of `rooms.rs`.
3. In `topologies.json`, set `size_reference` to the zone's reference area (`tile-generation.md` G26) and give it
   one row for each of its graphs (G1), each with the orientations that keep the way on up-screen (T7).
4. Replace the graphs and the typed rooms with the zone's own (`tile-generation.md`, `layout-topology.md`), and
   describe them in the tileset spec (`tileset_spec.md`).
5. Write the zone's builder after `CulvertsTestZone`, with a test that checks the committed files byte for byte.
   Today the runner's `make-zone` and `zone-check` know only `culverts-test`.
6. Check it: `terrain zone-check <zone> --seeds 0-299` lays every seed as the game does (passes 0 to 35, then the
   population) and has to show none of the client's errors (G11). `terrain sweep ... --size-area <reference>
   --main-exit entrance2 --out <folder>` runs the layout validation (design §6.1). The greybox comes after
   (`terrain lay ... --dump`, then `LevelDesignGreybox.BatchBuild`; `tools.md`).
