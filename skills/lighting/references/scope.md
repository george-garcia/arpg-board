# Scope: what lighting decides, what it leaves to other crafts, and what is the director's call

## 1. What lighting decides

Lights, fog and atmosphere, post-processing and grade, the readability of the player, monsters and telegraphs, and
how the light budget is spent. In files:

- the zone's **area file**, PoE2's `.env` key set: its sun, the player's light, its cubes and GI keys, its fog,
  clouds, exposure, bloom and grade, its roof-fade radii and wind (`templates/area.env`, `templates/area_env.md`),
  with its region and marker layers;
- the values of its objects' **`Lights` blocks** (`templates/object.lights.json`), light-only objects among them,
  and the zone's `light_objects.json` (`templates/light_objects.json`).

The loader for both is built: `AreaFileReader`, `AreaBlender` and `EnvironmentSettings` for the area,
`ObjectLights` and `LightGather` for the blocks (technical art's `lights.md`). A zone's Volume profile does not
carry the look: PoE2's post chain reads the area file.

## 2. What it leaves to other crafts

| Thing | Whose decision |
|---|---|
| Geometry and materials: a wall's height, an emissive mask, a prop, a recipe value on a lit surface | Environment art |
| The area file's `water` section and ground keys (`ground_scale`, `ground_scroll_*`) | Environment art's values, in lighting's file |
| Walk rectangles, sockets, the graph, where a cue, a checkpoint or a fight area goes | Level design |
| Shaders, renderer features, pipeline assets, shadow atlas sizes, the display options and their two bundles' values, the gather's limits, the fog's code, the harness's counters, the loaders | Technical art (`toolbox.md`, "Whose setting") |
| Game code outside technical art's rendering systems | Whoever writes game code, under `Docs/Engineering.md` (§9 is its definition of done) |

What lighting needs from another craft is stated as a need, never made as an edit to that craft's work:

| What lighting needs | What it states | Whose it is |
|---|---|---|
| An emissive mask, a lower wall, a prop with a light socket (a named mount for its block), a recipe value on a lit surface | The piece, the place, the rule it serves and the measurement behind it. Cheapest while the zone is still being dressed | Environment art |
| Somewhere for a source, a fight area out of a mass's shadow, a cue moved | The space, the kind of source, the key direction that would free it. Cheapest while the zone is a greybox | Level design |
| A feature or a setting below the look: an option's value in a bundle, an atlas size, the fog's code, a counter in the harness, a loader | The need, with an acceptance test that is a capture or a number. Until it exists, light with what exists and mark the gap | Technical art |

How the split falls on the things the crafts share:

- **Lights on a prop.** Environment art's prop carries its `<object>.lights.json` (lighting's values). Its
  `LightSocket_` empties are named mounts that a block's `bone_name` names; the suffix picks nothing
  (`Docs/Studio/tech/rendering_design/04-area-lights-shadows.md` §4.6).
