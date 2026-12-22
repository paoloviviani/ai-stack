# Release evidence: Pystino 0.46.0

- **Date:** 2026-12-22. Tested at Pystino `3e131222`; the release commit (#131) adds only the version, the changelog and the image pins.
- **Owner go:** 2026-12-22, 08:46 UTC: "don't wait for me, go asap", for this release and Cerea 0.95.0 once the last pull requests were merged and the final tests had passed. The live stack is not part of it.
- **Paired with:** Cerea 0.95.0, which pins it. Its own `deploy/` names Cerea 0.94.1, the newest release when it was tagged.

## What is in it

| PR | Summary |
|---|---|
| #127 | One base for the 14 background loops, an advisory lock for the jobs that must never run on two workers at the same time (ADR 0153). Metered `/v1` responses carry the ledger id in `x-pystino-request-id`; a well-formed incoming `x-request-id` is logged beside it (ADR 0157). |
| #128 | Tests only: 18 tests pin the security of the sign-in's ID token checks. No Authlib swap. |
| #129 | Eden AI decision models accept `s3://` and `gs://` in the text. |

**Not in this release:** #130 (`deploy/` generated from the Cerea kit, ADR 0162 step 4). It needs the kit tag of Cerea 0.95.0, which comes after this one, so it merges then and goes in the following Pystino release.

No database migration in this release.

## Verified

- CI green on `3e131222`.
- The release itself: CI green on the release commit `d7a2401d`, the `stack` and `images` workflows green on the tag, both images readable without a login, and the GitHub release published.
- The gateway and pattern-redaction images build from `3e131222`.
- On those images, with a Keycloak identity provider on another origin: console sign-in, `/api/me` with the administrator rule by email, and the chat's calls through the gateway.
- Upgrade from 0.45.1 with existing data, and back to 0.45.1 on the same database, as part of the kit README's upgrade and going-back steps (see the [Cerea report](2026-12-22-release-cerea-0.95.0-evidence.md)).
- With Valkey stopped: console and chat sign-in still work.
- #129: its PR records a probe of the live Eden AI endpoint and tests that fail without the fix.

## Not verified

- Pystino's own `deploy/` tree was not started; the tests used the Cerea kit.
- The advisory locks with two gateway workers over a real pass of each job: the PR's tests cover the lock on a real Postgres, not the whole set of jobs.
- The fixed Eden AI path against the live endpoint from a built image, and the full reviewer evaluation with it.
- The console was signed in to, but its screens were not clicked through.

## Risks

- The job locks touch every periodic job they cover: a lock that was never released would stop that job, and it would show as a stale pass in the logs.
- A running background pass now gets up to 10 seconds to finish at shutdown instead of being cancelled, so a stop can take longer.
- Back up before a live upgrade.

## Rollback

Pystino 0.45.1. No schema change, and the step back was run on a scratch stack.
