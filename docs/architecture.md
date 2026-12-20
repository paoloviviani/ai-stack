# Architecture

Two repositories carry the code, and this one carries the decisions. **Cerea**
is the chat application (with its coding-agent host, deploy kit, sandboxes and
desktop app). **Pystino** is the gateway the chat calls. The two meet only at
`/v1` and OIDC.

## Topology

```
  browser ──────────────▶ ┌────────────────────────────┐
  desktop app             │ Cerea chat (SvelteKit)     │  served at /chat
  phone (PWA)             │ conversations, tools,      │  MongoDB, plus Postgres
                          │ artifacts, /code panel     │  (pgvector) for knowledge,
                          └──────┬──────────────┬──────┘  and GridFS or S3 for files
                                 │              │
                  WSS link       │              │ /v1 with the user's own OIDC
          ┌──────────────────────┘              │ token (or an API key), ADR 0040
          ▼                                     ▼
  galopin (agent/)              ┌───────────────────────────────────────┐
  on a user's computer          │               Pystino gateway          │
  or in a cloud environment     │                                       │
                                │  /v1/*       API key or OIDC token    │
  opencode, OpenAI SDK,         │  /api/*      session cookie           │
  any OpenAI client ──────────▶ │  /console    the admin SPA            │
                                │                                       │
                                │  resolve → reserve → redact →         │
                                │  upstream → record → settle           │
                                └───┬──────────┬───────────┬────────────┘
                                    │          │           │
                           ┌────────▼───┐ ┌────▼─────┐ ┌───▼───────────┐
                           │ PostgreSQL │ │  Valkey  │ │ upstream      │
                           │ the ledger │ │ counters │ │ providers     │
                           └────────────┘ └──────────┘ └───────────────┘

   services/redaction  out of process (Presidio, and the extractor variant
                       that reads documents); spaCy never enters the gateway
```

Cerea's own side services, all optional and started by its deploy kit: a
document service, Gotenberg (previews and PDF), an Office editor, a sandbox
manager with an egress proxy (server-side code execution and cloud
environments, ADR 0115), a Playwright browser, an S3-compatible store and a
bundled identity provider (Authelia) behind a TLS proxy.

The chat is a `/v1` client: it imports nothing from the gateway. With Pystino
it signs every call with the signed-in user's token, so spend, quotas, model
access and redaction follow the user. Without Pystino it runs against any
OpenAI-compatible endpoint.

## Components

| Component | Repository | Role |
|---|---|---|
| Chat (`src/`) | Cerea | SvelteKit application, a hard fork of chat-ui: conversations, tool loop, connectors, artifacts, documents, knowledge, schedules, background tasks, the `/code` panel. Served at `/chat`. |
| galopin (`agent/`) | Cerea | Go machine agent. Holds one enrollment credential, supervises an agent engine (opencode, goose and others over ACP) and dials out to the chat over WSS ([ADR 0089](adr/0089-owned-machine-agent-over-opencode-serve.md)). Its own policy (`internal/decide`) is the machine's veto. |
| Deploy kit (`kit/`) | Cerea | Compose files, Caddy, Authelia, `configure` and the pinning tool for the full stack. |
| Sandboxes (`sandbox/`) | Cerea | Sandbox manager, socket proxy, egress proxy and the code-execution image ([ADR 0115](adr/0115-server-sandboxes.md)). |
| Desktop app (`desktop/`) | Cerea | Electron shell with the connector and an embedded browser ([ADR 0117](adr/0117-desktop-app.md)). |
| Gateway (`apps/gateway`) | Pystino | The substance: `/v1` proxy surfaces, management API, console hosting, the ledger, quotas, privacy rules, identity. |
| Console (`apps/console`) | Pystino | The admin SPA, served by the gateway at `/console`. Its client types are generated from the gateway's OpenAPI. |
| `packages/shared-py`, `packages/ui` | Pystino | The detection contract and placeholder scheme (gateway to redaction wire format); design tokens. |
| `services/redaction` | Pystino | Presidio behind the detection contract, out of process, with the document extractor variant. |
| `deploy/` | Pystino | Compose, Caddy and Authelia for running Pystino alone. |
| `docs/` | this repository | The decision record, the backlog and the plans. |

