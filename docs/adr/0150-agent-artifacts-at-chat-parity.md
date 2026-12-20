# ADR 0150: Agent artifacts at parity with the chat's

- **Status:** Accepted (owner, 2026-12-20: "start implementing agent artifacts"; "we need to strive to match what we have on the chat").
- **Amends:** ADR 0108 (engine-independent agent features): extends the `show_user` agent tool it added.
- **Keeps:**
  - ADR 0135 (at most one version per turn, the version model of the chat's artifacts);
  - ADR 0136 (native documents) for the Office preview and editor;
  - the machine's files policy and deny list as the only gate on what an agent can show.
- **Related:** ADR 0151 (live view on agent machines): a static page needs no streamed browser; a running app does.
- **Number note:** 0149 is reserved for the browser extension design.

## Context

A coding agent on a paired computer can show the user a file of its workspace with `show_user` (since Cerea 0.89.0). The card and the panel are the chat's, so a page an agent shows looks like a page the chat made. Behind the card, the two are not the same:

| | Chat artifact | Agent `show_user` today |
| --- | --- | --- |
| Kinds | html, svg, markdown, table, code, mermaid, react, slides; Office documents and files from runs | html, svg, markdown, csv; images and PDFs as file cards; everything else a download card |
| A page's own files | one self-contained document | one file; CSS, scripts and images beside it do not load (the panel says so) |
| Where the bytes are | in Cerea | on the computer, read when the user looks |
| Computer offline | opens | does not open |
| Versions | a version per turn, history in the panel, delete older versions | one version: the file as it is now, with "changed since shown" |
| Artifacts tab | listed | not listed |
| Share link, download | yes | download only |
| User edits | markdown in the panel; Office in the editor | none |

The user experience the owner wants is one kind of artifact, whoever made it.

## Decision

`show_user` stays the agent's only artifact tool. Agents already write files, so the chat's `<artifact>` tags are not ported to agent sessions; the file the agent writes is the artifact's source.

1. **Every chat kind.**
   - The kind still comes from the extension first. New extensions: `.mmd`/`.mermaid` (mermaid), `.jsx`/`.tsx` (react), source and plain-text files (code), `.docx`/`.xlsx`/`.pptx` (Office, the chat's file view).
   - An optional `as` argument (`slides`, `react`, `mermaid`, `code`, `html`, `markdown`) overrides it where the extension cannot tell (an HTML or Markdown deck is slides). An `as` that does not fit the file's content class (text against binary) is refused.
   - Cerea derives the kind from the path and `as` itself, so a `file` record from an older galopin still opens as the right kind when Cerea knows the extension.
2. **Pages with their files.** For a page (html, slides), Cerea reads the files it references by relative path, in the shown file's folder and below, through `files.read`, and inlines them into the one sandboxed document the chat's panel already frames: stylesheets, scripts, images, fonts, and `url()` in CSS.
   - Bounded: at most 64 files and 16 MiB per page; anything past the bound, outside the folder, absolute or on the deny list is left out, and the panel's note lists what was not loaded.
   - `fetch` and XHR to relative paths are not served. A page that needs a server is a running app: ADR 0151.
   - The sandbox is unchanged (no same-origin, no top navigation).
3. **A copy in Cerea, so the artifact behaves like the chat's.** When Cerea first sees a completed `show_user` call (live, or in a sync), it reads the shown revision through `files.read`/`files.download` (and, for a page, the files of item 2) and stores it, under the session's owner, in the store the chat's produced files use.
   - **Versions.** One artifact per session and path. Each show that finds a new revision is a version; the shows of one agent turn are one version (ADR 0135 decision 3). The panel's history, version author ("agent on <computer>") and "delete older versions" work as in the chat.
   - **Offline.** The card and the panel open from the copy. When the computer is reachable and the file differs from the latest copy, the panel says "changed since shown" and offers the current file, as today.
   - **Artifacts tab.** Listed with the chat's, and opening one goes to the agent session.
   - **Share link and download** use the copy, as for a chat artifact.
   - **Retention.** Copies are deleted with the agent session in Cerea, with older versions on request, and with the account. They count where the chat's produced files count.
   - **Gate.** The copy is made only under the same rules as today's read: the machine's files policy on, the path confined and not denied. Nothing is copied that the user could not already open.
4. **User edits write back to the computer.** Editing a markdown artifact in the panel, or an Office document in the editor, saves through `files.write` with the shown revision, so the agent sees the change in its own workspace. A revision conflict is shown as one, never overwritten. Only where the machine allows writing files; otherwise the edit button is not shown.
5. **The agent is told.** The tool description says what each kind renders as, that a page's relative files are bundled within the bounds, and that a running app is the live view's job.

## Delivery

Three PRs in Cerea (galopin changes in the same PRs, with `PROTOCOL.md` updated):

1. Kinds (item 1), pages with their files (item 2), the tool description (item 5).
2. The copy in Cerea: versions, offline, Artifacts tab, share, download, Office preview (item 3).
3. Edits written back (item 4).

Each is reviewed by Opus before merge, and verified by running a real agent session that shows each kind, on the owner's scenario, before it is called done.

## Consequences

- An agent's page, deck, diagram or document opens, versions, shares and edits like a chat's.
- Shown files now live in Cerea as well as on the computer. This is a change from "the machine never sends the bytes until the user looks": it is limited to what the agent explicitly showed, under the files policy, and deleted with the session.
- A protocol bump: `show_user`'s `as` argument and the new kinds (`showUser` capability unchanged; an older galopin keeps working with Cerea deriving the kind).
- Pages that need their own server, and dev services, stay out of scope here: ADR 0151.
