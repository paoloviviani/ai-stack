# ADR 0183: A project's artifacts are its working memory

- **Status:** **Direction and ownership model accepted** (owner, 2027-01-01). The details are proposed. **Building is not approved**: the owner reviews this together with [the office and research overhaul](../../reports/office-and-research-overhaul.md), because the two may affect each other.
- **Order** (owner, 2027-01-01): Cerea 0.109.0, then sub-chats (ADR 0174), then the overhaul and project artifacts.
- **Backlog:** C489.
- **Would extend:** ADR 0135 (versions and turn-based editing of documents), ADR 0139 (a project's past chats are searched on demand).
- **Related:** ADR 0120 (share links), ADR 0137 (project files), ADR 0152 (file storage and registry).
- **To review together:** ADR 0174 (sub-chats), ADR 0177 (a chat in a folder), ADR 0179 (experiments in a project). See [How it affects the other ADRs](#how-it-affects-the-other-adrs).
- **Based on:** reading Cerea at `6f530b4a` (0.109.0) and its documentation. Nothing was run.

## Context

A project has no place for what it is working on. Project files are source material, project notes are short and sent with every message, and an artifact lives in the one chat that made it.

The owner's example: ask a new chat about the expense report filled in a couple of months ago.

## Decided by the owner (2027-01-01)

### The direction

1. **Native documents are the working memory.** The user and the model already write them together. They stay in the artifacts panel. The model only has to know that it may use them as a scratchpad.
2. **Every artifact in a project can be reached from every chat in that project,** not only documents.
3. **Sharing with other users is a different matter.** Chats are personal, and so are artifacts. An artifact can be shared, and a shared chat brings its artifacts with it.
4. **The ownership model changes,** as below.
5. **Files made in a project's chats are not deleted by age, and the default period for the others goes from 30 to 90 days.** Our reading: the first part is built with project artifacts. Until then the period applies to every chat, also in projects, with the new default of 90 days ([Cerea #1012](https://github.com/paoloviviani/Cerea/pull/1012), for the release after 0.109.0). A period set by an administrator stays.

### Who owns an artifact

The owner named two ways: move an artifact under the chat that now uses it, or allow artifacts without a chat. We proposed a third, and he agreed:

- **An artifact belongs to the user and lives in the project. Chats only refer to it.** So nothing has to move, and no artifact is an orphan.
- **Every chat that made or changed it shows its card,** and the artifact lists those chats.
- **There is one history of versions,** and each version says which chat it came from.
- **Deleting a chat** deletes the artifacts that only it used. The dialog lists them and lets the user keep them in the project. Those that other chats use always stay.
- **Outside projects** it works the same way, with the user's own space as the home. Moving a chat into a project brings its artifacts along.
- **Sharing** is of the artifact itself, or of a chat with the artifacts it refers to.
- **Artifacts get a store of their own,** and the existing ones are carried over. That is why it belongs with the overhaul and is not a quick fix.

**Our reading:** there is no new kind of object, and project files and pinning do not change (he called pinning unrelated). Point 2 covers a user's own chats: in a shared project, a colleague's artifacts stay out of reach unless they share them.

## What Cerea does today

| | Today |
|---|---|
| **Reading an artifact from another chat** | Not as such. The artifact tool and the file tools look only in their own chat. With past chats on (off by default), a search can return passages of a text artifact, without edits by hand. |
| **Finding one** | The user can: the project's Artifacts tab lists those of their own chats, without archived ones. The model has no list of them. |
| **Text artifacts** (documents, tables, slides, pages, code) | Their versions are derived from the chat's messages, and edits by hand are stored beside them. They last as long as the chat. |
| **Files made by code or the document tools** (Word, Excel, PDF) | **Kept for 30 days by default** in 0.109.0, 90 in the release after it, then deleted. An administrator can change the period or remove it. One chat holds at most 200 files or 250 MB, versions included, and refuses more. |
| **Copying one into the project** | The assistant can save an artifact or a chat file into the project files when asked, and every chat then searches that copy. It can never pin a file (ADR 0137). |
| **Archiving a chat** | Takes it out of its project. Unarchiving does not put it back. |
| **Deleting a chat** | Deletes its artifacts and their share links. |
| **Sharing an artifact** | A link to a frozen copy, for signed-in users or for anyone. The reader cannot edit it. It does not follow later changes by itself. |
| **Sharing a chat** | Does not exist. A shared project shares its instructions, notes and files, not its chats. |
| **When the model makes an artifact** | It is told to do so for content over about 15 lines that the user is likely to edit or reuse. Working notes do not fit that rule. |

### The gaps

- **In 0.109.0 the owner's example would fail even with point 2 built,** if the expense report was an Excel, Word or PDF file and the period is the default: after two months the file is gone. With 90 days it works for three months. Point 5 closes the gap once it is built. A native table or document would still be there.
- **Chats cannot be shared,** so nothing can bring its artifacts along. An artifact can be shared as a frozen link; whether that is enough is open.

## How it affects the other ADRs

That a sub-chat reads all its parent's files, and that what it makes appears in the parent, is the owner's decision (2027-01-01, for ADR 0174). Everything else in the table is proposed.

| ADR | What it means here | What it means there |
|---|---|---|
| **[0174](0174-chats-hand-work-to-agents.md#sub-chats), sub-chats** (built first) | A sub-chat reads all its parent's files, and what it makes appears in the parent. | For artifacts in a project, this becomes a case of the general rule. Files the user attached still need the rule for sub-chats, and so do sub-chats outside projects. Until then, the parent should refer to what the sub-chat made and not copy it. What happens when the parent edits it, or when only the sub-chat is deleted, is for ADR 0174 to settle. |
| **0174, deleting** | For "only this chat used it", a parent and its sub-chats count as one chat. | A sub-chat is deleted with its parent. What it made is then listed in the parent's dialog. |
| **[0177](0177-chat-in-a-folder.md), a chat in a folder** | A folder holds the user's own files, on one computer. The project holds what the user and the model work out together, on the server. Working notes go in the project, not in the folder. | A file saved into the folder is a copy. The artifact stays in the project, and a later change to one does not reach the other by itself. A document that lives in the folder, such as LaTeX, is the exception, and open there. |
| **0177, from another chat** | Any chat of the project can open an artifact that came from a folder. | A chat tied to another folder cannot save it back there. A chat without a folder can, as today, where **Allow changes** is on. |
| **0177, Chat or Agent** | A coding session does not know the project, so it does not reach the project's artifacts. | If Agent is chosen from a project, the user may expect it to. Open, and the same question as the link of ADR 0118. |
| **[0179](0179-experiments-in-a-project.md), experiments** | A document is enough for notes on what was tried. | Facts written by code (times, state, exit code) still need records. Whether the finding can be a document that the record points to is open. |

## Proposed

Everything in this section is proposed, not the owner's.

1. **Details of ownership.**
   - **Archiving a chat** leaves its artifacts where they are.
   - **Moving a chat** into a project, between projects or out of one: the artifacts that only it used go with it. Those that other chats used stay, and the chat can still open them. This limits the rule he agreed to (moving a chat brings its artifacts along): the chat then shows a card for an artifact that the other chats of its new project cannot open. Open question 2.
   - **The store and the migration.** Today the text of a document is inside the chat's messages, edits by hand are beside them, and files are rows tied to a chat. The store should be looked at together with the file registry of ADR 0152. The migration gives each existing artifact an id, its history and one chat that refers to it. Old messages keep showing their cards. It has to be safe to run twice and to stop halfway, and the way back to an earlier version has to be written down before it ships.
2. **The one history: two things to settle.** An edit from another chat makes a new version of the same artifact, not a copy.
   - Answers can be regenerated, so a chat has branches, and today versions belong to one of them.
   - Names are unique within one chat only, so artifacts need an id of their own.
3. **The chat that made it says so:** a line such as "Changed in *Expense report 2027*", with a link. The model there sees the new text, as after an edit by hand. A note saying who changed it exists for Office and PDF files only, and would be new for the rest.
4. **The model gets names, not contents.** A tool searches the project's artifacts by name, lists them with kind, date and chat, and then opens one. Nothing is added to every message: as with past chats (ADR 0139), the model asks when it needs it. Searching inside them can come later.
5. **Two chats at once:** a write names the version it read, and is refused if there is a newer one, as a save by hand is refused today. Today's turn lock (ADR 0135) does not do this: it only closes the user's open editors. It would have to close them also when the turn runs in another chat.
6. **The scratchpad is an instruction, not a feature.** In a project, the model is told that it may keep working notes in a document, should look for an existing one first, and should keep one up to date instead of starting another. It needs a test on the model in use: too many small documents would be worse than none.
7. **What follows from not deleting files made in a project's chats** (the owner's point 5). The administrator's period then covers only chats outside projects, and the Storage page has to say so. The limit of 200 files or 250 MB for one chat was eased by old files being deleted, so it needs another rule in a project, and the administrator needs to see what projects use. It depends on proposal 1: today archiving a chat takes it out of the project, which would put its old files back under the period, and the next sweep would delete them.
8. **Only the user's own artifacts,** checked at each read, as for past chats.

## Open

1. **Chats outside projects.** Their artifacts live in the user's own space. The owner agreed that this works the same way as in a project, which could mean that every chat outside projects can reach them. Proposed: only the chats that refer to them, which is narrower. His to confirm.
2. **Moving a chat whose artifacts other chats use too:** leave those artifacts where they are, as proposed, or take them along, so that the other chats refer to something in another project?
3. **Does a chat that only read an artifact count as using it?** Proposed: yes, so that deleting the chat that made the expense report does not delete it while a newer chat works from it. Such a chat would then be in the artifact's list too, but show no card.
4. **Deleting a project.** Today its chats can be kept as regular chats. Its artifacts would then move to the user's own space; proposed, not settled.
5. **How much a project may hold,** now that its files are not deleted by age (proposal 7).
6. **Artifacts shown by coding agents.** The project's Artifacts tab lists them when a chat started the session. Proposed: readable from every chat, and changed only as today.
7. **Sharing (the owner's point 3).** Who can be given an artifact or a chat, whether they only read or also edit, and whether they see later changes. This is separate work and deserves its own ADR. The owner's points 1 and 2 do not wait for it.
8. **Experiments (ADR 0179)** keep records in the database. Does a project's working memory make part of that unnecessary?

## Could use the same machinery

- **The mail draft the user can edit before it is sent** (C490). The owner thinks it can use the machinery of native documents (2027-01-01). It stays in the backlog and is not part of this design.

## Not part of this

- Project files, pinning and project notes.
- Editing together at the same moment.
