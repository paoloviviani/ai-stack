# ADR 0150: Agent artifacts at parity with the chat's

- **Status:** Accepted (owner, 2026-12-20: "start implementing agent artifacts"; "we need to strive to match what we have on the chat"). Steps 2 and 3 are built on ADR 0152 (owner, 2026-12-20: "Yes, component first"). Released in Cerea 0.95.0: step 1 in Cerea PR 737 (2026-12-20); the copy in Cerea in PR 756 and share links in PR 759 (2026-12-21); edits written back for Markdown and CSV tables in PR 761 (2026-12-21). Office editing of agent copies is deferred (backlog C356): the Office editor is keyed by conversation.
- **Extends:** the `show_user` agent tool, added in Cerea 0.89.0 (machine protocol §6 "Agent tools", §7 "Presented files").
- **Keeps:**
  - ADR 0135's version rule (decision 3 and owner decision 3: at most one version per assistant turn);
  - ADR 0136 (native documents) for the Office preview and editor;
  - the machine's files policy and deny list as the gate on what an agent can show.
- **Related:**
  - ADR 0152, one component to store and move files: steps 2 and 3 use it;
  - ADR 0151, live view on agent machines: a page that needs a server is a running app.

## Context

A coding agent on a paired computer can show the user a file of its workspace with `show_user`. The card and the panel are the chat's, so a page an agent shows looks like a page the chat made. Behind the card, the two are not the same:

| | Chat artifact | Agent `show_user` before this ADR |
| --- | --- | --- |
| Kinds | html, svg, markdown, table, code, mermaid, react, slides; Office documents and files from runs | html, svg, markdown, csv; images and PDFs as file cards; everything else a download card |
| A page's own files | one self-contained document | one file; CSS, scripts and images beside it do not load (the panel says so) |
| Where the bytes are | in Cerea | on the computer, read when the user looks |
| Computer offline | opens | does not open |
| Versions | a version per turn, history in the panel, delete older versions | one version: the file as it is now, with "changed since shown" |
| Artifacts tab | listed | not listed |
| Share link, download | yes | download only |
| User edits | markdown in the panel, the table grid, Office in the editor | none |

The owner wants one kind of artifact, whoever made it.

## Decision

`show_user` stays the agent's only artifact tool. Agents already write files, so the chat's `<artifact>` tags are not ported to agent sessions; the file the agent writes is the artifact's source.

The agent must also know it can do this (2027-01-01, Cerea PR 996). `show_user`'s description calls it sending an artifact, and asks for it when a page, document, picture, table or report is finished, not after a change to the user's code. Mistral Vibe tells its model only the name of an MCP tool group, so galopin adds a skill, `cerea-tools`, to its own Vibe home. Vibe's own system prompt is not changed. galopin's MCP server instructions, which goose passes to its model, now cover all the tools.

### 1. Every chat kind

- **The kind still comes from the extension first.** The new extensions are:
  - `.mmd` and `.mermaid` (mermaid);
  - `.jsx` and `.tsx` (react);
  - source and plain-text files (code).

  A code file over the text cap stays a download card.
- **An optional `as` argument** (`slides`, `react`, `mermaid`, `code`, `html`, `markdown`) overrides the extension where it cannot tell. For example, an HTML or Markdown deck is shown as slides. An `as` on a binary file is refused.
- **Wire compatibility.** `kind` on the wire stays in the old set. The new view travels in an optional `view` field, which an older galopin leaves out. An older Cerea ignores `view` and still shows a card. A newer Cerea re-derives the view from the path for a `file` record from an older galopin.
- **Agent output never runs in the user's browser.** A `.py` shown as code gets no Run button.

### 2. Pages with their files

For a page (html, or slides as html), Cerea reads the files it references by relative path, in the shown file's folder and below. It inlines them into the one sandboxed document the chat's panel already frames:
- stylesheets and scripts;
- images and fonts;
- `url()` in CSS, and `@import`.

The rules:
- **Bounds.** At most 64 files and 16 MiB read, and 24 MiB written.
- **Left out:** anything absolute, outside the folder, a secret file, on the deny list, or past the bounds. The panel lists what was not loaded.
- **Secret files** are one fixed list defined once in galopin (`protected.SecretFile`): `.env`, `.env.*` except example, sample and template files, `.envrc`, and the built-in credential patterns of the protocol's §9.4. Policy never removes it, `--no-default-file-deny` included. The same list applies to bundling, to the copy and to writing back.
- **Not served:** module `import` of relative files, `fetch` and XHR. A page that needs a server is a running app: ADR 0151.
- **Confinement is lexical.** Links inside the workspace are followed, as the file explorer follows them.
- **The sandbox and CSP are unchanged.** Share links of bundled pages are served under the same sandbox.

