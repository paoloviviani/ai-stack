# Release evidence: Cerea 0.93.0

- **Date:** 2026-12-19.
- **Owner go:** "Go" (2026-12-19 15:23 UTC), covering everything merged since 0.92.0.
- **Pins:** Pystino 0.44.0 (released first; see `2026-12-19-release-pystino-0.44.0-evidence.md`).

## What is in it

| Item | Summary |
|---|---|
| Cerea #710 | Plain fetch and the Playwright context send `Accept-Language: en-US,en;q=0.9`, because some servers (an ASP.NET shipment-tracking page) answer 500 to a request without one. |
| Pystino 0.44.0 | Configurable failover and circuit breaker, a mark-healthy action, Eden AI reported cost, one usage page, price refresh. See its report. |

## Verified

- #710: CI green; its fetch specs (32) pass, and the 500 without the header and 200 with any value were reproduced from a development machine against the shipment page (both as stated in the PR; I did not repeat them).
- The release gate (`release.sh`: CI and kit on the release commit, tag, images, anonymous pull, fresh-kit sign-in `E2E_OK`, upgrade check from 0.50.0) is reported in the thread.

## Not verified

- #710 was not run against the live stack; whether every site that 500s without the header is fixed is untested beyond the one example.
- Everything listed as not verified in the Pystino 0.44.0 report applies here (migration 0097 on the live database, the failover modes against a real failing upstream).

## Risks

- A default language header changes the request fingerprint for every fetch: a site that varies content on it may return English content where it returned another before.
- Pystino 0.44.0 adds routing settings and a migration (see its report). Back up before a live upgrade.

## Rollback

Cerea 0.92.0 with Pystino 0.43.0 (migration 0097's additions stay, unused).
