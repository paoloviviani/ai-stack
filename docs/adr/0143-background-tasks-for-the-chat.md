# ADR 0143: Background tasks: the chat's sub-agents can outlive the turn, report back and be resumed

- **Status:** Accepted (owner, 2026-12-16: "I like it and I agree with all your ideas", with resumable tasks added; "full steam"). Released in Cerea 0.89.0 (2026-12-17).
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
