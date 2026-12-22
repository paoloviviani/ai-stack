# ADR 0141: Code mode: code in the server sandbox can call the conversation's tools

- **Status:** Accepted (owner, 2026-12-18; scope and option (b) decided 2026-12-16). Owner gave the go to build 2026-12-18; see the amendment below for what the implementation changes. Released in Cerea 0.92.0 (2026-12-19; #707, #709).
- **Amended by:** ADR 0166 (2026-12-20, released in Cerea 0.95.0): the bridge files under `/workspace/.bridge/` carry MCP JSON-RPC (`tools/list`, `tools/call`) instead of their own request and answer format. The file transport, the limits, the exclusions and `tools.call()` stay as below.
- **Amends:** the 2026-12-12 chat-as-harness advisory (backlog C287). Code mode is separated from "shell in the chat", and the hand-off to a coding agent is not part of it.
- **Related:**
  - ADR 0115 (server sandboxes, class E `execute_code` pool, gVisor);
  - ADR 0075 (tool-calling permission framework);
  - ADR 0123 (Allow is Allow);
  - ADR 0130 (cloud environments, egress allow-list);
  - C133 (opencode Code Mode, held).

## Context

The chat calls one tool per model step and reads every result back into the context. Work that chains many calls, or filters a large result, costs a round trip per call and fills the context:
- "for each of these 40 issues, fetch the assignee";
- "find the five rows that matter in this 500-row export";
- "compare two calendars".

Coding harnesses solve this with **code mode**: the model writes a short program that calls the tools, loops, filters and combines, and only what the program prints comes back.

Cerea already has the pieces:
- `execute_code` runs Python in a per-conversation gVisor sandbox when the server backend is enabled (ADR 0115).
- Every tool call goes through one invocation path (`textGeneration/mcp/toolInvocation.ts`), with the approval gate (ADR 0075), the tool blocker and the untrusted-data guard.
- A paused code run already exists: a parked `execute_code` call extends its deadline while it waits (`codeExecution/deadlines.ts`, `extendCodeDeadlineForPause`).

The advisory of 2026-12-12 mixed two questions. A shell in the chat on a laptop needs an OS sandbox, and that is where the hand-off to a coding agent came from. Code that calls tools is a different feature: it needs a sandbox that can reach the tools, and the server sandbox already is one.

## Decision

1. **Scope.**
   - Code mode exists only where the deployment runs the server code sandbox. The browser's Pyodide worker never gets it.
   - Nothing else changes:
     - Connectors keep working as normal tool calls.
     - `execute_code` without tool calls behaves exactly as today.
     - Agent sessions and cloud environments are unaffected.
2. **The bridge.**
   - The sandbox gets one extra network route: to a Cerea bridge endpoint on the chat server, never to a connector directly.
   - The bridge accepts `list` and `call(name, arguments)`. It runs each call through the same invocation path a model's own tool call takes, as the conversation's user:
     - the same resolver;
     - the same enabled-tool set for this conversation and turn;
     - the same approval gate, blocker, audit, and transcript update (each call shows in the chat as a tool call nested under the code run);
     - the same metering.
   - No connector credential, OAuth token or gateway key ever enters the sandbox.
3. **The credential.**
   - Each code run gets a bridge token. It is bound to the conversation, the message and that run, and valid only while the run lives.
   - It can call only the tools enabled for that turn, minus those excluded below. A token from one conversation is useless in another.
4. **Inside the sandbox.**
   - A small preinstalled Python module: `tools.list()`, `tools.call(name, **arguments)`, and an async variant.
   - Results come back as the tool's structured content (JSON) or text, and errors as a Python exception carrying the tool's message.
   - The model gets one instruction, shown only when code mode is available: what the module does, and when to prefer it (many calls, loops, filtering large results), or a plain tool call (one call, or one the user should watch).
   - The model chooses.
5. **Approvals: a tool set to "ask" pauses the run (option b).**
   - A bridged call to a tool whose policy is manual opens the same approval card a direct call would, with the code run shown as the caller.
   - The script blocks on that call. The run's clock stops while it waits, as a parked call's does today, with the same paused-wait limits.
   - Approve: the call runs and the script continues. Deny: the script gets an exception saying the user declined, and can handle it or stop.
   - An unanswered card past the paused-wait limit ends the run with a clear message.
   - "Allow for this conversation" grants apply as they do to direct calls.
   - Plan mode (or a turn in which a tool is not offered) refuses the call with an exception. It never opens a card for a tool the turn cannot use.
6. **Limits.**
   - **Per run:** a cap of 100 bridged calls (owner 2026-12-16) and on bytes returned to the sandbox. Hitting either is an exception, not a silent cut.
   - **Per turn:** the existing tool-call budget counts bridged calls too, so a loop cannot multiply what a turn may do.
7. **Untrusted data.**
   - Bridged results are untrusted, as any connector result is. They reach the program's variables unguarded; that is the point of filtering.
   - The guard applies where text re-enters the model: everything the run prints or returns is fenced as untrusted output, as `execute_code` output already is.
   - The code itself is written by the model, so the usual rule holds: no new permission comes from content.
8. **Excluded tools.** Not callable through the bridge in the first version:
   - tools that start or drive agent sessions on the user's computers (`agent_start`, `agent_send`);
   - the browsing sub-agent;
   - `execute_code` itself (no recursion).

   They stay available as normal tool calls.
9. **No new setting.** Code mode is on wherever the server sandbox is on. An operator who wants it off disables the bridge route in the sandbox configuration. That is an operator switch, not a user setting.

## Consequences

- Chains and filters run in one model step: fewer round trips, a smaller context, and cheaper turns for small models that struggle with long tool sequences.
- Security is the chat's own: the same policy, cards and audit per call, and the sandbox never holds a credential. The blast radius of an injected instruction is bounded by the per-run cap and by cards on every "ask" tool.
- **Cost:**
  - a bridge endpoint with run-scoped tokens;
  - a sandbox network rule for one route;
  - the Python module;
  - nested tool-call display in the transcript;
  - the pause path for a server run, which today pauses only in the browser backend.
- **Not covered:** local connectors on a user's computer are reached as today, by the server through galopin. The bridge calls them the same way; no new path is opened to the computer.

## Amendment 2026-12-18 (implementation)

Building it showed that items 2, 3 and 9 do not hold as written. The owner chose the file transport and an instance-wide admin switch on 2026-12-18.

- **Items 2 and 3 (bridge route and token): replaced by a file transport.**
  - Exec sandboxes have no network (`NetworkMode: none`, enforced by the socket-proxy policy), so a route would need manager, proxy and network changes that no test here can exercise.
  - The `tools` module writes each request as a file under `/workspace/.bridge/`. The chat reads it and answers through the manager's file API, with a short wait helper inside the sandbox (`bridge.py wait`). The model and the code only see `tools.call()`.
  - The credential in item 3 is not needed: the chat chooses the run id and does not trust the sandbox's own `active` file for attribution. Only the run's own requests are answered, and only while it lives.
  - Several calls can be in flight (at most four, the manager's exec limit per lease).
  - The galopin tools relay was checked and not reused: it covers connector tools only, decides approvals on the user's computer, has machine-scoped limits and audit, and needs a network path the sandbox does not have.
- **Item 9 (no setting): replaced by one admin switch**, `CHAT_CODE_MODE` (Administration → Assistant → Code mode, on by default), so the owner can test with and without. It is instance-wide and is the off switch; no operator route edit is needed.
- **Item 5 (pause):** the run's clock stops while a call waits, as specified. The wait for an approval card is capped at about three minutes, below the manager's 300 s exec limit, not at the parked-call limit. An unanswered card ends the call with an exception and the card is closed.
- **Item 6 (per turn):** the chat has no per-turn tool-call budget to share, so a bridged call is not counted there. The bound is 100 calls per run, 4 MiB per result and 16 MiB per run, with at most six `execute_code` calls per turn.
- **Where code runs:** a run whose code uses `tools` is served live inside the turn, not parked, so the turn's event log has a single writer. Code that does not use `tools` is parked as before. A sandbox that cannot be reached before the code has run falls back to the ordinary path.
- **Known limit:** a background thread left running by an earlier run in the same sandbox can still call during a later run. The call is attributed to the later run, never to another user or conversation.
- **Evaluated (2026-12-19):** in the bulk case the model always chose code mode and it cut tokens and time sharply. On filtering and joining it was rarely chosen (Qwen4 0 of 6, Sonnet 1 of 6). The instruction was then rewritten to state the rule by the shape of the result (Cerea PR 709). Re-run, 3 repeats per case, so indicative only:
  - **Choice rate where code fits (9 runs):** Qwen4 3/9 to 6/9, Sonnet 4/9 to 9/9. Plain cases: still 0/6 use code, all answers correct.
  - **Gap:** Qwen4 never uses code on the calendar join (0/3). On the order filter it now uses code, but its prompt tokens rose from 8,894 to 20,009 (3.3 steps against 2).
  - **Overhead on plain cases:** unchanged, about +560 prompt tokens for Qwen4 and +776 for Sonnet.
  - Open: a small wording change for Qwen4 on joins, without raising the overhead.
- **Measured:** the sandbox-side file round trip is about 20 ms per call with a 10 ms poll (the test in the Cerea repository). The manager's latency on a real stack is measured by the evaluation, not yet.

## Amendment 2026-12-20 (code blocks, exports, return type)

- **Code blocks in chat no longer run where `execute_code` is offered** (owner 2026-12-20, Cerea PR 735). A model quoted the code-mode snippet it had just run as a Python code block, and the chat ran it again in the browser (Pyodide), where `tools` does not exist. Code blocks now run (auto-run and Run button) only where the model is not offered the tool: the deployment has it off, or the model's tool calling is off. Elsewhere they are only shown, and the system prompt says so. This narrows the auto-run code-fence channel of [0073](0073-the-browser-runs-python-the-model-heals-the-rest.md).
- **Exports nest the run's calls** (Cerea PR 734): the JSON and Markdown exports list a run's own tool calls under its `execute_code` step, as the chat does, not as separate top-level calls.
- **Return type:** `tools.call` returns Python objects only for a tool with structured content (some connector tools). Built-in tools such as `web_search` return their text as a `str`. The prompt now says so (Cerea PR 734). Giving built-in tools structured results would be a separate decision.

## Open questions for the owner

1. ~~The per-run cap~~: 100 bridged calls per run (owner 2026-12-16).
2. ~~Nested calls in the transcript~~: shown collapsed under the code run; failed calls and pending approvals are always visible without a click (owner 2026-12-18).
3. ~~Eval before release~~ (owner 2026-12-18: yes, local, on demand): cases where code mode should be chosen (loops, filtering) and where it should not (a single call), on Qwen4 and a frontier model, as for ADR 0139.
