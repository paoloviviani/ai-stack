# ADR 0137: one searchable space per project, and agentic search (beta)

- Status: **accepted** by the owner 2026-12-08; released in Cerea 0.80.0 (2026-12-09: project space #562, file tools #563). Backlog C275. Source: `reports/2026-12-08-project-knowledge-model.md` (advisor review).
- Amends: the project model in Cerea `docs/knowledge.md` (context documents, project memory, attached knowledge bases, past chats).

## Context

A project gave its chats five kinds of context with different owners and rules: standing instructions, context documents (sent in full, any member adds), project notes, attached knowledge bases (searched, user-owned, owner attaches), and past chats (a hidden per-project base). The assistant could write notes but nothing searchable; members could fill everyone's full prompt with documents but not add anything searchable. The owner asked for a tool to add documents and text to the project's indexed context, with fewer concepts.

## Decision

1. **Every project has one searchable space of its own** ("Project files"): server-created, owned by the project owner, read and written on the project's behalf for every member, hidden from base pickers, deleted with the project. It generalises today's past-chats base; no new kind of object.
2. **Context documents fold into it.** One files list: a file is indexed and searched by default; a member can **pin** a file so its full text rides every prompt, under the existing 100,000-character budget. Existing context documents migrate as pinned files.
3. **Past chats move into the same space** (transcripts as their own document kind, with the existing on/off switch), in the same work.
4. **Permissions:** everyone who can see the project adds files and notes; the uploader (or the member whose chat the assistant wrote it in) and the owner remove them. Only the owner changes how the project answers: instructions, defaults, **linked knowledge bases**, sharing.
5. **User-owned knowledge bases stay unchanged** and are shown in a project as **Linked knowledge bases** (owned elsewhere; linking shares nothing; retrieval runs as the reader). Only a base's owner adds to it. The unfinished "editor" share role on bases is **removed**. Linking a base to a project **checks the owner can read it**.
6. **Assistant tools** in project chats: add, replace and list project files (the assistant never pins).
7. **Agentic / iterative search: deferred** (owner, 2026-12-08). The grep-like tool and the per-project "search mode (beta)" first proposed here are withdrawn pending refinement; see the amendment below.
8. **Naming:** the UI's words everywhere — "Project files", "Project notes", "Linked knowledge bases".
9. **Quota:** fixed, shown on the page, no setting: 200 files per project space, 20 MB each.

## Consequences

- One place for "what this project knows"; pins replace a second files list; the assistant can add searchable material.
- Migration of context documents into the project space (the past-chats base is reused as the space); reading and embeddings are billed to the member who adds a file, as past chats are. Notes follow the same removal rule as files (author and owner).

## Amendment: search is deferred and reframed (owner, 2026-12-08)

The owner stopped the agentic search work for refinement after an advisor note: the real split is single-shot vs iterative retrieval, not embeddings vs grep. For prose, gains come mostly from the model iterating (reformulating, reading whole documents), less from the search backend; lexical search misses paraphrase and cross-lingual queries that embeddings catch; chunking hurts long documents most; exhaustive "every document mentioning X" questions need per-document processing. Direction for the later stage, to be evaluated before building: keep automatic single-shot retrieval as the default, and give the model iterative tools over the same index (a hybrid keyword + dense `search`, a document outline, and full-document reading), rather than a mode switch. Every searchable file keeps its extracted text and a stable id so these tools can be added without migration.
