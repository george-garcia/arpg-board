# Refactoring: how structure changes here

How to change the structure of code that works: what is pinned first, how a change is cut, how a system is replaced
while the game keeps playing, when to extract, and the structural debt already known. This file is how a refactor is
done, not a licence to start one: restructuring a shared system is planned work with its own plan
(`templates/refactor_plan.md`), never a side effect of a feature.

In web terms: this is refactoring a service behind a stable API with contract tests pinned first. It breaks in one
place: "same behaviour" here means the same bytes from a seeded run (a hash), not only the same responses, and a save
written today must load years from now (Engineering §3).

## 1. Before anything moves

**Pin behaviour before structure moves.** Before the first structural commit, the branch's base must have, green and
recorded in the plan:

- every suite: Unity EditMode and PlayMode, `dotnet test Tools/ci/CoreTests.csproj`,
  `dotnet test Tools/ci/PropertyTests/PropertyTests.csproj` (Engineering §8);
- the determinism hashes (`Assets/Tests/Core.Tests/DeterminismTests.cs`) and golden files
  (`Assets/Tests/Core.Tests/Golden/`) as they stand;
- the balance reports the code feeds, run on the branch and diffed, never committed (Engineering §8);
- the save tests (`Assets/Tests/Core.Tests/SaveTests.cs`, `SaveMigrationTests.cs`) and, for content, the migrations'
  tests;
