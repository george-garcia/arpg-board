# 0004. Logs are written by code and kept local; alerts go to Discord

| | |
|---|---|
| Status | Proposed, 2026-12-07 (accepted when George approves the design document) |

## Context

Datadog was tried and dropped on the old board. Gas City's alerts through Discord worked. A log that depends on an
agent remembering to write it is prose.

## Decision

Every command, hook and script writes an event row to the store. The runner records each session's size and cost
from its output. Nothing asks a session to log. Alerts go to George on Discord through a webhook: a question is
waiting, work is ready to read, CI is stuck, a session ended badly. No outside logging service.

## Consequences

- No bot process and no token beyond the webhook address, which George enters himself.
- The page is where logs are read. If an outside service is wanted later, the event rows are the source.
