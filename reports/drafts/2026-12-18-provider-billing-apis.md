# Provider billing and usage APIs: input for Pystino spend reconciliation

Date: 2026-12-18. Status: draft research, docs survey only (no code changed, no keys used, nothing tested against a live API).

Goal: compare Pystino's ledger (`usage_records`: tokens, `cost`, `computed_cost`, `upstream_cost`, `cost_source`) with what each upstream provider actually billed.

Legend: **[V]** read in the provider's official docs on 2026-12-18; **[U]** unverified (secondary source, inferred, or the page did not say). "Not documented" means the docs page I read is silent, not that the feature is absent.

## 1. What Pystino has today (repo facts)

- `UsageRecord` stores the request's `cost`, `computed_cost`, `upstream_cost` (+ currency, + verbatim `upstream_cost_details`), `cost_source`, `upstream_model`, `upstream_provider`. It does **not** store the provider's response id (`chatcmpl-...`, `gen-...`, `msg_...`) nor the provider's response request-id header. A grep for `upstream_request_id`, `response_id` and `generation_id` finds nothing.
- Pystino already sends its own `x-request-id` upstream on every call (`upstream.py`, comment: "Helps correlate our ledger with a provider's own logs when reconciling a disputed bill"). Whether each provider echoes or indexes it is below.
- Plugins that read a per-request cost (`read_reported_cost`): OpenRouter (`usage.cost`, `usage.cost_details`), Cortecs (`usage.cost`, integer micro-EUR), Melious (`billing_cost.credits`, EUR), Pystino plugin (`usage.cost` + `usage.cost_currency`). Anthropic returns nothing (own prices). Eden AI deliberately does not read its top-level `cost`. OpenAI, Mistral, Nebius, Tensorix: own prices.
- `reporting.py` already has a "drift" comparison of provider-reported versus computed cost, per provider. That is a self-consistency check (our price table versus their per-response figure), not a comparison with the provider's bill. Reconciliation as asked is the second, independent check.

## 2. Per-provider findings

### OpenAI
1. **Usage/cost API [V]:** `GET /v1/organization/usage/{completions,embeddings,audio_speeches,audio_transcriptions,code_interpreter_sessions,...}` and `GET /v1/organization/costs`. Auth: an **admin key** (`Authorization: Bearer $OPENAI_ADMIN_KEY`). Usage: `bucket_width` 1m/1h/1d (default 1d), filters `project_ids`, `api_key_ids`, `user_ids`, `models`, `group_by` project_id/user_id/api_key_id/model. Costs: **1d only**, `limit` 1 to 180, filters `project_ids`, `api_key_ids`, `line_items`, `model_families`, `group_by` project_id/line_item/api_key_id/model_family/api_source. Cost amounts: `{value, currency}` (lowercase ISO-4217, "usd"). Batch 24h window and legacy Flex scheduling are not in costs results. Source: <https://developers.openai.com/api/reference/resources/organization/subresources/audit_logs/methods/get_costs>, <https://developers.openai.com/api/reference/resources/organization/subresources/audit_logs/subresources/usage>.
   - Latency until data appears: not documented in the API reference [U]. The help centre says recent activity may not show immediately [V via search summary]: <https://help.openai.com/en/articles/20001072-exporting-monthly-usage-details-from-the-api-usage-dashboard>.
   - History: the dashboard export covers up to one year back, 31-day files [V via search summary, same help article family]; API history depth not documented [U].
   - Caveat: a community post reports `/v1/organization/costs` returning 404, probably with a non-admin key [U, inference]: <https://community.openai.com/t/v1-organization-costs-returning-404/1365618>.
