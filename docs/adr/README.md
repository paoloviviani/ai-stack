# Architecture Decision Records

Each ADR states the context, the options considered, the decision and its
consequences. Where a decision rests on a version, a licence or a security advisory,
that evidence is written into the ADR with its date — so it can be re-checked rather
than re-researched, and so a reader months from now can tell what was true when the
choice was made.

**Everything here was verified against primary sources on 2026-08-14** (repositories,
licence files, release pages, advisories), not from memory. Anything that could not be
verified is marked as such in the ADR that depends on it.

## Foundational

| # | Decision |
|---|---|
| [0001](0001-licensing.md) | OSI-approved licences for first-party code (which one: 0094, Apache-2.0); inbound dependency licence policy |
| [0002](0002-monorepo-tooling.md) | Monorepo layout; uv + pnpm workspaces, no orchestrator |
| [0003](0003-build-vs-adopt-gateway.md) | Build the gateway rather than adopt LiteLLM |

## Gateway — implemented in Phase 1

| # | Decision |
|---|---|
| [0004](0004-gateway-runtime.md) | Python 3.13 + FastAPI, and why streaming load is not the constraint |
| [0005](0005-persistence.md) | PostgreSQL as ledger of record; SQLAlchemy 2.0 async; Alembic |
| [0006](0006-counter-store.md) | Valkey, not Redis, and why counters are never authoritative |
| [0007](0007-sse-streaming.md) | The SSE architecture: event boundaries, forced usage, disconnect |
| [0008](0008-accounting-model.md) | The accounting model, and never reporting zero |
| [0009](0009-quota-model.md) | Quota rules, rolling windows, reserve-then-settle, overrun policy |
| [0010](0010-api-keys.md) | API key format, SHA-256 rather than a slow KDF, revocation. Amended 2026-12-31: users can see their own keys again, behind a flag |
| [0011](0011-oidc-integration.md) | OIDC for the management API; the configurable group claim |
| [0012](0012-redaction-interface.md) | The redaction interface and deterministic placeholders |
| [0013](0013-upstream-http-client.md) | httpx, its timeout traps, and a maintenance risk |
| [0014](0014-model-catalogue-and-pricing.md) | The model catalogue and the Cortecs pricing importer |
| [0022](0022-administration-surface.md) | Administration is an API; admin follows an IdP group (UI stance superseded by 0023) |
| [0023](0023-admin-console.md) | The console: a SPA served by the gateway, optional at build time |
| [0024](0024-billing-periods.md) | Billing periods are calendar-based, and are not rolling quota windows |
| [0025](0025-quota-model-v2.md) | The quota model: stacked, multi-granularity, resettable |
| [0026](0026-pluggable-detection.md) | Detection is a plugin; the Italian NER model is a build flag |
| [0027](0027-inference-providers.md) | Inference providers as configurable records, with keys encrypted at rest |
| [0028](0028-embeddings-and-served-model.md) | Embeddings, and recording what actually served a request |
| [0029](0029-pagination.md) | Pagination on the management listings, and server-side search |
| [0030](0030-more-surfaces.md) | Responses, Anthropic Messages and image generation, over one metering path |
| [0031](0031-model-capabilities.md) | Model capabilities: imported from the catalogue, exposed to callers, editable |
| [0032](0032-provider-plugins.md) | Providers versus routers, and a plugin seam that returns facts rather than computing money |
| [0033](0033-redaction-engine-selection.md) | The redaction engine becomes an admin decision, on an append-only record |
| [0034](0034-bauhaus-design-language.md) | **Superseded by 0042, then 0047.** Bauhaus as the design language, and a self-hosted geometric sans |
| [0035](0035-public-tls-exposure.md) | A TLS reverse proxy, and the four holes that made "never on a routable address" the rule |
| [0036](0036-model-page.md) | A model's price belongs on the model's page, not on a screen of its own |
| [0037](0037-redaction-policy.md) | One engine, and a per-entity redaction policy an admin can set |
| [0038](0038-scoped-redaction.md) | Redaction scoped per provider, model, group, user and key, where a scope can only tighten |
| [0039](0039-redaction-rules-only.md) | There is no deployment policy, only rules; the catch-all is one of them, and the default protects nothing |
| [0040](0040-bearer-tokens-on-v1.md) | OIDC access tokens as a `/v1` credential, gated by audience |
| [0042](0042-material-design-3.md) | **Superseded by 0047.** Material Design 3, tuned for reading (supersedes 0034) |
| [0043](0043-local-authentication.md) | Optional local email + password sign-in beside OIDC; one session, two doors |
| [0044](0044-keycloak-removed.md) | Keycloak leaves the stack; OIDC against any provider, local login as the default way in |
| [0045](0045-public-models.md) | Public models: any authenticated caller may use one, billed to their own group |
| [0046](0046-local-api-credentials.md) | The local door issues `/v1` credentials: the gateway as issuer for its own accounts |
| [0047](0047-tailwind-base-ui-modern-refresh.md) | The UI restyles on Tailwind v4 + Base UI, with a dark theme (supersedes the no-Tailwind stance of 0023/0042) |
| [0048](0048-oidc-policy-configuration.md) | Users are created and deleted in the console; the OIDC identity policy is a runtime decision (amends 0011, 0022, 0043) |
| [0049](0049-password-reset.md) | Self-service password reset by email, opt-in and environment-configured (amends 0043) |
| [0050](0050-group-management.md) | Groups are created, deleted and given members in the console; manual groups only (bounds 0048) |
| [0051](0051-settings-identity-and-email.md) | The Settings screen: identity providers (multiple) and the mail server as console decisions (supersedes 0048's connection boundary) |
| [0052](0052-quota-notifications.md) | Quota notifications: the rule is the administrator's, the threshold is the user's |
| [0053](0053-model-pricing-sources.md) | Where model prices come from: native catalogues, the LiteLLM file, manual entry |
| [0054](0054-currency-conversion.md) | USD-priced models convert at the decision and aggregation points; breakdowns stay native (supersedes 0014's currency refusal) |
| [0055](0055-ocr-surface.md) | `/v1/ocr` as a metered surface, priced per page, with a local markitdown backend so office documents never leave — and the response, not the request, is the half that gets redacted |
| [0056](0056-account-linking.md) | An identity provider may adopt the local account with the same **verified** address, per provider and off by default — recorded beside the identity rather than rewriting it, because `issuer = "local"` is what eight places read as "this account has a password" |
| [0057](0057-group-ownership-and-sync.md) | A directory owns the memberships it granted and no others, so an administrator's group assignment survives a login — plus Keycloak's three sync modes, per provider |
| [0058](0058-per-search-pricing.md) | Provider-side web search is a third non-token unit, priced per search and capped by writing `max_uses` into the outgoing tool — the count read only from what the counterparty reports, never from counting response blocks |
| [0059](0059-citation-offsets.md) | Restoring a placeholder moves every character after it, so the citations that point past it move too — one `shift_citations` per surface, and the streamed case needs the whole answer |
| [0060](0060-settle-after-the-response.md) | The final ledger write and the counter settle ride on the response instead of blocking it: −16% p50 and −33% p95 with headroom, and a worse p95 under saturation because awaiting them was accidental backpressure |
| [0061](0061-per-request-billing-group.md) | A request may choose which group pays — `x-bill-to`, honoured for OIDC callers and refused for keys, granting no capability because membership is re-checked anyway; the list comes from effective memberships, never the token's claim |
| [0062](0062-knowledge-bases.md) | Knowledge bases, files, retrieval and one generic sharing ACL live in the gateway; the chat keeps projects and conversations. Corrects ADR 0020: an unconstrained pgvector column makes the embedding model a setting rather than a migration, and a mismatch refuses rather than returning garbage |
| [0063](0063-connectors-through-toolhive.md) | **Rejected.** An MCP gateway (ToolHive) for connectors: adopted, built into the stack, measured and removed. Its per-user OAuth lives in the Kubernetes operator only — compose gives one credential per workload, a localhost redirect and no token persistence — and a gateway exists to *run* MCP servers, which we do not. Read before reaching for LiteLLM's |
| [0064](0064-mcp-connector-oauth.md) | The chat is the OAuth client for MCP connectors: discovery, RFC 7591 registration, PKCE, a callback on our own origin, and tokens stored per user server-side. No gateway — we host no MCP servers. DCR rather than CIMD because a provider cannot fetch our metadata over `tls internal` |
| [0065](0065-unmetered-deployments.md) | A deployment may keep no ledger: `accounting.enabled=false` writes no `usage_records` at all, and the report says metering is off rather than showing an empty table. Off means *no row*, never a row of zeros. Quotas without a ledger are refused at startup — counters rebuild from `usage_records`, so every ceiling would silently pass |
| [0066](0066-publishing-and-platform-ownership.md) | Shared with everyone, and owned by the platform: two independent things. Publishing is a third principal kind (`everyone`, nil-UUID id) so the publisher keeps ownership and a grant keeps its role and provenance; platform ownership is a **null** `owner_user_id`, with the foreign key kept `CASCADE` so erasure never *creates* one. An administrator may unpublish anything and publish nothing of anybody else's. One mutation of seven survived and produced the test that now covers it |
| [0067](0067-agents-belong-to-the-chat.md) | Agents belong to the chat: owner-only, no sharing, resolved in the chat's generation loop. Corrects the agents half of 0062 — knowledge bases stay in the gateway; `agent:<name>` on `/v1` means nothing any more |
| [0068](0068-minimal-idp.md) | The gateway is a minimal IdP for browser-facing clients: discovery, authorization-code + PKCE, `id_token`, JWKS, userinfo, `end_session` — built on 0046's credential machinery, which it supersedes in its browser-facing half. Access tokens stay opaque; the minting endpoints leave the public internet; the IdP is off unless enabled |
| [0069](0069-authorisation-is-a-gateway-fact.md) | Authorisation is a gateway fact: the IdP authenticates, once — `first_login` is the sync stance and the automatic admin path (`GATEWAY_OIDC__ADMIN_GROUPS`) is removed, not deprecated |
| [0070](0070-the-vector-store-belongs-to-the-chat.md) | The vector store belongs to the chat: the gateway keeps embedding and document-reading endpoints, the chat keeps documents, chunks, vectors, sharing and reindexing |
| [0071](0071-the-gateway-meters-search-it-does-not-translate-it.md) | The gateway meters search and passes it through verbatim; search backends stay off `/v1/models` and get their own console screen. Amended 2026-12-20: the chat's per-vendor adapters were removed for the gateway's unified `POST /v1/search`. Superseded in part by [Pystino's own ADR 0136](https://github.com/paoloviviani/Pystino/blob/main/docs/dev/adr-0136-unified-search.md); since 2026-12-31 each group's search backend is chosen only in the gateway |
| [0072](0072-skills-phase-1.md) | Skills in the open SKILL.md format, stored in Mongo and loaded in stages: frontmatter every turn, bodies on trigger, no matcher; owner-only plus a deployment catalogue; execution client-side only (amended by 0073) |
| [0073](0073-the-browser-runs-python-the-model-heals-the-rest.md) | The browser sandbox stays Pyodide (WASIX considered and deferred); the model heals non-Python skill steps at run time; packages are served same-origin with a default-deny PyPI opt-in, not tunnelled over sockets; skills carry bundled files loaded on demand and run client-side (amends 0072; reaffirms 0021) |
| [0074](0074-gateway-specific-capabilities-live-under-v1-pystino.md) | Gateway-specific capabilities live under `/v1/pystino`, bearer-authenticated and off the OpenAI-standard paths; the first is `GET /v1/pystino/usage`, the caller's own quota rules and spend in one JSON (raw per-rule values, no synthesized "remaining"), sharing the `/api/me/*` query logic — which is why it does not reopen the deferred OpenAI-shaped `/v1` usage decision |
| [0076](0076-deployment-profiles.md) | Deployment profiles: one stack from homelab to enterprise, as env fragments plus a derived overlay list — never new compose topology; no profile selects smoke, exposure has no loopback option, and both installers consume the derivation |
| [0077](0077-shared-design-tokens.md) | One look for chat and console: the chat's values on the token mechanism, shared by vendoring with a drift test (partly reverses 0047's no-decoration stance; 0047's readability requirements and token ownership survive) |
| [0078](0078-first-group-becomes-the-default-billing-group.md) | A user's first group becomes their default billing group on every membership-granting path, not just the two that already had the rule; the console gets a self-service picker instead of an admin-for-another-user setter, which 0061 already argued against |
| [0079](0079-web-fetch-structured-tool.md) | `web_fetch_structured` (an accessibility-tree read of a page) joins the gated tool set 0075 defined, built against `run-server` directly rather than `@playwright/mcp` (its `browser_evaluate`/`browser_run_code_unsafe` core tools being the deciding factor); records why a `screenshot` tool was designed and then not shipped — tool results cannot carry images on an OpenAI-compatible backend — and gates the tool's availability on a cached liveness probe of the renderer, not just the configured backend |
| [0080](0080-user-memory-is-a-list-not-a-store.md) | User memory is a short list injected whole into every prompt, never searched — the retrieval pipeline 0070 built is for corpora, and a list that is entirely sent is the only kind a person can audit; the `remember`/`forget` tools stay outside 0075's gate on purpose (no external reach, and an approval card per fact would train people to dismiss approval cards), showing the write with an undo instead; deployment flag on, per-person opt-in off, with the switch on the tab rather than in settings |
| [0081](0081-public-model-listing-no-boot-key.md) | `GET /v1/models` (list only) is exempted from authentication — the full, unfiltered, brochure-level catalogue, grant filtering skipped rather than run against no one; detail stays authed. Corrects 0045's "unauthenticated callers see nothing" for the listing only. Pystino no longer mints the chat a spend-capable `gwk_` key just to boot; the generic `OPENAI_API_KEY`/`HF_TOKEN` machinery for non-Pystino backends is untouched |
| [0082](0082-satellite-and-generic-profiles.md) | Two standalone deployment profiles that run no gateway: `satellite` (Cerea against a central Pystino — central's IdP, `USE_USER_TOKEN=true`, and no stored key at all, which 0081 made possible) and `generic` (any OpenAI-compatible third party with one shared key and `USE_USER_TOKEN` forced false in code, because user-token mode would send the signed-in person's IdP access token to a third party). Records why a cut-down local gateway was rejected, that there are no satellite-local administrators by construction, and that divergent *policy* — not reachability — is the boundary where a local gateway would become necessary |
| [0083](0083-ocr-one-shape-direct-endpoint.md) | Pystino, Mistral and Cortecs already serve one OCR shape, so the generic profile reads documents by posting to a configured `{base}/ocr` directly rather than through a gateway; amends 0055 with an inclusive `pages` range string (whose `len()`-on-a-string reservation bug is fixed — `"0-100"` reserved 7 pages) and a declared `include_image_base64`, and puts on the record that Cortecs' `usage_info.credits` is deliberately never read, since credits are not money |
| [0084](0084-bundled-idps-authelia-keycloak.md) | **Partly superseded by 0088** (the house IdP and bundled Keycloak went; Keycloak was withdrawn as a provider kind in Pystino 0.17.0, 2026-10-23). The installer can deploy the identity provider alongside the gateway: bundled Authelia or Keycloak join the team/enterprise sign-in menus (house stays default) and satellite gains a local-Authelia shape whose shared-key billing the installer enforces, because central's `/v1` will never accept a local issuer's token. Audience `pystino-api` and the issuer are derived from the public origin and never prompted; the provider ships in phase 1 so discovery answers before the gateway that reads it restarts; the live installs surfaced and fixed three latent deployment bugs recorded at the end (phase-1 redaction variables, the chat route missing from the proxy shape, and Keycloak's import rejecting unknown fields) |
| [0085](0085-paseo-daemon-relay-adopt-vs-build.md) | **Superseded by 0089.** Adopt the paseo daemon and a self-hosted paseo-relay for the coding-agent panel: a PoC decision, verified live, whose tripwires (release churn, an unsupported internal SDK, a single-user trust model) then fired |
| [0086](0086-one-stack-two-image-sources.md) | One static compose project with profiles and one `.env`; development and distributed modes differ only by a `compose.build.yaml` in `COMPOSE_FILE`. One Caddyfile baked into `pystino-proxy` (`TLS_MODE=acme\|internal\|upstream`), server-to-server OIDC over internal URLs (no CA bundle), and a `pystino` CLI in the gateway image (`init`, `bootstrap`, `doctor`, `upgrade`, `adopt`) replaces both bash installers |
| [0087](0087-two-repos-pystino-is-the-distribution.md) | Keep two repositories: Pystino owns the stack and pins the Cerea image by digest in `deploy/stack/release.env`. Lockstep comes from contract tests, a fresh-install job on the pinned pair, and an additive gateway API with capability detection. Revisit a monorepo on a stated trigger |
| [0088](0088-oidc-only-identity-with-directory-sync.md) | Humans sign in with OIDC only: the house IdP goes, and Authelia is the one bundled IdP. Providers gain a capability-driven `kind`, per-provider group source/claim/refresh and admin source with provenance, and batch directory sync (Authelia file, Keycloak admin REST — withdrawn in Pystino 0.17.0, 2026-10-23 — and inbound SCIM) into a mirror with a dry-run-first reconciler. Cerea reads authorisation from `/v1/me` |
| [0089](0089-owned-machine-agent-over-opencode-serve.md) | The coding-agent host is an owned Go machine agent (`pystino-agent`, since renamed galopin and moved into Cerea `agent/`) that holds the machine's one enrollment credential, supervises `opencode serve` (or any ACP agent) behind a generic, ACP-shaped backend interface, and dials out to Cerea over WSS, validated locally (`iss`, `aud`, `azp`). Pairing is confirmed in the browser and revocable; nothing capability-bearing is stored in Cerea; the machine's own policy vetoes free models, auto-accept and workspace roots. Supersedes 0085 |
| [0090](0090-machine-file-explorer-and-terminal.md) | Files and a terminal on galopin (the machine agent, 0089), as machine ops advertised in `hello.machine`, each behind a double veto: the machine's enroll-time policy (files read on by default, confined by `os.Root` and redacted; writes and terminals off) and a deployment switch. Terminals run over binary frames with credit flow control and a ticketed, Origin-checked browser WebSocket, need a recent OIDC login, and are audited on both sides without content. Amends 0089's C4 consequence for terminal-enabled machines. Amended 2026-12-28: files are always open to the computer's own user, only the deployment switch stays |
| [0091](0091-deploy-repo-cerea-deploy.md) | A code-free deployment repository (private for now), `cerea-deploy`: the moved `compose.yaml`, a documented `.env.example`, a stdlib-only `./configure` (with `--check`, replacing `doctor`), stock Caddy and Authelia with their config mounted from readable files (a `cerea.config-rev` label makes compose recreate them), pins inside `compose.yaml` so nobody types a version, and `dev/build.sh` for local images. `init`/`set`/`upgrade`/`doctor` leave the gateway image; `bootstrap` stays. A Pystino-only compose lives in Pystino. Supersedes parts of 0086, amends 0087 |
| [0092](0092-cerea-apache-2.0.md) | Cerea, galopin included, is Apache-2.0 like upstream chat-ui: the second licence file goes, `NOTICE` credits Hugging Face. Names Cerea's licence under 0001; the other repositories followed in 0094. |
| [0093](0093-env-authoritative-single-idp-and-local-accounts.md) | One IdP, set only in `.env` and re-seeded into the gateway on every start (the previous row is disabled, never deleted); provider CRUD and its UI are removed. External IdPs need an env admin rule (`OIDC_ADMIN_EMAIL`, or `OIDC_ADMIN_CLAIM` with its value) or the gateway refuses to start. The gateway user id is the person, and the chat keys on it. Link-by-email is an env switch, off by default and never onto an admin; admins merge users in the console. Bundled Authelia accounts are managed from the Users page, with groups only in the console. Also: `./configure --break-glass`, last-admin guards, no bootstrap re-arm, an append-only `identity_events` table. Supersedes parts of 0051, 0056 and 0088. Amended 2026-12-29: users change their own bundled password in the console |
| [0094](0094-apache-2.0-for-all-repositories.md) | Pystino, cerea-deploy and ai-stack move to Apache-2.0 (owner's decision, sole copyright holder); `LICENCE` becomes `LICENSE`. Supersedes 0001 decision 1; the dependency policy stands. |

## Since 0095 (Cerea and galopin era)

| # | Decision |
|---|---|
| [0095](0095-join-modes-pre-registration-group-mapping.md) | Join modes, pre-registration for any issuer, and one group-mapping surface |
| [0096](0096-chat-only-people-capabilities.md) | Chat-only people: per-capability group flags |
| [0097](0097-galopin-answers-permission-requests.md) | Galopin answers permission requests and writes no rules |
| [0098](0098-group-quota-per-member.md) | Per-member group quota rules |
| [0099](0099-delegates-report-back.md) | Delegates: spawned sessions report back |
| [0100](0100-decision-models.md) | Decision models through the gateway |
| [0101](0101-model-aliases.md) | Model aliases: the first step towards routing |
| [0102](0102-local-mcp-connectors.md) | Local MCP connectors through galopin; amended 2026-12-20: a connectors-only computer pairs at its first hello, held to connectors by the server, with shared folders and the browser off until the user turns them on; amended 2026-12-23: use for agents is separate from connectors; amended 2026-12-28: no Confirm for a coding-agent computer whose pairing the user's own Cerea started |
| [0103](0103-document-service.md) | Office documents as typed tools on a server-side document service |
| [0104](0104-connector-enablement-and-on-demand-tools.md) | Connector enablement in one place, tools loaded on demand |
| [0105](0105-machine-permission-asks.md) | Machine permission asks: a skip flag and a review-model auto mode |
| [0106](0106-chat-drives-agent-sessions.md) | The chat drives coding-agent sessions; a project has a per-user agent profile |
| [0107](0107-permission-classes-and-auto.md) | Permission classes on the machine, who answers in Cerea, and Auto with a decision-model reviewer |
| [0108](0108-engine-independent-agent-features.md) | Engine-independent coding-agent features in galopin and Cerea |
| [0109](0109-one-person-one-selector.md) | One person, one selector — no machine limits; auto-approval per user; since 2026-12-31 Auto has one fixed policy; the user chooses the approval model, and since 2027-01-01 again its threshold and policy text |
| [0110](0110-goose-supported-engine.md) | Goose as an officially supported engine (opt-in, beside opencode) |
| [0111](0111-slides-artifact.md) | Slides artifact (reveal.js in the preview sandbox) |
| [0112](0112-redaction-visibility.md) | Redaction visibility for users (own rules, a log without values, a per-response summary); since 2026-12-31 Cerea lists the hidden values for every user |
| [0113](0113-privacy-pipeline.md) | Privacy routing in Pystino (per-request rules by kind, detector profiles, no state between requests) |
| [0114](0114-privacy-rules-model-v2.md) | Privacy rules model v2 (two kinds, rules "When policies + conditions -> mode", claim order) |
| [0115](0115-server-sandboxes.md) | Server-side sandboxes: one sandbox manager, two workload classes (code execution and hosted machines). Amended 2026-12-20: the exec daemon is deliberately not a Jupyter kernel |
| [0116](0116-browser-use.md) | Browser use: a `browse` tool backed by a sub-agent, a wrapped browser runtime, and approvals by action class |
| [0117](0117-desktop-app.md) | Cerea desktop app: Electron, with the connector built in and a first-class browser |
| [0118](0118-project-context-for-agents.md) | Project context for coding agents: a linked workspace, a project file, read-only tools and a two-way handover |
| [0119](0119-oversize-message-chunking.md) | Large content reaches the model as a file it reads with code |
| [0120](0120-public-artifact-links.md) | Share links for artifacts |
| [0121](0121-relayed-coordination.md) | Relayed coordination across the owner's computers |
| [0122](0122-desktop-direct-browser.md) | The chat in the desktop app drives its own embedded browser directly, with no galopin |
| [0123](0123-allow-is-allow.md) | Allow is allow: the secrets boundary moves to egress |
| [0124](0124-desktop-only-runtime.md) | The desktop app is the only desktop runtime |
| [0125](0125-gateway-model-identity.md) | Gateway model identity is one predicate, and the proxy's provider decides it |
| [0126](0126-upload-chunk-content-type.md) | The /api content-type gate accepts octet-stream on the upload-chunk route only |
| [0127](0127-browser-upload-from-conversation.md) | The browsing agent may put a conversation's file into a web page, one approval per file |
| [0128](0128-handback-readopts-owned-tabs.md) | An explicit hand-back gives the task back the tabs it owned, without a new approval |
| [0129](0129-agent-session-cleanup.md) | An agent cleans up the sessions it started |
| [0130](0130-cloud-environments.md) | Cloud environments: hosted galopins in gVisor behind an egress allow-list (class P of 0115) |
| [0131](0131-browser-asks-only-for-effects.md) | The browsing agent asks only for real effects |
| [0132](0132-mcp-apps.md) | MCP Apps, interactive tool UIs from connectors |
| [0133](0133-browser-file-transfer-chunks.md) | Browser files cross the link in chunks; the limit is an operator setting (amends 0127) |
| [0134](0134-cloud-environments-topology.md) | Cloud environments are enabled independently of code execution and can run on their own host (amends 0115, 0130) |
| [0135](0135-live-documents-and-snapshots.md) | Live documents and snapshots; turn-based editing with the assistant (live co-editor parked); at most one version per assistant turn (amends 0103) — accepted; one version per turn released 0.78.0, turn-based editing released 0.79.0 |
| [0136](0136-native-documents.md) | Native documents (Markdown artifact edited with Milkdown Crepe, exports for every feature), the model picks the body, Gotenberg as PDF engine (amends 0103, 0111) — accepted, released 0.79.0 |
| [0137](0137-project-knowledge-space.md) | One searchable space per project (project files with pins, past chats), linked knowledge bases, assistant file tools; iterative search deferred — accepted |
| [0138](0138-desktop-computer-panel-and-files-connector.md) | The desktop app's "This computer" panel and the files connector — accepted |
| [0139](0139-past-chats-searched-on-demand.md) | A project's past chats are searched on demand, not injected — accepted, released in Cerea 0.86.0; amended 2026-12-28 (each user's own chats) |
| [0140](0140-provider-bill-reconciliation.md) | Reconciling the ledger with the provider's bill — proposed; step 1 (the provider's request id on usage records) shipped in Pystino 0.43.0 |
| [0141](0141-code-mode-connector-bridge.md) | Code mode: code in the server sandbox calls the conversation's tools — accepted, released in Cerea 0.92.0 |
| [0142](0142-os-sandbox-for-agent-commands.md) | An OS sandbox for agent commands on users' computers — parked |
| [0143](0143-background-tasks-for-the-chat.md) | Background tasks: sub-agents outlive the turn, report back and are resumed — accepted, released in Cerea 0.89.0; amended 2026-12-22 (limits, transcripts), released in Cerea 0.96.0; archive and delete released in Cerea 0.97.0; to be superseded by 0174 once sub-chats are built |
| [0144](0144-playwright-mcp-browser-engine.md) | Playwright MCP as the browser engine, with Cerea's gate in front (amends 0116) — accepted, released in Cerea 0.89.0; amended 2026-12-24: galopin runs no browser of its own |
| [0145](0145-pystino-as-an-upstream.md) | Pystino as an upstream of Pystino — accepted, released in Pystino 0.40.0 |
| [0146](0146-streaming-transcription.md) | Streaming speech-to-text — accepted, released in Pystino 0.41.0 and Cerea 0.90.0 |
| [0147](0147-chat-tool-permissions.md) | Chat tool permissions: read-only runs, Ask for writes, Allow or Auto chosen by the administrator — accepted, released in Cerea 0.91.0 and 0.92.0 |
| [0148](0148-self-imposed-quotas.md) | Self-imposed quotas for users and API keys — accepted, released in Pystino 0.43.0 |
| [0149](0149-cerea-browser-extension.md) | Cerea's browser extension, a thin pipe to Playwright MCP — accepted 2026-12-20, released in Cerea 0.96.0 (PR 793); amended 2026-12-24: users download it from their own Cerea; amended 2026-12-27: on from the start, one sign-in |
| [0150](0150-agent-artifacts-at-chat-parity.md) | Agent artifacts at parity with the chat's: every kind, pages with their files, a copy in Cerea with versions, edits written back — accepted |
| [0151](0151-live-view-on-agent-machines.md) | Live view on agent machines: a separate browser shared by the user and the agent, video streaming, agent links (amends 0116) — parked (owner, 2026-12-20) |
| [0152](0152-file-storage-and-transfer.md) | One component to store and move files: sha256 blobs, one file registry, tus tickets with two machine ops — accepted in principle |
| [0153](0153-durable-jobs-and-leases.md) | Durable jobs and leases: one module per application (Cerea jobs and lease, Pystino `PeriodicService` and one single-execution rule) — accepted 2026-12-20 |
| [0154](0154-one-approval-decision-function.md) | One approval decision function for the chat; no rule changes — accepted 2026-12-20 |
| [0155](0155-typed-configuration-and-settings-registry.md) | Typed configuration in Cerea, one settings registry, one settings version in Pystino; no new setting, no changed default — accepted 2026-12-20 |
| [0156](0156-reviewer-context-with-provenance.md) | What the reviewer reads: the user's own words, the recent calls, and where outbound targets came from (amends 0107, 0147) — accepted, built in Cerea PR 741, released in Cerea 0.95.0; amended 2026-12-23 (the user's requests count) and 2026-12-26 (earlier approvals, long threads, pasted text: Cerea PR 921) |
| [0157](0157-one-sse-writer-and-one-request-id.md) | One SSE writer and one request id across chat and gateway; the abort poll becomes a signal — accepted 2026-12-20 |
| [0158](0158-engine-own-providers-on-agent-machines.md) | An agent engine's own providers, kept by one flag like opencode's; Vibe's Mistral provider from the user's keyring sign-in — accepted, built in Cerea PR 738, released in Cerea 0.95.0 |
| 0159 | Unused: the number was skipped, and no ADR carries it |
| [0160](0160-valkey-event-bus.md) | Valkey pub/sub as Cerea's event bus, shipped in every kit preset and required for more than one chat replica; Mongo stays the record and the replay source — accepted 2026-12-20; step 1 released in Cerea 0.95.0 |
| [0161](0161-identity-keyed-on-gateway-person.md) | Cerea keys per-user data on the gateway person id; a merge becomes an alias row — accepted 2026-12-20; re-key built and on, released in Cerea 0.95.0; alias rows not built |
| [0162](0162-one-deploy-kit.md) | One deploy kit: Pystino's `deploy/` is generated from Cerea's `kit/` — accepted 2026-12-20; generator released in Cerea 0.95.0; Pystino's `deploy/` generated from it, released in Pystino 0.46.1 |
| [0163](0163-standard-oauth-libraries.md) | Maintained libraries for OAuth and OIDC protocol code (galopin on x/oauth2, Pystino stays on joserfc, Cerea MCP OAuth on the SDK's `auth()`) — accepted 2026-12-20; galopin and Cerea parts built, released in Cerea 0.95.0 |
| [0164](0164-one-agent-loop-engine.md) | One agent loop engine for the chat turn and its sub-agents, with a policy per run kind — accepted 2026-12-20; engine released in Cerea 0.96.0, shared guards merged |
| [0165](0165-generated-contracts.md) | Contracts from schemas: the code panel API and the machine protocol — accepted 2026-12-20; built, released in Cerea 0.95.0 |
| [0166](0166-run-tools-as-mcp-server.md) | A run's tools as one MCP server, reached by every caller — accepted 2026-12-20; steps 1, 2 and 4 released in Cerea 0.95.0, step 3 in Cerea 0.96.0 |
| [0167](0167-web-fetch-falls-back-to-playwright.md) | Web fetch falls back to the headless browser whenever one is deployed; the fetch-backend setting goes — accepted 2026-12-20; released in Cerea 0.95.0 |
| [0168](0168-pdf-notes-and-forms.md) | PDFs in Cerea: a real viewer, then notes and form filling saved as versions, with the pdf.js already shipped — accepted 2026-12-22; step 1 released in Cerea 0.95.0, step 2 in Cerea 0.96.0 |
| [0171](0171-automatic-compaction-of-long-chats.md) | Long chats are summarized automatically near the context limit, for the model only, at a percentage an administrator sets — accepted 2026-12-22; released in Cerea 0.97.0 (#822) |
| [0172](0172-steering-chats.md) | A message sent while a chat replies is read at the next step, or after the reply; it waits on the server, where it can be edited or cancelled — accepted 2026-12-24; released in Cerea 0.100.0 (#891, #897) |
| [0173](0173-scheduled-runs-manage-their-schedule.md) | A scheduled run can plan one later check of its own schedule, or stop it, without a card and within fixed limits — accepted 2026-12-25; released in Cerea 0.101.0 (#902) |
| [0174](0174-chats-hand-work-to-agents.md) | A chat hands work off by one rule: to sub-chats, which replace helpers and background tasks, or to agent sessions, whose questions it answers; each piece of work is one line — proposed 2026-12-26; direction of sub-chats accepted 2026-12-30, building approved 2027-01-01; nothing released |
| [0175](0175-settings-one-topic-per-screen.md) | Settings, Resources and Administration are a list with one topic per screen; choices save at once, typed text has one Save bar, and every screen leads back to the chat — accepted, released in Cerea 0.103.0 |
| [0176](0176-remote-jobs.md) | Remote jobs from a chat: Slurm over ssh, through the user's computer or from the server; the chat is woken when a job ends; the user's own JupyterHub as another place to run — proposed 2026-12-27, to be reviewed; nothing built |
| [0177](0177-chat-in-a-folder.md) | A chat works in one folder on the user's computer: any type of file saved back, undo, the computer off, and LaTeX compiled there; choosing Chat or Agent when starting — step 1 (saving and Undo) accepted and built 2026-12-28; the rest proposed, to be reviewed |
| [0178](0178-long-work-in-one-reply.md) | Long work in one reply: summaries between tool rounds, generous limits, long tool results kept in a file; extends 0164 and 0171 — proposed 2026-12-28, to be reviewed; nothing built |
| [0179](0179-experiments-in-a-project.md) | Experiments recorded in a project, with a skill and a tool turned on per project — proposed 2026-12-28, to be reviewed; nothing built |
| [0180](0180-any-supported-agent-on-a-computer.md) | Any supported coding agent on a paired computer, found by galopin; the user's own setup decides what asks; "Force Pystino models" under an administrator's switch; a shorter Pair dialog — accepted 2026-12-31; steps 1 to 3 merged; changes 0158, 0109 and 0110 |
| [0181](0181-unanswered-cards-on-auto.md) | On Auto, a card nobody answers becomes a no after a timeout, with an explanation, and stays for a late yes — proposed 2027-01-01, nothing built; waits for the owner's decisions on Auto as a whole |
<<<<<<< HEAD
| [0182](0182-describing-a-provider-with-a-file.md) | Describing an LLM provider with a YAML file: how to read its model list, facts per model, its name in LiteLLM's price file, the field it reads earlier thinking from, missing prices from LiteLLM or models.dev, Ollama Cloud built in; OpenAI and Anthropic APIs only — accepted 2027-01-01, built, not merged; extends the provider catalogue |
=======
| [0182](0182-describing-a-provider-with-a-file.md) | Describing an LLM provider with a YAML file: how to read its model list, facts per model, its name in LiteLLM's price file, the field it reads earlier thinking from; OpenAI and Anthropic APIs only — accepted 2027-01-01, built, not merged; extends the provider catalogue |
| [0183](0183-project-artifacts-as-working-memory.md) | A project's artifacts are its working memory: every chat of the same user in the project can reach them; native documents serve as the scratchpad; an artifact belongs to the user and lives in the project — direction and ownership accepted 2027-01-01, details proposed, nothing built; to be reviewed with 0174, 0177 and 0179 |
>>>>>>> origin/main

**0015, 0016 and 0041 — the chat frontend decisions — moved to the `chat`
branch with the chat application itself** (A Vite SPA on `packages/ui` with
assistant-ui; Next.js 16 + AI SDK superseded by 0041; the PWA). They are
recorded there, with that branch's copy of this index.

## Decisions recorded now, implemented later

**Status 2026-10-23: only 0020 holds as recorded** (embeddings are configurable OpenAI-compatible endpoints, served through the gateway's `/v1/embeddings`). The desktop shell (0017) never started; the chat's knowledge pipeline uses pgvector without a Qdrant interface (0018); document conversion is the gateway's `/v1/ocr` plus optional Gotenberg (0019); the code sandbox is Pyodide in the browser and galopin on the person's machine, not gVisor (0021). Read them as background, not as plans.

| # | Decision | Phase |
|---|---|---|
| [0017](0017-desktop-shell.md) | Tauri v2 (v3 is alpha only) | 4 |
| [0018](0018-vector-store.md) | pgvector first, Qdrant behind an interface | 3 |
| [0019](0019-document-conversion.md) | Document conversion behind an HTTP endpoint; Docling as reference | 3 |
| [0020](0020-embeddings-and-reranking.md) | Configurable OpenAI-compatible endpoints, no bundled model | 3 |
| [0021](0021-code-sandbox.md) | gVisor first; WASM rejected as the security boundary | 4+ |

## Where an assumption was argued against

Worth knowing which of the starting assumptions changed, and why:

- **Bauhaus → Material Design 3** ([0042](0042-material-design-3.md)) — an
  authentic poster idiom, applied to pages of figures, was hard to read.
- **Redis → Valkey** ([0006](0006-counter-store.md)) — licence history and distro default.
- **Qdrant → pgvector first** ([0018](0018-vector-store.md)) — one less stateful service.
- **Python 3.12 → 3.13** ([0004](0004-gateway-runtime.md)) — and *not* 3.14.
- **`packages/shared` → also `packages/shared-py`** ([0002](0002-monorepo-tooling.md)) —
  two languages cannot share one package.

Everything else in the brief's assumptions was validated as correct.

## Plans

- [phase-2-plan.md](phase-2-plan.md) — redaction and the console, sequenced.
- [web-search-plan.md](https://github.com/paoloviviani/Pystino/blob/main/docs/web-search-plan.md) — search: priced and capped (0058), then backends, then the loop.
- The chat application's plan (`phase-3-plan.md`) lives on the `chat` branch.

## Writing a new one

Copy the shape of an existing ADR. Number sequentially, never renumber, never delete —
supersede instead, and say which ADR supersedes which. An ADR whose decision was reversed
is more useful than one that was quietly removed, because the reversal is the thing worth
knowing.
