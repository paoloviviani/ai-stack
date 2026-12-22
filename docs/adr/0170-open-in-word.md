# ADR 0170: Open a chat file in Word, Excel or PowerPoint and save it back

- **Status:** Proposed (2026-12-22). The owner asked for this ADR; nothing is built, and no work starts in Cerea before it is accepted. Points marked **Trial** wait for a trial with Office on a Mac.
- **Backlog:** C378.
- **Builds on:**
  - ADR 0135: versions are snapshots, a save never overwrites, one editing session is one version;
  - ADR 0152: one transfer primitive. Its tickets travel in a header, which Office cannot send, so section 2 needs a credential of its own;
  - ADR 0136: the Office preview, which stays.
- **Based on:** reading Cerea's code, Microsoft's documentation, and two projects that do the same: a [Nuxeo add-on](https://github.com/nuxeo-sandbox/nuxeo-labs-webdav-directedit) (Apache-2.0), measured by its authors on macOS and Windows, and a [proof of concept](https://github.com/guyYablonka/webdav-poc) on Windows. Nothing here has been tried with Office by us yet.

## Context

A user who wants to work on a chat file in Word downloads it, edits it and attaches it again. The assistant then has a second file, not a new version of the first. The Office editor in the side pane avoids this, but it needs a Document Server, and some users prefer their own Word. The files connector helps only when the file already lives in a shared folder, and it writes text only, so an Office file the assistant made does not go back there.

Office can open a file from a web address and save it back, over WebDAV, from an `ms-word:`, `ms-excel:` or `ms-powerpoint:` link on a web page. That works from any browser on macOS and Windows, with nothing of ours to install.

## Decision

### 1. An "Open in Word" button on Office files

- It appears on the newest version of a Word, Excel or PowerPoint file in the user's own chat. Older versions, shared chats and withheld files do not get it.
- It is offered beside the preview and the Office editor, and replaces neither. **Owner:** whether it is also shown where an Office editor is connected (proposed: yes).
- One place at a time: while the file is open in the Office editor, the button says so and waits for it to close, and while it is open in Word, the pane opens it for reading. Both would otherwise write to the same working copy.
- A second click while the file is open in Word gives a new address for the same session, and its lock replaces the first, so a crash of Word does not leave the user locked out.
- The page cannot tell whether Office is installed. If nothing opens within a few seconds, it offers the download.
- No new setting. The names follow the program: Open in Word, Open in Excel, Open in PowerPoint.

### 2. Each click makes a credential for one file

- Office does not share the browser's sign-in, and Microsoft 365 on Windows [blocks Basic sign-in prompts](https://learn.microsoft.com/deployoffice/security/basic-authentication-prompts-blocked). So the address itself carries a random credential, in the path because Office keeps the path when it saves.
- It opens one file of one chat, for the user who clicked, and nothing else. Only its hash is stored. It is left out of Cerea's logs, and the documentation tells administrators to leave it out of their proxy's logs.
- It stops opening the file after a period without use, and has a final end date. It also ends when the user signs out everywhere, loses access, or deletes the chat. Proposed: 8 hours without use, 7 days at most. **Owner.**
- The user is asked nothing by Office.

### 3. A small WebDAV endpoint, for these files only

- One address per editing session, with the methods Office uses: OPTIONS, HEAD, GET, PROPFIND, LOCK, UNLOCK and PUT. There is no browsing and no access to any other file.
- **Save As** in Word can write a new name beside the file. It is accepted and becomes a new file of the chat, under the name the user gave. Refusing it risks losing the user's changes (section 4).
- LOCK must really work: without a lock, Office opens the file read-only.
- It is part of Cerea's server and needs no new service. A reverse proxy must let these methods and their headers through; the kit's proxy is checked as part of the work.
- Four things in Cerea need care: SvelteKit's routes do not serve the WebDAV methods by name, the general limit on request size is lower than the limit for saved files, the route must answer Office itself instead of sending it to the sign-in page, and Office limits an address to about 256 characters (216 for Excel), so ours must be short.
- It needs HTTPS with a certificate the user's computer trusts.

### 4. A save is never refused silently

The Windows proof of concept found that when the server refuses a save, Word reports it as successful and the user's changes are lost. So:

- A save from an editing session that began properly is **accepted and kept**, even if its credential has since passed its end date or the file has a newer version. After the end date the credential can finish that session but not open the file again.
- Signing out everywhere stops the credential from opening the file, but an editing session already open can still save.
- When access was withdrawn (the user lost access, or the chat was deleted), the save is refused and not kept. This is the one case where Cerea turns down a good save on purpose, and the page says so if it is open. **Owner.**
- A save that is not a valid Office file, or is over the size limit, does not become a version. The user sees an error on the file in the chat, also when they come back later, and can still save a copy from Word while the document is open there.

**Trial:** whether Word on a Mac also hides a refused save.

### 5. Versions

- Each save updates the working copy. **One editing session makes one version.** The session ends when Office unlocks the file and does not lock it again within a minute (Office on Windows locks and unlocks several times while opening), or when the lock lapses after a crash or a lost connection.
- Two exceptions add a version: when the assistant changes the file during the session, what the user saved so far is kept first, as "Before the assistant's changes" (ADR 0135); and a save that arrives after the session ended makes a version of its own.
- A session with no change makes no version.
- The version is stored the way the Office editor's versions are, with its own label, "Edited in Word" (or Excel, or PowerPoint). The assistant is told that the user edited the file when it next reads it; that notice needs its own wording too.

### 6. When the assistant works on the same file

Cerea can switch its own editor to reading while the assistant works (ADR 0135). It cannot do that to Word.

- While the file is open in Word, the chat shows it, and the assistant is told before it reads or changes the file.
- The assistant reads the latest save.
- If the assistant changes the file meanwhile, both are kept. The save from Word becomes the newest version, says which version it started from, and the assistant's stays in the list.
- **This differs from the Office editor on purpose.** There, the assistant's turn takes the file, and a save that arrives late is kept beside the assistant's version, never as the newest. That works because the editor was told to stop. Word was not, so its user is still working and expects the save to count.

**Trial:** what Word does when the file has changed on the server: whether it asks, or writes over it.

## Waiting for the trial

A small server, separate from Cerea, runs on the owner's Mac with one Word, one Excel and one PowerPoint file, and records what the programs ask for.

| Question | What is known | What depends on it |
|---|---|---|
| Does the file open for editing, without a sign-in prompt? | Reported to work on both systems | The whole decision |
| How does each program save: straight to the file, or through temporary names? | Reported: straight to the file, for Word on both systems and for all three programs on Windows. Excel and PowerPoint on a Mac were not measured | Section 3's list of methods |
| Is the file unlocked on closing? | Reported for Word | Section 5 |
| Are there saves the user did not make? | Not known | Section 5 |
| Does Word say that a save was refused? | On Windows, reported that it does not | Section 4 |
| What happens when the file changed on the server? | Not known | Section 6 |
| Where does Save As put the copy? | On Windows, reported to be a new name beside the file | Section 3 |

The trial does not cover Windows, long sessions (renewing the lock), a sleeping computer or large files. Windows needs its own run before a release: Protected View there may open the file for reading first.

## Not included

- **LibreOffice.** It can edit over WebDAV, but opening it from a web page may need a helper on each computer.
- PDF and other file types, and files that are not in a chat (projects, knowledge, agents' files).
- Two people editing at once.

## Alternatives

- **The Electron app watches a copy.** Any program would work, but only for users of the app. It has no Windows build, the page has no link to the app today, and a native app is planned to replace it on the Mac.
- **galopin watches a copy.** Only on a paired computer, with no native Windows, and it needs a new operation.
- **A sync folder**, as Nextcloud does: a client to write and support on every system.
- **The files connector as it is.** Enough for files in a shared folder, and it stays the way to do that.

## Consequences

- Users with Office get full Word, Excel and PowerPoint on chat files, also where no Office editor is connected.
- Cerea takes on a second kind of credential and a protocol that Office interprets in its own way. A change in Office can break it, so it needs a check with real Office before releases that touch it.
- The native app can use the same links.
