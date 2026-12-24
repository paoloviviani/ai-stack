# Release evidence: Cerea 0.98.0

- **Date:** 2026-12-24. Written before the tag; "The release itself" was added afterwards.
- **Status:** released on 2026-12-24 from `ce1c89682`, the merge of #887.
- **Release pull request:** [#887](https://github.com/paoloviviani/Cerea/pull/887), last commit `b159010a3`.
- **Tested commits:** the full test used images of `06c63e81f`, the same code as main `a96b0527f`. #887 adds one fix to galopin in two commits, the version and pins, and the notes; what that touches was tested again on an image of `fa2862a82`. `481219820` came after it and changes how a restored file version is dated; that, sign-in and a coding session were tested on its own image. `b159010a3` changes only a test helper. Results of earlier images are listed with their commit.
- **Gateway used:** Pystino main `bcf53475`, released first as [0.48.0](2026-12-24-release-pystino-0.48.0-evidence.md).
- **Owner go:** 2026-12-24, 16:20 UTC: "Don't wait for me, keep pushing", in answer to the plan to publish both releases once the final test passes; and 17:45 UTC: "publish without the nano test". The upgrade of the live stack is not part of it.

## What is in it

| PR | Summary |
|---|---|
| #849, #850, #856, #861, #862, #865, #866, #867, #874, #875, #876 | Coding agents and schedules in the public API (ADR 0169). The web interface uses it and follows its event feed. |
| #871 | One list of chats and agent sessions in the sidebar. |
| #872 | A chat stays on one target of a routed alias. Vibe does the same with the new Pystino. |
| #868, with #796 | A Speech page that turns text into audio. |
| #860, #869, #870, #878 | The reviewer takes into account what the user asked for; permission modes cover all of opencode's agents and tools; turns nobody sent cannot delete sessions. |
| #873 | The chat lists, archives and deletes its helpers. |
| #863, #864, #857, #858, #859 | Fixes: a sign-in return sent twice, a session's model on its first open, files on a phone, a goose hang. |
| #879, #880 | Sign-in to Google's and Microsoft's MCP servers; `web_fetch` gets pictures. |
| #877, #881 | Coding-agent fixes in the public API; documents, projects and the rest of it, as a preview. A computer with coding agents is confirmed only in the web interface. |
| #882 | The assistant can put the chat's pictures in native documents. |
| #884, #885 | A page's pictures listed first, every JPEG accepted in Word files, and fewer approval cards for web pages and pictures. |
| #883, #887 | The faults found in this test. |

## Faults found in this test

Fixed in #883 unless it says otherwise:

- A chat's row never said "Needs you" or "Working", and the session it had started got a row of its own.
- With the identity provider unreachable since the chat started, a signed-out user got a bare error 500 on every page.
- goose: a session started after deleting the newest one did not work.
- goose offered no models until a first session had been created. 0.97.0 has this too.
- The kit did not pass the speech settings to the chat and the gateway.
- A model that called a tool of a computer's connector before loading it was not told what to do.
- A WebP picture without transparency made the whole Word file fail. The fix is in #884.
- A coding session stopped while it asked for an approval went on saying "Needs you", with a card that did nothing. 0.97.0 has this too. The fix is in #887.
- A file version restored in the same millisecond as the newest one was recorded, or on a server whose clock is behind, was not the current one, and "Delete older versions" could delete it. One CI run failed on this, and it was reproduced in 3 of 300 tries. The fix is in #887, with a test that fails without it.

## Verified

### On the image of the last product change (`481219820`)

- **A restored file version:** a Word file with three versions, the second made current again; "Delete older versions" keeps it with the same bytes.
- **Sign-in, refresh and sign-out** with Keycloak on another address and with a stand-in that refuses escaped client credentials, as GitLab does. With Valkey stopped, sign-in to chat and console and sign-out only.
- **A full coding session** on a paired computer, as below.

### On the image of `fa2862a82`, the release code but for its last two commits

- **Stop while a session asks for an approval,** with the real opencode, goose and Vibe: the card goes, the session is idle, and a late answer is refused. With goose this was also run for an approval that galopin itself asks for. Stop in the middle of an answer, going on afterwards, and delete also passed. The fix was reviewed twice.
- **13 agent cases with a scripted model,** all passed.
- **The unread mark,** in Chromium: a chat that went on by itself after an agent session, and one after a scheduled run, is marked when it was not open and is not marked when it was open. Reading it clears the mark.
- **Sign-in, refresh and sign-out:** with Keycloak on another address, with a stand-in that refuses escaped client credentials, as GitLab does. With Valkey stopped, sign-in to chat and console and sign-out only.
- **A full coding session** on a paired computer with the image's own galopin: a connector call, a kept and shared file, an edit written back, an outdated edit refused.

### On the image of `06c63e81f`, the same code as main

- **Upgrade from the published 0.97.0 and Pystino 0.47.0, back, and forward again,** on the same data. Users stayed signed in, stored grants refreshed, and sign-in to chat and console and sign-out passed each time. No collection or table lost data, except that the number of sign-in sessions changed with the test's own sign-ins and sign-outs. Each start took 13 to 34 seconds.
- **Sign-in** with a stand-in that refuses escaped client credentials, as GitLab does; with Valkey stopped (sign-in and sign-out only); and a sign-in return sent twice.
- **Pictures:** placed in native documents, still there after a reload and an edit, and in the Word and PDF exports; pictures of a page the chat had read are fetched without a card; other addresses and blocked ones are not. A fetched WebP picture reaches a Word file.
- **The public API:** 14 areas of documents, projects and the rest, called with an app's token. That token cannot confirm a computer with coding agents.
- **Computers,** with the real opencode, goose and Vibe, and with the galopin of 0.97.0: sessions, approvals, terminals and their exit codes, a deleted session, and the marks on the chat's row.
- **Python in the server's sandbox** makes files and saves new versions. The sandbox ran with runc, not gVisor.
- **The web interface** in Chromium: 16 different pages on desktop and phone size, the Speech page, and "Delete older versions".

### Earlier images: upgrade and way back (`6b564986c`)

- From main back to the published 0.97.0 and Pystino 0.47.0, and forward again to main, on the same data. A first upgrade started from a local image of the 0.97.0 release branch. The first try of going back did not count, because the 0.97.0 images were missing on the test machine. Users stayed signed in, stored grants refreshed, and chat and console sign-in and sign-out worked. No collection or table lost data. Starts took about 20 seconds.
- Going back needs the gateway's downgrade step first.

### Earlier images: `0566c6e51`

- **Sign-in, refresh and sign-out** with Keycloak on another address, with a stand-in that refuses escaped client credentials, and, for sign-in and sign-out only, with Valkey stopped.
- **Identity provider unreachable** from a freshly started chat: every page gives a 503 page with a way to try again, and signing in lands on the page first asked for.
- **A full coding session** on a paired computer: a connector call, a kept and shared file, an edit written back, an outdated edit refused.
- **The chat's row** in Chromium, desktop and phone size: "Needs you", then "Working", then nothing; no dead mark after a delete.
- **goose** (real, 1.63.0): a session started after deleting the newest one works, also after a galopin restart.
- **opencode** (real, 2.5.1): a session waiting for one that is deleted is told and goes on; a finished one's report still arrives.
- **Deletes** on opencode and Vibe, idle, running and waiting for approval.

### Earlier images: `6293e5d1b`

- **13 agent cases** with a scripted model, all passed. The same 13 passed with a real model (Mistral 5 Nano) on a separate stack, as reported by the session that ran them.
- **A sign-in return sent twice,** one after the other and at once: the user is signed in.
- **Pictures:** with Nano, on that same stack, a public recipe page became a Word file with its main picture, identical to the one fetched. The file's structure was checked, not its look. PNG and JPEG also passed with a scripted model, and the preview draws both.
- **OAuth connectors** with a mock server: a sign-in stored on the older image still works, and a new one can be made.

### Earlier images: `6b564986c`

- **Routing:** a chat held on a backup whose quota is used up goes back to the first choice, in 48 combinations; a used-up first choice still refuses.
- **Coding agents** with the real opencode, goose and Vibe: start, stream, Ask, Allow, Plan, stop, delete, model on the first open. Turns nobody sent cannot delete a session (opencode only). An older galopin (0.97.0) still works.
- **Web interface** in Chromium: the new sidebar, the phone's drawer, the Speech page, the Agents pages, and 26 pages in four combinations of size and theme.

## Not verified

- **A real model on the release code.** Mistral 5 Nano passed the 13 cases on `6293e5d1b`, before #877, #881, #882, #884 and #885. The run on the final code was started, but the model was not running. The owner chose to publish without it.
- **Several pictures of one page in a Word file,** asked for in a later message, with a real model.
- **gVisor** with the server's sandbox, and diagrams, slides as PDF and the Office preview and editor through the new API: the test stack had no renderer.
- **Sign-in through a real GitLab.** To be checked before any upgrade of a live stack.
- **Sign-in to the real Google and Microsoft servers** with #879.
- **The reviewer's new default text** with a real decision model, in this test.
- **Speech** with a real provider or Kokoro, from the Speech page.
- **Safari, Firefox and a real phone;** galopin on macOS; the desktop app.
- **The admin pages,** and creating a schedule by hand.
- **The chat tidying its helpers** (#873) on a built image; it was tried with a real model when it was made.
- **Archiving a session,** committees, and sessions started on another computer.
- **Several chat replicas,** cloud environments, and a sandbox host on another machine.

## Known problems

- While the newest version of a file carries a time in the future, because a server's clock was ahead, a version saved next does not become the current one until that time has passed.
- Stop, pressed in the same instant as galopin raises an approval of its own in a goose or Vibe session, can still leave a dead card. The review found it with a stress test, about once in 2,000 tries made for it.
- The test data logs one error at every start, on 0.97.0 too: `person_key_rekey_merge_without_target`. It comes from a made-up user of an earlier test.
- In a browser, keys typed in the instant a terminal appears can be lost. 0.97.0 has this too.
- The fourth chat that runs Python on the server within 20 minutes can be refused a sandbox, with the default limits.
- A session whose sub-agent asks for an approval can still say "Needs you" after Stop.

- A chat open in two windows does not show the other window's new messages by itself. It never did.
- goose and Vibe: the first message after the engine died in the middle of a command is not answered. 0.97.0 has this too.
- On the Speech page, text over 10,000 characters is cut without a word.
- On a phone, the table of shared links hides **Revoke**.
- Focus is lost after Escape in a chat's row menu.
- A session deleted outside Cerea leaves small records under its id.
- A folder registered twice on a computer is listed twice, with all its sessions.
- Fetching a picture from another address than its page's asks for approval.

## Risks

- **The size of the batch:** about 30 pull requests, with a new sidebar and the web interface's coding agents on the public API.
- **An operator's own proxy** must pass `/chat/api/v3/`, WebSocket connections included, and speak HTTP/2 to browsers for live updates between tabs.
- **Galopin must be updated** on every computer that runs coding agents for several of the fixes. An older one goes on working.

## Going back

Cerea 0.97.0 with Pystino 0.47.0, after the steps in the release notes: speech models and Kokoro providers are deleted first, then the gateway's downgrade step runs with the new version still in place. It was run on the same data, in both directions.

## CI of the release pull request

Green on `b159010a3` except the macOS jobs, with the full browser suite and the contract check against the published Pystino 0.48.0. On the commit before it, one browser test failed because the test itself blocked while it built galopin; `b159010a3` fixes that. The three macOS jobs got no machine and were cancelled. On `481219820` the desktop app was built and its package checked on a Mac for both architectures; the macOS smoke test ran on neither commit.

## The release itself

Another Claude session ran the release. As it reported, `release.sh` printed `released v0.98.0`, and the sign-in on a fresh kit with the published images and the upgrade check from 0.50.0 passed.

Checked again afterwards:

- `ci` and the kit workflow passed on `ce1c89682`. The tag `v0.98.0` and the `stable` branch point at it, and the [GitHub release](https://github.com/paoloviviani/Cerea/releases/tag/v0.98.0) is published with `openapi-v3.json`.
- The six images of the release, and the two of Pystino 0.48.0, can be read without a login.
- **The desktop builds were not attached** when this was written: their workflow was still waiting for a machine.

## Before any upgrade of a live stack

A sign-in through its real GitLab, and a sign-in to a Google or Microsoft connector.
