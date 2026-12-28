# ADR 0174: A chat hands work to agents, and follows it, without being steered

- **Status:** Proposed (2026-12-26). The owner asked for this ADR to carry the discussion. **Nothing here is approved for building**, except that he decided point 2 in principle. He wants to use the features of the release after Cerea 0.101.0 intensively before he judges the rest. Points marked **Owner** are his to choose.
- **Backlog:** C428.
- **Builds on:**
  - ADR 0106: a chat drives agent sessions, and picks up when they end;
  - ADR 0143: helpers and background tasks;
  - ADR 0099: sessions on a computer report back to the session that started them;
  - ADR 0147 and ADR 0156: who approves a tool call, and what the reviewer reads.
- **Based on:** reading Cerea's main branch at `119257ee`. No model was run for this ADR.

Words used here: a **helper** is a sub-agent of the chat on the server, in the turn or as a background task. A **session** is a coding agent on one of the user's computers. **Handing off** means giving work to either.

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
| A lot to read for a short answer | A helper |
| Independent parts | Several helpers in one step |
| Takes minutes, and the user need not wait | A background task |

- **The test is simple:** a lot goes in, little comes out, and it can be described without this conversation. When the result is as large as the material, handing off gains nothing. The same rule is in [Harness²](https://github.com/google-research/harness2/blob/main/harness2/core/prompts.py), and Claude Code's [guidance](https://code.claude.com/docs/en/sub-agents) is close to it.
- **The chat does not ask whether to hand off.** It does it and says so in one sentence.
- **It may change its mind halfway:** work that turns out long moves to a background task.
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

- **In the conversation, one line for each session or background task**, where it was started: what was handed off, its state, and what it is doing now or what came out. It changes in place, so a second message to the same session adds no second card. It opens the session or the transcript in the side panel.
- **The line grows only when it needs the user**, to show the question or the approval.
- **The pick-up is drawn as a small note** ("*Fix the login test* finished"), not as a message from the user.
- **Above the message box, one line sums up** what is under way: "2 working, 1 needs you". It is the line that exists today for "needs you", and it opens **In this chat**.
- What a session is "doing now" would be the title of its latest step. No model is called to write it. The list of sessions does not carry it today, so it needs a small addition in galopin or a read of the transcript. The first version can do without.

### 4. No card for a follow-up (**Owner**)

On Ask, starting a session keeps its card. A message to a session that this chat started needs none, as between a session and the ones it started (ADR 0099). This would amend ADR 0106, which puts `agent_send` under the chat's approval setting. The session's own permission step still applies to what it then does. Without this, answering a question (point 2) would need a card, which would defeat it.

### 5. No setting

Nobody chooses how much a chat hands off. A chat where nothing deserves it behaves as today.

## Not decided

1. **The details of threads.** See [Still open](#still-open). *Any chat, or one main chat for each project*, which stood here, is settled: both work at once ([Threads are chats](#threads-are-chats)).
2. **How far to go (Owner).** Each step below is useful alone, and the work can stop after any of them.
3. **Fewer tools.** `delegate` with `background` does what `task_start` does. Merging them might help the model choose, but it touches stored chats and the public API. To be looked at only if the new text is not enough. It falls away if threads replace background tasks.

## Threads are chats

**The preferred direction (owner, 2026-12-28). Nothing is approved for building.** It replaces an earlier idea in this ADR, that background tasks could be the threads. A background task has only web search, page reading and the chat's connectors, and the user cannot write in it. The claims about today's code come from reading Cerea's main branch at `4da51b0`; nothing was run.

A **thread** is a full chat with a parent: the chat that started it.

**What the owner wants:**

- **Threads are full chats, and there are no background tasks any more.** A chat can also exist only as a thread of the chat that started it.
- **Both ways of working at once.** Any chat can start threads. Users who like one main chat work from one; the others keep a flat list. There is no mode to choose and nothing to opt out of. A main chat is just a chat, with nothing special about it. Pinning a chat to the top of the list would be nice to have, and is not part of this work.
- **One level.** A chat starts threads, and a thread starts none.
- **Quick helpers become threads when the user sends a message.** Today a message moves working ones to the background; then they turn into threads instead, so nothing is lost and the message is answered at once.
- **In a thread, the message waits.** A thread's own helpers cannot become threads, because that would be a second level. A message the user sends there while they work is queued until they are done.
- **A parent is not the user.** What it writes in a thread is marked as coming from a chat. It never counts as the user's words or approval.
- **Capacity is handled carefully and documented** (see [Capacity](#capacity)).
- **Python with nobody watching** runs in the server sandbox only.
- **Old background tasks** need not stay readable: keeping them may be redundant.
- **Where threads show:** the **In this chat** panel of the parent may be enough. In the sidebar they would add much clutter.

**Proposed on top of that:**

- **Quick helpers stay** for work inside one reply, and a thread can use them and agent sessions. A chat for each lookup would be clutter.
- **The limit of one level is in code,** not in the instructions. It keeps the cost and the wake-ups in hand, and it is always clear who reports to whom.
- **In the panel only.** The parent's row in the sidebar says "Working" or "Needs you" for its threads, as it does today for agent sessions.
- **The rules of agent sessions apply:** a thread is archived and deleted with its parent, and **Keep as its own chat** makes it a normal chat.
- **Old background tasks are dropped** with the change. A result the chat has read stays in its messages. One it has not read is lost, and a task still running ends. The release notes say so.

### What exists, and what has to be built

**Exists:** schedules and wake-ups already run full chat turns on the server without the user. In a chat that was woken, a card for an approval waits until the user answers; a scheduled run refuses the call. A chat already owns the agent sessions it started. Each message already records who wrote it, and the reviewer trusts only what the user typed or scheduled (ADR 0156), so "from a chat" can be one more value.

| | What has to be built | Size (estimate) |
|---|---|---|
| 1 | **A parent on each chat,** with archive, delete and **Keep as its own chat**, and what a thread takes over from its parent: project, model, connectors, approval setting, background access. | Medium |
| 2 | **Tools** to start, message, read and stop a thread, and waking the parent, also when a restart cuts a thread's reply short. | Medium |
| 3 | **Asking the user from a thread.** The tool for it exists and already makes a chat wait for the answer, but it is withheld from every reply that runs without the user. A woken chat can already wait on an approval card. For threads, the tool has to be offered there too, and the user notified. | Small |
| 4 | **Approvals for a thread's helpers.** In a reply that runs without the user, a helper's call that needs approval is refused, where in other replies it asks on the chat's card. | Small to medium |
| 5 | **Keeping threads out of everything that lists chats:** the sidebar, the chats page, search, project pages, past-chat search, the count of chats, the API and the Mac app. More than a hundred source files read the chats; most look up one chat by its id and need no change, but each has to be checked. | Medium to large |
| 6 | **Room to run.** One server process runs at most 4 replies without the user at once, for all users together, schedules included. This is a safety cap, a fixed number in the code, and not a technical limit: over it, a schedule skips its run and a wake-up tries again 15 seconds later. Raising it is trivial. The work is a fair share for each user, as the limit of 3 tasks per user gives today, and finding out how many replies at once the model can serve. See [Capacity](#capacity). | Small to medium |
| 7 | **Turning a working helper into a thread,** with what it did so far. A helper keeps its own list of messages, not a chat, and has fewer tools than a chat. | Medium |
| 8 | **Removing background tasks** from the server, the panel, the notifications and the API. The Mac app uses the public API, where tasks are listed; it is still marked as preview, so this change is allowed. | Medium |
| 9 | **The reviewer in a thread.** It judges a call by the user's own words. A thread that only its parent wrote in has none, so the user's words in the parent have to come along, marked as such. Helpers get them today. | Small to medium |
| 10 | **The panel:** a thread with its state, opened beside the parent, where the user can write. | Medium |
| 11 | **Files between parent and thread,** in both directions. How far today's rules allow it was not checked. | Not estimated |
| 12 | **Handing off without being told.** Models do not use the tools enough. This is still the biggest unknown, and it is measured first (see [How we will know](#how-we-will-know)). | Unknown |

**Limits of one reply matter more.** A thread's turn has the limits of a chat's reply (80 rounds of tools, 20 minutes, 2.5 million weighted tokens), where a run of a background task has 100 calls and 30 minutes. [ADR 0178](0178-long-work-in-one-reply.md) (proposed) would raise them.

### Capacity

**A requirement of this work (owner, 2026-12-28):** it is handled carefully and documented. Proposed: threads are not released before the documentation for operators says

- how many replies can run without the user at once, and that this counts for each server process;
- how the room is shared, so that one user's threads do not hold up everybody else's schedules and wake-ups;
- what happens when the limit is reached, for a schedule, a wake-up and a thread, and what the user sees;
- how many replies at once the model has to serve, and how an operator can find out what theirs can.

Also proposed: the numbers are measured, not guessed. No new setting is decided.

### Still open

- **When a thread is finished.** A task has an end; a chat only has replies. Proposed, as for agent sessions: the parent is woken when a reply ends with nothing under it still working or waiting for the user.
- **When the user writes in a thread:** whether that wakes the parent, and what the parent is told.

### What it changes in accepted ADRs

If this is accepted:

- **ADR 0143** (background tasks) is superseded for the tasks themselves: decisions 1 to 8, and the amendment of 2026-12-27 that moves working helpers to the background, which then makes threads of them. Its rules for helpers inside a reply stay: limits, transcripts, archive and delete, the `helpers` tool, and folding under **Completed**.
- **ADR 0106** (wake-ups): a thread's end wakes its parent too, under the same limit of 20 an hour.
- **ADR 0156** (the reviewer): one more kind of author, "a chat", which is not trusted as the user.
- **ADR 0169** (public API): threads take the place of tasks.
- **In this ADR,** "background task" in points 1 and 3 of the decision then reads "thread".

## How we will know

The view that the software matters more than the model is plausible and unmeasured. The order is to measure first, then to change:

1. **Real cases.** The owner collects chats that did the work themselves when they should have handed it off, and moments when he had to open a session just to know what was going on. They are rewritten without private content before they enter the repository.
2. **A baseline with today's text**, before any change: those cases, invented ones that do not hint at the background, and as many that should *not* be handed off. It runs on Mistral 5 Nano, the small model we run ourselves, several times for each case.
3. **The same cases with the new text.** It ships only if it hands off more where it should, and not more where it should not. Before Cerea 0.82.0, a shorter wording of the rule for choosing a document type took Qwen4 from 70% right to 61% ([evidence](../../reports/2026-12-12-cerea-0.82.0-release-evidence.md)), so reading the text is not enough.
4. **One run on a stronger model**, with the owner's yes to the cost. If both models gain, the text was the problem. If only the stronger one does, the model is a limit too.

The routing evaluation measures only the choice. That the work comes back and is used well has to be tried with a real computer.

## Order of work, if approved

Written before the direction on [threads](#threads-are-chats), which has no place in it yet.

0. Use the next release and collect cases. Nothing is built.
1. The evaluation cases and the baseline.
2. The text (point 1).
3. The display (point 3), first as pictures for the owner.
4. Questions and follow-ups (points 2 and 4), with the changes in galopin and in what the reviewer reads.

## Alternatives considered

- **Show every question to the user.** Safest, and it is today's behaviour. Rejected by the owner.
- **Let the chat answer approvals too.** Rejected: a model reading text that a session wrote would be granting permissions. That is the reviewer's job, with its own rules (ADR 0156).
- **A setting for how much to hand off.** Rejected: the owner wants nothing to tune.
- **Make the chat wait for its sessions inside the turn.** Rejected: it blocks the conversation, and the pick-up already brings results back.
- **Have code decide when to hand off**, for example after so many page reads. What a model must not skip is safer in code than in text, but a count cannot tell a long job from a careful one. Kept in reserve, as a reminder to the model and not a forced hand-off, if the text fails the evaluation.

## Consequences

- **More tokens.** Anthropic [reports](https://www.anthropic.com/engineering/multi-agent-research-system) about 15 times the tokens of a chat for its multi-agent research system, against about 4 times for a single agent. Ours are not measured. The limits on how many helpers run and the user's quotas are what holds the cost, so the baseline should record tokens as well.
- **The chat will sometimes answer a question wrongly.** The user sees the answer in the chat and can correct it, but the session may have worked on it meanwhile.
- **Questions use up pick-ups.** A session that asks a lot can reach the limit of 20 an hour, and its questions then go to the user.
- **Older galopin versions** cannot say who answered. On those, questions keep going to the user.
- **Engines differ.** opencode has its own question tool, and Vibe and goose ask through galopin's. Point 2 has to be tried on each. A reopened Vibe session cannot ask at all today (C421).
