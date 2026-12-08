# Boss arenas: a checklist sized from the boss's kit

The level designer builds the room; the fight itself is designed elsewhere. Start from the boss's definition
(`Assets/Game/Content/**/Boss_*.asset`, `Enemy_*.asset`): its attacks' reach and radii, its move speed, its summons.

The arena is the first step where a boss's fight mechanics matter, and what it needs first is the fight's **kind**,
not its attack list (B12); then the arena's questions (B13). A slide in Mark Roberts' ExileCon 2026 boss-design talk
says of the arena step: "This is the first point the actual fight mechanics are relevant".

**Build the room first, then draw the fight from it.** The arena needs the fight's kind and its questions, not a
finished plan. From the same talk: "Don't be afraid to not have an exact plan"; "it can be better to just let the
level designers make something, and then you see what they made, and you draw a bunch of inspiration from it. 90% of
the time, probably 99% … it just works out"; "It's always nice to sit in the arena while doing so". The arena step
takes GGG 19 hours at least and 91 days at most. So the arena's greybox and its captures are what the fight's designer
works from, and rim props a fight could use are listed (B14).

## Sizing

**B1. Size the arena from the kit.** Across the screen (north-west–south-east) the floor must hold the boss's largest
telegraph twice over plus a dodge each side: **width ≥ 2 × (largest telegraph radius + 5 m dodge)**, and the arena is
20–30 m overall like PoE2's (B3). Lay the long axis across the screen; the screen is 16.2 m deep, so the boss and its
telegraphs must start where the hero can see them (B8). Example: Scrap Tyrant (area radius 5 m) → width ≥ 20 m.
Charges and lines: the floor's long axis ≥ the charge length + 5 m.
The formula is our own. GGG's lead level designer reads the attack patterns and builds the arena to them: "I
recognize the patterns that those attacks make and then I see if I can create an arena that provides a really
interesting fight based off those shapes"; "It typically is more important for bosses actually that we get those
shapes right". GGG's boss sheet carries an image of the arena with its walkable fight area outlined in red.
Check: the level spec shows the arithmetic from the boss's numbers, beside the arena's plan (an overview crop) with
its walkable floor outlined; the arena room's dimensions meet it.

**B2. No camera pull-back.** PoE2 fights 20–30 m arenas with the normal camera; it never moved or zoomed in any
recorded run, boss fights included, and GGG's boss footage shows no arena camera. (Diablo IV pulled out for a world
boss; we don't need to.) The arena size is in `Docs/ArtStandards.md` §1.
Check: the arena's depth along the camera axis ≤ 30 m and its entrance on the south-west side.

**B3. Measured PoE2 arenas** (from recordings; sizes ±30%):
- The Riverbank's Bloated Miller clearing is a riverside rectangle about 2:1 (≈20 × 15 m to 25–30 × 12–15 m), river
  on one long side, forest or roots on the other, the exit gate at its up-screen corner.
- Ogham Village's Executioner arena is ≈28–30 m round with one 6 m neck from the south-west.
- GGG's boss footage shows single flat floors of roughly 15–25 m, round or octagonal, the Crowbell's thorn ring the
  smallest (≈12–15 m).
- PoE2's largest arena piece in its files is 14 × 14 cells (≈35 m).

## Shape and content

**B4. One flat, open floor; props on the rim; no cover in the middle.** The floor carries the telegraphs, so keep it
low-contrast and uncluttered; a sigil or inlay may mark the centre. GGG: telegraphs must be fair and hitboxes
accurate. PoE2 1.0's boss yards in a city (the Twilight Watchpost, the Orphanage yard) are open squares inside the
lanes, edged by tents, banners, roofs and burning debris, with the fire on the edge and never in the floor. B4
describes the open and walled kinds (B12); a corridor arena is B12's exception.
Check: no blocker inside the arena floor (unless a deliberate kit feature, B6); the greybox shows one open floor.

