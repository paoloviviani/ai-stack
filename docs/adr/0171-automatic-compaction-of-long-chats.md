# ADR 0171: Automatic compaction of long chats

- **Status:** Accepted (owner, 2026-12-22: "build it, percentage of the limit should be configurable. for the agents I assume it depend on the agent engine"). Built in [Cerea #822](https://github.com/paoloviviani/Cerea/pull/822), merged 2026-12-23, not released yet. The owner asked for the feature and the configurable percentage; the other choices below were made while building it.
- **Backlog:** C380.
- **Builds on:** ADR 0164 (one agent loop, which ends a turn's tool phase at 95% of the window).

## Context

A long chat was never summarized. As it grew, Cerea stopped sending the tool calls, tool results and reasoning of older turns, oldest first, but it always sent the text of every message. When the text alone was too long, the model refused the request and the user had to start a new chat. The amount of history was also estimated from its characters, although the provider reports the real count.

## Decision

1. **Near the limit, the oldest messages are replaced by a summary, for the model only.** The user still sees every message, and can open the summary in the answer where it was made.
2. **It is automatic, with one setting:** the percentage of the model's window at which it happens, 80 by default, 30 to 90, for the whole instance, in Administration (`CHAT_COMPACTION_PERCENT`). It happens earlier when the model's own reply allowance needs the room. There is no off switch.
3. **The model that answers writes the summary**, with the user's own token, so that access, privacy rules and cost are those of the chat.
4. **Recent messages stay whole**, about a quarter of the limit, always with the last user message. A later summary builds on the earlier one.
5. **The size is the provider's own count** when the last answer is complete and has one. In every other case it is estimated.
6. **The summary is stored on the last message it covers**, so it follows branches and is deleted with them. The messages themselves are never changed.
7. **Artifacts, files and pictures stay usable:** artifacts keep their versions, and tools can still open earlier files and pictures.
8. **Content cannot pass for the user.** The model that writes the summary sees each file and tool result in a marked block that the content cannot close.
9. **A failure never blocks the answer.** The turn goes on with the older reduction, and the summary is not tried again for three answers.

## Not included

- Coding agents, which compact with their own engine.
- Background tasks, which keep their own trimming when they are resumed.
- Models that report no context window: there is nothing to take a percentage of.
- A command to compact by hand, a setting per user or per model, and a choice of the model that writes the summary.

## Consequences

- One answer in a long chat takes longer, by the time of the summary (at most 10 minutes), and costs its tokens.
- A summary loses detail. The model can no longer quote what it covers, although the user can.
- The provider's prompt cache starts again after each summary, and holds between two of them.
- The quality of a summary and the time it takes were not measured with a real model. That check comes before the release (C380).
