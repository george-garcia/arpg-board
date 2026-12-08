# Tools

PoE2's generator is ours (`Assets/Game/Core/World/Terrain/`; the design is
`Docs/Reference/PoE2/zone-generation-design.md`). The terrain runner compiles the game's generator outside Unity:

```
dotnet run --project Tools/terrain/Terrain.csproj -- <command>
```

`Tools/README.md` in the game repository has every command and option. Today the runner's `make-zone` and
`zone-check` know only the example zone, `culverts-test`; a new zone needs its own builder first
(`templates/example_terrain.md`).

| Tool | What it does |
|---|---|
| `terrain make-zone culverts-test` | Writes the example zone (`CulvertsTestZone`) in PoE2's formats into its terrain folder; `--pack <file>` writes its pack as the import makes it. A new zone gets a builder like it (`Assets/Game/Core/World/Terrain/Greybox/`), checked byte for byte by its test |
| `terrain zone-check culverts-test [--seeds 0-299] [--quiet] [--topology n] [--orientation 0-7]` | Lays the zone as the game does (passes 0 to 35, then the population) at each seed and prints: graph, orientation, size, tile hash, arrival and way on (how far up-screen), packs and walked route |
| `terrain sweep <dump\|kit> (--area <Id> --tables <folder> \| --graph <path>) [--seeds 0-299] [--main-exit ...] [--size-area <Id>] [--out <folder>]` | Our layout validation (design §6.1) over an area's generations: the size bands, the route to the main exit, side content's share, density and spacing, camera-side heights, the 5 m core. Writes `seed_sweep.csv` and `seed_sweep_summary.json` |
| `terrain calibrate <dump> --tables <folder> [--areas G1_*]` | The same checks over PoE2's own areas, for the targets |
| `terrain lay <dump\|kit> (--area <Id> --tables <folder> \| --graph <path>) --seed N [--dump <file\|folder>]` | One generation through pass 35: records, fingerprint, invariants, hashes, what passes 17 to 35 made; `--dump` writes `tilemap_<seed>.json` (`TerrainDump`) |
| `terrain populate ...` | The population after pass 35 (pack points, bosses, chests, the route) with a probe pack |
| `terrain check-files <zone>` | Reads every file of every kind in the zone's terrain folder |
| `terrain make-dressing <zone> --lay 0-299` | Lays the zone joined with its dressing, hulls stamped in |
| `terrain client-log` | Checks our generator against the tile hashes logged in a PoE2 `Client.txt` |
| `python /home/george/dev/ARPG/.claude/skills/arpg-level-design/scripts/camera_frame.py [pitch fov dist [lead focus [aspect]]]` (to be moved into the game repo's Tools/) | What a play camera frames on flat ground: ground ahead, behind and across, the figure on screen, the camera-side occlusion slopes (`camera.md`); with no arguments it prints a comparison table of cameras |
| Unity, batch: `python3 Tools/ci/unity_slots.py run -- <Unity> -batchmode -force-vulkan -projectPath . -executeMethod Game.EditorTools.LevelDesignGreybox.BatchBuild (-ld-dump <tilemap_N.json or folder> \| -ld-culverts 0-4) [-ld-out <folder>] [-ld-arrival <id>]` | Builds the grey scene from the dump's walk grid as the game builds a generated zone (floor, low and tall walls: `GreyboxGeometry`, `ZoneTileBuilder`), bakes the NavMesh, walks from the arrival to every connection (the dump's group-8 points), ray-casts camera-side occlusion along the paths and photographs each connection. Writes `unity_walk_<seed>.txt`, `unity_shot_<seed>_NN.png`, `unity_navmesh_<seed>.png` and saves `Assets/Scenes/LevelDesign/<area>_<seed>.unity`. `-ld-culverts` lays the example zone in the editor and writes its dumps first, for a machine with no .NET SDK |
| Unity, open editor: `unity command eval -- --code "Game.EditorTools.LevelDesignGreybox.BuildGreybox(@\"<tilemap_N.json>\", null, null);"` | The same for one dump in the open editor |
| `blender -b --factory-startup --python /home/george/dev/ARPG/.claude/skills/arpg-level-design/scripts/greybox_blender.py -- <tilemap_N.json> <out> [shots=8] [arrival=<id>] [to=<id>] [plain=1] [blend=1] ...` (to be moved into the game repo's Tools/) | Greybox renders in Blender from the runner's dump (`TerrainDump` version 3), for when Unity isn't to hand: the same floor and low and tall walls as the Unity greybox (`GreyboxGeometry`, ported), from `finish.walk.layers`. Marks the connections (group-8 room points, the arrival green), walks the walk grid from the arrival to the farthest connection (or `to=`), renders the play camera with the 1.8 m figure along that route (`shot_NN.png`) and at each connection (`conn_NN_<id>.png`), and an overview. `plain=1` hides the marks and the route for blind comparisons; `pitch= fov= dist= lead= focus=` replace the play camera's numbers |

**Route length.** The population's `RouteMetres` (`zone-check`'s "route") is the walked route from the arrival to the
main exit on the walk grid, which density (D1) reads. The sweep reports the graph's skeleton beside the footprint for
G26. The Unity greybox walks from the arrival to every connection (`from default: n legs`).

**A dump has no packs** (the population runs after pass 35), so greybox renders show no monster stand-ins.

**Unity.** Only one process can hold the open editor at a time. On Linux, batch Unity runs through
`Tools/ci/unity_slots.py` with `DISPLAY=:0` and the Xwayland `XAUTHORITY` (`Docs/Project.md`, "Batch Unity on the
desktop"), and the editor takes `-force-vulkan`.

**PoE2's zone sizes.** `Docs/Studio/research/level-design/P_scripts/zone_size.py` reads the installed client and
writes the size table the sweep uses (`--skill-table`; `zone-size.md`). Re-run it when the client patches. The
terrain runner's `sweep` and `calibrate` look for `poe2_zone_sizes.json` at a fixed path by default (`calibrate`
takes `--sizes <file>`); keep the copy they read and the copy beside `zone-size.md` the same.
