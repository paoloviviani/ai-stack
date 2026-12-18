# Release evidence: Cerea 0.91.1

- **Date:** 2026-12-18.
- **Owner go:** asked to release the privacy patch; the release itself waits for the go on this report.
- **Governing ADRs:** 0147 (chat tool permissions, the helpers' persisted state came with C317).

## What is in it

| Repo | PR | Summary |
|---|---|---|
| Cerea | #704 | Deleting a chat now also deletes its paused helpers (`subAgentRuns`, new in 0.91.0). They hold the helper's working thread and lingered until the 7-day TTL. Pystino stays at 0.42.0. |

## Verified

- CI on #704 green (check, e2e-smoke, e2e-full shards); merged with a merge commit as e5ff917e7.
- The new test (a deleted chat's helpers go, another chat's stay) fails without the fix.

## Not verified

- Full release-gate CI (`full=true`) on the release commit: not run yet.
- Not run against a live database with real paused helpers.

## Risks

- Low: one added `deleteMany` in the existing delete path. Helpers still paused for a deleted chat can no longer resume, which is intended.

## Rollback

Cerea 0.91.0 with Pystino 0.42.0.
