# ADR 0160: Valkey pub/sub as Cerea's event bus; Mongo stays the record

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"; "Valkey, yes ship it by default").
  - **Built:** step 1 in Cerea PR [#746](https://github.com/paoloviviani/Cerea/pull/746) (merged 2026-12-21, released in Cerea 0.95.0).
- **Related:**
  - ADR 0006 (Valkey, not Redis; counters are never authoritative);
  - ADR 0157 (the abort poll made incremental, one SSE writer);
  - ADR 0121 (relayed coordination, which assumes one chat replica);
  - ADR 0090 (terminal tickets);
  - ADR 0153 (durable jobs and leases);
  - backlog C340.
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 3.
- **Verified against:** Cerea `origin/main` `cdaf65b` on 2026-12-21.

## Context

Cerea's cross-request signals are Mongo polls, and its cross-request state is in process memory. Together they are why a deployment must run one chat replica.

**Polling sites:**
- **Aborts.** `src/lib/server/abortedGenerations.ts` polls every 500 ms (`ABORT_POLL_MS`) in every process. Since ADR 0157 it no longer reads the whole collection: it reads only the rows updated in the last 90 s (`ABORT_KEEP_MS`). It deliberately uses no cursor, so that a writer whose clock runs ahead cannot hide later stops. A stop that lands in the same process is noted at once (`noteAbort`). A stop raised in another process still arrives up to one poll late.
- **Turn tail.** `routes/conversation/[id]/stream/+server.ts` replays the turn log after `Last-Event-ID`/`fromSeq`. It then checks `isTurnAlive` and drains `turnEventsAfter` every 250 ms (`TAIL_INTERVAL_MS`), once per open subscription.
- **Liveness feed.** `routes/api/v2/generations/live/+server.ts` re-reads `conversations`, `generations` and `turnStates` for each connected user every 2 s (`TICK_MS`).

**In-process state that pins one replica:**
- **Machine links** (`code/machines.ts`): `registry` maps each device to its live link, and `connectionListeners` tracks online and offline changes. `subscribeSessionTree` feeds `code/agents/[id]/stream` and `subscribeWorkspaceNotices` feeds `code/workspaces/[id]/files-events`. A browser stream therefore has to reach the replica that holds the machine's link.
- **Terminal tickets** (`code/terminalTickets.ts`): "held in memory only… One replica is assumed".
- **Relayed coordination:**
  - `code/relay/views.ts` holds `views` and `notes`;
  - `code/relay/limits.ts` checks and writes Mongo counters one owner at a time within the process;
  - `code/relay/boot.ts` warns when `CHAT_REPLICAS` is above 1.
- **Background tasks** (`backgroundTasks/runner.ts`, `liveSubAgents.ts`): "a click that reaches another instance finds nothing" (`docs/dev/background-tasks.md`).
- **Rate limits** (`slidingWindowLimit.ts` and its callers, such as `sharing/rateLimit.ts`): per process, so each replica adds its own allowance.
- **Two maps that stay local.** `abortRegistry.ts` holds the `AbortController` of each local generation; stops from elsewhere reach it through `abortedGenerations`. `generation/finalize.ts` (`activeRuns`) is this pod's own list for graceful shutdown.
- **Caches** (`gatewaySession.ts`, `mcp/catalogCache.ts`, and others) are caches, not shared state. They are out of scope.

**Valkey today:**
- In `kit/compose.yaml` the `valkey` service is in the `gateway` profile only, used through `GATEWAY_VALKEY_URL: redis://valkey:6379/0`.
- The `satellite` and `generic` presets run no Valkey.
- Cerea's `package.json` has no Valkey or Redis client.

**Why not Mongo change streams:**
- `chat-mongo` is a standalone server. Its image defaults to `mongo:8.0.38`, and `MONGO_IMAGE=mongo:4.4.30` remains a supported pin.
- Change streams need a replica set, which would change every install.

## Decision

1. **Valkey is required for more than one chat replica, and the kit ships it in every preset.**
   - The `valkey` service runs whenever the `chat` or `gateway` profile is on.
   - **One new variable, and no operator choice.** The chat reads one URL variable, `CHAT_VALKEY_URL`. The kit sets it itself in `compose.yaml` (`redis://valkey:6379/1`): the database number in the URL path keeps the chat off the gateway's db 0, so a key or channel name cannot collide with Pystino's. The kit requires the variable and always fills it; `./configure` asks nothing and `.env.example` gains no line an operator has to fill. No other setting is added (no separate database number, prefix or switch). The variable's name and its being the only new one need the owner's yes before the build.
   - **When `CHAT_VALKEY_URL` is unset** (a deployment outside the kit that runs one replica): Cerea runs single-replica on today's polling, as defined in Decision 6. Nothing fails.
   - A deployment outside the kit that runs more than one replica must provide a Valkey and set the variable.
2. **Mongo stays the store of record and the replay source.**
   - Messages on the bus are doorbells: "key K changed (up to sequence N)". They carry nothing that a reader needs for correctness, and the reader then reads Mongo.
   - `Last-Event-ID` replay keeps reading the turn log in Mongo, unchanged.
   - The abort row is still written to `abortedGenerations`, with its TTL.
3. **What goes on the bus:**
   - **Aborts**, per conversation. Receivers note the stop as `noteAbort` does today.
   - **Turn events**, per turn: an event was appended, or the turn ended. The subscriber drains from Mongo.
   - **Liveness**, per user: a generation or turn state changed, so the feed re-reads.
   - **Machine routing.**
     - A per-device owner key with a TTL that the holding replica refreshes.
     - A per-device request channel and a reply channel, used for calls to a machine whose link another replica holds.
     - The session and workspace notices that feed the two `/code` streams.
   - **Background tasks**: a stop or "continue in background" sent to a run held by another replica.
4. **What moves into Valkey keys** (state shared across processes, never authoritative, as in ADR 0006):
   - terminal tickets: set with a 30 s expiry and redeemed once by an atomic get-and-delete;
   - relay card views and notes;
   - the per-owner serialisation in `relay/limits.ts`, as a short lock (the counters themselves stay in Mongo);
   - rate-limit windows.
5. **At-most-once, with a safety poll.** Pub/sub can lose a message: during a reconnect, or when no subscriber is listening. Every subscriber therefore keeps a slow safety poll. A lost doorbell costs latency, never an event, because the reader still drains Mongo by sequence.
   - **Every safety poll stays well inside what its Mongo read can still see.** The abort poll reads only rows updated in the last 90 s (`ABORT_KEEP_MS`) and keeps no cursor (ADR 0157), so a poll interval near 90 s could miss a stop. The intervals:

     | Site | Valkey down or unset (today's polling) | Valkey up: safety poll |
     |---|---|---|
     | Aborts (`ABORT_POLL_MS`) | 500 ms | 5 s, well under the 90 s window |
     | Turn tail (`TAIL_INTERVAL_MS`) | 250 ms | 2 s |
     | Liveness feed (`TICK_MS`) | 2 s | 10 s |

     The turn tail and the liveness feed read Mongo by sequence or in full on every tick, so for them a longer interval only delays; the abort row's 90 s keep is the one bound that a safety poll must respect. These are code constants, not settings.
   - The poll switches back to today's interval as soon as the subscriber's connection drops, and to the safety interval once it has resubscribed and drained once.
6. **When Valkey is unset or down: single-replica mode on one replica, fail readiness on several.** This is the recommendation, and the reason follows.
   - **Single-replica mode, defined:** the bus delivers in process only; aborts, the turn tail and the liveness feed poll Mongo at today's intervals (500 ms, 250 ms and 2 s, the left column of the table in Decision 5); terminal tickets, relay views and the relay lock, and rate-limit windows use their in-memory forms. This is exactly how Cerea runs today.
   - **One replica** (`CHAT_REPLICAS` unset or 1, which is every kit preset today): with `CHAT_VALKEY_URL` unset, the chat runs in single-replica mode from boot, silently. With it set but Valkey unreachable, the chat switches to single-replica mode, logs the outage and reports it on the admin status. It keeps serving in both cases.
   - **More than one replica configured** (`CHAT_REPLICAS` above 1): readiness fails when `CHAT_VALKEY_URL` is unset or Valkey is unreachable. Machine routing, tickets and rate limits have no Mongo fallback, so a replica without Valkey would silently answer "unreachable" for computers held elsewhere. This is the only case in which a missing Valkey fails anything.
   - **Why this split:** taking a single-replica install down because a non-authoritative store is unavailable would make Valkey a new single point of failure for no correctness gain. On several replicas, degrading would hide real failures.
7. **The single-replica limit is lifted only when everything in Context has moved** and a test with two replicas passes: machine routing, terminal tickets, relay, background-task controls and rate limits. Until then the docs keep saying one replica, and `warnIfRelayNeedsSingleReplica` stays.
8. **No change streams.** MongoDB 4.4 stays supported, and nothing in this ADR needs a replica set.

## Alternatives considered

- **Keep one replica as the permanent rule**, with in-process signals only. This is the cheapest option. ADR 0157 already removed the whole-collection read. It was not chosen: the owner wants Valkey shipped, and the remaining polls and the single-pod ceiling stay.
- **Mongo change streams.** No new service, but they need a replica set even on one node. That would change every install, including the 4.4 ones (review, section 3).
- **Valkey Streams or another broker (NATS)** for at-least-once delivery. Not needed: Mongo is already the durable log, and the bus only says "look now".
- **Carrying event payloads on the bus.** Rejected, because a lost message would then mean a lost event, and replay would need a second source.

## Consequences

- `satellite` and `generic` installs gain one container. Its memory use with the chat's traffic was not measured.
- Cerea gains a Valkey client dependency. The choice and its licence are checked at source when it is added (not verified here).
- Stops, turn tails and the liveness feed react on a doorbell instead of waiting for a tick. The latency gain is not measured yet.
- The admin status needs a Valkey line, and `diagnose` needs a check (`kit/tools/diagnose`).
- Rate limits become per deployment instead of per process. With one replica, nothing changes.

## Steps

1. **Kit:**
   - run `valkey` with the `chat` profile;
   - set `CHAT_VALKEY_URL` (database 1) in `compose.yaml` for the chat service; no `./configure` question and no `.env.example` line to fill;
   - add tests in `kit/tests`.
2. **A bus module in Cerea** with two implementations, Valkey and in-process, behind one interface, chosen at boot and switched on outage.
3. **Publish where the data is written:**
   - the stop route;
   - turn-log appends and turn end (`generation/turnLog.ts`);
   - generation and turn-state changes.
   Then switch the three polling sites to doorbell plus safety poll, keeping each endpoint's specs green.
4. **Move the shared state into Valkey keys:** terminal tickets, relay views and the relay lock, and rate limits.
5. **Machine routing between replicas:** the owner key, request and reply channels, and the notices for the two `/code` streams.
6. Background-task controls.
7. An end-to-end test with two replicas. Then update `docs/dev/code-panel.md`, `docs/configuration.md` (`CHAT_REPLICAS`) and the kit README to lift the limit.
