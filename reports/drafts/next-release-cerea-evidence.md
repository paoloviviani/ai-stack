# Draft release evidence: the Cerea release after 0.97.0

- **Status:** draft, written 2026-12-24. No version, no tag and no owner go yet. The live stack was not touched.
- **Tested commits:** main `6b564986c` for the first round, then the branch of [#883](https://github.com/paoloviviani/Cerea/pull/883) (`6293e5d1b`, `0566c6e51`), which is main `dced9db38` plus the fixes of this test. Its last commit, `2f86c0dd1`, was reviewed and has not been tested as an image.
- **Gateway used:** Pystino main `663fea13`; see [its draft](next-release-pystino-evidence.md). Pystino is released first.

## What is in it

| PR | Summary |
|---|---|
| #849, #850, #856, #861, #862, #865, #866, #867, #874, #875, #876 | Coding agents and schedules in the public API (ADR 0169). The web interface uses it and follows its event feed. |
| #871 | One list of chats and agent sessions in the sidebar. |
| #872 | A chat stays on one target of a routed alias. Vibe does the same with the new Pystino. |
| #868 | A Speech page that turns text into audio. |
| #860, #869, #870, #878 | The reviewer takes into account what the user asked for; permission modes cover all of opencode's agents and tools; turns nobody sent cannot delete sessions. |
| #873 | The chat lists, archives and deletes its helpers. |
| #863, #864, #857, #858, #859 | Fixes: a sign-in return sent twice, a session's model on its first open, files on a phone, a goose hang. |
| #879, #880 | Sign-in to Google's and Microsoft's MCP servers; `web_fetch` gets pictures. |
| #883 (open) | The faults found in this test. |

**Still to come, not tested here:** #877 (coding agents in the API), #881 (documents in the API), #882 (pictures in native documents), #884 (a page's pictures listed first, and every JPEG accepted in Word files).

## Faults found in this test

Fixed in #883 unless it says otherwise:

- A chat's row never said "Needs you" or "Working", and the session it had started got a row of its own.
- With the identity provider unreachable since the chat started, a signed-out user got a bare error 500 on every page.
- goose: a session started after deleting the newest one did not work.
- goose offered no models until a first session had been created. 0.97.0 has this too.
- The kit did not pass the speech settings to the chat and the gateway.
- A model that called a tool of a computer's connector before loading it was not told what to do.
- A WebP picture without transparency made the whole Word file fail. The fix is in #884.

## Verified

### Upgrade and way back (`6b564986c`)

- From main back to the published 0.97.0 and Pystino 0.47.0, and forward again to main, on the same data. A first upgrade started from a local image of the 0.97.0 release branch. Users stayed signed in, stored grants refreshed, and chat and console sign-in and sign-out worked each time. No collection or table lost data. Starts took about 20 seconds.
- Going back needs the gateway's downgrade step first.

### On the image of `0566c6e51`

- **Sign-in, refresh and sign-out** with Keycloak on another address, with a stand-in that refuses escaped client credentials, and with Valkey stopped.
- **Identity provider unreachable** from a freshly started chat: every page gives a 503 page with a way to try again, and signing in lands on the page first asked for.
- **A full coding session** on a paired computer: a connector call, a kept and shared file, an edit written back, an outdated edit refused.
- **The chat's row** in Chromium, desktop and phone size: "Needs you", then "Working", then nothing; no dead mark after a delete.
- **goose** (real, 1.63.0): a session started after deleting the newest one works, also after a galopin restart.
- **opencode** (real, 2.5.1): a session waiting for one that is deleted is told and goes on; a finished one's report still arrives.
- **Deletes** on opencode and Vibe, idle, running and waiting for approval.

### On the image of `6293e5d1b`

- **13 agent cases** with a scripted model, all passed. The same 13 passed with a real model (Mistral 5 Nano) on a separate stack, as reported by the session that ran them.
- **A sign-in return sent twice,** one after the other and at once: the user is signed in.
- **Pictures:** with Nano, on that same stack, a public recipe page became a Word file with its main picture, identical to the one fetched. The file's structure was checked, not its look. PNG and JPEG also passed with a scripted model, and the preview draws both.
- **OAuth connectors** with a mock server: a sign-in stored on the older image still works, and a new one can be made.

### On `6b564986c`

- **Routing:** a chat held on a backup whose quota is used up goes back to the first choice, in 48 combinations; a used-up first choice still refuses.
- **Coding agents** with the real opencode, goose and Vibe: start, stream, Ask, Allow, Plan, stop, delete, model on the first open. Turns nobody sent cannot delete a session (opencode only). An older galopin (0.97.0) still works.
- **Web interface** in Chromium: the new sidebar, the phone's drawer, the Speech page, the Agents pages, and 26 pages in four combinations of size and theme.

## Not verified

- **CI on the last commit of #883,** and a built image of it.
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

- A chat open in two windows does not show the other window's new messages by itself. It never did.
- goose and Vibe: the first message after the engine died in the middle of a command is not answered. 0.97.0 has this too.
- On the Speech page, text over 10,000 characters is cut without a word.
- On a phone, the table of shared links hides **Revoke**.
- Focus is lost after Escape in a chat's row menu.
- A session deleted outside Cerea leaves small records under its id.
- A folder registered twice on a computer is listed twice, with all its sessions.
- Fetching a picture from another address than its page's asks for approval.

## For the release notes

- Release Pystino first, and name its version where the notes speak of Vibe staying on one target.
- **Going back** also needs the gateway's downgrade step, and reviewer instructions over 2,000 characters shortened.
- One line at the top: update galopin on every computer, restart cloud environments, and update a separate sandbox host.
- An operator's own proxy must pass `/chat/api/v3/`, WebSocket connections included. Live updates of the web interface need HTTP/2.
- Users reload open tabs once after the upgrade.
- Move the kit's pins and the contract check's Pystino version together, and run `galopin-last-changed.sh`.
