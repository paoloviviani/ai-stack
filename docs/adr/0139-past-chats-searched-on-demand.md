# ADR 0139: A project's past chats are searched on demand, not injected

- Status: Accepted (owner, 2026-12-13). Ships in Cerea 0.86.0.
- Amends: ADR 0137 (project knowledge space: past chats as transcripts in the project space), C126 (retrieved passages on the latest user message).
- Related: C277 (iterative retrieval as tools).

## Context

When a project indexes its past chats, every turn searches the project space with the user's message. The passages from past chats are put on the latest user message.

On the live deployment (a project "IT management", 0.85.0), this produced:

- answers ending with remarks about the passages ("this time they were mostly echoes of my own recent turns"), partly because of our wording;
- the current chat retrieving its own recent turns;
- a search, and untrusted content, on every message, including "ok, go ahead".

**The main assistants** keep two things apart:

- **Memory:** distilled facts.
- **Past-chat search:** a tool the model calls when it needs it, shown as a tool call with links to the chats it found. In Claude this is "search and reference chats", scoped to the project inside a project. ChatGPT added a past-conversation search tool alongside its chat-history synthesis.

Memories cannot hold operational detail (commands, dates, outputs, what failed), so the index stays useful. What changes is how it is used.

## Decision

1. **Past chats leave the automatic retrieval.**
   - The per-turn search of the project space no longer returns transcript passages.
   - Project files and attached knowledge bases are still injected as today. Moving those to tools is C277.
2. **A built-in tool, `search_past_chats`, is offered in a project chat when the project indexes its past chats.** It works as follows:
   - It searches the project's chat transcripts, as the reader, with the existing access rules.
   - It never returns the current chat.
   - It returns a few passages, each with the chat's title, its date and a link to the chat. The transcript shows the call like any tool call, with links.
   - Its output is untrusted content, fenced like other retrieved text.
   - Its description says when to use it: the user refers to earlier work, a past decision, a command or a result from another chat in this project. It also says when not to: questions the current chat or memory already answers.
3. **Memory is unchanged:** stable facts, preferences and decisions.
4. **No new setting.** The project's existing "index past chats" switch now means "past chats are searchable".
5. **Eval before release.**
   - Cases where the answer needs a past chat (should call the tool) and cases where it does not (should not).
   - Run on Qwen4 (Spark) and on a frontier model.
   - Results go in the release evidence.

## Consequences

- Turns without a reference to past work carry no transcript text: fewer tokens, less untrusted content, and no remarks about passages.
- A small model may not call the tool when it should. The eval measures this. The description is the lever.
- The project page and docs describe past chats as "searchable by the assistant when you refer to earlier work".

## Amendment 2026-12-13: knowledge bases and project files

Owner, the same day; in 0.86.0. Files and knowledge bases keep their automatic retrieval: the default stays single-shot, as decided for C277.

- **No automatic search on turns that ask nothing.** A short acknowledgement or yes/no answer ("ok", "go ahead", "vai", "grazie") triggers no search. The rule is deterministic and conservative; when unsure, the chat searches.
- **A `search_knowledge` tool**, the first piece of C277. It searches the same files and bases, with the same access rules, so the model can search again with other words or name a base. It shares its search helper with `search_past_chats`.
- **Not done yet:** a relevance floor on passages. With hybrid (rank-fusion) scores, it needs checking before it is used.
- **Still later in C277:** outline and full-document reading.

## Amendment 2026-12-28: each user's own chats

Owner, 2026-12-28 ("Yes please, fix chat sharing now"). For the Cerea release after 0.103.0.

- In a shared project, `search_past_chats` searches **only the chats of the user who asks**. Before, it searched the chats of every member.
- A transcript in the project's space is read only by the user whose chat it is. The author comes from the conversation at each read, so chats already indexed follow the rule, with no migration or reindex.
- What a member wants the others to find goes in a project note or a project file. Nothing new is added for this, and there is no new setting.
- The project's settings and the docs say so.
