# ADR 0183: A project's artifacts are its working memory

- **Status:** Proposed (2027-01-01). The owner gave the direction the same day; how it works is open. **Design only: nothing is built or approved for building.**
- **Backlog:** C489.
- **Would extend:** ADR 0135 (versions and turn-based editing of documents), ADR 0139 (a project's past chats are searched on demand).
- **Related:** ADR 0120 (share links), ADR 0137 (project files), ADR 0152 (file storage and registry), ADR 0174 (sub-chats), ADR 0179 (experiments in a project).
- **Based on:** reading Cerea at `6f530b4a` (0.109.0) and its documentation. Nothing was run.

## Context

A project has no place for what it is working on. Project files are source material, project notes are short and sent with every message, and an artifact lives in the one chat that made it.

The owner's example: ask a new chat about the expense report filled in a couple of months ago.

## The owner's direction (2027-01-01)

1. **Native documents are the working memory.** The user and the model already write them together. They stay in the artifacts panel. The model only has to know that it may use them as a scratchpad.
2. **Every artifact in a project can be reached from every chat in that project,** not only documents.
3. **Sharing with other users is a different matter.** Chats are personal, and so are artifacts. An artifact can be shared, and a shared chat brings its artifacts with it.
4. **The ownership model should change.** He named two ways, moving an artifact under the chat that now uses it, or allowing artifacts without a chat, and asked for ideas. Ours is the first proposal below; it waits for his answer.

**Our reading:** there is no new kind of object, and project files and pinning do not change (he called pinning unrelated). Point 2 covers a user's own chats: in a shared project, a colleague's artifacts stay out of reach unless they share them.

## What Cerea does today

| | Today |
|---|---|
| **Reading an artifact from another chat** | Not as such. The artifact tool and the file tools look only in their own chat. With past chats on (off by default), a search can return passages of a text artifact, without edits by hand. |
| **Finding one** | The user can: the project's Artifacts tab lists those of their own chats, without archived ones. The model has no list of them. |
| **Text artifacts** (documents, tables, slides, pages, code) | Their versions are derived from the chat's messages, and edits by hand are stored beside them. They last as long as the chat. |
| **Files made by code or the document tools** (Word, Excel, PDF) | **Kept for 30 days by default,** then deleted. An administrator can change the period or remove it. |
| **Copying one into the project** | The assistant can save an artifact or a chat file into the project files when asked, and every chat then searches that copy. It can never pin a file (ADR 0137). |
| **Archiving a chat** | Takes it out of its project. Unarchiving does not put it back. |
| **Deleting a chat** | Deletes its artifacts and their share links. |
| **Sharing an artifact** | A link to a frozen copy, for signed-in users or for anyone. The reader cannot edit it. It does not follow later changes by itself. |
| **Sharing a chat** | Does not exist. A shared project shares its instructions, notes and files, not its chats. |
| **When the model makes an artifact** | It is told to do so for content over about 15 lines that the user is likely to edit or reuse. Working notes do not fit that rule. |

### The gaps

- **The owner's example would still fail with point 2 built,** if the expense report was an Excel, Word or PDF file and the period is the default: after two months the file is gone. A native table or document would still be there.
- **Chats cannot be shared,** so nothing can bring its artifacts along. An artifact can be shared as a frozen link; whether that is enough is open.

## Decided elsewhere

A sub-chat reads all its parent's files, and what it makes appears in the parent (owner, 2027-01-01). The work on sub-chats records this in ADR 0174.

## Proposed

Everything in this section is proposed, not the owner's.

1. **An artifact belongs to the user and lives in the project.** Chats only refer to it. Outside projects it lives in the user's own space.
   - It is close to the owner's second way, but no artifact is ever orphaned: its place is the project, not a chat.
   - Moving it under the newest chat was the other way. The first chat would lose it, and two chats using it would pass it back and forth.
   - Archiving a chat would leave its artifacts where they are.
   - **Moving a chat** into a project, between projects or out of one: the artifacts that only it used go with it. Those that other chats used stay, and the chat can still open them.
   - **Deleting a chat** would delete the artifacts that only it used, after listing them with a choice to keep them. Those that other chats used stay.
   - It needs a store of its own and a migration. Today the text of a document is inside the chat's messages, and files are rows tied to a chat. It should be looked at together with the file registry of ADR 0152.
2. **One artifact, one history.** An edit from another chat makes a new version of the same artifact, not a copy, and each version says which chat made it. Two things need a rule:
   - Answers can be regenerated, so a chat has branches, and today versions belong to one of them.
   - Names are unique within one chat only, so artifacts need an id of their own.
3. **The chat that made it says so:** a line such as "Changed in *Expense report 2027*", with a link. The model there sees the new text, as after an edit by hand. A note saying who changed it exists for Office and PDF files only, and would be new for the rest.
4. **The model gets names, not contents.** A tool searches the project's artifacts by name, lists them with kind, date and chat, and then opens one. Nothing is added to every message: as with past chats (ADR 0139), the model asks when it needs it. Searching inside them can come later.
5. **Two chats at once:** a write names the version it read, and is refused if there is a newer one, as a save by hand is refused today. Today's turn lock (ADR 0135) does not do this: it only closes the user's open editors. It would have to close them also when the turn runs in another chat.
6. **The scratchpad is an instruction, not a feature.** In a project, the model is told that it may keep working notes in a document, should look for an existing one first, and should keep one up to date instead of starting another. It needs a test on the model in use: too many small documents would be worse than none.
7. **Files in a project are not deleted by age.** The period would apply only to chats outside projects. That changes what an administrator's setting covers, so it needs the owner's yes. It depends on proposal 1: today archiving a chat takes it out of the project, which would put its old files back under the period, and the next sweep would delete them.
8. **Only the user's own artifacts,** checked at each read, as for past chats.

## Open

1. **Ownership:** proposal 1, or one of the owner's two ways?
2. **Deleting a project.** Today its chats can be kept as regular chats. Its artifacts would then move to the user's own space; proposed, not settled.
3. **Files by age** (proposal 7).
4. **Artifacts shown by coding agents.** The project's Artifacts tab lists them when a chat started the session. Proposed: readable from every chat, and changed only as today.
5. **Sharing (the owner's point 3).** Who can be given an artifact or a chat, whether they only read or also edit, and whether they see later changes. This is separate work and deserves its own ADR. The owner's points 1 and 2 do not wait for it.
6. **Experiments (ADR 0179)** keep records in the database. Does a project's working memory make part of that unnecessary?

## Not part of this

- Project files, pinning and project notes.
- Editing together at the same moment.
