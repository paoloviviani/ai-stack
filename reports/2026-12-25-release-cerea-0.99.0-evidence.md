# Release evidence: Cerea 0.99.0

- **Date:** written in the night of 2026-12-24 to 25, before the tag; "The release itself" was added afterwards.
- **Status:** released on 2026-12-25 from `59923096d`, the merge of #895.
- **Release pull request:** [#895](https://github.com/paoloviviani/Cerea/pull/895), last commit `e3ae58be3`. It adds the version, the pins, the notes, two paragraphs of the deploy guide and one fix (below) to main `45046e0d2`.
- **Tested commits:** an image of `74c9623a9`; the two commits after it change one test and two sentences of the notes and the deploy guide. Before that, an image of main `a35d34a1d`, which had #886 and #888 but not #890, #892, #893 and the fix.
- **Gateway used:** the published Pystino 0.48.0. Nothing in Pystino needed releasing, so the pin stays.
- **Owner go:** 2026-12-24, 21:48 UTC: "If you can release tonight, don't wait for me". The upgrade of the live stack is not part of it.

## What is in it

| PR | Summary |
|---|---|
| #888 | A rail to jump around long chats. |
| #886 | The web interface uses the public API for documents, projects and the rest (ADR 0169, step 4); open windows follow chats changed elsewhere. |
| #890 | Finished helpers and background tasks fold under Completed. |
| #892 | Agent sessions in the sidebar's list have their ⋯ menu. |
| #893 | Users download the browser extension from Cerea. |
| #894 | A test only. |
| #895 | **Add note** in a knowledge base keeps the base open. Found in this test; 0.98.0 has the fault too. |

galopin is unchanged since 0.98.0.

## Verified

### On the image of the release code (`74c9623a9`)

- **Upgrade from the published 0.98.0, back, and forward again,** on the same data (4,470 chats). Users stayed signed in, stored grants refreshed, and sign-in to chat and console and sign-out passed each time. No collection or table lost documents, and going back needs no database step. The old index of the chats is dropped. The new one was already there from an earlier run; its building was seen on the image of `a35d34a1d`, on the same data. 0.98.0 builds its own again and leaves the new one, which does no harm.
- **Sign-in, refresh and sign-out** with Keycloak on another address and with a stand-in that refuses escaped client credentials, as GitLab does. With Valkey stopped, sign-in to chat and console and sign-out only.
- **A full coding session** on a paired computer with the image's own galopin and the real opencode: a connector call, a kept and shared file, an edit written back, an outdated edit refused. The first try failed because the test did not wait until galopin had connected; the second passed.
- **13 agent cases with a scripted model:** long tool chains, helpers, approvals, stop and background work. All passed.
- **In Chromium,** on desktop; the ⋯ menu, the Completed list and the extension's card also at phone size:
  - The extension's download has the server's version and the repository's files, loads unchanged and opens its panel. Signed out, it is refused. Signing in with it was done with a copy that had the permission for the address already granted, because the browser's own question cannot be answered in the test.
  - The ⋯ menu of an agent session: all five items on desktop, opening by button and long press and deleting on the phone. The entry under Computers follows.
  - The Completed section, with helpers and tasks written into the database, not run.
  - Adding a note; the chat rail; a rename that shows in a second window.

### On the image of main `a35d34a1d`

- **Most areas that moved to the public API** (the exceptions are under "Not verified"), in Chromium: projects, knowledge bases, memory, skills, tools with scripted speech and transcription models, public links, chat files with the document editor and exports, PDF notes, artifacts, and 19 settings, administration and other pages. Refusals show a sentence.
- **Windows following each other:** created, renamed, moved, archived, restored and deleted chats showed in a second tab and a second browser within about a second. Drafts and the scroll position stayed. A window that had been offline or hidden caught up. Another user received nothing. One event connection for each window, and no growing number of requests in six minutes. Over HTTP/1.1 no event connection is held.
- **The chat rail** with 150 questions: jumps to messages not drawn yet, preview, keyboard, during a streaming reply, dark and light, 768 to 1700 pixels wide.
- **General use:** send, stop, regenerate, edit, branches, search.

### Reviews

The threads that made the six pull requests report a code review of each before its merge; only the reviews of #886 and #888 are recorded on GitHub. The release pull request was reviewed as a whole, with the six merged pull requests together: no fault in the code, and corrections to the notes, which are in.

## Known faults, not fixed

Backlog C404. The ones users may meet: an open project page does not follow a chat moved into it in another window, and a chat deleted elsewhere says so only when the user sends. The test data also logs `person_key_rekey_merge_without_target` at every start, on 0.98.0 too: one test account with an unfinished merge.

## Not verified

- **A page of 0.98.0 left open during the upgrade.** About 55 of the old routes it calls were called by script on the new server. Several answered only with a refusal, because the script's input was wrong or the feature was off. The notes ask users to reload.
- **A real model, Mistral 5 Nano included.** It was not run for 0.98.0 either.
- MCP apps, the Office editor with a real Office server, and usage with data, after the move to the public API.
- The browser extension's chat and control of the browser. Its code did not change apart from the version.
- Safari, Firefox and a real phone.
- A real GitLab sign-in, and Google's and Microsoft's.
- Several chat replicas.

## Risks

- #886 changes the calls behind most pages. A fault that shows only with real data or a real service would be in the areas listed above as not verified. Going back to 0.98.0 is putting its kit files back and running `docker compose up -d`.
- Behind an own reverse proxy that passes only listed paths, pages fail if `/chat/api/v3/` is not passed in full. The notes say so.

## The release itself

The first CI run on `74c9623a9` failed one of 16,760 tests. The test dated its data 1 January 2026, and MongoDB expires that collection after a day, so its sweep could delete the data during the test. The failure was reproduced with a faster sweep, and the test now uses today's date. Cerea was not at fault.

On `e3ae58be3` every check passed except the desktop build for Apple silicon, which got no machine. It passed on `74c9623a9` and again on `59923096d`; there the Intel build got no machine.

Another Claude session ran the release. As it reported, `release.sh` printed `released v0.99.0`, and the sign-in on a fresh kit with the published images and the upgrade check from 0.50.0 passed. Its first run stopped before the fresh-kit test because port 80 was in use; it went on with other ports, on the same tag.

Checked again afterwards:

- `ci` and the kit workflow passed on `59923096d`. The tag `v0.99.0` and the `stable` branch point at it, and the [GitHub release](https://github.com/paoloviviani/Cerea/releases/tag/v0.99.0) is published with `openapi-v3.json`.
- The six images of the release can be read without a login.
- **The desktop builds were not attached** when this was written: their workflow was still waiting for a machine.

## Before any upgrade of a live stack

A sign-in through its real GitLab, and a sign-in to a Google or Microsoft connector.
