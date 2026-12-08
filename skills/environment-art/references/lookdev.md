# Look development: zone logic, hook, reference, concept sheets, target image, showcase

Look development is done while the layout is still being worked out, and it never changes the layout. Its files are
kept in the zone's look-development folder (`<zone>/20_env/lookdev/`). Images are made with the image generation
skill, which this role is given alongside this one: its recipes, style block, reference board, checks and ledger. The
talks, interviews and pages named below are listed in `sources.md`.

Two calls here are the game's director's: a zone's story (Z5) and its target image (L6).

## Zone logic (before any image)

**Z1. Write what happened here before any concept.** The art bible's §1 (zone logic) holds the event, when, who was
here, who is here now, what they built with, and the zone's internal rules.
- Blizzard's Diablo IV team defines each location by its regional weather, local biome and history (their March 2022
  quarterly update).
- GGG's narrative designer Matt Dymerski says "nothing is random" and that art sometimes leads the story (Storytelling
  in Path of Exile, ExileCon 2019).
- GGG's creative director Erik Olofsson tells story in "keyhole glimpses" of an uncaring world (Building the World of
  Path of Exile 2, ExileCon 2019).
- The game's director, in the notes on his PoE2 screenshots: "every area tells a story … what happened here? who came
  before? … why does it look that way?"
- PoE2's game director Mark Roberts on Act 5's cities, the hardest areas to build: "think about everything, like what
  happened here, what were they building, what were they making, why were they doing it" (ExileCon 2026, commentating
  the Act 5 demo; machine-transcribed. `dressing.md` holds the Act 5 evidence).

*Check:* the art bible's §1 exists and is dated before the first entry in the zone's image generation log.

**Z2. Name one hook per zone, from a real photo.** One memorable feature that justifies the zone, designed into tiles
and props. GGG's environment artist Blake said in a 2017 interview that the Act 4 Mines became rotting walkways over
cliffs from one reference photo.
*Check:* the art bible's §2 (the hook) names the hook and its photo in `lookdev/reference/`.

