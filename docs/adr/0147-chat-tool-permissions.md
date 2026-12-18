# ADR 0147: Chat tool permissions: read-only always runs, Ask for writes, and Allow or Auto chosen by the administrator

- **Status:** Accepted (owner, 2026-12-18). Recorded from the owner's words; the build follows.
- **Amends:**
  - ADR 0075 (the tool-calling permission framework) for the chat;
  - ADR 0107 and ADR 0109, by bringing their decision-model reviewer ("Auto") to the chat's tools.
- **Keeps:**
  - ADR 0123 (Allow is allow);
  - the browser's own gate (ADR 0131, ADR 0144);
  - the cards that always confirm (a schedule, acting on a coding session).
- **Scope:** the chat's tool calls: connectors (MCP), including sub-agents, background tasks and scheduled runs. The /code panel's agents keep Plan · Ask · Allow (ADR 0097, ADR 0109).

## Decision

The owner's words: "read only tools always approved by default, no exception, no knob to touch", "chat should be a simple, no knobs tool. a decision model should not be another option to select", "two options, like now".

1. **Read-only tools always run.** A tool the connector marks read-only (`readOnlyHint: true`, not `destructiveHint: true`) runs without a card in every mode and in every kind of run. No setting turns this off, for users or administrators.
2. **The chat keeps exactly two options:**
   - **Ask:** asks only for tools that write or act. It never asks for read-only tools.
   - **The second option is either Allow or Auto, never both:**
     - **Allow** (as today): every call runs without a card.
     - **Auto:** a decision model reviews each writing call and either lets it run or escalates it to the user as a card. Auto never refuses on its own, and when the reviewer can't decide it falls back to a card (allow-or-escalate and fail closed, as in ADR 0107 and ADR 0109).
3. **Auto goes through Pystino, like the agents' reviewer** (owner 2026-12-18): one call per writing tool call to the gateway's decision route (`POST /v1/decisions`, ADR 0100), using the same reviewer code as the agents (`src/lib/server/review/`). That brings the same accounting, quotas and model access. Anything that isn't a clear probability escalates to a card.
4. **The administrator decides which second option the deployment offers,** Allow or Auto. Users see one label, two choices in total, and no reviewer setting of their own.
5. **Auto in sub-agents and other runs** (owner 2026-12-18):
   - **A sub-agent's writing call** goes to the same reviewer through Pystino.
     - If the reviewer approves, the call runs.
     - If it escalates, the card reaches the user through the parent turn (C317).
     - Until C317 exists, an escalated call is refused with the existing "needs your approval" message, so nothing runs unreviewed.
   - **A background task** waits for the user (`needs_user`).
   - **A scheduled run**, with nobody to ask, refuses.
6. **Unchanged:**
   - the browser keeps its gate (reads and typing run, commits ask);
   - cards that always confirm still always confirm;
   - an unattended run with nobody to ask refuses what would open a card, as today.

## Consequences

- **Build in two parts:**
  - Part 1 is read-only tools running without a card (backlog C316, being built).
  - Part 2 is Auto for the chat (backlog C313): the reviewer applied to chat tool calls, plus the administrator's choice between Allow and Auto. The administrator's choice is one deployment setting, approved here by the owner.
- **Trust:** a read-only mark comes from the connector. A connector that lies could mark a write as read-only. The card protects against the model misusing a tool, not against a hostile connector; that is a connector-trust question, decided when a connector is added.
- **Sub-agents** benefit at once from part 1. Asking through the parent's card (C317) remains separate.
