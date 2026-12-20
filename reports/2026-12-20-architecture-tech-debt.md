# Architecture tech debt: Cerea, galopin, kit and Pystino

2026-12-20 · read-only review of `main` (Cerea v0.94.1 `73c7268`, Pystino 0.45.1 `6dac8e5`), with the ADRs in ai-stack for intent. Dependency versions and lint-level findings are left out (the 2026-12-19 pass covered them). Nothing was changed. Effort: S (days), M (one to three weeks), L (more). Risk is the risk of the change, not of leaving it.

## Short answer

Yes, in places we are stitching. The pattern is consistent: each feature got a careful, well-tested, bespoke mechanism, and the same mechanism now exists three to nine times with different limits and vocabularies. Four of these are worth turning into one component each:

1. **File and artifact movement** (your question): about eight transfer schemes and four version models. One storage-and-transfer component, yes. A sync engine, no.
2. **Durable jobs and leases**: four job runners and four lease locks in Cerea, about twelve hand-written loops in Pystino.
3. **The event bus**: Mongo polling plus in-process registries, which is also why Cerea must run as one replica.
4. **Approval decisions**: one policy spread over about 25 files, one branch per run kind.

The rest are smaller consolidations, places where a standard library should replace hand-rolled code (OAuth in three places), and records that drifted.

What is already done right and should be the model: the `BlobStore` seam, Pystino's single metered path (`routers/_metered.py`), the provider plugin seam, the shared protocol fixtures (`agent/protocol-fixtures`), the generated console API types (openapi-typescript), the MCP SDK `Transport` over the machine link (`mcp/localTransport.ts`), and the erasure registry.

## 1. File and artifact movement (priority 1)

**What exists.** Bytes move between browser, chat server, sandbox, desktop app and agent machine in at least eight ways, all base64 inside JSON except the terminal:

| Path | Mechanism | Chunk | Integrity | Where |
|---|---|---|---|---|
| Browser → server → machine (code panel upload) | `files.upload.begin/chunk/commit` | 8 MiB HTTP, 16 MiB link | size, revision | `src/lib/constants/transfer.ts`, `routes/api/v2/code/[...path]/+server.ts`, PROTOCOL.md §9.3 |
| Machine → server (explorer, `show_user`) | `files.read`, `files.download`, `files.zip.read` | 1 MiB | revision | `code/machines.ts:781,866` |
| Server → machine (browser file fields) | `browser.stage` chunks | 3 MiB | sha256 | `browser/stageFile.ts`, `agent/internal/browserstage/stage.go` |
| Machine → server (browser downloads) | Playwright MCP tool reads | 3 MiB | sha256 | `browser/playwrightDownloads.ts`, `browser/fileTransfer.ts` |
| Server → machine (prompt attachments) | data URLs inline in `session.prompt` | whole file | none | `code/promptAttachments.ts` |
| Machine → server (local MCP results, `cerea-files` read document) | MCP embedded resource | whole file | none | `mcp/resultFiles.ts`, PROTOCOL.md §10.8 |
| Server ↔ sandbox | manager `put_file`/`get_file`, code-mode file bridge | per call | | `codeExecution/sandboxStage.ts`, `codeExecution/toolBridge.ts`, `sandbox/src/manager/api.ts` |
| Machine → Pystino (agent `transcribe`, `extract_document`) | direct HTTPS with the machine's credential | whole file | | `agent/agenttools_gateway.go` |

Limits differ per path (30 MB attachments, 100 MB browser, 200 MiB upload, 500 MiB download, 2 GiB zip). The link takes 160 MiB frames (`agent/internal/link/link.go:510`) and binary frames exist, but only terminals use them.

On the server, a file has four version models: text artifacts derived from messages (`artifactVersions/prune.ts`), file versions as `codeExecutionOutputs` rows grouped by chat and name (`execution/fileVersions.ts`, `artifactsList.ts` does "one query per store"), live document snapshots (`documents/live/`), and hand-edit user versions (`artifactEdits/`). On the machine, a file is a `dev:ino:size:mtime` revision. Garbage collection is nine separate sweepers (`sweepOrphanAttachments`, `sweepKnowledgeOrphans`, `sweepArtifactVersions`, `sweepOrphanPreviews`, `sweepExpiredDeliverables`, `sweepOrphanedDeliverableBytes`, `sweepStaleLiveDocuments`, and others), and Office previews are reference-counted by hand through `metadata.owners`, which six delete paths must remember to release (`office/previewStore.ts`, docs/dev/office-previews.md).

