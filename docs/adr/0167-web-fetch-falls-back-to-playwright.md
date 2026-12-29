# ADR 0167: Web fetch falls back to the headless browser whenever one is deployed; the fetch-backend setting goes

- **Status:** Accepted (owner, 2026-12-20: "Shall we consider such policy when playwright fetch is available in the deployment, removing one knob?", then "Queue"). Built in Cerea PR [#745](https://github.com/paoloviviani/Cerea/pull/745) (merged 2026-12-21, released in Cerea 0.95.0).
- **Note, 2026-12-29:** the notice on the admin page shows only when the environment sets `FETCH_BACKEND`, and says it can be removed from `.env` (Cerea PR [#980](https://github.com/paoloviviani/Cerea/pull/980)). A value only an older admin page saved shows nothing there, because an administrator can do nothing about it. The boot warning is unchanged.
- **Amends:**
  - ADR 0079 (`web_fetch_structured`): its first condition, "the configured fetch backend is specifically `playwright`", becomes "a renderer is configured" (Decision 1). Its second condition, a recent successful liveness probe, stays.
- **Keeps unchanged:** ADR 0075 (`web_fetch` is in the gated set, with its domain approvals); the SSRF guard on both paths; the renderer's isolation (the kit's `fetch` profile, no published port, no credentials).
- **Related:** ADR 0144 (the Playwright browser engine with Cerea's gate in front, a different browser, untouched here); ADR 0155 (typed configuration: one key fewer).

## Context

Read on Cerea `main` (`cdaf65baf`, 2026-12-21).

**The setting.** `FETCH_BACKEND` takes `direct` (the default), `playwright` or `pystino`.
- Read by `configuredBackend()` in `src/lib/server/fetching/index.ts`; anything else reads as `direct`.
- Written at runtime by Administration → Fetching (`src/lib/components/admin/FetchSection.svelte`, `PATCH /api/v2/admin/fetching` → `config.set("FETCH_BACKEND", ...)`) when `ENABLE_CONFIG_MANAGER` is `true`; the stored value overrides the environment.
- Also read by: the tool list (`builtinTools/index.ts`: `render` is offered to `web_fetch`, and `web_fetch_structured` is offered, only with `playwright` and a reachable renderer); the per-turn probe in `runMcpFlow.ts`; the boot check in `hooks/init.ts`; the services probe in `services/probes.ts` (`fetch_browser`, `fetch_standby`, `fetch_down`); and the fetch-url route (`src/routes/api/fetch-url/+server.ts`, which loads a URL the user pasted or attached), which renders a response through `fetchPage` only when it is HTML and `configuredBackend() !== "direct"`, falls back to the raw bytes when rendering fails, and streams every other response unchanged.
- `pystino` is a stub that refuses every fetch with a message (`FetchBackendUnavailable`).
- Documented in Cerea's `docs/configuration.md` and `docs/browser.md`; set by the kit in `kit/compose.yaml` (`${FETCH_BACKEND:-direct}`), `kit/.env.example`, `kit/configure` (presets, `--fetch` and `--no-fetch`, a warning when `playwright` has no renderer), `kit/README.md` and `kit/tests/test_configure.py`.

**The fallback already exists, behind the setting.** With `playwright`, `fetchDirectFirst` reads a page directly first and renders it only when needed (shipped earlier; see the kit changelog "Pages are read directly first; the browser is the fallback"). The rule lives in `fetching/pageQuality.ts` and is pinned by `fetching/index.spec.ts`. With `direct`, there is never a browser step, even on a deployment whose renderer is running for other uses (the Mermaid and slide renderers read `PLAYWRIGHT_WS_ENDPOINT` directly).

So the setting now only decides whether a deployment that has a renderer uses it for pages that need it. Nobody wants "no" to that.

## Decision

1. **"Playwright is deployed" means `PLAYWRIGHT_WS_ENDPOINT` is set** (non-empty after trimming), the same test Mermaid and slides use. With it, every fetch is direct-first with the browser as the fallback. Without it, every fetch is direct only.
   - **The fetch-url route follows the same switch:** its condition `configuredBackend() !== "direct"` becomes "a renderer is configured". It keeps its own shape: only HTML goes through `fetchPage`, the raw bytes are served when rendering fails, and non-HTML responses are streamed as today.
2. **`FETCH_BACKEND` is removed,** with its admin control, its `PATCH` route and the `pystino` stub. Administration → Fetching becomes a status panel: the renderer configured or not, reachable or not, and that it is used as a fallback.
3. **The fallback rule is code, not a knob.** It is today's rule, written here so it can be reviewed:
   1. **The direct attempt** goes through the SSRF guard and the document handling, as for any fetch.
   2. **Never rendered:** a document (PDF, Office, epub), a feed, and any response that is not HTML (JSON, plain text).
   3. **Rendered when the direct HTML is not a real page** (`looksLikeRealPage` on the page's whole readable text, not only Readability's article):
      - under 600 readable characters (`MIN_REAL_PAGE_CHARS`); bot challenge pages ("checking your browser") fall here;
      - a known consent redirect host (`consent.google.com`, `consent.yahoo.com` and the others in `CONSENT_HOSTS`);
      - a consent notice or a "pay or accept" wall (`detectGate`: consent terms in several languages, counted, on short text only);
      - a JavaScript shell: an "enable JavaScript" phrase in under 2,000 characters, or a `<noscript>` page with under 1,500 characters of text and markup over 40 times the text.
   4. **Rendered when the direct attempt fails** with a status (for example a 403 bot wall, a 429, a 503), a timeout or a network error.
   5. **When rendering fails:** a thin direct page is returned rather than nothing; otherwise the site's own status error wins over a renderer error; otherwise the renderer's error.
   6. **Forced rendering:** the model's `render` option on `web_fetch`, offered only while the renderer answers its probe.
   7. **New:** when the renderer's cached probe (30 s, `probePlaywrightHealth`) says it is unreachable, the fallback is skipped and the direct result or error is returned at once, instead of waiting for a connect timeout (15 s). This is the one behaviour change in the rule.
   8. **The trailing-slash retry wraps the whole attempt** (`fetchPage`), not the direct read alone: when the direct-then-render attempt for a URL (steps 1 to 7) ends in a 403, 404 or 410 (`SLASH_RETRY_STATUSES`), the whole attempt, direct read and fallback included, runs once more with the path's trailing slash toggled. If that also fails, the original status is reported.
   A threshold change is a code change with a test, like any other.
4. **The SSRF guard applies to both paths,** as today: the direct path through the guarded fetch; the renderer through `isValidUrl` with internal networks blocked before it connects, and `assertSafeBrowserRequest` on every request the browser makes, redirects and subresources included.
5. **Approvals do not change.** The fallback reads the same URL the user or the domain approval already allowed for `web_fetch` (ADR 0075). It runs in the headless renderer of the `fetch` profile, which shows nothing to the user and keeps no session, not in ADR 0144's browser, so it asks nothing of ADR 0144's gate. Recommended as is: a second approval for the same page would add a card that protects nothing the first did not.

## Migration

- **`FETCH_BACKEND=playwright`, renderer configured** (the kit's `fetch` profile): no change in behaviour.
- **`FETCH_BACKEND=direct` or unset, renderer configured** (the renderer kept for Mermaid or slides, or an administrator who chose `direct`): pages that need a browser start being rendered. This is the intended change; the release notes say so.
- **`FETCH_BACKEND=playwright`, no renderer:** today every page that needs a browser fails or comes back thin; afterwards it is fetched directly, without an error about the missing renderer.
- **`FETCH_BACKEND=pystino`:** today every fetch is refused; afterwards fetches work directly.
- **The fetch-url route** (pasted or attached URLs): with a renderer configured and `FETCH_BACKEND=direct` or unset, its HTML responses start going through `fetchPage`, as for `web_fetch`; without a renderer, they are streamed raw, as `direct` does today. Its spec gains the two cases.
- **The warning.** When `FETCH_BACKEND` is found in the environment or in the stored configuration, Cerea logs one warning at boot ("`FETCH_BACKEND` is no longer read; the browser is used as a fallback whenever `PLAYWRIGHT_WS_ENDPOINT` is set") and the Fetching panel shows the same sentence. The stored value is left in place, not deleted, so a rollback reads it again.
- **The kit** stops writing `FETCH_BACKEND` (presets, `--fetch`, `--no-fetch`, `.env.example`, `compose.yaml`) and drops its warning about `playwright` without a renderer. `--no-fetch` must also clear `PLAYWRIGHT_WS_ENDPOINT` when it points at the kit's own renderer, otherwise the chat keeps trying a browser that is gone (Decision 3.7 keeps that cheap). An existing `.env` that still sets the key keeps working: the key is ignored.
- **Docs:** Cerea's `docs/browser.md` ("How a page is read", without the two-backend wording), `docs/configuration.md` (the row goes; `PLAYWRIGHT_WS_ENDPOINT`'s row says it turns on the fallback), `kit/README.md` and the kit changelog.

## Alternatives considered

- **Keep the setting, change its default to `playwright`.** Still a knob with one sensible value.
- **Render every page when a renderer exists.** Slower and heavier for the many pages that read fine directly; the direct-first rule was built to avoid that.
- **Narrow the failure case to 401, 403, 429 and 5xx.** A 404 is then not rendered. Not adopted now: today's rule renders on any failure, it is released and tested, and the renderer gives the same 404 at the cost of one browser context. Can be revisited with numbers.

## Consequences

- One deployment variable fewer and one admin control fewer; the renderer's presence is the only switch.
- Deployments that run a renderer but chose `direct` now use it for thin pages.
- `web_fetch_structured` and the `render` option follow the renderer's presence and reachability.
- Effort S, risk low: the rule and its tests exist; the change is where the switch is read, the admin page, the kit and the docs.
