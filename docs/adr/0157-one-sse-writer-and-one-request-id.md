# ADR 0157: One SSE writer and one request id across chat and gateway

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them").
  - **Built:** Cerea PR [#739](https://github.com/paoloviviani/Cerea/pull/739) and Pystino PR [#127](https://github.com/paoloviviani/Pystino/pull/127) (merged 2026-12-21, released in Cerea 0.95.0 and Pystino 0.46.0).
- **Amended by:** ADR 0160 (2026-12-20): aborts raised in another process, turn tails and the liveness feed are rung by a Valkey doorbell, with the poll of Decision 5 kept as a slower safety poll.
- **Related:**
  - ADR 0040 (the chat is a `/v1` client);
  - ADR 0143 (background tasks);
  - ADR 0106 (the chat drives agent sessions);
  - ADR 0140 (the provider's request id on usage records, the other half of correlating a request).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), sections 3 and 10.

## Context

**Four hand-written SSE endpoints.** Cerea formats event frames by hand in four server endpoints, and each has its own heartbeat and lifetime rules:
- `routes/conversation/[id]/stream/+server.ts`;
- `routes/api/v2/generations/live/+server.ts`;
- `routes/api/v2/code/agents/[id]/stream`;
- `routes/api/v2/code/workspaces/[id]/files-events`.

Four client readers each have their own reconnect (`reattachStream.ts`, `codeAgentStream.ts`, `codeFileWatch.ts`, `messageUpdates.ts`). The client side is a separate, later step.

**A whole-collection poll.** `src/lib/server/abortedGenerations.ts` (inherited from chat-ui) reads the entire `abortedGenerations` collection every 500 ms in every process. The turn stream tails the turn log on a timer, and the liveness feed polls every 2 s per user (`TICK_MS`). Aborts raised in the same process still travel through the database.

**Two request ids that never meet.** Cerea makes a request id (`src/lib/server/requestContext.ts`) but sends none to Pystino. Pystino defines `x-request-id` (`apps/gateway/src/gateway/deps.py`) and sends its own id upstream (`upstream.py`, around line 160). An operator who has a failed chat turn cannot find the gateway's ledger row for it, and the reverse.

## Decision

1. **One server-side SSE helper in Cerea** for event, id and data framing, the heartbeat, a lifetime cap and abort on client disconnect. The four endpoints use it. **The wire behaviour does not change:** same event names, same ids, same heartbeat comment, same reconnect semantics, so the four client readers keep working untouched. Each endpoint's specs stay green before and after.
2. **Cerea sends its request id as `x-request-id` on every gateway call** (the shared gateway client, so no call site is missed).
3. **Pystino accepts a well-formed incoming `x-request-id`** (at most 128 characters of letters, digits and `._:-`; anything else is ignored) and logs it as `client_request_id` beside its ledger request id, in one completion log line per metered `/v1` request. The ledger id itself keeps its existing rule (`routers/_metered.request_id_for`: the caller's id when it is at most 64 printable characters, else a fresh one), which existing tests pin; this ADR does not change it. The incoming id never decides identity, quota or access.
4. **Pystino returns its ledger request id in the `x-pystino-request-id` response header** on metered `/v1` responses (streamed ones too), so Cerea can log it next to its own id.
5. **The abort poll is replaced** by an in-process abort signal for aborts raised in the same process, plus a poll of only the rows updated in the last 90 s (`ABORT_KEEP_MS`) for aborts written by other producers, instead of reading the whole collection every 500 ms. The poll keeps no cursor, so a writer whose clock runs ahead cannot hide later stops.
6. **OpenTelemetry is the later step, not now.** The id in this ADR is the part that is useful without a collector.

## Alternatives considered

- **Leave the four endpoints as they are.** Cheap today, but every new stream (agent artifacts, live view) copies one more variant of the heartbeat and lifetime rules.
- **A streaming library or a WebSocket layer.** More than the problem needs, and it would change the wire format of four endpoints used by shipped clients.
- **OpenTelemetry now.** The right end state across chat, gateway and machine, but it needs a collector and a decision about where traces go. The request id is the cheap first half and stays useful afterwards.
- **A separate id on each side, linked but never equal.** Considered, not adopted. Pystino's existing rule already adopts a well-formed caller id (at most 64 printable characters) as the ledger id, so in practice the ids match. Cerea therefore sends one id per gateway call (the request id plus a short per-call suffix), so each usage row keeps its own id and a prefix search still finds every call of a turn. The response header and the `client_request_id` log field cover callers whose id is replaced. The id is also forwarded to upstream providers, as before.

## Consequences

- One place to fix a heartbeat or lifetime bug, and a new stream is a few lines.
- A support question about one turn can be answered across Cerea's logs and Pystino's ledger.
- The abort poll no longer scans the collection on every tick in every process. Aborts raised elsewhere still arrive, at most one poll interval (500 ms) late, as before.
- Cerea's single-replica rule is not changed by this ADR. Whether the in-process signal should become a shared bus is the separate event-bus decision (review section 3), recorded in ADR 0160.
- A new header is added to `/v1` responses. Clients that ignore it are unaffected.
- Effort is small and risk low; the helper is built behind the existing endpoint tests.
