<!-- A refactor plan. A refactor changes structure only; behaviour is pinned first (references/refactoring.md). -->

# Refactor: <what moves>

**Design note:** <file, if any> · **Date:** <date> · **Status:** draft | agreed | done

## In plain words
<!-- What gets better (fewer files a feature edits, a copy deleted, a rule testable on .NET), what a player will notice
(nothing, or name it), the web comparison and where it breaks, and the explicit yes it needs, if any. -->

## 1. Why now
<!-- The cost the current shape has, measured: hub lines a feature adds, copies (the sheet's row 6), the touch points,
a structure-reading finding, a bug it caused. -->

## 2. Before and after
| | Before (path:line) | After |
|---|---|---|
| Where the rule lives | | |
| Files a new <kind> edits | | |
| Allow-list entries | | |

## 3. Behaviour pinned
<!-- Each pin, as it stands at <commit>: the suites green, the determinism hashes, golden files, balance reports, save
tests; the characterisation tests added first (named). -->

| Pin | Where | Value at <commit> | Expected to move? |
|---|---|---|---|

## 4. What it would move
<!-- Any pinned hash, report, skill sweep content hash or save shape that moves: say so here; it does not land without
an explicit yes. "None" is the normal answer. -->

## 5. The steps
<!-- Small steps on green tests; a system replaced behind a seam while the old one runs; the old code moved out last. -->

| Step | Structure only? | Measured sheet before / after | Pins unchanged? |
|---|---|---|---|

## 6. Risks and the way back
<!-- What could break (hot paths, replay, a save, another change in the same files, the schema or save version number)
and how a step is reverted. -->

## 7. Done when
<!-- Every pin unchanged, or the change named in §4 and agreed; the old code moved out; the findings this answers
closed. -->
