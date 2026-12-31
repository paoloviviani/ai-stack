# ADR 0143: Background tasks: the chat's sub-agents can outlive the turn, report back and be resumed

- **Status:** Accepted (owner, 2026-12-16: "I like it and I agree with all your ideas", with resumable tasks added; "full steam"). Released in Cerea 0.89.0 (2026-12-17). The amendment of 2026-12-22 is released in Cerea 0.96.0. **To be superseded by [ADR 0174](0174-chats-hand-work-to-agents.md#sub-chats)** once sub-chats are built (direction accepted 2026-12-30); until then it describes what Cerea does.
- **Related:**
  - ADR 0099 (delegates report back);
  - ADR 0106 and its amendments (the chat drives agent sessions; wake-on-session-end, cap 20 per chat per hour);
  - ADR 0075 (tool approvals);
  - schedules (background grant, parked approvals, server-started turns);
  - ADR 0115 (server sandbox).

## Context

The chat already runs sub-agents: `delegate` and `research` (`textGeneration/builtinTools/delegateTool.ts`, loop in `nestedAgent.ts`). Their limits:
- up to 3 in parallel and 10 per turn;
- 25 steps, 400k tokens and 8 minutes each;
- a full nested loop on the server with its own tool allowlist.

They are bound to the turn: the chat waits for them, and they end with it. Long research or multi-document work therefore blocks the conversation, and dies with a closed tab or a turn timeout.

Agent sessions on users' computers already work asynchronously: the chat starts them, they run on, and when one ends the chat is woken with the result (#621). Schedules run turns on the server without the user present, with a background grant and parked approvals.

## Decision

1. **A background task** is a chat sub-agent whose run is not tied to the turn.
   - It is a durable record: conversation, branch (the message that started it), title, task text, model, tool allowlist, budgets, state, result. Plus its **thread**: the sub-agent's own message history.
   - It runs on the server under the user's background grant, as scheduled turns do.
2. **Tools** (offered where background tasks are available):
   - `task_start(title, task, …)` returns a task id at once.
   - `task_send(task_id, message)` **resumes** a task. It continues the same thread with its full context (compacted if large) for a follow-up, a correction or the next step. It works on a running task (queued for its next step), a finished task, a cancelled one or an interrupted one.
   - `task_read(task_id)` returns the state, progress and result so far.
   - `tasks()` lists the conversation's tasks.
   - `task_cancel(task_id)`.
   - `delegate` and `research` keep their synchronous behaviour. A sub-agent running long can be **moved to the background** ("Continue in background" in the UI, or by the model), keeping its thread.
   - The tool descriptions say when to choose which: quick lookups stay in the turn; long research, many documents or waiting work go to the background.
3. **Report-back.** When a task finishes, fails or needs the user, the chat is **woken**, as on an agent session's end, under the same wake cap and the same check of gateway access in user scope. The wake turn presents the result in the conversation's current context ("the research you asked for earlier is done: …"). It does not answer an old question as if it were new. The result goes to the branch that started the task.
4. **Approvals.** A tool set to "ask" inside a task **parks** the card, as schedules do. The task shows "Needs you" in the panel and the chat, and resumes when the user answers.
5. **What a task can use.**
   - The server-side tools of the turn that started it.
   - Code runs only in the server sandbox (never the browser's Pyodide).
   - Browsing through the desktop app works only while that computer is online; otherwise the call fails clearly.
6. **Limits.**
   - Per task: the existing sub-agent budgets, applied **per run**. Each `task_send` is a new run with its own step, token and time budget, and the thread is kept.
   - Per user and per deployment: at most N tasks running at once (proposed 3 per user, configurable only by the operator). A further start is queued or refused with a clear message.
   - Spending: quota reservations and budgets as for any model call.
7. **Durability.**
   - A task survives a closed tab.
   - On a server restart, running tasks are marked **interrupted** and the chat is woken and told. The user or the model can resume them with `task_send`, so nothing is lost silently.
   - Threads are kept while the conversation exists, deleted with it (it joins `deleteConversationStorage`), and listed in the privacy and export paths like other conversation data.
8. **UI.**
   - "In this chat" gets one **Background work** section: background tasks, the agent sessions the chat started, and the chat's schedules, each with its state (Working, Needs you, Done, Interrupted, Cancelled), progress and Open, Resume and Cancel.
   - A task opens in a side view showing its thread.
   - A notification on completion uses the schedules' existing push and email path, where the user has it on.
9. **No new user setting.** The per-user concurrency limit is an operator setting.

## Consequences

- **Long work stops blocking the conversation and survives closed tabs and restarts.** Tasks can be continued with their context instead of starting over.
- **Mostly reuse:** the nested agent loop, the wake machinery, background grants, parked approvals, live updates of server-started turns, and the panel.
- **New:** the task record and runner, the tools, resume and compaction of a thread, and the panel section.
- **Risks:**
  - stale context at report-back (handled by the wake prompt);
  - cost (per-run budgets plus concurrency caps);
  - approval waits (parked and visible).

## Implementation order

1. The task record, runner and tools (`task_start`, `task_read`, `tasks`, `task_cancel`), with the wake on completion.
2. `task_send` resume, with thread compaction.
3. The panel section (Background work, unifying agent sessions and schedules), the side view and notifications.
4. "Continue in background" for a running `delegate`/`research`.
5. A routing eval: when to start a background task and when to stay in the turn.

## Amendment 2026-12-22: limits per sub-agent, and a transcript for every sub-agent

Owner, 2026-12-22. Built in Cerea PR [782](https://github.com/paoloviviani/Cerea/pull/782), released in Cerea 0.96.0 with the shared agent loop (ADR 0164).

- **Limits, in the turn and in the background alike.** They replace the 25 steps, 400k tokens and 8 minutes in the Context above:
  - 100 tool calls, each call counted;
  - 30 minutes;
  - 20 web pages, counted over both page-reading tools, where the whole turn used to share them (in
    0.96.0 each tool has its own 20; one count since Cerea PR
    [799](https://github.com/paoloviviani/Cerea/pull/799), released in Cerea 0.97.0);
  - no token limit. Compaction, the model's context and the gateway's quotas still apply.
- **Every count starts again** with each new run: once the sub-agent has reported and is continued, or when it is moved to the background. A pause for approval keeps the counts. At a limit it reports what it has.
- **Web pages.** At its page limit a read tool is taken away. `web_fetch` does not fetch a page again that failed for good; a temporary failure gets one more try.
- **Every sub-agent is listed in "In this chat"**, not only background ones, and opens in the side view with its transcript: what it was asked, what it wrote, each call with its result, and why a call failed.
- **Transcripts are stored** as long as the chat, removed with it and included in the user's export. Credentials are removed by pattern matching, which can miss one. Only the chat's owner can open them.
- **Consequences.**
  - One sub-agent can cost much more than before.
  - The time sub-agents work no longer counts towards the turn's own time limit, so a turn that runs several one after the other can last hours.
- **No new setting.**

## Amendment 2026-12-22: archive and delete

Owner, 2026-12-22. Built in Cerea PR [819](https://github.com/paoloviviani/Cerea/pull/819), released in Cerea 0.97.0.

- **Archive** takes a finished sub-agent or background task off the list in "In this chat". It stays under "Archived" in the same panel and can be brought back. A task that is continued comes back by itself.
- **Delete** asks first, then removes the stored transcript. For a task moved from a sub-agent's card, that includes the transcript the card left. The chat's messages do not change: the card keeps its steps and answer and says that the transcript is deleted, and a task result the assistant already read stays in the message that read it.
- **A working one is refused.** A task is cancelled first; a sub-agent ends with its turn.
- **Stored as marks on the conversation** for sub-agents, because their list comes from the messages; tasks carry their own archive date.
- **No new setting.**

## Amendment 2026-12-24: the chat tidies its own helpers

Asked for by the owner, 2026-12-23. Built in Cerea PR [873](https://github.com/paoloviviani/Cerea/pull/873), released in Cerea 0.98.0. The choices below were made while building it.

- **One tool, `helpers`,** lists, archives, restores and deletes the chat's sub-agents and background tasks, with the rules of the panel: a working one is refused.
- **"Clean up" archives,** because that can be undone. The model is told to delete only when the user asks to delete. There is no approval card.
- **Archiving everything skips a task that needs the user or was interrupted;** it is archived only when it is named.
- **Nothing is deleted when nobody is watching:** a scheduled run, or a turn the chat starts by itself, can archive but not delete, also when it continues after an approval (Cerea PR [878](https://github.com/paoloviviani/Cerea/pull/878)).

## Amendment 2026-12-24: finished work folds under Completed

Asked for by the owner, 2026-12-24. Built in Cerea PR [890](https://github.com/paoloviviani/Cerea/pull/890), released in Cerea 0.99.0. In **In this chat**, sub-agents and background tasks that are done sit in a **Completed** section, closed until clicked. Those that failed, were stopped, cancelled or interrupted, or need the user stay in view. No new setting.

Since 2026-12-26, at the owner's request, a chat's finished agent sessions fold there too (Cerea PR [926](https://github.com/paoloviviani/Cerea/pull/926), released in Cerea 0.102.0). Finished means idle: the turn is over and nothing under it is running or waiting for the user. A stopped session reads Idle, so it folds. One that failed, or whose state is unknown, stays in view.

## Amendment 2026-12-27: a message moves working sub-agents to the background

Owner, 2026-12-27: "Continue in background is yet another knob", and "sending a message should automatically trigger continue in background"; then "Remove the button". Built in Cerea PR [940](https://github.com/paoloviviani/Cerea/pull/940), released in Cerea 0.103.0. The cases below were settled while building it.

- **Sending a message is the user's way to move them.** The reply then ends, the message is answered at once, and each result comes back to the chat as any task's does. The button is gone; the assistant can still start background work itself, and the API call behind the button stays for apps.
- **All working sub-agents of the reply move, or none:** one left behind would hold the reply anyway. None moves when they do not all fit under the limit on running tasks, when the user's background access could not carry them, or when the message could not be sent now (a message limit). The message then waits, as before, and the cards say why.
- **An action is not made twice.** A model request or a read of Cerea's own is cut off and made again by the task. A round with a connector's call finishes first, which can delay the message by up to that call's time limit.
- **Approvals.** A sub-agent that carries on after an approval can move too. One paused for an approval still holds the reply; its working siblings move all the same, so that only the answer is left to wait for. After a move, a call that needs approval is refused in the task, which then needs the user (Decision 4 as built).
- **A message taken back** after they moved changes nothing: they stay in the background.
- **Timers are not changed:** a message still waits for them, unless the user ends the wait.
- **No new setting.**
