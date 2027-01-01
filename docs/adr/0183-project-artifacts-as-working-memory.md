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

1. **The model gets names, not contents.** A tool searches the project's artifacts by name, lists them with kind, date and chat, and then opens one. Nothing is added to every message: as with past chats (ADR 0139), the model asks when it needs it. Searching inside them can come later.
2. **One artifact, one history.** An edit from another chat makes a new version of the same artifact, not a copy. This is real work:
   - Edits by hand are already stored outside the messages, but for documents and tables only, and always as the user's. An edit from another chat would need its author and its chat with it, and more types.
   - Versions belong to a branch of the chat that made them, so a rule has to say which branch is meant. Proposed: the one the user sees in that chat.
   - Files (Word, Excel, PDF) are stored in another way and need their own rule.
   - Names are unique within one chat only, so the tool has to name the chat too.
3. **The chat that made it says so:** a line such as "Changed in *Expense report 2027*", with a link. The model there sees the new text, as after an edit by hand. A note saying who changed it exists for Office and PDF files only, and would be new for the rest.
4. **Two chats at once:** a write names the version it read, and is refused if there is a newer one, as a save by hand is refused today. Today's turn lock (ADR 0135) does not do this: it only closes the user's open editors. It would have to close them also when the turn runs in another chat.
5. **The scratchpad is an instruction, not a feature.** In a project, the model is told that it may keep working notes in a document, should look for an existing one first, and should keep one up to date instead of starting another. It needs a test on the model in use: too many small documents would be worse than none.
6. **Files in a project are not deleted by age.** The period would apply only to chats outside projects. That changes what an administrator's setting covers, so it needs the owner's yes. Archiving a chat, or taking it out of the project, would put its old files back under the period, and the next sweep would delete them. So this depends on the answer about archiving below.
7. **Only the user's own artifacts,** checked at each read, as for past chats.

## Open

1. **Deleting a chat whose artifacts other chats use.** Delete them with the chat, after a warning that names them, or keep them in the project? Proposed: ask when deleting, and keep them if the user says so. Kept ones need a home without a chat, which does not exist today.
2. **Archiving, and moving a chat out of the project.** Do its artifacts stay reachable? We read the owner's example as a yes for archiving, since a finished report is what gets archived. Cerea keeps no record of the project an archived chat was in, so that would have to be stored. Deleting the project raises the same question when its chats are kept.
3. **Files by age** (point 6 of the proposals).
4. **Artifacts shown by coding agents.** The project's Artifacts tab lists them when a chat started the session. Proposed: readable from every chat, and changed only as today.
5. **Sharing (the owner's point 3).** Who can be given an artifact or a chat, whether they only read or also edit, and whether they see later changes. This is separate work and deserves its own ADR. The owner's points 1 and 2 do not wait for it.
6. **Experiments (ADR 0179)** keep records in the database. Does a project's working memory make part of that unnecessary?

## Not part of this

- Project files, pinning and project notes.
- Editing together at the same moment.
