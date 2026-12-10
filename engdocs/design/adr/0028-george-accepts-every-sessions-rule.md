# 0028. A rule a session writes is in force only once George accepts its words

| | |
|---|---|
| Status | Accepted by George, 2026-12-09 |

## Context

Under `adr/0016` a session put a rule in force at once in its own role's areas, and proposed in others; a proposal
came into force when its task landed, which a batch does without George. So a rule worded by a session, a ruling of
George's restated in its words included, could be in force with only the reviewer having read it. The skill sorts
and lighting's records were about to write hundreds of rules.

George, 9 Dec 2026: "approved, if need be i can manually decide on each and every line".

## Decision

- Everything a session writes as a rule, in any area, is a proposal of its task. A session no longer adds a rule;
  it still retires one in its own role's areas.
- George accepts a proposal as it is or in his own words, accepts every proposal of a task, or refuses one, which
  drops it. His own rules stay in force at once.
- An accepted proposal whose task has closed (landed, or ended with nothing to merge) is in force at once. One whose
  task is still open is marked accepted and comes into force when its task lands, so a rule never comes into force
  before the work and the test that go with it.
- Landing brings only the accepted proposals into force; the others stay proposals, waiting for George. A pull
  request closed without merging still drops its task's proposals.
- A batch's rules pages carry its own accepted proposals, and no proposal George has not accepted.
- A pull request whose task proposed a rule enforced by a test, not yet accepted, is left out of batches until
  George accepts or refuses it: the test names the rule, the pages would not, and the game's CI would fail the batch.
- The page lists the proposals waiting for him with their words, area, section, why, and the words of the decision
  a rule names, and what waits for him counts them.

## Consequences

- The store's rules gain `accepted_at` (schema 13).
- Proposals already in the store when this was built wait for George like new ones; rules sessions had already put
  in force stay in force.
- A task whose test enforces a proposed rule waits for George before it can land.
