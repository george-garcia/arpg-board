# 0030. George's answer decides the proposals its question puts to him

| | |
|---|---|
| Status | Proposed, 2026-12-10; accepted when George merges the pull request that brings it |

## Context

Under `adr/0028` a proposal comes into force only through George's accept, on the Rules page or with
`board rule accept`, and a session may neither accept nor refuse one. A question's answer was text only. So a session
that needed George's word on proposals before its task could go on asked him a question, he answered "Confirm all",
and nothing changed: the next session could not act on the answer, and asked him again to run the accept. On
10 Dec 2026 the review fixes of the direction migration (t-3wrh) asked George three times for one decision.

George, 10 Dec 2026: "its like the 3rd time I've been asked the same question and I already confirmed it."

## Decision

- A question may put proposals waiting for George to him (`board ask --proposal <rule>`). Only a proposal still
  waiting may be put, and a question whose References line names a waiting proposal by its id without putting it is
  refused. A question that only describes proposals in words is not caught; a session's first message says how to
  put them, and a session that tries `board rule accept` is told the same.
- His answer decides each one still waiting: accept as worded, refuse, or leave waiting. On the page each has its
  own choice beside the answer box; `board answer` takes `--accept`, `--refuse` and `--leave`, with `all` for every
  one not given otherwise. An answer that leaves one undecided is refused, and nothing is written. To reword one, he
  accepts it in his words on the Rules page first, and the answer then has nothing left to decide for it.
- Accepting is `adr/0029`'s accept. The answer's accepts, its refusals and the answer itself are one change, under
  the rules' lock, all or none: one accept that can't come into force refuses the whole answer. Each proposal is read
  afresh under the lock, so one George decided elsewhere meanwhile is left as he decided it.
- `board show`, the page and the next session's first message give each proposal's words and how it stands now.

## Consequences

- Questions gain `proposals`, the ids it puts to George (schema 14).
- A question asked before this puts nothing to George, and is answered as before.
