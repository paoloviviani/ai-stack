# Release evidence: Pystino 0.46.0

- **Date:** 2026-12-22.
- **Owner go:** "don't wait for me, go asap" (2026-12-22 08:46 UTC), in answer to the plan for the batched release.
- **Paired with:** Cerea 0.94.1 (published). Cerea 0.95.0 pins it.

## What is in it

| PR | Summary |
|---|---|
| #127 (and the changelog entry) | Metered `/v1` HTTP responses carry `x-pystino-request-id`, the id of their usage-ledger row, streamed responses included. A client's own `x-request-id` is logged next to it. No new setting. |
| #128 | Authlib dependency maintenance (tech-debt thread). |
| #129 | Five background jobs (exchange rates, transcript retention, credit notices, directory sync, quota reconciliation) take a database lock per periodic pass, so two workers no longer run them at once; a failing pass is logged and the next still runs. |
| #131 | Eden AI decision models accept `s3://` and `gs://` in the text (Cerea's command reviewer hit a 400 on any `aws s3 ...` command). |

## Verified

- CI green on the release commit (`d7a2401`) and on the previous main commits.
- The release gate for Pystino (`stack` workflow on the tag, `images.yml` on the tag, anonymous pulls, GitHub release) is reported in the thread.

## Not verified

- By me: the changes themselves. This report was written from the changelog and PR titles at release time, so what each PR verified is in the PR bodies, not repeated here.
- No live checks (`scripts/*_live.py`) and no run against the live database; the background-job locking was not exercised with two real workers on the live stack.
- The Eden AI fix was not tried against the real Eden AI service by me.

## Risks

- The job locks touch every periodic job: a lock that is never released would stop a job, which shows as a stale pass in the logs.
- A new response header on every metered response; clients that echo unknown headers are unaffected.
- No migration in this release (the head stays at 0099).

## Rollback

Pystino 0.45.1.
