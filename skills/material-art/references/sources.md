# Sources

This craft is drawn from the published tutorials and breakdowns of Stan Brown, an environment material artist at
Grinding Gear Games who made materials for Path of Exile 2. They are public sources about how one GGG material artist
works, not facts about the game client. Facts about PoE2's materials are read from the client and kept in the game
repository's PoE2 reading; where his tutorials and the measured client disagree, the client wins.

His tools are Substance Designer and Marmoset Toolbag. Every translation to Copernicus here is ours, marked in
`copernicus.md` by how well it is known.

## His tutorials and breakdowns

- **Experience Points, "Ancient Stone Wall in Substance Designer"**, parts 1-10: Intro, Reference, Set Up and Custom
  Nodes, Base Mask Outline, Edge Sculpt, Carvings, Detailing, Review Pass, Albedo Base, Moss and Finalize. The video
  course behind the height chain, the review pass, the albedo, the story layers and the presentation scenes.
- **"DALL-E2 to Substance Tutorial"**: a generated image made seamless, upscaled, turned into a material and
  repaired in Designer. The source of `ai-input.md`.
- **80.lv, "Creating Tarnished Metal with Ornament in Substance Designer"** (2020): the written breakdown of a
  metal relief panel: the 16-bit base, ornament in layers, grime masks, albedo, roughness, metallic and the engine
  check.
- **Path of Exile forum, "Creating Materials for Path of Exile: Heist"** (2020): the story questions and tying
  materials to the lore and the level's own models.
- **His studio site's project and store pages** (stanbrownstudios.com): Surface Series 01 Brick and 02 Tactile Tiles
  (graphs at 4k, framed and reusable), Rusty Tread Plate, the course's custom nodes (Flood_Fill_Mask_Distance,
  FloodFill_Get_Outputs, Split_Mask), Castle Stone Wall (sculpted stones cut again in Designer), Rusting Painted Steel
  (one age slider), Wall Generator, Marble Studies (uniform colours over gradient maps), Space Beast Terror Fright
  (detail packed into small textures, judged at game resolution), and his 2022 AI material experiments.
- **His Path of Exile 2 material renders** (Act 2), as shown on his portfolio: the displaced cylinder, colour beside
  clay, and the lighting of `judging.md`.

## Houdini

- SideFX, "Copernicus for Substance 3D Designer users" and the COP node help, Houdini 22.0
  (`/opt/hfs22.0/houdini/help`).

## Study notes

The notes these pages were cut from, with timestamps and frames for every setting, are in
`/home/george/dev/houdini-pilot/stan-study/`: `stan-brown-method.md` and `notes/`. Any client measurement in them
is superseded by the PoE2 materials reading.