2. **Per-request cost [V]:** none. Responses carry tokens only; OpenAI does not return a charge. Pystino bills from its own price table (cost_source own prices).
3. **Matching key:** per-request lookup is not available through the API. The `id` (`chatcmpl-...`) and `x-request-id` header exist but are for support, not for a cost lookup [U, no official doc found tying them to billing]. Realistic grain: per day x project x api_key_id x model/line_item (line items like `<model>, input_tokens`).
4. **Exports [V]:** the Usage dashboard exports "Activity" (grouped by project, user, API key, model, batch, service tier) and "Cost" (recommended: group by line item, 1-day intervals, CSV, UTC); the page does not say whether Activity rows are request-level: <https://help.openai.com/en/articles/20001072-exporting-monthly-usage-details-from-the-api-usage-dashboard>.
5. **Rate limits / permissions:** Admin key needs an organization owner; an admin key can manage keys, projects and members, so it is high-risk for a gateway to hold [V in general: <https://developers.openai.com/api/reference/resources/admin>; exact scopes U]. Rate limit for these endpoints: not documented [U].

### Anthropic
1. **Usage/cost API [V]:** legacy `GET /v1/organizations/usage_report/messages` and `GET /v1/organizations/cost_report`; newer beta `GET /v1/organizations/analytics/usage` and `/analytics/cost` (header `anthropic-beta: analytics-usage-cost-2026-08-24`). Auth: Admin API key (`sk-ant-admin01-...`, header `x-api-key`) or OAuth `org:admin`, or a personal/service-account key scoped to the organization; workspace-scoped keys do not work. Not available to Team plan or individual Console accounts. Granularity: usage 1m/1h/1d; cost **1d only**; group by api_key_id, workspace_id, model, service_tier, context_window, inference_geo, speed (cost: workspace_id, description). Currency: USD, decimal strings. Sources: <https://platform.claude.com/docs/en/manage-claude/usage-cost-api>, <https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api>.
   - Freshness: usage "typically within about 30 minutes", buckets only after they end; cost per UTC day after the day ends (legacy API). The beta analytics API says typically within 4 hours, up to 24 h, values can change later, and every response has `data_refreshed_at`.
   - History: analytics API `starting_at` from 2026-01-01 and within the last 365 days, at most 31 days per request. Legacy: limits per granularity (1d: max 31 buckets).
   - Rate: polling once per minute is supported for sustained use.
   - Gaps: **Priority Tier costs are not in the cost endpoint** (use the usage endpoint's `service_tier=priority`); code execution is in cost but not usage; Console playground usage has `api_key_id` null; default workspace has `workspace_id` null.
2. **Per-request cost [V]:** none (Pystino's plugin returns nothing, consistent).
3. **Matching key:** every response has a `request-id` header (`req_...`) and message `id` (`msg_...`), documented for support ("include this ID"): <https://platform.claude.com/docs/en/api/errors>. Neither is returned by the usage/cost APIs, so no per-request match. Grain: day x model x api_key_id (x workspace x service_tier).
4. **Exports:** Console Usage and Cost pages; the API is the intended reconciliation route ("Match internal records with Anthropic billing") [V].
5. **Permissions:** Admin API key is organization-wide and can manage keys and members; high-risk. The docs allow an org-scoped personal or service-account key instead, which is the lower-risk option to ask about [V, but what a service account may do is U].

### OpenRouter
1. **Usage/cost API:**
   - `GET /api/v1/generation?id=<gen-id>` [V]: per-request lookup. Fields: `total_cost`/`usage` (USD), `cache_discount`, `upstream_inference_cost` (BYOK), `tokens_prompt/completion`, `native_tokens_*`, `provider_name`, `upstream_id`, `model`, `created_at`, `request_id`, `is_byok`, `workspace_id`, `provider_responses` (fallback attempts). Auth: bearer API key (a management key returns 403 for lacking permission). Retention and latency until available: not documented [U]. Source: <https://openrouter.ai/docs/api-reference/get-a-generation>.
   - `GET /api/v1/activity` [V]: daily usage and spend grouped by model endpoint, last 30 completed UTC days, **management key**, optional `date` and `api_key_hash` filter: <https://openrouter.ai/docs/guides/features/activity.md>, plus the search summary of <https://openrouter.ai/docs/api/api-reference/analytics/get-user-activity>. Beta `POST /api/v1/analytics/query` (management key) [V, secondary summary].
   - `GET /api/v1/credits` [V]: balance, management key or org-admin personal key: <https://openrouter.ai/docs/api-reference/overview>.
2. **Per-request cost [V]:** `usage.cost` (credits, USD) and `usage.cost_details` in every response; stream: final chunk. Pystino already parses it (`plugins/openrouter.py`, authoritative).
3. **Matching key [V]:** the response `id` is the generation id and works with `/generation`: <https://openrouter.ai/docs/api-reference/overview>. Pystino does not store it today (gap).
4. **Exports:** Explore/activity exports CSV or PDF (aggregates); per-request traces via Broadcast to observability destinations including S3 and warehouses [V]: <https://openrouter.ai/docs/guides/features/broadcast/overview>.
5. **Permissions:** `/generation` needs only the same key that made the call (low risk). Activity and credits need a management key (can manage keys; high-risk, but OpenRouter documents workspace-scoped management keys [V via search summary]).

### Mistral
1. **Usage/cost API [V]:** Admin API at `https://api.mistral.ai/v1/admin`, `GET /usage` with optional `month`, `year`, `workspace_id`; returns consumption by category (chat, ocr, audio, vibe_code) with `start_date`, `end_date`, `currency`. Auth: Admin key in `x-api-key`; **enterprise plans only**, not self-serve; normal keys rejected. No documented model or API-key filter, no daily granularity (monthly), latency, history depth, or currency value [U]. Source: <https://docs.mistral.ai/admin/admin-api/usage-metrics>. Admin Console usage page (Admin Panel, API, Usage) shows cost per day and per model [V via search summary]: <https://docs.mistral.ai/admin/billing-usage/billing.md>. A beta billing endpoint returns budgets for the period [V via search summary].
2. **Per-request cost:** none read by Pystino; not documented as returned [U].
3. **Matching key:** none documented. Per-month (workspace) aggregates only.
4. **Exports:** a CSV export in the console is suggested only by a third-party mockup [U]; ask the account team.
5. **Permissions:** Admin key (enterprise). Risk as for other admin keys.

### Cortecs
1. **Usage/cost API [V]:** Management API with `GET /manage/usage`, `GET /manage/logs`, `GET /manage/balance`; bearer **management key** (JWT format). Spec: <https://docs.cortecs.ai/openapi/management-api.yml>, list at <https://docs.cortecs.ai/api/management-api>.
   - `/manage/usage`: `from`, `until`, `bucket` (1h, 1d, 1w, 1M, 1Y), `group_by` team_id/user_id/key_name/model/provider, `byok` filter; cost fields in EUR (`total_cost` = amount charged incl. service charge and tax). No request id. Whether it needs an admin: security block not visible in what I read [U].
   - `/manage/logs`: traces with `request_id` (UUID), attempts (provider, model, tokens, key_name) and `cost`, `base_cost`, `service_cost`, `tax_*` (EUR, nullable); lookback `range` **max 24 hours**; non-admin keys see only their own logs [V].
   - `/manage/balance`: project balance, needs a management key of a project admin [V].
2. **Per-request cost [V in plugin docs]:** `usage.cost` integer micro-EUR plus `cost_details`, parsed by Pystino; Cortecs rounds each component up to a whole micro-EUR (from `plugins/cortecs.py`).
3. **Matching key:** `/manage/logs` has `request_id`. Whether it equals what we send as `x-request-id` or a response header is **not documented** [U]; Pystino knows `x-cortecs-provider` and `x-cortecs-model` response headers only. Test needed. Grain otherwise: hour or day x key_name x model x provider.
4. **Exports:** invoices and balance in the web console Billing page [V]: <https://docs.cortecs.ai/web-console/billing> (linked from the admin quickstart). CSV not documented [U].
5. **Permissions:** management key; logs for a non-admin key cover only that user's own requests, which suits a per-request check of our own key's traffic.

### Eden AI
1. **Usage/cost API [V]:** `GET /v3/manage/usage/` (time series per API key; `group_by=user`), `GET /v3/manage/keys/{key_id}/usage/`, `GET /v3/manage/usage/requests/` (request logs), `.../requests/{request_id}/` and `.../attempts/`, `.../requests/export/` (CSV up to 100,000 rows, 20 exports/hour per key). Auth: **management key** `mgmt-eden-...` with scope `manage:read` (inference keys get 401). `begin`/`end` as dates, `step` 1 daily to 4 yearly, window max 366 days, data before 2026-09-03 not available; filters feature, provider, `billing` (`eden` default managed keys, `own_keys`, `all`), key_id, user. Responses cached 60 s. Source: <https://www.edenai.co/docs/v3/general/monitoring.md>, <https://www.edenai.co/docs/v3/general/request-logs.md>. Currency: examples in dollars, code not stated [U]. Request-log retention not stated [U].
2. **Per-request cost [V]:** top-level `cost` (USD, observed per plugin notes) on a chat response; request log has `cost` per request. Pystino deliberately does not read it (rounding, not in `usage`); it bills from configured prices.
3. **Matching key:** `request_id` in the logs. Whether the response returns it or echoes our `x-request-id` is not documented [U]; the chat response `id` is something to check.
4. **Exports:** request CSV export (above) and monthly Usage Statements as PDF plus CSV: <https://www.edenai.co/docs/v3/general/usage-statements.md> [V, format of columns not stated].
5. **Permissions:** management key with read scope only (`manage:read`), so a read-only key can be issued: low-to-medium risk.

### Melious
1. **Usage/cost API:** no HTTP usage/billing endpoint found in the docs I could read [U]. The CLI documents `melious usage history` (limit, product, model filters) and `melious usage keys` (per key requests, tokens, credits), which implies a backing API that is not in the API reference pages I read: <https://melious.ai/docs/cli/usage>. Ask Melious for the endpoint. The docs host named in the code comments is melious.ai; `docs.melious.ai` does not resolve.
2. **Per-request cost [V]:** `billing_cost` on every non-streamed response (`energy`, `credits` = EUR equivalent, `paid_with` = energy/credits/mixed/pool/concurrency/free; decimals as strings); on a stream it is on the final usage chunk and is omitted if the stream fails or ends without billing metadata: <https://melious.ai/docs/reference/chat-completions>. Pystino parses `credits` as EUR. Note `paid_with` (free, pool, concurrency) means the "cost" is not always cash spent; worth storing.
3. **Matching key [V]:** body parameter `request_id` (your own correlation id; generated if omitted) and `X-Request-ID` response header; the completion `id` is `chatcmpl-...`. If Pystino sends `request_id` in the body it gets a ledger-to-provider key for free (not done today; Pystino sends the header only).
4. **Exports:** pricing page documents balances and `paid_with`: <https://melious.ai/docs/concepts/pricing>; invoice or CSV export not found [U].
5. **Permissions:** unknown [U].

### Nebius Token Factory
1. **Usage/cost API:** none documented for Token Factory. Usage is shown on the Usage tab of the Organisation page (filters region, project, service, product); invoices monthly, in **USD**: <https://docs.tokenfactory.nebius.com/other-capabilities/billing-new.md> [V]. Nebius platform billing has a **FOCUS 1.2 CSV export** (console Billing, Export; CLI `nebius billing v1alpha1 one-time-export create`; periodic export hourly to an Object Storage bucket): <https://docs.nebius.com/signup-billing/usage/export>, <https://docs.nebius.com/signup-billing/usage/focus-fields.md> [V via search summary]. Whether Token Factory usage appears in that export is **not confirmed** [U].
2. **Per-request cost:** none read; own prices. Not documented as returned [U].
3. **Matching key:** none documented. Aggregates by day (export) or month (invoice).
4. **Exports:** FOCUS CSV (above, if applicable) and monthly invoice.
5. **Permissions:** console role; export to a bucket needs Nebius IAM [U].

### Tensorix
1. **Usage/cost API:** none found. The docs site has a Credit & Billing page (<https://docs.tensorx.ai/billing.md>, not read in full) and a dashboard at the app host; nothing about a usage API, request ids or exports was found [U]: <https://docs.tensorx.ai/>.
2. Per-request cost: none documented [U]. 3. Matching key: none [U]. 4. Exports: unknown, ask support. 5. Permissions: unknown.

### Pystino to Pystino (ADR 0145)
1. **Usage API:** the upstream gateway's own admin reporting (`/v1/admin/...` group usage reports) needs a console admin; a plain key can read `GET /v1/pystino/usage` which returns that caller's own quota rules and spend (its own key's user), from `routers/pystino.py` in this repo. It is per-user aggregate, not per request.
2. **Per-request cost [V, repo]:** every response to an authenticated caller carries `usage.cost` and `usage.cost_currency`; the plugin bills from it (authoritative).
3. **Matching key:** our `x-request-id` is sent; whether the upstream gateway records it on its `usage_records` and exposes it is something to test against the upstream (it is the same codebase: `request_id_header` setting exists in config). Because both ends are Pystino, the two ledgers can be compared per request if the upstream exposes a usage listing by request id to the key holder (not found in this survey [U]).
4. Exports: the upstream operator's admin reports.
5. Permissions: a normal user key suffices for per-request cost (already in the response); aggregate comparison needs either `/v1/pystino/usage` or an admin.

### Self-hosted llamacpp, sglang, vllm
No bill, no usage API: the cost is our own estimate (or zero). Nothing to reconcile. For GPU rental there could be a hosting invoice, outside this feature.

## 3. Summary table

| Provider | Usage/cost API | Auth | Finest grain | Per-request cost in response | Matching key | Reconciliation class |
|---|---|---|---|---|---|---|
| OpenAI | yes, `/v1/organization/usage/*`, `/costs` | admin key | day (costs), minute/hour/day (usage) x project x api_key_id x model/line_item | no | none usable | B daily aggregate |
| Anthropic | yes, `usage_report`, `cost_report`, beta `analytics/*` | admin key (or org-scoped personal/service key) | day (cost), minute (usage) x api_key_id x workspace x model x tier | no | `request-id`/`msg_` exist, not queryable | B daily aggregate |
| OpenRouter | yes, `/generation?id=`, `/activity`, `/credits` | normal key for `/generation`; management key for rest | **per request** (generation); day x model endpoint | yes, `usage.cost` | response `id` = generation id | A per-request exact, plus B as a total check |
| Mistral | partial, `/v1/admin/usage` | admin key, enterprise only | month x workspace x category | not documented | none | B monthly aggregate (only if enterprise), else C |
| Cortecs | yes, `/manage/usage`, `/manage/logs` | management key | hour/day x key x model x provider; per request in logs (24 h window) | yes, `usage.cost` (micro-EUR) | `request_id` in logs (link to ours untested) | A per-request (needs test) plus B |
| Eden AI | yes, `/v3/manage/usage*`, request logs, CSV export | management key `manage:read` | per request (logs); day x key | `cost` in response, not read by Pystino | `request_id` (response echo untested) | A per-request (needs test) plus B |
| Melious | not found in API docs (CLI exists) | unknown | unknown | yes, `billing_cost` | `request_id` body param / `X-Request-ID` | A once an endpoint is found; today C (per-response only) |
| Nebius Token Factory | no API; console usage, FOCUS CSV (unconfirmed for Token Factory), monthly invoice | console | day (export) / month (invoice) | no | none | B via CSV, else C monthly invoice |
| Tensorix | none found | n/a | n/a | no | none | C, invoice by hand |
| Pystino upstream | own `/v1/pystino/usage`; admin reports | user key / admin | per user aggregate; per request if upstream exposes ids | yes, `usage.cost` + currency | our `x-request-id` (test) | A (test) plus B |
| llamacpp, sglang, vllm | n/a | n/a | n/a | n/a | n/a | no bill |

## 4. Proposed design

Three classes, one table.

**A. Per-request exact match** (OpenRouter; likely Cortecs, Eden AI, Melious, Pystino upstream)
- Store per request, new nullable columns on `usage_records`: `upstream_request_id` (provider response id) and `upstream_request_id_source` (which header or field). Capture at response time from: OpenRouter `id`, Melious `X-Request-ID` and send `request_id` in the body, Cortecs/Eden response id or echoed header (to be tested), Anthropic `request-id`, OpenAI `x-request-id` and body `id` (stored even for class B providers, because they are the evidence when a bill is disputed and cannot be recovered later: same reasoning as the existing comment on `own_search_backend`).
- Reconcile job: for a sample (or all rows with `cost_source = provider_reported` and a stored id) call the lookup (`/generation`, `/manage/logs`, `/v3/manage/usage/requests/{id}/`), compare `total_cost` with `cost` (after currency conversion per `cost_fx_rate`), store the result in a new `reconciliation_checks` table (provider, key, window, our total, their total, difference, row count, verdict, checked_at). Tolerances per provider (Cortecs rounds up per component to a micro-EUR).
- Latency: wait for a settle window per provider (unknown for OpenRouter and Cortecs; measure), then retry; 24 h max lookback on Cortecs logs forces a job at least daily.

**B. Daily (or monthly) aggregate per model and key** (OpenAI, Anthropic, OpenRouter activity, Cortecs/Eden usage, Mistral enterprise, Nebius export)
- Aggregate our side by UTC day x upstream key x model (we need the provider-side key id mapped to our provider credential: a one-time mapping field on the provider row, e.g. Anthropic `api_key_id`, OpenAI project and key id).
- Compare per closed UTC day, only for days older than the provider's settle window (Anthropic cost: next day; analytics API up to 24 h; OpenAI: not documented, use 48 h as a working assumption [U]). Report differences above a tolerance, not exact equality: prices, caching tiers, Priority Tier (Anthropic), Batch, and web search line items will not all map 1:1 to our rows.
- Unmatched buckets are findings in themselves: spend on a provider key that our gateway did not make (someone using the key directly), which is arguably the most valuable result.

**C. Not possible** (Tensorix, Melious today, Nebius if the export excludes Token Factory, Mistral without enterprise): document it, show only our figure with "no provider data", and offer a manual monthly import (CSV or typed invoice total) compared per month.

Cross-cutting:
- Credential for the reconciler is separate from the inference credential and kept as a distinct "billing credential" on the provider (read-only where possible). Several are org-admin keys that can manage members and keys (OpenAI admin, Anthropic Admin, OpenRouter management); prefer the narrowest alternative (Anthropic org-scoped service-account key, Eden `manage:read`, Cortecs non-admin key for own logs, OpenRouter workspace-scoped management key) and make the feature opt-in.
- Currency: store theirs and ours in native currency, compare natively; OpenAI/Anthropic/OpenRouter USD, Cortecs/Melious EUR, Nebius invoices USD.
- Free or pooled usage: Melious `paid_with`, OpenRouter free models, BYOK (`upstream_inference_cost`) must be excluded or labelled so they do not show as drift.
- A privacy note: lookups return metadata and cost, not prompts (Eden states bodies are excluded from the Management API); do not request log bodies.

## 5. Keys the owner would need to provide to test (not requested here)

| Provider | What to test with | Minimum |
|---|---|---|
| OpenAI | Admin key of an organization that has spent on a known project; the project and API key ids | Admin key, read use only |
| Anthropic | Admin API key, or an org-scoped service-account key; an organization (not Team plan, not individual Console) | Admin credential |
| OpenRouter | A normal key (for `/generation`) plus a management key (for `/activity`, `/credits`); a few request ids | Both; start with normal key only |
| Mistral | Enterprise admin key; if no enterprise plan, test is impossible | Enterprise only |
| Cortecs | A management key (admin if possible) and a normal key's traffic from the last 24 h | Management key |
| Eden AI | Management key with `manage:read`; confirm whether chat responses return a `request_id` | Management key |
| Melious | A normal key and a question to support for the usage endpoint behind `melious usage` | Normal key plus vendor answer |
| Nebius | Console access to Billing, Export to see whether Token Factory lines appear | Console login, not an API key |
| Tensorix | A normal key and a console login to read the billing page | Console login |
| Pystino upstream | A normal user key on the other gateway, plus an admin view of its ledger to check that our `x-request-id` is stored | User key, admin read |

Open questions to settle with a live test: (1) does each provider echo or index our `x-request-id` (Cortecs, Eden AI, Melious header versus body, OpenRouter, OpenAI); (2) settle time of each lookup; (3) whether Nebius Token Factory appears in the FOCUS export; (4) whether Mistral exposes per-model data in `/usage`.

## 6. Sources (official unless marked)

- OpenAI: <https://developers.openai.com/api/reference/resources/organization/subresources/audit_logs/methods/get_costs>; <https://developers.openai.com/api/reference/resources/organization/subresources/audit_logs/subresources/usage>; <https://help.openai.com/en/articles/20001072-exporting-monthly-usage-details-from-the-api-usage-dashboard>; community (not official): <https://community.openai.com/t/v1-organization-costs-returning-404/1365618>
- Anthropic: <https://platform.claude.com/docs/en/manage-claude/usage-cost-api>; <https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api>; <https://platform.claude.com/docs/en/api/errors>
- OpenRouter: <https://openrouter.ai/docs/api-reference/get-a-generation>; <https://openrouter.ai/docs/api-reference/overview>; <https://openrouter.ai/docs/guides/features/activity.md>; <https://openrouter.ai/docs/guides/features/broadcast/overview>
- Mistral: <https://docs.mistral.ai/admin/admin-api/usage-metrics>; <https://docs.mistral.ai/admin/billing-usage/billing.md>
- Cortecs: <https://docs.cortecs.ai/api/management-api>; <https://docs.cortecs.ai/openapi/management-api.yml>; <https://docs.cortecs.ai/llms-full.txt>
- Eden AI: <https://www.edenai.co/docs/v3/general/monitoring.md>; <https://www.edenai.co/docs/v3/general/request-logs.md>; <https://www.edenai.co/docs/v3/general/usage-statements.md>
- Melious: <https://melious.ai/docs/reference/chat-completions>; <https://melious.ai/docs/cli/usage>; <https://melious.ai/docs/concepts/pricing>
- Nebius: <https://docs.tokenfactory.nebius.com/other-capabilities/billing-new.md>; <https://docs.nebius.com/signup-billing/usage/export>
- Tensorix: <https://docs.tensorx.ai/>
- Pystino repo (internal facts): `apps/gateway/src/gateway/models.py` (UsageRecord), `plugins/*.py`, `upstream.py`, `reporting.py`, `routers/pystino.py`.
