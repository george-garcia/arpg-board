<!-- A design note. For a new system, a changed seam or a refactor of a shared system; a change that follows a recipe
needs none. Every sentence about today's code names its path:line, read now. Delete these comments when filled. -->

# <System>: design note

**Date:** <date> · **Status:** draft | checked
**Checked against:** `references/architecture.md` and `Docs/Reference/PoE2/player.md` by a fresh reader, <date>

## In plain words
<!-- Five lines at most: what changes for a player (nothing, or what they will feel), the nearest web pattern
(references/glossary.md) and where it breaks, and any choice that is still open. -->

## 1. The problem, with its numbers
<!-- What is wrong or missing today, with path:line and measured figures (the measured sheet, touch_points.py, the
stress test). Say "uncalibrated" on any threshold. -->

## 2. PoE2's way
<!-- How PoE2 builds this, with the file and the build that answered (Docs/Reference/PoE2/... or the client at build
<n>). What only the server holds is named so. A reading not yet made is read now, not left as a question. -->

| PoE2 | File and build | Ours today (path:line) | Same or different |
|---|---|---|---|

## 3. Options and their costs
| Option | What it buys | Cost | Risk | What it moves (a hash, a report, a save, a schema) |
|---|---|---|---|---|

## 4. The choice, and what was rejected
<!-- The option recommended and why; each rejected option in one line with its reason. A choice players feel, a scope
choice, anything paid, or a change to a binding rule is a recommendation here, not a choice. -->

## 5. What is pinned before code moves
<!-- The suites, the determinism hashes, the golden files, the balance reports and the save tests as they stand, and the
characterisation tests to add first. -->

## 6. The steps
<!-- Each step changes structure or behaviour, never both; the old code moves out only once its replacement runs. For
each: what changes, the tests it adds, the measured sheet before and after. -->

| Step | Structure or behaviour | Files | Tests | Done when |
|---|---|---|---|---|

## 7. What else must change
<!-- Each page or file outside the system that this makes untrue or needs changed (a spec, a maths page, a view), named
with the row or section. -->

## 8. Target seams and open choices this touches
<!-- The target seams (references/architecture.md §4) and open choices (§6) it relies on; none is treated as a rule in
force. -->

## 9. The check's differences
<!-- Filled by the fresh reader: every difference from architecture.md and PoE2's reference, each kept with its reason
or fixed. -->
