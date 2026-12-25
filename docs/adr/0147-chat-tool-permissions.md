# ADR 0147: Chat tool permissions: read-only always runs, Ask for writes, and Allow or Auto chosen by the administrator

- **Status:** Accepted (owner, 2026-12-18). Part 1 (read-only tools) and sub-agent approvals are released in Cerea 0.91.0 (#699, #700, #702). Part 2 (Auto for the chat) and the unattended-run wording are amended on 2026-12-18 from the owner's words and released in Cerea 0.92.0 (#708).
- **Amends:**
  - ADR 0075 (the tool-calling permission framework) for the chat;
  - ADR 0107 and ADR 0109, by bringing their decision-model reviewer ("Auto") to the chat's tools.
- **Keeps:**
  - ADR 0123 (Allow is allow);
  - the browser's own gate (ADR 0131, ADR 0144);
  - the cards that always confirm (a schedule until the amendment of 2026-12-25, acting on a coding session).
- **Scope:** the chat's tool calls: connectors (MCP), including sub-agents, background tasks and scheduled runs. The /code panel's agents keep Plan · Ask · Allow (ADR 0097, ADR 0109).

## Decision

The owner's words: "read only tools always approved by default, no exception, no knob to touch", "chat should be a simple, no knobs tool. a decision model should not be another option to select", "two options, like now".

1. **Read-only tools always run.** A tool the connector marks read-only (`readOnlyHint: true`, not `destructiveHint: true`) runs without a card in every mode and in every kind of run. No setting turns this off, for users or administrators.
2. **The chat keeps exactly two options:**
   - **Ask:** asks only for tools that write or act. It never asks for read-only tools.
   - **The second option is either Allow or Auto, never both:**
     - **Allow** (as today): every call runs without a card.
     - **Auto:** a decision model reviews each writing call and either lets it run or escalates it to the user as a card. Auto never refuses on its own, and when the reviewer can't decide it falls back to a card (allow-or-escalate and fail closed, as in ADR 0107 and ADR 0109).
3. **Auto goes through Pystino, like the agents' reviewer** (owner 2026-12-18): one call per writing tool call to the gateway's decision route (`POST /v1/decisions`, ADR 0100), using the same reviewer code as the agents (`src/lib/server/review/`). That brings the same accounting, quotas and model access: the call is made with the user's own token, so it is billed to their own group and quota. Anything that isn't a clear probability escalates to a card (no sign-in, quota used up, timeout, a call too long to review, three failures in a row, the hourly cap). Cards that always confirm are never reviewed, and a connector's read-only tool never reaches the reviewer. Each decision goes to the review log under the computer "Chat".
4. **The administrator decides which second option the deployment offers,** Allow or Auto. Users see one label, two choices in total, and no reviewer setting of their own. For Auto the administrator also sets, once for the deployment and in the same way the agents' reviewer is set per user (owner 2026-12-18: "the admin chooses whether to offer it, the model, and the prompt ... admin side and not user side"):
   - the **decision model** (a Pystino model of `kind: decision`);
   - the **threshold** (0.50 to 0.99, default 0.85);
   - the **policy text**, inside the fixed frame (the frame, the data fence and the trailer are code, as for the agents). The default text is worded for a chat assistant's tool call, and the reviewer sees the tool, its arguments and the chat's title, never the conversation.

   Auto needs a model to be saved. A deployment set to Auto with no usable reviewer (no model, `CHAT_AUTO_PERMISSIONS=false`) gives users cards, never Allow.
5. **Auto in sub-agents and other runs** (owner 2026-12-18):
   - **A sub-agent's writing call** goes to the same reviewer through Pystino.
     - If the reviewer approves, the call runs.
     - If it escalates, the card reaches the user through the parent turn (C317).
     - Until C317 exists, an escalated call is refused with the existing "needs your approval" message, so nothing runs unreviewed.
   - **A background task** waits for the user (`needs_user`): a call that needs approval, and that the reviewer sends on, ends the task `needs_user` with the tools named, and the chat asks on its own card.
   - **A scheduled run** is unattended and never asks (owner 2026-12-18: "not for scheduled definitely, they are expected to be unattended"):
     - read-only tools always run;
     - with Allow as the second option, calls run;
     - with Auto, the reviewer decides, and a call it sends on is **not run and does not stop the turn**: the model gets a tool result saying the run is unattended and the call cannot be used, and carries on;
     - a schedule in Ask mode never runs a call that needs approval, with the same reply.
6. **Unchanged:**
   - the browser keeps its gate (reads and typing run, commits ask);
   - cards that always confirm still always confirm;
   - an unattended run with nobody to ask does not run what would open a card, as today, but now tells the model so in plain words (the run is unattended, the call cannot be used) and the turn goes on.

## Consequences

- **Build in two parts:**
  - Part 1 is read-only tools running without a card (backlog C316, being built).
  - Part 2 is Auto for the chat (backlog C313): the reviewer applied to chat tool calls, plus the administrator's choice between Allow and Auto. The administrator's choice is one deployment setting, approved here by the owner.
- **Trust:** a read-only mark comes from the connector. A connector that lies could mark a write as read-only. The card protects against the model misusing a tool, not against a hostile connector; that is a connector-trust question, decided when a connector is added.
- **Sub-agents** benefit at once from part 1. Asking through the parent's card (C317) shipped in Cerea 0.91.0.
- **Built in part 2 (2026-12-18):** the administrator's section, the reviewer in the main loop, in sub-agents and in background tasks, and the unattended wording. Not built: the "Test on the standard cases" button for the chat's policy (the agents have one; the chat's default text has no standard cases yet).
- **Open:** a call the reviewer allowed shows no mark on the tool's details yet; only the review log records it.

## Amendment 2026-12-20: the reviewer reads the user's own words (ADR 0156)

§4's "never the conversation" changes: the reviewer also reads the user's own messages on the turn's branch (only those whose `origin` is `typed`, or `schedule` when a person wrote the schedule's prompt), the run's recent tool calls with source labels inside the untrusted fence, and a server-computed origin for each outbound target of the reviewed call. Tool results are never passed whole. For sub-agents and background tasks, the user's words are those of the conversation turn that started the run.

## Amendment 2026-12-25: creating a schedule follows the chat's option

Owner, 2026-12-25: "Can we also have schedule creation by chat subject to ask/allow? Now it's asking even under always allow". Creating a schedule is no longer a card that always confirms. On Ask it asks, on Allow it is made at once, on Auto the reviewer decides. There is still no "always allow" for this one tool, because it would outlive the chat it was given in. A turn that nobody started and that is resumed later still asks. Built in Cerea #900 (merged 2026-12-25, not released). What a scheduled run may do to its own schedule is [ADR 0173](0173-scheduled-runs-manage-their-schedule.md).
