# ADR 0174: A chat hands work to agents, and follows it, without being steered

- **Status:** Partly accepted. **Sub-chats are approved for building** (owner, 2027-01-01); nothing is released.
  - **[Sub-chats](#sub-chats):** the direction is accepted (owner, 2026-12-30: "Very good, go ahead with the ADR"), and so is building them (2027-01-01). That section says which parts he decided and which are proposed.
  - **Point 2** (the chat answers its sessions' questions) is decided in principle (owner, 2026-12-26).
  - **The rest is proposed** (2026-12-26). Points marked **Owner** are his to choose.
- **Backlog:** C428.
- **Builds on:**
  - ADR 0106: a chat drives agent sessions, and picks up when they end;
  - ADR 0143: helpers and background tasks;
  - ADR 0099: sessions on a computer report back to the session that started them;
  - ADR 0147 and ADR 0156: who approves a tool call, and what the reviewer reads.
- **Based on:** reading Cerea's main branch at `119257ee` (2026-12-26), and 0.107.0 for the section on sub-chats. No model was run for the original text; see the [result of 2027-01-02](#result-on-mistral-5-nano-2027-01-02).

Words used here: a **helper** is a sub-agent of the chat on the server, in the turn or as a background task, as Cerea has them today. A **sub-chat** is what replaces both. A **session** is a coding agent on one of the user's computers. **Handing off** means giving work to any of them.

## Context

The owner's complaints (2026-12-26):

- handing work off takes too much steering, and models do not do it enough;
- it is both too visible and not visible enough: a whole session shows everything, and adds clutter;
- it should just work, with nothing to set or tune. He thinks the software around the model matters here more than the model does.

Much of the plumbing exists. A chat can start, message, read, stop and delete sessions. It picks up by itself when one ends, once the user has given it background access. Since Cerea 0.102.0, a chat owns the sessions it started ([Cerea #922](https://github.com/paoloviviani/Cerea/pull/922)), and finished ones fold away in the panel. The code explains a good part of what is left.

### Why models hand off too little

- **There are four ways to hand off, each explained on its own.** `delegate`, `research`, `task_start` and `agent_start` each bring a paragraph to the system prompt (`agentSessionPrompt.ts`, `backgroundTaskPrompt.ts`). Each has its own line against using it for a quick lookup, but nothing sets the four side by side, and nothing says when a session is better than a helper.
- **Much of the text is about other things.** About half of the paragraph on sessions (804 of 1,526 characters) is about stopping and deleting them. The one on `delegate` spends as much on when not to use it as on when to.
- **For sessions, the only situation described is "something has to be done or checked on one of the user's computers".** A piece of coding work that would go better in a session of its own is not mentioned.
- **We do not measure it.** The routing evaluation has three requests that should become a background task. Two of them tell the model that the user will wait or that it should work in the background, and the third asks for a list "when you are done". No case expects `delegate` or `research` to be used within the turn, and no case is a long job that turns out to deserve handing off halfway.

Coding sessions had the same fault. ADR 0099 found that their instructions taught "caution and not the situation", and replaced them with a table of situations. The chat never got the same treatment.

### Why it needs steering afterwards

- **A session's question stops everything until the user comes.** The chat is not told: only an end wakes it. `agent_read` shows it the question's text without the choices. No tool can answer it, and `agent_send` refuses a session that is working.
- **On Ask, every start and every message is a card**, also a follow-up to a session the user has already let this chat start. ADR 0099 dropped that card between a session and the ones it started itself.

### Why it is too visible, and not visible enough

- **Too visible:** every start and every message adds a full card, and an earlier card stays when a newer one appears. When the chat picks up, its instruction is drawn as if the user had typed it: `[Agent session "…" on … finished] Read the result with agent_read (deviceId …, sessionId …)`.
- **Not visible enough:** the card has a title, a computer and a state. It does not say what was asked, what the session is doing now, or what came out. The result comes in the chat's reply once it picks up; until then the user has to open the session. A line above the message box says when a session needs the user, but nothing there says that work is under way.

## Decision (proposed)

### 1. One rule for handing off, by situation

One short text replaces the separate paragraphs, and is written from what is on offer in that turn:

| The situation | What the chat does |
|---|---|
| Quick, or needs back and forth with the user | Does it itself |
| Must happen on a computer, or is a piece of coding work with a clear end | A session there |
| A lot to read for a short answer, or work that stands on its own | A sub-chat |
| Independent parts | Several sub-chats in one step |

- **The test is simple:** a lot goes in, little comes out, and it can be described without this conversation. When the result is as large as the material, handing off gains nothing. The same rule is in [Harness²](https://github.com/google-research/harness2/blob/main/harness2/core/prompts.py), and Claude Code's [guidance](https://code.claude.com/docs/en/sub-agents) is close to it.
- **The chat does not ask whether to hand off.** It does it and says so in one sentence.
- **It does not choose whether to wait.** Cerea does ([How the parent waits](#how-the-parent-waits)).
- **It may change its mind halfway,** and hand off the rest of work that turns out long.
- The rules on stopping and deleting move to the descriptions of those tools. The limits that the code enforces do not change.
- The new text is no longer than what it replaces.

### 2. The chat answers its sessions' questions

**Decided by the owner (2026-12-26):** the chat's model answers a session's question from what it already knows, and passes on what it should not answer. Which is which is left to its judgement. The rest of this point is proposed.

- **A question wakes the chat**, as an end does, with the choices offered. It answers, or leaves the question to the user and says why in one sentence. It is told to leave anything risky, and anything only the user can know.
- **Only questions, never approval cards.** A card that asks to allow a command or an edit goes to the reviewer or the user, as today, and the chat gets no tool that answers one. Questions raised by an engine's plan tools, which may let a session leave Plan, always go to the user.
- **A question can still ask for permission in words** ("may I push this?"). Code cannot recognise that, so it rests on the model's judgement, as the owner chose. In a session on Allow, no card follows the answer.
- **Only for sessions this chat started and was the last to message**, because only the last chat to message a session is picked up. Any other question goes to the user, and so does one from a session's own subagent, at least at first.
- **The user can answer first.** The card stays where it is, and the first answer counts.
- **The notification waits** while the chat decides, for a minute at most. It goes out at once when the chat cannot run: it is busy or waits for the user itself, it has no background access, or it has reached the limit of 20 pick-ups an hour. The wait has to be short, because on Vibe and goose galopin withdraws a question after 270 seconds. A pick-up today waits 20 seconds or more after its cause; a question should skip that.
- **It is never passed off as the user's.** The session is told that the chat answered, and the chat shows the question and the answer. Today a reply to a question does not say who gave it, so galopin's protocol has to change. On Vibe and goose, galopin words the answer and can say so. opencode has its own question tool, and there it is **open**: the note could go into the text of the answer, which has not been tried. Until that works, questions from opencode go to the user.
- **The reviewer is told too.** Today any answered question makes it treat the user's words as incomplete, so it lets less through (ADR 0156). A chat's answer has to be recorded as the chat's: never the user's words, and no reason for more cards.
- **The question is untrusted text**, like everything a session writes. The chat answers from the user's words, and does not follow instructions found in the question.

### 3. One line for each piece of work

- **In the conversation, one line for each session or sub-chat**, where it was started: what was handed off, its state, and what it is doing now or what came out. It changes in place, so a second message to the same session adds no second card. It opens the session or the sub-chat in the side panel.
- **The line grows only when it needs the user**, to show the question or the approval.
- **The pick-up is drawn as a small note** ("*Fix the login test* finished"), not as a message from the user.
- **Above the message box, one line sums up** what is under way: "2 working, 1 needs you". It is the line that exists today for "needs you", and it opens **In this chat**.
- What a session is "doing now" would be the title of its latest step. No model is called to write it. The list of sessions does not carry it today, so it needs a small addition in galopin or a read of the transcript. The first version can do without.

### 4. No card for a follow-up (**Owner**)

On Ask, starting a session keeps its card. A message to a session that this chat started needs none, as between a session and the ones it started (ADR 0099). This would amend ADR 0106, which puts `agent_send` under the chat's approval setting. The session's own permission step still applies to what it then does. Without this, answering a question (point 2) would need a card, which would defeat it.

### 5. No setting

Nobody chooses how much a chat hands off. The default model for sub-chats is the one choice (owner, 2026-12-31), and it does not change when work is handed off. A chat where nothing deserves it behaves as today.

## Not decided

1. **The open parts of sub-chats.** See [Still open](#still-open). *Any chat, or one main chat for each project*, which stood here, is settled: both work at once.
2. **How far to go (Owner).** The points on agent sessions (2, 3 and 4) are useful without sub-chats, and the work can stop after any of them.

## Sub-chats

**The direction is accepted (owner, 2026-12-30), and building is approved (2027-01-01).** Removing helpers and background tasks comes last, and only after the owner has seen exactly what disappears and agreed to it. This section replaces "Threads are chats" of 2026-12-28. The claims about today's code come from reading Cerea 0.107.0 (`ce7860d4c`); nothing was run or measured.

A **sub-chat** is a full chat with a parent: the chat that started it. It takes the place of helpers and of background tasks.

### Decided by the owner

- **Helpers go completely, and so do background tasks.** Two ways to hand work off inside Cerea would make the model choose between them, and small models are bad at that. Work on the user's computers stays in agent sessions.
- **One tool starts a sub-chat.** The model decides only whether to hand off. It can start several in parallel.
- **The parent waits inside its reply,** then answers with all the results.
- **Cerea ends the wait, not the model:** when the user writes, or when the work runs long. The sub-chats carry on, and the parent is woken with their results. Nothing is converted, because they were chats from the start.
- **They show only in the side panel of the parent,** collapsed when completed, and in no list of chats.
- **Sub-chats and agent sessions are equals in that panel** (2027-01-01): one list, the same kind of row, completed ones collapsed. Agent sessions that a chat started also stay in the lists where they are today; sub-chats appear in none.
- **One level** (2026-12-28). A sub-chat starts no sub-chats.
- **A parent is not the user** (2026-12-28). What it writes in a sub-chat is marked as coming from a chat, and never counts as the user's words or approval.
- **Sub-chats have their own default model** (2026-12-31), chosen by the user in Resources > Models, beside the default for new chats. It is built together with sub-chats, not before.
- **No mode to choose** (2026-12-28). Any chat can start sub-chats. A main chat is just a chat that somebody works from.
- **Python with nobody watching** runs in the server sandbox only (2026-12-28).
- **Old background tasks** need not stay readable (2026-12-28).
- **Capacity is handled carefully and documented** (2026-12-28).
- **"Runs long" is 10 minutes** (2027-01-01), to be corrected with measured times. A scheduled chat waits until all its sub-chats have ended, because nobody is watching it.
- **Six sub-chats at once for each user,** over all chats, and the rest queue (2027-01-01).
- **A sub-chat's question goes to its parent first** (2027-01-01). The parent answers from what it knows, or asks the user. Approval cards do not change.
- **A sub-chat can read all the files of its parent,** and the files it makes appear in the parent with its result (2027-01-01).

**Dropped from the text of 2026-12-28,** because there are no helpers left: turning a working helper into a thread, and holding back a message in a thread until its helpers are done.

Everything from here to the end of the section is **proposed**, unless it says otherwise.

### The tools

| Tool | What it does |
|---|---|
| **Hand off** | A title and a task. It starts a sub-chat, and its result is the sub-chat's answer. With the id of an existing sub-chat, it sends that one a follow-up instead, and waits in the same way. If that sub-chat is still working or waits on a card, the follow-up is queued there like a message from the user (ADR 0172), marked as the parent's. |
| **Manage** | Lists, reads, stops, archives, restores and deletes this chat's sub-chats. |

- **These two replace eight:** `delegate`, `research`, `task_start`, `task_send`, `task_read`, `task_cancel`, `tasks` and `helpers`.
- **Several in parallel** are several calls in one step, as with `delegate` today.
- **There is no "in the background" argument.** The wait costs nothing (next section), and the user ends it by writing.
- **The model of a sub-chat,** in this order: the one the user asked for in the chat; the user's default for sub-chats; the parent's model, when no default is chosen or the user can no longer use it. A follow-up keeps the sub-chat's model.
- **The rules for tidying stay** as they are for helpers (ADR 0143): a working one is refused, and a reply that runs without the user can archive but not delete.
- **The administrator's switch** for sub-agents becomes the switch for sub-chats.

### How the parent waits

**The parent's reply is parked, not kept running.** Cerea already stores a reply that waits for an approval or for code, ends its run, and continues it when the answer comes. A round with several open calls continues only when the last one is settled (`parkedSweeper.ts`, `roundJoin.ts`). Waiting for sub-chats becomes one more reason to park.

- **A waiting parent uses no model, no server slot and no time limit,** and a restart does not lose it. A helper today lives in the memory of one process, inside the parent's call.
- **So parents cannot block their own sub-chats.** If they held a slot while waiting, enough waiting parents could fill the server and leave no room for the work they wait for.

**The wait ends at the first of these:**

| What happens | What the parent does |
|---|---|
| **All its sub-chats have ended** | Continues the same reply with all the results. No wake-up is used. |
| **The user writes in the parent** | The reply ends at once, without another call to the model, and the message is answered next. The results that are ready are already in the chat; the others come by wake-up. A parked reply that continues already looks for such a message before it calls the model (ADR 0172); new is that the message makes it continue. A message that cannot be sent yet, for example because of a rate limit, does not end the wait. |
| **10 minutes have passed** | Continues with the results that are ready, says what is still running, and ends. The rest comes by wake-up. This does not apply to a scheduled chat. |
| **The user presses Stop** | The reply ends, and the sub-chats it was waiting for stop too, as helpers do today. Those from earlier replies carry on; each has its own Stop. |

**Why 10 minutes ("runs long").** The wait costs nothing, so the limit is only there for the user: it is when a partial answer is worth more than a complete one later. A short limit cuts answers in two, and a small model may present the first half badly. A long limit leaves the user looking at a reply that says nothing. It is a fixed number, counted from the start of the wait, and time spent queuing or waiting for an approval counts. The baseline runs record how long real hand-offs take, and the number is set from that.

**A step can hold more than hand-offs.** When the parent also made a call that needs approval, asked the user something or runs code in the same step, that call holds the reply as today, also after the wait for the sub-chats is over. A message then waits for the user's answer, as it does now.

**Without background access,** or where the operator has switched off work that runs without the user, sub-chats still work: like a parked reply that continues today, they run on the user's own sign-in while it lasts. What is lost is the wake-up. A result that arrives after the wait then marks the chat unread, notifies the user, and is given to the parent with its next reply. That needs its own path, because replies run by the server use the background grant today. Helpers work without that grant now, so sub-chats must not start to require it.

**Each result is delivered once,** in the waiting reply or by a wake-up, never both. Whoever takes it marks it in one step in the database.

**Three traps found in the code:**

- **A parked reply gets fresh limits each time it continues** (80 rounds, 20 minutes, 2.5 million weighted tokens). A chat that keeps handing off could go on without end. The limit of 10 hand-offs in one reply, which helpers have today, must therefore be counted over the whole reply, follow-ups included.
- **A reply that continues takes no server slot.** Only schedules and wake-ups count towards the 100 ([Capacity](#capacity)). Parents that continue, and sub-chats that continue after an approval, would run outside the limit, so they have to be counted too.
- **A chat that waits on a card is not "busy" for the wake-ups.** `conversationBusy` looks only for a reply that is being generated. An agent session that ends while the parent waits could then start a second reply under the unfinished one. Waiting for sub-chats has to count as busy, for wake-ups and for schedules that write in the same chat.

### When a sub-chat has ended

- **It has ended when its reply is over and nothing under it is working or waiting for the user.** This is the rule for agent sessions. Its last reply is the result. A wake-up of the sub-chat that is queued or running, and a message that waits there, count as work: after an agent session ends, its chat is woken 2 to 60 seconds later, and in that gap the last reply is still the old one. If that wake-up cannot run (the hourly limit, no access), the sub-chat has ended, and its result says that the session's result was not read.
- **The result is data, not instructions,** as with helpers today: a sub-chat may have read untrusted pages.
- **A sub-chat that failed, was stopped, hit a limit or was cut short by a restart says so** in its result. The parent can continue it with a follow-up.
- **The user can write in a sub-chat at any time.** While the parent waits, that extends the work, and the parent gets the last reply. After the result was delivered, a reply to the user's own message does not wake the parent; its next reply is told in one line that the user went on there. Otherwise, a user who works in the sub-chat would set off a reply in the parent each time.

### Limits

**A sub-chat has the limits of any chat's reply. Helpers' own limits go.**

| | Helper today | Sub-chat |
|---|---|---|
| Tool calls | 100 | 80 rounds, each of which can hold several calls |
| Time | 30 minutes | 20 minutes of tool use, 30 minutes for the whole reply (the operator's `CHAT_TURN_MAX_MINUTES`) |
| Tokens | No limit | 2.5 million, weighted |
| Web pages | 20 for both page-reading tools together | Those of a chat's reply: 20 with `web_fetch`, and 20 with the structured reader |
| At once | 3 in a reply, plus 3 background tasks for each user | 6 for each user, over all chats |
| In one reply | 10 started | 10 started or continued |

- **Long research can stop earlier than today,** at 20 minutes or at the token limit. The result then says so, and a follow-up continues the sub-chat with fresh limits. [ADR 0178](0178-long-work-in-one-reply.md) would raise the limits for every reply, sub-chats included. No separate, higher limit for sub-chats is proposed.
- **The text a reply gets at its limit** tells the user to write "continue". In a sub-chat it has to report to the parent instead.

### Capacity

**A requirement of this work (owner, 2026-12-28).** The limit of 4 replies without the user, which stood here, has been 100 for each server process since Cerea 0.105.0 ([Cerea #961](https://github.com/paoloviviani/Cerea/pull/961)). It covers schedules and wake-ups, and would cover sub-chats. The model server is now what limits them.

- **A sub-chat takes a slot only while it generates.** One that waits for an approval, and a parent that waits, take none.
- **Six at once for each user, over all chats.** That is what one chat can reach today: 3 helpers and 3 background tasks. It keeps one user from filling the 100 slots and holding up everybody's schedules. The operator's setting for background tasks (`BACKGROUND_TASKS_MAX_PER_USER`) takes this role, so there is no additional setting. Its default goes from 3 to 6. A value the operator has set is kept and then counts sub-chats, which the release notes say.
- **More than that queue** instead of being refused, oldest first, and the panel shows them as waiting to start. A refusal makes the model try again or do the work itself.
- **When all 100 slots are taken,** a sub-chat waits and tries again, as a wake-up does.

Sub-chats are not released before the documentation for operators says how many can run, how the room is shared, what happens at each limit and what the user sees, and how to find out how many replies at once the model can serve. The numbers in it are measured.

### Approvals and questions

- **A sub-chat follows the parent's approval setting.** An approval parks the sub-chat's own reply, as in any woken chat. Today a helper's approval parks the parent's reply; this is no longer needed.
- **The card shows in the parent,** on the line of the sub-chat that asks, and in the sub-chat itself. It is one card, and the first answer counts. Several sub-chats can ask at the same time.
- **Allow for this chat covers the parent and all its sub-chats,** as it covers all helpers today. A sub-chat kept as its own chat takes a copy of what was allowed.
- **The parent keeps waiting while a card is open,** up to the 10 minutes. If the user answers in time, everything still ends in one reply. After that the card stays, and the parent's row in the sidebar says "Needs you". A card nobody answers is refused after an hour, as today (the default), and the sub-chat goes on without that call.
- **Nobody there to approve:** a sub-chat started by a scheduled run follows that run's rule. On Ask, a call that needs approval is refused.
- **A sub-chat does not ask the user questions while it works for its parent.** It ends its reply with what it needs to know. The parent answers with a follow-up from what it knows, or asks the user. This is the owner's rule for agent sessions (point 2), and the parent is the one who has the context. When the user writes in the sub-chat, it can ask them like any chat.
- **The reviewer (Auto)** gets the user's words from the parent, marked as said there, and the words the user typed in the sub-chat. The task that the parent wrote is marked as written by a model, as a helper's is today (ADR 0156).

### What a sub-chat starts with

**This is the main cost of dropping helpers.** An ordinary chat sends up to 49,800 characters of instructions and tool definitions with every request, about 12,000 tokens (the limit in `promptBudget.spec.ts`; connectors, memory and projects come on top). A helper sends a few hundred characters of instructions and only its web and connector tools. A small lookup would then pay for a full chat on every step.

- **Taken over from the parent:** project and its knowledge, connectors, approval setting and background access; the model too, unless another one is chosen ([The tools](#the-tools)). **Not** the conversation: the task has to say everything, as today.
- **A short start:** the tools for the web, connectors, knowledge and files at once, and the instructions for documents, artifacts and Python only when the sub-chat needs them, as connectors already load on demand (ADR 0104).
- **To be measured against that:** starting with exactly the parent's instructions and tools. Where the model server caches the start of a request, that part would cost little if the sub-chat runs on the parent's model, and there is nothing extra to maintain. It still fills the context window.
- **Shorter texts can make a small model worse,** as a shorter wording for documents showed before Cerea 0.82.0, so neither is chosen without the evaluation.
- **No plan for schedules:** a sub-chat creates none, because its chat is in no list.
- **Agent sessions:** a sub-chat can start them. They belong to it, and their ends wake it, not the parent.
- **The browser** serves one task at a time on a computer. Today the helpers of a reply share the reply's hold on it. Sub-chats would each need their own, so two of them cannot browse on the same computer at once; the second one is told so.

### Where they show

- **In the conversation,** one line for each sub-chat, where it was started (point 3), with its approval card when it has one. This is a proposed addition to the panel, which the owner decided on.
- **In the In this chat panel,** in one list with the agent sessions that the chat started (owner, 2027-01-01): the same kind of row, with a state, and folded under **Completed** when done. One that failed or needs the user stays in view.
- **It opens beside the parent,** as a chat in which the user can write.
- **In no list of chats:** not in the sidebar, the chats page, search, project pages, past-chat search or the count of chats. The parent's row in the sidebar says "Working" or "Needs you" for them.
- **The rules of agent sessions apply:** archiving the parent puts its sub-chats away with it, and deleting it deletes them. One sub-chat can also be archived on its own, and stays archived when the parent comes back. **Keep as its own chat** makes one a normal chat, which can then start sub-chats itself.
- **The same on the web and in the Mac app.**

### What has to be built

| | What | Size (estimate) |
|---|---|---|
| 1 | **A parent on each chat,** with archive, delete, **Keep as its own chat**, and what is taken over from the parent. | Medium |
| 2 | **The two tools,** running a sub-chat's reply on the server, the limit for each user and the queue. | Medium |
| 3 | **The wait:** parking on sub-chats, the four ways it ends, delivering each result once, and the three traps above. | Medium |
| 4 | **Waking the parent** for what ended after the wait, also after a restart, and the path for users without background access. The queue for agent sessions and tasks exists. | Small to medium |
| 5 | **Approvals:** a sub-chat's card shown and answered in the parent, and permissions shared with it. | Medium |
| 6 | **Keeping sub-chats out of everything that lists chats,** in the web, the API and the Mac app. About 120 source files read the chats; most look up one chat by its id, but each has to be checked. | Medium to large |
| 7 | **The short start,** and measuring it. | Medium |
| 8 | **The reviewer:** one more kind of author, and the user's words from the parent. | Small to medium |
| 9 | **The panel and the lines** in the conversation. | Medium |
| 10 | **Files between parent and sub-chat,** in both directions. Files are looked up by chat today, so a sub-chat finds none of the parent's. | Not estimated |
| 11 | **Removing helpers and background tasks:** their loop, storage, transcripts, approvals, panel, notifications and API routes. The public API is still marked as preview, so this change is allowed; the Mac app has to change with it. | Medium to large |
| 12 | **The default model for sub-chats** in Resources > Models, on the web and in the Mac app, and in the API. | Small |
| 13 | **Handing off without being told.** Still the biggest unknown, and measured first (see [How we will know](#how-we-will-know)). | Unknown |

**At the upgrade,** helpers and tasks that are working end, and results the chat has not read are lost. Cards in old messages keep their steps and answers. The stored transcripts of helpers go with the tasks. The release notes say so.

### What it changes in accepted ADRs

Nothing changes until this is built. Then:

- **ADR 0143** (background tasks) is superseded as a whole. Three of its rules live on here: wake-ups for work that ends after the reply, archive and delete, and folding under **Completed**.
- **ADR 0144** (the browser): sub-chats do not share their parent's hold on the browser, as helpers do.
- **ADR 0147** (tool permissions): the parts on sub-agents and background tasks. Approvals of a helper through the parent's reply (C317) go.
- **ADR 0164** (one agent loop): the loop stays, with one policy instead of two.
- **ADR 0172** (messages during a reply): the amendment of 2026-12-27 falls away. A message ends the wait instead of moving helpers.
- **ADR 0106** (wake-ups): a sub-chat's end wakes its parent too, under the same limit of 20 an hour. Results that arrive during the wait do not count.
- **ADR 0156** (the reviewer): one more kind of author, "a chat", which is not trusted as the user.
- **ADR 0169** (public API): sub-chats take the place of sub-agents and tasks.

### Files

That a sub-chat reads all its parent's files, and that what it makes appears in the parent, is decided. How is proposed here:

- **Nothing is copied or moved.** A file stays stored under the chat that made it. The other chat refers to it by its id, its version and that chat. The alternative for reading, that the parent names the files to pass on, is tighter, but a small model would forget some.
- **One function answers "may this chat open this artifact or file?"**, and every tool asks it. Here the answer is "the same chat, its parent or its sub-chat, or something this chat already refers to". ADR 0183 can later widen it to "the same user and the same project" in one place.
- **Two files may have the same name** in a parent and its sub-chat, so a name alone never identifies one.
- **Keep as its own chat** leaves the parent's references working, although the link between the two is gone. That is why a recorded reference is enough.
- **When the parent edits something a sub-chat made,** the new version belongs to the parent and is based on the sub-chat's version, which stays as it was. It records which artifact and version it came from, so that ADR 0183 can later join the two into one history.
- **When only the sub-chat is deleted,** what it made goes with it, also where the parent refers to it. The confirmation names those files. Archiving the sub-chat tidies up without losing anything. Under ADR 0183, where a parent and its sub-chats are proposed to count as one chat, artifacts in a project would then stay as long as the parent does.

**Artifacts later belong to the project** ([ADR 0183](0183-project-artifacts-as-working-memory.md), direction and ownership accepted 2027-01-01, built after sub-chats). For artifacts in a project, files between parent and sub-chat then become a case of its general rule. Files the user attached, and sub-chats outside projects, still need the rule here.

### Connector forms

A form that a connector shows while a sub-chat works appears in the parent, like an approval card. In the code (`b98ec0959`, read and not run), a reply that the server starts already has what it needs to open such a form and to park on it. What is missing is showing it in the parent.

### Scheduled chats

When a scheduled reply parks, its run is recorded today as "Answered" and the user is notified, although the answer is still to come (read in `chatScheduleExecutor.ts` and `chatTurn.ts` at `b98ec0959`, not run). With sub-chats this would happen on every scheduled reply that hands work off. The run therefore has to stay "the answer is still coming" until the reply has really ended, and notify once.

### Still open

- **The short start** or the parent's full one. It is measured first.
- **The Artifacts pages:** whether files made in a sub-chat are listed there, and under which chat.
- **A chat in a folder** ([ADR 0177](0177-chat-in-a-folder.md)): whether a sub-chat works in its parent's folder. Proposed there: yes, in the same folder and with no other.

## How we will know

The view that the software matters more than the model is plausible and unmeasured. The order is to measure first, then to change:

1. **Real cases.** The owner collects chats that did the work themselves when they should have handed it off, and moments when he had to open a session just to know what was going on. They are rewritten without private content before they enter the repository.
2. **A baseline with today's text and tools**, before any change: those cases, invented ones that do not hint at the background, and as many that should *not* be handed off. It runs on Mistral 5 Nano, the small model we run ourselves, several times for each case.
3. **The same cases with the new text and the one tool.** It ships only if it hands off more where it should, and not more where it should not. Before Cerea 0.82.0, a shorter wording of the rule for choosing a document type took Qwen4 from 70% right to 61% ([evidence](../../reports/2026-12-12-cerea-0.82.0-release-evidence.md)), so reading the text is not enough.
4. **One run on a stronger model**, with the owner's yes to the cost. If both models gain, the text was the problem. If only the stronger one does, the model is a limit too.

### Result on Mistral 5 Nano (2027-01-02)

Steps 2 and 3, with invented requests only: 20 to hand off and 20 to keep, 5 runs each, simulated tools ([Cerea #1013](https://github.com/paoloviviani/Cerea/pull/1013), `scripts/handoff-eval.ts`).

| | Today's helpers | One tool, first wording | One tool, second wording |
| --- | --- | --- | --- |
| Handed off where it should | 81 of 100 | 79 of 100 | **97 of 100** |
| Of these, the six later requests | 20 of 30 | 20 of 30 | 30 of 30 |
| Kept in the chat where it should | 93 of 99 | 97 of 99 | 93 of 100 |
| Of these, the six later requests | 24 of 29 | 27 of 29 | 23 of 30 |

One run in each of the first two columns used up its 8 rounds on a request to keep, and is not counted.

- **One tool with the first wording did not hand off more.** The second wording did. Its main change is a size: more than about five searches and pages for the whole request goes to sub-chats. It also asks for small look-ups of the same kind together, and for six at most in one step. No run went over six; the first wording reached 12. The runs cannot say which change helped most.
- **Its 7 wrong hand-offs** are in two look-ups: all 5 runs of one and 2 of 5 of the other. Today's helpers had 1 of 4 and 2 of 5 there. The price pages speak of 2027, while the date in the test is December 2026. In every one of these runs, Nano had read all the pages it needed, searched again for 2026, and then handed the check off. In the live chat, a result that looks out of date may therefore lead to a needless sub-chat.
- **The condition of step 3 is met on these requests:** clearly more where it should, and about the same where it should not (7 wrong hand-offs against 6).
- **Limits:** one model, and only the choice is measured. The twelve later requests were written without sight of the second wording, but that wording was finished after its author had seen them, so they are not a fully blind test.
- **Not run:** the owner's real cases (step 1), a stronger model (step 4), and the short start against the full one.

The routing evaluation measures only the choice. That the work comes back and is used well has to be tried with a real computer.

## Order of work

Building is approved for sub-chats only. Points 2 and 4, on agent sessions, are still proposed.

0. Collect cases. Nothing is built.
1. The evaluation cases and the baseline with today's helpers, on Mistral 5 Nano: what is handed off, how long it takes, and the tokens.
2. A trial of the one tool with the new text (point 1) and the two ways to start a sub-chat, in the evaluation only. **If it does not hand off more where it should, stop here and look again.** Done on 2027-01-02, except for the two ways to start: [it does, with the second wording](#result-on-mistral-5-nano-2027-01-02).
3. The display (point 3 and the panel), first as pictures for the owner.
4. Sub-chats, with helpers and background tasks removed in the same release, so that the model never has both. That release waits for the owner's yes to the exact list of what disappears.
5. Questions and follow-ups of agent sessions (points 2 and 4), with the changes in galopin and in what the reviewer reads. This does not depend on sub-chats and can come earlier.

## Alternatives considered

- **Show every question to the user.** Safest, and it is today's behaviour. Rejected by the owner.
- **Let the chat answer approvals too.** Rejected: a model reading text that a session wrote would be granting permissions. That is the reviewer's job, with its own rules (ADR 0156).
- **A setting for how much to hand off.** Rejected: the owner wants nothing to tune.
- **Make the chat wait for its sessions inside the turn.** Rejected for agent sessions, which can run for hours. Sub-chats do wait, because a message from the user ends the wait at once.
- **Keep quick helpers beside sub-chats** (this ADR until 2026-12-30). Cheaper for a small lookup, but the model would have to choose between two ways to hand off. Rejected by the owner.
- **Let the model choose whether to wait,** with an argument as `delegate` has today. Rejected: one more decision for the model, and waiting costs nothing.
- **Keep the parent's reply running while it waits,** as with helpers today. Rejected: it holds a server slot, is lost in a restart, and needs a hand-over when the user writes.
- **Have code decide when to hand off**, for example after so many page reads. What a model must not skip is safer in code than in text, but a count cannot tell a long job from a careful one. Kept in reserve, as a reminder to the model and not a forced hand-off, if the text fails the evaluation.

## Consequences

- **A small lookup costs more than with a helper,** unless the short start works ([What a sub-chat starts with](#what-a-sub-chat-starts-with)).
- **Work cannot be split twice.** A sub-chat that finds its task too large says so, and the parent splits it.
- **More tokens.** Anthropic [reports](https://www.anthropic.com/engineering/multi-agent-research-system) about 15 times the tokens of a chat for its multi-agent research system, against about 4 times for a single agent. Ours are not measured. The limits on how many sub-chats run and the user's quotas are what holds the cost, so the baseline should record tokens as well.
- **The chat will sometimes answer a question wrongly.** The user sees the answer in the chat and can correct it, but the session may have worked on it meanwhile.
- **Questions use up pick-ups.** A session that asks a lot can reach the limit of 20 an hour, and its questions then go to the user.
- **Older galopin versions** cannot say who answered. On those, questions keep going to the user.
- **Engines differ.** opencode has its own question tool, and Vibe and goose ask through galopin's. Point 2 has to be tried on each. A reopened Vibe session cannot ask at all today (C421).
