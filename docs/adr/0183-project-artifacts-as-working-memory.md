# ADR 0183: A project's artifacts are its working memory

- **Status:** Proposed (2027-01-01). The owner gave the direction the same day; how it works is open. **Design only: nothing is built or approved for building.**
- **Backlog:** C489.
- **Would extend:** ADR 0135 (versions and turn-based editing of documents), ADR 0139 (a project's past chats are searched on demand).
- **Related:** ADR 0120 (share links), ADR 0137 (project files), ADR 0174 (sub-chats), ADR 0179 (experiments in a project).
- **Based on:** reading Cerea at `6f530b4a` (0.109.0) and its documentation. Nothing was run.

## Context

A project has no place for what it is working on. Project files are source material, project notes are short and sent with every message, and an artifact lives in the one chat that made it.

The owner's example: ask a new chat about the expense report filled in a couple of months ago.

## The owner's direction (2027-01-01)

1. **Native documents are the working memory.** The user and the model already write them together. They stay in the artifacts panel. The model only has to know that it may use them as a scratchpad.
2. **Every artifact in a project can be reached from every chat in that project,** not only documents.
3. **Sharing with other users is a different matter.** Chats are personal, and so are artifacts. An artifact can be shared, and a shared chat brings its artifacts with it.

So there is no new kind of object, and project files and pinning do not change. Point 2 covers a user's own chats: in a shared project, a colleague's artifacts stay out of reach unless they share them.

## What Cerea does today

| | Today |
|---|---|
| **Reading an artifact from another chat** | Not possible. The artifact tool and the file tools look only in their own chat. |
| **Finding one** | The user can: the project's Artifacts tab lists those of their own chats, without archived ones. The model cannot. |
| **Text artifacts** (documents, tables, slides, pages, code) | Their versions are derived from the chat's messages, and edits by hand are stored beside them. They last as long as the chat. |
| **Files made by code or the document tools** (Word, Excel, PDF) | **Kept for 30 days by default,** then deleted. An administrator can change the period or remove it. |
| **Archiving a chat** | Takes it out of its project. Unarchiving does not put it back. |
| **Deleting a chat** | Deletes its artifacts and their share links. |
| **Sharing an artifact** | A link to a frozen copy, for signed-in users or for anyone. The reader cannot edit it. It does not follow later changes by itself. |
| **Sharing a chat** | Does not exist. A shared project shares its instructions, notes and files, not its chats. |
| **When the model makes an artifact** | It is told to do so for content over about 15 lines that the user is likely to edit or reuse. Working notes do not fit that rule. |

### The gaps

- **The owner's example fails today even with point 2 built,** if the expense report was an Excel, Word or PDF file and the period is the default: after two months the file is gone. A native table or document would still be there.
- **Point 3 needs something new.** There is no sharing of chats to bring artifacts along. A shared artifact is a frozen copy for reading.

## Proposed

Everything from here on is proposed, not the owner's.

1. **The model gets names, not contents.** A tool searches the project's artifacts by name and lists them with kind, date and chat, and then opens one. Nothing is added to every message. This is how past chats work (ADR 0139). Searching inside them can come later.
2. **One artifact, one history.** An edit from another chat makes a new version of the same artifact, not a copy. Edits by hand are already stored outside the messages, so an edit from another chat could be stored the same way.
3. **The chat that made it says so:** a line such as "Changed in *Expense report 2027*", with a link. The model in that chat is told too, as it is now after an edit by hand.
4. **Two chats at once:** one writes, the other is told to read again. The turn lock of ADR 0135 would cover the artifact in all chats, not in one.
5. **The scratchpad is an instruction, not a feature.** In a project, the model is told that it may keep working notes in a document, should look for an existing one first, and should keep one up to date instead of starting another. It needs a test on the model in use: too many small documents would be worse than none.
6. **Files in a project are not deleted by age.** The period would apply only to chats outside projects. That changes what an administrator's setting covers, so it needs the owner's yes.
7. **Only the user's own artifacts,** checked at each read, as for past chats.
8. **Sub-chats** reach the artifacts of their parent's project by the same rule. Within one parent, a sub-chat reads all its parent's files and what it makes appears in the parent (owner 2027-01-01, for ADR 0174), with or without a project.

## Open

1. **Deleting a chat whose artifacts other chats use.** Delete them with the chat, after a warning that names them, or keep them in the project? Proposed: ask when deleting, and keep them if the user says so. Kept ones need a home without a chat, which does not exist today.
2. **Archiving.** It takes the chat out of the project. Do its artifacts stay reachable? The owner's example suggests yes, since a finished report is exactly what gets archived.
3. **Files by age** (point 6 above).
4. **Artifacts shown by coding agents.** The project's Artifacts tab lists them when a chat started the session. Proposed: readable from every chat, and changed only as today.
5. **Sharing (the owner's point 3).** Who can be given an artifact or a chat, whether they only read or also edit, and whether they see later changes. This is separate work and deserves its own ADR. Points 1 and 2 do not wait for it.
6. **Experiments (ADR 0179)** keep records in the database. Does a project's working memory make part of that unnecessary?

## Not part of this

- Project files, pinning and project notes.
- Editing together at the same moment.