### 3. A copy in Cerea (on ADR 0152)

**When.** The copy is made the first time the user opens the card or the panel, through `files.push` to a ticket. Nothing leaves the computer before the user looks, which keeps `show_user` in its permission class (no card). From then on:
- **Versions.** One artifact per session and path. Opening a newer show makes a new version. ADR 0135's one-version-per-turn rule holds. The version author is "agent on <computer>", and "delete older versions" works as in the chat.
- **The revision.** Cerea copies what is on disk and records the revision it read. When that is not the revision the agent showed, the version says "changed since shown".
- **Offline.** Copied versions open with the computer offline. When the computer is reachable and the file differs from the latest copy, the panel offers the current file, as today.

**What is copied, with caps that Cerea enforces on the ticket:**
- text kinds up to 2 MiB;
- images up to 8 MiB;
- a page: its source files are copied (at most 64, one ticket each, 16 MiB in all) and the page is re-bundled when opened, so the copy is never the inlined document;
- PDFs and Office documents up to 30 MiB.

Other files stay references (download from the computer). Per agent session, the copies are capped the way a conversation's produced files are (`deliverables.ts`): at most 200 copies and 250 MiB in all, and at most 20 versions kept per path (the oldest is dropped first). Past a cap, the card opens from the computer as today and says the copy was not kept. A per-user storage limit does not exist today; adding one would be a new setting and is the owner's decision.

**Keying and listing.**
- The registry scope is the agent session (`deviceId`, `sessionId`).
- The Artifacts tab lists agent artifacts with the computer and session named, under the project of the chat that started the session where there is one (`agentSessionChats`), otherwise with the chats in no project. Opening one goes to the session.
- Share links and download use the copy, as for a chat artifact.

**Deletion.** The copies of a session are deleted, and their share links stop working:
- when the session is deleted in Cerea;
- when a sweep finds the session gone from the machine's `session.list` while the machine is online, only if that listing was complete (not cut at a page limit) and the session stayed missing for 7 days;
- when the machine is removed or unpaired;
- with the account (erasure registry).

The user can also delete older versions.

### 4. User edits written back

- **What can be edited:** markdown in the panel, the table grid, and Office documents in the editor.
- **How it is saved:** through `files.pull` with `ifRevision` set to the version edited, so the agent sees the change in its own workspace. A conflict is shown as one and never overwritten. A saved edit is also a `user` version in the copy, as in the chat.
- **When it is offered:** only where the machine allows writing files and the deployment has `CODE_FILE_WRITE_ENABLED`, and within the item 3 caps. Otherwise Edit is not shown.
- **Offline:** with the computer offline, saving is refused with a plain message. Nothing is queued.

### 5. The agent is told

The tool description says:
- what each kind renders as, and that `as` exists;
- which page files are bundled, within the bounds;
- which CDN scripts and styles load through the preview's CSP;
- that module imports are not followed;
- that a running app is the live view's job.

## Delivery

1. Kinds, pages with their files, the tool description (items 1, 2, 5): Cerea PR 737.
2. ADR 0152 step 1 (Cerea PR 748), with the copy in Cerea as its first user (item 3): Cerea PR 756; share links: Cerea PR 759.
3. Edits written back (item 4), Markdown and CSV tables: Cerea PR 761. Office documents follow (C356).

Implementation notes from review (2026-12-21): the server verifies the show on the computer's own transcript before copying; Archive is treated like Delete; a computer the owner removes loses its copies at once (in the background), and one revoked by the gateway loses them at the next daily sweep, which also catches a failed removal; Delete older versions spares versions with a live share link, like the chat; an edit is written only with the revision it was opened on, only for strict UTF-8 text, and Edit is offered on a CSV only when the grid round-trips the file; line endings and BOM are kept.

Each step is reviewed by Opus before merge. It is verified by running a real agent session that shows each kind, on the owner's scenario, before it is called done.

## Consequences

- An agent's page, deck, diagram or document opens, versions, shares and edits like a chat's.
- **A privacy change.** Files the user opens from an agent session are now also stored in Cerea, within the caps. A page's source files are copied with it. Secret files (item 2's list) never are.
- **The protocol is additive:** `show_user`'s `as` argument, the `view` field, and ADR 0152's two ops.
- Pages that need their own server, and dev services, are ADR 0151's.