**Do we need an engine?** One component, yes, because every new feature (agent artifacts step 3, "Continue in /code", cloud environments, live view) otherwise adds a ninth chunk protocol and a fifth version model. But not a sync engine: two-way sync of a working tree between a laptop and the server is a hard problem (conflicts, deletes, partial state) that nobody has asked for. Copies with provenance are enough.

**The component, in three parts:**

- **Content-addressed blobs.** Keep `BlobStore` (GridFS or S3/RustFS) and key new blobs by sha256, so a file shown twice, staged twice or versioned without change is stored once.
- **One file registry.** One collection for every file the product keeps: id, owner, scope (conversation, project, agent session), kind, provenance (made by a run, uploaded, copied from machine X at path P and revision R), and a version list of `{sha256, size, mime, createdBy, at}`. References to blobs live here, so one mark-and-sweep replaces the nine sweepers and the preview owner lists. The Artifacts tab reads one store.
- **One transfer primitive.** A short-lived, single-purpose ticket (upload or download of one blob, bound to user and size and hash) on a plain HTTPS endpoint with resumable uploads (the tus protocol, tusd and tus-js-client, believed MIT: verify) and Range downloads. galopin already makes HTTPS calls (to Pystino, `serve.go GatewayDo`), so the machine side becomes two ops on the link: "push path P to ticket T" and "pull ticket T to path P". Small payloads can keep riding the link inline. The desktop app and the sandbox manager use the same tickets.

**How to stage it** (effort L in total, risk M; each step ships alone):

1. Build the ticket endpoint and the two machine ops, and use them first for agent artifacts step 3 (copy on `show_user`), instead of adding another chunked op. ADR 0152 (file storage and transfer) records this decision.
2. Move browser staging and Playwright downloads onto it, then prompt attachments and MCP resource blobs above a threshold.
3. Introduce the registry for new files, backfill `codeExecutionOutputs`, then retire the per-store sweepers.

## 2. Durable jobs and leases (priority 1)

**Cerea** has four durable runners, each with its own claim, lease, heartbeat and recovery: background tasks (`backgroundTasks/store.ts`, `heartbeatAt`), schedules (`schedules/scheduler.ts`, `leaseUntil`/`leaseOwner`), chat wakes (`code/chatWake.ts`, `leaseUntil` plus `attempts`), and parked calls (`generation/parkedSweeper.ts`). Four more lease locks: live documents (`documents/live/turnLock.ts`), artifact edits (`artifactEdits/lockTarget.ts`), browser leases (`browser/lease.ts`), and migrations (`migrations/lock.ts`). About 20 `setInterval` loops run in the process (`toolApprovalSweeper`, `reaper`, deliverables sweep, orphan sweep, relay tickets, catalogue cache, client pool, and others).

**Pystino** has about twelve background services written one by one (`fx.py`, `erasure.py`, `retention.py`, `provider_credit.py`, `failover_notice.py`, `quota/auto_reconcile.py`, `quota/notifications.py`, `directory/service.py`, `metrics.py`, plus four config pollers). It runs two workers by default (`apps/gateway/Dockerfile:124`), and the guard against double work differs per loop: a Valkey lock (directory sync), `FOR UPDATE SKIP LOCKED` (erasure), or nothing.

**Suggestion.** Cerea: one internal `jobs` module (claim with lease, heartbeat, attempts and backoff, dead state, stop between passes) and one `lease` primitive, then port the runners one at a time. A library is possible (Agenda or Pulse on Mongo), but the runners' semantics (parked approvals, resumable threads) are specific enough that a shared in-house module of about 300 lines is the safer step. A durable-execution engine (DBOS Transact, Postgres) would only make sense if Cerea's state moved to Postgres. Pystino: one `PeriodicService` base (the `loops.py` stop logic already exists) and one rule for single execution (Postgres advisory lock or `SKIP LOCKED`), so Valkey is not needed for locking. Effort M each, risk M (concurrency: port with the existing specs green).

