# ADR 0163: Maintained libraries for the OAuth and OIDC protocol code

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them").
  - galopin: built in Cerea PR [#742](https://github.com/paoloviviani/Cerea/pull/742) (merged 2026-12-21).
  - Cerea: MCP OAuth on the SDK's `auth()` in PR [#751](https://github.com/paoloviviani/Cerea/pull/751), `openid-client` 6 in PR [#752](https://github.com/paoloviviani/Cerea/pull/752) (both merged, released in Cerea 0.95.0).
  - Pystino: the Authlib swap was assessed and not adopted; the security tests are pinned in Pystino PR [#128](https://github.com/paoloviviani/Pystino/pull/128) (merged 2026-12-21).
  - Cerea: MCP OAuth on `auth()` in Cerea PR [#751](https://github.com/paoloviviani/Cerea/pull/751) and `openid-client` 6 in Cerea PR [#752](https://github.com/paoloviviani/Cerea/pull/752) (both merged 2026-12-21, released in Cerea 0.95.0).
- **Related:**
  - ADR 0011 (OIDC for the management API);
  - ADR 0064 (the chat is the OAuth client for MCP connectors);
  - ADR 0102 (local connectors, whose OAuth runs on the machine);
  - backlog G21, P62, C343 and C320.
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 6.
- **Verified against:** Cerea `origin/main` `cdaf65b` and Pystino `origin/main` `82e129a`, on 2026-12-21. Licences and versions were read from the package registries on 2026-12-21.

## Context

OAuth and OIDC client code was written by hand in three places, each next to a maintained library that does the same protocol work:
- **galopin.** `agent/oauth.go` covered discovery, PKCE, loopback, device flow and refresh. `golang.org/x/oauth2` was already in `agent/go.mod` (v0.34.0) through the MCP Go SDK.
- **Pystino.** `apps/gateway/src/gateway/oidc.py` (2,245 lines) does discovery, PKCE, code exchange and device flow on an injected `httpx.AsyncClient` (`OIDCClient.__init__(settings, http)`), with joserfc for ID tokens. `_ID_TOKEN_ALGORITHMS` is an explicit allowlist.
- **Cerea MCP connectors.** `src/lib/server/mcp/oauth.ts` (380 lines) does RFC 7591 registration, PKCE S256, the RFC 8707 resource indicator, the code exchange and refresh. Every outbound call goes through `ssrfSafeFetch`. Provider habits live in `mcp/providerQuirks.ts`: Google's `access_type=offline` and `prompt=consent`, and no `resource` sent to Google.
- **Cerea's own sign-in** uses `openid-client` (`src/lib/server/auth.ts`). The lock file has 5.7.1. Its `custom.http_options` hook adds forwarded headers (`oidcBackchannel.ts`). The registry's current version is 6.9.1 (MIT).

## Decision

1. **galopin uses `golang.org/x/oauth2`** (BSD-3-Clause, the Go Authors' licence).
   - **What the library now does:**
     - PKCE (`GenerateVerifier`, `S256ChallengeOption`, `VerifierOption`);
     - the authorization URL;
     - the code exchange;
     - refresh through `Config.TokenSource`.
   - **What stays custom, on purpose:**
     - **Discovery.** x/oauth2 has none.
     - **The device authorization request and its poll loop** (`agent/device.go`). x/oauth2's `DeviceAccessToken` polls on its own timer: it does not honour `Retry-After` or back off on 429 or 5xx, offers no clock hook for tests, and ends the wait on the first non-standard error. `Config.Exchange` cannot send a `device_code` grant without a stray empty `code` field. The custom loop keeps `Retry-After`, backoff and context cancellation.
   - Errors keep their typed form (`oauth2Error`, with status and `Retry-After`), so callers branch on codes, not strings.
2. **Pystino keeps its own protocol code and joserfc** (BSD-3-Clause, 1.8.0), the library Authlib itself now builds on. Authlib was assessed and rejected:
   - **Its httpx integration targets httpx2.** Authlib 1.9.12 (BSD-3-Clause) `integrations/httpx_client/_compat.py` imports `httpx2`, falls back to `httpx`, and emits a deprecation warning in that case. Pystino is on `httpx>=0.28`.
   - **It cannot share the injected client.** Its client classes would replace `OIDCClient`'s injected `httpx.AsyncClient` rather than use it. That client is how `oidc.py` gets its timeouts and test transport. This point comes from the assessment made for PR 128. That PR's commits do not state it, and it was not re-derived here.
   - **`authlib.jose` is deprecated** "in favour of joserfc" (`authlib/jose/__init__.py`, removal at 2.0.0), and Authlib 1.9.12 requires `joserfc>=1.6.8`. Pystino already uses joserfc directly.
   - **Instead, the behaviour is pinned.** `apps/gateway/tests/test_oidc_id_token_security.py` (PR 128) pins issuer, audience, expiry, the algorithm allowlist (PS256 and ES384 accepted, ES512 and HS256 refused, each shown to fail under its mutation), key rotation and the PKCE request. Any future protocol change must keep these tests green.
3. **Cerea's MCP connector OAuth moves to the MCP TypeScript SDK's `auth()`.**
   - **The flow:** an `OAuthClientProvider` backed by Cerea's per-user storage (`mcpOauthPending`, `mcpTokens`, sealed with `secretBox`), with `fetchFn: ssrfSafeFetch`.
   - **The quirks map onto provider hooks:**
     - `validateResourceURL` can return `undefined` to omit `resource` for Google;
     - the extra Google parameters go on the authorization URL before `redirectToAuthorization`.
   - **Package correction.** `auth()`, `OAuthClientProvider` and `AuthOptions.fetchFn` are exported by **`@modelcontextprotocol/client`** (2.6.0 in `package-lock.json`, Apache-2.0), which is already in the manifest. Cerea's server code imports that package, not `@modelcontextprotocol/sdk`. Backlog C343 says to add `@modelcontextprotocol/sdk`; that is not needed for this change.
     - The unlisted `@modelcontextprotocol/sdk` that C320 found is imported in `browser-runtime/` (whose own `package.json` lists 1.32.2) and in `desktop/scripts`. It is a separate manifest fix.
   - `mcp/localOauth.ts` is out of scope: there, the machine does the OAuth and Cerea only carries the browser.
   - The callback route, redirect URI, DCR-first choice (ADR 0064) and stored token shapes do not change.
4. **Cerea's sign-in moves to `openid-client` 6.**
   - Version 6 replaces the `Issuer`/`Client` classes and the `custom.http_options` hook with functions and a custom fetch (from the package's v6 changelog, to be confirmed at the upgrade).
   - `oidcBackchannel.ts` therefore becomes a fetch wrapper that adds the forwarded headers.
   - The 15 s timeout that `auth.ts` sets (`custom.setHttpOptionsDefaults({ timeout: 15_000 })`, replacing openid-client's 3.5 s default) must be re-applied.

## Alternatives considered

- **Keep all hand-written code.** It is tested, but every new grant or RFC is ours to implement and review.
- **Authlib for Pystino.** Rejected for the reasons in Decision 2. It can be re-assessed if Pystino moves to httpx2.
- **x/oauth2's own device flow.** Rejected for the reasons in Decision 1.
- **A general OAuth client (`oauth4webapi`) for Cerea's MCP code instead of the SDK.** It would bring the protocol but not MCP's discovery rules (protected-resource metadata, scope selection) that `auth()` already follows.

## Consequences

- **galopin** lost the hand-written PKCE, exchange and refresh. `agent/oauth.go` is still 597 lines, because discovery, the error typing and the loopback stay. Its tests (`oauth_test.go`, `oauth_wire_test.go`, `oauth_scopes_test.go`, `oauth_nobrowser_test.go`) stay the contract.
- **Pystino** gains nothing in code, and gains a test file that fails if any later change weakens ID-token validation.
- **Cerea's MCP OAuth** follows SDK updates for new MCP auth rules (for example RFC 9207 issuer checks, which `AuthOptions.iss` already carries). It also inherits the SDK's behaviour changes, so `mcp/oauth.spec.ts` and `oauthScopes.spec.ts` are kept and run against the new provider.
- **Licences:** x/oauth2 is BSD-3-Clause, `@modelcontextprotocol/client` Apache-2.0, `openid-client` MIT, and joserfc BSD-3-Clause. All are allowed by ADR 0001. Authlib is BSD-3-Clause but not adopted.

## Steps

1. Done: galopin on x/oauth2 (PR 742). Done: Pystino's tests pinned, no swap (PR 128).
2. Cerea: implement the `OAuthClientProvider` over the existing stores, switch `beginAuthorization`, `completeAuthorization` and `bearerFor` to `auth()`, and keep `oauth.spec.ts` green. Add a spec that every request goes through `ssrfSafeFetch`.
3. Cerea: upgrade `openid-client` to 6 behind `auth.spec.ts`, `oidcBackchannel.spec.ts` and the schedule-grant specs that mock it.
4. Update backlog C343's wording (no new package) and C320 (the `browser-runtime/` and `desktop/` manifests).
