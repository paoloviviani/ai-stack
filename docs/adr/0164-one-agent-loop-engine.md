# ADR 0164: One agent loop engine for the chat turn and its sub-agents

- **Status:** Accepted (owner, 2026-12-20: "Very much yes, to all of them"). The engine is released in Cerea 0.96.0 (#780), after the pins (#775, in 0.95.0). The guards the loops should share (Decision 3) are released in Cerea 0.97.0 (#808, #811). See the amendments of 2026-12-22.
- **Related:**
  - ADR 0154 (one approval decision function: the engine's approval policy calls `decide()`);
  - ADR 0156 (reviewer context: the seam described in Decision 5 must survive the port);
  - ADR 0143 (background tasks run the sub-agent loop);
  - ADR 0147 (chat tool permissions), ADR 0104 (connectors loaded on demand).
- **Source:** the [architecture review of 2026-12-20](../../reports/2026-12-20-architecture-tech-debt.md), section 5; backlog C342.
- **Scope:** a refactor. No change to what a turn, a sub-agent or a background task does.

## Context

Cerea runs two model-and-tools loops. Read on Cerea `main` (`cdaf65baf`, 2026-12-21):

- **The main turn loop**, `src/lib/server/textGeneration/mcp/runMcpFlow.ts` (about 2,055 lines).
- **The sub-agent loop**, `runNestedAgent` in `src/lib/server/textGeneration/builtinTools/nestedAgent.ts` (1,005 lines). It runs the delegate tool's sub-agents (`delegateTool.ts`), background tasks (`backgroundTasks/runner.ts`, `backgroundTaskTools.ts`) and resumes after an approval (`subAgentApprovals.ts`).

Both call the model through the OpenAI SDK, use `functionToolCalls` and `withParseableArguments` (`mcp/toolArgs.ts`), run tools through `executeToolCalls` (`mcp/toolInvocation.ts`) and retry through `withUpstreamRetry`. Everything around that differs:

| Concern | Main loop | Sub-agent loop |
|---|---|---|
| Model call | streaming, `stream_options.include_usage`; deltas become `MessageUpdate`s | non-streaming `complete()`; progress through `NestedAgentObserver` and a progress emitter |
| Tool-call repair | truncated call nudge (2 retries), cut answer (1), leaked call markup `LEAKED_CALL_MARKUP` (1), leaked `execute_code` (`leakedExecuteCode.ts`) | length cut (`MAX_LENGTH_CUT_RETRIES = 2`) |
| Guards | `createRepeatedCallGuard` composed with the schema preflight guard | preflight, the sub-agent approval guard and the spec's own guard; repetition is a local `REPETITION_THRESHOLD = 3` nudge. The file says its calls skip the parent's guard chain by design |
| Limits | `MAX_TOOL_ROUNDS = 80`, `MAX_TURN_MS` 20 min, `MAX_TURN_TOKENS` 2.5 M; then one call without tools (`ANSWER_NOW_INSTRUCTION`) | `spec.maxIterations`, a time limit and a token budget per spec, a context budget (warn at 85 %, forced summary at 95 % of the window, fallback window 200,000) |
| Context | history fitted once before the loop (`prepareMessagesWithFiles`, the history budget) | measured each iteration; forced summary when full |
| Gateway errors | classified by the conversation route (`routes/conversation/[id]/+server.ts`) | classified in the loop (`classifyGatewayError`) |
| Output hygiene | none in the loop | `stripLoneSurrogates`, output truncation (`makeTruncator`) |
| Approvals | `executeToolCalls` parks the turn (`awaiting_input`); a scheduled run without `parkApprovals` is unattended | `approvedTools`, Auto reviewer per round, a relay that pauses the run (`PausedNestedRun`) and asks through the parent's card, else refusal (`unattendedRefusalText` when unattended) |
| Abort | the request's `abortSignal`, the `AbortedGenerations` poll, a linked signal per round, the idle watchdog | the user's signal and a deadline signal; a model call times out at 120 s |
| Token accounting | `turnStats` from usage chunks, plus Pystino's cost and redaction chunks | `reportUsage(readCallReport(...))`, added to the parent's `turnStats.reportSubAgent` |
| Hand-off | none: a turn cannot move | "Continue in background" (`delegateTool.ts` → `backgroundTasks/handoff.ts`, `liveSubAgents.ts`); a background task resumes from its stored thread |

Each fix lands in one loop and not the other: the context budget, error classification and surrogate stripping exist only in the sub-agent loop; the leaked-markup and truncated-call repairs only in the main one.

## Decision

1. **One engine,** a new module `textGeneration/agentLoop/` that owns the round: build the request, call the model, parse and repair tool calls, run the guards, hand calls to `executeToolCalls`, append results, check limits, finish. It has no knowledge of conversations, cards or the database.
2. **A run-kind policy object is the whole difference between callers.** Its fields:
   - **tools:** the offered set and the allowlist (the spec's allowlist for sub-agents; on-demand connectors, ADR 0104);
   - **approvals:** an adapter that calls `decide()` (ADR 0154) with the run kind and then performs the outcome the caller owns: park the turn, pause through the relay, call the reviewer, or refuse;
   - **budgets:** rounds or iterations, wall time, tokens, context fractions, and what happens at the limit (answer-now call or forced summary);
   - **sink:** where progress goes: the streaming `MessageUpdate` writer for a turn, the observer and progress emitter for a sub-agent;
   - **model call mode:** streaming or not;
   - **repairs and guards:** which repair steps and guards apply, with their retry counts;
   - **accounting:** where usage reports go;
   - **abort:** the signals the run listens to;
   - **persistence hooks:** what is saved per round (the turn's event log, a paused run's state, a background task's thread).
3. **Today's differences become policy values, not merged behaviour.** The first port keeps every difference in the table above as a setting of the two policies. Making a guard common (for example the context budget, error classification or surrogate stripping in the main turn) is a later, separate change with its own tests, listed for the owner when proposed.
4. **The main turn keeps streaming and persistence on top.** `runMcpFlow.ts` becomes the turn's setup (connectors, builtins, prompt, history), the main policy and the call to the engine.
5. **ADR 0156's reviewer seam is preserved.** Cerea PR 741 (open on 2026-12-21) adds an optional `context` to `ToolReviewAsk` (`src/lib/types/ChatToolReview.ts`). The main loop wraps its reviewer with `withRunContext` (`review/runHistory.ts`) and records each finished round with `recordRound`; the sub-agent loop builds the context per call from its thread with `callsOfThread` and `delegatingPrompt`. In the engine:
   - the approval adapter receives the reviewer already wrapped by the caller, and passes an ask's `context` through untouched;
   - the engine exposes "a round finished, with these calls and tool messages", so `recordRound` keeps its input;
   - the sub-agent policy keeps reading its own thread for the delegating prompt.
   A test asserts that a reviewed call in each run kind reaches the reviewer with a non-empty context. If PR 741 is not merged when the port starts, the port waits for it or carries it; it never drops it.
6. **galopin is out of scope.** Agent sessions on users' computers run their engine's own loop.

## Pin first, then port

1. **Characterisation tests, before any code moves.** For each loop, a scripted fake model (the existing spec style in `runMcpFlow.spec.ts` and `nestedAgent.spec.ts`) drives, and the test records the sequence of model requests, tool calls, updates or observer events, usage reports and the final result. Cases, at least:
   - a plain answer; one and several tool rounds; parallel calls;
   - each repair: truncated call, cut answer, leaked markup, length cut;
   - each limit: rounds, time, tokens, context (sub-agent), with the answer-now call or the forced summary;
   - repetition in both loops;
   - each approval path: allowed, parked, paused through the relay and resumed with yes and with no, reviewer allows, reviewer escalates, unattended refusal;
   - abort mid-stream, mid-tool and during the forced summary;
   - a gateway error, a rate limit with retry;
   - "Continue in background" and a background task resumed from its thread.
2. **Port order:**
   1. the engine, with the sub-agent policy; `runNestedAgent` becomes a thin caller; the sub-agent pins stay green;
   2. background tasks, which already use `runNestedAgent`, are checked against their own specs;
   3. the main turn's policy; `runMcpFlow.ts` calls the engine; the main pins stay green;
   4. only then, one change per shared guard, each its own PR.

## Alternatives considered

- **Leave two loops.** Cheap today; each fix keeps landing in one loop.
- **Make the main loop call `runNestedAgent`.** The sub-agent loop has no streaming, no parking and no turn persistence; adding them there produces the same engine with a worse name.
- **An agent framework (LangGraph.js, the OpenAI Agents SDK, the Vercel AI SDK agent loop).** Each brings its own tool, approval and streaming model; the parts that make Cerea's loops long (parking and resuming approvals, Pystino's usage chunks, the repairs for specific model families) would be wrapped around it anyway.

## Consequences

- A guard, a repair or a limit is written once and switched on per run kind by policy.
- A new run kind is a new policy, with `decide()` (ADR 0154) answering its approval question.
- Risk is medium to high: this is the core path of every turn. The characterisation tests are the guard rail and are written before the first move.
- Effort M to L. The engine port is behind no flag; each step ships alone with its pins green.

## Amendment 2026-12-22 (implementation)

The port follows the decision. What the text above did not settle:

- **One pull request.** The sub-agent port, the main turn's port and ADR 0166 step 3 are three commits of one pull request, because all three wait for the same release. Each commit passes the pins.
- **The policy's fields** are named after what the engine does with them: tools, approvals and guards are `calls`; the sink is what the policy's model reader and calls yield; persistence is `thread`. A sub-agent's policy yields nothing and reports through its observer and progress emitter.
- **`runMcpFlow.ts` keeps** the setup and the outer catch that decides between "aborted", "not applicable" and an error.
- **One internal difference.** A turn stopped at the very end of a tool round does not record that round for the reviewer. Nothing reads the record after a stop.
- **Oddities are kept, not fixed.** The pins record several, for example: Stop pressed on another server process while a request fails, before anything was shown, still starts the tool-free fallback request, which stops at its first token; a reasoning block stays open when the last call, without tools, ends or is cut while still reasoning. Each is a separate bug to file or fix after the merge.

## Amendment 2026-12-22 (shared guards)

The list went to the owner, who chose two changes, one pull request each. What was built, and what was left as it is:

- **Context window, now also in the chat turn (Cerea #808).** The turn ends its tool phase when the next request would reach 95% of the model's window, and answers in one last call without tools. A request the provider refuses after tools have run, and whose size can explain it, ends the same way. The last call is cut to fit where it can be: the latest round's tool results are shortened only if needed, and a configured reply limit is lowered to what is left. If that call fails too, the turn ends with the provider's error. It differs from the sub-agent's check on purpose. There is no warning at 85%, because the history of a long chat often sits near there. The configured reply limit is not reserved, because that stopped long chats far too early. With an unknown window there is no check.
- **Repairs of tool calls, now also for sub-agents (Cerea #811).** A call cut off by the output limit is asked for again, at most twice in a run, then handled as before. A final reply that writes a call as text is asked for again, at most once in a run. A sub-agent's reply is its whole result, so quoted code is ignored, and the first reply is returned if the retry gives nothing better (empty, cut off, or a call as text again) and no tool has run since.
- **Half characters** are removed from the chat turn's tool results as well (#808).
- **Error classification needed no change.** Errors that end the chat turn already go through the same `classifyGatewayError`, in the conversation route.
- **Repeated calls stay different.** The chat turn refuses a call that has failed twice in a row with the same error, and stops using a tool that gave the same error twice. A sub-agent is nudged, once per run, when it makes the same call a third time, failed or not.

## Amendment 2026-12-25 (what counts towards a turn's token limit)

Owner decision, 2026-12-25: a long chat should not use up its turn after a few steps, and there is no new setting. The weights below were chosen in the implementation, not by the owner.

`MAX_TURN_TOKENS` stays at 2.5 million, but it no longer counts the whole chat again on every round. Output and input that was not sent before count in full. Input the provider reports as read from its cache counts for a tenth, and other input that the previous call already carried for a quarter ([Cerea #910](https://github.com/paoloviviani/Cerea/pull/910), released in 0.101.0).

- **Why:** a chat of 400,000 tokens reached the old limit after about six rounds, however little it had done.
- **What bounds the cost now:** a turn can send at most about 10 million input tokens without a cache, and 25 million when all of it is read from the cache. A cached turn costs about what the old limit allowed where cached input is billed at a tenth; without a cache the worst case is four times the old one. The other limits (80 rounds, 20 minutes, a full context window) do not change.
- **As before:** sub-agents' tokens are not counted here, and a provider that reports no usage never reaches this limit.
