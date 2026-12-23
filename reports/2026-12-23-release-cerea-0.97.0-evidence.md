# Release evidence: Cerea 0.97.0

- **Date:** 2026-12-23. Release commit: `23670a4f7`, the merge of [#855](https://github.com/paoloviviani/Cerea/pull/855).
- **Tested commits:** the final run used an image of `250daf239`, the release branch with everything in it. One commit came after it, `0d534287f`: it changes release notes, one documentation line, one browser test and the Pystino version that CI's contract tests use. The way back and the real-model runs used `83a021019`, main before #831 and #851 to #854 were added. The upgrade used `f098ecd02`, which also has #853.
- **Owner go:** 2026-12-23, 14:27 UTC: "Yes go ahead with the release", and 14:59 UTC: "Confirmed", to the statement that this is the go to release once the tests pass. The upgrade of the live stack is not part of it.
- **Status:** released on 2026-12-23. Written before the tag; "The release itself" was added afterwards.
- **Pins:** [Pystino 0.47.0](2026-12-23-release-pystino-0.47.0-evidence.md), released before.

## What is in it

| PR | Summary |
|---|---|
| [#822](https://github.com/paoloviviani/Cerea/pull/822), [#823](https://github.com/paoloviviani/Cerea/pull/823), [#808](https://github.com/paoloviviani/Cerea/pull/808) | Long chats: the oldest messages are summarized for the model near the end of its context window (ADR 0171), the page draws only the newest messages, and a long tool phase stops before the window is full. |
| #802 to #805, #809, #813, #815, #816, #824, #827 to #830, #832, #840, #844 to #846, #848, #853 | A preview of the public API for native apps (ADR 0169). The web interface already uses it for chats, attachments, settings, connectors and computers. Messages are no longer lost or doubled when the connection drops or two are sent at once. |
| [#834](https://github.com/paoloviviani/Cerea/pull/834), [#836](https://github.com/paoloviviani/Cerea/pull/836), [#842](https://github.com/paoloviviani/Cerea/pull/842) | Stop using a computer for agents, or remove it. Removing it also asks the identity provider to end its sign-in. |
| [#838](https://github.com/paoloviviani/Cerea/pull/838), [#843](https://github.com/paoloviviani/Cerea/pull/843), [#847](https://github.com/paoloviviani/Cerea/pull/847), [#854](https://github.com/paoloviviani/Cerea/pull/854) | The chat can stop and delete its coding sessions, keeps to the user's default model, and starts them in the mode it chose. A session is called deleted only when its engine confirmed it. A model without tools is told so. |
| [#841](https://github.com/paoloviviani/Cerea/pull/841), [#851](https://github.com/paoloviviani/Cerea/pull/851) | On Auto, the user's own rows decide about secrets and `.env` files. Approval cards say in words what a shell command does. |
| [#852](https://github.com/paoloviviani/Cerea/pull/852), [#831](https://github.com/paoloviviani/Cerea/pull/831), [#833](https://github.com/paoloviviani/Cerea/pull/833) | Coding sessions answered and followed inside the chat, steps in plain words, a start page for Agents, a folder field that leads to the allowed folders, and quieter cloud environments. |
| [#799](https://github.com/paoloviviani/Cerea/pull/799), [#811](https://github.com/paoloviviani/Cerea/pull/811), [#817](https://github.com/paoloviviani/Cerea/pull/817), [#819](https://github.com/paoloviviani/Cerea/pull/819) | Sub-agents: 20 page reads in all, recovery from two kinds of bad reply, archive and delete. |
| #801, #806, #807, #810, #818, #820, #821, #825, #826, #835, #837, #839 | Fixes to PDF editing, the browser extension, Stop, apps in a chat, the coding agents' event stream, several texts and the server's shutdown. |
| [#812](https://github.com/paoloviviani/Cerea/pull/812) | The documentation, one page per task. |

One new optional setting, `CHAT_COMPACTION_PERCENT`. The chat's existing data is not rewritten: new collections and indexes are created at start. Pystino has one migration, which is why going back needs a step first. Galopin changes in this release.

## Verified

### On the final image (`250daf239`, with the published Pystino 0.47.0)

- **Sign-in, token refresh and sign-out,** with a provider on another address: with Keycloak, and with a stand-in that refuses escaped client credentials, as GitLab does. Sign-in to chat and console still works with Valkey stopped.
- **13 agent cases with a scripted model:** tool chains, sub-agents, approve, deny, Stop and background tasks. All passed. An earlier start of this run did not reach the test connector, because the test had been set up wrongly.
- **A coding session on a paired computer,** with the real galopin and opencode: a connector call with its approval, a kept copy of a file, sharing it, and an edit written back. A file that was not shown and an outdated edit are refused. The scripted run stopped early here, because the test computer's default model had changed; it passed when repeated with the right model.
- **Sessions started from a chat:** on Ask, two approval cards and then the file is written; on Allow, no cards; on Plan, nothing is written or run. A session with an unknown agent is not started.
- **The Agents start page, Recent and the command palette** with a folder registered twice, and **Allow once** in the side panel at 1280 by 800, in Chromium. An earlier image crashed on the first and hid the second; #852 fixed both before the release.

### On earlier images of this batch

- **Real model,** Mistral 5 Nano on a separate stack (`83a021019`): the same 13 cases passed. A chat summarized twice kept six of six facts each time and answered with all six; the two answers that waited for a summary took 17 and 23 seconds. A chain of large pages stopped before the window was full, with 13 of 13 words right. The two summaries were made with the percentage set to 30 and a window of about 64,000 tokens, to reach them sooner.
- **The reviewer** with a real decision model (clef), on 147 made-up cases. At the default threshold of 0.80, all 90 cases that must reach the user did. **About half of the routine cases still reach the user:** 16 of 34. The reviewer's code has not changed since.
- **Upgrade from the published 0.96.0:** `upgrade-check.sh` passed on images built from main (`f098ecd02`).
- **Going back** to 0.96.0 and Pystino 0.46.1 on the same data worked, with the gateway's downgrade step from the release notes. Starting the old version took 19 seconds, not counting the stop and the downgrade before it. Sign-in, chats and approvals worked, also in chats that 0.97.0 had summarized. Going forward again took 24 seconds. No data was lost.
- **Real galopin and opencode:** stop and delete a session from the chat, with the computer connected, offline and frozen; Stop using for agents and use again; remove and enrol again; an app's sign-in through the public API, with refresh and removal. A session on an unreachable computer is not called deleted.
- **In Chromium,** 38 pages on desktop and phone size, chats of 160 and 200 messages (opened in under one second), a summarized chat, sub-agents, PDF editing, and the new approval cards.

### On the code

- **CI with the full end-to-end suite:** [passed](https://github.com/paoloviviani/Cerea/actions/runs/51391827135) on `0d534287f`, the last commit of #855, with the kit, documentation and contract checks. The contract check ran against Pystino 0.47.0. In the separate desktop workflow the Linux build passed; the macOS builds got no machine from GitHub. On `250daf239`, one commit earlier, one browser test failed: it measured two controls one after the other while the page was still settling. The screenshot shows them in place, and `0d534287f` measures them at the same moment.
- **Independent reviews** of the whole batch, of the release notes, and of the last changes found nothing that blocks. The repositories' rules ask for a separate review of each pull request; this report did not check each record.

## The release itself

Another Claude session ran the release. As it reported, `release.sh` printed `released v0.97.0`, and the fresh-kit sign-in with the published images and the upgrade check passed.

Checked again afterwards:

- `ci` and the kit workflow passed on `23670a4f7`. The tag `v0.97.0` and the `stable` branch point at it, and the [GitHub release](https://github.com/paoloviviani/Cerea/releases/tag/v0.97.0) is published.
- The six images of the release can be read without a login.
- **The desktop builds were not attached** when this was written: GitHub had no Mac machine for them.

## Not verified

- **Sign-in through a real GitLab** with this build. It has to be checked before any upgrade of a live stack.
- **Browsers and devices:** Firefox, Safari and Edge, and a real phone.
- **Computers:** galopin on a real Mac or Windows. goose and Mistral Vibe with the release image; their session deletes were tested with the real engines in #847.
- **A tool call cut off by the output limit,** with a real model. The test ran, but the model's call was complete. It passed with a scripted model.
- **Summaries** at the default of 80% with a real model, by other models than Nano, and in languages other than English.
- **An older galopin** with this chat, in this release's tests. The release notes say which computers must update.
- **An operator's own reverse proxy** with the new paths.
- **A real native app** on the public API, and its sign-in through GitLab.
- **The reviewer** against its older instructions, and with commands from real use.
- **The browser extension's side panel, cloud environments (also with a sandbox host on another machine) and images in a chat** on the built image.
- **Several chat replicas.** The release notes ask to stop all the old ones first.
- **The desktop app** was not tested by hand.

## Known problems

- A file shown in a finished coding session can say "Generating…" for ever, and error notices are cut off on phones. Both are older than this release.
- After a computer goes offline, an open session shows it only after two to three minutes.
- In a very narrow window, the scroll arrows may cover part of **Allow once** on a coding session's card in the chat. This was found by reading the code. Scrolling or **Answer** gets around it.
- goose 1.63.0 can hang when its first session is created within about a second of its start: 5 of 1,200 tries in a test. Starting the session again helps.

## Risks

- **Indexes** built at the first start were not timed on a large database.
- **The web interface moved to new routes** for chats, settings, connectors and computers. An operator's own proxy must pass `/chat/api/v3/` with all its methods and without buffering, and the address users open must be known to the chat, or writes are refused.
- **Summaries are on by default** at 80% of the context window. The percentage can be changed, but there is no off switch. A summary can drop a detail that the model then does not know; the user still sees every message.
- **With Reviewer chosen for secrets, the reviewer is the only check** on commands that touch `.env` files. The rows start on **You**, where such requests still come to the user.
- **The size of the batch:** about 50 pull requests.

## Rollback

Cerea 0.96.0 with Pystino 0.46.1, after the gateway's downgrade step in the release notes. It was run on the same data, in both directions.
