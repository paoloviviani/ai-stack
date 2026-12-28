# ADR 0177: A chat in a folder

- **Status:** Proposed, **to be reviewed** (2026-12-28). A draft that records options. Nothing here is approved for building, and nothing starts before the owner says so.
- **Backlog:** C449 (save any type of file back; very high priority for the owner) and C445 (the rest).
- **Part of:** [The big office work and scientific research overhaul](../../reports/office-and-research-overhaul.md), which also defines the words used here.
- **Builds on:**
  - ADR 0102: connectors on the user's own computer;
  - ADR 0135: versions of a file are snapshots, and a save never overwrites one;
  - ADR 0170 (proposed): a chat file opened in Word.
- **Based on:** reading Cerea 0.103.0 (`1a9e051`). **Nothing was run.**
- **Taken from:** the first drafts of ADR 0176, which held this text until 2026-12-28.

## Context

Office and knowledge work happens in folders on a user's computer. Today, in folders the user shared from the desktop app, the chat can list, search and read files, and create, edit and move them where the user turned on **Allow changes**. No coding agent is needed. Active workspaces can only be read, unless the same folder is also shared with **Allow changes**. Four things are missing:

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

## Step 1: save any type of file back (proposed)

This step stands alone. It works in shared folders as they are today, before any menu exists.

**Already there:** the chat can pass one of its files to a connector by reference, up to 8 MB, without the model writing out the content. `write_file` replaces a file in one step, so it is never half written.

1. **`write_file` also takes a file of the chat,** of any type. The model names the file and the destination, and never handles the bytes.
2. **Only where Allow changes is on,** and with the chat's approval setting, as for text today. The card says which file is replaced, and in which folder.
3. **It refuses to replace a file that changed since the chat read it.** Today `write_file` checks this only when the model passes the revision it read, and `read_document` and `read_image` return none. Every read has to return it, and the check has to be made by code, without relying on the model to pass it. On a refusal the chat reads the file again, or saves beside it under another name if the user prefers.
4. **One size limit** for reading, passing and saving. Today they are 30 MB, 8 MB and 1 MB.
5. **A save is reported as it happened.** A file that is open in another program may refuse to be replaced, or the program may later save its older copy over ours. To be tried with Word on Windows and on a Mac, and in a folder kept in step by a cloud drive.

### Undo

**Proposed:** before any replacement, of text too, the previous version is kept, and the chat offers **Undo** on that change. Undo refuses in the same way when the file changed again since. The assistant still cannot delete files.

Where the previous version is kept is **open**:

| | **On the computer** (proposed) | **In the chat** |
|---|---|---|
| **How** | galopin keeps it in its own data folder, not in the user's folder | As a version of the file in the chat (ADR 0135) |
| **For** | Files stay on the computer, large ones too. Nothing appears in the user's folder. | Works with the versions users already know. Can be opened when the computer is off. |
| **Against** | Needs a limit on size and age. Can be opened only while the computer is on. | Every replaced file is copied to the server, also those the chat had only partly read. |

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
- **So sending out needs care, also on Allow.** One option: once a chat has read its folder, actions that send content to somebody else ask every time. That costs more cards. **Open.**
- **Undo covers mistakes in the folder,** which is why it comes with step 1 and not later.

## Folders that hold a repository

The same menu could serve both kinds of work, with a coding agent offered when the folder holds a repository. The chat's own tools stay available for its documents. This touches ADR 0174 (chats hand work to agents, proposed) and is **open**. So is whether the chat may change files in a workspace, which it can only read today, and whether the menu lists workspaces at all.

## Alternatives considered

- **Ship opencode with the desktop app for office work.** See above: the owner prefers tools in the chat.
- **A general shell in the chat, with approvals.** Not proposed, for the reasons in step 3.
- **Keep the folder and the server in step automatically.** Not proposed: it copies whole folders to the server, and two-way copying brings conflicts nobody asked for.
- **A folder on the server for every project.** Set aside: a project has no folder, and it would add a third place for files.
- **"Open in Word" alone** (ADR 0170). It serves files that live in a chat. It does not help when the file belongs in a folder.

## Open, to think about

Nothing is waiting on these.

1. The folder: by a menu, by asking during the chat, or both?
2. The previous versions: on the computer, or in the chat?
3. Sending content out, once the chat has read the folder: ask every time, or follow the chat's setting?
4. Folders with a repository: the same menu, with the agent as an option?
