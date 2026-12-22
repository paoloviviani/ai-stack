# ADR 0166: A run's tools as one MCP server, reached by every caller

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"); Decision 5 confirmed by the owner on 2026-12-21 ("Both recommended"): agent machines use Streamable HTTP on Cerea's origin. Steps 1, 2 and 4 released in Cerea 0.95.0 (#767, #771); step 3 merged on 2026-12-22 (Cerea #780), not released yet. See the amendment of 2026-12-22. Started after ADR 0154 (`decide()`) and ADR 0152 step 1 (the transfer tickets).
- **Related:**
  - ADR 0154 (one approval decision function), ADR 0156 (reviewer context);
  - ADR 0141 (code mode) and its 2026-12-18 amendment (the file transport);
  - ADR 0115 (server sandboxes: class E has no network);
  - ADR 0108 item 3 and PROTOCOL.md §5 and §6 (the connector relay to agent sessions);
  - ADR 0107 (galopin's own decision on the machine), ADR 0152 (transfer), ADR 0164 (one agent loop).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 9; backlog C346.

## Context

Read on Cerea `main` (`cdaf65baf`, 2026-12-21). Four paths run the chat's tools today:

1. **The main turn loop** calls `executeToolCalls` (`textGeneration/mcp/toolInvocation.ts`) in process.
2. **Sub-agents and background tasks** call `executeToolCalls` from `runNestedAgent` (`builtinTools/nestedAgent.ts`), with their own allowlist and approval guard.
3. **Code mode** (ADR 0141): the sandbox's `tools` module writes a request file under `/workspace/.bridge/`; `codeExecution/toolBridge.ts` reads it through the sandbox manager's exec and file routes and answers it with the chat's tool-call path. Limits: 100 calls, 4 MiB per result, 16 MiB per run, 180 s of waiting, 4 calls in flight; excluded tools in `codeExecution/nestedPolicy.ts`. The sandbox has no network (`NetworkMode: none`; ADR 0115 class E).
4. **Coding agents on users' computers** get two fixed tools from galopin, `connector_list` and `connector_call`, which forward `cerea:` ids up the machine link as the `connector.list` and `connector.call` calls (`agent/agenttools_connectors.go`; Cerea's side `src/lib/server/code/machineConnectors.ts`). Connectors only, opted in per session; the result is text, at most 200,000 characters; 60 calls a minute per machine; 80 s bound; an audit row per call. Whether a call needs approval is decided **on the machine** (the `tools` class, ADR 0107), before it is sent; Cerea does not ask again. The same path serves the user's own agent through galopin's local endpoint (`source: "local-agent"`).

(The review also lists galopin's gateway tools, `transcribe` and `extract_document`, which call Pystino, not the chat's tools. They are out of scope here.)

Each path has its own tool listing, limits, result shape and approval handling. Structured results and images reach the main loop but not code mode's built-in tools (ADR 0141: plain `str`) nor agent sessions (text only).

## Decision

1. **One run tool server per run.** A Cerea module, `src/lib/server/runTools/`, built with the MCP TypeScript server SDK (`@modelcontextprotocol/server`, already a dependency), serves `tools/list` and `tools/call` for one run. A run is a turn, a sub-agent run, a background task, a code run or an agent session.
2. **What a run may call is a grant, fixed when the run starts:** user, conversation or session, run kind, the tool set the run is offered today, the excluded tools (ADR 0141 item 8 for code runs), and the limits. This ADR does not widen any tool set: agent sessions keep connectors only, opted in per session. Offering more tools to a run kind is a separate owner decision.
3. **Every call goes through the same steps:** the grant's tool set, then `decide()` (ADR 0154) with the run kind, then the existing invocation path (`executeToolCalls`: resolver, blocker, untrusted-data fence, audit, metering, transcript). The caller performs `decide()`'s outcome as today (park, pause through the relay, reviewer, card, refusal), so ADR 0156's reviewer context is built where it is built now. For agent sessions the machine has already decided (ADR 0107, kept separate by ADR 0154 Decision 4): their run kind's row in `decide()` answers `run` for a tool in the grant and `refuse` otherwise, which is today's behaviour written down.
4. **Results are MCP results:** content blocks and `structuredContent` where the tool gives them. Large results and images above the inline threshold travel as transfer tickets (ADR 0152), not as base64 in the frame. Each caller keeps its own text floor: code mode returns a `str` where there is no structured content; galopin gives the engine text, and passes structured content or images only where the engine accepts them.
5. **Transports. One server, four ways in.**
   - **In process (main loop, sub-agents, background tasks):** the engine of ADR 0164 calls the server object directly, with the grant; no JSON-RPC, no token.
   - **The sandbox (code mode):** stays on the file transport over the manager's exec and file API, as the ADR 0141 amendment decided. The request and answer files carry MCP JSON-RPC (`tools/list`, `tools/call`) instead of today's own format; `bridge.py` and the `tools` module speak it; `tools.call()` stays the same for the model's code. No network route is added to class E, and no token enters the sandbox: the chat still picks the run id and answers only that run's requests while it lives. Changing that needs an owner decision on ADR 0115's class E network rule.
   - **Agent machines (networked):** Streamable HTTP on Cerea's own origin, `/api/v2/runs/[id]/mcp`, with the run token in the `Authorization` header, never in the URL. galopin already reaches Cerea's origin over HTTPS (ADR 0152) and has the MCP Go SDK (`github.com/modelcontextprotocol/go-sdk` v1.4.0 in `agent/go.mod`) as a client. galopin keeps `connector_list` and `connector_call` toward the engine, because opencode installs tool files at start and its MCP calls carry no session (PROTOCOL.md §6); it forwards `cerea:` ids to the run's server instead of sending `connector.call`. `local:` ids stay on the machine.
   - The review suggested the machine link in reverse (the SDK `Transport` over the link, `mcp/localTransport.ts`). Plain HTTPS is preferred because the ADR 0152 tickets already set the pattern, the SDKs on both sides speak Streamable HTTP without a custom transport, and the link stays a control channel. The owner chose HTTPS on 2026-12-21 ("Both recommended"). The link transport stays the recorded fallback if one connection per machine ever matters more; the server would not change.