- characterisation tests where the code has none (`testing.md` §3), each named in the plan;
- the measured sheet at the base
  (`python3 /home/george/dev/ARPG/.claude/skills/arpg-gameplay-engineering/scripts/measured_sheet.py --base origin/main`;
  to be moved into the game repo's Tools/), and the stress tests when a hot path is touched (`performance.md`).

Check: the plan lists each item with its result. A refactor with no plan, or a plan with a blank row, is not started.

What counts as pinned is what a player, a save or a report could notice. A private method's shape is not pinned; its
callers' results are.

## 2. Cutting the change

**A change alters structure or behaviour, never both; one structural step each.** A refactor leaves every pinned test,
hash, golden file and report as it was. A behaviour change found along the way (a bug the characterisation tests
exposed) is separate work, recorded and not fixed in the refactor. One structural step a change: a move, a split, a
seam put in, callers switched, old code removed. Check: on the branch,
`git diff origin/main -- Assets/Tests/Core.Tests/DeterminismTests.cs Assets/Tests/Core.Tests/Golden` is empty, no
existing assertion changed, and the measured sheet is taken before and after.

**Move in small green steps.** Each commit builds, and its tests pass. When a step breaks a test, the failures are the
ones the step predicted and no others, or the step is undone and cut smaller. Trap one case, see exactly the expected
failures, go green, then tidy.

**Replace a system behind a seam while the old one runs.** Put the seam in first (an interface or a plain struct the
callers already use, in the layer Engineering §1 gives it); build the new system behind it with its own tests; switch
callers in pieces, each keeping the game playable; remove the old code and every transitional switch only when the
replacement runs everywhere. The proving ground stays playable and every suite passes after each step. Example in
flight: the monsters' model (SPEC-054) replacing `EnemyBrain` and `BossBrain`, which new code must not build on. Check:
the plan's steps each end with "game playable, suites green"; the final step's diff deletes the old type (`rg` for its
name finds none).

A transitional switch is a field or setting the bootstrap reads, never a flag threaded through calls, and has a named
removal step in the plan.

## 3. When to extract, and when not

**Copy twice knowingly; extract at the third use.** Two similar pieces may stay; the second copy says where the first
is. At the third, extract, shaped by the three real callers (the rule of three). "Duplication is far cheaper than the
wrong abstraction." Agents copy more and reuse less than people, so the first job before writing is to find the existing
helper: a copy made without knowing is a fault, a copy made knowingly is allowed. Check: the measured sheet's row 6 (new
copies, jscpd, a clone with a side on the branch's added lines); each listed clone is explained or removed.

**Never grow a helper by flags.** A shared helper that gains a parameter and a branch per caller is inlined back into
its callers and split again by what they share. A boolean parameter on a shared method, or a multiplier added to a
signature for one caller, needs a written reason. Our code's warning: `ModifierText.DescribeValue` reached complexity 61
by branches per case (measured). Check: the measured sheet's row 7 (highest complexity among new or changed methods); a
new `bool` parameter in a shared method is read by eye.

## 4. Changes that need an explicit yes first

**A change that moves a pinned hash, a report or a save's shape says so in its plan and does not land without an
explicit yes on that plan.** The three cases:

- **a determinism hash or golden file** moves: the change is a behaviour change (`testing.md` §4), out of any refactor,
  and its reason goes with it (Engineering §8);
- **the skill sweep's pages**: its key hashes the code of `Core`, `Data`, `Gameplay`, `Bootstrap` and `Diagnostics`
  (`Assets/Tests/Performance.Tests/SweepKeys.cs:24-27`), so a refactor there makes the arena's pages stale and their
  regeneration is a run of hours (Engineering §8, `Arena`); the plan says which parts' keys move before it runs;
- **a save's shape**: a refactor never changes what is saved. A change that must is a save change with its version bump
  (`Assets/Game/Core/Saving/CharacterSave.cs:66`, `CurrentVersion`). Refusing saves from before the current version,
  which Engineering §3 allows, is a decision too, not a detail.

A stated reason is one the plan named before the change, never one written after a test failed. Check: the plan's "what
is pinned and what moves" section names each.

**Plan a refactor before its first commit, and design a shared one.** A refactor starts from
`templates/refactor_plan.md`: the problem with its numbers, what is pinned, the steps, what moves, and the measured
sheet before and after each step. A refactor of a shared system (the bootstrap, ticking, where a hit lands, the skill
runtime, timed effects, the stat store's structure, baking and migrations, saves, Gameplay's events, input) also gets a
design note first (`templates/design_note.md`), checked by a fresh reader against `architecture.md` and PoE2's
reference, who lists every difference.

Where a refactor would rely on a target seam that `Docs/Engineering.md` does not state, build to Engineering.md as
written.

## 5. Writing a structural finding, and the known debt

**A structural finding is one entry**: `file:line`, the rule it breaks (an Engineering section or a rule of this
skill), the smallest fix, its rank. Refactor plans draw their problems from findings. Pay debt where the code changes
often. An exception to a binding rule is tracked, never left silent (Engineering §1).

**Known structural debt** (as of 4 Dec 2026). Do not fix one in passing or fold it into another change; a refactor near
one names it and leaves it:

| Debt | Note for a refactor near it |
|---|---|
| Gameplay still draws: `ProjectileSystem`'s renderers, trails and sparks; `AreaTravel`'s tint | a breach of Engineering §1; a projectile refactor names it and leaves it |
| `SkillRules` is a rules class in Gameplay that also builds display text | a breach of §1; a skill-rules move to Core depends on it |
| The stress test's garbage figure once counted the editor's allocations | the test now reports the game's own (merged 4 Dec 2026); whether the old item is fully closed is unconfirmed |
| Scene builds rewrite unchanged prefabs and scenes | discard the rewrites before committing unless the builder or the content changed |
| Retire the movement-skill code | movement now belongs in skills (a skill may carry any movement its PoE2 counterpart has), so the code may be wanted |
| Mono and .NET float agreement | bears on the `Mono` category in `testing.md` §2 |
| The Memory Profiler's runtime assembly ships | |
| UI Toolkit makes a texture every frame | a screens matter |

**What this file does not hold:** which refactors to do and in what order, a refactor's own plan
(`templates/refactor_plan.md`), and the rubric and what goes wrong in agent-written code (`judging-code.md`).
