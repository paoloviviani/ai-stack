# Release evidence: Cerea 0.101.0

- **Date:** 2026-12-25, written before the tag; the sidebar (#914) was added on 2026-12-26.
- **Status:** released on 2026-12-26 from `197bf7ee`, the merge of [#915](https://github.com/paoloviviani/Cerea/pull/915). The owner's go: 2026-12-26, 08:04 UTC, to release once the new sidebar is in. `release.sh` printed `released v0.101.0`, and its test of a fresh kit and of an upgrade from v0.50.0 passed. The checks of #915 passed, macOS included, and the images were published from the tag.
- **Tested commits:** images of main `ce9ff071` (#909) with Pystino `399503ac`; link marks, long chats and the computer's name on `99eb0161` with Pystino `1a813936`. #912 (main `6d9619ed`) and #914 (main `9c6684b7`) came after them and are listed apart.
- **Paired with** [Pystino 0.50.0](2026-12-25-release-pystino-0.50.0-evidence.md), released on 2026-12-26.

## What is in it

| PR | Summary |
|---|---|
| #909 | Background commands and subagents of a coding session count as work: it stays on Working, and the chat hears "finished", only when they are done. opencode 2.6.0. |
| #910 | A long chat no longer uses up a turn's token limit early, and the chat can call a computer by its name. |
| #911 | Links in an answer that the chat never saw are marked. |
| #902 | A scheduled run can check again later, or stop its schedule. |
| #908 | A file's card opens the file from anywhere on it. |
| #906 | Artifact versions are counted on the branch shown. |
| #903 | Taking back a waiting message is safe to repeat. |
| #905 | Public API: addresses of the administration pages and the console. |
| #912 | Small faults found in this test, see below. |
| #914 | The sidebar has a row for each part, and Computers has a page of its own. Sidebar and menu text is 14 px on a desktop. |
| #904, #907 | Notes, and a test that failed on some days. |

## Verified

A separate test stack, with a real model (`chat-multimodal`) unless noted.

- **Link marks:** 10 of 10 cases right, with a real web search. Links written from memory were marked, links found by a search were not.
- **A long chat of about 123,000 tokens:** 40 of 40 steps finished; the old rule would have stopped at call 21. The message cost EUR 0.028 with the provider's cache. Without a cache, 12 steps cost EUR 0.30. A one-word message in the same chat costs EUR 0.001 and EUR 0.023.
- **A computer called by its name** with a real galopin and opencode: the session ran on it and wrote its file. With a wrong name no card appears and the answer lists the user's computers.
- **13 agent cases:** 13 of 13 passed at the first run (tool chains, helpers, approvals accepted and declined, stop, background work).
- **Background commands,** real galopin and opencode 2.6.0: a script of four minutes kept the session at work, the agent went on by itself when it ended, and the chat was told once, with the right result. A web server left running did not hold the session. Stopping from the chat ended the running script.
- **A scheduled run** found its page not ready, planned its own next check 15 minutes later, then reported and stopped the schedule.
- **Upgrade from the published 0.100.0, back, and forward again,** on the same data: users stayed signed in and could sign in again, and chats, files, knowledge and projects were intact. No database step for Pystino. A second stack was updated in place in 44 seconds.
- **galopin's upgrade command:** it kept the pairing and installed opencode 2.6.0.
- **In Chromium,** 1440 and 390 pixels, light and dark: link marks, the file card and its download, a background command from start to result, a waiting message edited and discarded. No sideways scrolling and no console errors in 51 screenshots checked by script; 17 of them were looked at.
- **Logs:** no errors in the chat or the gateway.

## Found in the test and fixed in #912

- After a stop, the chat told the user that a background command was still running. It had ended.
- The sign shown while an answer is being written was invisible in dark mode (older than this release).
- On a phone, the header of an older chat said "New Chat" (older than this release).

Reviewed separately; both remarks are fixed. On main `6d9619ed`, in Chromium with a scripted model: the sign is white in dark mode and black in light mode, and at 390 pixels an old chat that the sidebar had not loaded shows its title. What the stop tool answers is covered by its tests; it was not tried again with a real model.

## The new sidebar (#914), on the release branch with main `9c6684b7`

Only what #914 changed was tried again; it has no server code.

- **Browser tests in Chromium:** 39 of 39 passed in the ten files on the sidebar, projects and computers. Four of them, and the walk below, used a real galopin and opencode 2.6.0 with a scripted model.
- **A walk with a real computer,** 1280 pixels on a desktop and 390 on a phone, light and dark, 16 screenshots looked at: a computer waiting for confirmation, then online with its workspace and sessions without a reload; three of four sessions shown, with a link to all; the computer's menu; opening a session; the phone drawer; a new project made from the Projects page and shown in the sidebar; the computer going offline. The arrows of Projects and Computers work from the keyboard. No sideways scrolling on the phone.
- **Review:** #914 had its own. Its last three commits, a message and two browser tests, were reviewed with the release commit: no fault found.

Found in the walk or by reading the code, older than this release and left for later (backlog C419): the update of an older galopin is offered only in the list in the sidebar, as in 0.100.0, and not on the new Computers page; and when a read fails on a computer that is online, that list says "Offline" under a green dot. On a phone, a button on the Computers page is itself called "Open Computers"; it opens the sidebar.

## Known, not fixed (backlog C417)

- Asked for "in 2 minutes", the model once made a schedule two hours late: the test had sent no time zone, and the tool's answer does not say how far away the first run is.
- The details of an answer with tools can show an impossible number of tokens per second.
- `agent_start` asks for approval before it checks that the folder exists.
- A web server that the user ends outside the session may be started again by the agent.

## Not verified

- The real-model tests on the last commit: they ran on `ce9ff071`, and #912 and #914 are the only changes after it.
- The **Upgrade** button on a computer where galopin runs as a service.
- Schedules of coding agents, and scheduled runs that may use tools needing approval, with a real model.
- The new artifact version rules, beyond their own tests.
- The new sidebar and Computers page with a cloud environment, with several computers at once, and on the test stack. The screenshots in the documentation still show the old sidebar.
- Safari, Firefox, a real phone, and a Mac. The desktop build for Intel Macs got no machine in #909's checks.
- A real GitLab sign-in on this version.

## Risks

- **Cost of long chats.** Without a provider cache a turn may now read up to 10 million tokens, four times as many as before, and up to 25 million from a cache.
- **galopin must be updated** on computers for the background work of agents. The offer is in the sidebar's list of computers, which is closed until the user opens it; the release notes say so. An opencode that the user installed is left alone.

## Before any upgrade of a live stack

A sign-in through its real GitLab, and a sign-in to a Google or Microsoft connector.
