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
- The page cannot tell whether Office is installed. If nothing opens within a few seconds, it offers the download.
- No new setting. The names follow the program: Open in Word, Open in Excel, Open in PowerPoint.

### 2. Each click makes a credential for one file

- Office does not share the browser's sign-in, and Microsoft 365 on Windows [blocks Basic sign-in prompts](https://learn.microsoft.com/deployoffice/security/basic-authentication-prompts-blocked). So the address itself carries a random credential, in the path because Office keeps the path when it saves.
- It opens one file of one chat, for the user who clicked, and nothing else. Only its hash is stored. It is left out of Cerea's logs, and the documentation tells administrators to leave it out of their proxy's logs.
- It stops opening the file after a period without use, and has a final end date. It also ends when the user signs out everywhere, loses access, or deletes the chat. Proposed: 8 hours without use, 7 days at most. **Owner.**
- The user is asked nothing by Office.

### 3. A small WebDAV endpoint, for these files only

- One address per editing session, with the methods Office uses: OPTIONS, HEAD, GET, PROPFIND, LOCK, UNLOCK and PUT. There is no browsing, no folder and no other file.
- LOCK must really work: without a lock, Office opens the file read-only.
- It is part of Cerea's server and needs no new service. A reverse proxy must let these methods and their headers through; the kit's proxy is checked as part of the work.
- It needs HTTPS with a certificate the user's computer trusts.

### 4. A save is never refused silently

The Windows proof of concept found that when the server refuses a save, Word reports it as successful and the user's changes are lost. So:

- A save from an editing session that began properly is **accepted and kept**, even if its credential has since passed its end date or the file has a newer version. After the end date the credential can finish that session but not open the file again.
- When access was withdrawn (the user lost access, or the chat was deleted), the save is refused. The page says so if it is open.
- A save that is not a valid Office file, or is over the size limit, is not stored as a version, and the page shows an error on the file.

**Trial:** whether Word on a Mac also hides a refused save.

### 5. Versions

- Each save updates the working copy. **One editing session makes one version**, taken when Office unlocks the file, or when the lock lapses after a crash or a lost connection.
- A session with no change makes no version.
- The version goes through the function the Office editor uses, labelled "Edited in Word" (or Excel, or PowerPoint). The assistant is told that the user edited the file when it next reads it, as today.

### 6. When the assistant works on the same file

Cerea can switch its own editor to reading while the assistant works (ADR 0135). It cannot do that to Word.

- While the file is open in Word, the chat shows it, and the assistant is told before it reads or changes the file.
- The assistant reads the latest save.
- If the assistant changes the file meanwhile, both are kept. The save from Word becomes the newest version, says which version it started from, and the assistant's stays in the list. This is the existing rule for a late save.

**Trial:** what Word does when the file has changed on the server: whether it asks, or writes over it.

## Waiting for the trial

A small server, separate from Cerea, runs on the owner's Mac with one Word, one Excel and one PowerPoint file, and records what the programs ask for.

| Question | What is known | What depends on it |
|---|---|---|
| Does the file open for editing, without a sign-in prompt? | Reported to work on both systems | The whole decision |
| How does each program save: straight to the file, or through temporary names? | Word saves straight to the file on both systems; Excel and PowerPoint were not measured | Section 3's list of methods |
| Is the file unlocked on closing? | Reported for Word | Section 5 |
| Are there saves the user did not make? | Not known | Section 5 |
| Does Word say that a save was refused? | On Windows, reported that it does not | Section 4 |
| What happens when the file changed on the server? | Not known | Section 6 |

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
