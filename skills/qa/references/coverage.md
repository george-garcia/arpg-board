# Code coverage: which of the change's code no test reaches

Two tools do the work.

- Unity's **Code Coverage** package 1.3.0 (`com.unity.testtools.codecoverage`, in `Packages/manifest.json`; Unity
  Companion License, editor only, never ships). It instruments the game assemblies while the Unity suites run and
  writes OpenCover results and a ReportGenerator report.
- **diff-cover** 11.0.1 (Apache-2.0, a Python development tool installed in a scratch venv, never in the repo). It
  reads that report's Cobertura file against the change's diff and lists the change's own lines that no test
  reached.

This is code coverage. "Log which cells ran" in `references/interaction-matrix.md` is about matrix cells, a
different thing.

Two scripts drive it. Both are to be moved into the game repo's Tools/:

- `/home/george/dev/ARPG/.claude/skills/arpg-qa/scripts/coverage.sh` (to be moved into the game repo's Tools/) runs the instrumented suites and merges the report.
- `/home/george/dev/ARPG/.claude/skills/arpg-qa/scripts/coverage_files.py` (to be moved into the game repo's Tools/) prints the per-file rows of the coverage
  table.

`coverage.sh` finds the Unity project from its own location, so run the copy that sits inside the checkout under
test, not a copy from another checkout.

## 1. Run it

Run it on the commit the suites ran on, after them, in a checkout no open editor is using (Unity opens a project
only once).

1. `bash .claude/skills/arpg-qa/scripts/coverage.sh --results <dir> --seed <the suites' seed>`, from the root of
   the checkout under test. It covers both platforms, includes the `Slow` tests and leaves out the `Arena` category
   (the same as the default of `Tools/ci/run_unity_tests.sh`). It takes a Unity slot first
   (`Tools/ci/unity_slots.py`), then launches Unity three times: EditMode and PlayMode with coverage (`dontClear`
   keeps both), then a launch that merges them into `<dir>/coverage/Report/` (`index.html`, `Cobertura.xml`,
   `lcov.info`, `SonarQube.xml`, `Summary.md`). The first run took 24.7 min for EditMode (a fresh checkout's import
   included), 7.0 for PlayMode and 1.7 for the report. Afterwards discard what batch Unity rewrote without changing
   it (materials, scenes, metas): `git restore -- Assets ProjectSettings Packages` in that checkout.
2. `python Tools/ci/check_results.py <dir>/editmode-results.xml <dir>/playmode-results.xml`. If a test failed here
   and not in the plain run, write it as an unconfirmed item until it fails without coverage too. Timing tests are
   the likely ones: Debug code is slower.
3. **The change's own lines,** with diff-cover. Write the change's diff, from its base to the commit the coverage
   ran on, limited to the change's files, then read it against the Cobertura file. Run from the repository root,
   with `<dir>` as an absolute path. First set the range that names the change's files, `<from>` and `<to>`:

   - **An open pull request or a branch:** `<from>` is the commit it branched from
     (`git merge-base origin/main <branch>`), `<to>` is its head.
   - **A pull request already landed:** `<from>` is its merge commit's first parent (`<merge>^1`) and `<to>` is the
     merge commit itself (`<merge>`), never the branch's head. The branch may have been behind main when it landed,
     so a diff from `<merge>^1` to the branch's head also lists files main changed that the pull request never
     touched. Check that the merge's second parent is the change's head.

   ```
   git diff --name-only <from> <to> -- 'Assets/Game/*.cs' > <dir>/change-files.txt
   test -s <dir>/change-files.txt || echo "no C# file under Assets/Game changed: skip diff-cover"
   git diff <from> <reviewed commit> -- $(cat <dir>/change-files.txt) > <dir>/change.diff
   git log --oneline <to>..<reviewed commit> -- $(cat <dir>/change-files.txt)
   python -m venv <scratch>/dcvenv
   <scratch>/dcvenv/bin/python -m pip install diff-cover==11.0.1
   <scratch>/dcvenv/bin/diff-cover <dir>/coverage/Report/Cobertura.xml --diff-file <dir>/change.diff \
       --format markdown:<dir>/diff-cover.md,json:<dir>/diff-cover.json
   ```

   - **An empty file list** (the change touched no C# under `Assets/Game`): run neither the diff nor diff-cover. An
     empty path list would diff every file. The table's total row reads "no C# in the change".
   - `<reviewed commit>` is the commit the coverage ran on. Keep the diff to it, so the line numbers are those of
     the code the coverage measured. On an open branch's head it is `<to>` and the `git log` prints nothing.
   - **After a landing,** the diff to the reviewed commit also carries later commits' edits to the same files. The
     `git log` (from the merge, `<to>`, so nothing from before the landing) names them. Find their lines
     (`git diff <to> <reviewed commit> -- <file>`, the merge's tree against the reviewed one) and leave them out of
     the change's counts, or say how many they are and whether they were reached.
   - **Reading the output:** `diff-cover.json`'s `src_stats` gives each file's `covered_lines` and
     `violation_lines` (the table's counts). The markdown shows each unreached line in its source, marked `!`. The
     console total is rounded to a whole percent; compute it from the counts. Paths come out in lower case, and the
     "Diff: origin/main...HEAD" header is diff-cover's default label, not what `--diff-file` gave it.
   - **What diff-cover can't see:** it counts only changed lines that hold a sequence point. A file whose changed
     lines hold none (an enum, a constant, a comment) is left out of its output: give it a row that says "no
     coverable changed line". A changed line that **continues a statement begun on an unchanged line** is invisible
     too, because the package puts a multi-line statement's point on its first line. Read that first line's hits in
     `Cobertura.xml` (or the class page) and add the line by hand if it's 0. The first run had three such unreached
     lines, all invisible to diff-cover.
4. **Each file's whole coverage:**
   `python .claude/skills/arpg-qa/scripts/coverage_files.py <dir>/coverage/Report/Cobertura.xml <from> <to>` (step
   3's range) prints the table's rows, one per C# file the change touched, with partial classes merged per file. A
   file missing from the results reads "not in the results": it has no coverable lines (enums, plain data), or it
   is in an assembly the run doesn't measure (see "Know what the run can't see" below). Say which.
5. **What each unreached line does:** read diff-cover's markdown (each unreached line in its source), or the class
   page (`Report/<Assembly>_<Class>.html`: every line's hit count, red or green), and write one phrase per range: a
   guard, an error path, a display string, an editor migration, a path only the arena reaches. Find the callers of
   an unreached getter or method (grep). One that nothing calls is dead code: a cleanup remark, not a test gap.
6. **The risk hotspots** of the change's methods: `index.html` draws the list with JavaScript. The data is the
   `riskHotspots` array in `Report/main.js`, one entry per method with its class, line, complexity and CRAP score
   (for a partial class its `fileIndex` names the file).

## 2. Read it

| Reading rule | Detail |
|---|---|
| **Lines, not branches** | The package counts sequence points (lines). Its branch coverage and NPath complexity are "not implemented at present" and always read zero. A reached `if` may have gone one way only, so line coverage overstates what ran. Never quote the report's branch column |
| **Reached is not tested** | A line runs under a test that checks nothing about it and still counts. Coverage finds gaps (code no test runs); it never shows a criterion holds. Pair any "covered" with the test that asserts on it, or don't say it |
| **Read the change's lines first** | diff-cover's list is the review's coverage: each unreached changed line or range, what it does (a guard, an error path, a rule's branch, a fallback), and whether a spec criterion or a written rule depends on it |
| **An unreached line a criterion depends on is a test-gap finding** | Kind: test gap. A suggestion, with the line, the criterion and a test in words. It blocks only through the review's own blocking rules (a missed number, a broken written rule, a reproduced bug), never because a line is red |
| **An unreached guard is a hunt target, not a finding** | A loop guard, a cap, a clamp or a save-version branch that no test reaches goes to the top of the charters. Probe it, and report what the probe shows |
| **Risk hotspots aim the hunt too** | With `generateAdditionalMetrics` the report lists the methods whose cyclomatic complexity or CRAP score (complexity against coverage) passes its thresholds. The package's page names complexity over 15, and the first run also listed low-complexity methods for their CRAP score alone (complexity 6, CRAP 42). The first run's `main.js` held 454 entries. A high-CRAP method in the change, above all one at 0% reached, is a charter's first stop |
| **No percentage bar** | Nobody has set one (`Docs/Engineering.md` §8 sets none). Report the numbers and never fail a feature on a percentage. Setting a bar would be a project decision, not the tester's |
| **Know what the run can't see** | Only the `-Assemblies` are measured: every game assembly, no test assembly. Code reached only by the .NET-only property tests (`Tools/ci/PropertyTests`, CsCheck) or only by the `Arena` sweep reads unreached here. Say so beside the row instead of calling it a gap, and say it was inferred from the callers (the run can't prove the arena reaches it). Core code is measured through Unity's `Game.Core.Tests`, which are the same files `CoreTests.csproj` runs on .NET |
| **Seed and commit on the numbers** | Seeded tests reach different lines on different seeds. Quote the order seed and the commit, as for every run. One run can't show which lines depend on the seed: when an unreached line matters to a criterion and a random test could reach it, run the coverage again on a second seed before calling it a gap |
| **Whole-file coverage is context** | The report's per-class page (`Report/index.html`, then the class) shows each file's lines reached / coverable and every line's hit count. Quote it per file of the change. Old unreached code in a touched file isn't the change's gap, but say if the change calls it |
| **Field initializers on Unity objects read unreached** | A `MonoBehaviour`'s (or other `UnityEngine.Object`'s) field initializer, such as `private readonly List<X> _list = new List<X>();`, reads 0 hits even when the component ran: the line sits outside every method in the results. In the first run all 35 such lines in Gameplay, Presentation and Editor read 0 (Core had none outside a method; Data had one, reached). Mark them "artefact", never a gap. **Fields only:** an auto-property's initializer (`public float X { get; set; } = 1f;`) shares its line with the accessor and reads its real hits, so a 0 there is real |
| **Editor-only code reads 0 unless a test calls it** | Content migrations, scene builders and menu commands run when someone uses the editor, not in the suites. An unreached migration in the change is a test-gap candidate: its data change is checked by the content tests, its code isn't. In the first run `ContentMigrations.cs` read 0 / 555 and `SceneBuilder.ProvingGround.cs` 0 / 46 |

"The first run" is the first coverage run on this repo, on 12 Nov 2026, at commit `594e18c6` with order seed 3112.

## 3. Report it

Fill the **Coverage of the change's code** table in `templates/review-report.md`:

- one row per C# file the change touched, from `coverage_files.py` (lines reached / coverable) and
  `diff-cover.json` (the change's coverable lines reached / coverable, and the unreached ranges with what they do),
  plus any line §1 step 3 found invisible to diff-cover;
- then a total row, with later commits' lines left out or counted apart.

Test files are left out. A file the run doesn't measure says why on its row. Unreached lines that matter become
test-gap findings or charters; the change's methods on the hotspot list go beside the table. Deciding which lines a
criterion depends on needs the spec, not this file alone.

If the coverage run couldn't be run (no Unity installed, or Unity wasn't available to drive), its suites row reads
NOT ASSESSED with why, and so does the table's total. The rest of the review goes on.