**Z3. Every kind of decay has a stated cause.** Weathering, water and silt, fire, physical damage, infection or
corruption; the cause decides where the decay goes. This is Blizzard's rule: slide 17 ("Sense of Decay") of Sam Gao's
Diablo IV slides from GDC 2024 lists the causes. GGG's examples all explain themselves: the Manor hole and the fallen
aqueduct (Blake and Fabian's 2025 interview). Diablo IV's transitions between regions must be "geologically true"
(Inside the Game: The World of Sanctuary). Fantasy corruption is made by swapping parts on a shared base asset (the
same slide 17).
*Check:* the art bible's §3 table (decay and its causes); every row of the asset list names its cause.

**Z4. Consistency over literal realism.** "It doesn't have to be realistic. It just has to be consistent" (Steven,
GGG's lead map designer, 2025 interview). He adds that most things are based on realism but bent for gameplay:
oversized doors, and narrow bridges where wide ones "look really bizarre". Diablo IV: "believability, not realism"
(Blizzard's March 2022 quarterly update).
*Check:* departures from realism are listed with their gameplay reason in the art bible's §1.

**Z5. A zone's story is the game's director's; never invent lore to fill a gap.** The story is written in the zone's
brief (`Docs/Act 1 scenes/<zone>/00_brief.md`). The brief is the zone's only story source: no act or world file
stands in for it. What the brief does not settle is the director's to answer, and the story layer is chosen only from
what the brief and those answers say. Our own ideas are options for the director to pick from, never the story. The
rule is the director's own, from the closing note on his PoE2 screenshots: "always ask me questions that you need to
fulfill our goal and I will supply more story to the region so you can decorate the map better."

The questions a zone's story must answer (only those the zone's brief leaves open are open):
1. What happened here, and when? Recent (fresh blood, smoke) or old (rust, moss, bones)?
2. Who came before? Who built it, lived or worked here, and what did they do every day? (A question about this zone's
   own things, never the world's.)
3. Was there violence? Whose weapons, armour and dead lie here, and how many?
4. What does the ground hold besides soil and stone: rust, blood, ash, salt, bones, tools, offerings?
5. What grows here: how many kinds of plant on the floor, which shrub styles and colours?
6. Which culture shaped the stone and wood: its motifs, what it drew on, what it believed?
7. Does a thread of the act's story reach here (a faction, a machine, a figure the brief names)? How visible, how old?
8. What changed since: flooded, burnt, looted, overgrown, abandoned, resettled?
9. Is there one picture the director wants the player to remember from this map?

This list is the method and stays here; **the answers belong to the zone**. Each answer is written with its date in
the art bible's §1, so no question is put twice. Draft starter questions per zone are in
`Docs/Studio/research/environment-art/G_env_inventory.md` (the part on the director's screenshots, §4). They are our
own guesses, written from an act outline that is no longer in the game repository, so drop whatever the zone's brief
already answers. Anything that changes the zone's story itself is a line of the zone's brief, which the director
writes; this craft may propose the line and never edits the brief.
*Check:* the art bible's §1 lists the questions and answers with dates.

**Z6. Story props express the culture and technology behind the place, not generic gore.** PoE2's Act 3 split corpses
show Vaal technology (Blake and Fabian's 2025 interview). The director's Vaal favourites (his screenshots 0022–0027)
carry the culture's carving, inlay, beliefs and engineering. Tie props to the people and threads the zone's brief
names (for the Waterlogged Culverts: the city crew that withdrew and the generations of repairs in its §5, the
scavengers in its §3); any the brief leaves open are the director's to answer (Z5). Culture is told through form and
material: brutal versus refined, materials, motifs (Dymerski, ExileCon 2019). A culture's practices appear as set
pieces, its everyday objects as families with real variety (the director's direction on screenshot 0026: show the
culture's beliefs through its objects).
*Check:* every story cluster names the culture or thread it shows (the art bible's §9, story clusters).

**Z7. Place the zone on the act's dread curve.**
- Olofsson builds dread by zone order: the shore, the more open Clearfell, then the forest. "Dark and claustrophobic"
  is the default, "epic" the exception kept for a reason (ExileCon 2019).
- PoE2 1.0's Act 5 does it by value and story geography. Mark Roberts: the start is "super dark … hitting on the
  gothic vibe", the end "lively" with holy light and outdoor estates; the act climbs Oriath's walled classes, and the
  first daylight comes out of the Cisterns under a rampart (ExileCon 2026). Measured on the stream's frames, the
  play-area p50 is Cisterns 14, Slums 21, Harbour 23, Plaza 32.
- Roberts also says every area is "very, very distinct", with no more than two sharing a theme.

Write where the zone sits (openness, darkness, how much lives there) from its brief. If the brief doesn't place it,
that is the director's to answer (Z5), as is how dark a zone is. Monster density is level design's decision, not this
line's.
*Check:* one line in the art bible's §1.

## Look development

**L1. Grey kit with real dimensions first, early, for level design.** Block every family from the asset list on the
module grid (`kit.md` K1), with sockets, camera-side and far-side heights and states, and export it to
`lookdev/grey_kit/` while the layout is still being worked out. GGG's grey tiles come first too (Blake, 2017
interview). The grey kit never changes the layout.
*Check:* the grey kit's dimension sheet matches every row of the asset list.

**L2. Real-photo reference beside every generated image.** A reference board of real photos per zone, marked up with
the picks: GGG's scan board, shown in Olofsson's 2019 talk, was numbered and circled. Use real-world decay patterns,
not invented ones: rain streaks run down from ledges, moss sits in damp shelter, grime pools at the base. Olofsson on
3D scans: "nature just solves all of that". Real architecture can replace concept art entirely (Blake and Fabian's
2025 interview). Save sources and licences.
*Check:* every concept or target image in `lookdev/` has a paired photo in `lookdev/reference/`.

**L3. Concept is a mood board; the layout decides.** Concepts are "an extended mood board" for vibe and geometry, and
where layout and concept disagree the layout wins (Blake, 2025 interview). Mood images go over greybox captures (the
image generation skill's recipe `mood-over-greybox`) to set light, palette and density only. Mood comes mainly from
light and colour, and the art is set up to fit it (the same interview), so the mood images are lighting's input too.
*Check:* two or three mood images, each over a greybox capture, logged.

**L4. Concept sheets per kit family, drawn over a Blender blockout render.** GGG's Act 1 concept artists (Chander
Lieve and Andrey Kurnoskin, on their ArtStation pages) drew building blocks, wall, floor and stairs-and-edge sheets
and prop families over 3D blockouts. Olofsson (ExileCon 2019): the Manor was built from detailed, numbered asset
sheets with a human silhouette for scale, and the artists then assembled the returned pieces "in as many and as
interesting ways as possible". Use the image generation skill's recipe `kit-concept-sheet` with the blockout render
as the camera and proportion input; number every piece; include the 1.8 m figure.
*Check:* `lookdev/concept/<family>_vN.png` per family, each with its blockout render and a kit breakdown sheet
(`templates/kit_breakdown_sheet.md`).

**L5. Hero props iterated against their reference from the game camera.** A one-of-a-kind landmark gets a multi-view
reference (the image generation skill's recipe `multi-view-reference`, or its mesh-first fallback when part sizes
matter), is modelled to the brief's metres, and is compared side by side from the game camera round after round. This
is our own craft rule, supported by GGG's reference-first process (Blake, 2017 interview) and by Diablo III's 50–60
concept rounds for a major boss (write-ups of Christian Lichtner's talk). Landmarks a quest uses are reshaped for the
interaction after the look is settled (GGG's Patrick Manson on the Tree of Souls, on his Grelwood page).
*Check:* `lookdev/hero/<prop>/` holds the reference, the game-camera renders per round and the judge notes.

**L6. Lock a target image per zone at presentable.** It is made over a dressed game-camera capture with the image
generation skill's recipe `target-image`. A target image is the game's director's call, and it is settled before
work that costs many hours (the image generation skill's principle 6). The target is a real in-engine frame of our
game, never a painting.
*Check:* `lookdev/target_vN.png` marked locked in the art bible's revision log (§16); never overwritten.

**L7. An in-engine showcase before mass production.** Diablo IV's look development is "the other half" of the job,
built in engine "so problems and limitations show up early", with biome showcases as square terrain tiles and
materials judged on a sphere and a plane with a mannequin (Sam Gao's GDC 2024 slides 45–46). Its output is a recipe:
an in-engine 3D concept, a list of problems and limits, the asset list with time estimates, the "finished" bar, and
build instructions. Ours is lit by lighting's review rig, never a light of our own (`boundaries.md`; the lighting
skill's RG12).
*Check:* `lookdev/showcase.md` with those five parts and Unity captures from the game camera, each naming the review
rig.

**L8. The palette and value strip and the material set board are look-development outputs** (`readability.md` V1,
`materials-ground.md` M1–M2).

**L9. Review kit work by paint-over.** Diablo IV's kit reviews were game-angle renders with written notes on them:
hewn character, tool marks, thick-thin mix, fewer 90° joints, less uniform secondary elements, human scale (Sam Gao's
GDC 2024 slide 45). Keep one annotated image per family review.
*Check:* the zone's `reviews/` folder (or `lookdev/notes/`) holds an annotated image per family review.

**L10. Avoid lifts from other games.** Overlap of a genre (graveyards, statues) is fine; a recognisable signature
asset is not. Erik Olofsson says so (ExileCon 2019), and it is the game's standing rule (`Docs/Direction.md`,
"Standing rules"). Screenshots of other games may be style references, never subjects (the
image generation skill's "Never" list). PoE2's files never go to the image model, and no mesh, texture, decal or
material of theirs is copied or traced; their numbers and rules may be (`Docs/Direction.md`, "What may be copied"
and "Standing rules").

## What look development gives the other crafts

- **Level design:** the grey kit and its dimension sheet (L1). What this craft checks in a layout is in
  `boundaries.md`; a layout change is level design's decision.
- **Lighting:** the mood images, the palette and value intent (L3, `readability.md` V1), and the light sockets
  planned on light-carrying props, named by the zone's kinds (`boundaries.md`; `kit.md` K15; the lighting skill's
  RG5).
- **Technical art:** what the look needs that does not exist yet (a shader, a renderer feature, a tool). Building it
  is technical art's; this craft states the need with an acceptance test, a capture or a number (`boundaries.md`).
