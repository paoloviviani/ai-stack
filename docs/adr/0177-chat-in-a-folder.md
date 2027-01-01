# ADR 0177: A chat in a folder

- **Status:** **Step 1 accepted and built** (owner 2026-12-28; [Cerea #946](https://github.com/paoloviviani/Cerea/pull/946), and Undo in [Cerea #948](https://github.com/paoloviviani/Cerea/pull/948)). The rest is proposed, **to be reviewed**: a draft that records options, not approved for building.
- **Backlog:** C449 (save any type of file back; very high priority for the owner) and C445 (the rest).
- **Part of:** [The big office work and scientific research overhaul](../../reports/office-and-research-overhaul.md), which also defines the words used here.
- **Builds on:**
  - ADR 0102: connectors on the user's own computer;
  - ADR 0135: versions of a file are snapshots, and a save never overwrites one;
  - ADR 0170 (proposed): a chat file opened in Word.
- **To review together:** [ADR 0183](0183-project-artifacts-as-working-memory.md) (artifacts belong to the project; direction accepted 2027-01-01), ADR 0174 (sub-chats) and ADR 0179 (experiments). See [Files in the folder and artifacts in the project](#files-in-the-folder-and-artifacts-in-the-project).
- **Based on:** reading Cerea 0.103.0 (`1a9e051`). **Nothing was run** for the draft. What step 1 became is in its own section.
- **Taken from:** the first drafts of ADR 0176, which held this text until 2026-12-28.

## Context

Office and knowledge work happens in folders on a user's computer. In Cerea 0.103.0, in folders the user shared from the desktop app, the chat can list, search and read files, and create, edit and move them where the user turned on **Allow changes**. No coding agent is needed. Active workspaces can only be read, unless the same folder is also shared with **Allow changes**. Four things are missing:

- **It saves only text.** `write_file` and `edit_file` take text, up to 1 MB. The chat can read a Word file from the folder and edit it, but the result stays in the chat, and the user downloads it and replaces the file by hand.
- **No undo.** Replacing a file loses what was there.
- **No chat is tied to a folder.** A chat reaches all the folders the user shares and all active workspaces, from every chat, where the connector for files on that computer is on.
- **The user is not told** in the chat where it works, or what is missing when the computer is off.

## Who acts in the folder

**The owner's view** (2026-12-28): a chat in a folder is mostly useful for knowledge and office work, on the plain desktop app, where no coding agent is installed. For that work the owner prefers giving the chat's model tools to act in the folder over shipping opencode with the app and delegating to it. opencode stays for code, where it is very good. Office work has to be supported too. This is a preference on a draft, not a go to build.

**Reasons for it** (proposed):

- Cerea's tools for Word, Excel, PowerPoint and PDF files are in the chat. An opencode session can already get the text of such files from Cerea, but it works through a shell and text edits, and would have to call back to Cerea to change them.
- Delegating makes two contexts: the agent does not know what was said in the chat, and the user gets its summary.
- It would be one more engine to install and update on every computer.

## Step 1: save any type of file back (built)

**As built** ([Cerea #946](https://github.com/paoloviviani/Cerea/pull/946), [Cerea #948](https://github.com/paoloviviani/Cerea/pull/948)); the plan it came from is kept below:

- `write_file` takes any file of the chat by reference, up to 30 MB, the same limit as for reading documents. Cerea sends the bytes; the model never handles them. Pictures are still read up to 8 MB, and `edit_file` still takes text up to 1 MB.
- Cerea keeps the revision of each file the chat read or saved, and sends it with the next save. A file that changed since is not replaced. This also holds for calls after an approval and for helpers. A file the chat never read can be replaced when the model asks to overwrite it.
- A galopin from before this change saves only text up to 1 MB. For anything else the chat says that the computer has to be updated, and nothing is written.
- The approval card names the file and the destination under **Show details**, as for every connector.
- **Not tried:** Word with the file open, macOS, Windows, and folders kept in step by a cloud drive.

**The plan:**

This step stands alone. It works in shared folders as they are today, before any menu exists.

**Already there:** the chat can pass one of its files to a connector by reference, up to 8 MB, without the model writing out the content. `write_file` replaces a file in one step, so it is never half written.

1. **`write_file` also takes a file of the chat,** of any type. The model names the file and the destination, and never handles the bytes.
2. **Only where Allow changes is on,** and with the chat's approval setting, as for text today. The card says which file is replaced, and in which folder.
3. **It refuses to replace a file that changed since the chat read it.** Today `write_file` checks this only when the model passes the revision it read, and `read_document` and `read_image` return none. Every read has to return it, and the check has to be made by code, without relying on the model to pass it. On a refusal the chat reads the file again, or saves beside it under another name if the user prefers.
4. **One size limit** for reading, passing and saving. Today they are 30 MB, 8 MB and 1 MB.
5. **A save is reported as it happened.** A file that is open in another program may refuse to be replaced, or the program may later save its older copy over ours. To be tried with Word on Windows and on a Mac, and in a folder kept in step by a cloud drive.

### Undo

**Decided by the owner on 2026-12-28** and built in [Cerea #948](https://github.com/paoloviviani/Cerea/pull/948): a small version, with no list of versions and no setting.

- Before a file is replaced, by a save or a text edit, galopin keeps it in its own data folder on that computer, never in the user's folder. If the copy cannot be made, the file is not replaced.
- Copies stay for 30 days and up to 1 GB per computer; the oldest go first. A file over 50 MB is replaced without a copy, and the result says so.
- The chat shows one **Undo** on that change. It refuses when the file changed again since, and when the folder no longer allows changes. Consecutive changes can be undone one after the other, the newest first.
- After an undo, the chat has to read the file again before it can save over it.
- New files, moves and renames have no Undo: they never replace a file. The assistant still cannot delete files.
- Only the user can undo. The model has no tool for it.
- galopin's own folder is never part of a shared folder.

**Why on the computer and not as a version in the chat:** files stay where they are, large ones too, and nothing is copied to the server that the chat had only partly read. The price is that Undo needs the computer on.

## Step 2: tie a chat to one folder

**Open: how the folder is chosen.**

| | **1. A menu: "Work in a folder"** | **2. The chat asks when it needs to** |
|---|---|---|
| **What the user does** | Chooses a folder when starting the chat. The chat stays there. | Nothing at first. When local work is needed, a question names the computer and the folder. |
| **What the user sees** | The folder, always, at the top of the chat. | An ordinary chat that gains a folder halfway. |
| **Computer off** | The chat says that there is no local access, and which tools are missing. | The same once a folder is in use. Before that, the question can only offer to wait or to go on without. |
| **For** | Clear and predictable. The model knows from the first message where it is. | Nothing to learn or to decide in advance. |
| **Against** | One more choice before the first message. A user who did not make it has to add the folder later. | It rests on the model asking at the right moment. One more question in the middle of the work. |

**They can be combined:** the menu sets the folder, and a chat without one offers to add it when the work calls for it. Both end in the same state, a chat with one folder.

**What holds in either case** (proposed):

- **It narrows.** The chat's file tools work in that folder only, not in the user's other shared folders or workspaces. This is enforced in code, not asked of the model.
- **Allow changes stays where it is,** on the computer. Choosing a folder in a chat never gives more access than the user gave there.
- **The menu lists folders already shared.** Sharing a new one is done on the computer, so that nobody who gets into a Cerea account can open new folders from the web.
- **One folder for each chat.** Changing it halfway is allowed and shows in the chat.
- **In a shared project,** the folder belongs to the user's own chat. Other members do not see it.

### When the computer is off

The folder is reachable from the web or a phone as long as the computer is on. When it is not:

- the top of the chat says that the computer cannot be reached, and since when;
- the model is told which tools are missing, so it says so instead of trying or guessing;
- files the chat already opened can still be read and changed in the chat. **Proposed:** saving them back then waits for the user to ask again. A save made hours later, without the user watching, is not worth the surprise.

## Step 3: fixed actions, with LaTeX first (proposed)

**No general shell in the chat.** With one, the chat becomes a coding agent, with all its permission questions, for users less able to judge them. Instead, the folder can offer **fixed actions**: each does one thing, is written by us, and accepts only a file, never a command. For anything freer, Python runs in Cerea's sandbox on copies of the files.

**The first is compiling a LaTeX document,** with the LaTeX installed on the user's computer:

- The document shows in the chat as an artifact, with code and preview, which is what the owner asked for. Figures, bibliography and several files work, because they are simply in the folder.
- It compiles without a model: when the assistant saved a change, or when the user presses a button.
- The last PDF is kept in the chat with the time it was compiled, so it still shows with the computer off. Cerea cannot know what changed since, and says that compiling is not available.
- Errors go to the user in short, and to the model with the part of the log that matters.
- **It runs without shell escape and with restricted file access.** Otherwise a document could run commands, or copy a private file into the PDF. A `latexmkrc` in the folder is code too and is not read. That breaks some papers, and the message has to say why.
- If no LaTeX is installed, Cerea says so. It does not install one.

**Open:** whether a single LaTeX file, in a chat without a folder, deserves a preview too.

## Safety (proposed, not decided by the owner)

- **Mixing sources is the risk.** A chat that reads the folder and also the web or email can be tricked by an instruction hidden in either into sending a file out. Tying the chat to one folder limits the damage and does not remove it.
- **So sending out needs care, also on Allow.** One option: once a chat has read its folder, actions that send content to somebody else ask every time. That costs more cards. **Open.** On 2027-01-01 the owner said no to a general rule that asks more when private data and outside text meet in a run; whether that covers the folder too is to be confirmed.
- **Undo covers mistakes in the folder,** which is why it came with step 1 and not later.

## Folders that hold a repository

The same menu could serve both kinds of work, with a coding agent offered when the folder holds a repository. The chat's own tools stay available for its documents. This touches ADR 0174 (chats hand work to agents, proposed) and is **open**. So is whether the chat may change files in a workspace, which it can only read today, and whether the menu lists workspaces at all.

## Files in the folder and artifacts in the project

With [ADR 0183](0183-project-artifacts-as-working-memory.md), an artifact belongs to the user and lives in the project, and every chat of that user in the project can open it. That model is the owner's (2027-01-01). What it means for a folder is **proposed**:

- **The folder holds the user's own files, and the project holds what the user and the model work out together.** Working notes stay in the project, not in the folder.
- **Saving to the folder makes a copy there.** The artifact stays in the project, and a later change to one does not reach the other by itself.
- **The folder belongs to the chat, not to the project.** Another chat can open the artifact. If it is tied to another folder, it cannot save it to this one. Without a folder it can, as today, where **Allow changes** is on.
- **Open: a document that lives in the folder and shows as an artifact,** such as LaTeX (step 3). There the file in the folder is the source, and it is not settled what another chat of the project sees.
- **Sub-chats** ([ADR 0174](0174-chats-hand-work-to-agents.md#sub-chats)): whether a sub-chat works in its parent's folder is **open**. Proposed: yes, in the same folder and with no other.
- **Experiments** ([ADR 0179](0179-experiments-in-a-project.md)) belong to the project as well, so a chat in a folder is where the two meet.

## Chat or Agent in the message box

**The owner's idea** (2027-01-01, from the look at [Odysseus](../../reports/ideas-from-similar-tools.md#odysseus)): choose chat or agent in the message box, with the place where the agent runs below it. It belongs to the overhaul, with the chat tied to a folder. The idea is the owner's; what follows is **proposed**, and nothing is approved for building.

- **The choice is made when starting.** A coding session's agent, computer and workspace are fixed from its first message. After it, the choice goes away and the place stays visible; for a chat with a folder that is the top of the chat, as in step 2.
- **One line below the message box says where.** For an agent: the computer or cloud environment, the workspace and, where there are several, the agent. For a chat: **Work in a folder**, empty unless the user picks one. So the menu of step 2 and this choice are one line, not two.
- **Plan, Ask, Auto and Allow** are inside the message box when Agent is chosen, as in a session today.
- **What was typed stays** when the user changes the choice. If the computer is off or refuses the session, the reason shows on that line and the text is kept.
- **Users without coding agents** see no choice.
- **The same on the web, the phone and the Mac app.** On a phone the line is one button that opens a sheet.
- **New session** would open the same page with Agent chosen, and could replace its dialog. That dialog also sets the model, a profile (agent and model together) and an optional title, adds a folder, and opens pairing when no computer is paired. Each needs a place first: the model and the profile in the message box's model menu or on the line below, adding a folder and pairing in the menu of places. The same dialog also opens from a workspace, from the workspace's menu and from `/new` in a session. Removing it needs the owner's explicit yes.
- **Sub-chats are not affected** ([ADR 0174](0174-chats-hand-work-to-agents.md#sub-chats)). This is what the user starts; a sub-chat is what a chat starts.

**Different from Odysseus,** where the switch means "may it use tools?", within one conversation and always on its server, and the server often moves a Chat message to Agent by itself. A chat in Cerea already has tools, so here Agent means a coding agent in a folder on a chosen computer.

**Open:** whether the word is Agent or Code, since somebody doing office work could pick Agent and get a coding agent; and whether it always starts on Chat or remembers the last choice. Proposed: Code, and always Chat.

## Alternatives considered

- **Ship opencode with the desktop app for office work.** See above: the owner prefers tools in the chat.
- **A general shell in the chat, with approvals.** Not proposed, for the reasons in step 3.
- **Keep the folder and the server in step automatically.** Not proposed: it copies whole folders to the server, and two-way copying brings conflicts nobody asked for.
- **A folder on the server for every project.** Set aside: a project has no folder, and it would add a third place for files.
- **"Open in Word" alone** (ADR 0170). It serves files that live in a chat. It does not help when the file belongs in a folder.

## Open, to think about

Nothing is waiting on these.

1. The folder: by a menu, by asking during the chat, or both?
2. ~~The previous versions: on the computer, or in the chat?~~ Decided on 2026-12-28: on the computer, see Undo.
3. Sending content out, once the chat has read the folder: ask every time, or follow the chat's setting?
4. Folders with a repository: the same menu, with the agent as an option?
5. Chat or Agent in the message box: the word, and where it starts.
6. An agent started from a project: does it reach the project's artifacts? Today a coding session does not know the project (ADR 0118, parked; ADR 0179, question 1).
7. Does a sub-chat work in its parent's folder?