6. **The run token.** Minted by Cerea for one run and one device: opaque, random, stored hashed, bound to the user, the device, the session and the grant, valid 10 minutes and renewed while the session is live through one new machine call (`tools.token {sessionId}`), revoked when the session ends or the opt-in changes. It is never logged. The 60 calls a minute per machine, the 80 s bound and the audit row stay, enforced by the server for this transport.
7. **Elicitation.** Cerea already shows a connector's MCP elicitation in the turn through an `ElicitationSink` (`mcp/elicitation.ts`). The server passes an elicitation to the run's caller when the caller has a sink; where it has none, it does what that path does today (not verified per path here; step 1 pins it). Approval cards are not elicitation: they stay Cerea's cards and galopin's cards.

## Steps

1. The server module and the grant, wrapping today's path, with tests that pin each path's current results, limits and refusals.
2. Code mode: JSON-RPC in the bridge files; ADR 0141's limits and exclusions unchanged; `toolBridge.spec.ts` and the sandbox bridge specs green.
3. Sub-agents and the main loop call the server in process, as part of or after ADR 0164's port.
4. Agent machines: the HTTP endpoint, the token and a new machine capability. An older galopin keeps `connector.list` and `connector.call` until a batched release retires them; the protocol fixtures and PROTOCOL.md change in the same commits (ADR 0165).

## Alternatives considered

- **Keep four paths.** Each new tool feature (structured results, images, elicitation) is built up to four times.
- **A network route from the sandbox to the server.** Rejected for now: ADR 0115 class E has no network and the ADR 0141 amendment chose files for that reason.
- **An MCP gateway in front of the tools.** ADR 0063 rejected one; the tools are Cerea's own, so Cerea serves them.

## Consequences

- One listing, one result shape, one approval route and one set of limits per run kind; agent sessions and code mode get structured results where the tool has them.
- The machine connector relay's custom frames retire after a release; galopin's engine-facing tools do not change.
- A new token type on Cerea's origin: short-lived, per run and device, revocable. Risk medium; effort M to L.
- Unverified here: Streamable HTTP behaviour of the Go SDK v1.4.0 through the reverse proxies the kit ships; checked in step 4 before release.

## Amendment 2026-12-22 (step 3)

- **In process, the loops share the grant, not the MCP server object.** This amends the first item of Decision 5. `runTools/loopTools.ts` checks the run's grant, then hands the calls to `executeToolCalls`. It shares `RunGrant`, the check and the refusal text with `server.ts`; it does not go through `tools/call`. The loops need what an MCP result cannot carry: live progress, parking on a card, pictures and objects shared across the turn.
- **No budget in process.** The loops' own limits bound a turn and a sub-agent, as before.
- **A turn's grant names no tool set.** Its offer is the turn's own listing, read at each call, because connectors join during the turn. An unknown tool keeps the error it has today. A sub-agent's grant is its live allowlist and is what refuses a tool it was not given.
- **A resumed sub-agent** may still run the calls it was paused on, even if a tool is no longer in its list. The model is not offered that tool again unless the resumed run loads it.
