# 0032. A craft skill is rebuilt from its intake: method only, facts and rules in their homes

| | |
|---|---|
| Status | Proposed, 2026-12-11; accepted when George merges the pull request that brings it |

## Context

The carried-over craft skills, about 8,200 lines across nine roles, mixed four kinds of statement: George's rulings,
PoE2 readings and the game's numbers copied from its pages, how work moves, and generic advice. Sessions rarely
opened their references. A first decision (proposed on 10 Dec 2026) dropped craft skills altogether.

George, 11 Dec 2026, against dropping them: a role should carry the craft of a real senior artist, because "make it
look like PoE2" cannot produce the quality of PoE2's materials; "I think my thought process was correct but the
outcome was not." The skills existed to bake real skill into the agents. Their failure was what they were made of,
not that they existed.

Rendering already shows the better pattern: PoE2's renderer read whole from the client into a reference, with a
ledger of what is ported. The pilot of this decision is materials: PoE2's material files read from the client, and
the published method of Stan Brown, who made PoE2's environment materials at Grinding Gear Games, transcribed,
studied and translated from Substance Designer to Houdini's Copernicus.

## Decision

1. **A craft skill holds method only**: how the craft is done well in this studio's tools, written as a real
   senior artist of that craft would do it. It never restates a fact about PoE2 or the game, never states a rule,
   and never says how work moves.
2. **Each kind of statement goes to its home.** What PoE2 does, read and measured from the client, goes to the game's
   PoE2 reference pages. A standard the game's output must meet becomes a rule record in the role's area, proposed
   and accepted as rules are. Public knowledge of how an artist works (talks, tutorials, portfolios) feeds the method
   and is named in the skill's sources, apart from what the client says.
3. **A craft is rebuilt from its intake**: the client read for that craft's files, the public sources studied, then
   the method written, then tested in a loop that measures results against PoE2's own. The materials pilot is first;
   each other craft follows when its intake is done. Until then a role keeps its carried-over skill.
4. **Quality is held by measuring, not by prose.** A material is judged rendered, beside PoE2's reference measured
   the same way, with checks a script can run where they exist.

## Consequences

- The `material-art` role gets its skill (`skills/material-art/`), method only, from the pilot.
- The carried-over skills stay until their crafts are rebuilt; their facts and rulings are moved out as each is.
- A ready-made pack of generic studio agents (such as Claude-Code-Game-Studios) is not used: it is generic prose
  with routing written into it.