**B5. Hard, themed boundaries that read as edges** (parapets, walls, thorns, log piles, water, a drop), watertight
against leaps, charges and movement skills, with walls a charging boss can hit where the kit has charges. GGG fixed
bosses leaping out of or escaping their arenas (0.3.1 notes); a guide notes the Miller's charge hitting a wall.
Check: the arena room's boundary is continuous blocker or water; the NavMesh has no path out except the entrance and
the exit.

**B6. Decide what the fight rewards: staying close or spacing.** Make the shape agree, and don't let alcoves become
red herrings. Blackjaw's arena assumed players would run, but he's "really easy when you're right up close"; Xesht's
side corridors were sized so the arm only just reaches you, and alcoves "can be red herrings"; the Vermin Lord's
corridor "normalizes the gameplay between ranged and melee combat" because nobody can run far.
Check: one line in the level spec per arena: close or far, and why the shape supports it.

**B7. Every arena is a party's arena: the boss stays in sight under several players' effects, and a fallen player can
be reached on foot.** The game targets online party play on PoE2's standard.
- Keep the floor around the boss open so a party's area effects don't bury it (give the middle room, or reshape it,
  as GGG did for the Crowbell: "once you add in two, three, four more people and their AOE effects ... you've
  completely lost sight of the boss").
- Make the whole floor one walkable piece, because a party's dead lie where they fell and wait for a living player to
  walk up to them.
- The checkpoint at the mouth (B8) is where a party that wipes starts again.

What PoE2's client holds on parties (build 0.5.5.10, `ClientStrings` and `GameConstants`;
`Docs/Studio/research/level-design/Q_poe2_party_rules.md`): the party panel, public parties and loot allocation ship
in the client; the party raises monster life by rarity and item drops by how many players are in the area
(`PartyModifierInfoHoverMonsterHealth`, `PartyQuantityBonusPerAdditionalPlayer` 0.20); a dead member is told to
"Wait for Party Members to Revive you" and a living one to "Approach to Revive"; "You can only Respawn at Checkpoint
if the game is paused or all players are dead" (`ErrorPartyRespawnFailed`); couch co-op is two players. Parties are
of up to six (GGG's store page: "featuring co-op for up to six players"). What the layout does with the revive (the
walkable floor) and the wipe (the checkpoint) is our own reading. How couch co-op's shared camera frames two players
has not been read (the client names `GEAL::FreezeCoopCameraOffset`), so B2 stands as written.
Check (a failure here blocks the layout): the level spec has one line per arena saying where the boss stands most of
the fight and how the floor stays open round it, with no blocker or tall prop within the largest telegraph radius of
the boss marker (B10's ring); the NavMesh plan shows the arena floor as one connected region, with no pocket a dodge
or a knock-back reaches that walking doesn't.

**B8. Entrance: one neck from the south-west, a checkpoint at its mouth, a foothold to see the floor.** The hero
enters from the screen-down side so most of the arena is in the upper, deeper part of the view. The Riverbank's second
checkpoint is a lit set piece about 10 m before the arena; Ogham Village's arena has one 6 m neck from the south-west
right after a checkpoint; PoE2 added a boss checkpoint in 0.2.0.
Check: the arena room's entry is on its south or west side; a checkpoint within 12 m outside it.

**B9. The exit opens at the arena, after the kill, on its far side.** No walk back; an exit or portal is always
available after the kill. GGG fixed arenas for having no exit after the kill (Vaal Foundry). The Clearfell gate is at
the Miller clearing's up-screen corner; the Village exit is up the stairs behind the boss.
Check: the exit marker is inside or adjacent to the arena, on its up-screen or across-screen side (T3).

**B10. Give the boss room to move, and no hazards where the player can't reach.** "Room to move" is our own rule;
for context, GGG's 0.4.0 damage rule tapers faster as a boss moves from its start, and its 0.5.5 notes fix arenas
where content spawned where players couldn't reach it.
Check (our own threshold): the boss marker sits at least the largest telegraph radius from any wall.

**B11. The boss arena is the zone's far end** (T4), and its shape reads on the minimap (N14).
Check: `exit_far_share` ≥ 0.9; the arena is distinct in the plain overview.

## The fight's kind and the arena's questions

**B12. Start from the fight's kind, not its attack list: walled, open, shrinking or corridor.** Write the kind in the
level spec before sizing the floor.
- *Walled:* a closer room with walls the fight uses (projectiles bounce off them, a charge hits them: B5).
- *Open:* room for a broad bullet-hell (B1–B4 as written).
- *Shrinking:* the floor closes in over the fight, or a ring of hazards denies its edge (GGG's harder version).
- *Corridor:* the boss fights along a corridor or a loop and pushes the player back down it.

Mark Roberts: "Maybe you want a claustrophobic arena with walls, stuff for projectiles to bounce off, or maybe you
want something open where you can do a more broad bullet hell … Or maybe you want the arena to shrink over time … we
don't need to know if it does 18 slams". The uber version adds a closing ring, "making it harder for you to run away".
The Vermin Lord fights along a corridor and pushes the player back the whole time "as opposed to the more traditional
… square arena", his rat swarm a moving wall whose retreat "is telling you I have room to flee".

What a corridor arena needs, from the Vermin Lord: a long corridor or a loop, room to be pushed back along it, and an
intersection, because the boss's body blocks the corridor where he dies ("you can't run through that giant mass … if
he dies at the intersection, you can run through him"). The way on must not depend on where he dies: put the exit past
an intersection or on a loop, never only beyond the corridor's far end (our own conclusion).

The open and walled kinds sit inside the 20–30 m arena laid across the screen (`Docs/ArtStandards.md` §1); a
shrinking arena starts inside it. A corridor arena departs from that rule and from B1's sizing: a layout that wants
one says so in the level spec as a departure from the game's map rules, which needs the game's owner to agree.
Check: the level spec names the arena's kind and where the kind came from; a corridor arena has its departure line.

**B13. Answer the arena's questions before laying it out: phases, a lead-up, and what comes after.** One line each in
the level spec: Are there several phases, and does a phase move from one arena to another? Is there a lead-up that
builds suspense before the boss? Is there a reward room or an NPC scene after?
Mark Roberts: "Are there multiple phases? Does the phase go from one arena to another? Is there enough suspense? You
want a cool lead up, a kind of promenade where the music can do justice and build up to the boss. Is there a reward
room after? An NPC scene?"
Where each answer lands (our own reading):
- The lead-up is the rest beat before the arena's checkpoint (D7, B8), a stretch with no pack and a view of the arena
  or its landmark.
- A reward room or NPC scene sits past the arena on the way to the exit, never behind it (B9, T3).
- A phase that moves to a second arena joins it with no walk back. PoE2's engine can dissolve one level into another
  in place, one cut away while the other "re-emerges at the same time" (Alexander Sannikov's holodeck transition), so
  its second arena needs no door or loading screen. Ours has no such feature: an in-place swap would be a new engine
  feature, and until it exists the second arena joins the first by a walkable neck.

Check: the level spec answers the four questions; a lead-up named there holds no pack in the sweep.

**B14. Leave props on the rim that the fight could use.** A set piece on the arena's edge (a brazier, a pillar, a
pool, a statue) may become part of the fight later. Place it where a telegraph from it would read (on the rim,
up-screen or across the screen: B4, B8), and list the ones a fight could use. Whether and how a fight uses one is a
fight-design decision; the layout only leaves the place. Thrax's brazier was decoration until the boss began throwing
his ball into it in the fight's second half, leaving ground fire and adding a damage type; the talk's slide: "The
arena, can inspire more, better mechanics".
Check: the level spec lists the rim props a fight could use, or says "none".
