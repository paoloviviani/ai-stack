# Release evidence: Cerea 0.104.0

- **Date:** 2026-12-28.
- **Status:** ready for the release script; tag not pushed yet. The owner said "release when ready" once Undo was merged and a short test with Nano passed, and asked that this release wait for Pystino 0.51.2. The live stack stays on 0.103.0 until the owner asks for an upgrade.
- **Tested commit:** main `4da51b07` (the merge of #948), built into an image and a galopin binary, on a scratch stack with fixed address ranges, with Nano on the self-hosted server as the model. The release commit [#949](https://github.com/paoloviviani/Cerea/pull/949) adds only the version, pins, galopin marker and the changelog entry on top of it.
- **Gateway:** Pystino 0.51.2, see [its evidence](2026-12-28-release-pystino-0.51.2-evidence.md).

## What is in it

| PR | Summary |
|---|---|
| [#946](https://github.com/paoloviviani/Cerea/pull/946) | The chat saves any file of its own, up to 30 MB, into a folder shared with Allow changes: a Word file read from the folder, changed and saved back, a new spreadsheet, a picture. A file changed on the computer meanwhile is not replaced. Needs the new galopin. |
| [#948](https://github.com/paoloviviani/Cerea/pull/948) | Undo under a replaced file in the chat: galopin keeps the old file for 30 days (1 GB in all, none over 50 MB) and puts it back unless it changed again. galopin keeps its own files apart from the shared folders. |
| [#945](https://github.com/paoloviviani/Cerea/pull/945), [#947](https://github.com/paoloviviani/Cerea/pull/947) | In a shared project, the assistant's search of past chats finds each member's own chats only. Details of the earlier behaviour are not in this public report. |
| [#944](https://github.com/paoloviviani/Cerea/pull/944) | Tools is a list with one page per screen; no "Updated to" line in Computers. |
| [#949](https://github.com/paoloviviani/Cerea/pull/949) | The release commit. |

## Test with Nano (one run, nothing repeated)

| Case | Result |
|---|---|
| A computer paired from main's own galopin, with a folder shared with Allow changes | **Pass.** |
| Nano creates a Word file `report.docx` and saves it into the shared folder (the request names the folder) | **Pass.** A valid file with the requested heading and text. |
| Nano creates a new Excel file `budget.xlsx` and saves it there | **Pass.** A valid workbook with the three rows. |
| Nano reads `report.docx`, changes its heading and saves it back | **Pass.** The file on disk had the new heading. |
| **Undo** under that change, clicked in the chat | **Pass.** The line said "Undone: the earlier version is back" and the file on disk had the old heading again. The copy sat in galopin's own folder, outside the shared folder. |
| Past chats in a shared project, two users (admin owns it, the second is a member), Nano answering | **Pass.** After each user told a different fact in their own chat, the search of past chats found only the asking user's own chat: the member found their own and not the owner's; the owner found their own and not the member's. |

## Release checks run before the tag

On the release branch of [#949](https://github.com/paoloviviani/Cerea/pull/949) (main `4da51b07` plus the release commit), images built locally from it:

| Check | Result |
|---|---|
| **Upgrade from v0.103.0 and back** (`upgrade-check.sh`, with a go-back step added to a throwaway copy) | **Pass.** Installed v0.103.0, seeded a chat with an attachment, a knowledge base with a file and a project with a chat, upgraded to the candidate (Pystino 0.51.2 pinned), and verified the data and sign-in. The person-key re-key ended `done` with nothing left over. Then went back to v0.103.0 with the old kit and verified the same data and sign-in again: `UPGRADE_OK` and `BACK_OK`. Total 404 s. |
| **Sign-in exchange with the built image against the live sign-in provider** (a made-up code sent with the real state and cookies, from a scratch container with its own database) | **Pass.** The provider answered with status 400 (it accepted the client and refused the code), not the 401 `invalid_client` of 0.95.0. A real user's sign-in was not tried. |
| **Route from the build machine to the model server** during the upgrade check | Unchanged in every sample (taken every 30 seconds). |

The release script runs the fresh-kit test and the upgrade check from the oldest supported release again at release time, before it moves `stable`; their results go in the release message.

## Seen, not faults of this release

- **Past-chat search needs a search (embedding) model set up for the deployment.** On the first try nothing was indexed and the member's search found nothing (the owner's was not tried then): the scratch stack had none, and the server logged "No search model is set up". After setting one, all of the above worked. A deployment without one cannot search past chats at all.
- **Nano refuses to "remember" a codeword** it takes for a secret; the message is still indexed as a past chat (finding it by search was not tried). The test used plain facts for the search.
- **Nano needs the shared folder named** in the request; with "the folder" alone it did not take it as the shared one (seen by the thread that built it).

## Not verified

- A real Mac or Windows computer, a file open in Word at the moment of the replace, folders synced by a cloud drive, and Undo with a different model.
- galopin's own folder inside a folder that is shared, through the chat (covered by unit tests and #948's review only).
- #948's macOS x64 check was cancelled twice for lack of a runner, so macOS x64 is **not run**; macOS arm64 passed.
- Safari, a real phone, and a real user's sign-in with the provider (only the made-up-code exchange above was run). The release script's fresh-kit test and its upgrade check from the oldest supported release run at release and are recorded in the release message.

## Risks

- **A computer needs the new galopin** for saving files and for Undo; with an older one the chat saves only text of up to 1 MB and offers no Undo (the assistant says so).
- **Disk:** galopin keeps replaced files for 30 days, up to 1 GB in all; the oldest go first.
- **Going back to 0.103.0** needs no database step; the chat then no longer offers Undo, and the copies stay on the computer until their 30 days are up.

## Before any upgrade of a live stack

Update galopin right after Cerea on every computer that shares folders. Tell users that Undo covers replaced files only (not new files, moves or renames) and keeps no list of versions.
