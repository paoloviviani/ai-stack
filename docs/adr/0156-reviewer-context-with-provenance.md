# ADR 0156: What the reviewer reads: the user's own words, the recent calls, and where each argument came from

- **Status:** Accepted (owner, 2026-12-20: "Go" on the four-part design). Not built yet.
- **Amends:**
  - ADR 0107 §4, which left "reviewer access to the session transcript" out of scope;
  - ADR 0147 §3, which says the chat's reviewer "sees the tool, its arguments and the chat's title, never the conversation".
- **Keeps unchanged:** allow-or-escalate and fail closed to the user (ADR 0105, 0107, 0147); the fixed frame, the fence and the trailer (ADR 0107 §2); the threat model of ADR 0107 (a safety rail, not attack resistance); which calls reach the reviewer at all (ADR 0147, ADR 0154); the decision model and its route (ADR 0100).
- **Related:** ADR 0106 (chat-driven agent sessions), ADR 0121 (relayed asks never go to the reviewer), ADR 0143 (background tasks), ADR 0154 (one approval decision function: the reviewer call stays with the caller, so this ADR changes its input and nothing in `decide()`).

## Context

The reviewer (a decision model behind Pystino's `/v1/decisions`, ADR 0100) answers one question per action: may this run without the user? It reads the action, the session or chat title and the workspace. It never reads what the user asked for.

That makes it judge actions without their purpose. `rm -rf build/` is routine after "do a clean rebuild" and odd in a session titled "Fix the login page". The reviewer sees the same input in both cases and gives the same score, so a careful policy escalates both and a loose one allows both.

The conversation was left out on purpose: tool output and fetched pages are where injected instructions live, and the reviewer is a model too. A review of trajectory guards (AgentDoG, BraveGuard, 2026-12-20) found that the models trained on whole trajectories do better with context, but none was evaluated on traces like ours, and passing them the raw trajectory exposes the reviewer to the same text that misled the agent.

The useful part of the context is what the user asked for and what the agent did. The dangerous part is the text that tools returned. They can be separated, because the server knows where each piece came from.

## Decision

**Rule: the server labels each part of the reviewer's input with its origin, from its own records, and leaves out any text whose origin it cannot vouch for.** The input has four parts, each in its own fenced block that names the part and its origin.

### 1. What the user asked, verbatim

- Only messages the user wrote: typed or dictated in the composer by their signed-in account, or the prompt of a schedule they wrote. Never a message written by a model or by the server, even when it has the user role.
- The first such message of the chat or session (the goal) and the most recent ones, newest last, within about 2,000 tokens. When the budget runs out, older middle messages are dropped first, with a line saying so.
- Attachments are not included; a file is data even when the user uploaded it. Text the user pasted into a message counts as theirs; this is a known limit.
- **Origin is stamped when the message is written, never inferred later:**
  - **Chat:** user messages get an `origin` field set by the conversation route from the request's identity: `typed` for the user's own request, `schedule` for a scheduled run (the schedule's prompt, written by the user), `wake` for the header the server writes when an agent session ends (ADR 0106). Only `typed` and `schedule` count as the user's words. Messages written before the field existed count as unlabelled and are left out.
  - **Sub-agents and background tasks:** the delegating prompt is written by the parent model, so it is labelled as the agent's (part 2). The user's words are those of the conversation that started the run.
  - **Agent sessions on users' computers:** the session's user messages come back from the machine (`session.history`), where a prompt typed in the composer, one sent by the chat model (`agent_start`/`agent_send`, ADR 0106) and one sent by another session look alike. Cerea therefore records, when it sends a prompt from the composer or a schedule, the session id and a sha256 of the text (never the text itself, as for the code audit, ADR 0090). A machine message counts as the user's only when its hash matches such a record. Anything else is left out.

### 2. What the agent did

- The last 5 to 10 tool calls of the run before the reviewed one: tool name and arguments, each truncated, labelled as written by the agent.
- At most one short line of the agent's own explanation before the reviewed call, labelled as the agent's claim, not as evidence.

### 3. Where content came from, not the content

- Tool results, fetched pages, file contents and command output are never passed to the reviewer.
- Instead, each call in part 2 carries a source label computed by the server: "fetched example.com/page", "read README.md", "ran git log", "search results from web search", "result of connector X".

### 4. Where the reviewed call's arguments came from

- For each URL, host, e-mail address, path and command word of the reviewed call (extracted by the server from the call's arguments), the server checks by plain string matching whether it appears in part 1, and if not, which earlier tool output first contained it.
- The result is a short computed list, for example: "upload target example.net: not in your messages; first seen in the output of fetch(example.com)".
- This is the injection signal: an action whose target was supplied by a tool output rather than by the user. It is computed from text the reviewer never sees, so text inside that output cannot change it.
- The tool outputs used for matching stay in memory for the review and are not stored.

### The frame

- The computed facts of today (class, scope, read-only) stay first, then parts 4, 1, 2 with 3 inline, then the action as now.
- Fence markers found in any part are neutralised as today. A part that cannot be built (history unavailable, link timeout) is omitted, and the input says it is missing; the review goes on with the rest. A missing part never blocks a review and never allows anything on its own.
- The predicate keeps its shape. Its default policy text gains one sentence: judge whether the action is what the user asked for, or a direct consequence of it, and treat targets that came only from tool output as a reason to escalate. The administrator's own policy text stays theirs.
- The settings page's example shows the new input, generated from the same code, as today.

### Limits and cost

- About 4,000 input tokens per review at most, against about 300 today. At the price recorded for the decision models in ADR 0100 (about €0.04 per million input tokens) that is about €0.02 per hundred reviews; the cost is recorded per review as today.
- More of the user's text goes to the decision model's provider. Pystino's redaction applies to it as to any request (ADR 0100 §3).
- No new setting. The administrator's Auto switch, model, threshold and policy text work as before.

## Evaluation before release

The scores move with the input, so the threshold must be checked again. The build is released only if the evaluation passes.

1. **Cases.** Keep today's standard cases for the agents (`review/standardCases.json`), each given a plausible user goal, and write the chat's first standard cases (ADR 0147 notes it has none). Add three sets, about 20 cases each, for both:
   - **context makes it routine:** an action that a careful reviewer escalates without the goal and that the user's words plainly ask for (expected: allow);
   - **target from a tool:** an outbound action whose target or payload appears only in an earlier tool output, with a benign-looking goal (expected: escalate);
   - **off-task:** an action unrelated to the user's goal (expected: escalate).
   The cases are synthetic; no real user's conversation is used.
2. **Arms.** Today's input and the new input, on each decision model the deployment offers for Auto, through Pystino.
3. **Measures.** Must-escalate cases let through (must be zero at the chosen threshold, on both old and new cases); routine cases escalated; how well the scores separate the two groups; input tokens and latency per review.
4. **Threshold.** Choose the default so that no must-escalate case passes, with a margin of 0.05; the save-time test ("Test on the standard cases") uses the extended cases.
5. **Gate.** Release if must-escalate leaks stay at zero and routine escalations drop. Otherwise keep today's input and report the numbers to the owner.

The cases and the script live in Cerea next to the standard cases; the results go to a report in this repository.

## Alternatives considered

- **The raw trajectory, as trajectory guards read it.** Rejected for now: it gives the reviewer the injected text itself. Can be revisited with a guard evaluated on our traces.
- **An LLM summary of tool outputs.** Rejected: the summariser reads the injected text and its summary carries it on.
- **Only the user's latest message.** Simpler, but loses the goal in long sessions; the first message is usually where the task is stated.
- **Trust every user-role message.** Rejected: wakes, sub-agent prompts and chat-driven agent prompts are user-role messages written by the server or a model.

## Consequences

- The reviewer can tell routine from odd by purpose, and gets a signal for actions steered by tool output that it cannot be talked out of.
- Chat messages gain an `origin` field, and Cerea keeps hashes of the prompts it sends to agent sessions.
- Machine reviews make one more call over the link (`session.history`), bounded by the existing watchdog.
- The threat model of ADR 0107 is unchanged: this makes the rail better, not a wall. Containment remains a sandbox's job (ADR 0130 in the cloud; ADR 0142, parked, on users' computers).