## 3. The event bus, and the single-replica limit (priority 1)

Cerea's cross-request signals are Mongo polling: `abortedGenerations.ts` reads the whole `abortedGenerations` collection every 500 ms in every process (inherited from chat-ui); each turn stream tails the turn log on a timer (`conversation/[id]/stream/+server.ts`); the liveness feed polls every 2 s per user (`generations/live/+server.ts`, `TICK_MS`). Live machine links, terminal tickets and the relay registry are in process memory, so the deployment must be one replica (`code/relay/boot.ts`, docs/dev/code-panel.md §"replica"), and rate limits are per process (`slidingWindowLimit.ts`, `sharing/rateLimit.ts`).

**Suggestion.** Decide it in an ADR either way. If one replica stays the rule, say so once and still replace the abort poll with an in-process signal. If not, use Valkey (already in the kit, used only by Pystino) for pub/sub (aborts, turn tails, machine routing between replicas) and for counters and tickets. Mongo change streams are the alternative, but they need a replica set even on one node, which changes every install including the 4.4 ones. Effort M, risk M.

## 4. Approval decisions (priority 1)

The rules are coherent on paper (ADR 0075, 0123, 0131, 0141, 0143, 0147) but the decision is computed in many places: `textGeneration/toolApprovalPolicy.ts` and `mcp/toolInvocation.ts` (chat), `browser/playwrightGate.ts` and `browser/policy.ts` (browser), `codeExecution/nestedApproval.ts` (code mode), `schedules/grants.ts` and `permission.ts`, `backgroundTasks/runner.ts` (`needs_user`), `builtinTools/subAgentApprovals.ts`, `code/relay/cards.ts`. The words `scheduledRun`, `unattended`, `needs_user`, `parkApprovals` appear in about 25 server files: every new run kind touches all of them.

**Suggestion.** One pure decision function, `decide(runKind, tool facts, settings, grants) → run | card | review | refuse(message)`, with run kinds interactive, sub-agent, background, scheduled and nested code. The enforcement points stay where they are and call it. galopin's `internal/decide` stays separate on purpose (the machine's own veto). Effort M, risk M; the gain is correctness for every future run kind.

## 5. Two agent loops in the chat (priority 2)

The main turn loop (`textGeneration/mcp/runMcpFlow.ts`, 2,055 lines) and the sub-agent loop (`builtinTools/nestedAgent.ts`, 1,005 lines; also behind background tasks) implement the same loop with different guards: repetition is `repeatedCallGuard.ts` in one and a local `REPETITION_THRESHOLD` in the other; the context budget with forced summary, gateway error classification (`classifyGatewayError`) and lone-surrogate stripping exist only in the nested loop. The nested loop's own comment says its calls skip the parent's guard chain by design.

**Suggestion.** One loop engine parameterised by a policy object (guards, budget, approval adapter, output sink); the main turn adds streaming and persistence on top. Effort M to L, risk M to H (core path): first pin today's behaviour with tests on both loops.

## 6. Identity and OAuth, implemented several times (priority 2)

- **Two user masters.** Pystino owns identity (ADR 0093: "the gateway user id is the person"), but Cerea keys its data on its own Mongo user id, so a merge in Pystino has to move rows in Cerea: `identity/userKeyedCollections.ts` (1,257 lines of merge and erase rules), `mergeChatUsers.ts`, the background fold in `gatewaySession.ts`. Keying Cerea data on the gateway person id would make a merge an alias row instead of a data move. Effort L, risk H (a data migration), so only worth doing with another migration; the erasure registry stays either way.
- **Hand-rolled OAuth and OIDC clients**, where a standard library exists:
  - Pystino `oidc.py` (2,245 lines) does discovery, PKCE, code exchange and device flow on httpx and joserfc. Authlib (BSD-3, by the joserfc author) covers the protocol part; provisioning stays ours.
  - galopin `oauth.go` (501 lines) does discovery, PKCE, loopback, device flow and refresh. `golang.org/x/oauth2` (BSD-3) does PKCE, device flow and refreshing token sources, and is already in `go.sum` through the MCP SDK.
  - Cerea `mcp/oauth.ts` does RFC 7591, PKCE and RFC 8707 by hand. The MCP TypeScript SDK's `auth()` with an `OAuthClientProvider` does the same and takes a custom fetch, so `ssrfSafeFetch` still applies.
  - Cerea's own login uses `openid-client` (good); it is on the old major.

  Effort M per component, risk M (security-sensitive, but the tests are thorough).