## One workspace per language, no shared code

Pystino is a `uv` workspace for Python and a `pnpm` workspace for the console
and UI package ([ADR 0002](adr/0002-monorepo-tooling.md)); Cerea is an npm
project with a Go module for galopin and Python for the document service. Nothing
is imported across repositories. What both sides agree on is written down as a
contract: `/v1` and the management API (OpenAPI), the machine protocol
(`agent/PROTOCOL.md`, with shared fixtures that keep the TypeScript and Go
sides honest).

`services/redaction` is **not** a member of Pystino's workspace on purpose: it
depends on Presidio and spaCy, and the point of keeping redaction out of
process is that those must never enter the gateway's dependency tree or its
lockfile. The service narrows what it uses to a Protocol, so the coupling is
one interface.

## Inside the gateway

| Path | What it owns |
|---|---|
| `routers/_metered.py` | resolve → reserve → record → settle, shared by every metered `/v1` route so the ordering cannot drift between them |
| `protocols.py` | per API surface: where usage, the served model and assistant text live in a frame |
| `accounting/cost.py` | the money arithmetic, and the two prompt-slice readers |
| `quota/engine.py` | admission; `counters.py` has the three counter stores |
| `access.py` | one predicate for "may this caller use this model" |
| `plugins/` | vendor quirks per provider — header names, cost units, router vs provider ([ADR 0032](adr/0032-provider-plugins.md)) |
| `pagination.py` | the listing envelope every management route returns |
| `types.py` | `Money` (Numeric, never float) and UTC-safe datetimes |
| `sse/` | event-boundary parsing and the stream transform pipeline |

## Deliberate boundaries

These are not accidents to tidy away; each one prevents a named failure.

- **The chat imports nothing from the gateway.** It is a `/v1` client
  ([ADR 0040](adr/0040-bearer-tokens-on-v1.md)). The alternative — a shared
  in-process library — couples the two release cycles and lets the chat bypass
  the metering path it exists to exercise.
- **A plugin returns facts and never computes money.** There is deliberately
  nothing a plugin can return that would let it price a request. A provider's
  own cost report is data, not the charge — see
  [Accounting and quotas](https://github.com/paoloviviani/Pystino/blob/main/docs/accounting-and-quotas.md).
- **Redaction is out of process** ([ADR 0012](adr/0012-redaction-interface.md)).
  Detection is CPU-bound NER; in-process it would block the event loop for the
  length of every prompt. It is also ~90% of the CPU — see
  [Measured performance](https://github.com/paoloviviani/Pystino/blob/main/docs/performance.md).
- **Prices are append-only and effective-dated.** Editing a price would rewrite
  what past requests cost, so it cannot be done; a change adds a row.
- **Models only deactivate, never delete.** Deleting one would orphan the usage
  rows that reference it.
- **Only the proxy publishes ports.** Caddy listens on `PUBLIC_BIND` (ports
  80 and 443); every service behind it, including the gateway on
  `127.0.0.1:8000`, stays off the public address
  ([ADR 0035](adr/0035-public-tls-exposure.md)). Pystino's
  `scripts/test_public_tls_live.py` checks that nothing else leaked onto it.
- **Quotas are "all rules must pass"; redaction is "block first, then the
  first rule to hide a span decides how", administrators before users**
  ([ADR 0114](adr/0114-privacy-rules-model-v2.md)). A user's rule can add
  protection but never loosen it — see
  [Redaction](https://github.com/paoloviviani/Pystino/blob/main/docs/redaction.md#the-first-rule-to-hide-a-span-decides-how).
