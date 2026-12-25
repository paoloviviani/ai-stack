# ADR 0138: The desktop app's "This computer" panel and the files connector

- Status: Accepted (owner, 2026-12-12). The rule on a standalone browser (section 1) is changed by ADR 0144, amendment of 2026-12-24: the app replaces a browser that an older galopin set up without asking, and asks only for another profile's browser or the user's own entry.
- Related: ADR 0097 (agent permission ceiling), 0099 (delegate report-back), 0102 (local connectors), 0115 (server sandbox), 0116 (browser runtime), 0137 (project knowledge space, KB write)

## Context

The desktop app bundles galopin and pairs **connectors-only by default**. That is by design: installing the app must not make a user install coding agents, and many users have no access to coding agents at all.

The app's galopin panel did not say what a pairing gives. A connectors-only computer is listed under Local connectors, never in the Agents panel, and the card did not say so. "Coding tools → Launch" was offered on a pairing that cannot use it. "Set up browser" was a manual step, and the card counted any `cerea-browser` connector as the app's own, including a standalone one from the command line in the first profile's shared galopin folder.

Users also want the chat (not only coding agents) to work with files on their own computer.

## Decision

### 1. The panel is "This computer", with a capability list

The panel is renamed **This computer**. It shows one row per capability, each with a check or a cross and the one action that changes it:

- **Connectors.** On whenever the computer is paired. Shows the count; "Edit connectors".
- **Coding agents.** A cross on a connectors-only pairing, with **Add coding agents**: a fresh enrolment of the same profile with agents on. When the account cannot use coding agents, the row says so instead of offering the button. When on, it names the engine and reads "Waiting for confirmation in Agents" until the computer is confirmed there.
- **Browser.** The desktop app's browser is the embedded one, full stop. Pairing sets it up automatically, and the "Set up browser" button goes. The row is a check only when `cerea-browser` drives this app's panel (its connect file is this profile's). A standalone browser set up from the command line is not reported and is never silently replaced: when the app has to take that name, it says so first.
- **Folders** (section 2).

"Coding tools → Launch" is shown only when coding agents are on.

Profiles stay as they are. Each profile has its own pairing, and only the active profile's galopin runs.

### 2. The files connector `cerea-files`, served by galopin natively

galopin offers a built-in local connector, **`cerea-files`**, beside `cerea-browser`. It is built on galopin's own file layer (`agent/internal/files`: `os.Root` confinement, the deny list, revisions, audit). It is not the npm reference server: one set of file rules serves both the chat and the coding agents.

- **It belongs to the chat.** It works on a connectors-only pairing with its full functionality, writes included. Users without coding agents get all of it.
- **Folders** are chosen by the user, **none by default**. Each folder has an **Allow changes** checkbox (off by default). The list is per profile, kept in that profile's galopin folder, and set from the app's folder list or from the CLI. Home itself can be shared. A folder that is missing (unplugged drive, renamed) is skipped and reported as not found.
- **Dot files and dot folders are never visible.** They are not listed, not searchable and not readable, and that includes the target of a symlink. galopin's deny list applies on top.
- **On an agent pairing,** active workspaces are also listed, read-only and marked as workspaces. They come and go as workspaces open and are archived.
- **Tools, about nine, short descriptions:**
  - **reading:** list, tree, search, info, read text, read document, read image;
  - **writing, only in folders that allow changes:** write, edit, create folder, move.

  There is **no delete**. A move never replaces an existing file.
- **Documents.** `read document` returns a Word, PDF, Excel or PowerPoint file as the file itself (an embedded resource). Cerea stores it as a conversation file and **does not convert it up front** (owner 2026-12-12: extraction is billed per page and many uses need no text). The model decides: `doc_read` for the text (kept beside the file once read), `look_doc` for the pages as images, or the file as is, for example `add_knowledge_file` (ADR 0137). The note that replaces the bytes names the file, its size and page count, and these next steps.
- **Approvals.** Nothing asks beyond the chat's own "Asking before acting" policy, since there is no delete.
- **In Cerea,** `cerea-files` is **on by default** under "Use in my chats". Choosing folders in the app is the only opt-in. With no folders, it offers nothing.
- **It is served only while the profile is active** and the app (or `galopin run`) is running.

### 3. Not now: a shell in the chat

The chat does not become a coding harness on the laptop. galopin has no operating-system sandbox, the chat reads untrusted web pages and documents, and its approvals are per tool. "Code mode" (scripts over tool results) and a `run` tool belong to the server-side sandbox first (ADR 0115, gVisor). See `reports/2026-12-12-chat-as-harness-advisory.md` in the owner's workspace.

## Consequences

- Cerea 0.84.0 carries all of this. It is one release with the batch already on main.
- The galopin protocol gains the built-in `cerea-files` server and a folder list (PROTOCOL.md §10).
- The docs for the desktop app, agent machines and connectors, and their screenshots, are redone.
- Revisit sharing the home folder, and any write approval, after real use.