## 7. Configuration (priority 2)

- **Cerea** reads about 184 environment keys through an untyped proxy (`config.ts`, chat-ui's `ConfigManager` plus a Mongo overlay). There are 82 hand-written boolean comparisons with two conventions, documented as such ("the shape of `CODE_FILES_ENABLED`, not of `CODE_TERMINAL_ENABLED`", `schedules/limits.ts`). 22 admin settings areas (`routes/api/v2/admin/*`) each have their own collection and module (`knowledgeConfig`, `voiceConfig`, `imageConfig`, `chatToolAutoConfig`, `shareSettings`, `connectorModes`, …), and the "environment default, administrator override" rule is re-implemented per area (`artifactVersions/settings.ts`: "the same pattern as the sharing toggle").
- **Pystino** does the environment half right (pydantic-settings in `config.py`), but four caches poll the database for console decisions on their own timers (`route_policy.py`, `redaction/resolver.py`, `privacy/state.py`, `oidc_policy.py`).

**Suggestion.** Cerea: one zod schema for the environment (zod is already a dependency) parsed and validated at boot, with one boolean parser; one settings registry (key, schema, environment default, scope, audit) behind the admin pages. Pystino: one settings version (a row bumped on write, or Postgres `LISTEN/NOTIFY`) that all caches follow. No new settings; this is a refactor only. Effort M, risk L to M.

## 8. Contracts written by hand (priority 2)

- The code panel API is one catch-all route with a regex table (`routes/api/v2/code/[...path]/+server.ts`, 2,411 lines) and a hand-written client (`src/lib/codeApi.ts`, 1,590 lines, 81 fetch calls).
- The machine protocol is written twice, in TypeScript (`src/lib/types/machineProtocol.ts`, 1,674 lines) and in Go; the shared fixtures keep them honest.
- Pystino's console already generates its client types from OpenAPI.

**Suggestion.** Split the catch-all into ordinary SvelteKit routes, or a typed router with zod schemas shared by server and client. Generate the Go structs from the zod schemas through JSON Schema (zod 4 emits JSON Schema natively), keeping the fixtures as the test. Effort M, risk L.

## 9. Calling the chat's tools from elsewhere (priority 2)

Four paths reach the chat's tools from outside the main loop:

- agent sessions use `connector.call`, which is text only and limited to 60 calls a minute (`agent/agenttools_connectors.go`, PROTOCOL.md §5);
- code mode uses a file bridge (`codeExecution/toolBridge.ts`);
- sub-agents call `executeToolCalls` directly;
- galopin's gateway tools go to Pystino.

Meanwhile local connectors already use the MCP SDK over the link, which is clean.

**Suggestion.** Expose the run's permitted tool set as an MCP server per run, with a scoped token. Agent sessions reach it through the same link transport in reverse, and code mode can speak MCP JSON-RPC over its existing file channel. Structured results, images and elicitation then come for free, and the text-only relay goes away. Effort M to L, risk M.

## 10. Smaller consolidations (priority 3)

- **Streaming endpoints.** Four SSE endpoints hand-format frames and each has its own heartbeat and lifetime rules (`conversation/[id]/stream`, `generations/live`, `code/agents/[id]/stream`, `code/workspaces/[id]/files-events`). Four client readers each have their own reconnect (`reattachStream.ts`, `codeAgentStream.ts`, `codeFileWatch.ts`, `messageUpdates.ts`). The fix is one server helper and one client helper. Effort S, risk L.
- **Two deploy kits.** Pystino `deploy/` (compose, Caddy, Authelia, `pin.py`) and Cerea `kit/` (compose, Caddy, Authelia, `tools/pin`) say "same algorithm" in their comments, and the Authelia configs already differ (137 and 230 lines). One kit with a Pystino-only profile would remove the drift. Effort M, risk M (existing installs).
- **Model metadata in two places.** Cerea's `MODELS` JSON5 override (`models.ts`: artifacts, image limits, tool images) and Pystino's capabilities (ADR 0031). Chat-relevant capabilities could come from Pystino on gateway deployments, with `MODELS` kept for the generic profile. This moves a setting, so it needs your yes. Effort S to M.
- **Two Office conversion stacks.** Gotenberg (LibreOffice and Chromium) does previews and `convert_document`, and Euro-Office does editing with a conversion service of its own. Check whether Euro-Office can serve previews when it runs, and fold the preview owner lists into the registry (§1). Effort M, risk L to M.
- **Three outbound-request guards.** Cerea `urlSafety.ts`, Pystino `netguard.py` and the sandbox's own egress proxy (`sandbox/src/egress-proxy`, Node). One egress proxy for every user-directed outbound fetch (Smokescreen, Go, believed MIT: verify), with the in-code checks kept as a second layer. Effort M, risk M.
- **Two privacy rule models in Pystino.** The original redaction policy (`RedactionPolicy` and `EffectivePolicy` in `config.py`, `routers/admin_redaction.py`) and the privacy rules v2 (ADR 0114) are both imported on the metered path (`routers/_metered.py:52,78-95`). I did not trace which decisions v1 still makes; if it is only the engine and preview, fold it into v2. Effort M, risk M (privacy correctness).
- **Request correlation.** Cerea makes a request id (`requestContext.ts`) but sends none to Pystino. Pystino defines `x-request-id` (`deps.py`) and sends its own id upstream (`upstream.py:160`). One id through chat, gateway and provider is effort S; OpenTelemetry across chat, gateway and machine would come later.
- **Authelia users.** The gateway edits Authelia's `users_database.yml` on a shared volume under a lock file (`directory/authelia_users.py`), because Authelia has no admin API. This works. If console-managed users grow, LLDAP as Authelia's backend is the standard answer, but it is GPL-3.0 and so needs your licence call. No action now.

## 11. Watch items (no action now)

- **Data stores.** Cerea uses Mongo, Postgres (pgvector only, `knowledge/db.ts`) and GridFS or S3; Pystino uses Postgres and Valkey. Mongo is chat-ui heritage and brings the 4.4 constraint. Moving Cerea to Postgres would remove a database and enable §2 with a standard library, but it is a very large migration. Worth a decision only if the 4.4 hosts go away.
- **Two code engines.** Pyodide in the browser and `execd.py` in the server sandbox keep mirrored reply contracts by design. Keep both, but put new features on the server engine only, as code mode already does.
- **Two agent backends.** The opencode `serve` HTTP backend (v1 and v2 adapters) sits beside the ACP backend. Retire the first once ACP's stable surface covers session listing, usage and subagents; listing and usage already moved.
- **Retired code still in the tree.** `browser-runtime/` (its `session.ts` is 3,310 lines) is kept only for desktop smoke tests, and its README names the port as a follow-up.

## 12. Records that drifted (effort S)

- `ai-stack/docs/architecture.md` still describes `apps/chat-api`, `apps/web` and a `chat` branch.
- ADR 0071's index line says the chat speaks each search vendor's API; `gatewaySearchTool.ts` says those adapters were deleted for `/v1/search`.
- ADR 0115 says the sandbox exec daemon speaks the Jupyter kernel protocol; `execd.py` says it deliberately does not.
- Pystino's `pyproject.toml` justifies `python-multipart` by a `POST /v1/files` route that no longer exists.

## Suggested order

1. Quick wins: the records (§12), the SSE helpers and request id (§10), and the abort-poll fix (§3).
2. The transfer primitive, built together with agent artifacts step 3 (§1).
3. The jobs and lease module, and Pystino's `PeriodicService` (§2).
4. The approval decision function (§4).
5. The configuration schema and settings registry (§7).
6. One agent loop (§5), the OAuth libraries (§6) and the generated contracts (§8).
7. The bus decision ADR (§3), the tool server (§9), and the file registry with one garbage collector (§1).

Not verified: I read code and ADRs and did not run anything. Line counts come from `wc`. The licences marked "believed" are from memory and must be checked at source before adoption.
