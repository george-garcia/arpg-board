# 0032. Roles have no craft skill; quality comes from rules, the game's pages and its loops

| | |
|---|---|
| Status | Proposed, 2026-12-10; accepted when George merges the pull request that brings it |

## Context

Each built role was given a craft skill (`adr/0005`), carried over from the retired studio word for word: about
8,200 lines across nine skills. The skills were meant to hold the craft of building the best ARPG, for example the
best lighting in a photorealistic ARPG. An audit of 10 Dec 2026 found they hold mostly other things: George's
rulings, PoE2 readings and the game's numbers copied from its pages, how work moves, decisions and their history,
and generic advice a capable model follows anyway. The board's session logs show sessions work from the game's own
pages and rarely open a skill's references; when they do, it is to look up a number.

George, 10 Dec 2026: "I'm not sure a single skill line was ever useful for us", and "agreed" to the decision below.
He also considered a ready-made studio of generic game-development agents and skills (Claude-Code-Game-Studios) and
did not take it: it is the same kind of prose, with routing written into it.

## Decision

1. **No role has a craft skill.** A session's context is its role's identity, its task, the rules in force for its
   areas and George's direction, and the game's pages it reads. The Skill tool stays denied (`adr/0005`); there is
   no skill file to give.
2. **The skills leave the board's repo.** Their text stays in git's history.
3. **What they held that has value moves to its home**, nothing kept as prose:
   - a true-or-false standard the game's output must meet, from PoE2 or George ("a wall torch lights its foot at
     about 2 times the player's light"), becomes a rule record in its area, proposed and accepted as
     `adr/0028` says, and held by a test or a zone check where one can be written. Lighting's are written as records in
     `migration/lighting-sort/` and not yet applied to the store;
   - PoE2 readings and the game's numbers go to the game's reference pages;
   - the measuring and capture scripts still in the retired skills' folders go into the game repo's tools.
4. **Quality comes from loops the code runs**: a target, a capture, a measurement against the rules, and a judge;
   not from text in a session's context.
5. **A piece of craft comes back only on evidence**: when reviews or sessions keep missing the same technique that
   is specific to this game, that technique is written down, then and only then, as George decides.

## Consequences

- This replaces `adr/0005`'s skill files, `adr/0011` 2 (whose decision something is, and routing, in a skill)
  and the carry-over of the skills. The producer's routing is the board's code and George's.
- `docs/reference/specs/prose.md` loses its row for skills, `checks/lines.toml` its 217 skill entries, and the
  roster its skills lists; the prose gate's checks of skills go with them.
- Until a role's rulings are moved into rule records, sessions of that role are not given them. The rules already
  in force, George's direction among them, still reach every session.
