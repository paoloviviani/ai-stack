# Release evidence: Pystino 0.44.0

- **Date:** 2026-12-19.
- **Owner go:** "Go" (2026-12-19 15:23 UTC), after "once all the in flight stuff is done, please release", covering everything merged since 0.43.0.
- **Paired with:** Cerea 0.92.0. A Cerea release that pins it follows.
- **Governing ADRs and items:** 0148 (users' own quotas), 0100, P36 (circuit breaker), P52, P55 (console rework).

## What is in it

| PR | Summary |
|---|---|
| #115 | Failover, the attempt limit and the circuit breaker are configurable: deployment defaults on the Routing screen, per-alias overrides, error mode per model (`standard` default, `passthrough`, `all`), targets tried (3), breaker failures (3), cool-down (30 s), first-byte limit (300 s). Defaults equal the old constants. Administrators are mailed when a request falls back (at most one mail per model per hour). **Migration 0097.** |
| #117 | An administrator can mark a provider healthy (`POST /api/admin/providers/{id}/mark-healthy`); the out-of-credit mail names the refused model and quotes the provider's answer. |
| #118 | Eden AI's reported `cost` is read, so a provider of that type can bill from it (pass-through). |
| #119 | Console: *Your usage* is the one page for spend, tokens and the breakdown; one Group by control; `split_by=api_key` on `GET /api/me/reports/usage`. |
| #120 | *Refresh prices* from the provider (preview writes nothing; applying appends prices for the changed models). |

## Verified

- CI green on every merged PR's own run and on the main commits (a cancelled run on one commit was a capacity cancellation; the next commit's run passed).
- #115: the full gateway suite, 4325 passed; the two failures were a test stub lacking the new fields (fixed, re-run 55 passed) and the `test_opencode_install` pin drift against a sibling Cerea checkout that fails the same way without the change. ruff, mypy --strict, mkdocs --strict, console typecheck and i18n clean.
- #117 (27 tests + 744 console), #118 (new reader tests), #120 (preview/append-only tests, 745 console) and #119 (740 console tests, pages rendered against mocked data).
- `release-pin --check` passes; deploy tests 13 passed.

## Not verified

- **Migration 0097** was not run on a copy of the live database; no live checks (`scripts/*_live.py`) were run for the routing change.
- #115's failover modes and mail were not exercised against a real failing upstream in a stack.
- #118: the sandbox answered `cost: 0`, so real amounts, rounding and whether Eden AI's own fee is inside the figure are unconfirmed. Do not rely on it for real billing before a paid test call.
- #117 and #120 were not run against a live provider; #119 not against real usage, narrow widths or dark mode.

## Risks

- **New settings (#115)** need the owner's explicit yes under the house rules; this report does not record one beyond the go on the batch.
- **Migrations only go forward;** back up first (the live procedure does). 0097 is additive per the PR; its exact DDL was not inspected for this report.
- The `all` error mode moves on from every error status: an operator who sets it can mask real errors; the default is the old behaviour.
- Fallback mails: one per model per hour, in memory per process, so a restart may mail again.

## Rollback

Pystino 0.43.0 (migration 0097's additions stay, unused).
