# Release evidence: Pystino 0.43.0

- **Date:** 2026-12-19.
- **Owner go:** "Have look into that. Then go ahead and release." (2026-12-19), covering everything merged since 0.42.0.
- **Paired with:** Cerea 0.91.1. A Cerea release that pins it follows.
- **Governing ADRs:** 0148 (users' own quotas), 0100 (decisions), 0146 (streaming transcription); backlog P36, P52, P54.

## What is in it

| Area | Summary |
|---|---|
| Quotas | Users set quotas on themselves and their own API keys (additive: they can only tighten). **A quota scoped to an API key is now enforced** (bug fix: it never refused anything before). |
| Routing | A failing target of a routed alias is skipped for 30 s after three failures (connection errors, timeouts, 5xx, no first byte within **300 s**), then one request probes it (P36). Streams already running are never cut; 4xx and 429 do not count. In memory per gateway process, no setting. |
| Accounting | The provider's own request id is stored on every usage row (migration 0095, nullable column; P52 step 1). |
| Console | Import a model with its kind and find the self-hosted types; one Save on the model page; four-tab Settings; usage totals first; quota forms read in order; first page lists open problems; wording ("users"). |
| Keys | API keys can expire in 1 or 7 days. |

## Verified

- CI green on every merged PR and on the first-byte-limit PR (#114); `release-pin --check` passes; the deploy tests (version agreement between `release.env` and `compose.yaml`) pass.
- First-byte limit measured on the self-hosted Qwen4 (41 streamed requests, 0 errors, cold prefix): ~2k tokens 2-3 s, ~20k 5-11 s, ~80k 21 s, ~300k 84-94 s; under load 8 x 20k median 29 s worst 46 s, 4 x 80k median 54 s worst 75 s. The old 120 s placeholder would fail over a busy model; 300 s is about twice the extrapolated worst case at the 409,600-token context.
- Live has no API-key-scoped quota rules (one global rule only), so the enforcement fix changes nothing there today.
- Breaker unit tests (10) pass with the new constant.

## Not verified

- The live checks for money, quota and request-path changes (`scripts/*_live.py`) were not run for this release.
- The breaker has not been exercised against a real hung upstream in a running stack.
- Prompts above ~300k tokens were not measured; the 300 s margin rests on extrapolation.
- Migration 0095 was not run on a copy of the live database here; it adds one nullable column.

## Risks

- **API-key quotas are now enforced.** A deployment with such rules sees requests refused that were not before. Live has none.
- **Migrations only go forward.** Back up before upgrading (the live procedure does).
- **Breaker state is per process and lost on restart:** a few failed attempts after a deploy.
- A target that accepts connections and never answers costs one request up to 300 s, three times, before it is skipped.

## Rollback

Pystino 0.42.0 (migration 0095's column stays, unused).
