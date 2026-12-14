# ADR 0140: Reconciling the ledger with the provider's bill

- Status: Proposed (draft for the owner to decide)
- Related: Pystino `docs/accounting-and-quotas.md` ("Reconciliation"), ADR 0027 (inference providers), ADR 0032 (provider plugins), ADR 0024 (billing periods).

## Context

The ledger (`usage_records`) records each request's cost. It prefers the provider's own per-response cost (`cost_source=provider_reported`) over the catalogue price. Reconciliation today compares those two per row, and only for rows that carry an `upstream_cost`.

On one router provider, for one day, the ledger was about 13% below the provider's dashboard. Nearly all rows were `provider_reported`. So the gap is not between our prices and the provider's: it is between what the provider says per response and what it bills. Likely causes, not yet confirmed:

- cached-token pricing that the per-response cost leaves out;
- models reported at 0;
- failed or cancelled requests that are billed but return no cost;
- service charges or tax added on the bill only.

Today nothing in the product can show or test any of this. Only the dashboard knows the bill.

## Research

Read on 2026-12-14. "Matches rows" means we can pair a bill line with our rows.

| Provider | Management / billing API found | Key it needs | Granularity | Currency | Matches rows |
|---|---|---|---|---|---|
| OpenRouter | `GET /api/v1/generation?id=` per request, with `total_cost` ([generation reference](https://openrouter.ai/docs/api-reference/get-a-generation)). Credits and analytics calls exist in the SDK docs: credits purchased and used, and `queryAnalytics` by day and model ([credits](https://openrouter.ai/docs/client-sdks/typescript/sdks/credits/README.md), [analytics](https://openrouter.ai/docs/client-sdks/typescript/sdks/analytics/README.md)). | Generation: a bearer key. Credits and analytics: a management key with scopes (`analytics:read`, etc.). | Per request; per day and model | USD (generation page); analytics currency not stated | By generation id (exact), or by day and model |
| Cortecs | `GET /manage/usage`, `GET /manage/balance`, `GET /manage/logs` on `api.cortecs.ai/v1` ([management API](https://docs.cortecs.ai/api/management-api.md)). Usage rows carry `total_price` and `total_cost` ("charged, including service charges and tax"), cache read/write tokens and prices. Logs carry `request_id` and per-attempt costs. | Management key; project-admin for most calls | Usage: hour to year buckets, grouped by model, provider, key, user, team. Logs: per request, but only the last 24 hours per call. | EUR | By day and model, or by request id for recent logs |
| OpenAI | `GET /v1/organization/costs`: daily buckets, grouped by `line_item`, `project_id`, `api_key_id`; each result has `amount` and `model` ([costs reference](https://developers.openai.com/api/reference/resources/organization/subresources/audit_logs/methods/get_costs)). | Admin key | Per day; group by project, key or line item | USD | By day and key or project; model may be present |
| Anthropic | `GET /v1/organizations/cost_report` (daily, by workspace or description, which parses to model) and `usage_report/messages` (1m/1h/1d, by model, key, with cached and uncached token counts) ([usage and cost API](https://platform.claude.com/docs/en/manage-claude/usage-cost-api.md)). A newer Usage and Cost Analytics API is recommended for new work, not read in detail. | Admin key (`sk-ant-admin...`), Console organisations only | Per day | USD (decimal strings) | By day and model. Priority Tier cost is not in the cost report. Data is about 30 minutes behind; a day appears only after it ends. |
| Eden AI | `GET /v3/manage/usage/` (daily to yearly), `/v3/manage/keys/{id}/usage/`, `/v3/manage/usage/requests/` (request logs, CSV export) ([monitor usage](https://www.edenai.co/docs/v3/how-to/cost-management/monitor-usage)). | Management key with `manage:read`; inference keys get 401 | Per day, key, feature, provider; per request in the logs | Not stated (examples show `$`) | By day; per request only if the logs expose an id (not confirmed). Cached 60 s; data starts 2026-09-03. |
| Mistral | `GET /v1/admin/usage` (month, year, workspace) on `api.mistral.ai`; a beta `POST /v1/admin/usage/query` was reported by a search result, not confirmed on the doc page ([usage metrics](https://docs.mistral.ai/admin/admin-api/usage-metrics)). | Admin key, Enterprise plans only | Per billing month, by category (chat, ocr, audio...), not by model | Returned in the response | Month and category only. Too coarse to explain a day. |
| Nebius | None found. Console usage tab and monthly invoices only ([billing](https://docs.tokenfactory.nebius.com/other-capabilities/billing-new.md)). | - | - | USD/EUR invoices | No |
| Tensorix | None found. Docs list `/v1/models` and `/v1/model/info` plus a billing page for payments ([docs](https://docs.tensorx.ai/)). | - | - | - | No |
| Melious | No usage or balance endpoint documented. Each chat, embeddings and rerank response carries `billing_cost`; a stream that ends early may lack it, and "an absent billing field is not a zero charge" ([pricing](https://melious.ai/docs/concepts/pricing)). Balance is on the web account page. | - | Per response only | Credits and energy | Only the per-response figure we already have |
| vLLM, SGLang, llama.cpp | No bill | - | - | - | - |

Where a cell says "not confirmed", I could not verify it from the docs I could read. The OpenRouter credits and analytics paths were read through SDK pages, not the REST reference, so the exact HTTP paths and response fields need checking before building. Mistral's beta endpoint and Anthropic's newer analytics API need the same check.

## Options

1. **Per-request lookup by generation id.** After each response, or in a batch, ask the provider for that request's cost. Only OpenRouter offers it (and Cortecs logs for the last 24 hours). Exact, but one call per request, and for OpenRouter it is largely the figure we already store as `provider_reported`. It would catch rows we recorded at 0, not hidden bill-level charges.
2. **Daily per-model pull from a usage or cost API.** Once a day, fetch the closed day's cost by model and compare it with our ledger for the same day. Works for Cortecs, OpenAI, Anthropic and Eden AI, and for OpenRouter analytics. This is the one that answers the owner's question, because it reads the bill side.
3. **Credit-balance delta.** Compare the fall in the provider's balance with our total over the same window. Available for Cortecs (`/manage/balance`) and OpenRouter (credits). Cheap, but it mixes in top-ups, other keys and timing, so it only gives a coarse alarm.
4. **Manual CSV import.** The owner pastes or uploads the provider's export. Works for every provider with a dashboard, including Nebius, Tensorix and Melious, but needs a person.

## Decision (proposed)

Build option 2 as the main path, with option 4 as the fallback for providers without an API. Options 1 and 3 are not part of v1.

1. **Billing connector, optional, per provider row.** A provider row may carry a second secret, the management key, plus a connector kind (`cortecs`, `openai`, `anthropic`, `openrouter`, `eden`). No connector, no comparison, and nothing else changes.
2. **Daily job.** Once a day, after the UTC day closes (Anthropic only publishes a day after it ends), the job pulls the previous days' cost by model and writes `provider_bill`:
   - columns: provider row, day (UTC), model, cost, currency, source, fetched_at, and the raw token counts where the API gives them, including cached tokens;
   - it re-pulls the last few days each time, because providers revise late data (Eden AI says settlement differences arrive later);
   - one row per day and model, replaced on re-pull.
3. **Console, Reconciliation page.** For each day and model: ledger cost, bill cost, the gap in money and percent. A hint beside a gap, computed from our own rows:
   - share of that model's tokens that were cached;
   - requests recorded at 0 for that model;
   - error or disconnected requests that day;
   - "bill includes tax or service charge" where the API says so (Cortecs `total_cost` vs `total_price`).
   The hints say what is likely, not what is proven.
4. **Currency.** The ledger's currency and the bill's can differ. Show both, and compare only like with like. Converting USD to EUR is out of scope for v1; show "not comparable" instead.
5. **No effect on enforcement.** The bill data never changes `cost`, quotas, budgets or routing. It is read-only evidence.
6. **Matching is by day and model.** The `reconciliation` section of `accounting-and-quotas.md` is extended to say that the existing per-row check and this per-day check are different checks.

## Security

- A management or admin key can do far more than an inference key: create keys, change budgets, read other members. Treat it as the more sensitive secret.
- Ask for the least privilege each provider offers: Eden AI `manage:read`; OpenRouter a custom key with only `analytics:read` (and `activity:read`); Cortecs a management key (its docs say many calls need project-admin, so the narrowest usable role must be tested); OpenAI and Anthropic admin keys have no read-only variant that I could confirm, so say so in the setup text. Mistral needs an Enterprise admin key.
- Store it encrypted, like other provider secrets, in a separate field from the inference key. It is never sent on inference requests, never logged, never shown after saving, and never returned by any API.
- The connector only issues GET requests against a fixed per-kind list of endpoints. No user-supplied URL.
- Setting or changing it is an admin action and is audited.
- Rotation: a failed pull shows "connector key rejected" in the console, not a silent gap.

## Out of scope

- Reading invoices, taxes, or payments; filing disputes.
- Per-request lookup and balance checks (options 1 and 3).
- Currency conversion.
- Self-hosted providers, which have no bill.
- Per-user or per-team reconciliation: it would need provider-side keys per user.
- Changing how cost is computed because of a gap. If the owner wants a correction factor, that is a separate decision.

## Rollout order

1. **Cortecs.** It is where the gap was seen; it has EUR, a daily per-model grouping, cache token counts, a charged total and a balance call.
2. **OpenRouter**, via analytics by day and model (after checking the REST path and fields). Its per-generation call could later back option 1.
3. **Anthropic** and **OpenAI**: both solid daily APIs, both need admin keys, both bill in USD.
4. **Eden AI**, once we confirm what its request logs and currency expose.
5. CSV import for **Mistral** (its API is monthly), **Nebius**, **Tensorix**, **Melious**.

## Open questions for the owner

1. Is "ledger against bill, per day and model, with hints" enough, or do you want per-request matching where it exists (OpenRouter, Cortecs logs)?
2. Are you willing to hold admin keys for OpenAI and Anthropic in the gateway, given they cannot be limited to read-only? Or CSV only for those two?
3. If the gap is real and steady (for example cached tokens not priced in the per-response figure), should the ledger be corrected going forward, or only reported?
4. Should the comparison be visible to every admin, or only the owner?
5. A gap threshold that raises an alert, or console only for now?
6. Which gap explanation do we test first? Suggest a Cortecs day pulled by hand to confirm the cause before building the job.
