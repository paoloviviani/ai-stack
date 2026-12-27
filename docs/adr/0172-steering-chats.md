# ADR 0172: Sending a message while a chat is replying

- **Status:** Accepted (owner, 2026-12-24: asked for "chat steering, or at least message" queueing "in chat", then "Yes, all four" to the choices in Decision 1 to 4). The remaining points were chosen while designing. Built in Cerea #891 (waiting messages) and #897 (steering), released in Cerea 0.100.0 (2026-12-25); taking a message back safely (#903) in 0.101.0.
- **Backlog:** C402.
- **Builds on:** ADR 0164 (one agent loop), ADR 0169 (public API), ADR 0171 (compaction reads the same history).

## Context

A chat takes no message while it replies: the web's Send is replaced by Stop, and `/api/v3` answers 409 `reply_running`. Agent sessions already take one, either folded into the running turn (opencode) or held until it ends (the other engines).

## Decision

1. **Enter during a reply steers.** The model reads the message when its current round of tool calls ends. With no round left, the message is sent right after the reply. "Stop and send" is in the arrow beside Send, as in agent sessions.
2. **A waiting message shows above the box**, where the user can edit or cancel it. Several waiting messages go as one, in order, with a blank line between them. Only consecutive messages of the same sign-in are joined; another's go in the turn after.
3. **Stop does not send it.** It goes back into the box. The same happens when the reply fails. With no page open it stays on the server, marked as held, until one page or app takes it back.
4. **The reply ends at that round, the message follows, and a new reply goes on.** Nothing is injected inside a reply. A steered chat is therefore an ordinary chat: branches, edits, retries and export need no new case. History replay and compaction (ADR 0171) each need a small one: a reply that ended early may hold only tool calls, so a shortened history names the tools it ran, and its last results count towards the size of the chat.
5. **Waiting messages are kept on the server**, so they are sent with the page closed and after a restart, and every open page and app shows them. The message ids are chosen before sending, so a repeat after a crash cannot send twice.
6. **A message is sent as whoever wrote it**, with their sign-in, time zone and app abilities, not as the run it waited for (which may be a schedule's or another app's).
7. **The public API has the same**: add, list and withdraw waiting messages, and an event when they change. `reply_running` stays for a plain send.
8. **No new setting.**

9. **A reply paused for an approval or a question is as today:** the web sends at once under it, an app gets `reply_running` or adds a waiting message, which goes when the reply has really ended.

## Order of work

1. Waiting messages: server, public API, web. Useful alone, and can ship alone.
2. Steering: the loop ends the reply after a round when a message waits, and the model is told that the message came during its work.

## Alternatives considered

- **Inject the message into the running loop** (the hook sub-agents use). One unbroken reply, but the user's message would live inside the assistant's, and editing, retrying, branching, export and replay would each need a special case.
- **Keep the queue in the browser.** Smaller, but lost with the page and absent from apps.
- **Always wait for the end of the reply.** This is what remains if step 2 is not ready.

## Consequences

- A model that is only writing text cannot be steered; the message then waits for the end.
- A helper or a wait inside a round delays the message until it ends. "Stop and send" is the way out.
- Each steered part is a turn of its own, with its own limits, cost line and rate-limit count.
- The reply ends early only for a message that can go. When its sender could not send at that moment (no usable sign-in, a message limit reached), the reply goes on and the message is tried after it. If it is refused then too, it goes back into the box.
- The model is told, with the message, that it came while it was working. One real model, tried once on 2026-12-25, then carried on with its work, or stopped it when the message said so. Other models have not been tried.
- Taking a message back gives its content to one caller only, so that two windows do not both put it in their box. The caller names its withdrawal (`take`), and can repeat it for ten minutes if the answer is lost. A withdrawal that arrives before its message leaves a marker, and the message is then refused (Cerea #903).

## Amendment 2026-12-27: sub-agents no longer delay a message

Owner, 2026-12-27. A message sent while sub-agents work moves them to the background, so the round ends and the message is read at once (Cerea PR [940](https://github.com/paoloviviani/Cerea/pull/940), released in Cerea 0.103.0; rules in [ADR 0143](0143-background-tasks-for-the-chat.md), amendment of the same day). This replaces the second consequence above for sub-agents. A timer still delays it. Messages added through the public API do the same.
