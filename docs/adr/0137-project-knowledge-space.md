# ADR 0137: one searchable space per project, and agentic search (beta)

- Status: **accepted** by the owner 2026-12-08. Backlog C275. Source: `reports/2026-12-08-project-knowledge-model.md` (advisor review).
- Amends: the project model in Cerea `docs/knowledge.md` (context documents, project memory, attached knowledge bases, past chats).

## Context

A project gave its chats five kinds of context with different owners and rules: standing instructions, context documents (sent in full, any member adds), project notes, attached knowledge bases (searched, user-owned, owner attaches), and past chats (a hidden per-project base). The assistant could write notes but nothing searchable; members could fill everyone's full prompt with documents but not add anything searchable. The owner asked for a tool to add documents and text to the project's indexed context, with fewer concepts.

## Decision

1. **Every project has one searchable space of its own** ("Project files"): server-created, owned by the project owner, read and written on the project's behalf for every member, hidden from base pickers, deleted with the project. It generalises today's past-chats base; no new kind of object.
2. **Context documents fold into it.** One files list: a file is indexed and searched by default; a member can **pin** a file so its full text rides every prompt, under the existing 100,000-character budget. Existing context documents migrate as pinned files.
3. **Past chats move into the same space** (transcripts as their own document kind, with the existing on/off switch), in the same work.
4. **Permissions:** everyone who can see the project adds files and notes; the uploader (or the member whose chat the assistant wrote it in) and the owner remove them. Only the owner changes how the project answers: instructions, defaults, **linked knowledge bases**, sharing.
5. **User-owned knowledge bases stay unchanged** and are shown in a project as **Linked knowledge bases** (owned elsewhere; linking shares nothing; retrieval runs as the reader). Only a base's owner adds to it. The unfinished "editor" share role on bases is **removed**. Linking a base to a project **checks the owner can read it**.
6. **Assistant tools** in project chats: add, replace and list project files (the assistant never pins), and a **grep-like search tool** over the text of project files (and linked bases the reader can read): pattern search with context lines and a read-by-range companion.
7. **Search mode per project (beta):** a project setting chooses how project knowledge reaches the model — **embedded index** (default: passages retrieved automatically on every turn) or **agentic (beta)**: no automatic retrieval; the model searches with the grep-like tools as it needs. A deliberate exception to "fewer knobs", for evaluation; revisit after use.
8. **Naming:** the UI's words everywhere — "Project files", "Project notes", "Linked knowledge bases".
9. **Quota:** fixed, shown on the page, no setting: 200 files per project space, 20 MB each.

## Consequences

- One place for "what this project knows"; pins replace a second files list; the assistant can add searchable material.
- Migration of context documents and the past-chats base; embeddings billed to the project owner, as for past chats today.
- The agentic mode needs extracted text for every searchable file (already stored per document) and tools that scale to the quota.
