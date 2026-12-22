# Release evidence: Pystino, next release (DRAFT, not released)

- **State:** draft of 2026-12-21, tested at Pystino `3e131222`. No code has merged on Pystino since. To be moved to `reports/` under the release's date and version.
- **Owner go:** not given yet.
- **Paired with:** the next Cerea release, which pins it.

## What is in it

| PR | Summary |
|---|---|
| #127 | One base for the 14 background loops, an advisory lock for the jobs that must never run on two workers at the same time (ADR 0153). Metered `/v1` responses carry the ledger id in `x-pystino-request-id`; a well-formed incoming `x-request-id` is logged beside it (ADR 0157). |
| #128 | Tests only: 18 tests pin the security of the sign-in's ID token checks. No Authlib swap. |
| #129 | Eden AI decision models accept `s3://` and `gs://` in the text. |

**Not in this release:** #130 (`deploy/` generated from the Cerea kit, ADR 0162 step 4). It needs the kit tag of the next Cerea release, which comes after this one, so it merges then and goes in the following Pystino release.

No database migration in this release.

## Verified

- CI green on `3e131222`.
- The gateway and pattern-redaction images build from `3e131222`.
- On those images, with a Keycloak identity provider on another origin: console sign-in, `/api/me` with the administrator rule by email, and the chat's calls through the gateway.
- Upgrade from 0.45.1 with existing data, and back to 0.45.1 on the same database, as part of the Cerea upgrade check (see the Cerea draft).
- With Valkey stopped: console and chat sign-in still work.
- #129: its PR records a probe of the live Eden AI endpoint and tests that fail without the fix.

## Not verified

- Pystino's own `deploy/` tree was not started; the tests used the Cerea kit.
- The advisory locks with two gateway workers over a real pass of each job: the PR's tests cover the lock on a real Postgres, not the whole set of jobs.
- The fixed Eden AI path against the live endpoint from a built image, and the full reviewer evaluation with it.
- The console was signed in to, but its screens were not clicked through.

## Risks

- A running background pass now gets up to 10 seconds to finish at shutdown instead of being cancelled, so a stop can take longer.
- Back up before a live upgrade.

## Rollback

Pystino 0.45.1. No schema change, and the step back was run on a scratch stack.

## Before tagging

- `CHANGELOG.md` has no entry for #127. Proposed text:
  - **Responses carry the ledger's request id (gateway).** Every metered `/v1` response has `x-pystino-request-id`, the id of its row in the usage ledger, streamed responses included. A client's own `x-request-id` (up to 128 letters, digits and `._:-`) is written to the gateway's log next to it. No new setting.
  - **Background jobs never run on two workers at the same time (gateway).** Exchange rates, transcript retention, provider credit notices, directory sync and quota reconciliation take a database lock for each pass. A failing pass is logged with its traceback and the next one still runs.
