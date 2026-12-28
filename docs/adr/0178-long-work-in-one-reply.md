# ADR 0178: Long work in one reply

- **Status:** Proposed, **to be reviewed** (2026-12-28). Nothing here is designed in detail or approved for building, and nothing starts before the owner says so.
- **Backlog:** C446 (summarize inside a long answer), C447 (generous limits) and C448 (one size limit for tool results). All three are high priority for the owner.
- **Part of:** [The big office work and scientific research overhaul](../../reports/office-and-research-overhaul.md).
- **Extends:** ADR 0164 (one agent loop, with the limits of a turn) and ADR 0171 (automatic compaction of long chats). It replaces neither. If accepted, it changes what ADR 0164 does when the context window is nearly full.
- **Based on:** reading Cerea 0.103.0 (`1a9e051`) and opencode 2.6.0. **Nothing was run or measured.**

## Context

"Go through these 40 contracts" is one request with a hundred steps. Today it stops halfway, for one of these reasons:

| What stops it | Today |
|---|---|
| **The context window fills** | At 95% of the model's window the tools stop and the model answers with what it has. The user has to write "continue". Compaction (ADR 0171) does not help: it summarizes whole past messages, before a reply starts. |
| **A fixed limit** | 80 rounds of tools, 20 minutes (sub-agents' time not counted) or 2.5 million weighted tokens, whichever comes first. |
| **Large tool results** fill the window sooner | No shared limit. Many tools have their own (6,000 characters for each part of a code run's output, 60,000 for text from a document), some have none, and results from remote connectors are not cut. |

The three belong together. Raising the limits without summarizing only moves the stop to the context window. Summarizing without a way to read a result again loses details.

**What the owner has said** (2026-12-28): all three are high priority. The limits should be generous, and nothing should depend on the kind of work.

## Proposal

### 1. Summarize between rounds, and carry on (C446)

- **When the next request would come too close to the window, the earlier rounds of this reply are summarized,** and the same reply goes on.
- **Kept word for word:** the user's request, and the latest rounds. Each tool call stays with its result, because providers refuse one without the other.
- **The same rules as ADR 0171:** the model that answers writes the summary, with the user's own token; content from files and tools is marked, so that it cannot pass for the user; the user still sees every step.
- **The user sees one quiet line** where it happened, and can open the summary.
- **It is stored,** so that "continue", an approval that arrives later, and a restart of the server all find the same state.
- **It can happen more than once in a reply.** If a summary frees too little, the reply ends as it does today, so it cannot go round in circles.
- **A failed summary falls back to today's behaviour:** the model answers with what it has.
- **Open: when to start.** Reusing the administrator's percentage (80 by default) needs no new setting. opencode usually writes the summary ahead, in the background, so that the user does not wait. That is better and harder, and could come second.

### 2. Generous limits, the same for all work (C447)

- **The three limits stay, with higher values.** They are there to stop a reply that has gone wrong, not to cut one that is working.
- **No setting, and no difference between office work, research and code.**
- **The values go to the owner before they are built,** with what the longest answer could cost. The case to look at is a provider without caching, where today's token limit already allows about 10 million input tokens.
- **What still protects the user:** the quotas in Pystino, the rule that stops a tool that keeps failing in the same way (ADR 0164), and the Stop button.
- **To look at:** whether anything else ends a reply that runs for hours, such as sign-in tokens, or a restart of the server during an upgrade.

### 3. One size limit for tool results, with the full output in a file (C448)

- **One limit for all tools,** connectors included. A longer result is cut for the model, which is told how much is missing and where the rest is.
- **The whole result goes to a file of the chat** that the model can read in parts or search.
- **The same file serves point 1:** after a summary, the model can open an old result again instead of repeating the call.
- **These files are working material.** They do not show among the user's files, and they are deleted with the chat. **Open:** whether they are deleted earlier.
- **Privacy rules apply as to the result itself.** What was withheld from the model stays withheld in the file.
- **Open:** the limit, and whether results of sub-agents are covered.

## Order (proposed)

Point 3 first, because it is useful alone and point 1 needs its files. Then point 1. Then point 2, because higher limits only help once the context window is no longer the wall.

## What to check with real models

- A task of over a hundred steps, with several summaries: does it finish, and does it forget what was asked?
- Whether the model does work twice after a summary.
- The time and the cost of a summary, and of the provider's cache starting again after it.
- "Continue", an approval, and Stop, each right after a summary.

## Alternatives considered

- **Only raise the limits.** The context window stays the wall.
- **Only drop old tool results.** Cheap, and close to what Cerea already does for older turns. The model then forgets what it read, without knowing it.
- **Send long work to a background task or sub-agents.** They exist and remain useful for work that splits well. But the user should not have to know in advance that a request is long.
- **Write "continue" automatically.** The next turn starts with less than the summary would give it, and the reply falls into pieces.

## Not in this ADR

Coding agents, which manage their context with their own engine, and any setting per user or per model.

## Open, to think about

1. The new values of the three limits.
2. The summary: when the window is nearly full, or ahead in the background?
3. The size limit for results, how long the files are kept, and whether sub-agents are covered.
