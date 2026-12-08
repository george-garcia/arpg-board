# Feature review: <spec id> <feature>, round <N>

- **Spec:** `Docs/Specs/<domain>/<spec id>-<name>.md` (version or commit)
- **Change:** <branch / pull request / commit range>
- **Build reviewed:** <commit SHA>, working tree clean: yes / no
- **Date:** <date>

**Verdict:** <n> of <m> acceptance criteria pass, <n> fail, <n> were not assessed (their rows in §2 say why).
<One or two sentences: the blocking findings, or that there are none.>

<!-- NOT ASSESSED is never a pass: a suite or criterion you couldn't run or measure yourself gets those two words in
     capitals as its result, on its own row, with why. Never write that every criterion holds while one row has
     them. Delete this comment. -->

## 1. Suites, run for this review

| Suite | Command | Result (passed / total; or the marker and why, if you couldn't run it) |
|---|---|---|
| Core (.NET) | `dotnet test Tools/ci/CoreTests.csproj` | |
| Properties (.NET) | `dotnet test Tools/ci/PropertyTests/PropertyTests.csproj` | |
| Unity EditMode and PlayMode | `bash Tools/ci/run_unity_tests.sh --results <dir> --seed <seed>` | |
| Balance reports | ARPG > Content > Balance Reports, diffed against the committed snapshot | <n changed cells, n within noise> |
| Coverage run | `coverage.sh --results <dir> --seed <seed>` (`references/coverage.md` §1) | <report written / the marker and why>; its own pass counts aren't the suites' result |

### Coverage of the change's code

From the coverage run above (`references/coverage.md`), at <commit>, order seed <seed>, both platforms. Line coverage
only: the package counts no branches. Reached isn't tested; these rows aim the hunt and the test-gap findings.

| File (the change's code) | Lines reached / coverable | The change's coverable lines: reached / all | The change's lines no test reaches, and what they do |
|---|---|---|---|
| `Assets/Game/<…>.cs` | | <diff-cover.json; or "no coverable changed line"> | <line ranges: what each does; artefacts (field initializers on Unity objects); "none"> |
| **All the change's code** | | <total, later commits' lines left out or counted apart> | <lines invisible to diff-cover, if any> |

<!-- A file the run couldn't measure (an assembly left out, a .NET-only suite's code) says so on its row. Beside the
     table: the change's methods on the risk hotspot list. Delete this comment. -->

## 2. Acceptance numbers

| # | Criterion (spec §) | Spec value and source | Measured | How (test, report row, seed) | Result |
|---|---|---|---|---|---|
| 1 | | | | | PASS |
| 2 | | | not measured: <why, and what would assess it> | | <the marker> |

## 3. Charters run

| Charter | Family | Seeds | Outcome (bug / unconfirmed / nothing found) |
|---|---|---|---|
| <charter name> | a family from `references/edge-cases.md` or `references/abuse-cases.md` | | |

## 4. Findings

### Finding <n> · blocking / suggestion

- **Kind:** bug / exploit / spec gap / test gap / performance / content data / balance evidence / feel evidence
- **Where:** <file:line, content id, report row, or scenario>
- **What's wrong:**
- **Why:** <the spec line or the written rule it breaks, with its page and section; or the risk>
- **Evidence:** <test name, seed, report cells, the bug report with its blind reproduction>
- **Proposed fix (in words):**

## 5. Unconfirmed

Suspicions a second fresh reader couldn't reproduce: evidence only, never blocking.

## 6. Not tested

What this round left out of scope, and why, in plain words. A suite or an acceptance criterion you couldn't assess
isn't listed here alone: it has its row in §1 or §2, with the marker.