- **Lights not on a prop** are light-only objects (an empty with only a block): a room's or tile's own objects (in
  environment art's lists), or rows of the zone's `light_objects.json` hung on the generator's named features:
  rooms, points, sectors, transitions (`rig.md` RG11). A checkpoint's light is its own object's block.
- **"Basic light"** while a zone is dressed is a neutral review rig that lighting supplies once (`rig.md` RG12,
  `metrics.md` §4); the lighting of the dressed zone replaces it.
- **Lit navigation cues.** Level design places the cue; lighting builds the light and may not outshine it (RD10).
- **The light budget** is PoE2's, with no per-screen cap: one gather of 256 point lights and 31 dynamic, gated by
  each light's `usage_frequency` against the `light_quality` option, and four shadow maps a frame by type and score
  (`budget.md`). The limits are technical art's; lighting spends them and reads the gather's report.
- **Project-wide look switches** (a change to PoE2's post chain, HDR output, a calibration screen) are lighting's to
  propose with captures, technical art's to check for black point and cost, and the director's to decide
  (`grade.md` GR5).

## 3. What is the director's call

- **How dark** a zone is (the value plan), chosen from captures of the plans; the key's direction where the options
  differ in look.
- **A target image**, before work that costs many hours; time of day and weather where the game's pages don't say.
- **Anything project-wide in the look**; the player's light's range, strength and colour; anything in
  `Docs/PARKING_LOT.md`.
- **A change to a lighting rule in `Docs/ArtStandards.md` §3**, with its evidence (`rules-evidence.md`).
- Anything paid, anything needing an account, a shipped package, the Unity version or the render pipeline.
- What the zone's brief doesn't settle about its story: time, weather, what happened here. Lighting never invents
  story.

A look question is put with captures and numbers, the options side by side.

## 4. What holds for every zone, whatever the look

- **It reads on the Low bundle, which is global illumination off** (`screenspace_effects` 1). PoE2's own GI is a
  player option (`screenspace_effects` 2, the Default bundle). GI is an addition to a zone that already works; the
  fog and the four shadow maps run on both bundles (`gi.md`, `atmosphere.md`, `rig.md` RG13).
- **Nothing direction-dependent rides on a tile.** Tiles are rotated and flipped and zones are generated at
  runtime. The key's direction is the zone's; a tile carries only lights that survive rotation (`rig.md` RG2).
- **A dark zone is lit against the player's own light.** Light radius is a character stat, and every dark zone
  assumes its base value; the zone's own lights are its objects' blocks and mood (`rig.md` RG17). The player's light
  is PoE2's: 800 units of median radius at the base, the area's `player_light` colour × intensity × 0.5, no shadow
  map.

## 5. What is a source and what is not

- **The research is the source; the game's older lighting is not a model.** `AreaMood` and `CandleFlames` are
  showcase code from before this craft existed, and the Act 1 map scenes were lit another way. `LightBudget`,
  `RoomBounce` and `BounceLights`' fake bounce are gone from the code, and `HazePresets` is inert (the haze is
  gone). Know they exist; never copy their values. `DaylightToggle` (F8) stays useful for judging a look in play.
  When a lit zone is compared against an old map, open the old map only after the new lighting is done
  (`review.md` §5).
- **No asset from another game goes into ours; PoE2's numbers may.** The copying rule and the order in which PoE2's
  sources are consulted are in `Docs/Reference/PoE2Sources.md` ("The order and the copying rule") and
  `Docs/Direction.md`: numbers, formats, rules and methods may be copied; the assets never. No texture, cubemap,
  grading lookup, model or effect is copied, traced, shipped or given to an image model.
- **A zone may copy PoE2's area-setting numbers as content.** A copied value is in GGG's engine's units and its
  key's meaning is read from its name, so it is turned into ours and checked on a capture like any other value
  (`poe2-model.md`).
- **Look PoE2 up before measuring a still or asking for a capture.** The PoE2 monster table once held a distance
  that lighting had measured by eye. Name the file and the build that answered, or say a source had nothing. The
  installed client is read with `Tools/poe2/poe2_client.py`, and lighting's own readers read it by default and print
  its build: `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/read_env.py` and `/home/george/dev/ARPG/.claude/skills/arpg-lighting/scripts/read_lights.py` (to be moved into the game repo's Tools/).
- **The earlier extract of build 0.5.5.8 is no longer a source.** A reading taken on it stands as a reading of
  build 0.5.5.8 only while its file is unchanged in the client, and never one counted over its `art/` folder, which
  is mostly not PoE2's (`sources.md`).
- **Images.** Every image this craft makes (colour keys, a target image) is made with the image generation skill,
  which this role is given alongside this one. The director's PoE2 stills may be style reference for the image
  model; a video frame only when no still shows the thing.
- **The zone's story comes from its brief alone** (`Docs/Act 1 scenes/<zone>/00_brief.md`). Each zone has its own
  brief, and no other zone's brief or world document answers for it. The older story files (`Story.md`, `Act1.md`,
  `Act1Zones.md`) are retired and never an input.

## 6. Which statement wins, and how sure the numbers are

Where they disagree: the director's answer to a question, then the game's pages (`Docs/ArtStandards.md`,
`Docs/Engineering.md`), then this skill's rules, then the research notes.

No rule here is attributed to GGG or Blizzard unless a source says it. A rule drawn from the director's PoE2
captures takes its direction from his choice of those captures and its numbers from measuring them.

**Numbers are starting values.** Every value band is *uncalibrated* until measured from the director's "right
darkness" stills and confirmed or moved by his pick of a value plan (`metrics.md` §2).
